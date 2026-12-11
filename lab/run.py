"""Canlı laboratuvar ana döngüsü: python -m lab.run [saniye_arası] [çalışma_saati]

Her turda TradingView'dan top-100 Binance spot görüntüsünü çeker, bekleyen emirleri doldurur,
çıkışları ve girişleri değerlendirir. Durumu data/canli/state.json'a yazar; yeniden başlayınca kaldığı
yerden devam eder. İşlemler data/canli/trades.jsonl, sinyaller data/canli/signals.jsonl.
"""
import gzip
import json
import os
import random
import sys
import time

from lab import tv_recorder as tv
from lab.broker import Book, BookB2
from lab.strategies import BROKER, ENTRIES, EXITS, FIELDS, VARIANTS, f1_veto

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "canli")
# Sarılmış, sabitlenmiş veya tokenize hisse varlıkları: kendi fiyat hareketi yok ya da farklı seans saati
GAP_MS = 60_000
EXCLUDE = {"BINANCE:WBETHUSDT", "BINANCE:WBTCUSDT", "BINANCE:RWUSDUSDT", "BINANCE:BNSOLUSDT",
           "BINANCE:NVDABUSDT", "BINANCE:SPCXBUSDT", "BINANCE:UUSDT"}


def load_state(books):
    path = os.path.join(OUT, "state.json")
    if os.path.exists(path):
        st = json.load(open(path))
        for name, b in books.items():
            if name in st.get("books", {}):
                b.load(st["books"][name])
        load_state.last_ts = st.get("ts")
        return st.get("tickers")
    return None


load_state.last_ts = None


def save_state(books, tickers):
    tmp = os.path.join(OUT, "state.json.tmp")
    json.dump({"ts": int(time.time() * 1000), "tickers": tickers,
               "books": {n: b.state() for n, b in books.items()}}, open(tmp, "w"))
    os.replace(tmp, os.path.join(OUT, "state.json"))


def append(name, rows):
    if rows:
        with open(os.path.join(OUT, name), "a") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main(every=10.0, hours=0.0):
    os.makedirs(OUT, exist_ok=True)
    books = {n: (BookB2(n) if BROKER(n) == "B2" else Book(n)) for n in VARIANTS}
    tickers = load_state(books)
    if not tickers:
        tickers, _ = tv.universe()
    tickers = [t for t in tickers if t not in EXCLUDE]
    rng = random.Random(int(time.time()))
    end = time.time() + hours * 3600 if hours else float("inf")
    last_save = 0
    last_ts = (load_state.last_ts or 0)
    while time.time() < end:
        t0 = time.time()
        try:
            data = tv.post(tv.SCAN_CRYPTO, {"symbols": {"tickers": tickers}, "columns": FIELDS})["data"]
        except Exception as e:
            append("errors.jsonl", [{"ts": int(t0 * 1000), "err": f"{type(e).__name__}: {e}"[:300]}])
            time.sleep(every)
            continue
        ts = int(t0 * 1000)
        if last_ts and ts - last_ts > GAP_MS:
            n = sum(b.cancel_buys() for b in books.values())
            append("gaps.jsonl", [{"from": last_ts, "to": ts, "cancelled_buys": n}])
        last_ts = ts
        snaps = {r["s"]: dict(zip(FIELDS, r["d"], strict=True)) for r in data if len(r["d"]) == len(FIELDS)}
        quotes = {s: (v.get("bid"), v.get("ask"), v.get("close")) for s, v in snaps.items()}
        ctx = {"ts": ts, "utc_hour": time.gmtime(t0).tm_hour, "btc": snaps.get("BINANCE:BTCUSDT"), "rng": rng}
        closed, signals = [], []
        for name, (g, e, veto) in VARIANTS.items():
            b = books[name]
            closed += b.on_snapshot(ts, quotes)
            for sym, p in list(b.positions.items()):
                s = snaps.get(sym)
                if s and s.get("bid"):
                    why = EXITS[e](p, s, ctx)
                    if why:
                        b.order(sym, "SELL", ts, s["bid"], why, seen=(s["bid"], s["ask"]))
            for sym, s in snaps.items():
                if not s.get("ask") or not ENTRIES[g](s, ctx):
                    continue
                v = f1_veto(s, ctx) if veto else None
                placed = False if v else b.order(sym, "BUY", ts, s["ask"], g, seen=(s["bid"], s["ask"]))
                if placed or v:
                    signals.append({"ts": ts, "variant": name, "symbol": sym, "ask": s["ask"], "bid": s["bid"],
                                        "veto": v, "placed": placed})
        append("trades.jsonl", closed)
        append("signals.jsonl", signals)
        with gzip.open(os.path.join(OUT, time.strftime("snap_%Y%m%d_%H.jsonl.gz", time.gmtime(t0))), "at") as f:
            f.write(json.dumps({"ts": ts, "d": snaps}) + "\n")
        if t0 - last_save > 30:
            save_state(books, tickers)
            hb = {"ts": ts, "time_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t0)), "symbols": len(snaps),
                  "open": {n: list(b.positions) for n, b in books.items() if b.positions}}
            json.dump(hb, open(os.path.join(OUT, "heartbeat.json"), "w"), indent=1)
            last_save = t0
        time.sleep(max(0.5, every - (time.time() - t0)))
    save_state(books, tickers)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(float(a[0]) if a else 10.0, float(a[1]) if len(a) > 1 else 0.0)
