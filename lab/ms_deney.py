"""M1 — milisaniye ölçüm deneyi (yalnız sunucuda; sahip izni 2026-12-29, KARARLAR.md).

Binance'in herkese açık, anahtarsız WebSocket akışını 10 dk dinler (bookTicker + aggTrade), sonra tek satır özet yazar.
Emir yok, anahtar yok. Erişim reddedilirse hata satırı yazıp çıkar; başka yol denemez.

Sorular:  (1) Kahin tavanı: yönü HEP bilseydik, h süre sonraki tipik hareket maliyeti (%0,2 + spread) aşar mıydı?
          (2) Basit sinyaller (defter dengesi, işlem akışı, BTC öncülüğü) h ufkunda ne kadar brüt kazandırır, rastgeleye göre?
          (3) Gecikme: aynı sinyale 0/10/100/250/1000 ms geç girmek kazancı ne kadar yer?
Kullanım: python -m lab.ms_deney <çıktı.jsonl> [saniye]
"""
import bisect
import json
import math
import random
import statistics as st
import sys
import time
from collections import defaultdict

PARITELER = ["btcusdt", "ethusdt", "solusdt", "xrpusdt", "dogeusdt"]
URL = "wss://stream.binance.com:9443/stream?streams=" + "/".join(f"{p}@{k}" for p in PARITELER
                                                                  for k in ("bookTicker", "aggTrade"))
UFUKLAR_MS = (100, 1_000, 10_000, 60_000)
GECIKMELER_MS = (0, 10, 100, 250, 1_000)
ORNEK_MS = 100                                   # parite başına en sık örnekleme
KOMISYON_BP = 20.0                               # gidiş-dönüş, taker %0,1 + %0,1
DENGE_ESIK, AKIS_ESIK, BTC_ESIK_BP = 0.8, 0.8, 2.0
MAX_ORNEK = 20_000


class Toplayici:
    def __init__(self):
        self.t, self.orta, self.spread = defaultdict(list), defaultdict(list), defaultdict(list)
        self.denge, self.akis = defaultdict(list), defaultdict(list)     # örnek anındaki sinyal değerleri
        self.ft, self.fo = defaultdict(list), defaultdict(list)          # her orta fiyat değişimi (örneklenmeden)
        self._islem = defaultdict(list)                                  # son 1 sn'nin işaretli hacmi
        self.gecikme, self.mesaj = [], 0

    def ekle(self, yerel_ms, m):
        d = m.get("data") or {}
        s = d.get("s", "").lower()
        if not s:
            return
        self.mesaj += 1
        if d.get("e") == "aggTrade":
            if len(self.gecikme) < MAX_ORNEK:
                self.gecikme.append(yerel_ms - d["E"])
            self._islem[s].append((yerel_ms, float(d["q"]) * (-1 if d["m"] else 1)))
            return
        if "b" not in d:
            return
        b, a, bq, aq = float(d["b"]), float(d["a"]), float(d["B"]), float(d["A"])
        if b <= 0 or a <= 0 or bq + aq <= 0:
            return
        orta = (a + b) / 2
        if not self.fo[s] or self.fo[s][-1] != orta:
            self.ft[s].append(yerel_ms)
            self.fo[s].append(orta)
        if self.t[s] and yerel_ms - self.t[s][-1] < ORNEK_MS:
            return
        q = self._islem[s] = [x for x in self._islem[s] if yerel_ms - x[0] <= 1_000]
        top = sum(abs(v) for _, v in q)
        self.t[s].append(yerel_ms)
        self.orta[s].append(orta)
        self.spread[s].append((a - b) / orta * 1e4)
        self.denge[s].append((bq - aq) / (bq + aq))
        self.akis[s].append(sum(v for _, v in q) / top if top else 0.0)


def _fiyat(t, orta, an):
    """`an` anında bilinen son orta fiyat."""
    i = bisect.bisect_right(t, an) - 1
    return orta[i] if i >= 0 else None


