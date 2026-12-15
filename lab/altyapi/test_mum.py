"""1 dk mum kurucu, üst zaman dilimi toplayıcı, mum defteri (JSON durum, saatlik gzip) testleri."""
import gzip
import json
import os

from hypothesis import given, settings
from hypothesis import strategies as st

from lab.altyapi.gosterge import GostergeSeti
from lab.altyapi.mum import ALANLAR_1M, Mum, MumDefteri, MumKurucu, Toplayici, gozlem_al, oku_saatlik, yaz_saatlik

DK = 60_000
T0 = 1_765_500_000_000 // 3_600_000 * 3_600_000   # bir saat başı (UTC)


def test_alanlar():
    assert ALANLAR_1M == ["open|1", "high|1", "low|1", "close|1", "volume|1"]


def test_gozlem_al_eksik_ve_gecersiz():
    ok = {"open|1": 1.0, "high|1": 1.2, "low|1": 0.9, "close|1": 1.1, "volume|1": 5.0}
    assert gozlem_al(ok) == (1.0, 1.2, 0.9, 1.1, 5.0)
    assert gozlem_al({**ok, "high|1": None}) is None
    assert gozlem_al({**ok, "high|1": 0.8}) is None          # h < l
    assert gozlem_al({**ok, "close|1": 1.5}) is None         # kapanış aralık dışında
    assert gozlem_al({**ok, "volume|1": -1}) is None


def test_ayni_dakika_guncellenir_yeni_dakikada_kapanir():
    k = MumKurucu()
    assert k.gozle(T0 + 5_000, 1.0, 1.0, 1.0, 1.0, 1.0) == []
    assert k.gozle(T0 + 15_000, 1.0, 1.2, 0.9, 1.1, 3.0) == []
    assert k.acik.h == 1.2 and k.acik.v == 3.0 and k.acik.n == 2
    (m,) = k.gozle(T0 + DK + 5_000, 1.1, 1.1, 1.05, 1.05, 0.5)
    assert (m.t, m.o, m.h, m.l, m.c, m.v) == (T0, 1.0, 1.2, 0.9, 1.1, 3.0)
    assert not m.belirsiz
    assert k.acik.t == T0 + DK


def test_yinelenen_ve_bayat_ayiklanir():
    k = MumKurucu()
    k.gozle(T0 + 5_000, 1.0, 1.1, 0.9, 1.0, 2.0)
    k.gozle(T0 + 15_000, 1.0, 1.1, 0.9, 1.0, 2.0)          # aynı görüntü
    k.gozle(T0 + 25_000, 1.0, 1.05, 0.95, 1.0, 1.0)        # aynı mumun daha eski hali (hacim geriledi)
    assert k.sayac["yinelenen"] == 1 and k.sayac["bayat"] == 1
    assert k.acik.v == 2.0 and k.acik.n == 1


def test_gecikmeli_guncelleme_onceki_mumu_tamamlar():
    """TV akışı ~15-30 sn gecikebilir: yeni dakikanın ilk görüntüsü hâlâ eski mumu gösterebilir."""
    k = MumKurucu()
    k.gozle(T0 + 50_000, 1.0, 1.1, 0.9, 1.0, 2.0)
    assert k.gozle(T0 + DK + 5_000, 1.0, 1.3, 0.9, 1.2, 4.0) == []     # aynı açılış, büyüyen mum -> T0 mumu
    assert k.acik.t == T0 and k.acik.h == 1.3
    (m,) = k.gozle(T0 + DK + 25_000, 1.2, 1.2, 1.2, 1.2, 0.1)
    assert m.t == T0 and m.c == 1.2 and k.acik.t == T0 + DK


def test_gecikme_penceresi_disinda_ayni_acilisli_buyuyen_mum_yenidir():
    k = MumKurucu()
    k.gozle(T0 + 50_000, 1.0, 1.1, 0.9, 1.0, 2.0)
    (m,) = k.gozle(T0 + DK + 40_000, 1.0, 1.2, 0.9, 1.1, 3.0)   # 40 sn > 30 sn gecikme penceresi
    assert m.t == T0 and k.acik.t == T0 + DK


def test_duz_fiyatta_ayni_acilisli_yeni_mum_hacim_sifirlanmasindan_anlasilir():
    k = MumKurucu()
    k.gozle(T0 + 30_000, 1.0, 1.0, 1.0, 1.0, 5.0)
    (m,) = k.gozle(T0 + DK + 20_000, 1.0, 1.0, 1.0, 1.0, 0.3)
    assert m.t == T0 and k.acik.t == T0 + DK


def test_kapanmis_mumun_bayat_tekrari_yeni_mum_acmaz():
    k = MumKurucu()
    k.gozle(T0 + 30_000, 1.0, 1.1, 0.9, 1.05, 2.0)
    k.gozle(T0 + DK + 30_000, 1.05, 1.06, 1.04, 1.05, 0.2)
    assert k.gozle(T0 + DK + 40_000, 1.0, 1.1, 0.9, 1.05, 2.0) == []   # eski T0 mumu yeniden göründü
    assert k.sayac["bayat"] == 1 and k.acik.t == T0 + DK


