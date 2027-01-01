"""M1 karar aracı testleri (PLAN K14). Yalnız sentetik satırlar; ağ yok."""
import json
from datetime import date, datetime, timezone

from lab import ms_deney as ms
from lab.analiz import m1_karar as K

SP = {"btcusdt": 0.1, "ethusdt": 0.1, "solusdt": 1.0, "xrpusdt": 1.0, "dogeusdt": 1.0}


def kosu(zaman, brut=None, kahin_oran=0.0, n=100, spread=SP, surum=2, eksik=()):
    """brut: {(sinyal, ufuk): bp} yalnız 250 ms kolu; diğer kollar 0."""
    brut = brut or {}
    sinyal = {}
    for h in ms.UFUKLAR_MS:
        sinyal[str(h)] = {}
        for s in K.SINYALLER + (K.KONTROL,):
            for g in ms.GECIKMELER_MS:
                if (s, h) in eksik:
                    sinyal[str(h)][f"{s}@{g}ms"] = {"n": 3}
                else:
                    b = brut.get((s, h), 0.0) if g == K.KARAR_GECIKME_MS else 0.0
                    sinyal[str(h)][f"{s}@{g}ms"] = {"n": n, "ort_bp": b, "t": 0.0}
    return {"zaman": zaman, "sure_s": 600.0, "surum": surum, "mesaj": 1000,
            "ornek": {p: 10 for p in ms.PARITELER}, "veri_gecikmesi_ms": {"p50": 140.0, "p95": 300.0},
            "spread_bp": dict(spread),
            "kahin": {str(h): {"n": n, "ort_hareket_bp": 5.0, "maliyeti_asan_oran": kahin_oran} for h in ms.UFUKLAR_MS},
            "sinyal": sinyal}


def gunler(basla=30, ay=12, yil=2026, adet=7):
    out, g = [], date(yil, ay, basla)
    for _ in range(adet):
        out.append(g)
        g = date.fromordinal(g.toordinal() + 1)
    return out


SONRA = datetime(2027, 1, 6, 1, 0, tzinfo=timezone.utc)
ONCE = datetime(2027, 1, 5, 23, 0, tzinfo=timezone.utc)


def test_pencere_surum2_ilk_gununden_7_gun_ve_disarisi_sayilmaz():
    s = [{"zaman": "2026-12-29T21:25:00Z", "sure_s": 600.0},                 # sürüm 1 (alan yok)
         {"zaman": "2026-12-30T01:00:00Z", "hata": "DNS"},                   # sürüm 2'den önce hata: sayılmaz
         kosu("2026-12-30T02:25:01Z"), {"zaman": "2026-12-30T06:31:16Z", "hata": "DNS"},
         kosu("2027-01-05T23:25:01Z"), kosu("2027-01-06T00:25:01Z")]
    a = K.ayir(s)
    assert a["pencere"][0] == date(2026, 12, 30) and a["pencere"][-1] == date(2027, 1, 5)
    assert len(a["kosu"]) == 2 and a["pencere_disi"] == 1
    assert len(a["hata"]) == 1 and a["surum1"] == 1


def test_ara_bakis_ve_karar_gunu_ayrimi():
    s = [kosu(f"{g}T0{i}:25:01Z") for g in gunler() for i in range(3)]
    assert K.karar(s, ONCE)["durum"] == "ARA BAKIŞ — KARAR DEĞİL"
    assert K.karar(s, SONRA)["durum"] == "KARAR GÜNÜ"


def test_yetersiz_veri_5_gunden_az():
    s = [kosu(f"{g}T02:25:01Z") for g in gunler()[:4]]
    assert K.karar(s, SONRA)["durum"] == "YETERSİZ VERİ"


def test_kahin_n_agirlikli_ve_yuzde5_esigi():
    s = [kosu("2026-12-30T02:25:01Z", kahin_oran=0.0, n=900), kosu("2026-12-30T03:25:01Z", kahin_oran=0.5, n=100)]
    kh = K.kahin(s)
    assert abs(kh[1000]["oran"] - 0.05) < 1e-12                              # (0·900 + 0,5·100) / 1000
    assert 1000 not in K.karar(s, SONRA)["kapanan_ufuk"]                     # tam %5: "< %5" değil, açık kalır
    s[1]["kahin"]["1000"]["maliyeti_asan_oran"] = 0.49
    assert 1000 in K.karar(s, SONRA)["kapanan_ufuk"]


