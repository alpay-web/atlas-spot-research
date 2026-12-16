"""Özellik tabanlı testler (trailofbits property-based-testing yaklaşımı, Hypothesis)."""
from hypothesis import given, settings
from hypothesis import strategies as st

from lab.broker import FEE, Book

price = st.floats(min_value=1e-6, max_value=1e6, allow_nan=False, allow_infinity=False)
spread = st.floats(min_value=0, max_value=0.05)


@settings(max_examples=300)
@given(p_in=price, s_in=spread, ratio=st.floats(min_value=0.01, max_value=100), s_out=spread)
def test_round_trip_pnl_equals_exact_fee_math(p_in, s_in, ratio, s_out):
    b = Book("p")
    bid_in, ask_in = p_in, p_in * (1 + s_in)
    bid_out = p_in * ratio
    b.order("A", "BUY", 0, ask_in, "s")
    b.on_snapshot(1, {"A": (bid_in, ask_in)})
    b.order("A", "SELL", 1, bid_out, "x")
    (t,) = b.on_snapshot(2, {"A": (bid_out, bid_out * (1 + s_out))})
    expected = 50 * (1 - FEE) ** 2 * bid_out / ask_in - 50
    assert abs(t["pnl"] - expected) <= 1e-9 * max(1, abs(expected))
    # Fiyat hiç değişmese de işlem her zaman en az iki komisyon kadar kaybettirir
    if bid_out <= ask_in:
        assert t["pnl"] < 0


@given(st.lists(st.tuples(price, spread), min_size=1, max_size=30))
def test_mae_le_zero_le_mfe_relative_to_first_bid(path):
    b = Book("p")
    b.order("A", "BUY", 0, 1, "s")
    for i, (p, s) in enumerate(path, start=1):
        b.on_snapshot(i, {"A": (p, p * (1 + s))})
    pos = b.positions["A"]
    assert pos.low <= pos.high
    assert pos.low <= path[0][0] <= pos.high


@given(st.integers(min_value=1, max_value=5), st.integers(min_value=0, max_value=12))
def test_never_more_open_than_max_open(max_open, n):
    b = Book("p", max_open=max_open)
    for i in range(n):
        b.order(f"S{i}", "BUY", 0, 1, "s")
    b.on_snapshot(1, {f"S{i}": (1.0, 1.0) for i in range(n)})
    assert len(b.positions) == min(max_open, n)
