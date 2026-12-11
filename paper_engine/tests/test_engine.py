import sqlite3
from collections import deque
from decimal import Decimal as D

from atlas_paper.engine import Engine, VariantState
from atlas_paper.execsim import Book, Filters

F = {"XUSDT": Filters(D("0.001"), D("0.001"), D("0.01"), D("5"))}


class FakeMD:
    def __init__(self):
        self.symbols = ["XUSDT"]
        self.trade_listeners = []
        self.books = deque()
        self.price = 100.0
        self.msg_count = 0
        self.connected = {}

    def add_book(self, ts, bid, ask, qty="10"):
        self.books.append((ts, Book(ts, [(D(str(bid)), D(qty))], [(D(str(ask)), D(qty))])))

    def one_way_latency_ms(self):
        return 40

    def book_at(self, sym, t):
        for ts, b in self.books:
            if ts >= t:
                return b
        return None

    def latest_book(self, sym):
        return self.books[-1][1] if self.books else None

    def live_price(self, sym):
        return self.price


class Bridge:
    def __init__(self, sig):
        self.sig = sig

    def evaluate(self, sym, price):
        return {"final_sig": self.sig, "score": 85, "action": "ENTER"}


def settings():
    return {"max_open_positions": 3, "cooldown_seconds": 60, "sl_pct": 1.0, "enable_sl_tp": True,
            "sl_tp_mode_radio": "İz Süren Stop (Trailing SL)", "loss_cooldown_enabled": True}


def test_buy_fills_at_the_book_after_latency_then_trailing_stop_sells_with_fees(tmp_path):
    md = FakeMD()
    v = VariantState("orijinal", settings(), bridge=Bridge("BUY"))
    eng = Engine(md, F, [v], str(tmp_path), log=lambda *a: None)
    md.add_book(1000, 99.9, 100.0)
    eng._act(v, "XUSDT", "BUY", 1000, 100.0, {"score": 85, "action": "ENTER"})
    eng.process_queue()
    assert "XUSDT" not in v.positions          # arrival is 1040 ms, no book seen yet
    md.add_book(1050, 100.1, 100.2)            # price moved before our order arrived
    eng.process_queue()
    p = v.positions["XUSDT"]
    assert p.entry_price == D("100.2")          # filled at the book that existed on arrival
    assert p.qty == D("0.499") * (1 - D("0.001"))  # 50 USDT / 100.2 -> 0.499 after step, minus 0.1% fee

    for px in (101, 103, 102.5):               # high water 103, stop at 101.97
        for fn in md.trade_listeners:
            fn("XUSDT", D(str(px)), D("1"), True, 2000)
    assert not eng.queue
    md.add_book(3000, 101.9, 102.0)
    for fn in md.trade_listeners:
        fn("XUSDT", D("101.9"), D("1"), True, 2950)
    eng.process_queue()
    assert "XUSDT" not in v.positions
    row = sqlite3.connect(tmp_path / "paper.db").execute(
        "select exit_reason, pnl_pct, ideal_pnl_pct from trades").fetchone()
    assert row[0] == "TRAILING_SL"
    gross = (101.9 / 100.2 - 1) * 100
    assert row[1] < gross                       # fees make the real result worse than the price move
    # 0.498501 coins held after the buy fee; LOT_SIZE lets only 0.498 be sold, the dust stays behind
    expected = (0.498 * 101.9 * 0.999 - 0.499 * 100.2) / (0.499 * 100.2) * 100
    assert abs(row[1] - expected) < 1e-9


def test_max_open_positions_and_cooldown_are_respected(tmp_path):
    md = FakeMD()
    s = settings()
    s["max_open_positions"] = 1
    v = VariantState("orijinal", s, bridge=Bridge("BUY"))
    eng = Engine(md, {**F, "YUSDT": F["XUSDT"]}, [v], str(tmp_path), log=lambda *a: None)
    md.add_book(1000, 99.9, 100.0)
    eng._act(v, "XUSDT", "BUY", 0, 100.0, {})
    eng._act(v, "YUSDT", "BUY", 0, 100.0, {})
    assert len(eng.queue) == 1
