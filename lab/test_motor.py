import json
import os
import random

import pytest

from lab import run
from lab.aileler import sadik_atlas as sa
from lab.altyapi.broker_b2i import BookB2Iptal
from lab.benchmark import ESIK_MS, olc, sadik_isit_sentetik, sentetik
from lab.broker import Position
from lab.motor import Laboratuvar
from lab.strategies import FIELDS, VARIANTS
from lab.yeni_varyantlar import TASLAK, YENI, AdimBellegi, Tazelik, e9_basabassiz, e10_sabit_4sa, f1_adim_duyarli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------- kapsam ----------------
def test_varsayilan_acik_yeni_varyantlar_yalniz_v25_v26():
    assert list(YENI) == ["V25", "V26"]
    lab = Laboratuvar(1)
    assert set(lab.books) == set(VARIANTS) | {"V25", "V26"}
    assert all(n.startswith("T_") for n in TASLAK)               # taslaklar numarasız, kayıtsız
    assert set(Laboratuvar(1, taslak=True).books) == set(VARIANTS) | set(YENI) | set(TASLAK)


def test_v26_v25_ile_ayni_cikis_dolum_veto_tazelik():
    a, k = YENI["V25"], YENI["V26"]
    assert (a.cikis, a.dolum, a.veto, a.tazelik, a.sadik, a.max_open) == (k.cikis, k.dolum, k.veto, k.tazelik,
                                                                          k.sadik, k.max_open)
    assert k.giris == "R0" and k.giris_isinma
    lab = Laboratuvar(1)
    assert lab.sadik["V25"].a == lab.sadik["V26"].a and lab.sadik["V25"].bars is lab.sadik["V26"].bars


def test_fields_1dk_alanlari_iceriyor():
    assert FIELDS[:20] == ["close", "bid", "ask", "change|5", "change|15", "change|60", "EMA9|15", "EMA21|15",
                           "EMA9|60", "EMA21|60", "RSI|15", "RSI|60", "RSI|240", "ADX|60", "ADX|15", "BB.upper|15",
                           "BB.lower|15", "open|60", "close|60", "volume|15"]
    assert FIELDS[20:25] == ["open|1", "high|1", "low|1", "close|1", "volume|1"]
    assert FIELDS[25:] == ["Perf.1M", "ATR"]


# ---------------- V26 kontrolü yalnız ısınmış paritede girer ----------------
def test_v26_isinmamis_paritede_girmez_isinmista_girer():
    class Hep:                                                   # R0 her zaman "gir" desin: yalnız ısınma şartı sınanır
        def random(self):
            return 0.0
    seri = sentetik(n_tur=60, n_sym=6, tohum=4)
    soguk, sicak = Laboratuvar(1, mum=False), Laboratuvar(1, mum=False)
    soguk.rng_yeni["V26"] = sicak.rng_yeni["V26"] = Hep()
    sadik_isit_sentetik(sicak, list(seri[0][1]), bitis_ts=seri[0][0])
    for ts, snaps in seri:
        soguk.adim_isle(ts, snaps, 12)
        sicak.adim_isle(ts, snaps, 12)
    b = soguk.books["V26"]
    assert not b.closed and not b.positions and not b.pending
    k = sicak.books["V26"]
    assert k.positions or k.closed                               # girdi (ve V25'in çıkışıyla kapanabilir)
    assert all(t["entry_reason"] == "R0" for t in k.closed)


