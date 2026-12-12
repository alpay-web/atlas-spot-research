"""Sadık ATLAS özellik testleri (Hypothesis yoksa atlanır)."""
import pytest

pytest.importorskip("hypothesis")
from hypothesis import given, settings
from hypothesis import strategies as hst

from lab.aileler import sadik_atlas as sa
from lab.aileler.sadik_atlas import Ayarlar, BarDeposu
from lab.aileler.test_sadik_atlas import seri

pozitif = hst.floats(min_value=1e-6, max_value=1e6, allow_nan=False, allow_infinity=False)


@settings(max_examples=200, deadline=None)
@given(hst.lists(hst.tuples(hst.integers(0, 30_000_000), pozitif), min_size=1, max_size=200))
def test_bar_invariants(ticks):
    d = BarDeposu()
    for ts, px in sorted(ticks):
        d.guncelle("X", ts, px)
    for tf, ms in sa.TF_MS.items():
        b = d.bars("X", tf)
        assert all(x[3] <= min(x[1], x[4]) and x[2] >= max(x[1], x[4]) and x[0] % ms == 0 for x in b)
        assert [x[0] for x in b] == sorted({x[0] for x in b})


@settings(max_examples=100, deadline=None)
@given(hst.lists(pozitif, min_size=20, max_size=80))
def test_rsi_bounded(cl):
    for r in sa.rsi_sma(cl) + sa.rsi_wilder(cl):
        assert r is None or -1e-9 <= r <= 100 + 1e-9


@settings(max_examples=60, deadline=None)
@given(hst.integers(0, 10_000), hst.floats(-0.01, 0.02), hst.floats(0.001, 0.03))
def test_score_bounded_and_actions_consistent(seed, drift, vol):
    b = seri(60, seed=seed, drift=drift, vol=vol)
    sk = sa.atlas_skor(b, b, b, Ayarlar())
    assert 0 <= sk["score"] <= 100
    if sk["action"] == "ENTER":
        assert sk["score"] >= sk["thresholds"]["enter"] and 75 <= sk["rsi"]["15m"] <= 95
    if sk["action"] in ("EXIT", "PANIC_EXIT"):
        assert sk["score"] <= sk["thresholds"]["exit"] or sk["score"] <= 50
