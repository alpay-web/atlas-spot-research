"""Çoklu test güvenceleri ve kabul ölçütü (yalnız stdlib; numpy varsa özdeğer tabanlı etkin deneme sayısı).

- PSR / Deflated Sharpe: Bailey & López de Prado (2012, 2014). Sharpe işlem başınadır (yıllıklandırılmaz).
- Benjamini-Hochberg (bağımsız/pozitif bağımlı) ve Benjamini-Yekutieli (keyfi bağımlılık) yanlış keşif oranı.
- Etkin deneme sayısı: davranış kümeleri (aynı işlem dizisi = tek deneme), ortalama korelasyon
  N_eff = ρ̄ + (1-ρ̄)·N, ve korelasyon matrisinin özdeğer katılım oranı (Σλ)²/Σλ².
- Rastgele-giriş kontrol popülasyonu ile kıyas (ampirik yüzdelik / p).
- Thompson dağıtıcı (opsiyonel, indirimli Normal; "nakit" kolu θ=0).
- kabul_raporu(): DENEMELER.md 2026-12-12 09:00 kabul ölçütünün 5 maddesi.
"""
from __future__ import annotations

import math
import random
from statistics import NormalDist

_N = NormalDist()
EULER_GAMMA = 0.5772156649015329


# ------------------------------------------------------------ momentler, Sharpe
def momentler(n, s1, s2, s3, s4):
    """Toplamlardan (Σr, Σr², Σr³, Σr⁴): ortalama, örneklem std, çarpıklık, basıklık (fazlalık DEĞİL, normal=3)."""
    if n < 2:
        return (s1 / n if n else 0.0), 0.0, 0.0, 3.0
    m = s1 / n
    m2 = max(s2 / n - m * m, 0.0)
    if m2 <= 0:
        return m, 0.0, 0.0, 3.0
    m3 = s3 / n - 3 * m * s2 / n + 2 * m ** 3
    m4 = s4 / n - 4 * m * s3 / n + 6 * m * m * s2 / n - 3 * m ** 4
    sd = math.sqrt(m2 * n / (n - 1))
    return m, sd, m3 / m2 ** 1.5, max(m4 / m2 ** 2, 1.0)


def ozet_getiri(rs):
    n = len(rs)
    return momentler(n, sum(rs), sum(r * r for r in rs), sum(r ** 3 for r in rs), sum(r ** 4 for r in rs))


def sharpe(m, sd):
    return m / sd if sd > 0 else 0.0


def psr(sr, n, carpik, basik, sr0=0.0):
    """Olasılıksal Sharpe oranı P(SR_gerçek > sr0)."""
    if n < 2:
        return 0.0
    payda = 1 - carpik * sr + (basik - 1) / 4 * sr * sr
    if payda <= 0:
        payda = 1e-12
    return _N.cdf((sr - sr0) * math.sqrt(n - 1) / math.sqrt(payda))


def beklenen_max_sr(N, sr_var):
    """N bağımsız denemede SR'nin beklenen en büyüğü (gerçek SR=0 iken): DSR eşiği SR0."""
    if N <= 1 or sr_var <= 0:
        return 0.0
    return math.sqrt(sr_var) * ((1 - EULER_GAMMA) * _N.inv_cdf(1 - 1 / N)
                                + EULER_GAMMA * _N.inv_cdf(1 - 1 / (N * math.e)))


def dsr(sr, n, carpik, basik, N, sr_var):
    """Deflated Sharpe olasılığı."""
    return psr(sr, n, carpik, basik, beklenen_max_sr(N, sr_var))


def tek_yonlu_p(sr, n, carpik=0.0, basik=3.0):
    """H0: SR ≤ 0 için p ≈ 1 - PSR(0)."""
    return 1.0 - psr(sr, n, carpik, basik, 0.0)


