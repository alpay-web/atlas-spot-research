"""P1 — paralel kesitsel ölçüm: tek tek işlem beklemek yerine her gün 93 paritenin HEPSİ aynı anda puanlanır.

Kayıt (canlı, sunucuda): 4 saatte bir tek görüntü -> kesit.jsonl. Emir yok, pozisyon yok; ana döngüyü etkilemez.
Değerlendirme (çevrimdışı): python -m lab.paralel <kesit.jsonl>
  Her sinyal x ufuk için: günlük sıra korelasyonu (IC), en yüksek puanlı 10 paritenin maliyet sonrası getirisi ve
  evrene göre farkı, Newey-West t (örtüşen ufuklar için), 33 sınama + rastgele popülasyon için düzeltilmiş eşik.
Sinyaller ve ufuklar DENEMELER.md'de önceden ilan edildi (2026-12-29, P1); sonuca bakıp değiştirilmez.
"""
import json
import math
import os
import random
import statistics as st
import sys

ALANLAR = ["close", "bid", "ask", "change", "Perf.W", "Perf.1M", "Perf.3M", "RSI", "SMA20", "SMA50", "ATR",
           "volume", "average_volume_10d_calc"]
DILIM_MS = 4 * 3_600_000
KAYMA_MS = 10 * 60_000               # dilim başından 10 dk sonra (günlük mum 00:00 UTC'de kapanır)
GUN_DILIM = 6
UFUKLAR = {"1g": 1, "3g": 3, "7g": 7}
SEPET = 10
KOMISYON = 0.001
ASGARI_PARITE = 50


def _oran(a, b):
    return a / b - 1 if a and b else None


def _eksi(x):
    return None if x is None else -x


SINYALLER = {
    "mom_7g": lambda v: v.get("Perf.W"),
    "mom_1a": lambda v: v.get("Perf.1M"),
    "mom_3a": lambda v: v.get("Perf.3M"),
    "ters_1g": lambda v: _eksi(v.get("change")),
    "trend_20g": lambda v: _oran(v.get("close"), v.get("SMA20")),
    "trend_50g": lambda v: _oran(v.get("close"), v.get("SMA50")),
    "dusuk_oynaklik": lambda v: _eksi(v["ATR"] / v["close"]) if v.get("ATR") and v.get("close") else None,
    "hacim_artisi": lambda v: _oran(v.get("volume"), v.get("average_volume_10d_calc")),
    "likidite": lambda v: (v["average_volume_10d_calc"] * v["close"]
                           if v.get("average_volume_10d_calc") and v.get("close") else None),
    "rsi_ters": lambda v: _eksi(v.get("RSI")),
}
BILESIK = ("mom_1a", "trend_50g", "dusuk_oynaklik")          # sıraların ortalaması
SINAMA_SAYISI = (len(SINYALLER) + 1) * len(UFUKLAR)


def dilim_no(ts):
    return (ts - KAYMA_MS) // DILIM_MS


class Kaydedici:
    """Her 4 saatlik dilimde bir kez `cek()` ile görüntü alır. Hata olursa aynı dilimde 10 dk sonra yeniden dener."""

    def __init__(self, son=None):
        self.son = son
        self.bekle = 0

    def gozle(self, ts, cek):
        d = dilim_no(ts)
        if (self.son is not None and d <= self.son) or ts < self.bekle:
            return None
        self.bekle = ts + 600_000
        satir = {"ts": ts, "dilim": d, "gec_dk": round((ts - KAYMA_MS - d * DILIM_MS) / 60_000, 1), "d": cek()}
        self.son = d
        return satir


def siralar(x):
    """Ortalama sıra (eşitlikte ortak sıra)."""
    o = sorted(range(len(x)), key=x.__getitem__)
    r, i = [0.0] * len(x), 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def korelasyon(a, b):
    ma, mb = st.mean(a), st.mean(b)
    pay = sum((x - ma) * (y - mb) for x, y in zip(a, b, strict=True))
    payda = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return pay / payda if payda else 0.0