def _ozet(x):
    if len(x) < 5:
        return {"n": len(x)}
    sap = st.stdev(x)
    return {"n": len(x), "ort_bp": round(st.mean(x), 3), "t": round(st.mean(x) / (sap / math.sqrt(len(x))), 1) if sap else None}


def analiz(k, tohum=1):
    rng = random.Random(tohum)
    out = {"surum": 2, "mesaj": k.mesaj, "ornek": {s: len(v) for s, v in k.t.items()}}
    if k.gecikme:
        g = sorted(k.gecikme)
        out["veri_gecikmesi_ms"] = {"p50": round(g[len(g) // 2], 1), "p95": round(g[int(len(g) * .95)], 1)}
    out["spread_bp"] = {s: round(st.median(v), 3) for s, v in k.spread.items() if v}
    btc_t, btc_o = k.ft.get("btcusdt", []), k.fo.get("btcusdt", [])
    kahin, sinyal = {}, {}
    for h in UFUKLAR_MS:
        mutlak, asan, sonuc = [], 0, defaultdict(list)
        for s, t in k.t.items():
            o, ft, fo, son = k.orta[s], k.ft[s], k.fo[s], defaultdict(lambda: -1e18)
            for i, an in enumerate(t):
                if an + max(GECIKMELER_MS) + h > t[-1]:
                    break
                yon = {"denge": (k.denge[s][i] > DENGE_ESIK) - (k.denge[s][i] < -DENGE_ESIK),
                       "akis": (k.akis[s][i] > AKIS_ESIK) - (k.akis[s][i] < -AKIS_ESIK), "rastgele": rng.choice((-1, 1))}
                if s != "btcusdt" and btc_t:
                    simdi, once = _fiyat(btc_t, btc_o, an), _fiyat(btc_t, btc_o, an - 1_000)
                    r = (simdi / once - 1) * 1e4 if simdi and once else 0.0
                    yon["btc_oncu"] = (r > BTC_ESIK_BP) - (r < -BTC_ESIK_BP)
                if an - son["kahin"] >= h:                          # örtüşmeyen pencereler
                    son["kahin"] = an
                    m = abs(_fiyat(ft, fo, an + h) / o[i] - 1) * 1e4
                    mutlak.append(m)
                    asan += m > KOMISYON_BP + k.spread[s][i]
                for ad, y in yon.items():
                    if y and an - son[ad] >= h:
                        son[ad] = an
                        for gec in GECIKMELER_MS:
                            giris = _fiyat(ft, fo, an + gec)
                            sonuc[ad, gec].append(y * (_fiyat(ft, fo, an + gec + h) / giris - 1) * 1e4)
        if mutlak:
            kahin[str(h)] = {"n": len(mutlak), "ort_hareket_bp": round(st.mean(mutlak), 3),
                             "maliyeti_asan_oran": round(asan / len(mutlak), 5)}
        sinyal[str(h)] = {f"{ad}@{gec}ms": _ozet(v) for (ad, gec), v in sonuc.items()}
    out["kahin"], out["sinyal"] = kahin, sinyal
    return out


def calistir(yol, sure=600):
    import websocket
    k, bas = Toplayici(), time.time()
    satir = {"zaman": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(bas)), "sure_s": sure}
    try:
        ws = websocket.create_connection(URL, timeout=15)
        try:
            while time.time() - bas < sure:
                ham = ws.recv()
                k.ekle(time.time() * 1000, json.loads(ham))
        finally:
            ws.close()
        satir |= analiz(k)
    except Exception as e:  # noqa: BLE001 - erişim reddi dahil: yalnız kaydet, başka yol deneme
        satir["hata"] = f"{type(e).__name__}: {e}"[:300]
    with open(yol, "a") as f:
        f.write(json.dumps(satir) + "\n")
    return satir


if __name__ == "__main__":
    calistir(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 600)
