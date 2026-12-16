"""lab/basit testleri: sentetik veri; kural mantığı, eşli rastgele kontrol eşleşmesi, B2 dolum, KT5, durum gidiş-dönüş."""
import json
import random

import pytest

from lab.basit import basit as b

G = b.GUN_MS
T0 = 20_000 * G                     # 2024-10-04 00:00 UTC (Cuma)
BTC, ETH = b.BTC, b.ETH


def snap(px, perf=None, bid=None, ask=None, atr=None):
    return {"close": px, "bid": bid if bid is not None else px * 0.9995, "ask": ask if ask is not None else px * 1.0005,
            "Perf.1M": perf, "ATR": atr}


def evren(n=20):
    return [f"BINANCE:C{i:02d}USDT" for i in range(n)]


# ---------------- KT1 kuralı ----------------
def test_kt1_ilk_bes_pozitif_ve_kapi():
    ev = evren(12) + [BTC]
    s = {sym: snap(1.0, perf=float(i - 5)) for i, sym in enumerate(ev[:12])}
    s[BTC] = snap(100.0, perf=1.0)
    k = b.kt1_karar(s, {}, 0, ev)
    # pozitifler: C06..C11 (1..6) ve BTC (1); en büyük 5: C11, C10, C09, C08, C07
    assert k["gir"] == ["BINANCE:C11USDT", "BINANCE:C10USDT", "BINANCE:C09USDT", "BINANCE:C08USDT", "BINANCE:C07USDT"]
    assert k["kapi"]
    s[BTC] = snap(100.0, perf=-0.1)
    k = b.kt1_karar(s, {}, 0, ev)
    assert not k["kapi"] and k["gir"] == []


def test_kt1_veri_yoksa_kapi_kapali_ve_aday_degil():
    ev = evren(3) + [BTC]
    s = {ev[0]: snap(1.0, perf=10.0), ev[1]: snap(1.0, perf=None), ev[2]: {"close": 1.0, "Perf.1M": 5.0}}
    k = b.kt1_karar(s, {}, 0, ev)
    assert not k["kapi"] and k["gir"] == []
    assert k["aday"] == [ev[0]]


def test_kt1_histerezis_asgari_tutma_felaket():
    ev = evren(15) + [BTC]
    s = {sym: snap(1.0, perf=float(15 - i)) for i, sym in enumerate(ev[:15])}   # C00 en güçlü (15) ... C14 (1)
    s[BTC] = snap(1.0, perf=0.5)                                                # sıralamada son (16.)
    tut = {ev[8]: (0, 0.0),        # sıra 8 (<10), 7 gün dolmuş -> kal
           ev[12]: (0, 0.0),       # sıra 12, 7 gün dolmuş -> trend_bitti
           ev[13]: (5, 0.0),       # sıra 13 ama 2 gün -> kal (asgari tutma)
           ev[1]: (6, -0.25)}      # felaket, gün dolmasa da çık
    k = b.kt1_karar(s, tut, 7, ev)
    assert set(k["kal"]) == {ev[8], ev[13]}
    assert sorted(k["cik"]) == sorted([(ev[12], "trend_bitti"), (ev[1], "felaket")])
    # 2 dilim dolu, 3 boş: ilk 5'ten tutulmayan ve aynı gün çıkmayanlar (ev[1] felaketten çıktı, yeniden girmez)
    assert k["gir"] == [ev[0], ev[2], ev[3]]


def test_kt1_negatife_donen_7_gunden_sonra_cikar():
    ev = [BTC, ETH]
    s = {BTC: snap(1.0, perf=2.0), ETH: snap(1.0, perf=-1.0)}
    k = b.kt1_karar(s, {ETH: (0, 0.0)}, 7, ev)
    assert k["cik"] == [(ETH, "trend_bitti")] and k["gir"] == [BTC]


def test_e1_ters_en_kotuler_kapisiz():
    ev = evren(8) + [BTC]
    s = {sym: snap(1.0, perf=float(i - 6)) for i, sym in enumerate(ev[:8])}   # -6..1
    s[BTC] = snap(1.0, perf=-100.0)
    k = b.kt1_karar(s, {}, 0, ev, ters=True, kapi=None)
    assert k["gir"] == [BTC, ev[0], ev[1], ev[2], ev[3]]


