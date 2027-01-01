"""Veri kalitesi denetçisi testleri. Yalnız sentetik veri; ağ yok."""
import json

from lab.analiz import veri_kalitesi as V
from lab.basit import basit as b

H = 3_600_000


def par(close=10.0, volume=1000.0, **kw):
    v = {"close": close, "bid": close * 0.999, "ask": close * 1.001, "change": 1.0, "Perf.W": 2.0, "Perf.1M": 3.0,
         "Perf.3M": 4.0, "RSI": 50.0, "SMA20": close, "SMA50": close, "ATR": close * 0.05, "volume": volume,
         "average_volume_10d_calc": 5000.0}
    v.update(kw)
    return v


def kesit(dilim, d, gec_dk=0.2):
    return {"ts": dilim * 4 * H + 600_000, "dilim": dilim, "gec_dk": gec_dk, "d": d}


def test_dilim_boslugu_tekrar_ve_gec_kayit():
    r = V.kesit_denetle([kesit(600, {"A": par()}), kesit(601, {"A": par(volume=2000)}, gec_dk=45),
                         kesit(601, {"A": par(volume=2000)}), kesit(603, {"A": par(volume=3000)})])
    assert r["eksik_dilim"] == [602]
    assert r["tekrar_dilim"] == [601]
    assert r["gec"] == [(601, 45)]
    assert r["gunluk"] == 1                      # 600 % 6 == 0 → 00:10 UTC dilimi


def test_gun_devri_bayatligi_onceki_kesitin_hacmiyle_sinanir():
    # 599 = 20:10, 600 = ertesi gün 00:10. A'nın mumu devrildi (hacim küçüldü), B'ninki devrilmedi.
    r = V.kesit_denetle([kesit(599, {"BINANCE:AUSDT": par(volume=9000), "BINANCE:BUSDT": par(volume=9000)}),
                         kesit(600, {"BINANCE:AUSDT": par(volume=80), "BINANCE:BUSDT": par(volume=9500),
                                     "BINANCE:CUSDT": par()})])
    assert r["gun_devri_bayat"] == [(600, "B")]
    assert r["gun_devri_bilinmiyor"] == 1        # C'nin önceki kesiti yok
    assert r["evren_giren"] == [(600, "C")]


def test_gun_ici_hacim_gerilemesi_ve_donmus_fiyat():
    r = V.kesit_denetle([kesit(601, {"A": par(volume=500), "B": par(close=3, volume=700)}),
                         kesit(602, {"A": par(volume=400), "B": par(close=3, volume=700)})])
    assert r["hacim_geriledi"] == [(602, "A")]
    assert r["donmus"] == [(602, "B")]


def test_kotasyon_ve_aralik_kontrolleri():
    d = {"T": par(bid=10.1, ask=10.0), "G": par(bid=9.0, ask=11.0), "U": par(close=10, bid=8.0, ask=8.01),
         "R": par(RSI=120), "E": par(ATR=None)}
    r = V.kesit_denetle([kesit(601, d)])
    assert [x[:2] for x in r["ters_kotasyon"]] == [(601, "T")]
    assert [x[:2] for x in r["genis_spread"]] == [(601, "G")]
    assert (601, "U") in r["kotasyon_uyumsuz"]
    assert r["aralik_disi"] == [(601, "R")]
    assert r["eksik_alan"]["ATR"] == 1


def test_kisa_gecmis_perf_1m_3m_esit():
    r = V.kesit_denetle([kesit(601, {"BINANCE:YENIUSDT": par(**{"Perf.1M": 146.3, "Perf.3M": 146.3}, SMA50=None),
                                     "BINANCE:ESKIUSDT": par()})])
    assert r["kisa_gecmis"] == ["YENI"]
    assert r["eksik_alan"]["SMA50"] == 1


def test_kopya_parite():
    r = V.kesit_denetle([kesit(601, {"BINANCE:XUSDT": par(close=5, volume=77), "BINANCE:YUSDT": par(close=5, volume=77),
                                     "BINANCE:ZUSDT": par(close=6, volume=77)})])
    assert r["kopya"] == [(601, ["X", "Y"])]


def test_gunluk_kayit_denetimi():
    tam = {ad: 250.0 for ad in b.DEFTERLER}
    g1 = {"gun": 20817, "ts": 20817 * 86_400_000 + 600_000, "gecikme_dk": 0, "kacan_gun": 0, "deger": tam, "pozisyon": {}}
    g0 = {"gun": 20816, "ts": 20816 * 86_400_000, "deger": {k: v for k, v in tam.items() if k != "KT1-A"}}
    g3 = {"gun": 20819, "ts": 20818 * 86_400_000, "gecikme_dk": 45, "kacan_gun": 1,
          "deger": {k: v for k, v in tam.items() if k != "KT1-A"}, "pozisyon": {"KT1": ["a"] * 6}}
    r = V.gunluk_denetle([g3, g1, g0])
    assert r["eksik_gun"] == [20818]
    assert r["gec"] == [(20819, 45)]
    assert r["kacan"] == [(20819, 1)]
    assert r["ts_uyumsuz"] == [20819]
    assert r["eksik_defter"] == [(20819, ["KT1-A"])]
    assert r["fazla_pozisyon"] == [(20819, "KT1", 6)]


