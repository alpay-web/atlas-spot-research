"""V35 KT1-A / V36 KT1-A-R: kapısız eş; eski durum dosyası bozulmadan yüklenir."""
import random

from lab.basit import basit as b

EVREN = [b.BTC, b.ETH] + [f"BINANCE:S{i:02d}USDT" for i in range(40)]
G0 = 20_817


def _an(gun, sn=0):
    return gun * b.GUN_MS + (b.KARAR_DK * 60 + sn) * 1000


def _snaps(gun, btc_ay, tur=0):
    rng = random.Random(gun)
    d = {}
    for i, s in enumerate(EVREN):
        p = 100 + i + rng.uniform(-3, 3) + tur * 0.01
        d[s] = {"close": p, "bid": p * 0.9995, "ask": p * 1.0005, "ATR": p * 0.04, "Perf.1M": rng.uniform(-20, 20)}
    d[b.BTC]["Perf.1M"] = btc_ay
    return d


def _yurut(aile, gunler, btc_ay):
    raporlar = []
    for g in gunler:
        for k in range(20):                                 # kesinti (60 sn) sayılmayacak sıklıkta görüntü
            o = aile.gozle(_an(g, k * 10), _snaps(g, btc_ay, k))
            if o["gunluk"]:
                raporlar.append(o["gunluk"])
    return raporlar


def test_kapi_kapaliyken_yalniz_kapisiz_es_alir():
    a = b.BasitAile(EVREN, tohum=1)
    r = _yurut(a, [G0], btc_ay=-10)[0]
    assert r["KT1"]["gir"] == [] and not a.defter["KT1"].lotlar
    assert len(r["KT1-A"]["gir"]) == 5 and set(a.defter["KT1-A"].lotlar) == set(r["KT1-A"]["gir"])
    assert len(a.defter["KT1-A-R"].lotlar) == 5
    s = _snaps(G0, -10)
    assert r["KT1-A"]["gir"] == sorted((x for x in EVREN if s[x]["Perf.1M"] > 0), key=lambda x: -s[x]["Perf.1M"])[:5]


def test_kapi_acikken_kt1_ile_ayni():
    a = b.BasitAile(EVREN, tohum=1)
    for r in _yurut(a, range(G0, G0 + 12), btc_ay=10):
        assert r["KT1-A"]["gir"] == r["KT1"]["gir"] and r["KT1-A"]["cik"] == r["KT1"]["cik"]
    assert a.defter["KT1-A"].deger() == a.defter["KT1"].deger()


def test_eski_durum_yeni_defterleri_bos_baslatir():
    a = b.BasitAile(EVREN, tohum=1)
    _yurut(a, [G0], btc_ay=10)
    d = a.durum()
    for ad in ("KT1-A", "KT1-A-R"):
        del d["defter"][ad]
    y = b.BasitAile(EVREN, tohum=1)
    y.yukle(d)
    assert y.defter["KT1"].durum() == a.defter["KT1"].durum()
    assert y.defter["KT1-A"].deger() == 250 and not y.defter["KT1-A"].lotlar