def test_maliyeti_asan_tutarli_sinyal_aday_olur():
    # denge @ 10 sn: her gün brüt 25 bp ± küçük oynama; maliyet 20 + ort. spread (0,1·2 + 1·3)/5 = 0,64 bp.
    s = [kosu(f"{g}T02:25:01Z", brut={("denge", 10_000): 25.0 + (0.5 if i % 2 else -0.5)}) for i, g in enumerate(gunler())]
    r = K.karar(s, SONRA)
    v = r["sinyal"]["denge", 10_000]
    assert abs(v["maliyet_bp"] - 20.64) < 1e-9
    assert v["gun"] == 7 and v["t"] > 3 and v["aday"]
    assert r["aday"] == [("denge", 10_000)]


def test_btc_oncu_spreadi_btc_haric():
    k = kosu("2026-12-30T02:25:01Z")
    assert abs(K._spread(k, "btc_oncu") - (0.1 + 3 * 1.0) / 4) < 1e-12
    assert abs(K._spread(k, "denge") - (0.2 + 3.0) / 5) < 1e-12


def test_maliyetin_altinda_ya_da_oynak_sinyal_aday_olmaz():
    alt = [kosu(f"{g}T02:25:01Z", brut={("akis", 60_000): 15.0}) for g in gunler()]
    assert not K.karar(alt, SONRA)["sinyal"]["akis", 60_000]["aday"]
    oynak = [kosu(f"{g}T02:25:01Z", brut={("akis", 60_000): 21.0 + (40 if i % 2 else -30)}) for i, g in enumerate(gunler())]
    v = K.karar(oynak, SONRA)["sinyal"]["akis", 60_000]
    assert v["ort"] > 0 and v["t"] < 3 and not v["aday"]


def test_rastgele_kontrol_aday_olamaz_ve_sonuc_konu_kapanir():
    s = [kosu(f"{g}T02:25:01Z", brut={("rastgele", 1000): 30.0 + (0.1 if i % 2 else -0.1)}) for i, g in enumerate(gunler())]
    r = K.karar(s, SONRA)
    assert not r["sinyal"]["rastgele", 1000]["aday"] and r["aday"] == []


def test_gun_ici_koşular_n_agirlikli_tek_gozlem():
    s = [kosu("2026-12-30T02:25:01Z", brut={("denge", 100): 10.0}, n=300),
         kosu("2026-12-30T03:25:01Z", brut={("denge", 100): 50.0}, n=100)]
    g = K.gunluk(s, "denge", 100)
    assert list(g) == [date(2026, 12, 30)]
    assert abs(g[date(2026, 12, 30)][0] - 20.0) < 1e-12                       # (10·300 + 50·100) / 400


def test_n5_alti_kol_atlanir():
    s = [kosu("2026-12-30T02:25:01Z", eksik={("btc_oncu", 100)}), kosu("2026-12-31T02:25:01Z")]
    assert list(K.gunluk(s, "btc_oncu", 100)) == [date(2026, 12, 31)]


def test_rapor_yuzde_ile_ve_bp_yazmaz(tmp_path):
    s = [kosu(f"{g}T02:25:01Z", brut={("denge", 10_000): 25.0 + (0.5 if i % 2 else -0.5)}) for i, g in enumerate(gunler())]
    s.append({"zaman": "2026-12-31T06:31:16Z", "sure_s": 600.0, "hata": "DNS"})
    (tmp_path / "ms_deney.jsonl").write_text("\n".join(json.dumps(x) for x in s) + "\nbozuk{\n")
    metin = K.rapor(str(tmp_path), SONRA)
    assert "KARAR GÜNÜ" in metin and "EVET" in metin and "denge @ 10 sn" in metin
    assert "bozuk satır 1" in metin and "hata 1" in metin
    assert "bp" not in metin.replace("kahin", "")
    assert "%+0,206" in metin                                                # maliyet 20,64 bp → %0,206
    assert "ARA BAKIŞ" in K.rapor(str(tmp_path), ONCE)


def test_kayit_yoksa_rapor_coker_mez(tmp_path):
    assert "başarılı koşu yok" in K.rapor(str(tmp_path), SONRA)
