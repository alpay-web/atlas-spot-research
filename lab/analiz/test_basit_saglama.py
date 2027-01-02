"""K17 basit aile karar sağlaması: gerçek BasitAile ile üretilen kayıtlar temiz çıkmalı, kurcalanmış kayıtlar yakalanmalı."""
import copy
import json
import random

from lab.analiz import basit_saglama as bs
from lab.basit.basit import BTC, ETH, GUN_MS, BasitAile

GUN0 = 20800


def _simule(gun_sayisi=14, tohum=7, islemler=None):
    rng = random.Random(tohum)
    ev = [BTC, ETH] + [f"BINANCE:C{i:02d}USDT" for i in range(18)]
    px = {s: 1.0 + rng.random() for s in ev}
    perf = {s: rng.uniform(-20, 20) for s in ev}
    perf[BTC] = 5.0
    aile = BasitAile(ev, tohum=bs.TOHUM)
    gunluk, kesit = [], []

    def snaps(bump=0.0):
        return {s: {"close": px[s], "bid": px[s] * (0.999 - bump), "ask": px[s] * (1.001 + bump), "Perf.1M": perf[s],
                    "ATR": px[s] * 0.05} for s in ev}

    for g in range(GUN0, GUN0 + gun_sayisi):
        for s in ev:
            r = rng.gauss(0, 0.06)
            if s == "BINANCE:C03USDT" and g == GUN0 + 4:
                r = -0.35                                    # felaket çıkışını tetikler
            px[s] *= 1 + r
            perf[s] += rng.gauss(0, 6)
        perf[BTC] = 5.0 if (g - GUN0) % 6 < 4 else -5.0      # kapı açık/kapalı günler
        t0 = g * GUN_MS + 10 * 60_000
        for dt, bump in ((0, 0.0), (20_000, 0.0001), (40_000, 0.0002)):
            sn = snaps(bump)
            o = aile.gozle(t0 + dt, sn)
            if o["gunluk"]:
                gunluk.append(json.loads(json.dumps(o["gunluk"])))
                kesit.append({"ts": t0 + dt, "dilim": 0, "gec_dk": 0.0, "d": json.loads(json.dumps(sn))})
        for dt in range(1, 20):                              # gün içi görüntüler (kesinti yok)
            aile.gozle(t0 + dt * 45_000 + 40_000, snaps(0.0003 * (dt % 2)))
    durum = {"basit": json.loads(json.dumps(aile.durum()))}
    if islemler is not None:
        islemler += [json.loads(json.dumps(t)) for d in aile.defter.values() for t in d.kapanan]
    return gunluk, kesit, durum


def _sonuc(gunluk, kesit, durum):
    return bs.Saglama(gunluk, kesit, durum).calistir().satirlar


def test_gercek_aile_temiz_cikar():
    gunluk, kesit, durum = _simule()
    s = _sonuc(gunluk, kesit, durum)
    assert s["UYUŞMAZLIK"] == [], s["UYUŞMAZLIK"]
    assert s["sınırda"] == []
    assert s["uyumlu"] > 100
    # sınama boş değil: girişler, felaket ve trend_bitti çıkışları ve rastgele eş girişleri oldu
    assert any(k["KT1"]["gir"] for k in gunluk)
    nedenler = {why for k in gunluk for ad in ("KT1", "E1", "KT1-A") for _, why in k[ad]["cik"]}
    assert "felaket" in nedenler and "trend_bitti" in nedenler
    assert any(k["E1"]["r_gir"] for k in gunluk)
    assert any(not k["KT1"]["kapi"] for k in gunluk) and any(k["KT1"]["kapi"] for k in gunluk)


def test_kurcalanmis_giris_yakalanir():
    gunluk, kesit, durum = _simule()
    i = next(i for i, k in enumerate(gunluk) if k["KT1-A"]["gir"])
    gunluk[i]["KT1-A"]["gir"] = gunluk[i]["KT1-A"]["gir"][1:]
    s = _sonuc(gunluk, kesit, durum)
    assert any("KT1-A: giriş" in x for x in s["UYUŞMAZLIK"])


def test_dolum_kaybi_sureklilikte_yakalanir():
    gunluk, kesit, durum = _simule()
    i = next(i for i, k in enumerate(gunluk[:-1]) if k["E1"]["gir"])
    kayip = gunluk[i]["E1"]["gir"][0]
    for k in gunluk[i + 1:]:
        if kayip in k["pozisyon"]["E1"]:
            k["pozisyon"]["E1"].remove(kayip)
    s = _sonuc(gunluk, kesit, durum)
    assert any("E1: pozisyon" in x and "dolum kaybı" in x for x in s["UYUŞMAZLIK"])