# ---------------- eşli rastgele ----------------
def test_eslesik_rastgele_sayi_esler_ve_asgari_tutma():
    rng = random.Random(1)
    havuz = evren(30)
    tut = {}
    gun_kural = [0, 3, 5, 5, 2, 0, 4]
    for g, n in enumerate(gun_kural):
        gun = g * 7                   # her adım 7 gün: hepsi çıkışa uygun
        kal, cik, gir = b.eslesik_rastgele(n, {s: (gg, 0.0) for s, gg in tut.items()}, gun, havuz, rng)
        for s, _ in cik:
            del tut[s]
        for s in gir:
            tut[s] = gun
        assert len(tut) == n
        assert all(s in havuz for s in gir)
    # asgari tutma: yeni girenler çıkarılamaz, sayı geçici olarak fazla kalır
    tut = {havuz[0]: (10, 0.0), havuz[1]: (10, 0.0)}
    kal, cik, gir = b.eslesik_rastgele(0, tut, 12, havuz, rng)
    assert cik == [] and len(kal) == 2


def test_eslesik_rastgele_felaket_ve_doldurma():
    rng = random.Random(2)
    havuz = evren(10)
    tut = {havuz[0]: (0, -0.3), havuz[1]: (0, 0.1)}
    kal, cik, gir = b.eslesik_rastgele(2, tut, 1, havuz, rng)
    assert cik == [(havuz[0], "felaket")] and kal == [havuz[1]]
    assert len(gir) == 1 and gir[0] not in (havuz[0], havuz[1])


def test_eslesik_rastgele_secim_tekduze():
    havuz = evren(10)
    say = dict.fromkeys(havuz, 0)
    for t in range(4000):
        _, _, gir = b.eslesik_rastgele(1, {}, 0, havuz, random.Random(t))
        say[gir[0]] += 1
    assert min(say.values()) > 300 and max(say.values()) < 500     # beklenen 400


# ---------------- B2 defter ----------------
def test_defter_b2_alis_yenilenme_bekler_ve_temkinli_fiyat():
    d = b.SepetDefteri("T", 1)
    s0 = snap(100.0, bid=99.0, ask=101.0)
    d.emir_al("X", 50.0, 1000, s0, "t", 0)
    assert d.gozle(2000, {"X": dict(s0, close=102.0)}) == [] and not d.lotlar      # kotasyon bayat: dolum yok
    d.gozle(3000, {"X": snap(102.0, bid=101.0, ask=101.5)})                          # yenilendi: max(ask, close)=102
    lot = d.lotlar["X"]
    assert lot["giris_fiyat"] == 102.0 and lot["qty"] == pytest.approx(50 / 102 * 0.999)
    d.emir_sat("X", 4000, snap(110.0, bid=109.0, ask=111.0), "c")
    t = d.gozle(4000 + b.B2_BEKLEME_MS, {"X": snap(110.0, bid=109.0, ask=111.0)})[0]  # bayat ama 180 sn doldu
    assert t["cikis_fiyat"] == 109.0                                                   # min(bid, close)
    assert t["pnl"] == pytest.approx(50 / 102 * 0.999 * 109 * 0.999 - 50)
    assert d.deger() == pytest.approx(50 + t["pnl"]) and not d.lotlar


def test_defter_kismi_satis_ve_iptal():
    d = b.SepetDefteri("T", 2)
    d.emir_al("X", 50.0, 0, snap(10.0), "t", 0)
    d.gozle(1, {"X": snap(10.0, bid=9.99, ask=10.01)})
    q = d.lotlar["X"]["qty"]
    d.emir_sat("X", 2, snap(10.0), "r", qty=q / 2)
    t = d.gozle(3, {"X": snap(10.0, bid=9.98, ask=10.02)})[0]
    assert t["kismi"] and d.lotlar["X"]["qty"] == pytest.approx(q / 2) and d.lotlar["X"]["maliyet"] == pytest.approx(25)
    d.emir_al("Y", 50.0, 4, snap(1.0), "t", 0)
    assert d.alislari_iptal() == 1 and d.bekleyen == []


