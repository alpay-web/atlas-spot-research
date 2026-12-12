"""lab/aileler/ogrenen.py testleri: X1 çevrimiçi meta-filtre, X2 Thompson/Hedge dağıtıcı, X6 ACI stop/hedef.

Hepsi sentetik, canlı akış benzeri veriyle; geçmiş piyasa verisi yok. Hypothesis varsa özellik testleri de koşar.
"""
import ast
import json
import math
import os
import random

import pytest

from lab.aileler import ogrenen as og
from lab.aileler.ogrenen import (
    OZELLIKLER,
    ACIStop,
    BarrierLabeler,
    MetaFiltre,
    OnlineLogit,
    OzellikKurucu,
    ThompsonHedge,
    VolTakip,
)
from lab.broker import Position

try:
    from hypothesis import given, settings
    from hypothesis import strategies as st
    HAS_HYP = True
except ImportError:  # Mac ortamında yoksa özellik testleri atlanır
    HAS_HYP = False

DK = 60_000
SYM = "BINANCE:XUSDT"


def q(px, spread=0.0, **kw):
    """Tek parite görüntüsü: close=px, bid/ask yarı spread ile."""
    s = {"close": px, "bid": px * (1 - spread / 2), "ask": px * (1 + spread / 2)}
    s.update(kw)
    return s


def roundtrip(obj, cls, **kw):
    st_ = json.loads(json.dumps(obj.state()))
    yeni = cls(**kw)
    yeni.load(st_)
    return yeni


# ---------------------------------------------------------------- modül güvenliği
def test_module_uses_only_stdlib_and_no_network():
    with open(og.__file__) as f:
        src = f.read()
    tree = ast.parse(src)
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            mods.add((n.module or "").split(".")[0])
    assert mods <= {"math", "random", "bisect", "copy", "lab", "__future__"}, mods
    for kotu in ("urllib", "requests", "socket", "http", "binance", "api_key"):
        assert kotu not in src


def test_registered_hyperparameters_match_research_doc():
    # deneysel_yontemler.md §3, §4, §5, §9.1, §13 — değişirse yeni varyant
    assert og.X1_BARIYER == 0.006 and og.X1_UFUK_MS == 30 * DK and og.X1_ESIK == 0.70
    assert og.X1_ADAY_ADIM_MS == 15 * DK and og.X1_ISINMA == 2000
    assert og.X1_LR == 0.01 and og.X1_L2 == 0.001
    assert og.X2_ONSEL_STD == 0.5 and og.X2_GURULTU_STD == 1.0 and og.X2_INDIRIM == 0.99 and og.X2_ETA == 1.0
    assert og.X6_ALFA == 0.10 and og.X6_GAMMA == 0.005 and og.X6_ISINMA == 200
    assert og.X6_YEDEK_STOP == 0.025 and og.X6_YEDEK_AKTIVASYON == 0.008 and og.X6_UFUK_MS == 60 * DK


# ---------------------------------------------------------------- OnlineLogit
def _ayrilabilir(rng, n):
    for _ in range(n):
        x = [rng.gauss(0, 1), rng.gauss(0, 3) + 10, rng.gauss(0, 1)]   # 2. özellik ölçeksiz ve kaymış
        y = 1 if (x[0] + (x[1] - 10) / 3) > 0 else 0                   # 3. özellik gürültü
        yield x, y


def test_logit_learns_separable_stream_prequentially():
    rng = random.Random(3)
    m = OnlineLogit(3)
    dogru = []
    for x, y in _ayrilabilir(rng, 4000):
        p = m.predict_proba(x)          # önce tahmin
        dogru.append((p >= 0.5) == (y == 1))
        m.learn(x, y)                   # sonra öğren
    assert m.n_ogrenilen == 4000
    assert sum(dogru[-1000:]) / 1000 > 0.9
    assert sum(dogru[:50]) / 50 < sum(dogru[-1000:]) / 1000   # öğrenme gerçekten olmuş
    assert m.predict_proba([2, 16, 0]) > 0.8 and m.predict_proba([-2, 4, 0]) < 0.2


def test_logit_untrained_is_neutral_and_missing_features_are_neutral():
    m = OnlineLogit(3)
    assert m.predict_proba([1, 2, 3]) == pytest.approx(0.5)
    m.learn([1.0, None, float("nan")], 1)
    m.learn([3.0, None, 2.0], 0)
    p = m.predict_proba([None, None, None])
    assert 0 < p < 1
    assert m.ortalama[1] == 0 and m.say[1] == 0   # eksik değer standartlaştırıcıyı güncellemez