# ---------------- çökme dayanıklılığı ----------------
def test_tek_varyant_istisnasi_labi_dusurmez_ve_devre_disi_birakir(monkeypatch):
    seri = sentetik(n_tur=200, n_sym=10, tohum=9)
    ref = Laboratuvar(3, mum=False)
    lab = Laboratuvar(3, mum=False)
    orijinal = sa.SadikAtlas.entry

    def bozuk(self, sym, s, ctx):
        if ctx.get("varyant") == "V25" and ctx["ts"] >= seri[50][0]:
            raise RuntimeError("deneme")
        return orijinal(self, sym, s, ctx)

    monkeypatch.setattr(sa.SadikAtlas, "entry", bozuk)
    hatalar = []
    for ts, snaps in seri:
        r1 = ref.adim_isle(ts, snaps, 12)
        r2 = lab.adim_isle(ts, snaps, 12)
        hatalar += r2["hatalar"]
        assert [t for t in r2["kapanan"] if t["variant"] in VARIANTS] == \
               [t for t in r1["kapanan"] if t["variant"] in VARIANTS]
    assert len(hatalar) == 1 and hatalar[0]["variant"] == "V25" and "deneme" in hatalar[0]["err"]
    assert "V25" in lab.devre_disi and "V26" not in lab.devre_disi
    assert "V25" in lab.durum()["devre_disi"]


def test_eski_varyant_istisnasi_da_yakalanir(monkeypatch):
    from lab import motor
    lab = Laboratuvar(3, mum=False)
    exits = dict(motor.EXITS)
    exits["E2"] = lambda p, s, c: 1 / 0
    monkeypatch.setattr(motor, "EXITS", exits)
    lab.books["V02"].positions["BINANCE:S1USDT"] = Position("BINANCE:S1USDT", 0, 1.0, 1, 50, 0, 1, 1, 1)
    ts, snaps = sentetik(n_tur=2, n_sym=3, tohum=1)[1]
    r = lab.adim_isle(ts, snaps, 12)
    assert r["hatalar"][0]["variant"] == "V02" and "V02" in lab.devre_disi


def test_bilesen_hatasi_bagimlilari_kapatir(monkeypatch):
    lab = Laboratuvar(3, mum=False)

    def bozuk(*a, **k):
        raise ValueError("depo")
    monkeypatch.setattr(lab.depo, "guncelle", bozuk)
    ts, snaps = sentetik(n_tur=2, n_sym=3)[0]
    r = lab.adim_isle(ts, snaps, 12)
    assert r["hatalar"][0]["bilesen"] == "sadik"
    assert {"V25", "V26"} <= set(lab.devre_disi)
    r = lab.adim_isle(ts + 10_000, snaps, 12)                   # ikinci turda tekrar hata yazılmaz
    assert not r["hatalar"]


# ---------------- durum: eski sürümle uyum ----------------
def _eski_durum():
    return {"ts": 1797357036749, "tickers": ["BINANCE:JSTUSDT"], "books": {
        "V05": {"name": "V05", "positions": {"BINANCE:JSTUSDT": {
            "symbol": "BINANCE:JSTUSDT", "entry_ts": 1, "entry_price": 0.04, "qty": 1249.0, "cost": 50.0,
            "signal_ts": 0, "signal_price": 0.04, "high": 0.041, "low": 0.039, "reason": "G1"}},
            "pending": [{"symbol": "BINANCE:TRXUSDT", "side": "BUY", "signal_ts": 5, "signal_price": 0.3,
                         "reason": "G1", "seen_bid": 0.29, "seen_ask": 0.3}],
            "last_exit_ts": {"BINANCE:XUSDT": 3}}}}


def test_eski_durum_dosyasi_yuklenir_acik_pozisyonlar_korunur(tmp_path):
    (tmp_path / "state.json").write_text(json.dumps(_eski_durum()))
    lab, tickers = run.kur(str(tmp_path), tohum=1)
    assert tickers == ["BINANCE:JSTUSDT"] and lab.last_ts == 1797357036749
    assert lab.books["V05"].state() == _eski_durum()["books"]["V05"]
    run.kaydet(lab, tickers, str(tmp_path), agir=True)
    lab2, _ = run.kur(str(tmp_path), tohum=1)
    assert lab2.books["V05"].state() == lab.books["V05"].state()
    assert json.loads((tmp_path / "state.json").read_text())["surum"] == 2


