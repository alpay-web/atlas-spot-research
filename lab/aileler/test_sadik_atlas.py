"""Sadık ATLAS testleri. Bilinen değer testleri yalnız stdlib ister; ATLAS kaynağıyla birebir karşılaştırma
testleri pandas ve atlas.py varsa çalışır (yoksa atlanır)."""
import ast
import json
import math
import os
import random
import time
import typing

import pytest

from lab.aileler import sadik_atlas as sa
from lab.aileler.sadik_atlas import Ayarlar, BarDeposu, SadikAtlas
from lab.broker import Position

ATLAS_PY = os.environ.get("ATLAS_PY", "/home/claude/atlas/src/atlas.py")
H = 3_600_000


# ---------------------------------------------------------------- yardımcılar
def seri(n, seed=1, drift=0.0, vol=0.01, p0=100.0):
    """Rastgele OHLCV barları [t, o, h, l, c, v]."""
    r = random.Random(seed)
    bars, c = [], p0
    for i in range(n):
        o = c
        c = o * (1 + drift + r.gauss(0, vol))
        h = max(o, c) * (1 + abs(r.gauss(0, vol / 2)))
        lo = min(o, c) * (1 - abs(r.gauss(0, vol / 2)))
        bars.append([i, o, h, lo, c, r.uniform(50, 150)])
    return bars


def pos(sym="X", entry=100.0, ts=0):
    return Position(sym, ts, entry, 0.5, 50, ts, entry, entry, entry)


# ---------------------------------------------------------------- bilinen değerler
def test_sma_rsi_known_values():
    # 14 artış 1 düşüş: SMA yöntemi -> 100 - 100/(1 + 14/1) = 93.333...
    closes = [float(i) for i in range(15)] + [14.0 - 1.0 * 1]
    r = sa.rsi_sma(closes)
    assert r[13] is None and r[14] == pytest.approx(100.0, abs=1e-6)
    assert r[15] == pytest.approx(100 - 100 / (1 + 13 / 1), rel=1e-9)   # 13 artış, 1 düşüş / 14


def test_ema_matches_recursive_definition():
    e = sa.ema([1.0, 2.0, 3.0], 3)            # alpha = 0.5
    assert e == [1.0, 1.5, 2.25]
    assert sa.ema([1.0, 2.0, 3.0], 3, 3) == [None, None, 2.25]


def test_bollinger_uses_sample_std():
    _, up, _lo = sa.bollinger([1.0, 2.0, 3.0, 4.0], n=4)
    assert up[-1] == pytest.approx(2.5 + 2 * (5 / 3) ** 0.5)


def test_score_formula_saturates_on_steady_uptrend():
    b = seri(120, drift=0.01, vol=0.002)
    sk = sa.atlas_skor(b, b, b, Ayarlar())
    assert sk["score"] >= 80 and sk["rsi"]["15m"] > 95
    assert sk["gate"] == "RSI_OVERBOUGHT_BLOCK"         # 15m RSI tavanı 95
    assert sa.atlas_skor(b, b, b, Ayarlar(rsi_kapilari=False))["gate"] in {"ENTER", "MOM_BLOCK", "CANDLE_v2_BLOCK",
                                                                          "DIV_BLOCK", "STM_BLOCK", "VOL_BLOCK"}


def test_missing_volume_is_neutral():
    b = seri(60, seed=3)
    nov = [x[:5] + [None] for x in b]
    p = sa.tf_parcalari(nov)
    assert p["vol_ratio"] == 1.0 and p["hacim_notr"]
    assert p["vol_boost"] == pytest.approx(0.3 + 0.7 * (0.5 / 1.5))
    assert not sa.hacim_baskisi(nov)
    assert sa.atlas_skor(nov, nov, nov, Ayarlar())["hacim_notr"] == ["15m", "1h"]


def test_candle_three_black_crows_blocks():
    bars = [[0, 10, 10.2, 9.9, 10.1, 1], [1, 10.1, 10.3, 10, 10.2, 1],
            [2, 10.2, 10.25, 9.6, 9.7, 1], [3, 9.65, 9.7, 9.3, 9.4, 1], [4, 9.35, 9.4, 9.0, 9.1, 1]]
    blk, info = sa.mum_blok(bars)
    assert blk and info["pattern"] == "THREE_BLACK_CROWS"


