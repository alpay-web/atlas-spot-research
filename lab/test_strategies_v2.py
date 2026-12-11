import random

from lab.broker import Position
from lab.strategies import BROKER, ENTRIES, EXITS, VARIANTS


def ctx(ts=0):
    return {"ts": ts, "utc_hour": 12, "btc": None, "rng": random.Random(1)}


def pos(entry=100.0, ts=0):
    return Position("BINANCE:XUSDT", ts, entry, 0.5, 50, ts, entry, entry, entry)


def trend_pullback(**kw):
    s = {"close": 102, "bid": 101.99, "ask": 102.0, "EMA9|60": 101, "EMA21|60": 100, "RSI|15": 42,
         "RSI|60": 58, "change|5": 0.1}
    s.update(kw)
    return s


def test_g3_buys_pullback_inside_hourly_uptrend():
    g3 = ENTRIES["G3"]
    assert g3(trend_pullback(), ctx())
    assert not g3(trend_pullback(**{"RSI|15": 60}), ctx())          # geri çekilme yok
    assert not g3(trend_pullback(**{"EMA9|60": 99}), ctx())         # saatlik trend yok
    assert not g3(trend_pullback(**{"change|5": -0.2}), ctx())      # hâlâ düşüyor
    assert not g3(trend_pullback(close=99), ctx())                  # saatlik EMA21 altına kırılmış


def test_g4_buys_oversold_below_lower_band_unless_4h_collapsing():
    g4 = ENTRIES["G4"]
    s = {"close": 95, "bid": 94.99, "ask": 95, "BB.lower|15": 96, "BB.upper|15": 104, "RSI|15": 25, "RSI|240": 45}
    assert g4(s, ctx())
    assert not g4({**s, "RSI|15": 35}, ctx())
    assert not g4({**s, "RSI|240": 30}, ctx())


def test_e6_takes_profit_at_band_middle_and_has_stops():
    e6 = EXITS["E6"]
    s = {"bid": 100.0, "BB.lower|15": 96, "BB.upper|15": 104}
    assert e6(pos(entry=97), s, ctx(ts=60_000)) == "orta_bant"
    assert e6(pos(entry=99), {**s, "bid": 99.5}, ctx(ts=60_000)) is None
    assert e6(pos(entry=100), {**s, "bid": 97.4}, ctx(ts=60_000)) == "felaket_stop"
    assert e6(pos(entry=99), {**s, "bid": 99.5}, ctx(ts=7_200_000)) == "zaman_siniri"


def test_new_set_registered_on_b2():
    assert {v: VARIANTS[v] for v in ["V19", "V20", "V21", "V22"]} == {
        "V19": ("G3", "E4", True), "V20": ("G3", "E5", True), "V21": ("G4", "E6", True), "V22": ("G4", "E6", False)}
    assert all(BROKER(v) == "B2" for v in ["V19", "V20", "V21", "V22"])


def test_e7_ignores_15m_ema_cross_but_keeps_stops_and_trailing():
    e7 = EXITS["E7"]
    s = {"bid": 100.0, "EMA9|15": 99, "EMA21|15": 100}          # 15m kesişim aşağı: E4 çıkardı, E7 çıkarmaz
    assert EXITS["E4"](pos(), s, ctx(ts=60_000)) == "sinyal_bozuldu"
    assert e7(pos(), s, ctx(ts=60_000)) is None
    assert e7(pos(), {**s, "bid": 97.4}, ctx(ts=60_000)) == "felaket_stop"
    p = pos()
    p.high = 100.7
    assert e7(p, {**s, "bid": 100.2}, ctx(ts=60_000)) == "basabas"


def test_v23_registered():
    assert VARIANTS["V23"] == ("G3", "E7", True) and BROKER("V23") == "B2"


def test_e8_uses_min_of_bid_and_last_price_so_it_sees_crashes():
    e8 = EXITS["E8"]
    s = {"bid": 100.0, "close": 97.4, "EMA9|15": 101, "EMA21|15": 100}   # bid bayat, son fiyat çökmüş
    assert EXITS["E5"](pos(), s, ctx(ts=60_000)) is None
    assert e8(pos(), s, ctx(ts=60_000)) == "felaket_stop"
    assert e8(pos(), {**s, "close": None}, ctx(ts=60_000)) is None


def test_v24_registered():
    assert VARIANTS["V24"] == ("G1", "E8", True) and BROKER("V24") == "B2"