@pytest.mark.skipif(not os.path.exists(os.path.join(ROOT, "data", "canli", "state.json")), reason="canlı durum yok")
def test_gercek_canli_durum_dosyasi_yuklenir():
    with open(os.path.join(ROOT, "data", "canli", "state.json")) as f:
        st = json.load(f)
    lab = Laboratuvar(1, mum=False)
    lab.yukle(st)
    for n, b in st["books"].items():
        assert set(lab.books[n].positions) == set(b["positions"])


def test_durum_gidis_donus_ayni_davranis(tmp_path):
    seri = sentetik(n_tur=300, n_sym=8, tohum=2)
    a = Laboratuvar(5, taslak=True)
    for ts, snaps in seri[:150]:
        a.adim_isle(ts, snaps, 12)
    st = json.loads(json.dumps(a.durum()))
    st["ts"] = a.last_ts
    ag = json.loads(json.dumps(a.agir_durum()))
    b = Laboratuvar(5, taslak=True)
    b.yukle(st, ag)
    b.rng.setstate(a.rng.getstate())                             # rng durumu kalıcı değil (eski run.py gibi)
    for n in b.rng_yeni:
        b.rng_yeni[n].setstate(a.rng_yeni[n].getstate())
    b.th.rng.setstate(a.th.rng.getstate())
    for ts, snaps in seri[150:]:
        ra, rb = a.adim_isle(ts, snaps, 12), b.adim_isle(ts, snaps, 12)
        assert ra["kapanan"] == rb["kapanan"] and ra["sinyaller"] == rb["sinyaller"]


# ---------------- run.isle dosya çıktıları + heartbeat ----------------
def test_isle_dosyalari_ve_heartbeat_dongu_suresi(tmp_path):
    lab = Laboratuvar(1)
    seri = sentetik(n_tur=30, n_sym=5)
    for ts, snaps in seri:
        run.isle(lab, ts, ts / 1000, snaps, out=str(tmp_path))
    run.heartbeat(lab, seri[-1][0], seri[-1][0] / 1000, 5, 12.0, out=str(tmp_path))
    hb = json.loads((tmp_path / "heartbeat.json").read_text())
    assert hb["dongu"]["n"] == 30 and hb["dongu"]["max_ms"] >= hb["dongu"]["medyan_ms"] > 0
    assert hb["varyant"] == 26 and hb["ag_ms"] == 12.0
    assert list(tmp_path.glob("mum1m_*.jsonl.gz"))                # 1 dk mumlar saatlik gzip'e yazıldı
    assert lab.son_golge == seri[0][0]                             # gölge karşılaştırması 15 dk'da bir


# ---------------- performans ----------------
def test_dongu_suresi_tepe_yukte_2_saniyenin_altinda():
    """93 parite, Sadık ATLAS ısınmış (her 60 sn'de bütün paritelerin skoru aynı turda). Mac Intel bu makineden
    yavaş olabileceği için burada 4 kat pay bırakılır; Mac'te `python3 -m lab.benchmark` ile ayrıca ölçülmeli."""
    r = olc(n_tur=14, n_sym=93)
    assert r["isindi"] == 93
    assert r["max_ms"] < ESIK_MS / 4, r


# ---------------- Sadık önbellek: davranış aynı ----------------
def test_sadik_parca_onbellegi_onbelleksizle_ayni():
    d = sa.BarDeposu()
    r = random.Random(3)
    px, t = 100.0, 0
    for _ in range(4000):
        px *= 1 + r.gauss(0.0002, 0.004)
        d.guncelle("X", t, px, {"15m": r.random() * 10})
        t += 300_000
        for tf in ("15m", "1h", "4h"):
            for y in ("sma", "wilder"):
                assert d.parcalar("X", tf, 50, y) == sa.tf_parcalari(d.bars("X", tf), 50, y)