# ---------------- karar saati ----------------
def test_karar_saati_gunde_bir_ve_kacan_gun():
    k = b.KararSaati()
    assert k.kontrol(T0 + 5 * 60_000) is None                  # 00:05 erken
    assert k.kontrol(T0 + 11 * 60_000)[:2] == (T0 // G, 0)
    assert k.kontrol(T0 + 12 * 60_000) is None                 # aynı gün ikinci kez yok
    _g, kacan, gecikme = k.kontrol(T0 + 3 * G + 5 * 3_600_000)   # iki gün görüntü yok, 05:00'te geç karar
    assert kacan == 2 and gecikme == 5 * 3_600_000 - 10 * 60_000


def test_hafta_no_pazartesi():
    pzt = 20_003                                               # 2024-10-07 Pazartesi
    assert b.hafta_no(pzt) == b.hafta_no(pzt + 6) != b.hafta_no(pzt - 1)


# ---------------- E2 ----------------
def test_e2_agirlik():
    assert b.e2_agirlik(snap(100.0, atr=6.0)) == pytest.approx(0.5)
    assert b.e2_agirlik(snap(100.0, atr=1.0)) == 1.0
    assert b.e2_agirlik(snap(100.0)) is None


# ---------------- uyarlayıcılar ----------------
def test_uyarlayicilar_yalniz_karar_aninda():
    class P:
        entry_price, entry_ts = 100.0, T0
    s = snap(100.0, perf=3.0)
    ctx = {"ts": T0, "btc": snap(1.0, perf=1.0), "basit_karar": False}
    assert not b.g_mutlak_trend(s, ctx)
    assert b.g_mutlak_trend(s, dict(ctx, basit_karar=True))
    assert not b.g_mutlak_trend(s, dict(ctx, basit_karar=True, btc=snap(1.0, perf=-1.0)))
    neg = snap(100.0, perf=-1.0)
    assert b.e_mutlak_trend(P, neg, dict(ctx, basit_karar=True, ts=T0 + 3 * G)) is None          # 7 gün dolmadı
    assert b.e_mutlak_trend(P, neg, dict(ctx, basit_karar=True, ts=T0 + 7 * G)) == "trend_bitti"
    assert b.e_mutlak_trend(P, snap(79.0, perf=5.0), dict(ctx, basit_karar=True, ts=T0 + G)) == "felaket"


# ---------------- KT5 ----------------
def test_kt5_dort_giris_dort_cikis_ve_gec_isaret():
    m = b.UfukMerdiveni(tohum=3)
    ev = evren(5)
    ts = T0
    biten = []
    adim = 60_000
    while ts < T0 + 9 * G:
        px = 1.0 + ((ts // adim) % 7) * 0.001                      # kotasyon her dakika değişir
        s = {sym: snap(px) for sym in ev}
        if not (T0 + 2 * G <= ts < T0 + 2 * G + 6 * 3_600_000):    # 3. günde 6 saatlik kesinti
            biten += m.gozle(ts, s, ev)
        ts += adim
    girisler = {(k["sembol"], k["giris_ts"]) for k in biten}
    assert 4 * 7 <= len(girisler) <= 4 * 9                         # kesinti günü kaçan girişler hariç
    assert m.kacan >= 1
    ilk = min(girisler, key=lambda x: x[1])
    kollar = {k["ufuk"]: k for k in biten if (k["sembol"], k["giris_ts"]) == ilk}
    assert set(kollar) == set(b.UFUKLAR)
    for u, h in b.UFUKLAR.items():
        assert h <= kollar[u]["cikis_ts"] - kollar[u]["giris_ts"] <= h + b.B2_BEKLEME_MS + adim
    assert any(k["gec"] for k in biten)                            # kesinti sırasında vadesi dolanlar
    oz = m.ozet()
    assert oz["1s"]["n"] > 0 and oz["1s"]["gec_dislanan"] >= 0


def test_kt5_plan_tohumla_ayni():
    a, c = b.UfukMerdiveni(tohum=7), b.UfukMerdiveni(tohum=7)
    a._plan_kur(5)
    c._plan_kur(5)
    assert [p["t"] for p in a.plan] == [p["t"] for p in c.plan]
    assert all(5 * G <= p["t"] < 6 * G for p in a.plan)


# ---------------- orkestra ----------------
def _piyasa(ev, gun_sayisi, tohum=0, adim=3_600_000):
    """Saatlik sentetik görüntüler: rastgele yürüyüş fiyatı, Perf.1M = son 30 günün getirisi (%)."""
    rng = random.Random(tohum)
    px = {s: 100.0 for s in ev}
    tarih = {s: [] for s in ev}
    ts = T0
    while ts < T0 + gun_sayisi * G:
        for s in ev:
            px[s] *= 1 + rng.gauss(0.0005, 0.01)
            tarih[s].append(px[s])
        n30 = 30 * 24
        perf = {s: (px[s] / tarih[s][max(0, len(tarih[s]) - n30)] - 1) * 100 for s in ev}
        yield ts, {s: snap(px[s], perf=perf[s], atr=px[s] * 0.04) for s in ev}
        # 30 sn sonra yenilenmiş kotasyon (B2 dolumu için; saatlik aralık zaten "kesinti" sayılır)
        yield ts + 30_000, {s: snap(px[s] * 1.0001, perf=perf[s], atr=px[s] * 0.04) for s in ev}
        ts += adim


def test_aile_eslesik_sayi_ve_gidis_donus():
    ev = evren(25) + [BTC, ETH]
    a = b.BasitAile(ev, tohum=1)
    kayit = []
    kopya = None
    for i, (ts, s) in enumerate(_piyasa(ev, 40)):
        olay = a.gozle(ts, s)
        if olay["gunluk"]:
            kayit.append(olay["gunluk"])
        if i == 500:
            kopya = b.BasitAile(ev, tohum=1)
            kopya.yukle(json.loads(json.dumps(a.durum())))
        if kopya is not None and i > 500:
            o2 = kopya.gozle(ts, s)
            assert json.dumps(o2, sort_keys=True) == json.dumps(olay, sort_keys=True)
    assert len(kayit) == 40
    for r in kayit:
        assert r["KT1"]["hedef_n"] <= 5
        # karar sonrası: KT1-R pozisyon sayısı = KT1 (asgari tutma yüzünden fazlası olabilir, azı olamaz)
    for d in ("KT1", "E1"):
        n_k = [len(r["pozisyon"][d]) for r in kayit[1:]]
        n_r = [len(r["pozisyon"][d + "-R"]) for r in kayit[1:]]
        assert sum(n_k) > 0
        assert all(x <= y for x, y in zip(n_k, n_r, strict=True))
        assert sum(abs(x - y) for x, y in zip(n_k, n_r, strict=True)) <= len(n_k)   # büyük ölçüde eşit
    assert kayit[-1]["getiri"]["ALTUT-SEPET"] is not None
    assert all(r["E2"] for r in kayit if "E2" in r)


def test_aile_kesinti_alislari_iptal():
    ev = [BTC, ETH] + evren(5)
    a = b.BasitAile(ev, kt5=False)
    s = {sym: snap(1.0, perf=5.0) for sym in ev}
    a.gozle(T0 + 11 * 60_000, s)
    assert any(d.bekleyen for d in a.defter.values())
    olay = a.gozle(T0 + 30 * 60_000, s)
    assert olay["kesinti"]["iptal_alis"] > 0
    assert not any(o["yon"] == "AL" for d in a.defter.values() for o in d.bekleyen)


# ---------------- istatistik ----------------
def test_yol_getirisi_ve_populasyon():
    kap = [{"A": 1.0, "B": 1.0}, {"A": 1.1, "B": 1.0}, {"A": 1.1, "B": 1.0}]
    r = b.yol_getirisi(kap, [(["A"], []), ([], []), ([], ["A"])], dilim_sayisi=1)
    c = b.MALIYET_GIDIS_DONUS / 2
    assert r == pytest.approx(1.1 * (1 - c) / (1 + c) - 1)
    pop = b.rastgele_populasyon([{"A": 1.0, "B": 1.0}] * 10, [1] * 10, M=50, dilim_sayisi=1)
    assert all(v == pytest.approx((1 - c) / (1 + c) - 1) for v in pop)     # düz fiyat: yalnız maliyet
    assert b.yuzdelik(0.0, pop) == 1.0 and b.yuzdelik(-1.0, pop) == 0.0


def test_populasyon_sayilari_esler():
    rng = random.Random(0)
    kap = [{f"S{i}": 1 + rng.random() for i in range(20)} for _ in range(30)]
    say = [min(5, g // 3) for g in range(30)]
    pop = b.rastgele_populasyon(kap, say, M=20)
    assert len(pop) == 20 and len(set(pop)) > 1


def test_istatistik_yardimcilari():
    assert b.en_buyuk_dusus([100, 120, 90, 130]) == pytest.approx(-0.25)
    e = b.eslesik_fark([0.02, 0.01, 0.03], [0.0, 0.0, 0.0])
    assert e["ort"] == pytest.approx(0.02) and e["ga_alt"] < 0.02 < e["ga_ust"]
    assert b.gereken_donem(0.01, 0.05) == pytest.approx((1.645 * 5) ** 2)
    assert b.gunluk_getiriler([100, 110, 99]) == pytest.approx([0.1, -0.1])