def test_stm_block_threshold():
    assert sa.stm_blok([100.0] * 7 + [100.0, 98.9])
    assert not sa.stm_blok([100.0] * 7 + [100.0, 99.5])


# ---------------------------------------------------------------- bar deposu
def test_bar_store_builds_ohlc_and_drops_first_partial_bar():
    d = BarDeposu()
    t = 5 * 60_000
    d.guncelle("X", 10_000, 1.0)                 # ilk (eksik) bar
    assert d.bars("X", "5m") == []
    for k, px in enumerate([2.0, 3.0, 1.5, 2.5]):
        d.guncelle("X", t + k * 10_000, px, {"5m": 10 + k})
    d.guncelle("X", 2 * t, 4.0)
    b = d.bars("X", "5m")
    assert b[0] == [t, 2.0, 3.0, 1.5, 2.5, 13] and b[1][0] == 2 * t and len(b) == 2
    d.guncelle("X", t, 9.0)                      # sırası bozuk görüntü yok sayılır
    assert d.bars("X", "5m")[-1][4] == 4.0


def test_bar_store_is_capped_and_json_round_trips():
    d = BarDeposu(max_bar=10)
    for i in range(40):
        d.guncelle("X", i * 300_000 + 1, 1.0 + i)
    assert len(d.bars("X", "5m")) == 10
    e = BarDeposu()
    e.load(json.loads(json.dumps(d.state())))
    assert e.bars("X", "5m") == d.bars("X", "5m")


# ---------------------------------------------------------------- strateji: ısınma, kapılar, yönetim
def _isit(st, sym="X", drift=0.0):
    """Her TF'ye doğrudan bar yerleştirir (testler için)."""
    for tf, ms in sa.TF_MS.items():
        b = seri(60, seed=list(sa.TF_MS).index(tf) + 11, drift=drift)
        st.bars.d.setdefault(sym, {})[tf] = {"kapali": [[i * ms] + x[1:] for i, x in enumerate(b[:-1])],
                                            "acik": [59 * ms] + b[-1][1:], "eksik": False}


def test_no_entry_before_warmup():
    st = SadikAtlas(False)
    st.on_snapshot(0, {"X": {"close": 1.0}})
    assert not st.entry("X", {"close": 1.0, "ask": 1.0}, {"ts": 0})
    assert st.last_reason("X")["kapi"] == "ISINMA"


def test_entry_path_with_chase_guard(monkeypatch):
    st = SadikAtlas(False)
    _isit(st)
    monkeypatch.setattr(SadikAtlas, "_degerlendir", lambda self, s: (True, "SINYAL", None))
    T = 10 * H
    assert not st.entry("X", {"close": 100.0, "ask": 100.0}, {"ts": T})
    assert st.last_reason("X")["kapi"] == "KOVALAMA_TEYIDI"
    assert st.entry("X", {"close": 100.1, "ask": 100.15}, {"ts": T + 10_000})          # <= %0,2
    st2 = SadikAtlas(False)
    _isit(st2)
    st2.entry("X", {"close": 100.0, "ask": 100.0}, {"ts": T})
    assert not st2.entry("X", {"close": 100.3, "ask": 100.3}, {"ts": T + 10_000})       # kaçtı
    assert st2.last_reason("X")["kapi"] == "KOVALAMA"


def test_late_entry_brake_v26(monkeypatch):
    st = SadikAtlas(True)
    assert st.a.skor_tavani == 88 and SadikAtlas(False).a.skor_tavani is None
    _isit(st)
    fake = {"score": 90, "action": "ENTER", "gate": "ENTER", "thresholds": {}, "breakdown": {},
            "rsi": {"15m": 80, "1h": 72, "4h": 60}, "hacim_notr": [], "macd_hist": 1, "macd_hist_prev": 0}
    monkeypatch.setattr(sa, "atlas_skor", lambda *a: fake)
    assert st._degerlendir("X")[1] == "GEC_GIRIS_FRENI"