def test_logit_adagrad_option_also_learns():
    rng = random.Random(4)
    m = OnlineLogit(3, lr=0.1, optimizer="adagrad")                # AdaGrad ayrı varyant olur; River varsayılanı 0,1
    for x, y in _ayrilabilir(rng, 3000):
        m.learn(x, y)
    assert m.predict_proba([2, 16, 0]) > 0.8


def test_logit_extreme_inputs_do_not_overflow():
    m = OnlineLogit(1)
    m.learn([0.0], 0)
    m.learn([1.0], 1)
    for v in (1e300, -1e300):
        p = m.predict_proba([v])
        assert 0 <= p <= 1 and not math.isnan(p)


def test_logit_state_roundtrip():
    rng = random.Random(5)
    m = OnlineLogit(3, lr=0.05, l2=0.01, optimizer="adagrad")
    for x, y in _ayrilabilir(rng, 300):
        m.learn(x, y)
    m2 = roundtrip(m, OnlineLogit, n=3)
    assert (m2.lr, m2.l2, m2.optimizer) == (0.05, 0.01, "adagrad")
    for x, _ in _ayrilabilir(random.Random(6), 20):
        assert m2.predict_proba(x) == m.predict_proba(x)


# ---------------------------------------------------------------- BarrierLabeler
def _yol(lab, t0, fiyatlar, adim=DK, sym=SYM):
    """t0'dan sonra her adımda bir görüntü; dönen etiketleri toplar."""
    out = []
    for i, px in enumerate(fiyatlar, start=1):
        out += lab.gozle(t0 + i * adim, {sym: q(px)})
    return out


def test_labeler_upper_barrier_first_gives_one():
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [1.0], entry_px=100.0)
    out = _yol(lab, 0, [100.2, 100.61, 99.0] + [99.0] * 27)
    assert len(out) == 1
    r = out[0]
    assert r["y"] == 1 and r["neden"] == "ust" and r["x"] == [1.0]
    assert r["mae"] == pytest.approx(-0.01) and r["mfe"] == pytest.approx(0.0061)
    assert r["hazir_ts"] == 30 * DK


def test_labeler_lower_barrier_first_gives_zero():
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [], entry_px=100.0)
    out = _yol(lab, 0, [99.5, 99.4, 101.0] + [101.0] * 27)
    assert out[0]["y"] == 0 and out[0]["neden"] == "alt"


def test_labeler_timeout_uses_net_return_after_fees():
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [], entry_px=100.0)
    out = _yol(lab, 0, [100.1] * 30)                       # +%0,1 brüt, komisyon sonrası negatif
    assert out[0]["y"] == 0 and out[0]["neden"] == "sure"
    assert out[0]["r"] == pytest.approx(0.999 ** 2 * 1.001 - 1)
    lab.ekle(10 ** 9, SYM, [], entry_px=100.0)
    out = _yol(lab, 10 ** 9, [100.4] * 30)                  # +%0,4 brüt: net pozitif, bariyere değmedi
    assert out[0]["y"] == 1 and out[0]["neden"] == "sure"


def test_labeler_exit_side_is_conservative_min_bid_close():
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [], entry_px=100.0)
    # close üst bariyeri geçiyor ama bid bayat ve altta: temkinli çıkış fiyatı min(bid, close) dokunmuyor
    out = []
    for i in range(1, 31):
        out += lab.gozle(i * DK, {SYM: {"close": 101.0, "bid": 100.3, "ask": 100.4}})
    assert out[0]["neden"] == "sure" and out[0]["mfe"] == pytest.approx(0.003)


def test_labeler_no_release_before_horizon_even_if_barrier_touched():
    """Sızıntı testi: bariyere 1. dakikada dokunsa bile etiket ufuk dolmadan dışarı çıkmaz."""
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [], entry_px=100.0)
    assert lab.gozle(1 * DK, {SYM: q(101.0)}) == []
    for t in range(2, 30):
        assert lab.gozle(t * DK, {SYM: q(101.0)}) == []
    assert lab.gozle(30 * DK - 1, {SYM: q(101.0)}) == []
    out = lab.gozle(30 * DK, {SYM: q(101.0)})
    assert len(out) == 1 and out[0]["y"] == 1 and lab.acik == 0


def test_labeler_ignores_prices_at_candidate_time_and_after_horizon():
    lab = BarrierLabeler()
    lab.ekle(5 * DK, SYM, [], entry_px=100.0)
    assert lab.gozle(5 * DK, {SYM: q(200.0)}) == []          # aday anının kendisi yol sayılmaz
    assert lab.gozle(5 * DK - 1, {SYM: q(200.0)}) == []      # geri giden zaman yok sayılır
    lab.gozle(6 * DK, {SYM: q(100.0)})
    out = lab.gozle(35 * DK + 1, {SYM: q(200.0)})             # ufuk dışı fiyat etiketi etkilemez
    assert len(out) == 1 and out[0]["mfe"] == 0 and out[0]["neden"] == "sure" and out[0]["y"] == 0


