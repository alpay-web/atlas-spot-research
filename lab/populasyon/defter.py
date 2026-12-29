"""Gölge defterler: varyant başına en çok 3 yuva (açık/bekleyen pozisyon), 50 USDT, B2 temkinli dolum,
komisyon %0,1/yön. Gerçek emir yok; yalnız sayı.

Anlam lab/broker.py BookB2 ile aynıdır:
- Karar t anında; emir sonraki görüntülerde, karar anındaki (bid, ask) değişince ya da 180 sn dolunca dolar.
- Alış max(ask, close), satış min(bid, close) (close yoksa ask/bid). bid ve ask geçerli (>0) değilse beklenir.
- Aynı paritede çıkıştan sonra 15 dk bekleme (burada SANİYE çözünürlüğünde), aynı paritede tek yuva.
- Veri boşluğunda (>60 sn) bekleyen alışlar iptal.

DefterNP: numpy yapılandırılmış diziler (V × 3 yuva). DefterSaf: saf Python başvuru uygulaması; aynı girdiye
aynı işlemleri üretir (fark testi test_motor.py'de). Birikimler faz başına (0 keşif, 1 doğrulama, 2 sonrası)
ve ayrıca "nesil" katmanında (3) tutulur. Davranış izi: (parite, giriş ts, çıkış ts) dizisinin 64 bit özeti.
"""
from __future__ import annotations

import math

UCRET = 0.001
TUTAR = 50.0
YUVA = 3
BEKLEME_S = 900
B2_MAX_MS = 180_000
BOSLUK_MS = 60_000
BOS, BEKLE_AL, ACIK, BEKLE_SAT = 0, 1, 2, 3
NEDENLER = ("", "felaket", "hedef", "ilerleme_yok", "zaman", "sinyal_bozuldu", "btc_sok", "basabas", "iz_suren")
KATMAN = 4            # 0 keşif, 1 doğrulama, 2 sonrası, 3 nesil (her nesil başında sıfırlanır)
NESIL = 3
CD_YOK = -10 ** 9
M64 = (1 << 64) - 1
IZ0 = 0x243F6A8885A308D3
ACC_ALAN = ("n", "kazanan", "s1", "s2", "s3", "s4", "pnl", "iz")


def karistir(z):
    """splitmix64 (saf Python)."""
    z = (z + 0x9E3779B97F4A7C15) & M64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & M64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & M64
    return z ^ (z >> 31)


def iz_guncelle(h, parite, giris_ts, cikis_ts):
    h = karistir(h ^ parite)
    h = karistir(h ^ (giris_ts & M64))
    return karistir(h ^ (cikis_ts & M64))


def _gecerli(x):
    return x > 0          # nan -> False


# ====================================================================== saf Python
class DefterSaf:
    """Başvuru uygulaması (küçük popülasyon, numpy yoksa)."""

    def __init__(self, V, P):
        self.V, self.P = V, P
        # yuva: [durum, faz, neden, parite, sinyal_ts, giris_ts, gor_bid, gor_ask, giris_px, adet, tepe, dip]
        self.y = [[[BOS, 0, 0, -1, 0, 0, math.nan, math.nan, 0.0, 0.0, 0.0, 0.0] for _ in range(YUVA)]
                  for _ in range(V)]
        self.acc = [[[0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, IZ0] for _ in range(V)] for _ in range(KATMAN)]
        self.cd = {}
        self.saatlik = [0.0] * V
        self.t0_s = None

    def doldur(self, ts, an, faz):
        islemler = []
        for j in range(YUVA):
            for v in range(self.V):
                s = self.y[v][j]
                if s[0] not in (BEKLE_AL, BEKLE_SAT):
                    continue
                p = s[3]
                b, a, c = an.bid[p], an.ask[p], an.close[p]
                if not (_gecerli(b) and _gecerli(a)) or not s[4] < ts:
                    continue
                yeni = (b != s[6]) or (a != s[7])
                if not yeni and ts - s[4] < B2_MAX_MS:
                    continue
                fb = min(b, c) if _gecerli(c) else b
                fa = max(a, c) if _gecerli(c) else a
                if s[0] == BEKLE_AL:
                    s[0], s[1], s[5], s[8] = ACIK, faz, ts, fa
                    s[9] = TUTAR / fa * (1 - UCRET)
                    s[10] = s[11] = fb
                else:
                    gelir = s[9] * fb * (1 - UCRET)
                    r = gelir / TUTAR - 1
                    for k in (s[1], NESIL):
                        self._ekle(k, v, r, gelir - TUTAR, p, s[5], ts)
                    self.saatlik[v] += r
                    self.cd[(v, p)] = ts // 1000 - self.t0_s
                    islemler.append((v, p, s[2], s[1], s[5], ts, s[8], fb, r))
                    s[0], s[3] = BOS, -1
        return islemler

    def _ekle(self, k, v, r, pnl, p, gts, cts):
        a = self.acc[k][v]
        r2 = r * r
        a[0] += 1
        a[1] += r > 0
        a[2] += r
        a[3] += r2
        a[4] += r2 * r
        a[5] += r2 * r2
        a[6] += pnl
        a[7] = iz_guncelle(a[7], p, gts, cts)

    def tepe_guncelle(self, an):
        for v in range(self.V):
            for s in self.y[v]:
                if s[0] >= ACIK:
                    b = an.bid[s[3]]
                    if _gecerli(b):
                        s[10] = max(s[10], b)
                        s[11] = min(s[11], b)

    def alislari_iptal(self):
        n = 0
        for yv in self.y:
            for s in yv:
                if s[0] == BEKLE_AL:
                    s[0], s[3] = BOS, -1
                    n += 1
        return n

    def satir_sifirla(self, v, katmanlar=range(KATMAN)):
        for s in self.y[v]:
            s[:] = [BOS, 0, 0, -1, 0, 0, math.nan, math.nan, 0.0, 0.0, 0.0, 0.0]
        for k in katmanlar:
            self.acc[k][v] = [0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, IZ0]
        for key in [k for k in self.cd if k[0] == v]:
            del self.cd[key]
        self.saatlik[v] = 0.0

    def katman_sifirla(self, k):
        self.acc[k] = [[0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, IZ0] for _ in range(self.V)]

    def birikim(self, k):
        """{alan: liste} (V uzunluk)."""
        return {ad: [a[i] for a in self.acc[k]] for i, ad in enumerate(ACC_ALAN)}

    def saatlik_al_sifirla(self):
        x = self.saatlik
        self.saatlik = [0.0] * self.V
        return x

    def durum(self):
        return {"y": self.y, "acc": self.acc, "cd": [[k[0], k[1], v] for k, v in self.cd.items()],
                "saatlik": self.saatlik, "t0_s": self.t0_s}

    def yukle(self, st):
        self.y, self.acc, self.saatlik, self.t0_s = st["y"], st["acc"], st["saatlik"], st["t0_s"]
        self.cd = {(a, b): c for a, b, c in st["cd"]}