def test_cooldown_and_loss_cooldown():
    st = SadikAtlas(False)
    st.son_islem["X"] = 0
    assert st._yonetim("X", 30_000) == "COOLDOWN"
    assert st._yonetim("X", 61_000) is None
    st.on_exit("X", 100_000, 99.0, -0.2)          # %-0,4 -> 300 s
    assert st.kayip_cd["X"] == 100_000 + 300_000
    st.on_exit("Y", 0, 99.0, -0.4)                # %-0,8 -> 600 s
    st.on_exit("Z", 0, 99.0, -0.6)                # %-1,2 -> 900 s
    assert st.kayip_cd["Y"] == 600_000 and st.kayip_cd["Z"] == 900_000
    st.on_exit("W", 0, 101.0, 0.5)
    assert "W" not in st.kayip_cd


def test_kill_switch_global_pause_after_five_losses():
    st = SadikAtlas(False)
    for i in range(5):
        st.on_exit(f"S{i}", i, 1.0, -0.1)
    assert st._kill_switch("Q", 1000) == "KILL_SWITCH_TRIGGER"
    assert st._kill_switch("Q", 1000 + 59 * 60_000) == "KILL_SWITCH_PAUSED"
    assert st._kill_switch("Q", 1000 + 60 * 60_000) is None        # 5 dk pause sonrası serbest pencere


def test_kill_switch_coin_after_three_losses():
    st = SadikAtlas(False)
    for i in range(3):
        st.on_exit("X", i, 1.0, -0.1)
    assert st._kill_switch("X", 10) == "KILL_SWITCH_COIN_TRIGGER"
    assert st._kill_switch("X", 10 + 29 * 60_000) == "KILL_SWITCH_COIN"
    assert st._kill_switch("X", 10 + 31 * 60_000) == "KILL_SWITCH_COIN_TRIGGER"   # ATLAS'taki gibi fiilen kalıcı
    assert st._kill_switch("Y", 10) is None


def test_trailing_stop_uses_min_bid_close_and_hwm_from_close():
    st = SadikAtlas(False)
    p = pos()
    assert st.exit(p, {"bid": 100.5, "close": 102.0}, {"ts": 1}) is None   # hwm 102
    assert st.exit(p, {"bid": 101.5, "close": 100.97}, {"ts": 2}) == "ATLAS_IZ_SUREN"   # 102*0.99=100.98


def test_lwm_blocks_normal_buy_until_upside_or_low_score():
    st = SadikAtlas(False)
    st.skor["X"] = 80
    st.cikis_sebebi["X"] = "ATLAS_IZ_SUREN"
    st.on_exit("X", 0, 100.0, -0.5)
    assert st._lwm_aktif("X") and st._yonetim("X", 10**9) == "LWM_TAKIP"
    st._lwm_guncelle("X", 102.0)
    assert st._lwm_aktif("X")
    st._lwm_guncelle("X", 102.5)                   # çıkış x 1,025: tren kaçtı
    assert not st._lwm_aktif("X")
    st.lwm.clear()
    st.on_exit("Y", 0, 100.0, -0.5, reason="ATLAS_IZ_SUREN")      # skor yok -> 50 -> takip başlar
    assert st._lwm_aktif("Y")
    st.skor["Y"] = 49
    st._lwm_guncelle("Y", 100.0)
    assert not st._lwm_aktif("Y")


def test_lwm_not_started_after_score_exit():
    st = SadikAtlas(False)
    st.on_exit("X", 0, 100.0, -0.5, reason="ATLAS_SKOR_CIKIS")
    assert not st._lwm_aktif("X")


def test_lwm_reentry_requires_drop_bounce_and_signal():
    st = SadikAtlas(False)
    st.skor["X"] = 70
    st.on_exit("X", 0, 100.0, -0.5, reason="ATLAS_IZ_SUREN")
    for px in [99.0, 97.4, 97.0, 96.0]:
        assert not st._lwm_guncelle("X", px)
    assert st.lwm["X"]["status"] == "tracking_lwm"
    assert st._lwm_guncelle("X", 96.97)            # 96 x 1,01
    assert st._lwm_yeniden_giris("X", 10**9) == "LWM_UI_SINYAL_YOK"
    st.sinyal["X"] = True
    assert st._lwm_yeniden_giris("X", 10**9) == "GIRIS"
    assert st.lwm["X"]["status"] == "waiting_drop" and st.lwm["X"]["count"] == 1


def test_state_round_trip_through_json():
    st = SadikAtlas(True)
    _isit(st)
    st.on_exit("X", 5, 1.0, -0.3, reason="ATLAS_IZ_SUREN")
    st2 = SadikAtlas(True)
    st2.load(json.loads(json.dumps(st.state())))
    assert json.loads(json.dumps(st2.state())) == json.loads(json.dumps(st.state()))
    assert st2.isindi("X")


