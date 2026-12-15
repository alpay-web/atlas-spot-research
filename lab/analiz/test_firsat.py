"""Kaçan fırsat analisti testleri (TDD). Yalnız sentetik veri; ağ yok."""
import gzip
import json
import random

import pytest

from lab.analiz import firsat as F
from lab.strategies import ENTRIES

DK = 60_000


def s(close, bid=None, ask=None, **kw):
    d = {"close": close, "bid": bid if bid is not None else close, "ask": ask if ask is not None else close}
    d.update(kw)
    return d


# ---------------- temkinli fiyatlar ----------------
def test_temkinli_fiyatlar_bayat_kotasyonda_kotu_tarafi_secer():
    g = s(101, bid=100, ask=100.1)          # close yükselmiş, bid/ask bayat
    assert F.alis_fiyati(g) == 101           # max(ask, close)
    assert F.satis_fiyati(g) == 100          # min(bid, close)
    assert F.alis_fiyati({"close": 5, "bid": None, "ask": None}) == 5
    assert F.satis_fiyati({"close": None, "bid": None, "ask": None}) is None


def test_net_getiri_komisyon_dusulur():
    # aynı fiyattan al-sat: yalnız gidiş-dönüş komisyonu (~%0,2)
    assert F.net_bp(100, 100) == pytest.approx(-19.99, abs=0.01)
    assert F.net_bp(100, 101.2) > 100 - 21


# ---------------- segmentler ----------------
def test_segmentler_bosluktan_boler():
    ts = [0, 10_000, 20_000, 200_000, 210_000]
    assert F.segmentle(ts, 60_000) == [(0, 2), (3, 4)]


# ---------------- ileri bakış ----------------
def test_ileri_bakis_en_iyi_ve_mae_ve_kapsam():
    ts = [i * DK for i in range(6)]
    alis = [100, 100, 100, 100, 100, 100]
    satis = [100, 99.6, 101.5, 101.0, 103, 103]
    r = F.ileri_bakis(ts, alis, satis, 0, 15 * DK, 5)
    assert r["tepe_ts"] == 4 * DK
    assert r["en_iyi_bp"] == pytest.approx(F.net_bp(100, 103))
    assert r["mae_bp"] == pytest.approx(-40)           # tepeden önceki en kötü an (brüt)
    assert r["kapsam"] == pytest.approx(5 / 15)
    assert not r["tam"]
    r2 = F.ileri_bakis(ts, alis, satis, 0, 3 * DK, 5)  # ufuk 3 dk: tepe 2. dk
    assert r2["tepe_ts"] == 2 * DK and r2["tam"]


def test_ileri_bakis_ilk_esik_gecisine_kadar_mae():
    ts = [i * DK for i in range(5)]
    alis = [100] * 5
    satis = [100, 101.5, 98, 104, 100]
    r = F.ileri_bakis(ts, alis, satis, 0, 10 * DK, 4, esik_bp=100)
    # eşiğe ilk 1. dk'da ulaşıldı; o ana kadar en kötü 0
    assert r["esik_ts"] == DK
    assert r["mae_esige_kadar_bp"] == pytest.approx(0)


def test_temiz_firsat_tanimi():
    assert F.temiz_mi({"en_iyi_bp": 120, "esik_ts": 1, "mae_esige_kadar_bp": -30})
    assert not F.temiz_mi({"en_iyi_bp": 120, "esik_ts": 1, "mae_esige_kadar_bp": -60})
    assert not F.temiz_mi({"en_iyi_bp": 80, "esik_ts": None, "mae_esige_kadar_bp": 0})


# ---------------- fırsat kümeleri ----------------
def _goruntuler(fiyatlar, sym="BINANCE:XUSDT", adim=10_000, bas=0):
    return [(bas + i * adim, {sym: s(p)}) for i, p in enumerate(fiyatlar)]