def nw_t(x, gecikme):
    """Ortalamanın Newey-West t değeri (örtüşen pencereler için)."""
    n = len(x)
    if n < 5:
        return None
    m = st.mean(x)
    e = [v - m for v in x]
    s = sum(v * v for v in e) / n
    for k in range(1, min(gecikme, n - 1) + 1):
        s += 2 * (1 - k / (gecikme + 1)) * sum(e[i] * e[i - k] for i in range(k, n)) / n
    return m / math.sqrt(s / n) if s > 0 else None


def puanla(kesit):
    """{sinyal: {parite: puan}} — bileşik dahil."""
    p = {ad: {s: x for s, v in kesit.items() if (x := f(v)) is not None} for ad, f in SINYALLER.items()}
    ortak = sorted(set.intersection(*(set(p[a]) for a in BILESIK)))
    if ortak:
        r = [siralar([p[a][s] for s in ortak]) for a in BILESIK]
        p["bilesik"] = {s: sum(q[i] for q in r) for i, s in enumerate(ortak)}
    else:
        p["bilesik"] = {}
    return p


def _alis(v):
    return max(x for x in (v.get("ask"), v.get("close")) if x)


def _satis(v):
    return min(x for x in (v.get("bid"), v.get("close")) if x)


def getiriler(a, b):
    """{parite: (brüt, net)} a görüntüsünde al, b'de sat; net = temkinli dolum (B2) + iki yön komisyon."""
    out = {}
    for s in a.keys() & b.keys():
        if a[s].get("close") and b[s].get("close"):
            net = _satis(b[s]) * (1 - KOMISYON) / (_alis(a[s]) * (1 + KOMISYON)) - 1
            out[s] = (b[s]["close"] / a[s]["close"] - 1, net)
    return out


def duyarlilik_kumeleri(satirlar):
    """Önceden ilan edilen 3 duyarlılık satırı (docs/arastirma/veri_kalitesi.md): {ad: {dilim: çıkarılacak pariteler}}."""
    kayit = {r["dilim"]: r["d"] for r in satirlar}
    out = {"bayat": {}, "kisa_gecmis": {}, "genis_spread": {}}
    for d, k in kayit.items():
        o = kayit.get(d - 1, {})
        out["bayat"][d] = {s for s, v in k.items() if d % GUN_DILIM == 0 and v.get("volume") is not None
                           and (o.get(s) or {}).get("volume") is not None and v["volume"] >= o[s]["volume"]}
        out["kisa_gecmis"][d] = {s for s, v in k.items() if v.get("Perf.1M") is not None and v["Perf.1M"] == v.get("Perf.3M")}
        out["genis_spread"][d] = {s for s, v in k.items() if v.get("bid") and v.get("ask")
                                  and (v["ask"] - v["bid"]) / ((v["ask"] + v["bid"]) / 2) > 0.01}
    return out


