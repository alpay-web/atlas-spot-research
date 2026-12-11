from lab.broker import Book, FEE


def test_buy_fills_at_next_snapshot_ask_not_the_seen_price():
    b = Book("t")
    assert b.order("XUSDT", "BUY", 1000, 100.0, "sinyal")
    b.on_snapshot(1000, {"XUSDT": (99.9, 100.0)})     # same snapshot that produced the signal: no fill
    assert "XUSDT" not in b.positions
    b.on_snapshot(11000, {"XUSDT": (100.4, 100.5)})
    p = b.positions["XUSDT"]
    assert p.entry_price == 100.5
    assert abs(p.qty - 50 / 100.5 * (1 - FEE)) < 1e-12


def test_round_trip_charges_fees_both_ways_and_records_mae_mfe():
    b = Book("t")
    b.order("XUSDT", "BUY", 0, 100.0, "s")
    b.on_snapshot(10, {"XUSDT": (99.9, 100.0)})
    b.on_snapshot(20, {"XUSDT": (99.0, 99.1)})
    b.on_snapshot(30, {"XUSDT": (102.0, 102.1)})
    b.order("XUSDT", "SELL", 30, 102.0, "cikis")
    (t,) = b.on_snapshot(40, {"XUSDT": (101.0, 101.1)})
    expected = 50 / 100.0 * (1 - FEE) * 101.0 * (1 - FEE) - 50
    assert abs(t["pnl"] - expected) < 1e-9
    assert round(t["mae_bp"]) == -100 and round(t["mfe_bp"]) == 200
    assert t["exit_reason"] == "cikis"


def test_max_open_and_cooldown():
    b = Book("t", max_open=1, cooldown_s=60)
    assert b.order("A", "BUY", 0, 1, "s")
    assert not b.order("B", "BUY", 0, 1, "s")
    b.on_snapshot(1, {"A": (1, 1)})
    b.order("A", "SELL", 1, 1, "x")
    b.on_snapshot(2, {"A": (1, 1)})
    assert not b.order("A", "BUY", 30_000, 1, "s")
    assert b.order("A", "BUY", 62_002, 1, "s")


def test_state_round_trip():
    b = Book("t")
    b.order("A", "BUY", 0, 1, "s")
    b.on_snapshot(1, {"A": (1.0, 1.0)})
    c = Book("t")
    c.load(b.state())
    assert c.positions["A"].entry_price == 1.0


def test_gap_cancels_pending_buys_but_keeps_sells():
    b = Book("t")
    b.order("A", "BUY", 0, 1, "s")
    b.on_snapshot(1, {"A": (1.0, 1.0)})
    b.order("A", "SELL", 1, 1, "x")
    b.order("B", "BUY", 1, 1, "s")
    assert b.cancel_buys() == 1
    assert [p.side for p in b.pending] == ["SELL"]