def test_firsatlar_ayni_hareketi_tek_kayitta_toplar():
    # 3 dk düz, sonra 10 dk'da %3 yükseliş, sonra düz
    fiy = [100] * 18 + [100 + 0.05 * i for i in range(1, 61)] + [103] * 30
    g = _goruntuler(fiy)
    fs = F.firsatlari_bul(g, 15 * DK)
    assert len(fs) == 1
    f = fs[0]
    assert f["sembol"] == "BINANCE:XUSDT"
    assert f["en_iyi_bp"] > 250
    assert f["ideal_ts"] <= 18 * 10_000
    assert f["bas_ts"] <= f["ideal_ts"] < f["tepe_ts"]


def test_iki_ayri_hareket_iki_kayit():
    yuk = [100 + 0.1 * i for i in range(1, 31)]
    fiy = [100] * 5 + yuk + [103 - 0.1 * i for i in range(1, 31)] + [100] * 100 + yuk + [103] * 5
    fs = F.firsatlari_bul(_goruntuler(fiy), 15 * DK)
    assert len(fs) == 2


def test_dalgali_hareket_temiz_sayilmaz():
    fiy = [100] * 3 + [99] * 6 + [102] * 20       # önce -%1, sonra +%2
    fs = F.firsatlari_bul(_goruntuler(fiy), 15 * DK)
    assert fs and all(f["bas_ts"] >= 3 * 10_000 for f in fs)  # yalnız dipten (99) başlayanlar temiz


def test_bosluk_ustunden_firsat_sayilmaz():
    g = _goruntuler([100] * 10) + _goruntuler([110] * 10, bas=10 * 60 * DK)
    assert F.firsatlari_bul(g, 15 * DK) == []


# ---------------- alt koşul ayrıştırma ----------------
ALANLAR = ["close", "BB.upper|15", "BB.lower|15", "ADX|15", "ADX|60", "RSI|15", "RSI|60", "RSI|240",
           "EMA9|15", "EMA21|15", "EMA9|60", "EMA21|60", "open|60", "close|60", "change|5"]


@pytest.mark.parametrize("giris", ["G0", "G1", "G2", "G3", "G4"])
def test_alt_kosullar_strateji_fonksiyonuyla_birebir(giris):
    rng = random.Random(7)
    ctx = {"ts": 0, "utc_hour": 12, "btc": None, "rng": rng}
    for _ in range(3000):
        g = {}
        for a in ALANLAR:
            if rng.random() < 0.03:
                g[a] = None
            elif a.startswith(("RSI", "ADX")):
                g[a] = rng.uniform(10, 95)
            elif a == "change|5":
                g[a] = rng.uniform(-1, 1)
            else:
                g[a] = rng.uniform(98, 102)
        kos = F.alt_kosullar(giris, g)
        beklenen = ENTRIES[giris](g, ctx)
        assert all(v is True for _, v in kos) == beklenen, (giris, g, kos)


def test_basarisiz_kosullar_okunur_isim_dondurur():
    g = {"RSI|15": 80, "RSI|60": 60, "EMA9|15": 2, "EMA21|15": 1, "EMA9|60": 2, "EMA21|60": 1,
         "open|60": 1, "close|60": 2}
    ad = F.basarisiz_kosullar("G1", g)
    assert ad == ["RSI15 55-70"]
    assert F.basarisiz_kosullar("R0", g) == ["rastgele"]


# ---------------- kitap (pozisyon limiti / cooldown) ----------------
def _tr(v, sym, a, b, **kw):
    t = {"variant": v, "symbol": sym, "entry_ts": a, "exit_ts": b, "pnl_bp": -20, "pnl": -0.1,
         "mfe_bp": 0, "mae_bp": 0, "exit_reason": "x", "entry_price": 1.0, "exit_price": 1.0}
    t.update(kw)
    return t