# ====================================================================== numpy
try:
    import numpy as np
except ImportError:  # pragma: no cover - numpy yoksa yalnız DefterSaf
    np = None

if np is not None:
    YUVA_DT = np.dtype([("durum", "i1"), ("faz", "i1"), ("neden", "i1"), ("parite", "i2"), ("sinyal_ts", "i8"),
                        ("giris_ts", "i8"), ("gor_bid", "f8"), ("gor_ask", "f8"), ("giris_px", "f8"),
                        ("adet", "f8"), ("tepe", "f8"), ("dip", "f8")])
    ACC_DT = np.dtype([("n", "i4"), ("kazanan", "i4"), ("s1", "f8"), ("s2", "f8"), ("s3", "f8"), ("s4", "f8"),
                       ("pnl", "f8"), ("iz", "u8")])
    ISLEM_DT = np.dtype([("uye", "u8"), ("v", "i4"), ("parite", "i2"), ("neden", "i1"), ("faz", "i1"),
                         ("giris_ts", "i8"), ("cikis_ts", "i8"), ("giris_px", "f8"), ("cikis_px", "f8"),
                         ("r", "f8")])
    _U = np.uint64

    def karistir_np(z):
        z = z + _U(0x9E3779B97F4A7C15)
        z = (z ^ (z >> _U(30))) * _U(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> _U(27))) * _U(0x94D049BB133111EB)
        return z ^ (z >> _U(31))

    def iz_guncelle_np(h, parite, giris_ts, cikis_ts):
        h = karistir_np(h ^ parite.astype(np.uint64))
        h = karistir_np(h ^ giris_ts.astype(np.uint64))
        return karistir_np(h ^ cikis_ts.astype(np.uint64))