def test_settings_are_atlas_defaults():
    a = Ayarlar()
    assert (a.giris_esigi, a.cikis_esigi, a.panik_esigi, a.rsi15_min, a.rsi15_max, a.rsi1h_min, a.rsi4h_min) == \
        (80, 75, 50, 75, 95, 70, 55)
    assert (a.w15m, a.w1h, a.w4h, a.iz_suren_pct, a.cooldown_sn, a.ks_ardisik) == (0.3, 0.4, 0.3, 1.0, 60, 5)
    assert Ayarlar.from_dict(json.loads(json.dumps(a.__dict__))) == a


# ---------------------------------------------------------------- ATLAS kaynağıyla birebir karşılaştırma
@pytest.fixture(scope="module")
def atlas():
    pd = pytest.importorskip("pandas")
    np = pytest.importorskip("numpy")
    if not os.path.exists(ATLAS_PY):
        pytest.skip("atlas.py yok")
    with open(ATLAS_PY, encoding="utf-8") as f:
        src = f.read()
    want = {"_rsi", "_atr", "_dmi_adx", "_clamp", "_ema", "_sma", "_bollinger_bands", "_calculate_tf_score_parts",
            "atlas_score_mtf", "detect_rsi_divergence_leading", "detect_volume_spike_leading",
            "detect_short_term_momentum_leading", "detect_candle_patterns_v2", "get_candle_block_v2", "ema",
            "detect_market_regime", "find_swing_points_smc", "find_order_blocks", "find_bos",
            "find_liquidity_sweeps", "get_smc_signal", "check_smart_exit", "detect_volume_climax",
            "find_supply_zones", "detect_rsi_divergence"}

    class St:
        session_state: typing.ClassVar[dict] = {"include_open_candle": True, "rsi_method": "sma", "bar_sync_mode": False,
                         "min_bars_mode": "Standart (50/50/50)", "adx_threshold": 25}

    ns = {"pd": pd, "np": np, "random": random, "st": St, "Optional": typing.Optional, "Dict": dict, "List": list,
          "Tuple": tuple, "time": time, "_append_log_txt": lambda *a: None, "_is_shadow_trading_enabled": lambda: False,
          "log_shadow_trade": lambda *a: None}
    for node in ast.parse(src).body:                       # son tanım kazanır (Python gibi)
        if isinstance(node, ast.FunctionDef) and node.name in want:
            exec(compile(ast.Module([node], []), ATLAS_PY, "exec"), ns)  # noqa: S102  yerel ATLAS kaynağı, test
    ns["pd"] = pd
    return ns


def _df(pd, bars):
    return pd.DataFrame([b[1:6] for b in bars], columns=["open", "high", "low", "close", "volume"])


def test_indicators_match_atlas_pandas(atlas):
    pd = atlas["pd"]
    for seed in range(20):
        b = seri(150, seed=seed, drift=random.Random(seed).uniform(-0.005, 0.01))
        df = _df(pd, b)
        c = [x[4] for x in b]
        ref = atlas["_rsi"](df["close"], 14, method="sma").tolist()
        mine = sa.rsi_sma(c)
        for x, y in zip(mine, ref):
            assert (x is None and math.isnan(y)) or x == pytest.approx(y, rel=1e-9, abs=1e-9)
        p, _m, a = atlas["_dmi_adx"](df, 14)
        p2, _m2, a2 = sa.dmi_adx([x[2] for x in b], [x[3] for x in b], c)
        assert a2[-1] == pytest.approx(a.iloc[-1], rel=1e-9) and p2[-1] == pytest.approx(p.iloc[-1], rel=1e-9)
        assert sa.atr([x[2] for x in b], [x[3] for x in b], c)[-1] == pytest.approx(atlas["_atr"](df).iloc[-1])
        parts = atlas["_calculate_tf_score_parts"](df, rsi_method="sma")
        mp = sa.tf_parcalari(b)
        for k in ("trend_up", "ema_spread", "rsi_bull", "bb_strength", "vol_boost", "adx_strength", "di_bias",
                  "rsi_direction"):
            assert mp[k] == pytest.approx(parts[k], rel=1e-9, abs=1e-12), k