def test_kitap_engeli_nedenleri():
    tr = [_tr("V07", "A", 0, 100 * DK), _tr("V07", "B", 0, 100 * DK), _tr("V07", "C", 0, 100 * DK),
          _tr("V05", "X", 0, 10 * DK)]
    k = F.Kitap(tr)
    assert k.neden("V07", "A", 50 * DK) == "zaten_acik"
    assert k.neden("V07", "D", 50 * DK) == "limit_dolu"
    assert k.neden("V05", "X", 20 * DK) == "cooldown"
    assert k.neden("V05", "X", 30 * DK) == "bilinmiyor"


def test_kitap_durum_dosyasindaki_acik_pozisyonlari_sayar():
    k = F.Kitap([], acik={"V09": [("A", 0), ("B", 0), ("C", 0)]})
    assert k.neden("V09", "Z", 5 * DK) == "limit_dolu"


# ---------------- program davranışı ----------------
def _g1_tamam(close):
    return s(close, **{"RSI|15": 60, "RSI|60": 60, "EMA9|15": 2, "EMA21|15": 1, "EMA9|60": 2,
                       "EMA21|60": 1, "open|60": 1, "close|60": 2})


def test_davranis_veto_girdi_kosul_ve_kitap():
    sym = "BINANCE:XUSDT"
    g = [(i * 10_000, {sym: _g1_tamam(100 + i * 0.1)}) for i in range(40)]
    f = {"sembol": sym, "bas_ts": 0, "ideal_ts": 0, "tepe_ts": 390_000, "en_iyi_bp": 300}
    sig = F.sinyal_indeksi([{"ts": 0, "variant": "V05", "symbol": sym, "veto": "spread", "placed": False},
                            {"ts": 10_000, "variant": "V07", "symbol": sym, "veto": None, "placed": True}])
    tr = [_tr("V07", sym, 20_000, 500_000, pnl_bp=50)]
    k = F.Kitap(tr)
    dav = F.program_davranisi(f, g, {"V05": ("G1", "E4", True), "V07": ("G1", "E0", False),
                                     "V06": ("G2", "E4", True), "V11": ("G1", "E5", True)}, sig, k)
    assert dav["V05"]["durum"] == "veto" and dav["V05"]["neden"] == "spread"
    assert dav["V07"]["durum"] == "girdi" and dav["V07"]["islem"]["pnl_bp"] == 50
    assert dav["V07"]["gecikme_dk"] == pytest.approx(20_000 / DK)
    assert dav["V06"]["durum"] == "kosul" and "close>BB.ust15" in dav["V06"]["neden"]
    assert dav["V11"]["durum"] == "kitap"     # koşul doğru, kayıt yok → kitap engeli


# ---------------- işlem analizi ----------------
def test_islem_analizi_yakalama_ve_karsi_olgusal():
    sym = "BINANCE:XUSDT"
    fiy = [100] * 3 + [100 + 0.1 * i for i in range(1, 31)] + [103] * 400
    g = _goruntuler(fiy, sym)
    t = _tr("V05", sym, 0, 120_000, entry_price=100.0, exit_price=100.5,
            pnl_bp=F.net_bp(100, 100.5), exit_reason="ilerleme_yok")
    r = F.islem_analizi([t], g)[0]
    assert r["en_iyi_bp"] == pytest.approx(F.net_bp(100, 101.0), abs=0.5)   # tutulan süre içinde
    assert 0 < r["yakalama"] < 1
    assert r["tut_15dk_bp"] == pytest.approx(F.net_bp(100, 103))
    assert r["tut_1s_bp"] == pytest.approx(F.net_bp(100, 103))      # 60 dk verisi var
    assert r["tut_4s_bp"] is None                                   # veri penceresi yetmez
    assert r["kapsam"] == "tam"
    assert r["giris_fark_bp"] == pytest.approx(0)          # giriş fiyatı = o anki son fiyat


def test_islem_giris_bayat_ask_farki():
    sym = "BINANCE:XUSDT"
    g = [(i * 10_000, {sym: s(98.5, bid=99.9, ask=100.0)}) for i in range(10)]   # bid/ask bayat, yukarıda
    t = _tr("V19", sym, 20_000, 60_000, entry_price=100.0, exit_price=98.5)
    r = F.islem_analizi([t], g)[0]
    assert r["giris_fark_bp"] == pytest.approx((100 / 98.5 - 1) * 1e4)
    assert r["cikis_fark_bp"] == pytest.approx(0)


