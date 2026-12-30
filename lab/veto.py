"""K6: alternatif veri vetoları T1 (takvim) ve K1 (piyasa genişliği kaskadı) — ÖLÇÜM katmanı, strateji değil.

Kurallar docs/arastirma/alternatif_veri.md §9.1-9.2'de veriden önce yazıldı; burada aynen kodlanır. Hiçbir varyant bu modülü
çağırmaz (canlı döngü değişmedi). Kayıtlı görüntülerden (snap_*.jsonl.gz) çevrimdışı gölge ölçüm yapar:
- T1: bir zamanın CPI / FOMC / funding penceresinde olup olmadığı (tabakalama etiketi).
- K1: piyasanın yarısı 5 dk'da <= -%1 ya da BTC 15 dk'da <= -%2 → 60 dk "yeni giriş yok"; her tetik sayacı sıfırlar.
  Her yeni bölümün (bölüm = sayaç kapalıyken gelen ilk tetik) 60 dk / 4 sa / 24 sa sonraki eşit ağırlıklı evren getirisi,
  aynı ufukta saatlik taban örnekleriyle karşılaştırılır. Değerlendirme kuralı DENEMELER.md 2026-12-30 23:45 UTC.

Çalıştır (sunucuda): python3 -m lab.veto /var/lib/atlas/canli   → k1_golge.jsonl + özet (stdout, JSON)
TradingView `change|N` alanları yüzde birimindedir (-1.0 = -%1).
"""
import datetime as dt
import json
import math
import os
import statistics
import sys
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
TAKVIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "takvim", "makro.json")
DK = 60_000

# T1 (alternatif_veri.md §9.1): pencere = [olay - once, olay + sonra)
T1_PENCERE_DK = {"CPI": (30, 60), "FOMC": (30, 120)}
T1_FUNDING_SAAT = (0, 8, 16)            # UTC
T1_FUNDING_DK = 5                       # ± dakika

# K1 (alternatif_veri.md §9.2)
K1_ORAN = 0.50                          # evrenin >= %50'si
K1_ESIK_5 = -1.0                        # change|5 <= -%1
K1_BTC_ESIK_15 = -2.0                   # BTC change|15 <= -%2
K1_SURE_DK = 60
BTC = "BINANCE:BTCUSDT"

UFUKLAR_DK = (60, 240, 1440)
UFUK_TOLERANS_DK = 5                    # hedef zamandan sonra en geç bu kadar içinde görüntü yoksa ölçüm yok (boşluk)


def takvim_oku(yol=TAKVIM):
    with open(yol) as f:
        return json.load(f)["olaylar"]


def olay_ms(olay):
    """Olayın UTC epoch ms zamanı (ET'den yaz saatiyle çevrilir)."""
    sa, dk = map(int, olay["saat_et"].split(":"))
    y, a, g = map(int, olay["tarih"].split("-"))
    return int(dt.datetime(y, a, g, sa, dk, tzinfo=ET).timestamp() * 1000)


def t1_pencereleri(olaylar):
    """[(bas_ms, bit_ms, tur)] — karar açıklanmayan FOMC toplantısı (karar=false) pencere açmaz."""
    out = []
    for o in olaylar:
        if o["tur"] == "FOMC" and not o.get("karar", True):
            continue
        once, sonra = T1_PENCERE_DK[o["tur"]]
        t = olay_ms(o)
        out.append((t - once * DK, t + sonra * DK, o["tur"]))
    return sorted(out)


def t1_etiket(ts_ms, pencereler):
    """ts bir T1 penceresindeyse 'CPI' / 'FOMC' / 'FUNDING', değilse None. Makro olay funding'e önceliklidir."""
    for bas, bit, tur in pencereler:
        if bas <= ts_ms < bit:
            return tur
    gun = ts_ms - ts_ms % (1440 * DK)
    for sa in T1_FUNDING_SAAT + (24,):
        if abs(ts_ms - (gun + sa * 60 * DK)) <= T1_FUNDING_DK * DK:
            return "FUNDING"
    return None


def k1_kosulu(snaps):
    """(tetik, oran): oran = change|5 <= -%1 olan paritelerin, alanı dolu paritelere oranı."""
    degerler = [s.get("change|5") for s in snaps.values()]
    degerler = [v for v in degerler if v is not None]
    oran = sum(v <= K1_ESIK_5 for v in degerler) / len(degerler) if degerler else 0.0
    btc15 = (snaps.get(BTC) or {}).get("change|15")
    return (bool(degerler) and oran >= K1_ORAN) or (btc15 is not None and btc15 <= K1_BTC_ESIK_15), oran


