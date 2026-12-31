"""P1 paralel ölçüm: bilinen avantajı bulur, gürültüde bulmaz, ileri bakmaz, dilim başına bir kez kaydeder."""
import random

import pytest

from lab import paralel as p


def _dunya(gun, avantaj, tohum=3, n=93):
    """Günlük getiri = gürültü + avantaj * (Perf.1M sırası). Perf.1M her gün yeniden çekilir."""
    rng = random.Random(tohum)
    fiyat = {f"S{i}": 100.0 for i in range(n)}
    out = []
    for g in range(gun):
        d = {}
        for s, f in fiyat.items():
            v = {a: rng.uniform(1, 2) for a in p.ALANLAR}
            v.update({"close": f, "bid": f * 0.9998, "ask": f * 1.0002,
                      "Perf.1M": rng.uniform(-1, 1)})
            d[s] = v
        out.append({"ts": 0, "dilim": g * p.GUN_DILIM, "d": d})
        for s in fiyat:
            fiyat[s] *= 1 + rng.gauss(0, 0.03) + avantaj * d[s]["Perf.1M"]
    return out


def _bul(sonuc, ad, ufuk):
    return next(r for r in sonuc if r["sinyal"] == ad and r["ufuk"] == ufuk)


def test_gercek_avantaj_bulunur():
    r = _bul(p.degerlendir(_dunya(60, 0.02)), "mom_1a", "1g")
    assert r["ic_t"] > p.esik() and r["evrene_fark"] > 0.005 and r["rastgele_yuzdelik"] == 1.0
    assert r["gun"] == 59


def test_gurultude_esik_asilmaz():
    asan = sum(abs(r["ic_t"]) > p.esik() for t in range(5) for r in p.degerlendir(_dunya(60, 0.0, tohum=t), rastgele=5)
               if r["ufuk"] == "1g")
    assert asan == 0


def test_maliyet_dusulur():
    d = {"X": {"close": 100.0, "bid": 99.9, "ask": 100.1}}
    brut, net = p.getiriler(d, d)["X"]
    assert brut == 0 and net == pytest.approx(99.9 * 0.999 / (100.1 * 1.001) - 1)


def test_eksik_cikis_gunu_atlanir():
    w = _dunya(10, 0.0)
    del w[5]
    assert _bul(p.degerlendir(w, rastgele=2), "mom_1a", "1g")["gun"] == 7


def test_kaydedici_dilimde_bir_kez_ve_hatada_tekrar():
    k, c = p.Kaydedici(), []
    t0 = p.DILIM_MS * 100 + p.KAYMA_MS

    def cek():
        c.append(1)
        if len(c) == 1:
            raise OSError("ağ")
        return {"A": {"close": 1}}
    with pytest.raises(OSError):
        k.gozle(t0, cek)
    assert k.gozle(t0 + 10_000, cek) is None                # 10 dk bekler
    assert k.gozle(t0 + 600_000, cek)["dilim"] == 100
    assert k.gozle(t0 + 700_000, cek) is None               # aynı dilimde ikinci kayıt yok
    assert k.gozle(t0 + p.DILIM_MS, cek)["dilim"] == 101
    assert len(c) == 3


def test_newey_west_ortusmede_t_kuculur():
    x = [1.0, 1.0, 1.0, -0.5, -0.5, -0.5] * 6
    assert abs(p.nw_t(x, 2)) < abs(p.nw_t(x, 0))


def test_duyarlilik_kumeleri_ve_cikarma():
    w = _dunya(12, 0.0)
    w[3]["d"]["S1"]["Perf.3M"] = w[3]["d"]["S1"]["Perf.1M"]
    w[3]["d"]["S2"]["bid"] = w[3]["d"]["S2"]["ask"] * 0.95
    onceki = {"ts": 0, "dilim": 3 * p.GUN_DILIM - 1, "d": {"S4": {"volume": 0.5}, "S5": {"volume": 99}}}
    k = p.duyarlilik_kumeleri([*w, onceki])
    d = 3 * p.GUN_DILIM
    assert (k["kisa_gecmis"][d], k["genis_spread"][d], k["bayat"][d]) == ({"S1"}, {"S2"}, {"S4"})
    assert p.degerlendir(w, cikar={}) == p.degerlendir(w)
    assert "Duyarlılık" in p.rapor(w)
