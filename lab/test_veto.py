import datetime as dt

from lab.veto import (
    BTC,
    DK,
    K1Sayac,
    k1_golge,
    k1_kosulu,
    olay_ms,
    ozet,
    t1_etiket,
    t1_pencereleri,
    takvim_oku,
)


def ms(y, a, g, sa=0, dk=0):
    return int(dt.datetime(y, a, g, sa, dk, tzinfo=dt.timezone.utc).timestamp() * 1000)


def test_et_utc_yaz_saati():
    assert olay_ms({"tarih": "2027-01-13", "saat_et": "08:30"}) == ms(2027, 1, 13, 13, 30)   # EST = UTC-5
    assert olay_ms({"tarih": "2027-06-10", "saat_et": "08:30"}) == ms(2027, 6, 10, 12, 30)   # EDT = UTC-4
    assert olay_ms({"tarih": "2027-11-17", "saat_et": "14:00"}) == ms(2027, 11, 17, 19, 0)   # 7 Kasım'dan sonra EST


def test_takvim_ve_karar_yok_toplantisi():
    olaylar = takvim_oku()
    assert all(o["tur"] in ("CPI", "FOMC") for o in olaylar)
    p = t1_pencereleri(olaylar)
    fomc = [x for x in p if x[2] == "FOMC"]
    assert len(fomc) == len([o for o in olaylar if o["tur"] == "FOMC"]) - 1     # 2027-10-27 strateji toplantısı
    assert t1_etiket(ms(2027, 10, 27, 18, 30), p) is None


def test_t1_pencere_sinirlari():
    p = t1_pencereleri([{"tur": "CPI", "tarih": "2027-01-13", "saat_et": "08:30"},
                        {"tur": "FOMC", "tarih": "2027-01-27", "saat_et": "14:00", "karar": True}])
    assert t1_etiket(ms(2027, 1, 13, 12, 59), p) is None
    assert t1_etiket(ms(2027, 1, 13, 13, 0), p) == "CPI"
    assert t1_etiket(ms(2027, 1, 13, 14, 29), p) == "CPI"
    assert t1_etiket(ms(2027, 1, 13, 14, 30), p) is None
    assert t1_etiket(ms(2027, 1, 27, 18, 30), p) == "FOMC"
    assert t1_etiket(ms(2027, 1, 27, 20, 59), p) == "FOMC"
    assert t1_etiket(ms(2027, 1, 27, 21, 0), p) is None


def test_t1_funding():
    assert t1_etiket(ms(2027, 2, 1, 7, 55), []) == "FUNDING"
    assert t1_etiket(ms(2027, 2, 1, 16, 5), []) == "FUNDING"
    assert t1_etiket(ms(2027, 2, 1, 23, 56), []) == "FUNDING"
    assert t1_etiket(ms(2027, 2, 1, 16, 6), []) is None


def test_gunluk_karar_saati_hicbir_t1_penceresine_dusmez():
    """Basit aile 00:10 UTC'de karar verir: T1 (madde 9.1) o aileye uygulanırsa hiçbir gün değişmez."""
    p = t1_pencereleri(takvim_oku())
    g = dt.date(2026, 12, 1)
    while g < dt.date(2028, 1, 1):
        assert t1_etiket(ms(g.year, g.month, g.day, 0, 10), p) is None
        g += dt.timedelta(days=1)


def _snaps(n_dusen, n=10, btc15=0.0, fiyat=100.0):
    s = {f"BINANCE:X{i}USDT": {"close": fiyat, "change|5": -1.5 if i < n_dusen else 0.2} for i in range(n - 1)}
    s[BTC] = {"close": fiyat, "change|5": -1.5 if n_dusen >= n else 0.0, "change|15": btc15}
    return s


def test_k1_kosulu():
    assert k1_kosulu(_snaps(5))[0]                 # 5/10 = %50
    assert not k1_kosulu(_snaps(4))[0]
    assert k1_kosulu(_snaps(0, btc15=-2.0))[0]     # BTC tek başına
    assert not k1_kosulu(_snaps(0, btc15=-1.99))[0]
    assert k1_kosulu({})[0] is False


def test_k1_sayac_her_tetik_sifirlar():
    s = K1Sayac()
    t0 = ms(2027, 1, 5)
    assert s.gozle(t0, _snaps(6))[:2] == (True, True)
    assert s.gozle(t0 + 30 * DK, _snaps(6))[:2] == (True, False)      # aynı bölüm, sayaç uzar
    assert s.gozle(t0 + 89 * DK, _snaps(0))[:2] == (True, False)
    assert s.gozle(t0 + 90 * DK, _snaps(0))[:2] == (False, False)
    assert s.gozle(t0 + 91 * DK, _snaps(6))[:2] == (True, True)       # yeni bölüm


def test_k1_golge_ileri_getiri_ve_taban():
    t0 = ms(2027, 1, 5)
    kay = [(t0 + i * DK, _snaps(6 if i == 10 else 0, fiyat=100.0 + (i >= 70) * 2)) for i in range(300)]
    bolumler, taban = k1_golge(kay)
    assert len(bolumler) == 1
    b = bolumler[0]
    assert b["ts"] == t0 + 10 * DK and b["sure_dk"] == 60
    assert abs(b["r60"] - 2.0) < 1e-9                 # 10. dk'dan 70. dk'ya fiyat %2 arttı
    assert b["r240"] is not None and b["r1440"] is None   # veri bitti
    assert len(taban) == 5 and taban[0]["ts"] == t0 and taban[1]["ts"] == t0 + 70 * DK   # 60. dk vetoda, ilk serbest 70
    o = ozet(bolumler, taban)
    assert o["bolum"] == 1 and o["60dk"]["gun"] == 1 and o["60dk"]["t"] is None


def test_k1_golge_bosluk_olcum_yok():
    t0 = ms(2027, 1, 5)
    kay = [(t0, _snaps(6)), (t0 + 70 * DK, _snaps(0, fiyat=110.0))]    # 60. dk'da görüntü yok (lab kapalı)
    bolumler, _ = k1_golge(kay)
    assert bolumler[0]["r60"] is None
