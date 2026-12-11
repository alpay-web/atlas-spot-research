"""Live public market data from Binance spot: klines, top-20 order book every 100 ms,
and the trade stream. No API key. Everything is timestamped with the local receive
time in milliseconds so the simulator can ask "what did the book look like at t"."""
import asyncio
import bisect
import json
import threading
import time
import urllib.request
from collections import deque
from decimal import Decimal as D

import pandas as pd

from .execsim import Book

REST = "https://api.binance.com"
WS = "wss://stream.binance.com:9443/stream?streams="
INTERVALS = {"5m": 1000, "15m": 300, "1h": 300, "4h": 300}
STREAMS_PER_CONN = 200


def now_ms():
    return int(time.time() * 1000)


def rest(path, timeout=15):
    req = urllib.request.Request(REST + path, headers={"User-Agent": "atlas-paper/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except Exception as e:
        raise RuntimeError(f"api.binance.com{path.split('?')[0]} {type(e).__name__} {e}") from e


class KlineSeries:
    """Rows in Binance kline order. The last row may be the still-open candle,
    exactly as /api/v3/klines returns it to the original bot."""
    def __init__(self, rows, keep):
        self.keep = keep
        self.rows = [self._row(r) for r in rows][-keep:]

    @staticmethod
    def _row(r):
        return [int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]), int(r[6])]

    def update(self, k):
        row = [int(k["t"]), float(k["o"]), float(k["h"]), float(k["l"]), float(k["c"]), float(k["v"]), int(k["T"])]
        if self.rows and self.rows[-1][0] == row[0]:
            self.rows[-1] = row
        elif not self.rows or row[0] > self.rows[-1][0]:
            self.rows.append(row)
            del self.rows[:-self.keep]

    def frame(self, limit):
        rows = self.rows[-int(limit):]
        df = pd.DataFrame(rows, columns=["open_time", "open", "high", "low", "close", "volume", "close_time"])
        df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
        df.index = pd.to_datetime(df["close_time"], unit="ms", utc=True)
        df.index.name = "time"
        return df[["open", "high", "low", "close", "volume", "open_time"]]


class MarketData:
    def __init__(self, symbols, book_history=600):
        self.symbols = list(symbols)
        self.klines = {}
        self.books = {s: deque(maxlen=book_history) for s in self.symbols}   # (recv_ms, Book)
        self.last_trade = {}                                                  # sym -> (price, trade_ms, recv_ms)
        self.trade_listeners = []
        self.lock = threading.Lock()
        self.rtt_ms = deque(maxlen=60)
        self.clock_offset_ms = 0
        self.msg_count = 0
        self.connected = {}

    # ---------- bootstrap ----------
    def bootstrap(self, log=print):
        for i, s in enumerate(self.symbols):
            for iv, keep in INTERVALS.items():
                rows = rest(f"/api/v3/klines?symbol={s}&interval={iv}&limit={keep}")
                self.klines[(s, iv)] = KlineSeries(rows, keep)
                time.sleep(0.05)
            if i % 10 == 0:
                log(f"mum verisi yüklendi: {i + 1}/{len(self.symbols)}")
        self.measure_latency()

    def measure_latency(self):
        t0 = now_ms()
        server = rest("/api/v3/time")["serverTime"]
        t1 = now_ms()
        rtt = t1 - t0
        self.rtt_ms.append(rtt)
        self.clock_offset_ms = server - (t0 + rtt // 2)
        return rtt

    def one_way_latency_ms(self):
        """Order to matching engine ~ half the measured REST round trip (median)."""
        if not self.rtt_ms:
            return 100
        xs = sorted(self.rtt_ms)
        return xs[len(xs) // 2] // 2

    # ---------- queries ----------
    def kline_frame(self, symbol, interval, limit):
        with self.lock:
            series = self.klines.get((symbol, interval))
            return series.frame(limit) if series else None

    def book_at(self, symbol, t_ms):
        """First book snapshot received at or after t_ms (what a order arriving at t_ms
        would meet), or None if none yet."""
        with self.lock:
            hist = self.books.get(symbol)
            if not hist:
                return None
            times = [h[0] for h in hist]
            i = bisect.bisect_left(times, t_ms)
            return hist[i][1] if i < len(hist) else None

    def latest_book(self, symbol):
        with self.lock:
            hist = self.books.get(symbol)
            return hist[-1][1] if hist else None

    def live_price(self, symbol):
        t = self.last_trade.get(symbol)
        return t[0] if t else None

    # ---------- streaming ----------
    def _streams(self):
        out = []
        for s in self.symbols:
            l = s.lower()
            out += [f"{l}@depth20@100ms", f"{l}@trade"] + [f"{l}@kline_{iv}" for iv in INTERVALS]
        return [out[i:i + STREAMS_PER_CONN] for i in range(0, len(out), STREAMS_PER_CONN)]

    def _handle(self, raw):
        recv = now_ms()
        msg = json.loads(raw)
        stream, d = msg.get("stream", ""), msg.get("data", {})
        sym = stream.split("@", 1)[0].upper()
        self.msg_count += 1
        if "@depth" in stream:
            book = Book(ts_ms=recv, bids=[(D(p), D(q)) for p, q in d["bids"]], asks=[(D(p), D(q)) for p, q in d["asks"]])
            if book.bids and book.asks:
                with self.lock:
                    self.books[sym].append((recv, book))
        elif stream.endswith("@trade"):
            price = float(d["p"])
            self.last_trade[sym] = (price, d["T"], recv)
            for fn in self.trade_listeners:
                fn(sym, D(d["p"]), D(d["q"]), d["m"], recv)
        elif "@kline_" in stream:
            k = d["k"]
            with self.lock:
                series = self.klines.get((sym, k["i"]))
                if series:
                    series.update(k)

    async def _run_conn(self, idx, streams, stop):
        import websockets
        url = WS + "/".join(streams)
        backoff = 1
        while not stop.is_set():
            try:
                async with websockets.connect(url, ping_interval=20, ping_timeout=20, max_size=2 ** 23) as ws:
                    self.connected[idx] = True
                    backoff = 1
                    async for raw in ws:
                        self._handle(raw)
                        if stop.is_set():
                            break
            except Exception as e:  # reconnect on any drop (Binance closes every 24 h)
                self.connected[idx] = False
                self.last_error = f"{type(e).__name__}: {e}"
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 60)

    async def run(self, stop):
        groups = self._streams()
        await asyncio.gather(*(self._run_conn(i, g, stop) for i, g in enumerate(groups)))