def test_full_score_engine_matches_atlas(atlas):
    pd = atlas["pd"]
    hits = set()
    for seed in range(120):
        r = random.Random(seed)
        d = r.choice([0.0, 0.004, 0.008, 0.015, -0.004])
        tfs = {iv: seri(r.randint(55, 150), seed=seed * 7 + k, drift=d * r.uniform(0.5, 1.5), vol=r.uniform(.003, .02))
               for k, iv in enumerate(["15m", "1h", "4h"])}
        atlas["fetch_klines"] = lambda ex, sym, iv, limit, intrabar=None, t=tfs: _df(pd, t[iv])
        ref = atlas["atlas_score_mtf"]("b", "X", w15m=0.3, w1h=0.4, w4h=0.3, enter_base=80, exit_base=75, panic=50,
                                       hold_floor=60, enter_rsi_15m_min=75, enter_rsi_15m_max=95,
                                       enter_rsi_1h_min=70, enter_rsi_4h_min=55)
        mine = sa.atlas_skor(tfs["15m"], tfs["1h"], tfs["4h"], Ayarlar())
        assert mine["score"] == ref["score"], seed
        assert mine["action"] == ref["action"], seed
        prefix = {"PANIC_EXIT": "PANIC", "HOLD": "HOLD"}.get(mine["gate"], mine["gate"])
        assert ref["reason"].startswith(prefix + ":"), (seed, ref["reason"])
        assert mine["macd_hist"] == pytest.approx(ref["raw_data"]["1h"]["macd_hist"], abs=1e-9)
        hits.add(mine["gate"])
    assert {"EXIT", "HOLD"} <= hits and len(hits) >= 4, hits


def test_regime_smc_smart_exit_candle_match_atlas(atlas):
    pd = atlas["pd"]
    settings = {"rsi_method": "sma", "rsi_climax": 97, "rsi_danger": 85, "rsi_warning": 90, "bb_exit_pct": 5.0,
                "volume_climax_mult": 5.0, "volume_climax_auto": True}
    smc_seen, se_seen = set(), set()
    for seed in range(150):
        r = random.Random(seed)
        b = seri(r.randint(60, 150), seed=seed, drift=r.choice([0, .003, .01, -.004, .02]), vol=r.uniform(.002, .02))
        if seed % 5 == 0:                                   # hacim kliması fırsatı
            b[-1][5] *= 10
            b[-1][2] *= 1.05
        df = _df(pd, b)
        assert sa.rejim(b) == pytest.approx(atlas["detect_market_regime"](df, return_adx=True, adx_threshold=25))
        ref = atlas["get_smc_signal"](df, lookback=72, min_strength=1)["signal"]
        assert sa.smc_sinyal(b) == ref, seed
        smc_seen.add(ref)
        res = atlas["check_smart_exit"](df, {}, settings)
        auto = res.get("exit_type") if res.get("urgency") in ("CRITICAL", "HIGH") and res.get("action") == "HARD_EXIT" \
            else None
        assert sa.smart_exit(b, Ayarlar()) == auto, (seed, res)
        se_seen.add(auto)
        blk, info = atlas["get_candle_block_v2"](df, min_strength=0.5, min_tier=3, volume_mult=1.5)
        mblk, minfo = sa.mum_blok(b)
        assert mblk == blk, seed
        if info["direction"] == "BEARISH":
            assert (minfo["pattern"], minfo["tier"]) == (info["pattern"], info["tier"]), seed
            assert minfo["strength"] == pytest.approx(info["strength"]), seed
    assert {"BUY", "SELL"} <= smc_seen and len(se_seen) >= 2, (smc_seen, se_seen)


# ---------------------------------------------------------------- deneysel bileşenler
def test_mom_z_known_value():
    closes = [100.0 * (1.01 if i % 2 else 0.99) ** 0 for i in range(10)]
    assert sa.mom_z(closes) is None                       # veri yetersiz
    r = random.Random(5)
    c = [100.0]
    for _ in range(60):
        c.append(c[-1] * (1 + r.gauss(0.002, 0.01)))
    lr = [math.log(c[i] / c[i - 1]) for i in range(len(c) - 48, len(c))]
    m = sum(lr) / 48
    sd = (sum((x - m) ** 2 for x in lr) / 47) ** 0.5
    assert sa.mom_z(c) == pytest.approx(math.log(c[-1] / c[-13]) / (sd * 12 ** 0.5))


