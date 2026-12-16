import random

from lab.broker import Position
from lab.strategies import (
    ENTRIES,
    EXITS,
    VARIANTS,
    e0_iz_suren_1,
    e2_hizli,
    e4_sikilasan,
    e5_btc_sok,
    f1_veto,
    g0_atlas_tv,
    spread_bp,
)


def snap(**kw):
    s = {"close": 100, "bid": 99.99, "ask": 100.0, "RSI|15": 80, "RSI|60": 72, "RSI|240": 60,
         "EMA9|15": 101, "EMA21|15": 100, "EMA9|60": 101, "EMA21|60": 100, "ADX|60": 30}
    s.update(kw)
    return s


def pos(entry=100.0, high=100.0, ts=0, sym="BINANCE:XUSDT"):
    return Position(sym, ts, entry, 0.5, 50, ts, entry, high, entry)


def ctx(ts=0, hour=12, btc=None):
    return {"ts": ts, "utc_hour": hour, "btc": btc, "rng": random.Random(1)}


def test_g0_requires_all_atlas_gates():
    assert g0_atlas_tv(snap(), ctx())
    assert not g0_atlas_tv(snap(**{"RSI|15": 86}), ctx())      # aşırı ısınma
    assert not g0_atlas_tv(snap(**{"RSI|60": 69}), ctx())
    assert not g0_atlas_tv(snap(**{"ADX|60": None}), ctx())    # eksik veri = giriş yok


def test_veto_spread_btc_shock_and_asia_night():
    assert f1_veto(snap(), ctx()) is None
    assert f1_veto(snap(bid=99.0), ctx()) == "spread"
    assert f1_veto(snap(), ctx(btc={"change|5": -0.4})) == "btc_sok"
    assert f1_veto(snap(), ctx(hour=3)) == "asya_gecesi"


def test_e0_trailing_one_percent_from_high():
    assert e0_iz_suren_1(pos(high=110), snap(bid=108.9), ctx()) == "iz_suren_%1"
    assert e0_iz_suren_1(pos(high=110), snap(bid=109.0), ctx()) is None


def test_e2_no_progress_after_30_minutes_and_disaster_stop():
    assert e2_hizli(pos(high=100.1), snap(bid=100.0), ctx(ts=1_800_000)) == "ilerleme_yok"
    assert e2_hizli(pos(high=100.3), snap(bid=100.0), ctx(ts=1_800_000)) is None
    assert e2_hizli(pos(), snap(bid=97.5), ctx(ts=1000)) == "felaket_stop"


def test_e4_breakeven_after_60bp_peak():
    assert e4_sikilasan(pos(high=100.7), snap(bid=100.2), ctx(ts=60_000)) == "basabas"
    assert e4_sikilasan(pos(high=100.7), snap(bid=100.5), ctx(ts=60_000)) is None


def test_e5_exits_alt_on_btc_shock_but_not_btc_itself():
    c = ctx(ts=60_000, btc={"change|5": -0.6})
    assert e5_btc_sok(pos(), snap(), c) == "btc_sok_cikis"
    assert e5_btc_sok(pos(sym="BINANCE:BTCUSDT"), snap(), c) is None


def test_spread_bp():
    assert round(spread_bp({"bid": 99.99, "ask": 100.01})) == 2
    assert spread_bp({"bid": None, "ask": 1}) is None


def test_every_variant_points_to_known_entry_and_exit():
    for g, e, veto in VARIANTS.values():
        assert g in ENTRIES and e in EXITS and isinstance(veto, bool)


def test_b2_set_is_registered_and_old_variants_unchanged():
    from lab.strategies import BROKER
    assert VARIANTS["V01"] == ("G0", "E0", False) and BROKER("V01") == "B1"
    assert [v for v in VARIANTS if BROKER(v) == "B2"][:6] == ["V13", "V14", "V15", "V16", "V17", "V18"]
