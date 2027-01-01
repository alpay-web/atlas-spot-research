import json

from lab.basit import duyarlilik as du
from lab.basit.basit import GUN_MS
from lab.paralel import DILIM_MS, KAYMA_MS

G = 20818                       # karar günü
D = G * 6                       # o günün 00:10 kesiti


def _p(close=1.0, bid=0.999, ask=1.001, volume=100.0, p1=5.0, p3=10.0):
    return {"close": close, "bid": bid, "ask": ask, "volume": volume, "Perf.1M": p1, "Perf.3M": p3}


def _kesit():
    onceki = {"BINANCE:A": _p(volume=100), "BINANCE:B": _p(volume=100), "BINANCE:C": _p(), "BINANCE:D": _p()}
    gun = {"BINANCE:A": _p(volume=150),                       # bayat: hacim devrilmemiş
           "BINANCE:B": _p(volume=10, p1=20.0, p3=20.0),      # kısa geçmiş
           "BINANCE:C": _p(volume=10, bid=0.98, ask=1.0),     # spread ~%2
           "BINANCE:D": _p(volume=10)}                        # temiz
    return [{"dilim": D - 1, "ts": 0, "d": onceki}, {"dilim": D, "ts": 0, "d": gun}]


def _lot(maliyet, deger, gun=G, ts=None):
    return {"qty": deger, "son_fiyat": 1.0, "maliyet": maliyet, "giris_gun": gun, "giris_ts": ts or gun * GUN_MS + 600_000}


def test_dilim_birlesir_ve_ana_defter_degerine_esit():
    ts = G * GUN_MS + 600_000
    islemler = [{"defter": "E2", "sembol": "BINANCE:D", "giris_ts": ts, "pnl": 1.5},       # kısmi satış
                {"defter": "KT1-A", "sembol": "BINANCE:A", "giris_ts": ts, "pnl": -2.0}]
    durum = {"defter": {"E2": {"lotlar": {"BINANCE:D": _lot(30.0, 31.0, ts=ts)}}}}
    ds = du.dilimler(islemler, durum)
    assert len(ds) == 2
    e2 = next(r for r in ds if r["defter"] == "E2")
    assert e2["pnl"] == 2.5 and e2["acik"] and e2["gun"] == G


def test_uc_cikarma_dogru_dilimleri_atar():
    durum = {"defter": {"KT1-A": {"lotlar": {"BINANCE:A": _lot(50, 45), "BINANCE:B": _lot(50, 60),
                                             "BINANCE:C": _lot(50, 40), "BINANCE:D": _lot(50, 52)}}}}
    t = du.defter_tablosu(du.dilimler([], durum), _kesit())["KT1-A"]
    assert t["dilim"] == 4 and t["acik"] == 4 and t["pnl"] == -3 and t["bilinmiyor"] == 0
    assert t["bayat"] == {"n": 1, "pnl": 2, "pariteler": ["A"]}
    assert t["kisa_gecmis"] == {"n": 1, "pnl": -13, "pariteler": ["B"]}
    assert t["genis_spread"] == {"n": 1, "pnl": 7, "pariteler": ["C"]}
    assert t["sermaye"] == 250
    assert du.defter_tablosu([], _kesit())["KT1"]["dilim"] == 0      # boş defter de satır alır


def test_kesit_yoksa_bilinmiyor_ve_cikarilmaz():
    durum = {"defter": {"E1": {"lotlar": {"BINANCE:A": _lot(50, 45, gun=G - 1)}}}}
    t = du.defter_tablosu(du.dilimler([], durum), _kesit())["E1"]
    assert t["bilinmiyor"] == 1 and t["bayat"]["n"] == 0 and t["bayat"]["pnl"] == -5


def test_kt5_kesit_dilimi_ve_gec_kollar():
    giris = D * DILIM_MS + KAYMA_MS + 3_600_000           # 01:10 UTC → 00:10 kesiti
    kollar = [{"sembol": "BINANCE:C", "ufuk": "1s", "giris_ts": giris, "net": -0.02, "gec": False},
              {"sembol": "BINANCE:D", "ufuk": "1s", "giris_ts": giris, "net": 0.01, "gec": False},
              {"sembol": "BINANCE:D", "ufuk": "1s", "giris_ts": giris, "net": 0.5, "gec": True},
              {"sembol": "BINANCE:B", "ufuk": "4s", "giris_ts": giris + 4 * 3_600_000, "net": 0.03, "gec": False}]
    t = du.kt5_tablosu(kollar, _kesit())
    assert t["1s"]["n"] == 2 and abs(t["1s"]["net"] + 0.005) < 1e-12
    assert t["1s"]["genis_spread"] == {"n": 1, "net": 0.01}
    assert t["4s"]["bilinmiyor"] == 1 and t["4s"]["kisa_gecmis"]["n"] == 0   # 05:10 kesiti yok
    assert t["7g"]["n"] == 0 and t["7g"]["net"] is None
    assert "bayat" not in t["1s"]


def test_rapor_dizinden(tmp_path):
    (tmp_path / "kesit.jsonl").write_text("\n".join(json.dumps(r) for r in _kesit()) + "\n")
    durum = {"basit": {"defter": {"KT1-A": {"lotlar": {"BINANCE:C": _lot(50, 40)}}}}}
    (tmp_path / "state.json").write_text(json.dumps(durum))
    r = du.rapor(str(tmp_path))
    assert "| V35 KT1-A | 1 (1) | -10,00 USDT (%-4,00) |" in r
    assert "+0,00 USDT (%+0,00) [1]" in r and "spread > %1 hariç: C" in r
    assert "V30 KT5" in r and "bp" not in r