def test_islem_veri_disi_isaretlenir():
    t = _tr("V05", "BINANCE:XUSDT", 10**12, 10**12 + 1000)
    r = F.islem_analizi([t], _goruntuler([100] * 5))[0]
    assert r["kapsam"] == "veri_yok"


# ---------------- uçtan uca CLI ----------------
def test_cli_rapor_uretir(tmp_path):
    sym = "BINANCE:XUSDT"
    btc = "BINANCE:BTCUSDT"
    snapdir = tmp_path / "snap"
    snapdir.mkdir()
    fiy = [100] * 20 + [100 + 0.05 * i for i in range(1, 61)] + [103] * 40
    with gzip.open(snapdir / "snap_20261212_05.jsonl.gz", "wt") as fh:
        for i, p in enumerate(fiy):
            fh.write(json.dumps({"ts": 1_797_000_000_000 + i * 10_000,
                                 "d": {sym: _g1_tamam(p), btc: s(50000, **{"change|5": 0.0})}}) + "\n")
    tr = tmp_path / "trades.jsonl"
    tr.write_text(json.dumps(_tr("V05", sym, 1_797_000_000_000 + 250_000, 1_797_000_000_000 + 400_000,
                                 entry_price=100.3, exit_price=100.6)) + "\n")
    sg = tmp_path / "signals.jsonl"
    sg.write_text(json.dumps({"ts": 1_797_000_000_000, "variant": "V11", "symbol": sym, "veto": "spread",
                              "placed": False}) + "\n")
    out = tmp_path / "r.md"
    F.main([str(snapdir), str(tr), str(sg), "-o", str(out)])
    md = out.read_text()
    assert "Kâr edilebilirdi" in md
    assert "XUSDT" in md
    assert " bp" not in md            # kullanıcıya bp yok
    assert "%" in md and "USDT" in md


# ---------------- sinyal isabeti ve veto analizi ----------------
def test_kosul_isabeti_dogru_anlarin_ileri_getirisini_ozetler():
    sym = "BINANCE:XUSDT"
    g = [(i * 10_000, {sym: _g1_tamam(100 + 0.02 * i)}) for i in range(200)]
    k = F.kosul_isabeti(g, 15 * DK, girisler=("G1", "G2"))
    assert k["G1"]["n"] == 199 and k["G1"]["parite"] == 1      # son anın ileri verisi yok
    assert k["G1"]["pozitif_oran"] > 0.5
    assert k["G2"]["n"] == 0
    assert k["TUM"]["n"] == 199


def test_veto_analizi_ve_tek_tik():
    sym = "BINANCE:XUSDT"
    g = [(i * 10_000, {sym: s(0.1197, bid=0.1196, ask=0.1197)}) for i in range(100)]
    q = {"ask": 0.1197, "bid": 0.1196}
    sig = [{"ts": 0, "variant": "V05", "symbol": sym, "veto": "spread", "placed": False, **q},
           {"ts": 0, "variant": "V11", "symbol": sym, "veto": "spread", "placed": False, **q},  # aynı an: tek sayılır
           {"ts": 10_000, "variant": "V07", "symbol": sym, "veto": None, "placed": True, **q}]
    v = F.veto_analizi(sig, g, 15 * DK)
    assert v["spread"]["n"] == 1 and v["girdi"]["n"] == 1
    assert v["spread"]["tek_tik_orani"] == 1.0
    assert v["spread"]["medyan_spread_bp"] == pytest.approx(8.36, abs=0.05)


