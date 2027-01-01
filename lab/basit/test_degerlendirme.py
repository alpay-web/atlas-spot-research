import json
import math
import random
import statistics
from statistics import NormalDist

import pytest

from lab.basit import degerlendirme as dg
from lab.basit.basit import BTC, DEFTERLER, GUN_MS

G0 = 20816                                     # 2026-12-29


def _kayit(g, deger, kacan=0, kt1=None, kapi=False):
    k = {"gun": g, "ts": g * GUN_MS + 600_000, "kacan_gun": kacan, "deger": deger,
         "getiri": {"ALTUT-SEPET": 0.0, "ALTUT-BTCETH": 0.0}}
    k["KT1"] = kt1 or {"kapi": kapi, "hedef_n": 0, "gir": [], "cik": []}
    return k


def test_gunluk_farklar_sermaye_orani_ve_kacan_aralik_disarida():
    k = [_kayit(G0, {"KT1": 250.0}), _kayit(G0 + 1, {"KT1": 255.0}),
         _kayit(G0 + 3, {"KT1": 245.0}, kacan=1), _kayit(G0 + 4, {"KT1": 250.0})]
    d = dg.gunluk_farklar(k, "KT1")
    assert d == pytest.approx({G0: 0.02, G0 + 3: 0.02})          # G0+1 -> G0+3 aralığı kaçan gün: yok


def test_haftalik_iso_hafta_son_kayit():
    # 2026-12-28 Pazartesi = gün 20815; 20816..20821 aynı hafta, 20822 yeni hafta
    k = [_kayit(g, {"KT1": 250.0 + i}) for i, g in enumerate(range(20816, 20824))]
    w = dg.haftalik(k, "KT1")
    assert list(w.values()) == pytest.approx([5 / 250, 2 / 250])


def test_eslesik_alt_kume():
    a, b = {1: 0.03, 2: 0.01, 3: 0.0}, {1: 0.01, 2: 0.01, 4: 0.5}
    assert dg.eslesik(a, b) == pytest.approx([0.02, 0.0])
    assert dg.eslesik(a, b, [1]) == pytest.approx([0.02])


def test_blok_bootstrap_ga():
    assert dg.blok_bootstrap_ga([0.01] * 5) == {"n": 5, "ort": pytest.approx(0.01)}    # n < 14: GA yok
    sabit = dg.blok_bootstrap_ga([0.01] * 20)
    assert sabit["ga_alt"] == pytest.approx(0.01) and sabit["ga_ust"] == pytest.approx(0.01)
    rng = random.Random(1)
    x = [rng.gauss(0.001, 0.02) for _ in range(60)]
    r = dg.blok_bootstrap_ga(x)
    assert r["ga_alt"] < r["ort"] < r["ga_ust"]
    assert r == dg.blok_bootstrap_ga(x)                         # sabit tohum: tekrarlanır