def test_labeler_b2_entry_waits_for_refreshed_quote():
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [], seen=(99.9, 100.1))
    stale = {"close": 100.0, "bid": 99.9, "ask": 100.1}
    lab.gozle(60_000, {SYM: stale})
    assert lab.adaylar[0]["entry_px"] is None                       # kotasyon yenilenmedi
    lab.gozle(120_000, {SYM: {"close": 100.3, "bid": 100.0, "ask": 100.2}})
    assert lab.adaylar[0]["entry_px"] == pytest.approx(100.3)       # alış max(ask, close)
    lab2 = BarrierLabeler()
    lab2.ekle(0, SYM, [], seen=(99.9, 100.1))
    lab2.gozle(180_000, {SYM: stale})                               # 180 sn sonra bayat da olsa dolar
    assert lab2.adaylar[0]["entry_px"] == pytest.approx(100.1)


def test_labeler_drops_candidate_never_filled():
    lab = BarrierLabeler()
    lab.ekle(0, SYM, [])
    out = lab.gozle(31 * DK, {})
    assert out == [] and lab.acik == 0 and lab.dusen == 1


def test_labeler_copies_features_and_state_roundtrip():
    x = [1.0, 2.0]
    lab = BarrierLabeler()
    lab.ekle(0, SYM, x, entry_px=100.0, meta={"p": 0.4})
    x[0] = 99.0                                                   # dışarıdaki değişiklik kaydı bozmamalı
    lab.gozle(DK, {SYM: q(100.7)})
    lab2 = roundtrip(lab, BarrierLabeler)
    out = _yol(lab2, DK, [100.0] * 29)
    assert out[0]["x"] == [1.0, 2.0] and out[0]["y"] == 1 and out[0]["meta"] == {"p": 0.4}


# ---------------------------------------------------------------- OzellikKurucu
def tam_goruntu(**kw):
    s = {"close": 100.0, "bid": 99.99, "ask": 100.01, "change|5": 0.2, "change|15": 0.5, "change|60": 1.0,
         "EMA9|15": 101.0, "EMA21|15": 100.0, "EMA9|60": 100.5, "EMA21|60": 100.0,
         "RSI|15": 60.0, "RSI|60": 65.0, "RSI|240": 55.0, "ADX|15": 20.0, "ADX|60": 30.0,
         "BB.upper|15": 104.0, "BB.lower|15": 96.0, "open|60": 99.0, "close|60": 100.0, "volume|1": 10.0}
    s.update(kw)
    return s


def test_feature_vector_definition():
    fk = OzellikKurucu()
    snaps = {SYM: tam_goruntu(), "BINANCE:YUSDT": tam_goruntu(**{"change|60": -1.0}),
             "BINANCE:BTCUSDT": tam_goruntu(**{"change|60": 0.0, "change|5": -0.1, "change|15": 0.3})}
    ctx = {"ts": 6 * 3_600_000, "btc": snaps["BINANCE:BTCUSDT"]}
    fk.guncelle(ctx["ts"], snaps)
    v = dict(zip(OZELLIKLER, fk.vektor(SYM, snaps[SYM], ctx), strict=True))
    assert len(OZELLIKLER) == 19
    assert v["ema_fark_15"] == pytest.approx(0.01) and v["ema_fark_60"] == pytest.approx(0.005)
    assert v["bb_yuzde_b"] == pytest.approx(0.5)
    assert v["spread_yuzde"] == pytest.approx(0.02, rel=1e-3)
    assert v["btc_change_5"] == -0.1 and v["btc_change_15"] == 0.3
    assert v["kesit_sira_60"] == 1.0                     # en güçlü change|60
    assert v["saat_sin"] == pytest.approx(1.0) and v["saat_cos"] == pytest.approx(0.0, abs=1e-12)
    assert v["hacim_log_oran"] is None and v["tazelik_sn"] is None   # henüz bellek yok


def test_feature_memory_volume_ratio_and_freshness_use_only_past():
    fk = OzellikKurucu()
    for m in range(5):                                          # 5 dakika boyunca hacim 10, close değişmiyor
        fk.guncelle(m * DK, {SYM: tam_goruntu(**{"volume|1": 10.0})})
    s5 = tam_goruntu(**{"volume|1": 40.0, "close": 100.5})
    fk.guncelle(5 * DK, {SYM: s5})
    v = dict(zip(OZELLIKLER, fk.vektor(SYM, s5, {"ts": 5 * DK, "btc": None}), strict=True))
    assert v["hacim_log_oran"] == pytest.approx(math.log(4.0))  # o anki hacim / geçmiş dakikaların EW ortalaması
    assert v["tazelik_sn"] == 0.0                               # close bu turda değişti
    fk.guncelle(5 * DK + 30_000, {SYM: s5})
    v = dict(zip(OZELLIKLER, fk.vektor(SYM, s5, {"ts": 5 * DK + 30_000, "btc": None}), strict=True))
    assert v["tazelik_sn"] == 30.0


