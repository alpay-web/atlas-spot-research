"""Y1 — "En çok yükselenler" ölçümü: Binance'teki TÜM USDT spot pariteleri, saatte bir (yalnız top-93 değil).

Her saat :20'de liste çekilir (karar), en az 60 sn sonra fiyatlar yeniden çekilir (dolum). Gruplar: 24 saatte en çok yükselen 10,
en çok düşen 10. Kıyas: aynı anda aynı hacim eşiğini geçen bütün pariteler. 1, 4 ve 24 saat sonra kapanır. Emir ve pozisyon yok.
Tanım ve karar kuralı DENEMELER.md'de (2026-12-30, Y1); sonuca bakıp değiştirilmez.
Değerlendirme: python -m lab.yukselen <yukselen.jsonl>
"""
import json
import statistics as st
import sys
from collections import defaultdict

from lab import paralel as p

SAAT_MS = 3_600_000
KAYMA_MS = 20 * 60_000
DOLUM_MS = 60_000                     # listeden en az bu kadar sonra dolum
EN_GEC_MS = 10 * 60_000               # dilim başından bu kadar gecikirse o saat atlanır
UFUKLAR = {"1s": 1, "4s": 4, "24s": 24}
GRUP = 10
ASGARI_HACIM = 1_000_000              # 24 saatlik USD hacim
ASGARI_PARITE = 40
SABIT = {"USDC", "FDUSD", "TUSD", "DAI", "USDE", "USDS", "PYUSD", "BUSD", "USD1", "EUR", "EURI", "XUSD", "BFUSD", "RLUSD",
         "AEUR", "USDP", "PAXG", "XAUT", "U"}
ALANLAR = ["close", "bid", "ask", "24h_close_change|5", "24h_vol|5"]
SINAMA_SAYISI = 2 * len(UFUKLAR)
SORGU = {"filter": [{"left": "exchange", "operation": "equal", "right": "BINANCE"},
                    {"left": "currency", "operation": "equal", "right": "USDT"},
                    {"left": "type", "operation": "equal", "right": "spot"}], "columns": ALANLAR, "range": [0, 2000]}


def sec(liste):
    """{"yukselen": [...], "dusen": [...], "evren": [...]} — yalnız karar anındaki listeyle."""
    ev = [s for s, v in liste.items() if v.get("close") and v.get("24h_close_change|5") is not None
          and (v.get("24h_vol|5") or 0) >= ASGARI_HACIM and s.split(":")[-1].removesuffix("USDT") not in SABIT]
    ev.sort(key=lambda s: (-liste[s]["24h_close_change|5"], s))
    return {"yukselen": ev[:GRUP], "dusen": ev[-GRUP:], "evren": sorted(ev)}


class Olcer:
    gruplar, kayma = ("yukselen", "dusen"), KAYMA_MS        # Y2 (lab/tarama.py) alt sınıfta değiştirir
    sec = staticmethod(sec)

    def __init__(self, durum=None):
        d = durum or {}
        self.son, self.acik, self.karar = d.get("son"), d.get("acik", []), None

    def durum(self):
        return {"son": self.son, "acik": self.acik}

    def gozle(self, ts, cek):
        """Biten ölçüm satırlarını döndürür. `cek()` tüm pariteleri {sembol: alanlar} olarak getirir."""
        saat = (ts - self.kayma) // SAAT_MS
        gec = ts - self.kayma - saat * SAAT_MS
        if gec > EN_GEC_MS or (self.son is not None and saat <= self.son):
            return []
        if self.karar is None or self.karar["saat"] != saat:
            if self.karar is None or ts >= self.karar.get("bekle", 0):
                self.karar = {"saat": saat, "ts": ts, "bekle": ts + DOLUM_MS, "grup": None}
                self.karar["grup"] = self.sec(cek())
            return []
        if self.karar["grup"] is None:                       # liste çekilemedi; 60 sn sonra yeniden dene
            if ts >= self.karar["bekle"]:
                self.karar["bekle"] = ts + DOLUM_MS
                self.karar["grup"] = self.sec(cek())
            return []
        if ts < self.karar["bekle"]:
            return []
        self.karar["bekle"] = ts + DOLUM_MS                  # hata olursa 60 sn sonra yeniden dener
        fiyat = {s: v for s, v in cek().items() if v.get("close")}
        self.son, biten, kalan = saat, [], []
        for a in self.acik:
            for u, n in UFUKLAR.items():
                if saat - a["saat"] == n:
                    biten.append(self._kapat(a, u, ts, fiyat))
            if saat - a["saat"] < max(UFUKLAR.values()):
                kalan.append(a)
        g = self.karar["grup"]
        if len(g["evren"]) >= ASGARI_PARITE:
            kalan.append({"saat": saat, "ts": ts, **{ad: g[ad] for ad in self.gruplar},
                          "giris": {s: [p._alis(fiyat[s]), fiyat[s]["close"]] for s in g["evren"] if s in fiyat}})
        self.acik, self.karar = kalan, None
        return biten

    def _kapat(self, a, u, ts, fiyat):
        net = {s: p._satis(fiyat[s]) * (1 - p.KOMISYON) / (al * (1 + p.KOMISYON)) - 1
               for s, (al, _) in a["giris"].items() if s in fiyat}
        brut = {s: fiyat[s]["close"] / c - 1 for s, (_, c) in a["giris"].items() if s in fiyat}
        r = {"saat": a["saat"], "ufuk": u, "giris_ts": a["ts"], "cikis_ts": ts, "evren_n": len(net),
             "evren_net": round(st.mean(net.values()), 6), "evren_brut": round(st.mean(brut.values()), 6)}
        for ad in self.gruplar:
            x = [s for s in a[ad] if s in net]
            r[ad] = {s.split(":")[-1].removesuffix("USDT"): round(net[s], 5) for s in x}
            r[ad + "_brut"] = round(st.mean(brut[s] for s in x), 6) if x else None
        return r


def degerlendir(satirlar, gruplar=Olcer.gruplar):
    """Aynı güne düşen (örtüşen) saatler tek gözlemde birleştirilir; t günler arası, 24 sa ufkunda Newey-West (gecikme 1)."""
    out = []
    for u in UFUKLAR:
        for ad in gruplar:
            gun = defaultdict(list)
            for r in satirlar:
                if r["ufuk"] == u and r[ad]:
                    n = st.mean(r[ad].values())
                    gun[r["saat"] // 24].append((n, n - r["evren_net"]))
            if gun:
                net = [st.mean(a for a, _ in v) for _, v in sorted(gun.items())]
                fark = [st.mean(b for _, b in v) for _, v in sorted(gun.items())]
                out.append({"grup": ad, "ufuk": u, "gun": len(gun), "net": st.mean(net), "net_t": p.nw_t(net, u == "24s"),
                            "fark": st.mean(fark), "fark_t": p.nw_t(fark, u == "24s")})
    return out


def durum_oku(yol):
    try:
        with open(yol) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def yazdir(sonuc):
    for r in sonuc:
        t = [("-" if r[k] is None else f"{r[k]:+.1f}") for k in ("net_t", "fark_t")]
        print(f"{r['grup']:15} {r['ufuk']:4} gün={r['gun']:3} net %{100 * r['net']:+.2f} (t {t[0]})  "
              f"piyasaya fark %{100 * r['fark']:+.2f} (t {t[1]})")


if __name__ == "__main__":
    print(f"Y1: {SINAMA_SAYISI} sınama, gereken |t| >= {p.esik(SINAMA_SAYISI):.1f}")
    yazdir(degerlendir(p.oku(sys.argv[1])))