def test_rastgele_es_oynatma_ve_tohum():
    gunluk, kesit, durum = _simule()
    i = next(i for i, k in enumerate(gunluk) if k["KT1"]["r_gir"])
    bozuk = copy.deepcopy(gunluk)
    bozuk[i]["KT1"]["r_gir"] = sorted(bozuk[i]["KT1"]["r_gir"])[::-1][:-1] + ["BINANCE:YOKUSDT"]
    assert any("KT1-R: yeniden oynatma" in x for x in _sonuc(bozuk, kesit, durum)["UYUŞMAZLIK"])
    yanlis_tohum = bs.Saglama(gunluk, kesit, durum, tohum=1).calistir().satirlar
    assert any("yeniden oynatma" in x for x in yanlis_tohum["UYUŞMAZLIK"])


def test_degerleme_ve_e2_yakalanir():
    gunluk, kesit, durum = _simule()
    bozuk = copy.deepcopy(gunluk)
    son = bozuk[-1]
    ad = next(a for a, d in durum["basit"]["defter"].items() if d["lotlar"] and not d["bekleyen"]
              and set(son["pozisyon"][a]) == set(d["lotlar"]))
    son["deger"][ad] += 5.0
    e2 = next(k for k in bozuk if "E2" in k)
    e2["E2"][BTC] *= 1.2
    s = _sonuc(bozuk, kesit, durum)["UYUŞMAZLIK"]
    assert any(f"{ad}: değer" in x for x in s)
    assert any("E2 BTCUSDT: ağırlık" in x for x in s)


def test_iki_istek_arasi_sinir_farki_sinirda_sayilir():
    gunluk, kesit, durum = _simule()
    # 6. sıradan sonraki, hiçbir defterde tutulmayan pozitif bir pariteyi sıfırın hemen altına it: girişler değişmez,
    # yalnız aday sayısı bir değişir (iki ayrı istek arasında sınırdaki paritenin işaret değiştirmesi)
    secim = None
    for i, k in enumerate(gunluk):
        d = kesit[i]["d"]
        aday, _ = bs.aday_listesi(d, sorted(d), False)
        tutulan = {s for poz in k["pozisyon"].values() for s in poz}
        secim = next(((i, s) for s in reversed(aday[6:]) if s not in tutulan and s != BTC), None)
        if secim:
            break
    assert secim, "simülasyonda uygun parite yok"
    i, s0 = secim
    d = kesit[i]["d"]
    d[s0]["Perf.1M"] = -0.2
    s = _sonuc(gunluk, kesit, durum)
    assert not any("aday sayısı" in x for x in s["UYUŞMAZLIK"])
    assert any("aday sayısı" in x for x in s["sınırda"])


def test_rapor_canli_dizin_bicimi(tmp_path):
    gunluk, kesit, durum = _simule(gun_sayisi=9)
    (tmp_path / "basit_gunluk.jsonl").write_text("".join(json.dumps(k) + "\n" for k in gunluk))
    (tmp_path / "kesit.jsonl").write_text("".join(json.dumps(k) + "\n" for k in kesit))
    (tmp_path / "state.json").write_text(json.dumps(durum))
    metin, n = bs.rapor(str(tmp_path))
    assert n == 0
    assert "0 UYUŞMAZLIK" in metin and "basit_trades.jsonl bu dizinde yok" in metin
    assert bs.main([str(tmp_path)]) == 0


def test_islem_dosyasi_varsa_felaket_kesin_dogrulanir():
    islemler = []
    gunluk, kesit, durum = _simule(islemler=islemler)
    assert any(t["cikis_nedeni"] == "felaket" for t in islemler)
    s = bs.Saglama(gunluk, kesit, durum, islemler=islemler).calistir().satirlar
    assert s["UYUŞMAZLIK"] == [] and s["sınırda"] == [] and s["doğrulanamadı"] == []
    # giriş fiyatı kesin bilinince felaket kararının kurcalanması yakalanır
    i = next(i for i, k in enumerate(gunluk) for ad in ("KT1", "E1", "KT1-A") if any(w == "felaket" for _, w in k[ad]["cik"]))
    ad = next(a for a in ("KT1", "E1", "KT1-A") if any(w == "felaket" for _, w in gunluk[i][a]["cik"]))
    gunluk[i][ad]["cik"] = [[x, "trend_bitti" if w == "felaket" else w] for x, w in gunluk[i][ad]["cik"]]
    s = bs.Saglama(gunluk, kesit, durum, islemler=islemler).calistir().satirlar
    assert any(f"{ad}: çıkış" in x for x in s["UYUŞMAZLIK"])