def test_bosluk_sonrasi_mum_ve_eski_mum_zaman_asimiyla_kapanir():
    k = MumKurucu()
    k.gozle(T0 + 30_000, 1.0, 1.1, 0.9, 1.05, 2.0)
    assert [m.t for m in k.kapat_eski(T0 + DK + 59_000)] == []
    (m,) = k.kapat_eski(T0 + 2 * DK)
    assert m.t == T0 and k.acik is None
    k.gozle(T0 + 5 * DK + 30_000, 2.0, 2.0, 2.0, 2.0, 1.0)
    assert k.acik.t == T0 + 5 * DK


def test_ayni_dakikada_farkli_acilis_belirsiz_isaretlenir():
    k = MumKurucu()
    k.gozle(T0 + 10_000, 1.0, 1.1, 0.9, 1.05, 2.0)
    (m,) = k.gozle(T0 + 40_000, 1.05, 1.06, 1.04, 1.05, 0.2)
    assert m.t == T0
    assert k.acik.t == T0 + DK and k.acik.belirsiz


def test_kurucu_durum_json():
    k = MumKurucu()
    k.gozle(T0 + 10_000, 1.0, 1.1, 0.9, 1.05, 2.0)
    k2 = MumKurucu()
    k2.yukle(json.loads(json.dumps(k.durum())))
    assert k2.acik == k.acik
    (m,) = k2.gozle(T0 + DK + 10_000, 1.05, 1.05, 1.05, 1.05, 0.1)
    assert m == k.acik


# ---------------- toplayıcı ----------------
def _bir_dk(i, o=None, c=None):
    o = 100 + i if o is None else o
    c = o + 0.5 if c is None else c
    return Mum(T0 + i * DK, o, max(o, c) + 1, min(o, c) - 1, c, 1.0 + i)


def test_15dk_toplama_utc_izgarasi():
    t = Toplayici(15)
    kapanan = []
    for i in range(31):
        kapanan += t.ekle(_bir_dk(i))
    assert len(kapanan) == 2
    a, b = kapanan
    assert a.t == T0 and b.t == T0 + 15 * DK
    assert a.o == 100 and a.c == 114.5 and a.h == 115.5 and a.l == 99 and a.n == 15
    assert a.v == sum(1.0 + i for i in range(15))
    k = t.kismi()
    assert k.t == T0 + 30 * DK and k.n == 1


def test_kismi_acik_1dk_ile_birlesir():
    t = Toplayici(5)
    for i in range(3):
        t.ekle(_bir_dk(i))
    acik = _bir_dk(3, o=103, c=90)
    k = t.kismi(acik)
    assert k.t == T0 and k.c == 90 and k.l == 89 and k.n == 4
    assert t.kismi().c == 102.5                       # kismi durumu değiştirmez
    yeni = _bir_dk(5)                                  # açık 1 dk bir sonraki 5 dk kovasında
    assert t.kismi(yeni).t == T0 + 5 * DK


