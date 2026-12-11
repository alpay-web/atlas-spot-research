"""Paper-trading engine: the owner's ATLAS signals on live Binance data, with every
virtual order filled against the real order book at the moment it would have arrived.

Variants run side by side on the same data, each with its own positions and P&L:
  orijinal      - the owner's effective settings (open candle included, as the bot runs)
  kapanmis_mum  - identical, with the owner's own "bar_sync_mode" switch on (closed bars)
"""
import json
import os
import sqlite3
import threading
import time
import traceback
from dataclasses import dataclass, field
from decimal import Decimal as D

from .execsim import simulate_market_buy, simulate_market_sell
from .marketdata import now_ms

TAKER_FEE = D("0.001")  # Binance spot standard taker fee, no BNB discount


@dataclass
class Position:
    symbol: str
    qty: D            # coins held after the buy fee
    entry_price: D    # average fill price
    cost: D           # USDT spent
    opened_ms: int
    high_water: float
    order_id: int


@dataclass
class VariantState:
    name: str
    settings: dict
    bridge: object = None
    positions: dict = field(default_factory=dict)
    last_trade_ms: dict = field(default_factory=dict)
    loss_cooldown_until: dict = field(default_factory=dict)
    loss_streak: int = 0
    paused_until_ms: int = 0
    pending: set = field(default_factory=set)


SCHEMA = """
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, variant TEXT, symbol TEXT, side TEXT, reason TEXT,
  decision_ms INTEGER, arrival_ms INTEGER, book_ms INTEGER, latency_ms INTEGER, wait_ms INTEGER,
  quote_req TEXT, qty_req TEXT, filled_qty TEXT, avg_price TEXT, ref_price REAL, mid_at_decision REAL,
  slippage_bps REAL, vs_ref_bps REAL, fee TEXT, levels INTEGER, fully_filled INTEGER, rejected TEXT);
CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY, variant TEXT, symbol TEXT, opened_ms INTEGER,
  closed_ms INTEGER, entry_price TEXT, exit_price TEXT, qty TEXT, cost TEXT, proceeds TEXT, pnl TEXT,
  pnl_pct REAL, ideal_pnl_pct REAL, exit_reason TEXT, buy_order INTEGER, sell_order INTEGER);
CREATE TABLE IF NOT EXISTS evals(ts_ms INTEGER, variant TEXT, symbol TEXT, score INTEGER, action TEXT,
  final_sig TEXT, regime TEXT, took_ms INTEGER, error TEXT);
"""