def degerlendir(satirlar, tohum=20261229, rastgele=200, cikar=None):
    """Yalnız günlük dilimler (00:10 UTC) kullanılır; çıkış tam ufuk dilimindedir, kayıt yoksa o gün atlanır."""
    kayit = {r["dilim"]: r["d"] for r in satirlar}
    gunler = sorted(d for d in kayit if d % GUN_DILIM == 0)
    if cikar:                                    # yalnız giriş kesitinden çıkarılır; çıkış fiyatı etkilenmez
        giris = {d: {s: v for s, v in kayit[d].items() if s not in cikar.get(d, ())} for d in gunler}
    else:
        giris = {d: kayit[d] for d in gunler}
    puan = {d: puanla(giris[d]) for d in gunler}
    rng = random.Random(tohum)
    sonuc = []
    for uad, u in UFUKLAR.items():
        ciftler = [(d, getiriler(giris[d], kayit[d + u * GUN_DILIM])) for d in gunler if d + u * GUN_DILIM in kayit]
        ciftler = [(d, g) for d, g in ciftler if len(g) >= ASGARI_PARITE]
        for ad in [*SINYALLER, "bilesik"]:
            ic, net, fark = [], [], []
            for d, g in ciftler:
                p = {s: x for s, x in puan[d][ad].items() if s in g}
                if len(p) < ASGARI_PARITE:
                    continue
                ss = sorted(p, key=lambda s: (p[s], s))
                ic.append(korelasyon(siralar([p[s] for s in ss]), siralar([g[s][0] for s in ss])))
                ust = st.mean(g[s][1] for s in ss[-SEPET:])
                net.append(ust)
                fark.append(ust - st.mean(x[1] for x in g.values()))
            if ic:
                sonuc.append({"sinyal": ad, "ufuk": uad, "gun": len(ic), "ic": st.mean(ic), "ic_t": nw_t(ic, u - 1),
                              "sepet_net": st.mean(net), "evrene_fark": st.mean(fark), "fark_t": nw_t(fark, u - 1)})
        # Rastgele popülasyon: aynı günler, aynı sepet büyüklüğü, rastgele seçim
        pop = [st.mean(st.mean(g[s][1] for s in rng.sample(sorted(g), SEPET)) - st.mean(x[1] for x in g.values())
                       for _, g in ciftler) for _ in range(rastgele)] if ciftler else []
        for r in sonuc:
            if r["ufuk"] == uad and pop:
                r["rastgele_yuzdelik"] = sum(x < r["evrene_fark"] for x in pop) / len(pop)
    return sonuc


def esik(sinama=SINAMA_SAYISI):
    """Çift yönlü %5 için Bonferroni |t| eşiği."""
    return st.NormalDist().inv_cdf(1 - 0.05 / (2 * sinama))


def rapor(satirlar):
    s = degerlendir(satirlar)
    yaz = [f"P1 paralel ölçüm: {len(satirlar)} görüntü, {SINAMA_SAYISI} sınama, gereken |t| >= {esik():.1f}",
           "| Sinyal | Ufuk | Gün | IC | t | İlk 10 net % | Evrene fark % | t | Rastgele yüzdelik |",
           "|---|---|---|---|---|---|---|---|---|"]
    def f(x, b=".1f"):
        return "-" if x is None else format(x, b)
    for r in sorted(s, key=lambda r: -abs(r["ic_t"] or 0)):
        yaz.append(f"| {r['sinyal']} | {r['ufuk']} | {r['gun']} | {r['ic']:+.3f} | {f(r['ic_t'])} | "
                   f"{100 * r['sepet_net']:+.2f} | {100 * r['evrene_fark']:+.2f} | {f(r['fark_t'])} | "
                   f"{f(r.get('rastgele_yuzdelik'), '.2f')} |")
    ana = {(r["sinyal"], r["ufuk"]): r for r in s}
    yaz += ["", "Duyarlılık (karar kuralı değil): evrene fark %, ana sonuç ve üç çıkarma",
            "| Sinyal | Ufuk | Ana | Bayat hariç | Kısa geçmiş hariç | Spread > %1 hariç |", "|---|---|---|---|---|---|"]
    alt = [{(r["sinyal"], r["ufuk"]): r for r in degerlendir(satirlar, rastgele=1, cikar=c)}
           for c in duyarlilik_kumeleri(satirlar).values()]
    for k, r in ana.items():
        h = " | ".join(f(100 * a[k]["evrene_fark"], "+.2f") if k in a else "-" for a in alt)
        yaz.append(f"| {k[0]} | {k[1]} | {100 * r['evrene_fark']:+.2f} | {h} |")
    return "\n".join(yaz)


def oku(yol):
    if not os.path.exists(yol):
        return []
    with open(yol) as f:
        return [json.loads(x) for x in f if x.strip()]


if __name__ == "__main__":
    print(rapor(oku(sys.argv[1])))
