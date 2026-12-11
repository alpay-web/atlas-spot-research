"""B2: karar anındaki kotasyon bayatsa, kotasyon yenilenene (veya 180 sn dolana) kadar dolum yok;
alış max(ask, close), satış min(bid, close)."""
from lab.broker import FEE, BookB2


def test_b2_waits_for_quote_refresh_before_filling():
    b = BookB2("t")
    b.order("A", "BUY", 0, 1.00, "s", seen=(0.99, 1.00))
    b.on_snapshot(10_000, {"A": (0.99, 1.00, 1.00)})          # aynı (bayat) kotasyon
    assert "A" not in b.positions
    b.on_snapshot(20_000, {"A": (1.01, 1.02, 1.03)})          # yenilendi
    assert b.positions["A"].entry_price == 1.03                # max(ask, close)


def test_b2_fills_after_180s_even_if_quote_never_refreshes():
    b = BookB2("t")
    b.order("A", "BUY", 0, 1.00, "s", seen=(0.99, 1.00))
    b.on_snapshot(170_000, {"A": (0.99, 1.00, 0.98)})
    assert "A" not in b.positions
    b.on_snapshot(180_000, {"A": (0.99, 1.00, 0.98)})
    assert b.positions["A"].entry_price == 1.00


def test_b2_sell_uses_min_of_bid_and_close():
    b = BookB2("t")
    b.order("A", "BUY", 0, 1.0, "s", seen=(0.9, 0.9))
    b.on_snapshot(1, {"A": (1.0, 1.0, 1.0)})
    b.order("A", "SELL", 1, 1.0, "x", seen=(1.0, 1.0))
    (t,) = b.on_snapshot(2, {"A": (1.10, 1.11, 1.05)})
    assert t["exit_price"] == 1.05
    assert abs(t["pnl"] - (50 * (1 - FEE) * 1.05 * (1 - FEE) - 50)) < 1e-9


def test_b2_state_round_trip_keeps_seen_quote():
    b = BookB2("t")
    b.order("A", "BUY", 0, 1.0, "s", seen=(0.99, 1.0))
    c = BookB2("t")
    c.load(b.state())
    c.on_snapshot(10_000, {"A": (0.99, 1.0, 1.0)})
    assert "A" not in c.positions
