"""Y2 — tarama karşılaştırması: hangi "yükselen coin" taraması gerçekten kazandıran coinleri buluyor?

Dört tarama aynı anda, her biri 7 coin (sahibin ATLAS ayarı: ilk 7, 24 sa hacim >= 500.000 USDT):
- atlas_yukselen, atlas_dengeli, atlas_volatil: ATLAS v95.4 fetch_top_movers (3708-3861) formülleri, aynen.
- tv_sayfa: TradingView "En çok yükselenler" sayfası ölçütü (piyasa değeri ilk 500 coin, 24 sa değişim), Binance'te işlem görenler.
Veri: Binance açık /api/v3/ticker/24hr (ATLAS'ın kaynağı; anahtarsız, gerçek zamanlı alış-satış). Yalnız sunucuda.
Saatte bir (:40 UTC) karar, >= 60 sn sonra dolum, 1/4/24 sa sonra kapanış; kıyas aynı eşiği geçen tüm pariteler.
Emir ve pozisyon yok. Karar kuralı DENEMELER.md 2026-12-31 (Y2). Değerlendirme: python -m lab.tarama <tarama.jsonl>
"""
import json
import math
import sys
import urllib.request

from lab import paralel as p
from lab import tv_recorder as tv
from lab import yukselen as y

URL = "https://api.binance.com/api/v3/ticker/24hr"
ILK_N, ASGARI_HACIM, ASGARI_ISLEM, ASGARI_DEGISIM = 7, 500_000, 1_000, -15
# ATLAS 'contains' ile eler; "UPUSDT" JUP gibi coinleri de eler. Ölçülen ATLAS'ın kendisi olduğu için hata korunur.
HARIC = ("UPUSDT", "DOWNUSDT", "BULLUSDT", "BEARUSDT", "USDCUSDT", "BUSDUSDT", "TUSDUSDT", "USDPUSDT", "FDUSDUSDT",
         "EURUSDT", "GBPUSDT", "TRYUSDT", "BRLUSDT")
AGIRLIK = {"atlas_yukselen": (0, 1, 0), "atlas_dengeli": (0.35, 0.35, 0.30), "atlas_volatil": (0.6, 0, 0.4)}
GRUPLAR = (*AGIRLIK, "tv_sayfa")
TV_SIRA, TV_FIYAT_PAYI = 500, 0.05
TV_SORGU = {"columns": ["base_currency", "24h_close_change|5", "close"], "range": [0, 150],
            "filter": [{"left": "crypto_total_rank", "operation": "in_range", "right": [1, TV_SIRA]}],
            "sort": {"sortBy": "24h_close_change|5", "sortOrder": "desc"}}


def _olcek(x):
    lo, hi = min(x.values()), max(x.values())
    return {s: (v - lo) / (hi - lo) if hi > lo else 0.5 for s, v in x.items()}


def sec(veri):
    b = {s: v for s, v in veri["binance"].items() if v["hacim"] >= ASGARI_HACIM and v["islem"] >= ASGARI_ISLEM
         and v["close"] > 0 and not any(h in s for h in HARIC)}
    out = {ad: [] for ad in GRUPLAR} | {"evren": sorted(b)}
    if not b:
        return out
    vol = _olcek({s: (v["high"] - v["low"]) / v["close"] for s, v in b.items()})
    mom = _olcek({s: v["degisim"] for s, v in b.items()})
    lik = _olcek({s: math.log10(v["hacim"] * v["islem"] + 1) for s, v in b.items()})
    uygun = [s for s, v in b.items() if v["degisim"] > ASGARI_DEGISIM]
    for ad, (a, m, k) in AGIRLIK.items():
        out[ad] = sorted(uygun, key=lambda s: (-(a * vol[s] + m * mom[s] + k * lik[s]), s))[:ILK_N]
    for taban, _, fiyat in veri["tv"]:                              # sayfa sırası; aynı kısaltmalı başka coin fiyattan ayıklanır
        s = f"{(taban or '').upper()}USDT"
        if s in b and s not in out["tv_sayfa"] and fiyat and abs(fiyat / b[s]["close"] - 1) <= TV_FIYAT_PAYI:
            out["tv_sayfa"].append(s)
    out["tv_sayfa"] = out["tv_sayfa"][:ILK_N]
    return out


def binance_cek():
    with urllib.request.urlopen(URL, timeout=20) as r:
        return {x["symbol"]: {"close": float(x["lastPrice"]), "bid": float(x["bidPrice"]), "ask": float(x["askPrice"]),
                              "high": float(x["highPrice"]), "low": float(x["lowPrice"]), "hacim": float(x["quoteVolume"]),
                              "islem": x["count"], "degisim": float(x["priceChangePercent"])}
                for x in json.load(r) if x["symbol"].endswith("USDT")}


def cek(karar):
    b = binance_cek()
    return {"binance": b, "tv": [r["d"] for r in tv.post(tv.SCAN_COIN, TV_SORGU)["data"]]} if karar else b


def fiyat_farki(snaps, binance):
    """TradingView son fiyatının Binance gerçek zamanlı orta fiyatından sapması (%), ortak paritelerde; veri doğruluğu denetimi."""
    f = {}
    for s, v in snaps.items():
        b = binance.get(s.split(":")[-1])
        if b and v.get("close") and b["bid"] > 0 and b["ask"] > 0:
            f[s.split(":")[-1].removesuffix("USDT")] = abs(v["close"] / ((b["bid"] + b["ask"]) / 2) - 1) * 100
    if not f:
        return None
    x = sorted(f.values())
    return {"n": len(x), "ortanca": round(x[len(x) // 2], 4), "p95": round(x[int(len(x) * 0.95)], 4),
            "en_kotu": {s: round(f[s], 3) for s in sorted(f, key=f.get)[-3:]}}


class Tarayici(y.Olcer):
    gruplar, kayma = GRUPLAR, 40 * 60_000
    sec = staticmethod(sec)
    kapali = False

    def karar_asamasi(self):
        """Sıradaki istek liste (True) mi, dolum fiyatı (False) mı."""
        return self.karar is None or self.karar["grup"] is None

    def gozle(self, ts, cek):
        return [] if self.kapali else super().gozle(ts, cek)


if __name__ == "__main__":
    n = len(GRUPLAR) * len(y.UFUKLAR)
    print(f"Y2: {n} sınama, gereken |t| >= {p.esik(n):.1f}")
    y.yazdir(y.degerlendir(p.oku(sys.argv[1]), GRUPLAR))
