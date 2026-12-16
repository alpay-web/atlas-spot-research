"""Döngü süresi ölçümü (Mac'te: python3 -m lab.benchmark [tur] [parite]). Ağ yok, dosya yazmaz.

Sentetik görüntülerle (canlı veriye benzeyen alan aralıkları; gerçek veri değil) Laboratuvar.adim_isle süresini ölçer.
En kötü durum için Sadık ATLAS bar deposu sentetik barlarla ısıtılır: böylece her 60 sn'de bütün paritelerin skor
değerlendirmesi aynı turda olur (canlıdaki tepe yük). Ölçüt: 10 sn'lik döngüde işlem süresi < 2 sn.
"""
import random
import sys
import time

from lab.motor import Laboratuvar

ESIK_MS = 2000.0


def sentetik(n_tur=900, n_sym=24, tohum=7, t_bas=1_797_000_000_000):
    """Bütün G0-G4/R0 girişlerini ve E0-E8 çıkışlarını tetikleyen rastgele görüntüler (bayat bid/ask, boşluk, BTC
    şoku, Asya gecesi ve 1 dk alanları dahil). Gerçek veri değildir; yalnız mantık karşılaştırması içindir."""
    r = random.Random(tohum)
    syms = ["BINANCE:BTCUSDT"] + [f"BINANCE:S{i}USDT" for i in range(n_sym - 1)]
    px = {s: r.uniform(0.1, 100) for s in syms}
    q = {s: (px[s] * 0.9995, px[s] * 1.0005) for s in syms}
    m1 = {s: [px[s]] * 4 + [0.0] for s in syms}
    ts = t_bas
    out = []
    for k in range(n_tur):
        ts += 10_000 if k != n_tur // 2 else 300_000        # bir veri boşluğu
        snaps = {}
        for s in syms:
            px[s] *= 1 + r.gauss(0, 0.004)
            if r.random() < 0.3:                              # bid/ask %70 bayat
                sp = r.choice([0.0002, 0.0004, 0.001])
                q[s] = (px[s] * (1 - sp), px[s] * (1 + sp))
            if ts % 60_000 < 10_000:
                m1[s] = [px[s]] * 4 + [0.0]
            o, h, lo, _, v = m1[s]
            m1[s] = [o, max(h, px[s] * 1.001), min(lo, px[s] * 0.999), px[s], v + r.random()]
            e15 = r.uniform(-1, 1)
            snaps[s] = {
                "close": px[s], "bid": q[s][0], "ask": q[s][1],
                "change|5": r.gauss(0, 0.5) - (0.8 if s.startswith("BINANCE:BTC") and r.random() < 0.05 else 0),
                "change|15": r.gauss(0, 1), "change|60": r.gauss(0, 2),
                "EMA9|15": px[s] * (1 + e15 * 0.01), "EMA21|15": px[s], "EMA9|60": px[s] * (1 + r.uniform(-1, 1) * .01),
                "EMA21|60": px[s] * r.uniform(0.98, 1.01), "RSI|15": r.uniform(15, 90), "RSI|60": r.uniform(40, 85),
                "RSI|240": r.uniform(30, 80), "ADX|60": r.uniform(10, 40), "ADX|15": r.uniform(10, 40),
                "BB.upper|15": px[s] * r.uniform(0.99, 1.03), "BB.lower|15": px[s] * r.uniform(0.97, 1.01),
                "open|60": px[s] * r.uniform(0.98, 1.01), "close|60": px[s], "volume|15": r.uniform(1e3, 1e5),
                "open|1": m1[s][0], "high|1": m1[s][1], "low|1": m1[s][2], "close|1": m1[s][3], "volume|1": m1[s][4],
            }
            if r.random() < 0.01:
                snaps[s]["ask"] = None
        out.append((ts, snaps))
    return out



def sadik_isit_sentetik(lab, syms, saat=210, tohum=1, bitis_ts=None):
    """Bar deposunu 5 dk adımlı sentetik kapanışlarla doldurur (yalnız ölçüm içindir)."""
    r = random.Random(tohum)
    adim = 300_000
    t = (bitis_ts or 1_797_000_000_000) - saat * 3_600_000
    px = {s: 100.0 for s in syms}
    while t < (bitis_ts or 1_797_000_000_000):
        for s in syms:
            px[s] *= 1 + r.gauss(0.0003, 0.004)
            lab.depo.guncelle(s, t, px[s], {"15m": r.random() * 1000})
        t += adim


def olc(n_tur=30, n_sym=93, taslak=False, isit=True):
    seri = sentetik(n_tur=n_tur, n_sym=n_sym, tohum=11)
    lab = Laboratuvar(1, taslak=taslak)
    if isit:
        sadik_isit_sentetik(lab, list(seri[0][1]), bitis_ts=seri[0][0])
    sureler = []
    for ts, snaps in seri:
        r = lab.adim_isle(ts, snaps, 12)
        assert not r["hatalar"], r["hatalar"][:1]
        sureler.append(r["sure_ms"])
    s = sorted(sureler)
    return {"tur": len(s), "parite": n_sym, "varyant": len(lab.books), "medyan_ms": round(s[len(s) // 2], 1),
            "p95_ms": round(s[int(len(s) * 0.95) - 1], 1), "max_ms": round(s[-1], 1),
            "isindi": sum(lab.sadik["V25"].isindi(x) for x in seri[0][1]) if "V25" in lab.sadik else 0}


if __name__ == "__main__":
    a = sys.argv[1:]
    t0 = time.time()
    for taslak in (False, True):
        print("taslak" if taslak else "varsayılan", olc(int(a[0]) if a else 30, int(a[1]) if len(a) > 1 else 93, taslak))
    print(f"toplam {time.time() - t0:.1f} sn; ölçüt: max < {ESIK_MS:.0f} ms")