# ---------------------------------------------------------------- MetaFiltre (X1)
def _akis(mf, dakika, rng, semboller=("BINANCE:AUSDT", "BINANCE:BUSDT"), adim=DK, t0=0):
    """Rastgele yürüyüş canlı akışı. tur() her adımda; dönen öğrenme kayıtlarını ve tur zamanını toplar."""
    px = {s: 100.0 for s in semboller}
    kayit = []
    for i in range(int(dakika * DK / adim)):
        ts = t0 + i * adim
        snaps = {}
        for s in semboller:
            px[s] *= math.exp(rng.gauss(0, 0.003))
            snaps[s] = tam_goruntu(close=px[s], bid=px[s], ask=px[s])
        out = mf.tur(ts, snaps, {"ts": ts, "btc": None})
        kayit.append((ts, out))
    return kayit


def test_metafiltre_learns_only_after_horizon_prequential_order():
    mf = MetaFiltre(isinma=0)
    kayit = _akis(mf, 120, random.Random(1))
    toplam = 0
    for ts, out in kayit:
        for r in out["ogrenilen"]:
            assert r["ts"] + og.X1_UFUK_MS <= ts            # etiket ufku dolmadan öğrenme yok
            assert r["ts"] < ts
        toplam += len(out["ogrenilen"])
        if ts < og.X1_UFUK_MS:
            assert toplam == 0                                 # ilk 30 dk hiç öğrenme yok
    assert toplam == mf.model.n_ogrenilen > 0
    # 15 dk'da bir, parite başına bir aday: 0,15,...,105 → 8 slot × 2 parite; ufku dolanlar: t0 ≤ 89 dk → 6 slot
    assert mf.aday_sayisi == 16 and mf.model.n_ogrenilen == 12
    assert mf.metrik["n"] == 12


def test_metafiltre_prediction_is_recorded_before_label_and_not_recomputed():
    mf = MetaFiltre(isinma=0)
    _akis(mf, 1, random.Random(2))
    (aday,) = [a for a in mf.etiketleyici.adaylar if a["symbol"] == "BINANCE:AUSDT"]
    p_kayitli = aday["meta"]["p"]
    mf.model.b = 3.0                                   # model sonradan değişse de kayıtlı tahmin değişmez
    kayit = _akis(mf, 40, random.Random(3), t0=DK)
    ogrenilen = [r for _, o in kayit for r in o["ogrenilen"] if r["symbol"] == "BINANCE:AUSDT" and r["ts"] == 0]
    assert ogrenilen and ogrenilen[0]["meta"]["p"] == p_kayitli


def test_metafiltre_warmup_rejects_and_shadows():
    mf = MetaFiltre(isinma=5)
    s = tam_goruntu()
    mf.tur(0, {SYM: s}, {"ts": 0, "btc": None})
    k = mf.karar(SYM, s, {"ts": 0, "btc": None})
    assert k["kabul"] is False and k["dal"] == "isinma" and 0 < k["p"] < 1
    assert mf.golge.acik == 1


def test_metafiltre_threshold_accept_and_reject_both_shadow_labeled():
    s = tam_goruntu()
    ctx = {"ts": 0, "btc": None}
    kabul = MetaFiltre(isinma=0)
    kabul.model.b = 5.0                                 # p ≈ 0,99
    kabul.tur(0, {SYM: s}, ctx)
    assert kabul.karar(SYM, s, ctx)["kabul"] is True
    ret = MetaFiltre(isinma=0)
    ret.model.b = -5.0
    ret.tur(0, {SYM: s}, ctx)
    k = ret.karar(SYM, s, ctx)
    assert k["kabul"] is False and k["dal"] == "ret"
    for mf, dal in ((kabul, "kabul"), (ret, "ret")):
        n_once = mf.model.n_ogrenilen
        sonuc = []
        for i in range(1, 31):
            sonuc += mf.tur(i * DK, {SYM: s}, {"ts": i * DK, "btc": None})["golge"]
        assert len(sonuc) == 1 and sonuc[0]["meta"]["dal"] == dal and sonuc[0]["y"] in (0, 1)
        assert mf.model.n_ogrenilen - n_once == 1        # gölge sinyal adayları modeli eğitmez; yalnız 15 dk adayı