# ------------------------------------------------------------ FDR
def bh(pler, q=0.10, bagimli=False):
    """Benjamini-Hochberg (bagimli=True: Benjamini-Yekutieli). Döner: reddedilen (keşif) bayrakları."""
    m = len(pler)
    if m == 0:
        return []
    c = sum(1 / i for i in range(1, m + 1)) if bagimli else 1.0
    sira = sorted(range(m), key=lambda i: pler[i])
    k = 0
    for r, i in enumerate(sira, 1):
        if pler[i] <= r * q / (m * c):
            k = r
    red = [False] * m
    for i in sira[:k]:
        red[i] = True
    return red


# ------------------------------------------------------------ etkin deneme
def kumeler(izler, gecerli=None):
    """Davranış kümeleri: aynı iz (aynı işlem dizisi) -> tek küme. Döner {iz: [indeksler]} (indeks sırasıyla)."""
    k = {}
    for i, h in enumerate(izler):
        if gecerli is None or gecerli[i]:
            k.setdefault(int(h), []).append(i)
    return k


def etkin_deneme_rho(N, rho_ort):
    """Bailey & López de Prado: N̂ = ρ̄ + (1-ρ̄)·N (ρ̄ < 0 ise 0'a kırpılır)."""
    rho = min(max(rho_ort, 0.0), 1.0)
    return rho + (1 - rho) * N


def etkin_deneme_ozdeger(M):
    """M: (zaman × deneme) getiri matrisi (numpy). Döner (katılım oranı, ortalama korelasyon, kullanılan sütun)."""
    import numpy as np
    M = np.asarray(M, float)
    sd = M.std(0)
    M = M[:, sd > 0]
    k = M.shape[1]
    if k < 2 or M.shape[0] < 3:
        return float(k), 0.0, k
    C = np.corrcoef(M, rowvar=False)
    C = np.nan_to_num(C)
    lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    pr = float(lam.sum() ** 2 / (lam ** 2).sum())
    rho = float((C.sum() - k) / (k * (k - 1)))
    return pr, rho, k


# ------------------------------------------------------------ kontrol
def yuzdelik(xs, yuzde):
    xs = sorted(xs)
    if not xs:
        return math.nan
    k = (len(xs) - 1) * yuzde / 100
    a = int(math.floor(k))
    b = min(a + 1, len(xs) - 1)
    return xs[a] + (xs[b] - xs[a]) * (k - a)


def kontrol_p(x, kontrol):
    """Ampirik p = (1 + #{k ≥ x}) / (1 + n)."""
    return (1 + sum(1 for k in kontrol if k >= x)) / (1 + len(kontrol))


# ------------------------------------------------------------ Thompson
class ThompsonDagitici:
    """İndirimli Normal posteriorlu Thompson (deneysel_yontemler.md X2 tasarımı): önsel ort 0, önsel std %0,5,
    gözlem std %1, indirim 0,99; getiriler YÜZDE. Nakit kolu θ=0: hiçbir kolun örneği > 0 değilse None.
    Not: gölge defterler tam bilgi verdiğinden bu yalnız dikkat/sermaye dağıtımı içindir; kabulü etkilemez."""

    def __init__(self, k, onsel_std=0.5, gurultu_std=1.0, indirim=0.99, tohum=0):
        self.k, self.s0, self.sg, self.ind = k, onsel_std, gurultu_std, indirim
        self.w = [0.0] * k
        self.wx = [0.0] * k
        self.rng = random.Random(tohum)

    def guncelle(self, kol, getiri_yuzde):
        for i in range(self.k):
            self.w[i] *= self.ind
            self.wx[i] *= self.ind
        self.w[kol] += 1.0
        self.wx[kol] += getiri_yuzde

    def posterior(self, kol):
        hassas = 1 / self.s0 ** 2 + self.w[kol] / self.sg ** 2
        return (self.wx[kol] / self.sg ** 2) / hassas, math.sqrt(1 / hassas)

    def sec(self, uygun=None, adet=1):
        kollar = range(self.k) if uygun is None else uygun
        orn = []
        for i in kollar:
            m, s = self.posterior(i)
            orn.append((self.rng.gauss(m, s), i))
        orn.sort(reverse=True)
        sec = [i for th, i in orn[:adet] if th > 0]
        return (sec[0] if sec else None) if adet == 1 else sec