class Engine:
    def __init__(self, md, filters, variants, out_dir, log=print, quote_per_trade=D("50")):
        self.md, self.filters, self.variants, self.out_dir, self.log = md, filters, variants, out_dir, log
        self.quote = quote_per_trade
        self.db = sqlite3.connect(os.path.join(out_dir, "paper.db"), check_same_thread=False)
        self.db.executescript(SCHEMA)
        self.dblock = threading.Lock()
        self.queue = []           # orders waiting for the book snapshot at their arrival time
        self.qlock = threading.Lock()
        self.stop = threading.Event()
        self.last_eval = {}
        self.errors = 0
        md.trade_listeners.append(self.on_trade)

    # ---------------- orders ----------------
    def submit(self, v, symbol, side, reason, decision_ms, ref_price, qty=None):
        lat = self.md.one_way_latency_ms()
        book_now = self.md.latest_book(symbol)
        order = dict(variant=v, symbol=symbol, side=side, reason=reason, decision_ms=decision_ms,
                     arrival_ms=decision_ms + lat, latency_ms=lat, ref_price=ref_price, qty=qty,
                     mid=float(book_now.mid) if book_now else None)
        v.pending.add(symbol)
        with self.qlock:
            self.queue.append(order)

    def process_queue(self):
        with self.qlock:
            ready, waiting = [], []
            for o in self.queue:
                (ready if self.md.book_at(o["symbol"], o["arrival_ms"]) else waiting).append(o)
            self.queue = waiting
        for o in ready:
            try:
                self._fill(o)
            except Exception:
                self.errors += 1
                self.log("emir işleme hatası: " + traceback.format_exc(limit=2))
            finally:
                o["variant"].pending.discard(o["symbol"])

    def _fill(self, o):
        v, sym = o["variant"], o["symbol"]
        book = self.md.book_at(sym, o["arrival_ms"])
        flt = self.filters[sym]
        if o["side"] == "BUY":
            f = simulate_market_buy(book, self.quote, TAKER_FEE, flt)
        else:
            f = simulate_market_sell(book, o["qty"], TAKER_FEE, flt)
        ref = o["ref_price"]
        vs_ref = None
        if f.filled_qty and ref:
            diff = float(f.avg_price) - ref if o["side"] == "BUY" else ref - float(f.avg_price)
            vs_ref = diff / ref * 10000
        with self.dblock:
            cur = self.db.execute(
                "INSERT INTO orders(variant,symbol,side,reason,decision_ms,arrival_ms,book_ms,latency_ms,wait_ms,"
                "quote_req,qty_req,filled_qty,avg_price,ref_price,mid_at_decision,slippage_bps,vs_ref_bps,fee,levels,"
                "fully_filled,rejected) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (v.name, sym, o["side"], o["reason"], o["decision_ms"], o["arrival_ms"], book.ts_ms, o["latency_ms"],
                 book.ts_ms - o["decision_ms"], str(self.quote) if o["side"] == "BUY" else None,
                 str(o["qty"]) if o["qty"] is not None else None, str(f.filled_qty), str(f.avg_price), ref, o["mid"],
                 f.slippage_bps, vs_ref, str(f.fee), f.levels_used, int(f.fully_filled), f.rejected))
            self.db.commit()
            oid = cur.lastrowid
        if f.rejected or not f.filled_qty:
            self.log(f"[{v.name}] {sym} {o['side']} DOLMADI: {f.rejected or 'derinlik yok'}")
            return
        if o["side"] == "BUY":
            v.positions[sym] = Position(sym, f.net_qty, f.avg_price, f.quote, book.ts_ms, float(f.avg_price), oid)
            v.last_trade_ms[sym] = book.ts_ms
            self.log(f"[{v.name}] AL {sym} {f.filled_qty} @ {f.avg_price} kayma {f.slippage_bps:.1f}bps gecikme {o['latency_ms']}ms")
        else:
            p = v.positions.pop(sym, None)
            if not p:
                return
            proceeds = f.net_quote
            pnl = proceeds - p.cost
            pnl_pct = float(pnl / p.cost * 100)
            ideal = (o["ref_price"] / float(p.entry_price) - 1) * 100 if o["ref_price"] else None
            with self.dblock:
                self.db.execute(
                    "INSERT INTO trades(variant,symbol,opened_ms,closed_ms,entry_price,exit_price,qty,cost,proceeds,pnl,"
                    "pnl_pct,ideal_pnl_pct,exit_reason,buy_order,sell_order) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (v.name, sym, p.opened_ms, book.ts_ms, str(p.entry_price), str(f.avg_price), str(f.filled_qty),
                     str(p.cost), str(proceeds), str(pnl), pnl_pct, ideal, o["reason"], p.order_id, oid))
                self.db.commit()
            v.last_trade_ms[sym] = book.ts_ms
            self._after_close(v, sym, pnl_pct, book.ts_ms)
            self.log(f"[{v.name}] SAT {sym} ({o['reason']}) net {pnl_pct:+.2f}%")
            if not f.fully_filled:  # leftover coins stay as a smaller position
                left = p.qty - f.filled_qty
                if left > 0:
                    v.positions[sym] = Position(sym, left, p.entry_price, p.cost * left / p.qty, p.opened_ms, p.high_water, p.order_id)

    def _after_close(self, v, sym, pnl_pct, ts):
        s = v.settings
        if pnl_pct < 0 and s.get("loss_cooldown_enabled", True):
            loss = -pnl_pct
            secs = (s.get("loss_cd_small_sec", 300) if loss < s.get("loss_cd_small_threshold", 0.5)
                    else s.get("loss_cd_medium_sec", 600) if loss < s.get("loss_cd_large_threshold", 1.0)
                    else s.get("loss_cd_large_sec", 900))
            v.loss_cooldown_until[sym] = ts + secs * 1000
        v.loss_streak = v.loss_streak + 1 if pnl_pct < 0 else 0
        if s.get("kill_switch_enabled", True) and v.loss_streak >= s.get("ks_max_consecutive_loss", 5):
            v.paused_until_ms = ts + int(s.get("ks_pause_duration", 60)) * 60_000
            v.loss_streak = 0
            self.log(f"[{v.name}] KILL SWITCH: {s.get('ks_pause_duration', 60)} dk duraklatıldı")

    # ---------------- exits on every trade tick (owner's trailing SL) ----------------
    def on_trade(self, sym, price, qty, buyer_is_maker, recv_ms):
        px = float(price)
        for v in self.variants:
            p = v.positions.get(sym)
            if not p or sym in v.pending or not v.settings.get("enable_sl_tp", True):
                continue
            if px > p.high_water:
                p.high_water = px
            trail = float(v.settings.get("sl_pct", 1.0)) / 100
            if "Trailing" in str(v.settings.get("sl_tp_mode_radio", "")):
                if px <= p.high_water * (1 - trail):
                    self.submit(v, sym, "SELL", "TRAILING_SL", recv_ms, px, qty=p.qty)
            else:
                tp = float(v.settings.get("tp_pct", 9.0)) / 100
                if px <= float(p.entry_price) * (1 - trail):
                    self.submit(v, sym, "SELL", "SL", recv_ms, px, qty=p.qty)
                elif px >= float(p.entry_price) * (1 + tp):
                    self.submit(v, sym, "SELL", "TP", recv_ms, px, qty=p.qty)

    # ---------------- the owner's main loop, once per refresh ----------------
    def evaluate_all(self):
        for v in self.variants:
            for sym in self.md.symbols:
                if self.stop.is_set():
                    return
                price = self.md.live_price(sym)
                if price is None or self.md.latest_book(sym) is None:
                    continue
                t0 = now_ms()
                err, r = None, {}
                try:
                    r = v.bridge.evaluate(sym, price)
                except Exception as e:
                    err = f"{type(e).__name__}: {e}"[:300]
                    self.errors += 1
                decision = now_ms()
                with self.dblock:
                    self.db.execute("INSERT INTO evals VALUES(?,?,?,?,?,?,?,?,?)",
                                    (decision, v.name, sym, r.get("score"), r.get("action"), r.get("final_sig"),
                                     r.get("market_regime"), decision - t0, err))
                sig = r.get("final_sig")
                if sig:
                    self._act(v, sym, sig, decision, self.md.live_price(sym) or price, r)
            with self.dblock:
                self.db.commit()
        self.last_eval = {"ts_ms": now_ms()}

    def _act(self, v, sym, sig, ts, price, r):
        s = v.settings
        if sym in v.pending:
            return
        if sig == "SELL" and sym in v.positions:
            reason = "SMART_EXIT" if (r.get("smart_exit") or {}).get("should_exit") else f"SCORE_{r.get('action')}"
            self.submit(v, sym, "SELL", reason, ts, price, qty=v.positions[sym].qty)
        elif sig == "BUY" and sym not in v.positions:
            if ts < v.paused_until_ms:
                return
            if len(v.positions) + len([1 for o in self.queue if o["variant"] is v and o["side"] == "BUY"]) >= int(s.get("max_open_positions", 3)):
                return
            if sym in v.last_trade_ms and ts - v.last_trade_ms[sym] < int(s.get("cooldown_seconds", 60)) * 1000:
                return
            if ts < v.loss_cooldown_until.get(sym, 0):
                return
            self.submit(v, sym, "BUY", f"SCORE_ENTER_{r.get('score')}", ts, price)

    # ---------------- status ----------------
    def heartbeat(self):
        hb = {
            "ts": time.strftime("%Y-%m-%d %H:%M:%S"), "ts_ms": now_ms(),
            "ws_messages": self.md.msg_count, "connections": self.md.connected,
            "latency_ms": self.md.one_way_latency_ms(), "errors": self.errors,
            "last_eval_ms": self.last_eval.get("ts_ms"),
            "variants": {v.name: {"open": {s: str(p.entry_price) for s, p in v.positions.items()},
                                  "paused_until_ms": v.paused_until_ms} for v in self.variants},
        }
        tmp = os.path.join(self.out_dir, "heartbeat.json.tmp")
        with open(tmp, "w") as f:
            json.dump(hb, f, indent=1)
        os.replace(tmp, os.path.join(self.out_dir, "heartbeat.json"))