def test_metafiltre_exact_threshold_and_signal_dedupe():
    mf = MetaFiltre(isinma=0)
    mf.model.b = math.log(0.70 / 0.30)                  # p = 0,70 tam eşik → kabul
    s = tam_goruntu()
    ctx = {"ts": 0, "btc": None}
    mf.tur(0, {SYM: s}, ctx)
    assert mf.karar(SYM, s, ctx)["kabul"] is True
    mf.karar(SYM, s, {"ts": 10_000, "btc": None})        # aynı parite, açık gölge varken ikinci kayıt yok
    assert mf.golge.acik == 1


def test_metafiltre_entry_function_wraps_base_signal():
    mf = MetaFiltre(isinma=0, temel=lambda s, ctx: s["RSI|15"] > 50)
    mf.model.b = 5.0
    s = tam_goruntu()
    ctx = {"ts": 0, "btc": None, "symbol": SYM}
    mf.tur(0, {SYM: s}, ctx)
    assert mf.giris(s, ctx) is True
    assert mf.giris({**s, "RSI|15": 40}, ctx) is False   # temel sinyal yoksa model çağrılmaz
    assert mf.golge.acik == 1


def test_metafiltre_state_roundtrip_continues_identically():
    a = MetaFiltre(isinma=0)
    _akis(a, 50, random.Random(9))
    b = roundtrip(a, MetaFiltre, isinma=0)
    ka = _akis(a, 40, random.Random(10), t0=50 * DK)
    kb = _akis(b, 40, random.Random(10), t0=50 * DK)
    assert [len(o["ogrenilen"]) for _, o in ka] == [len(o["ogrenilen"]) for _, o in kb]
    assert a.model.w == b.model.w and a.metrik == b.metrik


def test_metafiltre_beats_base_rate_when_signal_exists():
    """Sentetik dünya: change|5 > 0 iken fiyat sonraki dakikalarda yükseliyor. Model taban oranı yenmeli."""
    rng = random.Random(11)
    mf = MetaFiltre(isinma=0, aday_adim_ms=DK)           # testte daha çok aday için 1 dk adım
    syms = [f"BINANCE:S{i}USDT" for i in range(6)]
    px = {s: 100.0 for s in syms}
    yon = {s: 1 for s in syms}
    for i in range(3000):
        ts = i * DK
        snaps = {}
        for s in syms:
            if i % 30 == 0:
                yon[s] = rng.choice((1, -1))
            px[s] *= math.exp(yon[s] * 0.0006 + rng.gauss(0, 0.0005))
            snaps[s] = tam_goruntu(close=px[s], bid=px[s], ask=px[s], **{"change|5": yon[s] * 0.3 + rng.gauss(0, 0.1)})
        mf.tur(ts, snaps, {"ts": ts, "btc": None})
    m = mf.metrik
    assert m["n"] > 5000
    assert m["logloss_model"] / m["n"] < m["logloss_taban"] / m["n"]


# ---------------------------------------------------------------- ThompsonHedge (X2)
def test_thompson_prior_and_posterior_math():
    th = ThompsonHedge(["V24"], rng=random.Random(0))
    assert th.posterior("V24") == pytest.approx((0.0, 0.5))
    th.guncelle("V24", 1.0)
    mu, sd = th.posterior("V24")
    assert mu == pytest.approx(1.0 / 5.0) and sd == pytest.approx(1 / math.sqrt(5.0))
    assert th.posterior(ThompsonHedge.NAKIT) == (0.0, 0.0)


def test_thompson_discount_bounds_effective_memory():
    th = ThompsonHedge(["A"], rng=random.Random(0))
    for _ in range(2000):
        th.guncelle("A", 0.0)
    assert th.kollar["A"]["n"] == pytest.approx(100.0, rel=1e-6)   # 1/(1-0,99)


def test_thompson_prefers_cash_against_losing_arms():
    rng = random.Random(1)
    th = ThompsonHedge(["V01", "V05", "V08"], rng=random.Random(2))
    for _ in range(150):
        for k in th.kollar:
            th.guncelle(k, rng.gauss(-0.5, 1.0))
    w = th.allocate()
    assert set(w) == {"V01", "V05", "V08", ThompsonHedge.NAKIT}
    assert sum(w.values()) == pytest.approx(1.0)
    assert w[ThompsonHedge.NAKIT] > 0.95
    assert sum(th.karar("V05") for _ in range(500)) < 25


def test_thompson_takes_good_arm_signals():
    rng = random.Random(3)
    th = ThompsonHedge(["KOTU", "IYI"], rng=random.Random(4))
    for _ in range(150):
        th.guncelle("KOTU", rng.gauss(-0.5, 1.0))
        th.guncelle("IYI", rng.gauss(0.6, 1.0))
    assert max(th.allocate(), key=th.allocate().get) == "IYI"
    assert sum(th.karar("IYI") for _ in range(500)) > 450
    assert sum(th.karar("KOTU") for _ in range(500)) == 0