# ------------------------------------------------------------ kabul ölçütü
KABUL_KURALI = {"donem_gun": 3, "min_islem": 30, "min_donem": 3, "dsr_esik": 0.95, "kontrol_yuzde": 95,
                "min_kontrol": 20, "btc_yatay_yuzde": 2.0, "yogunluk_esik": 0.5, "min_gerekce": 20}
GUN_MS = 86_400_000


def donemler(islemler, secim_ts, simdi_ts, donem_gun=3):
    """Örtüşmeyen dönemler: sınırlar secim_ts + k·donem_gun (k tamsayı); yalnız tamamlanmış dönemler.
    İşlem, çıkış zamanının düştüğü döneme yazılır. Döner [{bas, son, sonra, n, pnl, rs}]."""
    L = donem_gun * GUN_MS
    out = {}
    for t in islemler:
        k = (t["cikis_ts"] - secim_ts) // L
        bas = secim_ts + k * L
        if bas + L > simdi_ts:
            continue
        d = out.setdefault(k, {"bas": bas, "son": bas + L, "sonra": k >= 0, "n": 0, "pnl": 0.0, "rs": []})
        d["n"] += 1
        d["pnl"] += t["pnl"]
        d["rs"].append(t["r"])
    return [out[k] for k in sorted(out)]


def btc_rejimi(btc_saatlik, bas, son, yatay_yuzde=2.0):
    """BTC'nin dönem içi yönü: 'yukselen' / 'dusen' / 'yatay' / None (veri yok). btc_saatlik: [(ts, close)]."""
    xs = [c for t, c in btc_saatlik if bas <= t < son and c]
    if len(xs) < 2:
        return None
    r = (xs[-1] / xs[0] - 1) * 100
    return "yukselen" if r > yatay_yuzde else "dusen" if r < -yatay_yuzde else "yatay"