def test_4s_izgarasi_utc_0_4_8():
    t = Toplayici(240)
    m = Mum(T0 // (4 * 3_600_000) * (4 * 3_600_000) + 3 * 3_600_000 + 7 * DK, 1, 1, 1, 1, 1)
    t.ekle(m)
    assert t.kismi().t % (4 * 3_600_000) == 0


@settings(max_examples=100)
@given(st.lists(st.floats(min_value=1, max_value=1000), min_size=1, max_size=200), st.sampled_from([5, 15, 60]))
def test_toplama_ozellikleri(fiyatlar, dk):
    t = Toplayici(dk)
    bars = [Mum(T0 + i * DK, p, p * 1.01, p * 0.99, p, 1.0) for i, p in enumerate(fiyatlar)]
    out = []
    for b in bars:
        out += t.ekle(b)
    out.append(t.kismi())
    assert sum(m.n for m in out) == len(bars)
    assert abs(sum(m.v for m in out) - len(bars)) < 1e-9
    assert max(m.h for m in out) == max(b.h for b in bars)
    for m in out:
        assert m.t % (dk * DK) == 0 and m.l <= min(m.o, m.c) and m.h >= max(m.o, m.c)


# ---------------- defter ----------------
def _snap(o, h, low, c, v, **ek):
    return {"open|1": o, "high|1": h, "low|1": low, "close|1": c, "volume|1": v, **ek}


def test_defter_kapanan_mumlar_ve_gostergeler(tmp_path):
    d = MumDefteri(tfs=(5,), aileler=("tv", "atlas"))
    tum = []
    for i in range(30):
        p = 100 + (i % 7)
        tum += d.gozle(T0 + i * DK + 30_000, {"A": _snap(p, p + 1, p - 1, p + 0.5, 1.0), "B": _snap(1, 1, 1, 1, 0)})
    bir = [m for s, tf, m in tum if s == "A" and tf == 1]
    bes = [m for s, tf, m in tum if s == "A" and tf == 5]
    assert len(bir) == 29 and len(bes) == 5
    al = d.alanlar("A", "tv")
    assert set(al) >= {"RSI|5", "EMA9|5", "BB.upper|5", "ADX|5", "close|5"}
    assert al["close|5"] == 100 + 29 % 7 + 0.5        # açık mumla (repaint) hesap
    at = d.alanlar("A", "atlas")
    assert at["EMA9|5"] is not None and al["RSI|5"] is None      # 6 adet 5 dk mum: RSI14 henüz ısınmadı
    # durum JSON gidiş-dönüş, aynı devam
    d2 = MumDefteri(tfs=(5,), aileler=("tv", "atlas"))
    d2.yukle(json.loads(json.dumps(d.durum())))
    assert d2.alanlar("A", "tv") == al
    s = {"A": _snap(200, 201, 199, 200, 1.0)}
    assert d.gozle(T0 + 31 * DK, s) == d2.gozle(T0 + 31 * DK, s)
    assert d.alanlar("A", "tv") == d2.alanlar("A", "tv")


def test_defter_gostergesi_toplu_hesapla_ayni():
    """Defterin açık mumla güncellediği gösterge, kapanan 5 dk mumlarından sıfırdan kurulanla aynı."""
    d = MumDefteri(tfs=(5,), aileler=("tv",))
    kap = []
    for i in range(100):
        p = 100 + (i * 37 % 11) - 5
        for sn in (5_000, 25_000, 45_000):
            kap += [m for s, tf, m in d.gozle(T0 + i * DK + sn, {"A": _snap(p, p + sn / 1e4, p - 1, p, sn / 1e3)})
                    if tf == 5]
    g = GostergeSeti("tv")
    for m in kap:
        g.ekle(m)
    g.ekle(d.acik("A", 5))
    beklenen = {f"{k}|5": v for k, v in g.degerler().items()}
    al = d.alanlar("A", "tv")
    for k, v in beklenen.items():
        assert al[k] == v, k


def test_isitma_gecmis_mumla(tmp_path):
    d = MumDefteri(tfs=(15,), aileler=("tv",))
    d.isit("A", [_bir_dk(i) for i in range(15 * 30)])
    assert d.alanlar("A", "tv")["RSI|15"] is not None


def test_saatlik_gzip_yaz_oku(tmp_path):
    kay = [("A", Mum(T0 + 59 * DK, 1, 2, 0.5, 1.5, 3.0, 2)), ("B", Mum(T0 + 60 * DK, 1, 1, 1, 1, 0.0, 1, True))]
    yaz_saatlik(str(tmp_path), kay)
    yaz_saatlik(str(tmp_path), kay[:1])
    dosyalar = sorted(os.listdir(tmp_path))
    assert len(dosyalar) == 2 and all(f.startswith("mum1m_") and f.endswith(".jsonl.gz") for f in dosyalar)
    geri = oku_saatlik(os.path.join(tmp_path, dosyalar[0]))
    assert geri == [kay[0], kay[0]]
    with gzip.open(os.path.join(tmp_path, dosyalar[1]), "rt") as f:
        assert json.loads(f.readline())["s"] == "B"


@settings(max_examples=150)
@given(st.lists(st.tuples(st.integers(min_value=1, max_value=4),            # dakikadaki büyüme adımı
                          st.lists(st.sampled_from(["normal", "yinele", "bayat"]), min_size=0, max_size=4),
                          st.booleans()),                                   # açılış bir önceki kapanışa eşit mi
                min_size=2, max_size=25))
def test_kurucu_karisik_akistan_gercek_mumlari_kurar(dakikalar):
    """Her dakikanın mumu büyüyen görüntülerle gelir; araya yinelenen ve aynı mumun eski hali karışır.
    Kapanan mumlar gerçek son hallere eşit olmalı."""
    k = MumKurucu()
    gercek, kapanan = [], []
    fiyat = 100.0
    for i, (adim, araya, ayni_acilis) in enumerate(dakikalar):
        o = fiyat if ayni_acilis else fiyat + 0.25
        haller = [(o, o + (j + 1) * 0.1, o - (j + 1) * 0.05, o + (j + 1) * 0.01, 1.0 + j) for j in range(adim)]
        ts = T0 + i * DK + 1_000
        for j, h in enumerate(haller):
            kapanan += k.gozle(ts, *h)
            ts += 1_000
            for tur in araya if j == len(haller) - 1 else []:
                if tur == "yinele":
                    kapanan += k.gozle(ts, *h)
                elif tur == "bayat" and j > 0:
                    kapanan += k.gozle(ts, *haller[0])
                ts += 1_000
        gercek.append(Mum(T0 + i * DK, *haller[-1], n=0))
        fiyat = haller[-1][3]
    kapanan += k.kapat_eski(T0 + (len(dakikalar) + 5) * DK)
    assert [(m.t, m.o, m.h, m.l, m.c, m.v) for m in kapanan] == [(m.t, m.o, m.h, m.l, m.c, m.v) for m in gercek]
    assert not any(m.belirsiz for m in kapanan)
