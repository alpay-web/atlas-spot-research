"""K9: KT1'in BTC kapısının teorik bedeli — yalnız SENTETİK rastgele yürüyüşle (geçmiş veri yok, sonuç verisi yok).

Model: günlük log getiri r ~ N(mu, sigma). Kapı t gününde açık <=> X_t - X_{t-L} > 0 (L = 30 gün, KT1'deki Perf.1M
vekili). Açık kapı ertesi günün getirisine maruz kalmak demektir (KT1'in "yeni giriş yok" kuralının kaba hâli: pozisyonların
7 gün tutulması ve ilk-10 kuralı burada yok; gerçek KT1 maruziyeti kapıyı daha da GEÇ izler).

Ölçülenler (sigma = 1 birimde; sürüklenmesiz durumda sonuç oynaklıktan bağımsızdır):
- kapalı gün oranı, kapalı dönem uzunluğu, 28 günlük pencerenin tümüyle kapalı olma olasılığı (bilgi bedeli),
- kapı açıldığında dipten kaçırılan yükseliş (sigma*sqrt(L) biriminde),
- 28 / 90 / 365 günde kapılı ve sürekli içeride en büyük düşüş oranı; oran <= 0,5 olasılığı (DENEMELER ölçütü 2'nin
  beceri olmadan geçilme olasılığı).
Çalıştır: python3 -m lab.analiz.kapi_teori
"""
import math
import random
import statistics

L = 30


def yol(n, mu, sigma, rng):
    x, out = 0.0, [0.0]
    for _ in range(n):
        x += rng.gauss(mu, sigma)
        out.append(x)
    return out


def kapi(x, lb=L):
    """g[t] = 1 ise t günü kapı açık (t >= lb). İlk lb gün None."""
    return [None if t < lb else (1 if x[t] - x[t - lb] > 0 else 0) for t in range(len(x))]


def donemler(g, deger):
    """g içinde ardışık `deger` dönemleri: [(bas, bit_haric)]."""
    out, bas = [], None
    for t, v in enumerate(g):
        if v == deger and bas is None:
            bas = t
        elif v != deger and bas is not None:
            out.append((bas, t))
            bas = None
    return out


def en_buyuk_dusus(e):
    tepe, dd = e[0], 0.0
    for v in e:
        tepe = max(tepe, v)
        dd = max(dd, tepe - v)
    return dd


def kacan_yukselis(x, g, asgari=1):
    """Her (en az `asgari` gün süren) kapalı dönem için: dönem içindeki dipten kapının açıldığı güne kadarki log yükseliş."""
    out = []
    for bas, bit in donemler(g, 0):
        if bit >= len(x) or bas < L or bit - bas < asgari:
            continue
        dip = min(x[bas:bit + 1])
        out.append(x[bit] - dip)
    return out


def simule(mu=0.0, sigma=1.0, gun=400_000, tohum=20261230, ufuklar=(28, 90, 365), pencere=28):
    rng = random.Random(tohum)
    x = yol(gun, mu, sigma, rng)
    g = kapi(x)
    gg = g[L:-1]
    kapali = 1 - sum(gg) / len(gg)
    sp = [b - a for a, b in donemler(g, 0) if a >= L]
    tam_kapali = [all(v == 0 for v in g[t:t + pencere]) for t in range(L, len(g) - pencere, pencere)]
    acik_gun = [sum(g[t:t + pencere]) for t in range(L, len(g) - pencere, pencere)]
    kacan = [k / (sigma * math.sqrt(L)) for k in kacan_yukselis(x, g)]
    kacan14 = [k / (sigma * math.sqrt(L)) for k in kacan_yukselis(x, g, asgari=14)]
    acilis_yil = 365 * len([1 for a, _ in donemler(g, 1) if a > L]) / (len(g) - L)
    r = [x[t + 1] - x[t] for t in range(len(x) - 1)]
    oran = {}
    for T in ufuklar:
        oranlar = []
        for t0 in range(L, len(x) - T - 1, T):
            e_ic, e_kp = [0.0], [0.0]
            for t in range(t0, t0 + T):
                e_ic.append(e_ic[-1] + r[t])
                e_kp.append(e_kp[-1] + g[t] * r[t])
            d_ic = en_buyuk_dusus(e_ic)
            if d_ic > 0:
                oranlar.append(en_buyuk_dusus(e_kp) / d_ic)
        oran[T] = {"medyan": statistics.median(oranlar), "p_yari": sum(o <= 0.5 for o in oranlar) / len(oranlar)}
    gunluk_bedel = statistics.fmean((1 - g[t]) * r[t] for t in range(L, len(r)))   # kapı kapalıyken kaçan getiri / gün
    return {
        "kapali_oran": kapali,
        "kapali_donem_ort": statistics.fmean(sp), "kapali_donem_medyan": statistics.median(sp),
        "kapali_donem_p90": sorted(sp)[int(0.9 * len(sp))],
        "pencere_tam_kapali": sum(tam_kapali) / len(tam_kapali),
        "pencere_acik_gun_medyan": statistics.median(acik_gun),
        "kacan_medyan_sigmaL": statistics.median(kacan), "kacan_ort_sigmaL": statistics.fmean(kacan),
        "kacan14_medyan_sigmaL": statistics.median(kacan14), "uzun_kapali_yil": 365 * len(kacan14) / (len(g) - L),
        "acilis_yil": acilis_yil,
        "dd_oran": oran, "gunluk_bedel": gunluk_bedel,
    }


def v_yolu(dusus_gun=40, yukselis_gun=40, a=1.0, b=1.0):
    """Doğrusal V (log fiyat): dusus_gun boyunca -a/gün, sonra +b/gün."""
    x = [0.0]
    for _ in range(dusus_gun):
        x.append(x[-1] - a)
    for _ in range(yukselis_gun):
        x.append(x[-1] + b)
    return x


if __name__ == "__main__":
    s = 0.6 / math.sqrt(365)   # yuvarlak varsayım: yıllık %60 oynaklık (BTC mertebesi); sürüklenmesizde sonuç buna bağlı değil
    for ad, mu in (("sürüklenme 0", 0.0), ("yıllık +%50", math.log(1.5) / 365), ("yıllık -%33", math.log(0.67) / 365)):
        o = simule(mu=mu, sigma=s)
        print(ad, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items() if k != "dd_oran"})
        print("   dd_oran", {T: {k: round(v, 3) for k, v in d.items()} for T, d in o["dd_oran"].items()})
        def pct(z):
            return round(100 * (math.exp(z * s * math.sqrt(L)) - 1), 1)
        print("   kaçan yükseliş medyanı (fiyat %): tüm dönemler", pct(o["kacan_medyan_sigmaL"]),
              "| >= 14 gün kapalı", pct(o["kacan14_medyan_sigmaL"]), " günlük bedel (%):", round(100 * o["gunluk_bedel"], 4))