def kabul_raporu(aday, islemler, secim_ts, simdi_ts, btc_saatlik, kontrol_ortalamalar, deneme_sayisi, sr_var,
                 kural=None):
    """DENEMELER.md 2026-12-12 09:00 kabul ölçütü. Her madde: gecti True/False/None (None = veri yetersiz).
    aday: {"gerekce", "basit", "dolum"(vars. "B2"), ...}; islemler: [{giris_ts, cikis_ts, r, pnl, parite}]
    (adayın seçimden önce ve sonra bütün işlemleri); kontrol_ortalamalar: aynı seçim-sonrası dönemde kontrol
    popülasyonu üyelerinin (n ≥ min_islem) işlem başı net ortalama getirisi; deneme_sayisi: resmî toplam deneme
    (DENEMELER tekil + uzayda ziyaret edilen üye); sr_var: denemeler arası SR varyansı."""
    k = dict(KABUL_KURALI, **(kural or {}))
    rapor = {"basit": bool(aday.get("basit")), "deneme_sayisi": deneme_sayisi}

    # 1. Dayanak
    g = str(aday.get("gerekce") or "").strip()
    rapor["1_dayanak"] = {"gecti": len(g) >= k["min_gerekce"], "gerekce": g,
                          "not": "Gerekçe uzay kaydında sonuçlardan önce yazıldı; içerik insan incelemesi ister."}

    # 2. Tekrar
    ds = donemler(islemler, secim_ts, simdi_ts, k["donem_gun"])
    gec = [d for d in ds if d["n"] >= k["min_islem"]]
    pozitif = [d for d in gec if d["pnl"] > 0]
    sonra_poz = [d for d in pozitif if d["sonra"]]
    tamam = len(pozitif) >= k["min_donem"] and len(sonra_poz) >= 1
    rapor["2_tekrar"] = {
        "gecti": True if tamam else None,     # sağlanana dek "bekliyor"; yeni dönemler gelebilir
        "gecerli_donem": len(gec), "pozitif_donem": len(pozitif), "secim_sonrasi_pozitif": len(sonra_poz),
        "donemler": [{"bas": d["bas"], "n": d["n"], "usdt": round(d["pnl"], 4), "sonra": d["sonra"]} for d in ds]}

    # 3. İstatistik (seçim sonrası işlemler)
    sonra = [t["r"] for t in islemler if t["cikis_ts"] >= secim_ts and t["cikis_ts"] <= simdi_ts]
    if len(sonra) >= k["min_islem"]:
        m, sd, sk, ku = ozet_getiri(sonra)
        sr = sharpe(m, sd)
        d = dsr(sr, len(sonra), sk, ku, deneme_sayisi, sr_var)
        esik = yuzdelik(kontrol_ortalamalar, k["kontrol_yuzde"]) if len(kontrol_ortalamalar) >= k["min_kontrol"] \
            else math.nan
        kontrol_ok = None if math.isnan(esik) else m > esik
        gecti = False if d <= k["dsr_esik"] else kontrol_ok
        rapor["3_istatistik"] = {"gecti": gecti, "n": len(sonra), "ort_yuzde": m * 100, "sr": sr, "dsr": d,
                                 "sr0": beklenen_max_sr(deneme_sayisi, sr_var),
                                 "kontrol_esik_yuzde": esik * 100 if not math.isnan(esik) else None,
                                 "kontrol_p": kontrol_p(m, kontrol_ortalamalar) if kontrol_ortalamalar else None}
    else:
        rapor["3_istatistik"] = {"gecti": None, "n": len(sonra)}

    # 4. Rejim
    rj = {}
    for d in ds:
        r = btc_rejimi(btc_saatlik, d["bas"], d["son"], k["btc_yatay_yuzde"])
        if r:
            rj.setdefault(r, []).append(d["pnl"])
    yuk_ok = any(p >= 0 for p in rj.get("yukselen", []))
    dus_ok = any(p >= 0 for p in rj.get("dusen", []) + rj.get("yatay", []))
    goruldu = "yukselen" in rj and ("dusen" in rj or "yatay" in rj)
    rapor["4_rejim"] = {"gecti": (yuk_ok and dus_ok) if goruldu else None,
                        "rejim_usdt": {a: [round(x, 4) for x in v] for a, v in rj.items()}}

    # 5. Uygulanabilirlik
    toplam = sum(t["pnl"] for t in islemler)
    par, olay = {}, {}
    for t in islemler:
        par[t["parite"]] = par.get(t["parite"], 0.0) + t["pnl"]
        h = t["giris_ts"] // 3_600_000          # olay = aynı saatte açılan işlemler
        olay[h] = olay.get(h, 0.0) + t["pnl"]
    if toplam > 0:
        p_pay = max(max(par.values()), 0.0) / toplam
        o_pay = max(max(olay.values()), 0.0) / toplam
        g5 = p_pay <= k["yogunluk_esik"] and o_pay <= k["yogunluk_esik"] and aday.get("dolum", "B2") in ("B2", "B3")
    else:
        p_pay = o_pay = None
        g5 = False if islemler else None
    rapor["5_uygulanabilirlik"] = {"gecti": g5, "toplam_usdt": round(toplam, 4), "en_buyuk_parite_payi": p_pay,
                                   "en_buyuk_olay_payi": o_pay, "dolum": aday.get("dolum", "B2")}

    maddeler = [rapor[a]["gecti"] for a in ("1_dayanak", "2_tekrar", "3_istatistik", "4_rejim", "5_uygulanabilirlik")]
    rapor["kabul"] = all(x is True for x in maddeler)
    rapor["durum"] = "KABUL" if rapor["kabul"] else ("RED" if any(x is False for x in maddeler) else "BEKLIYOR")
    return rapor