def test_thompson_is_deterministic_with_injected_rng():
    a = ThompsonHedge(["A", "B"], rng=random.Random(7))
    b = ThompsonHedge(["A", "B"], rng=random.Random(7))
    assert [a.ornekle() for _ in range(5)] == [b.ornekle() for _ in range(5)]


def test_trade_update_uses_variant_and_pnl_bp_and_adds_unknown_arm():
    th = ThompsonHedge([], rng=random.Random(0))
    th.islem_guncelle({"variant": "V30", "pnl_bp": -40.0})
    assert th.kollar["V30"]["s"] == pytest.approx(-0.4)            # yüzde birimi
    assert th.karar("YENI") in (True, False) and "YENI" in th.kollar


def test_hedge_mode_weights_and_rule():
    th = ThompsonHedge(["A", "B"], mod="hedge", rng=random.Random(0))
    th.guncelle("A", 1.0)
    th.guncelle("B", -1.0)
    w = th.allocate()
    z = math.exp(1) + math.exp(-1) + 1
    assert w["A"] == pytest.approx(math.e / z) and w[ThompsonHedge.NAKIT] == pytest.approx(1 / z)
    assert th.karar("A") is True and th.karar("B") is False
    th.guncelle("A", -1.5)                                         # indirimli toplam 0,99 - 1,5 < 0 → nakit
    assert th.karar("A") is False


def test_thompson_state_roundtrip():
    th = ThompsonHedge(["A", "B"], mod="hedge", rng=random.Random(0))
    th.guncelle("A", 0.3)
    th2 = roundtrip(th, ThompsonHedge)
    assert th2.kollar == th.kollar and th2.mod == "hedge" and th2.allocate() == th.allocate()


# ---------------------------------------------------------------- VolTakip
def test_voltakip_one_minute_resampling_and_tertiles():
    vt = VolTakip(min_getiri=10)
    syms = {"BINANCE:AUSDT": 0.001, "BINANCE:BUSDT": 0.002, "BINANCE:CUSDT": 0.004}
    px = dict.fromkeys(syms, 100.0)
    for m in range(400):
        for k in range(6):                                          # dakika içinde 6 görüntü: yalnız sonuncusu sayılır
            ts = m * DK + k * 10_000
            snaps = {}
            for s, a in syms.items():
                if k == 5:
                    px[s] *= math.exp(a if m % 2 else -a)
                snaps[s] = {"close": px[s] * (1 + (0.01 if k == 2 else 0))}  # dakika ortası sıçrama yok sayılmalı
            vt.guncelle(ts, snaps)
    for s, a in syms.items():
        assert vt.sigma(s) == pytest.approx(a * math.sqrt(60), rel=0.05)
    assert [vt.dilim(s) for s in syms] == [0, 1, 2]
    assert vt.sigma("BINANCE:YOKUSDT") is None and vt.dilim("BINANCE:YOKUSDT") is None


# ---------------------------------------------------------------- ACIStop (X6)
def test_aci_fallback_levels_during_warmup():
    aci = ACIStop()
    lv = aci.seviyeler(0, 0.01)
    assert lv == {"stop": -0.025, "aktivasyon": 0.008, "iz": 0.0125, "kaynak": "yedek"}
    for _ in range(199):
        aci.gozlem_ekle(0, -1.0, 0.5)
    assert aci.seviyeler(0, 0.01)["kaynak"] == "yedek"
    assert aci.seviyeler(1, 0.01)["kaynak"] == "yedek"           # dilimler ayrı
    aci.gozlem_ekle(0, -1.0, 0.5)
    assert aci.seviyeler(0, 0.01)["kaynak"] == "aci"
    assert aci.seviyeler(0, None)["kaynak"] == "yedek"           # σ bilinmiyorsa yedek


def test_aci_levels_from_quantiles():
    aci = ACIStop()
    for i in range(1, 1000):                                      # MAE_z = -i/100, MFE_z = i/1000
        aci.gozlem_ekle(2, -i / 100, i / 1000)
    lv = aci.seviyeler(2, 0.02)
    # α=0,10 alt yüzdelik: ⌊0,1·1000⌋ = 100. en küçük → -9,00; medyan MFE_z 0,5
    assert lv["stop"] == pytest.approx(-9.0 * 0.02)
    assert lv["aktivasyon"] == pytest.approx(0.5 * 0.02)
    assert lv["iz"] == pytest.approx(9.0 * 0.02 / 2)