class K1Sayac:
    """60 dk veto sayacı. gozle() → (veto_aktif, yeni_bolum, oran)."""

    def __init__(self):
        self.bitis = None

    def gozle(self, ts, snaps):
        tetik, oran = k1_kosulu(snaps)
        yeni = False
        if tetik:
            yeni = self.bitis is None or ts >= self.bitis
            self.bitis = ts + K1_SURE_DK * DK
        return self.bitis is not None and ts < self.bitis, yeni, oran


def evren_getirisi(fiyat0, snaps):
    """Eşit ağırlıklı ortalama getiri (%), iki görüntüde de fiyatı olan paritelerde."""
    r = [(snaps[s]["close"] / p - 1) * 100 for s, p in fiyat0.items()
         if s in snaps and snaps[s].get("close") and p]
    return statistics.fmean(r) if r else None


def _fiyatlar(snaps):
    return {s: v["close"] for s, v in snaps.items() if v.get("close")}


def k1_golge(kayitlar, pencereler=()):
    """kayitlar: zaman sıralı [(ts_ms, snaps)]. Döner: (bolumler, taban).
    bolum: {"ts", "oran", "btc15", "t1", "sure_dk", "r60", "r240", "r1440"} — r = bölüm başından sonraki evren getirisi (%).
    taban: her UTC saatinin, K1 vetosu aktif olmayan ilk görüntüsünden aynı ölçüm (koşulsuz kıyas)."""
    sayac = K1Sayac()
    bolumler, taban, bekleyen = [], [], []       # bekleyen: [kayit, fiyat0, {ufuk: hedef_ms}]
    son_saat = None
    acik = None
    for ts, snaps in kayitlar:
        for b in list(bekleyen):
            kayit, fiyat0, hedefler = b
            for u, hedef in list(hedefler.items()):
                if ts >= hedef:
                    kayit[f"r{u}"] = (evren_getirisi(fiyat0, snaps)
                                      if ts - hedef <= UFUK_TOLERANS_DK * DK else None)
                    del hedefler[u]
            if not hedefler:
                bekleyen.remove(b)
        aktif, yeni, oran = sayac.gozle(ts, snaps)
        if yeni:
            acik = {"ts": ts, "oran": round(oran, 3), "btc15": (snaps.get(BTC) or {}).get("change|15"),
                    "t1": t1_etiket(ts, pencereler), "sure_dk": None}
            bolumler.append(acik)
            bekleyen.append([acik, _fiyatlar(snaps), {u: ts + u * DK for u in UFUKLAR_DK}])
        if acik is not None and sayac.bitis is not None:
            acik["sure_dk"] = round((sayac.bitis - acik["ts"]) / DK, 1)
        saat = ts // (60 * DK)
        if saat != son_saat and not aktif:
            son_saat = saat
            t = {"ts": ts, "t1": t1_etiket(ts, pencereler)}
            taban.append(t)
            bekleyen.append([t, _fiyatlar(snaps), {u: ts + u * DK for u in UFUKLAR_DK}])
    for kayit, _, hedefler in bekleyen:             # veri bitti: ölçülemeyen ufuk None
        for u in hedefler:
            kayit.setdefault(f"r{u}", None)
    return bolumler, taban


def _gunluk(kayitlar, alan):
    """Bir UTC gününün gözlemleri tek gözlem (ortalama) sayılır: örtüşen pencerelerin bağımlılığına karşı."""
    gunler = {}
    for k in kayitlar:
        if k.get(alan) is not None:
            gunler.setdefault(k["ts"] // (1440 * DK), []).append(k[alan])
    return [statistics.fmean(v) for v in gunler.values()]


def welch_t(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    va, vb = statistics.variance(a), statistics.variance(b)
    se = math.sqrt(va / len(a) + vb / len(b))
    return (statistics.fmean(a) - statistics.fmean(b)) / se if se > 0 else None


def ozet(bolumler, taban):
    """Ufuk başına: bölüm sayısı, gün sayısı, ortalama (%), taban ortalaması (%), gün kümeli Welch t."""
    out = {"bolum": len(bolumler), "taban": len(taban)}
    for u in UFUKLAR_DK:
        a, b = _gunluk(bolumler, f"r{u}"), _gunluk(taban, f"r{u}")
        out[f"{u}dk"] = {"gun": len(a), "ort": round(statistics.fmean(a), 3) if a else None,
                         "taban_ort": round(statistics.fmean(b), 3) if b else None,
                         "t": None if (t := welch_t(a, b)) is None else round(t, 2)}
    return out


def main(dizin):
    import glob

    from lab.run import snap_kayitlari
    pencereler = t1_pencereleri(takvim_oku())
    bolumler, taban = k1_golge(snap_kayitlari(glob.glob(os.path.join(dizin, "snap_*.jsonl.gz"))), pencereler)
    with open(os.path.join(dizin, "k1_golge.jsonl"), "w") as f:
        f.writelines(json.dumps(b) + "\n" for b in bolumler)
    print(json.dumps(ozet(bolumler, taban), ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ATLAS_VERI", "data/canli"))