def test_dsr_tek_deneme_psr_ile_ayni_ve_n_arttikca_duser():
    rng = random.Random(7)
    x = [rng.gauss(0.002, 0.01) for _ in range(200)]
    r1 = dg.dsr(x, 1)
    m, sd = statistics.fmean(x), statistics.pstdev(x)
    sr = m / sd
    g3 = sum(((v - m) / sd) ** 3 for v in x) / len(x)
    g4 = sum(((v - m) / sd) ** 4 for v in x) / len(x)
    psr = NormalDist().cdf(sr * math.sqrt(199) / math.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    assert r1["sr0"] == 0 and r1["dsr"] == pytest.approx(psr)
    r90 = dg.dsr(x, 90)
    assert r90["sr0"] > 0 and r90["dsr"] < r1["dsr"]
    # SR0, N = 90 ve V = 1/T: 90 standart normalin beklenen en büyüğü ≈ 2,49 (× 1/sqrt(T))
    assert r90["sr0"] * math.sqrt(200) == pytest.approx(2.49, abs=0.01)
    assert dg.dsr([0.01, 0.01, 0.01], 90) == {"T": 3}             # sd = 0
    assert dg.dsr([0.01, 0.02], 90) == {"T": 2}


def test_dsr_yeteneksiz_seri_esigi_gecmez():
    rng = random.Random(3)
    x = [rng.gauss(0.0, 0.02) for _ in range(28)]
    assert dg.dsr(x, 90)["dsr"] < 0.95


def test_deneme_sayisi(tmp_path):
    p = tmp_path / "D.md"
    p.write_text("Toplam sınama: 34 + 33 = 67.\nToplam sınama 69 → 75.\n**Toplam sınama 67 → 69.**\nToplam sınama 78 → 90.\n")
    assert dg.deneme_sayisi(str(p)) == 90
    assert dg.deneme_sayisi(str(tmp_path / "yok.md")) is None


def test_deneme_sayisi_gercek_kayit_en_az_90():
    import os
    yol = os.path.join(os.path.dirname(dg.__file__), "..", "DENEMELER.md")
    assert dg.deneme_sayisi(yol) >= 90


def _islem(ad, giris_gun, cikis_gun, pnl, sembol="BINANCE:AUSDT", kesinti=False):
    return {"defter": ad, "sembol": sembol, "giris_ts": giris_gun * GUN_MS, "cikis_ts": cikis_gun * GUN_MS,
            "pnl": pnl, "kesinti_etkili": kesinti}


def test_donemler_acgozlu_bolme():
    t = [_islem("KT1", G0, G0 + 1 + i // 10, 1.0) for i in range(65)]
    t.append(_islem("KT1", G0, G0 + 2, -100.0, kesinti=True))     # kesinti etkili: kanıt dışı
    t.append(_islem("E1", G0, G0 + 2, 5.0))
    d = dg.donemler(t, "KT1")
    assert [x["n"] for x in d] == [30, 30, 5]
    assert [x["tamam"] for x in d] == [True, True, False]
    assert d[0]["pnl"] == pytest.approx(30.0)


def test_donem_uc_gunden_kisa_tamam_sayilmaz():
    t = [_islem("KT1", G0, G0 + 1, 1.0) for _ in range(40)]       # 1 gün içinde 40 işlem
    d = dg.donemler(t, "KT1")
    assert len(d) == 1 and not d[0]["tamam"] and d[0]["n"] == 40


def test_en_buyuk_pay_ve_btc_yonu():
    ds = [{"defter": "KT1", "sembol": "BINANCE:AUSDT", "pnl": 6.0}, {"defter": "KT1", "sembol": "BINANCE:BUSDT", "pnl": 4.0},
          {"defter": "E1", "sembol": "BINANCE:CUSDT", "pnl": -1.0}]
    assert dg.en_buyuk_pay(ds, "KT1") == (pytest.approx(0.6), "AUSDT")
    assert dg.en_buyuk_pay(ds, "E1") is None
    kap = {G0: {BTC: 100.0}, G0 + 5: {BTC: 90.0}}
    assert dg.btc_yonu(kap, G0, G0 + 5) == pytest.approx(-0.1)
    assert dg.btc_yonu(kap, G0, G0 + 9) is None


def _kesit(gunler, fiyat):
    """00:10 dilimleri (gün × 6) ve araya bir 04:10 dilimi."""
    out = []
    for g in gunler:
        out.append({"dilim": g * 6, "ts": 0, "d": {s: {"close": fiyat(s, g)} for s in ("BINANCE:AUSDT", "BINANCE:BUSDT", BTC)}})
        out.append({"dilim": g * 6 + 1, "ts": 0, "d": {"BINANCE:AUSDT": {"close": 999.0}}})
    return out


def test_gunluk_kapanislar_yalniz_0010():
    k = dg.gunluk_kapanislar(_kesit([G0], lambda s, g: 1.0))
    assert list(k) == [G0] and k[G0]["BINANCE:AUSDT"] == 1.0


def test_populasyon_yuzdeligi_nedenler_ve_hesap():
    kap = dg.gunluk_kapanislar(_kesit(range(G0 + 1, G0 + 12),
                                      lambda s, g: (1.05 ** (g - G0)) if s == "BINANCE:AUSDT" else 1.0))
    kt = {"kapi": True, "hedef_n": 1, "gir": ["BINANCE:AUSDT"], "cik": []}
    bos = {"kapi": True, "hedef_n": 1, "gir": [], "cik": []}
    # ilk gün kesitsiz ve kural o gün girdi
    k = [_kayit(G0, {}, kt1=kt)] + [_kayit(g, {}, kt1=bos) for g in range(G0 + 1, G0 + 12)]
    assert dg.populasyon_yuzdeligi(k, kap)["neden"] == "ilk girişler kesitten önce"
    # kesitte boşluk
    kap2 = {g: v for g, v in kap.items() if g != G0 + 5}
    k = [_kayit(G0 + 1, {}, kt1=kt)] + [_kayit(g, {}, kt1=bos) for g in range(G0 + 2, G0 + 12)]
    assert dg.populasyon_yuzdeligi(k, kap2)["neden"] == "00:10 kesitinde boşluk"
    # yükselen pariteyi tutan kural, rastgele (A/B/BTC) popülasyonun üstünde
    r = dg.populasyon_yuzdeligi(k, kap, M=200)
    assert r["gun"] == 11 and r["getiri"] > r["pop_medyan"] and r["yuzdelik"] > 0.5


def test_rapor_duman(tmp_path):
    deger = {ad: n * 50.0 for ad, n in DEFTERLER.items()}
    kayitlar = []
    for i, g in enumerate(range(G0, G0 + 30)):
        d = dict(deger)
        d["E1"] = 250.0 + i * 0.5
        k = _kayit(g, d, kapi=i % 2 == 0)
        k["getiri"] = {"ALTUT-SEPET": 0.01 * math.sin(i), "ALTUT-BTCETH": 0.0}
        kayitlar.append(k)
    (tmp_path / "basit_gunluk.jsonl").write_text("\n".join(json.dumps(k) for k in kayitlar))
    (tmp_path / "kesit.jsonl").write_text("\n".join(json.dumps(r) for r in _kesit(range(G0, G0 + 30), lambda s, g: 1.0)))
    (tmp_path / "basit_kt5.jsonl").write_text(json.dumps({"ufuk": "1s", "brut": 0.0054, "net": 0.001, "gec": False}))
    den = tmp_path / "D.md"
    den.write_text("Toplam sınama 78 → 90.")
    y = dg.rapor(str(tmp_path), str(den))
    assert "KARAR GÜNÜ" in y and "ARA BAKIŞ" not in y and "N = 90" in y
    assert "| 1s | 1 | 2,00 |" in y
    assert "yüzdelik 0,500" in y
    assert "%90 GA [" in y                                       # 29 günlük fark: blok GA verilir
    kisa = tmp_path / "kisa"
    kisa.mkdir()
    (kisa / "basit_gunluk.jsonl").write_text("\n".join(json.dumps(k) for k in kayitlar[:3]))
    assert "ARA BAKIŞ — KARAR DEĞİL" in dg.rapor(str(kisa), str(den))