def test_wilder_rsi_matches_atlas(atlas):
    pd = atlas["pd"]
    for seed in range(10):
        b = seri(120, seed=seed, drift=0.003)
        ref = atlas["_rsi"](_df(pd, b)["close"], 14, method="wilder").tolist()
        for x, y in zip(sa.rsi_wilder([x[4] for x in b]), ref):
            assert (x is None and math.isnan(y)) or x == pytest.approx(y, rel=1e-9)


def test_atr_chandelier_stop():
    st = SadikAtlas(False, Ayarlar(iz_suren_pct=None, atr_stop_kat=3.0))
    _isit(st)
    b = st.bars.bars("X", "15m")
    at = sa.atr([x[2] for x in b], [x[3] for x in b], [x[4] for x in b])[-1]
    p = pos(entry=100.0)
    st.son_cikis_deg["X"] = 0                              # skor değerlendirmesi bu testte devre dışı
    assert st.exit(p, {"bid": 100.0 - 2.9 * at, "close": 100.0}, {"ts": 1}) is None
    assert st.exit(p, {"bid": 100.0 - 3.1 * at, "close": 100.0}, {"ts": 2}) == "ATR_IZ_SUREN"


def test_time_stop_and_no_trailing():
    st = SadikAtlas(False, Ayarlar(**sa.DENEYSEL["XC_skor_zaman"]))
    p = pos(entry=100.0)
    assert st.exit(p, {"bid": 90.0, "close": 90.0}, {"ts": 1}) is None          # iz süren stop kapalı
    assert st.exit(p, {"bid": 90.0, "close": 90.0}, {"ts": 240 * 60_000}) == "ZAMAN_STOPU"


def test_mom_z_gate_blocks(monkeypatch):
    st = SadikAtlas(False, Ayarlar(rsi_kapilari=False, mom_z_min=2.0))
    _isit(st)
    fake = {"score": 85, "action": "ENTER", "gate": "ENTER", "thresholds": {}, "breakdown": {},
            "rsi": {"15m": 60, "1h": 60, "4h": 60}, "hacim_notr": [], "macd_hist": 1, "macd_hist_prev": 0}
    monkeypatch.setattr(sa, "atlas_skor", lambda *a: fake)
    monkeypatch.setattr(sa, "mom_z", lambda c: 1.5)
    assert st._degerlendir("X")[1] == "MOM_Z_BLOCK"


def test_lwm_without_ui_signal_filter_reenters():
    st = SadikAtlas(False, Ayarlar(lwm_ui_sinyal=False))
    st.skor["X"] = 60
    st.on_exit("X", 0, 100.0, -0.5, reason="ATLAS_IZ_SUREN")
    for px in [97.0, 96.0, 96.0, 96.0]:
        st._lwm_guncelle("X", px)
    assert st._lwm_guncelle("X", 97.0) and st._lwm_yeniden_giris("X", 10**9) == "GIRIS"


def test_all_experimental_sets_construct():
    for ad in sa.DENEYSEL:
        assert isinstance(sa.deneysel(ad), SadikAtlas)


def test_score_exit_in_downtrend():
    st = SadikAtlas(False)
    _isit(st, drift=-0.01)
    assert st.exit(pos(entry=1e-9), {"bid": 1.0, "close": 1.0}, {"ts": 10**9}) == "ATLAS_SKOR_CIKIS"


def test_shared_store_is_idempotent_and_not_in_state():
    d = BarDeposu()
    a, b = SadikAtlas(False, depo=d), SadikAtlas(True, depo=d)
    a.on_snapshot(1, {"X": {"close": 1.0}})                 # ilk (eksik) bar
    for k in range(5):
        snap = {"X": {"close": 1.0 + k, "volume|5": float(k)}}
        a.on_snapshot(300_000 + k * 10_000, snap)
        b.on_snapshot(300_000 + k * 10_000, snap)
    a.on_snapshot(600_000, {"X": {"close": 9.0}})
    assert d.bars("X", "5m")[0] == [300_000, 1.0, 5.0, 1.0, 5.0, 4.0]
    assert "bars" not in a.state() and "bars" in SadikAtlas(False).state()
