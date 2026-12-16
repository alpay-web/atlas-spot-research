"""Regresyon: V01-V24, yeni motorda (V25/V26 + bütün TASLAK varyantlar ve ortak bileşenler açıkken) eski run.py döngüsüyle
AYNI işlemleri, sinyalleri ve defter durumlarını üretir. `eski_tur` eski lab/run.py'nin (git d6f9fc5) döngü
gövdesinin birebir kopyasıdır; değiştirmeyin."""
import glob
import gzip
import json
import os
import random
import time

import pytest

from lab.benchmark import sentetik
from lab.broker import Book, BookB2
from lab.motor import Laboratuvar
from lab.strategies import BROKER, ENTRIES, EXITS, VARIANTS, f1_veto

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAP_MS = 60_000


def eski_kur(tohum):
    return {n: (BookB2(n) if BROKER(n) == "B2" else Book(n)) for n in VARIANTS}, random.Random(tohum)


def eski_tur(books, rng, ts, t0, snaps, durum):
    """git d6f9fc5 lab/run.py main() döngü gövdesi (ağ/dosya hariç), birebir."""
    last_ts = durum.get("last_ts")
    gaps = []
    if last_ts and ts - last_ts > GAP_MS:
        n = sum(b.cancel_buys() for b in books.values())
        gaps.append({"from": last_ts, "to": ts, "cancelled_buys": n})
    durum["last_ts"] = ts
    quotes = {s: (v.get("bid"), v.get("ask"), v.get("close")) for s, v in snaps.items()}
    ctx = {"ts": ts, "utc_hour": time.gmtime(t0).tm_hour, "btc": snaps.get("BINANCE:BTCUSDT"), "rng": rng}
    closed, signals = [], []
    for name, (g, e, veto) in VARIANTS.items():
        b = books[name]
        closed += b.on_snapshot(ts, quotes)
        for sym, p in list(b.positions.items()):
            s = snaps.get(sym)
            if s and s.get("bid"):
                why = EXITS[e](p, s, ctx)
                if why:
                    b.order(sym, "SELL", ts, s["bid"], why, seen=(s["bid"], s["ask"]))
        for sym, s in snaps.items():
            if not s.get("ask") or not ENTRIES[g](s, ctx):
                continue
            v = f1_veto(s, ctx) if veto else None
            placed = False if v else b.order(sym, "BUY", ts, s["ask"], g, seen=(s["bid"], s["ask"]))
            if placed or v:
                signals.append({"ts": ts, "variant": name, "symbol": sym, "ask": s["ask"], "bid": s["bid"],
                                "veto": v, "placed": placed})
    return closed, signals, gaps


def _karsilastir(seri, tohum=123):
    books, rng = eski_kur(tohum)
    durum = {}
    lab = Laboratuvar(tohum, taslak=True)
    e_kap, e_sig, e_gap, y_kap, y_sig = [], [], [], [], []
    for ts, snaps in seri:
        t0 = ts / 1000
        c, s, g = eski_tur(books, rng, ts, t0, snaps, durum)
        e_kap += c
        e_sig += s
        e_gap += g
        r = lab.adim_isle(ts, snaps, time.gmtime(t0).tm_hour)
        assert not r["hatalar"], r["hatalar"][:1]
        y_kap += [t for t in r["kapanan"] if t["variant"] in VARIANTS]
        y_sig += [x for x in r["sinyaller"] if x["variant"] in VARIANTS]
    assert y_kap == e_kap
    assert y_sig == e_sig
    for n in VARIANTS:
        assert lab.books[n].state() == books[n].state(), n
    return e_kap, e_sig, lab


def test_eski_varyantlar_yeni_motorda_birebir_ayni():
    kap, sig, lab = _karsilastir(sentetik())
    # test anlamlı olsun: her eski varyant ailesi işlem üretti, rastgele girişler de dahil
    adlar = {t["variant"] for t in kap}
    assert {"V01", "V05", "V06", "V08", "V09", "V13", "V17", "V19", "V21", "V24"} <= adlar
    assert len(kap) > 100 and len(sig) > 1000
    assert not lab.devre_disi
    # yeni varyantlar da çalıştı (aynı akışta)
    assert any(t["variant"].startswith("T_") for b in lab.books.values() for t in b.closed)


def test_eski_varyantlar_yeni_varyantlar_kapaliyken_de_ayni():
    books, rng = eski_kur(5)
    lab = Laboratuvar(5, yeni={})
    durum = {}
    for ts, snaps in sentetik(n_tur=300, tohum=3):
        c, s, _ = eski_tur(books, rng, ts, ts / 1000, snaps, durum)
        r = lab.adim_isle(ts, snaps, time.gmtime(ts / 1000).tm_hour)
        assert r["kapanan"] == c and r["sinyaller"] == s


def _gercek_kayitlar():
    yollar = sorted(glob.glob(os.path.join(ROOT, "data", "canli", "mac", "snap_*.jsonl.gz")), key=os.path.basename)
    out = []
    for y in yollar:
        with gzip.open(y, "rt") as f:
            for satir in f:
                try:
                    d = json.loads(satir)
                except json.JSONDecodeError:
                    continue
                out.append((d["ts"], d["d"]))
    return out


@pytest.mark.skipif(not glob.glob(os.path.join(ROOT, "data", "canli", "mac", "snap_*.jsonl.gz")),
                    reason="kaydedilmiş canlı görüntü yok (data/canli/mac, git dışı)")
def test_eski_varyantlar_gercek_kayitta_birebir_ayni():
    """Kaydedilmiş canlı görüntülerle (yalnız hata ayıklama/eşdeğerlik; parametre ayarı değil)."""
    _, sig, _ = _karsilastir(_gercek_kayitlar()[:600])
    assert sig