def test_kt5_ve_yukselen_ufuk_sapmasi_ve_bosluk():
    k = V.kt5_denetle([{"sembol": "BINANCE:SOLUSDT", "ufuk": "1s", "giris_ts": 0, "cikis_ts": H + 60_000, "gec": False},
                       {"sembol": "BINANCE:ARBUSDT", "ufuk": "4s", "giris_ts": 0, "cikis_ts": 5 * H, "gec": True}])
    assert k["ufuk_sapmasi"] == [("ARB", "4s", 300)]
    assert k["gec"] == 1

    def yr(saat, ufuk, n, sure):
        return {"saat": saat, "ufuk": ufuk, "giris_ts": 0, "cikis_ts": sure, "evren_n": n,
                "yukselen": {str(i): 0 for i in range(10)}, "dusen": {str(i): 0 for i in range(9)}}
    u = V.yukselen_denetle([yr(10, "1s", 150, H), yr(12, "1s", 30, H), yr(10, "4s", 150, 2 * H)])
    assert u["ufuk"]["1s"]["eksik_saat"] == [11]
    assert u["az_evren"] == [(12, "1s", 30)]
    assert len(u["eksik_grup"]) == 3              # dusen 9 < 10
    assert u["ufuk_sapmasi"] == [(10, "4s", 120)]


def test_denetle_ve_rapor_dizinden(tmp_path):
    (tmp_path / "kesit.jsonl").write_text(json.dumps(kesit(600, {"A": par()})) + "\nbozuk{\n")
    r = V.denetle(str(tmp_path))
    assert r["kesit"]["bozuk_satir"] == 1
    assert r["basit_gunluk"] is None
    metin = V.rapor(r)
    assert "kesit.jsonl" in metin and "dosya yok" in metin


def test_fiyat_adimi_kisitli_en_dar_spreadden():
    # A: spread bir kesitte %2,5, diğerinde %3 → en dar %2,5 (kısıtlı). B: %0,2 ve %0,1 → en dar %0,1 (kısıtlı değil).
    r = V.kesit_denetle([kesit(601, {"BINANCE:AUSDT": par(close=1, bid=0.9875, ask=1.0125),
                                     "BINANCE:BUSDT": par(close=1, bid=0.999, ask=1.001)}),
                         kesit(602, {"BINANCE:AUSDT": par(close=1, bid=0.985, ask=1.015, volume=2000),
                                     "BINANCE:BUSDT": par(close=1, bid=0.9995, ask=1.0005, volume=2000)})])
    assert r["adim_kisitli"] == [("A", 2.5)]
    assert abs(r["en_dar_spread"]["B"] - 0.001) < 1e-9


def test_fiyat_kontrol_sureklilik_esik_ve_yarim_spread_aciklamasi():
    satir = [{"ts": 10 * H + 5, "n": 92, "ortanca": 0.04, "p95": 0.2, "en_kotu": {"X": 0.3, "A": 1.27, "C": 0.9}},
             {"ts": 11 * H + 9, "n": 92, "ortanca": 0.15, "p95": 0.3, "en_kotu": {"Y": 0.2, "A": 1.26, "C": 0.9}},
             {"ts": 13 * H + 1, "n": 90, "ortanca": 0.03, "p95": 0.25, "en_kotu": {"Z": 0.2, "A": 1.26, "C": 0.8}}]
    r = V.fiyat_kontrol_denetle(satir, {"A": 0.0253, "C": 0.004})
    assert r["eksik_saat"] == [12] and r["tekrar_saat"] == []
    assert r["ortanca_asan"] == [(11, 0.15)]
    assert r["n_en_az"] == 90 and r["p95_en_cok"] == 0.3
    a = {x["sembol"]: x for x in r["aykiri"]}
    assert a["A"]["kayit"] == 3 and a["A"]["aciklama"] == "yarım spread"      # 1,27 ≤ 1,265·1,1 + 0,02
    assert a["C"]["aciklama"] == "yarım spread'i aşıyor"                               # 0,9 > 0,2·1,1 + 0,02
    assert a["X"]["aciklama"] == "kesitte yok"
    assert r["aykiri"][0]["sembol"] in ("A", "C")                             # en sık görülen önce


def test_denetle_fiyat_kontrolu_kesit_spreadiyle_birlestirir(tmp_path):
    (tmp_path / "kesit.jsonl").write_text(json.dumps(kesit(600, {"BINANCE:AUSDT": par(close=1, bid=0.99, ask=1.01)})) + "\n")
    (tmp_path / "fiyat_kontrol.jsonl").write_text(json.dumps({"ts": H, "n": 1, "ortanca": 1.0, "p95": 1.0,
                                                              "en_kotu": {"A": 1.0}}) + "\n")
    r = V.denetle(str(tmp_path))
    assert r["fiyat_kontrol"]["aykiri"][0]["aciklama"] == "yarım spread"
    metin = V.rapor(r)
    assert "fiyat_kontrol.jsonl" in metin and "yarım spread" in metin and "fiyat adımı kısıtlı" in metin