# ---------------- yeni parçalar (taslaklar için) ----------------
def test_tazelik_vetosu():
    tz = Tazelik()
    s = {"close": 1.0, "bid": 0.99, "ask": 1.01}
    tz.guncelle(0, {"X": s})
    assert tz.veto("X", 0) == "i4_bayat_close"                   # değişim görülmedi: temkinli veto
    tz.guncelle(10_000, {"X": {**s, "close": 1.001}})
    assert tz.veto("X", 10_000) == "i4_bayat_kotasyon"
    tz.guncelle(20_000, {"X": {**s, "close": 1.001, "bid": 0.995}})
    assert tz.veto("X", 20_000) is None
    assert tz.veto("X", 10_000 + 120_000) is None and tz.veto("X", 10_001 + 120_000) == "i4_bayat_close"
    assert tz.veto("X", 20_000 + 180_001) == "i4_bayat_close"


def test_adim_duyarli_spread():
    ad = AdimBellegi()
    ad.guncelle({"X": {"bid": 0.1177, "ask": 0.1178}})
    s = {"bid": 0.1178, "ask": 0.1179}                          # ~8,5 bp = tek adım
    c = {"utc_hour": 12, "btc": None}
    assert f1_adim_duyarli(s, c, ad.d["X"]) is None
    assert f1_adim_duyarli({"bid": 0.1177, "ask": 0.1179}, c, ad.d["X"]) == "spread"
    assert f1_adim_duyarli(s, c, None) == "spread"


def test_e9_basabas_yok_e10_sabit_4sa():
    p = Position("X", 0, 100.0, 0.5, 50, 0, 100, 100.7, 100)
    c = {"ts": 60_000, "btc": None}
    assert e9_basabassiz(p, {"bid": 100.1, "EMA9|15": 2, "EMA21|15": 1}, c) is None   # E4 burada "basabas" derdi
    assert e10_sabit_4sa(p, {"bid": 97.4}, c) == "felaket_stop"
    assert e10_sabit_4sa(p, {"bid": 99.0}, {"ts": 4 * 3_600_000}) == "sabit_4sa"
    assert e10_sabit_4sa(p, {"bid": 99.0}, {"ts": 4 * 3_600_000 - 1}) is None


def test_b2i_bayat_kotasyonda_iptal_eder():
    b = BookB2Iptal("T")
    b.order("X", "BUY", 0, 1.0, "g", seen=(0.99, 1.0))
    assert b.on_snapshot(10_000, {"X": (0.99, 1.0, 1.0)}) == [] and b.pending
    b.on_snapshot(180_000, {"X": (0.99, 1.0, 1.0)})
    assert not b.pending and not b.positions and b.iptal == 1
    b.order("X", "BUY", 200_000, 1.0, "g", seen=(0.99, 1.0))
    b.on_snapshot(210_000, {"X": (0.995, 1.002, 1.0)})
    assert "X" in b.positions


def test_ilk_baslatmada_sadik_depo_kendi_kayitlarindan_isinir(tmp_path):
    import gzip
    seri = sentetik(n_tur=40, n_sym=4)
    with gzip.open(tmp_path / "snap_20261211_14.jsonl.gz", "wt") as f:
        for ts, snaps in seri:
            f.write(json.dumps({"ts": ts, "d": snaps}) + "\n")
        f.write('{"ts": 1, "d": {"yarim')                         # yarım satır atlanır
    lab, _ = run.kur(str(tmp_path), tohum=1)
    sym = next(iter(seri[0][1]))
    assert lab.depo.bars(sym, "5m")                                # bar kuruldu
    assert not any(b.closed or b.positions for b in lab.books.values())   # hiçbir karar verilmedi
    run.kaydet(lab, [], str(tmp_path), agir=True)
    lab2, _ = run.kur(str(tmp_path), tohum=1)                      # ikinci başlatmada durumdan gelir
    assert lab2.depo.bars(sym, "5m") == lab.depo.bars(sym, "5m")