def test_aci_coverage_converges_to_target_under_distribution_shift():
    rng = random.Random(12)
    aci = ACIStop()
    for _ in range(200):
        aci.gozlem_ekle(0, -abs(rng.gauss(0, 1)), 0.0)
    hit = []
    T = 20000
    for t in range(T):
        olcek = 1.0 if t < T // 2 else 2.5                         # rejim değişimi: MAE dağılımı genişliyor
        L = aci.seviyeler(0, 1.0)["stop"]
        mae = -abs(rng.gauss(0, olcek))
        err = 1 if mae <= L else 0
        aci.aci_guncelle(err)
        aci.gozlem_ekle(0, mae, 0.0)
        hit.append(err)
    assert abs(sum(hit) / T - 0.10) < 0.02
    assert abs(sum(hit[T // 2:]) / (T // 2) - 0.10) < 0.03          # kayma sonrasında da
    assert aci.kapsama()["n"] == T


def test_aci_quantile_edges_when_alpha_leaves_unit_interval():
    aci = ACIStop()
    for i in range(300):
        aci.gozlem_ekle(0, -i / 100, 0.0)
    aci.alfa_t = -0.2
    assert aci.seviyeler(0, 1.0)["stop"] == pytest.approx(-2.99)   # en geniş sonlu stop: örneklem minimumu
    aci.alfa_t = 1.3
    assert aci.seviyeler(0, 1.0)["stop"] == pytest.approx(0.0)     # en dar: örneklem maksimumu


def _pos(entry=100.0, ts=0, sym=SYM):
    return Position(sym, ts, entry, 0.5, 50, ts, entry, entry, entry)


def test_aci_exit_stop_trail_and_e8_parts():
    aci = ACIStop()
    ctx = {"ts": DK, "btc": None}
    p = _pos()
    plan = aci.plan_kur(p, ctx)                                    # σ yok → yedek
    assert plan["stop_px"] == pytest.approx(97.5) and plan["kaynak"] == "yedek"
    assert aci.exit(p, q(99.0), ctx) is None
    assert aci.exit(p, q(97.4), ctx) == "aci_stop"
    # taze fiyat: bid bayat yüksekte kalsa da close düşüşü görülür
    p2 = _pos(ts=1)
    aci.plan_kur(p2, ctx)
    assert aci.exit(p2, {"close": 97.0, "bid": 99.9, "ask": 100.0}, ctx) == "aci_stop"
    # iz: +%0,8 aktivasyon, sonra tepeden %1,25 geri
    p3 = _pos(ts=2)
    aci.plan_kur(p3, ctx)
    assert aci.exit(p3, q(100.9), ctx) is None
    assert aci.exit(p3, q(100.0), ctx) is None
    assert aci.exit(p3, q(99.6), ctx) == "aci_iz"
    # E8'den kalan parçalar
    p4 = _pos(ts=3)
    assert aci.exit(p4, q(100.05), {"ts": 3 + 1800 * 1000, "btc": None}) == "ilerleme_yok"
    p5 = _pos(ts=4)
    p5.high = 101.0
    assert aci.exit(p5, q(100.5), {"ts": 4 + 86400 * 1000, "btc": None}) == "zaman_siniri"
    assert aci.exit(p5, q(100.5), {"ts": 5, "btc": {"change|5": -0.6}}) == "btc_sok_cikis"
    p6 = _pos(ts=6, sym="BINANCE:BTCUSDT")
    assert aci.exit(p6, q(100.0), {"ts": 7, "btc": {"change|5": -0.6}}) is None


def test_aci_close_updates_alpha_only_for_conformal_plans():
    aci = ACIStop()
    ctx = {"ts": 0, "btc": None}
    p = _pos()
    aci.plan_kur(p, ctx)
    aci.exit(p, q(97.0), ctx)
    assert aci.kapanis(p, ctx) is None and aci.alfa_t == 0.10      # yedek planla ACI güncellenmez
    for _ in range(200):
        aci.gozlem_ekle(0, -1.0, 0.5)
    p2 = _pos(ts=1)
    plan = aci.plan_kur(p2, ctx, sigma=0.01, dilim=0)              # σ/dilim dışarıdan da verilebilir
    assert plan["kaynak"] == "aci" and plan["stop_px"] == pytest.approx(99.0)
    aci.exit(p2, q(98.9), ctx)
    assert aci.kapanis(p2, ctx) == 1
    assert aci.alfa_t == pytest.approx(0.10 + 0.005 * (0.10 - 1))
    p3 = _pos(ts=2)
    aci.plan_kur(p3, ctx, sigma=0.01, dilim=0)
    aci.exit(p3, q(99.5), ctx)
    assert aci.kapanis(p3, ctx) == 0
    assert aci.kapsama() == {"n": 2, "isabet": 1, "oran": 0.5, "alfa_t": aci.alfa_t}
    assert aci.planlar == {}


def test_aci_plans_are_per_variant():
    aci = ACIStop()
    p = _pos()
    aci.plan_kur(p, {"ts": 0, "varyant": "V24"})
    aci.plan_kur(p, {"ts": 0, "varyant": "X6"})
    assert len(aci.planlar) == 2


def test_aci_live_stream_feeds_samples_only_after_60_minutes():
    rng = random.Random(13)
    aci = ACIStop(vol=VolTakip(min_getiri=10))
    syms = [f"BINANCE:S{i}USDT" for i in range(6)]
    px = dict.fromkeys(syms, 100.0)
    for m in range(200):
        ts = m * DK
        for s in syms:
            px[s] *= math.exp(rng.gauss(0, 0.002))
        aci.tur(ts, {s: q(px[s]) for s in syms})
        if ts < 10 * DK + og.X6_UFUK_MS:                           # σ en erken 10 getiri sonra hazır
            assert sum(len(v) for v in aci.mae_z.values()) == 0
    n = sum(len(v) for v in aci.mae_z.values())
    assert n > 0
    assert all(v <= 0 for d in aci.mae_z.values() for v in d)
    assert all(v >= 0 for d in aci.mfe_z.values() for v in d)


def test_aci_state_roundtrip():
    rng = random.Random(14)
    aci = ACIStop(vol=VolTakip(min_getiri=10))
    for m in range(120):
        aci.tur(m * DK, {SYM: q(100 * math.exp(rng.gauss(0, 0.01)))})
    for _ in range(250):
        aci.gozlem_ekle(1, -rng.random(), rng.random())
    p = _pos()
    aci.plan_kur(p, {"ts": 0})
    aci.alfa_t = 0.093
    b = roundtrip(aci, ACIStop)
    assert b.alfa_t == 0.093 and b.mae_z == aci.mae_z and b.planlar == aci.planlar
    assert b.seviyeler(1, 0.01) == aci.seviyeler(1, 0.01)
    assert b.vol.sigma(SYM) == aci.vol.sigma(SYM)
    assert b.etiketleyici.state() == aci.etiketleyici.state()


# ---------------------------------------------------------------- Hypothesis (varsa)
if HAS_HYP:
    fiyat = st.floats(min_value=0.5, max_value=2.0, allow_nan=False)

    @settings(max_examples=200, deadline=None)
    @given(yol=st.lists(fiyat, min_size=1, max_size=40))
    def test_prop_label_invariants(yol):
        lab = BarrierLabeler()
        lab.ekle(0, SYM, [], entry_px=1.0)
        out = []
        for i, px in enumerate(yol, start=1):
            out += lab.gozle(i * DK, {SYM: q(px)})
        out += lab.gozle(31 * DK, {SYM: q(1.0)})
        (r,) = out
        assert r["y"] in (0, 1) and r["mae"] <= 0 <= r["mfe"]
        ust, alt = 1 + og.X1_BARIYER, 1 - og.X1_BARIYER
        ilk = next((px for px in yol[:30] if px >= ust or px <= alt), None)   # 31. dk ufuk dışı
        if ilk is not None:
            assert r["y"] == (1 if ilk >= ust else 0)
        else:
            assert r["y"] == (1 if r["r"] > 0 else 0)

    @settings(max_examples=200, deadline=None)
    @given(xs=st.lists(st.lists(st.floats(allow_nan=True, allow_infinity=False, width=32), min_size=3, max_size=3),
                       min_size=1, max_size=30),
           ys=st.lists(st.integers(0, 1), min_size=30, max_size=30))
    def test_prop_logit_probability_always_valid(xs, ys):
        m = OnlineLogit(3)
        for x, y in zip(xs, ys):
            p = m.predict_proba(x)
            assert 0.0 <= p <= 1.0 and not math.isnan(p)
            m.learn(x, y)
        assert all(math.isfinite(w) for w in m.w)

    @settings(max_examples=100, deadline=None)
    @given(r=st.lists(st.floats(min_value=-20, max_value=20), max_size=50))
    def test_prop_allocation_is_distribution(r):
        for mod in ("thompson", "hedge"):
            th = ThompsonHedge(["A", "B"], mod=mod, rng=random.Random(0))
            for i, v in enumerate(r):
                th.guncelle("AB"[i % 2], v)
            w = th.allocate(n_ornek=200)
            assert sum(w.values()) == pytest.approx(1.0) and all(v >= 0 for v in w.values())
else:
    def test_hypothesis_missing_note():
        pytest.skip("hypothesis kurulu değil; özellik testleri atlandı")


def test_no_files_written_by_module(tmp_path, monkeypatch):
    """Modül kendi başına diske yazmaz; kalıcılık state() ile çağırana bırakılır."""
    monkeypatch.chdir(tmp_path)
    mf = MetaFiltre(isinma=0)
    _akis(mf, 5, random.Random(0))
    assert os.listdir(tmp_path) == []