class DefterNP:
    """Bellek: yuva 3×67 B + birikim 4×56 B + bekleme P×4 B + saatlik 8 B ≈ 0,8 KB/varyant (P=93)."""

    def __init__(self, V, P):
        self.V, self.P = V, P
        self.y = np.zeros((V, YUVA), YUVA_DT)
        self.y["parite"] = -1
        self.y["gor_bid"] = np.nan
        self.y["gor_ask"] = np.nan
        self.acc = np.zeros((KATMAN, V), ACC_DT)
        self.acc["iz"] = IZ0
        self.cd = np.full((V, P), CD_YOK, np.int32)
        self.saatlik = np.zeros(V, np.float64)
        self.t0_s = None

    @staticmethod
    def bellek_tahmini(V, P):
        return V * (YUVA * YUVA_DT.itemsize + KATMAN * ACC_DT.itemsize + P * 4 + 8)

    def doldur(self, ts, an, faz):
        y = self.y
        D, Pa, ST = y["durum"], y["parite"], y["sinyal_ts"]
        parcalar = []
        for j in range(YUVA):
            idx = np.flatnonzero(D[:, j] & 1)
            if not idx.size:
                continue
            p = Pa[idx, j]
            b, a, c = an.bid[p], an.ask[p], an.close[p]
            st = ST[idx, j]
            yeni = (b != y["gor_bid"][idx, j]) | (a != y["gor_ask"][idx, j])
            ok = (b > 0) & (a > 0) & (st < ts) & (yeni | (ts - st >= B2_MAX_MS))
            cv = c > 0
            fb = np.where(cv, np.minimum(b, c), b)
            fa = np.where(cv, np.maximum(a, c), a)
            d = D[idx, j]
            m = ok & (d == BEKLE_AL)
            if m.any():
                v = idx[m]
                D[v, j] = ACIK
                y["faz"][v, j] = faz
                y["giris_ts"][v, j] = ts
                y["giris_px"][v, j] = fa[m]
                y["adet"][v, j] = TUTAR / fa[m] * (1 - UCRET)
                y["tepe"][v, j] = fb[m]
                y["dip"][v, j] = fb[m]
            m = ok & (d == BEKLE_SAT)
            if m.any():
                v = idx[m]
                pp = p[m]
                gelir = y["adet"][v, j] * fb[m] * (1 - UCRET)
                r = gelir / TUTAR - 1
                fz = y["faz"][v, j].astype(np.intp)
                gts = y["giris_ts"][v, j]
                for k in (fz, np.full(v.size, NESIL, np.intp)):
                    self._ekle(k, v, r, gelir - TUTAR, pp, gts, ts)
                self.saatlik[v] += r
                self.cd[v, pp] = ts // 1000 - self.t0_s
                t = np.empty(v.size, ISLEM_DT)
                t["v"], t["parite"], t["neden"], t["faz"] = v, pp, y["neden"][v, j], fz
                t["giris_ts"], t["cikis_ts"], t["giris_px"], t["cikis_px"], t["r"] = (
                    gts, ts, y["giris_px"][v, j], fb[m], r)
                parcalar.append(t)
                D[v, j] = BOS
                Pa[v, j] = -1
        if parcalar:
            return np.concatenate(parcalar)
        return np.empty(0, ISLEM_DT)

    def _ekle(self, k, v, r, pnl, p, gts, cts):
        a = self.acc
        r2 = r * r
        a["n"][k, v] += 1
        a["kazanan"][k, v] += (r > 0)
        a["s1"][k, v] += r
        a["s2"][k, v] += r2
        a["s3"][k, v] += r2 * r
        a["s4"][k, v] += r2 * r2
        a["pnl"][k, v] += pnl
        a["iz"][k, v] = iz_guncelle_np(a["iz"][k, v], p, gts, np.full(v.size, cts, np.int64))

    def tepe_guncelle(self, an):
        y = self.y
        v, j = np.nonzero(y["durum"] >= ACIK)
        if not v.size:
            return
        b = an.bid[y["parite"][v, j]]
        ok = b > 0
        v, j, b = v[ok], j[ok], b[ok]
        y["tepe"][v, j] = np.maximum(y["tepe"][v, j], b)
        y["dip"][v, j] = np.minimum(y["dip"][v, j], b)

    def alislari_iptal(self):
        m = self.y["durum"] == BEKLE_AL
        n = int(m.sum())
        self.y["durum"][m] = BOS
        self.y["parite"][m] = -1
        return n

    def satir_sifirla(self, v, katmanlar=range(KATMAN)):
        """v: indeks dizisi. Budanan üyenin açık pozisyonları kayda geçmeden silinir (gölge defter)."""
        self.y[v] = np.zeros((), YUVA_DT)
        self.y["parite"][v] = -1
        self.y["gor_bid"][v] = np.nan
        self.y["gor_ask"][v] = np.nan
        for k in katmanlar:
            self.acc[k, v] = np.zeros((), ACC_DT)
            self.acc["iz"][k, v] = IZ0
        self.cd[v] = CD_YOK
        self.saatlik[v] = 0.0

    def katman_sifirla(self, k):
        self.acc[k] = np.zeros((), ACC_DT)
        self.acc["iz"][k] = IZ0

    def birikim(self, k):
        return {ad: self.acc[ad][k] for ad in ACC_ALAN}

    def saatlik_al_sifirla(self):
        x = self.saatlik.copy()
        self.saatlik[:] = 0.0
        return x

    def kaydet_npz(self, f):
        np.savez(f, y=self.y, acc=self.acc, cd=self.cd, saatlik=self.saatlik,
                 t0_s=np.array([self.t0_s if self.t0_s is not None else CD_YOK]))

    def yukle_npz(self, f):
        z = np.load(f)
        self.y, self.acc, self.cd, self.saatlik = z["y"], z["acc"], z["cd"], z["saatlik"]
        t0 = int(z["t0_s"][0])
        self.t0_s = None if t0 == CD_YOK else t0