def test_acik_pozisyonlar_gerceklesmemis_sonuc():
    sym = "BINANCE:XUSDT"
    g = _goruntuler([100, 101, 102], sym)
    durum = {"books": {"V05": {"positions": {sym: {"entry_ts": -5 * DK, "entry_price": 100.0, "high": 103.0,
                                                    "low": 99.0}}}}}
    r = F.acik_pozisyonlar(durum, g)
    assert len(r) == 1 and r[0]["variant"] == "V05"
    assert r[0]["anlik_bp"] == pytest.approx(F.net_bp(100, 102))
    assert r[0]["tepe_brut_bp"] == pytest.approx(300)


def test_yapisal_spread_fiyat_adimi_veto_sinirini_asan_pariteler():
    g = [(i * 10_000, {"BINANCE:AUSDT": s(0.1197, bid=0.1196, ask=0.1197),
                       "BINANCE:BUSDT": s(100.0, bid=99.99, ask=100.0)}) for i in range(5)]
    assert F.yapisal_spread(g, 5) == {"BINANCE:AUSDT": pytest.approx(8.36, abs=0.05)}


def test_islem_ozeti_bosluk_ayrimi_ve_kari_veren():
    tr = [_tr("V05", "A", 0, 10, pnl=-0.1, pnl_bp=-20, mfe_bp=80, exit_reason="basabas"),
          _tr("V05", "B", 0, 10, pnl=0.5, pnl_bp=100, mfe_bp=150, exit_reason="sikilasan_iz"),
          _tr("V07", "C", 100, 10**6, pnl=2.0, pnl_bp=400, mfe_bp=500, exit_reason="iz_suren_%1")]
    o = F.islem_ozeti(tr, [{"from": 1000, "to": 5000}])
    assert o["bosluklu"]["n"] == 1 and o["bosluklu"]["usdt"] == pytest.approx(2.0)
    assert o["bosluksuz"]["n"] == 2 and o["bosluksuz"]["usdt"] == pytest.approx(0.4)
    assert [t["symbol"] for t in o["kari_verdi"]] == ["A"]      # brüt MFE ≥ %0,6 gördü, zararla kapandı
    assert o["neden"]["basabas"]["n"] == 1


def test_ileri_seri_ileri_bakis_ile_ayni():
    rng = random.Random(3)
    for _ in range(40):
        n = rng.randint(2, 120)
        ts, t = [], 0
        for _ in range(n):
            t += rng.choice([10_000, 10_000, 10_000, 20_000])
            ts.append(t)
        p = 100.0
        alis, satis = [], []
        for _ in range(n):
            p *= 1 + rng.gauss(0, 0.004)
            sp = p * (1 - rng.random() * 0.002)
            alis.append(None if rng.random() < 0.05 else p)
            satis.append(None if rng.random() < 0.05 else sp)
        u = rng.choice([60_000, 300_000, 900_000])
        hizli = F.ileri_seri(ts, alis, satis, 0, n - 1, u, 50)
        for i in range(n):
            yavas = F.ileri_bakis(ts, alis, satis, i, u, n - 1, 50)
            h = hizli[i]
            assert (yavas is None) == (h is None), (i, yavas, h)
            if yavas is None:
                continue
            for k in yavas:
                if isinstance(yavas[k], float):
                    assert h[k] == pytest.approx(yavas[k], abs=1e-6), (k, i)
                else:
                    assert h[k] == yavas[k], (k, i, yavas, h)


def test_cli_son_saat_filtresi(tmp_path):
    snapdir = tmp_path / "s"
    snapdir.mkdir()
    with gzip.open(snapdir / "snap_x.jsonl.gz", "wt") as fh:
        for i in range(30):
            fh.write(json.dumps({"ts": i * 600_000, "d": {"BINANCE:XUSDT": s(100)}}) + "\n")
    (tmp_path / "t.jsonl").write_text("")
    (tmp_path / "g.jsonl").write_text("")
    out = tmp_path / "r.md"
    F.main([str(snapdir), str(tmp_path / "t.jsonl"), str(tmp_path / "g.jsonl"), "-o", str(out), "--son-saat", "1"])
    assert "Veri: 7 görüntü" in out.read_text()
