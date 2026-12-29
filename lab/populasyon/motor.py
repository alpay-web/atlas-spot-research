"""Popülasyon motoru: aynı canlı TradingView görüntüsünde n üyeyi gölge defterlerde paralel, ileriye doğru çalıştırır.

Her görüntüde sıra (lab/run.py ile aynı): bekleyen emirleri doldur (B2) -> tepe/dip güncelle -> açık pozisyonların
çıkış kararı -> boş yuvası olan üyelerin giriş kararı. Hepsi toplu (numpy) ya da saf Python başvuru yoluyla.

Zaman çizelgesi (önceden ilan, Populasyon.kural): keşif (uyarlanabilir arama, nesiller) -> dondurma (aday seçimi
YALNIZ keşif birikimiyle) -> doğrulama (aday ve popülasyon dondurulmuş; kabul YALNIZ seçim sonrası veriyle).
Kural 2: geçmiş veriyle hiçbir şey ayarlanmaz; motor yalnız canlı görüntü akışını işler.
Gerçek emir yok, ağ isteği yok.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time

from lab.populasyon import arama, istatistik as ist
from lab.populasyon.defter import (ACIK, BEKLE_AL, BEKLE_SAT, BEKLEME_S, BOS, BOSLUK_MS, CD_YOK, M64, NESIL, YUVA,
                                   DefterSaf, karistir, np)
from lab.populasyon.uzay import CIKIS_ALANLARI, F, OZ, OZELLIKLER

if np is not None:
    from lab.populasyon.defter import ISLEM_DT, DefterNP, karistir_np

BTC = "BINANCE:BTCUSDT"
SAAT_MS = 3_600_000
NAN = math.nan
_C1 = 0x100000001B3


# ------------------------------------------------------------------ özellikler
class Anlik:
    __slots__ = ("ts", "bid", "ask", "close", "X", "Z", "btc_deg5", "btc_close", "saat")


def _f(s, k):
    x = s.get(k)
    return float(x) if isinstance(x, (int, float)) and x is not None else NAN


def _sira(xs):
    """Kesitsel yüzdelik sıra [0,1] (1 = en yüksek); eşitlerde ortalama; nan -> nan."""
    idx = [i for i, x in enumerate(xs) if x == x]
    out = [NAN] * len(xs)
    m = len(idx)
    if m < 2:
        return out
    srt = sorted(idx, key=lambda i: xs[i])
    i = 0
    while i < m:
        j = i
        while j + 1 < m and xs[srt[j + 1]] == xs[srt[i]]:
            j += 1
        r = (i + j) / 2 / (m - 1)
        for k in range(i, j + 1):
            out[srt[k]] = r
        i = j + 1
    return out


def anlik_olustur(ts, snaps, pariteler):
    """TradingView görüntüsü {sembol: {alan: değer}} -> özellik tablosu (saf Python, iki motorda ortak)."""
    P = len(pariteler)
    an = Anlik()
    an.ts = ts
    an.saat = (ts // SAAT_MS) % 24
    an.bid, an.ask, an.close = [NAN] * P, [NAN] * P, [NAN] * P
    X = [[NAN] * F for _ in range(P)]
    for i, sym in enumerate(pariteler):
        s = snaps.get(sym)
        if not s:
            continue
        c, b, a = _f(s, "close"), _f(s, "bid"), _f(s, "ask")
        an.bid[i] = b if b > 0 else NAN
        an.ask[i] = a if a > 0 else NAN
        an.close[i] = c if c > 0 else NAN
        x = X[i]
        x[OZ["rsi15"]], x[OZ["rsi60"]], x[OZ["rsi240"]] = _f(s, "RSI|15"), _f(s, "RSI|60"), _f(s, "RSI|240")
        x[OZ["adx15"]], x[OZ["adx60"]] = _f(s, "ADX|15"), _f(s, "ADX|60")
        x[OZ["deg5"]], x[OZ["deg15"]], x[OZ["deg60"]] = _f(s, "change|5"), _f(s, "change|15"), _f(s, "change|60")
        x[OZ["deg1g"]], x[OZ["perf_h"]] = _f(s, "change"), _f(s, "Perf.W")
        if c > 0:
            x[OZ["ema15_bp"]] = (_f(s, "EMA9|15") - _f(s, "EMA21|15")) / c * 1e4
            x[OZ["ema60_bp"]] = (_f(s, "EMA9|60") - _f(s, "EMA21|60")) / c * 1e4
            x[OZ["ema21_60_uzak_bp"]] = (c - _f(s, "EMA21|60")) / c * 1e4
            u, lo = _f(s, "BB.upper|15"), _f(s, "BB.lower|15")
            if u > lo:
                x[OZ["bb_b"]] = (c - lo) / (u - lo)
        o60 = _f(s, "open|60")
        if o60 > 0:
            x[OZ["mum60_bp"]] = (_f(s, "close|60") - o60) / o60 * 1e4
        if b > 0 and a > 0:
            x[OZ["spread_bp"]] = (a - b) / ((a + b) / 2) * 1e4
    for kay, hed in (("deg15", "sira15"), ("deg60", "sira60")):
        r = _sira([x[OZ[kay]] for x in X])
        for i in range(P):
            X[i][OZ[hed]] = r[i]
    Z = [[0.0] * F for _ in range(P)]
    for f in range(F):
        xs = [X[i][f] for i in range(P) if X[i][f] == X[i][f] and abs(X[i][f]) != math.inf]
        if len(xs) < 2:
            continue
        m = sum(xs) / len(xs)
        sd = math.sqrt(sum((v - m) ** 2 for v in xs) / len(xs))
        if sd > 0:
            for i in range(P):
                v = X[i][f]
                if v == v and abs(v) != math.inf:
                    Z[i][f] = (v - m) / sd
    an.X, an.Z = X, Z
    btc = snaps.get(BTC) or {}
    an.btc_deg5 = _f(btc, "change|5")
    an.btc_close = _f(btc, "close")
    return an


def rastgele_u(tohum, ts, v, p):
    """Durumsuz tekdüze sayı: (tohum, ts, satır, parite) -> [0,1). Yeniden başlatmada aynı akış."""
    return (karistir(((ts * _C1) ^ (v << 20) ^ p ^ tohum) & M64) >> 11) * 2.0 ** -53


class _AnNP:
    def __init__(self, an):
        self.ts = an.ts
        self.bid = np.array(an.bid)
        self.ask = np.array(an.ask)
        self.close = np.array(an.close)
        self.X = np.array(an.X).reshape(len(an.bid), F)
        self.Z = np.array(an.Z).reshape(len(an.bid), F)


# ------------------------------------------------------------------ motor
class Motor:
    def __init__(self, pop, pariteler, arka=None, cikti=None, ram_butce_mb=4096, disk_butce_mb=2048,
                 islem_bellekte=True):
        self.pop = pop
        self.pariteler = list(pariteler)
        self.P = len(self.pariteler)
        self.V = pop.n
        self.arka = arka or ("np" if np is not None else "saf")
        if self.arka == "np" and np is None:
            raise RuntimeError("numpy yok; arka='saf' kullanın")
        self.btc_idx = self.pariteler.index(BTC) if BTC in self.pariteler else -1
        self.tohum_r = (pop.tohum * 0x9E3779B1) & M64
        self.kural = pop.kural
        self.cikti = cikti
        self.ram_butce = ram_butce_mb * 2 ** 20
        self.disk_butce = disk_butce_mb * 2 ** 20
        if self.bellek_tahmini() > self.ram_butce:
            raise ValueError(f"RAM bütçesi aşılıyor: {self.bellek_tahmini() / 2**20:.0f} MB > {ram_butce_mb} MB")
        self.defter = DefterNP(self.V, self.P) if self.arka == "np" else DefterSaf(self.V, self.P)
        if self.arka == "np":
            self._gorunumler()
        self.t0 = self.son_ts = self.saat = self.nesil_bas = self.secim_ts = None
        self.faz = 0
        self.nesil_no = 0
        self.kume_toplam = 0          # Σ nesil başına ayrı davranış kümesi (etkin deneme)
        self.adaylar = None
        self.btc_saatlik = []
        self.bosluklar = []
        self.islem_bellekte = islem_bellekte
        self.islemler = []            # bellekteki işlem kaydı (dict'ler); diskte islemler_*.bin
        self.disk_doldu = False
        self.sureler = []
        self.nesil_gecmisi = []
        if cikti:
            os.makedirs(cikti, exist_ok=True)

    # ---------------------------------------------------- yardımcılar
    def bellek_tahmini(self):
        V, P = self.V, self.P
        sutun = V * (3 * F * 8 + (len(CIKIS_ALANLARI) + 3 + 2) * 8 + 3 + 8 + 8 + 2 * max(self.pop.Dmax, 1))
        if self.arka == "np":
            return DefterNP.bellek_tahmini(V, P) + sutun + 6 * V * P   # E, C, sıra geçicileri
        return 2000 * V + 300 * V * YUVA + sutun * 4

    def _gorunumler(self):
        pop, V = self.pop, self.V
        self.lo = np.frombuffer(pop.lo, np.float64).reshape(V, F)
        self.hi = np.frombuffer(pop.hi, np.float64).reshape(V, F)
        self.w = np.frombuffer(pop.w, np.float64).reshape(V, F)
        self.esik = np.frombuffer(pop.esik, np.float64)
        self.olas = np.frombuffer(pop.olas, np.float64)
        self.c = {k: np.frombuffer(pop.cik[k], np.float64) for k in CIKIS_ALANLARI}
        self.vt = {k: np.frombuffer(pop.vet[k], np.float64) for k in pop.vet}

    def faz_hesapla(self, ts):
        k = self.kural
        if ts < self.t0 + k["kesif_saat"] * SAAT_MS:
            return 0
        if ts < self.t0 + (k["kesif_saat"] + k["dogrulama_saat"]) * SAAT_MS:
            return 1
        return 2

    # ---------------------------------------------------- ana adım
    def adim(self, ts, snaps):
        """Bir canlı görüntü. Döner: bu adımda kapanan işlemler (dict listesi)."""
        t_bas = time.perf_counter()
        if self.t0 is None:
            self.t0 = self.nesil_bas = ts
            self.defter.t0_s = ts // 1000
        if self.son_ts is not None and ts - self.son_ts > BOSLUK_MS:
            n = self.defter.alislari_iptal()
            self.bosluklar.append({"bas": self.son_ts, "son": ts, "iptal_alis": n})
        yeni = self.faz_hesapla(ts)
        if self.faz == 0:
            if yeni >= 1:
                self.nesil_bitir(ts, arama_yap=False)
                self.dondur(ts)
            elif ts - self.nesil_bas >= self.kural["nesil_saat"] * SAAT_MS:
                self.nesil_bitir(ts, arama_yap=True)
        self.faz = yeni
        saat = ts // SAAT_MS
        if self.saat is not None and saat != self.saat:
            self.saat_kapat()
        if saat != self.saat:
            self.saat = saat
            self._btc_kayit = True
        an = anlik_olustur(ts, snaps, self.pariteler)
        if getattr(self, "_btc_kayit", False) and an.btc_close == an.btc_close:
            self.btc_saatlik.append((ts, an.btc_close))
            self._btc_kayit = False
        if self.arka == "np":
            a = _AnNP(an)
            ham = self.defter.doldur(ts, a, self.faz)
            if ham.size:
                ham["uye"] = np.frombuffer(self.pop.uye, np.uint64)[ham["v"]]
            self.defter.tepe_guncelle(a)
            self._cikis_np(ts, a, an)
            self._giris_np(ts, a, an)
            kapanan = self._islem_kaydet_np(ham)
        else:
            ham = self.defter.doldur(ts, an, self.faz)
            self.defter.tepe_guncelle(an)
            self._cikis_saf(ts, an)
            self._giris_saf(ts, an)
            kapanan = [dict(zip(("v", "parite", "neden", "faz", "giris_ts", "cikis_ts", "giris_px", "cikis_px", "r"),
                                t, strict=True)) for t in ham]
            for t in kapanan:
                t["uye"] = self.pop.uye[t["v"]]
                t["pnl"] = (1 + t["r"]) * 50.0 - 50.0
            if self.islem_bellekte:
                self.islemler.extend(kapanan)
        self.son_ts = ts
        self.sureler.append(time.perf_counter() - t_bas)
        if len(self.sureler) > 1000:
            self.sureler = self.sureler[-500:]
        return kapanan

    def _islem_kaydet_np(self, ham):
        if not ham.size:
            return []
        if self.cikti and not self.disk_doldu:
            if self._disk_kullanimi() > self.disk_butce:
                self.disk_doldu = True
            else:
                gun = time.strftime("%Y%m%d", time.gmtime(int(ham["cikis_ts"][0]) / 1000))
                with open(os.path.join(self.cikti, f"islemler_{gun}.bin"), "ab") as f:
                    f.write(ham.tobytes())
        if not self.islem_bellekte:
            return ham
        out = [{"v": int(t["v"]), "uye": int(t["uye"]), "parite": int(t["parite"]), "neden": int(t["neden"]),
                "faz": int(t["faz"]), "giris_ts": int(t["giris_ts"]), "cikis_ts": int(t["cikis_ts"]),
                "giris_px": float(t["giris_px"]), "cikis_px": float(t["cikis_px"]), "r": float(t["r"]),
                "pnl": (1 + float(t["r"])) * 50.0 - 50.0} for t in ham]
        self.islemler.extend(out)
        return out

    def _disk_kullanimi(self):
        if not self.cikti:
            return 0
        now = time.time()
        if now - getattr(self, "_disk_t", 0) > 60:
            self._disk_b = sum(e.stat().st_size for e in os.scandir(self.cikti) if e.is_file())
            self._disk_t = now
        return self._disk_b

    # ---------------------------------------------------- numpy kararları
    def _cikis_np(self, ts, a, an):
        y = self.defter.y
        v, j = np.nonzero(y["durum"] == ACIK)
        if not v.size:
            return
        p = y["parite"][v, j].astype(np.intp)
        b = a.bid[p]
        ok = b > 0
        v, j, p, b = v[ok], j[ok], p[ok], b[ok]
        if not v.size:
            return
        c = a.close[p]
        C = self.c
        px = np.where((C["fiyat"][v] == 1) & (c > 0), np.minimum(b, c), b)
        gp = y["giris_px"][v, j]
        tp = y["tepe"][v, j]
        yas = ts - y["giris_ts"][v, j]
        g = (px / gp - 1) * 1e4
        tepe = (tp / gp - 1) * 1e4
        yas_s = yas / 1000
        yas_h = yas / 3.6e6
        sg = C["sinyal"][v]
        izb = C["iz_bp"][v]
        iz = np.maximum(C["iz_taban_bp"][v], izb - C["iz_daralma_bp_saat"][v] * yas_h)
        btcc = C["btc_cikis"][v]
        kos = [g <= -C["felaket_bp"][v],
               (C["hedef_bp"][v] > 0) & (g >= C["hedef_bp"][v]),
               (C["ilerleme_dk"][v] > 0) & (yas_s >= C["ilerleme_dk"][v] * 60) & (tepe < C["ilerleme_bp"][v]),
               yas_s >= C["zaman_dk"][v] * 60,
               ((sg == 1) & (a.X[p, OZ["ema15_bp"]] < 0)) | ((sg == 2) & (a.X[p, OZ["ema60_bp"]] < 0)),
               (btcc > 0) & (p != self.btc_idx) & (an.btc_deg5 < -btcc),
               (C["basabas_tetik_bp"][v] > 0) & (tepe >= C["basabas_tetik_bp"][v]) & (g <= C["basabas_taban_bp"][v]),
               (izb > 0) & (tepe > 0) & ((tp - px) / gp * 1e4 >= iz)]
        neden = np.select(kos, list(range(1, 9)), 0)
        m = neden > 0
        if m.any():
            v, j, p = v[m], j[m], p[m]
            y["durum"][v, j] = BEKLE_SAT
            y["neden"][v, j] = neden[m]
            y["sinyal_ts"][v, j] = ts
            y["gor_bid"][v, j] = a.bid[p]
            y["gor_ask"][v, j] = a.ask[p]

    def _giris_matrisi_np(self, a, satirlar=None):
        pop = self.pop
        E = np.zeros((self.V, self.P), bool)
        for ai, ail in enumerate(pop.aileler):
            b0, b1 = pop.bloklar[ai]
            if b0 == b1:
                continue
            m = np.ones((b1 - b0, self.P), bool)
            for f in ail.aktif:
                xf = a.X[:, f][None, :]
                m &= (xf >= self.lo[b0:b1, f, None]) & (xf <= self.hi[b0:b1, f, None])
            if ail.tip == 1:
                s = np.zeros((b1 - b0, self.P))
                for f in ail.aktif_w:
                    s = s + self.w[b0:b1, f, None] * a.Z[None, :, f]
                m &= s >= self.esik[b0:b1, None]
            elif ail.tip == 2:
                taban = np.uint64(((a.ts * _C1) ^ self.tohum_r) & M64)
                vv = (np.arange(b0, b1, dtype=np.uint64) << np.uint64(20))[:, None]
                key = taban ^ vv ^ np.arange(self.P, dtype=np.uint64)[None, :]
                u = (karistir_np(key) >> np.uint64(11)).astype(np.float64) * 2.0 ** -53
                m &= u < self.olas[b0:b1, None]
            E[b0:b1] = m
        return E

    def _giris_np(self, ts, a, an):
        y = self.defter.y
        bos = y["durum"] == BOS
        bosn = bos.sum(1)
        E = self._giris_matrisi_np(a)
        E &= (a.ask > 0)[None, :]
        rows = np.flatnonzero(E.any(1) & (bosn > 0))
        if not rows.size:
            return
        C = E[rows]
        smax = self.vt["spread_max_bp"][rows]
        sp = a.X[:, OZ["spread_bp"]]
        C &= ~(np.isfinite(smax)[:, None] & ~(sp[None, :] <= smax[:, None]))
        gv = (an.btc_deg5 < self.vt["btc_veto"][rows]) | ((self.vt["asya"][rows] == 1) & (an.saat < 6))
        C &= ~gv[:, None]
        Pr = y["parite"][rows]
        ri = np.repeat(np.arange(rows.size), YUVA)
        pp = Pr.ravel()
        mm = pp >= 0
        C[ri[mm], pp[mm]] = False
        ts_rel = ts // 1000 - self.defter.t0_s
        C &= (ts_rel - self.defter.cd[rows]) >= BEKLEME_S
        sira = np.cumsum(C, axis=1, dtype=np.int16)
        sec = C & (sira <= bosn[rows][:, None])
        r, pi = np.nonzero(sec)
        if not r.size:
            return
        k = sira[r, pi] - 1
        bos_yuva = np.argsort(~bos[rows], axis=1, kind="stable")
        js = bos_yuva[r, k]
        vv = rows[r]
        y["durum"][vv, js] = BEKLE_AL
        y["parite"][vv, js] = pi
        y["sinyal_ts"][vv, js] = ts
        y["gor_bid"][vv, js] = a.bid[pi]
        y["gor_ask"][vv, js] = a.ask[pi]

    # ---------------------------------------------------- saf Python kararları (başvuru)
    def _cikis_saf(self, ts, an):
        pop, C = self.pop, self.pop.cik
        for v in range(self.V):
            for s in self.defter.y[v]:
                if s[0] != ACIK:
                    continue
                p = s[3]
                b = an.bid[p]
                if not b > 0:
                    continue
                c = an.close[p]
                px = min(b, c) if (C["fiyat"][v] == 1 and c > 0) else b
                gp, tp = s[8], s[10]
                yas = ts - s[5]
                g = (px / gp - 1) * 1e4
                tepe = (tp / gp - 1) * 1e4
                yas_s, yas_h = yas / 1000, yas / 3.6e6
                sg = C["sinyal"][v]
                izb = C["iz_bp"][v]
                iz = max(C["iz_taban_bp"][v], izb - C["iz_daralma_bp_saat"][v] * yas_h)
                btcc = C["btc_cikis"][v]
                x = an.X[p]
                kos = (g <= -C["felaket_bp"][v],
                       C["hedef_bp"][v] > 0 and g >= C["hedef_bp"][v],
                       C["ilerleme_dk"][v] > 0 and yas_s >= C["ilerleme_dk"][v] * 60 and tepe < C["ilerleme_bp"][v],
                       yas_s >= C["zaman_dk"][v] * 60,
                       (sg == 1 and x[OZ["ema15_bp"]] < 0) or (sg == 2 and x[OZ["ema60_bp"]] < 0),
                       btcc > 0 and p != self.btc_idx and an.btc_deg5 < -btcc,
                       C["basabas_tetik_bp"][v] > 0 and tepe >= C["basabas_tetik_bp"][v]
                       and g <= C["basabas_taban_bp"][v],
                       izb > 0 and tepe > 0 and (tp - px) / gp * 1e4 >= iz)
                for i, k in enumerate(kos, 1):
                    if k:
                        s[0], s[2], s[4], s[6], s[7] = BEKLE_SAT, i, ts, an.bid[p], an.ask[p]
                        break
        _ = pop

    def _giris_mi_saf(self, v, p, an, ail):
        pop = self.pop
        x = an.X[p]
        t = v * F
        for f in ail.aktif:
            xf = x[f]
            if not (xf >= pop.lo[t + f] and xf <= pop.hi[t + f]):
                return False
        if ail.tip == 1:
            s = 0.0
            for f in ail.aktif_w:
                s = s + pop.w[t + f] * an.Z[p][f]
            return s >= pop.esik[v]
        if ail.tip == 2:
            return rastgele_u(self.tohum_r, an.ts, v, p) < pop.olas[v]
        return True

    def _giris_saf(self, ts, an):
        pop, d = self.pop, self.defter
        ts_rel = ts // 1000 - d.t0_s
        smax, btcv, asya = pop.vet["spread_max_bp"], pop.vet["btc_veto"], pop.vet["asya"]
        for v in range(self.V):
            yv = d.y[v]
            bos = [j for j in range(YUVA) if yv[j][0] == BOS]
            if not bos:
                continue
            tut = {s[3] for s in yv if s[0] != BOS}
            ail = pop.aileler[pop.aile[v]]
            if an.btc_deg5 < btcv[v] or (asya[v] == 1 and an.saat < 6):
                continue
            k = 0
            for p in range(self.P):
                if not an.ask[p] > 0 or not self._giris_mi_saf(v, p, an, ail):
                    continue
                if smax[v] != math.inf and not (an.X[p][OZ["spread_bp"]] <= smax[v]):
                    continue
                if p in tut or ts_rel - d.cd.get((v, p), CD_YOK) < BEKLEME_S:
                    continue
                s = yv[bos[k]]
                s[0], s[3], s[4], s[6], s[7] = BEKLE_AL, p, ts, an.bid[p], an.ask[p]
                k += 1
                if k == len(bos):
                    break

    # ---------------------------------------------------- birikimler
    def _acc(self, k):
        b = self.defter.birikim(k)
        if self.arka == "np":
            return {a: b[a].tolist() for a in b}
        return b

    def uye_istatistik(self, k, min_islem=1):
        """Katman k (0 keşif, 1 doğrulama, 3 nesil) için satır bazında (n, ort, sd, sr, psr, toplam_usdt, iz)."""
        b = self._acc(k)
        out = []
        for v in range(self.V):
            n = b["n"][v]
            if n < min_islem:
                out.append(None)
                continue
            m, sd, sk, ku = ist.momentler(n, b["s1"][v], b["s2"][v], b["s3"][v], b["s4"][v])
            sr = ist.sharpe(m, sd)
            out.append({"v": v, "n": n, "ort": m, "sd": sd, "carpik": sk, "basik": ku, "sr": sr,
                        "psr": ist.psr(sr, n, sk, ku), "usdt": b["pnl"][v], "iz": b["iz"][v]})
        return out

    def kume_temsilcileri(self, k, min_islem=1, kontrol=False):
        """Davranış kümesi başına tek temsilci (en küçük satır). kontrol=False: kontrol ailesi hariç."""
        st = self.uye_istatistik(k, min_islem)
        gor, out = set(), []
        for v, s in enumerate(st):
            if s is None or bool(self.pop.kontrol[v]) != kontrol:
                continue
            if s["iz"] in gor:
                continue
            gor.add(s["iz"])
            out.append(s)
        return out

    # ---------------------------------------------------- nesil, dondurma
    def nesil_bitir(self, ts, arama_yap=True):
        b = self._acc(NESIL)
        izler = {b["iz"][v] for v in range(self.V) if b["n"][v] > 0 and not self.pop.kontrol[v]}
        self.kume_toplam += len(izler)
        kayit = {"nesil": self.nesil_no, "bas": self.nesil_bas, "son": ts, "kume": len(izler),
                 "ziyaret": len(self.pop.ziyaret)}
        if arama_yap:
            kayit.update(arama.nesil_sec(self, ts))
        self.nesil_gecmisi.append(kayit)
        self.defter.katman_sifirla(NESIL)
        self.nesil_bas = ts
        self.nesil_no += 1

    def deneme_sayilari(self):
        onceki = self.kural["onceki_deneme"]
        b = self._acc(NESIL)
        simdiki = len({b["iz"][v] for v in range(self.V) if b["n"][v] > 0 and not self.pop.kontrol[v]}) \
            if self.faz == 0 else 0
        return {"resmi": onceki + len(self.pop.ziyaret), "etkin_kume": onceki + self.kume_toplam + simdiki,
                "ziyaret": len(self.pop.ziyaret)}

    def sr_varyansi(self, k=0):
        srs = [s["sr"] for s in self.kume_temsilcileri(k, self.kural["min_islem"])]
        if len(srs) < 2:
            return 0.0
        m = sum(srs) / len(srs)
        return sum((x - m) ** 2 for x in srs) / (len(srs) - 1)

    def dondur(self, ts):
        """Aday seçimi YALNIZ keşif birikimiyle (katman 0). Önceden ilan edilen kural: kontrol hariç, küme başına tek
        temsilci, n ≥ min_islem, ort > 0, PSR(0) sırası, ilk aday_sayisi. Basit aileler ayrıca en iyi 5'iyle eklenir."""
        k = self.kural
        reps = [s for s in self.kume_temsilcileri(0, k["min_islem"]) if s["ort"] > 0]
        reps.sort(key=lambda s: (-s["psr"], s["v"]))
        secilen = reps[:k["aday_sayisi"]]
        basit = [s for s in reps if self.pop.aileler[self.pop.aile[s["v"]]].basit and s not in secilen][:5]
        self.secim_ts = ts
        self.adaylar = []
        for s in secilen + basit:
            v = s["v"]
            ail = self.pop.aileler[self.pop.aile[v]]
            self.adaylar.append({"v": v, "uye": int(self.pop.uye[v]), "aile": ail.ad, "basit": ail.basit,
                                 "gerekce": ail.gerekce, "dolum": "B2", "parametreler": self.pop.parametreler(v),
                                 "kesif": {"n": s["n"], "ort_yuzde": s["ort"] * 100, "usdt": s["usdt"],
                                           "psr": s["psr"]}})
        govde = json.dumps({"kimlik": self.pop.kimlik, "secim_ts": ts, "adaylar": self.adaylar}, sort_keys=True,
                           default=str)
        self.adaylar_ozet = hashlib.sha256(govde.encode()).hexdigest()
        if self.cikti:
            with open(os.path.join(self.cikti, "adaylar.json"), "w") as f:
                json.dump({"kimlik": self.pop.kimlik, "secim_ts": ts, "sha256": self.adaylar_ozet,
                           "deneme": self.deneme_sayilari(), "adaylar": self.adaylar}, f, ensure_ascii=False,
                          indent=1, default=str)

    # ---------------------------------------------------- raporlar
    def islemler_uye(self, uye):
        if self.islem_bellekte:
            return [t for t in self.islemler if t["uye"] == uye]
        out = []
        if self.cikti and np is not None:
            for e in sorted(os.scandir(self.cikti), key=lambda e: e.name):
                if e.name.startswith("islemler_") and e.name.endswith(".bin"):
                    z = np.fromfile(e.path, ISLEM_DT)
                    for t in z[z["uye"] == np.uint64(uye)]:
                        out.append({"giris_ts": int(t["giris_ts"]), "cikis_ts": int(t["cikis_ts"]),
                                    "r": float(t["r"]), "pnl": (1 + float(t["r"])) * 50 - 50,
                                    "parite": int(t["parite"])})
        return out

    def kabul_ozeti(self, simdi_ts=None):
        """Her aday için kabul_raporu; basit ve karmaşık aileler ayrı listelenir."""
        if not self.adaylar:
            return {"durum": "aday yok (keşif sürüyor)"}
        simdi = simdi_ts or self.son_ts
        kontrol = [s["ort"] for s in self.uye_istatistik(1, self.kural["min_islem"])
                   if s is not None and self.pop.kontrol[s["v"]]]
        den = self.deneme_sayilari()
        srv = self.sr_varyansi(0)
        kural = {"donem_gun": self.kural["donem_gun"], "min_islem": self.kural["min_islem"],
                 "dsr_esik": self.kural["dsr_esik"], "kontrol_yuzde": self.kural["kontrol_yuzde"],
                 "btc_yatay_yuzde": self.kural["btc_yatay_yuzde"]}
        out = {"basit": [], "karmasik": [], "deneme": den, "sr_var": srv, "kontrol_uye": len(kontrol)}
        for a in self.adaylar:
            r = ist.kabul_raporu(a, self.islemler_uye(a["uye"]), self.secim_ts, simdi, self.btc_saatlik, kontrol,
                                 den["resmi"], srv, kural)
            r["uye"], r["aile"] = f"{a['uye']:016x}", a["aile"]
            r["etkin_dsr"] = None
            if r["3_istatistik"].get("n", 0) >= self.kural["min_islem"] and "sr" in r["3_istatistik"]:
                s3 = r["3_istatistik"]
                r["etkin_dsr"] = ist.psr(s3["sr"], s3["n"], 0.0, 3.0, ist.beklenen_max_sr(den["etkin_kume"], srv))
            (out["basit"] if a["basit"] else out["karmasik"]).append(r)
        return out

    def ozet(self, en_iyi=20):
        """Saatlik özet: USDT ve % ile (kural 5)."""
        k = self.kural
        den = self.deneme_sayilari()
        srv = self.sr_varyansi(0)
        reps = self.kume_temsilcileri(0, k["min_islem"])
        kont = [s for s in self.uye_istatistik(0, k["min_islem"]) if s is not None and self.pop.kontrol[s["v"]]]
        pler = [ist.tek_yonlu_p(s["sr"], s["n"], s["carpik"], s["basik"]) for s in reps]
        red = ist.bh(pler, k["q"])
        red_by = ist.bh(pler, k["q"], bagimli=True)
        reps_s = sorted(reps, key=lambda s: (-s["psr"], s["v"]))

        def bicim(s):
            return {"uye": f"{self.pop.uye[s['v']]:016x}", "aile": self.pop.aileler[self.pop.aile[s["v"]]].ad,
                    "n": s["n"], "ort_yuzde": round(s["ort"] * 100, 4), "toplam_usdt": round(s["usdt"], 4),
                    "sr": round(s["sr"], 4), "psr": round(s["psr"], 4),
                    "dsr_resmi": round(ist.dsr(s["sr"], s["n"], s["carpik"], s["basik"], den["resmi"], srv), 4),
                    "dsr_etkin": round(ist.dsr(s["sr"], s["n"], s["carpik"], s["basik"], den["etkin_kume"], srv), 4),
                    "kontrol_p": round(ist.kontrol_p(s["ort"], [c["ort"] for c in kont]), 4) if kont else None,
                    "parametreler": self.pop.parametreler(s["v"])}
        basit = [s for s in reps_s if self.pop.aileler[self.pop.aile[s["v"]]].basit]
        sure = sorted(self.sureler) if self.sureler else [0.0]
        o = {"kimlik": self.pop.kimlik, "ts": self.son_ts, "faz": ["kesif", "dogrulama", "sonrasi"][self.faz],
             "nesil": self.nesil_no, "uye": self.V, "parite": self.P, "arka": self.arka,
             "uzay_buyuklugu": self.pop.uzay_buyuklugu(), "deneme": den, "sr_var": srv,
             "kume_sayisi_kesif": len(reps), "bh_kesif": sum(red), "by_kesif": sum(red_by),
             "UYARI": "Keşif sıralaması SONUÇ DEĞİLDİR; kabul yalnız seçim sonrası doğrulama dönemiyle verilir.",
             "en_iyi_kesif": [bicim(s) for s in reps_s[:en_iyi]],
             "en_iyi_basit_kesif": [bicim(s) for s in basit[:5]],
             "kontrol": {"uye_n_min": len(kont),
                         "ort_yuzde_p95": ist.yuzdelik([c["ort"] for c in kont], 95) * 100 if kont else None},
             "kaynak": {"ram_tahmin_mb": round(self.bellek_tahmini() / 2 ** 20, 1),
                        "disk_mb": round(self._disk_kullanimi() / 2 ** 20, 2), "disk_doldu": self.disk_doldu,
                        "adim_ms_medyan": round(sure[len(sure) // 2] * 1000, 1),
                        "adim_ms_p95": round(sure[int(len(sure) * 0.95)] * 1000, 1)},
             "bosluklar": len(self.bosluklar), "nesil_gecmisi": self.nesil_gecmisi[-5:]}
        if np is not None:
            o["etkin_deneme_korelasyon"] = self.etkin_deneme_korelasyon()
        if self.adaylar:
            o["adaylar_sha256"] = self.adaylar_ozet
            o["kabul"] = self.kabul_ozeti()
        return o

    def etkin_deneme_korelasyon(self, en_cok=2000, son_saat=168):
        """Saatlik getiri matrisinden (diskte) küme temsilcileri arasında korelasyon temelli etkin deneme."""
        if not self.cikti:
            return None
        yol = os.path.join(self.cikti, "saatlik_getiri.f32")
        if not os.path.exists(yol):
            return None
        M = np.fromfile(yol, np.float32)
        if M.size % self.V:
            return None
        M = M.reshape(-1, self.V)[-son_saat:]
        reps = [s["v"] for s in self.kume_temsilcileri(0, 5)]
        if len(reps) < 2 or M.shape[0] < 3:
            return None
        rng = np.random.default_rng(self.pop.tohum)
        sec = np.sort(rng.choice(reps, min(en_cok, len(reps)), replace=False))
        pr, rho, k = ist.etkin_deneme_ozdeger(M[:, sec])
        return {"katilim_orani_alt_orneklem": round(pr, 1), "rho_ort": round(rho, 4), "sutun": k,
                "n_eff_rho_tum_kumeler": round(ist.etkin_deneme_rho(len(reps), rho), 1), "saat": int(M.shape[0])}

    # ---------------------------------------------------- saatlik kapanış, kalıcılık
    def saat_kapat(self):
        x = self.defter.saatlik_al_sifirla()
        if not self.cikti:
            return
        if not self.disk_doldu and self.arka == "np":
            if self._disk_kullanimi() > self.disk_butce:
                self.disk_doldu = True
            else:
                with open(os.path.join(self.cikti, "saatlik_getiri.f32"), "ab") as f:
                    f.write(np.asarray(x, np.float32).tobytes())
        damga = time.strftime("%Y%m%d_%H", time.gmtime(self.saat * 3600))
        with open(os.path.join(self.cikti, f"ozet_{damga}.json"), "w") as f:
            json.dump(self.ozet(), f, ensure_ascii=False, indent=1, default=str)
        self.kaydet()

    def kaydet(self, dizin=None):
        dizin = dizin or self.cikti
        meta = {"kimlik": self.pop.kimlik, "arka": self.arka, "t0": self.t0, "son_ts": self.son_ts, "saat": self.saat,
                "nesil_bas": self.nesil_bas, "secim_ts": self.secim_ts, "faz": self.faz, "nesil_no": self.nesil_no,
                "kume_toplam": self.kume_toplam, "adaylar": self.adaylar,
                "adaylar_ozet": getattr(self, "adaylar_ozet", None), "btc_saatlik": self.btc_saatlik,
                "bosluklar": self.bosluklar, "nesil_gecmisi": self.nesil_gecmisi, "pop": self.pop.durum(),
                "ziyaret": sorted(self.pop.ziyaret), "aile": list(self.pop.aile), "genom": list(self.pop.genom),
                "dogum": list(self.pop.dogum), "pariteler": self.pariteler,
                "islemler": self.islemler if self.arka == "saf" else None}
        if self.arka == "saf":
            meta["defter"] = self.defter.durum()
        tmp = os.path.join(dizin, "durum.json.tmp")
        with open(tmp, "w") as f:
            json.dump(meta, f, default=str)
        if self.arka == "np":
            tmpz = os.path.join(dizin, "defter.npz.tmp")
            with open(tmpz, "wb") as f:
                self.defter.kaydet_npz(f)
            os.replace(tmpz, os.path.join(dizin, "defter.npz"))
        os.replace(tmp, os.path.join(dizin, "durum.json"))

    def yukle(self, dizin=None):
        """Yeniden başlatmada devam. Popülasyon kimliği eşleşmezse hata (yeni kayıt gerekir)."""
        dizin = dizin or self.cikti
        yol = os.path.join(dizin, "durum.json")
        if not os.path.exists(yol):
            return False
        with open(yol) as f:
            m = json.load(f)
        if m["kimlik"] != self.pop.kimlik or m["pariteler"] != self.pariteler:
            raise ValueError(f"durum dosyası başka popülasyona ait: {m['kimlik']} != {self.pop.kimlik}")
        D = max(self.pop.Dmax, 1)
        for i in range(self.V):
            ai = m["aile"][i]
            gen = tuple(m["genom"][i * D:i * D + self.pop.aileler[ai].D])
            self.pop.yaz(i, ai, gen, m["dogum"][i])
        self.pop.ziyaret = set(m["ziyaret"])
        self.pop.akis_yukle(m["pop"])
        for k in ("t0", "son_ts", "saat", "nesil_bas", "secim_ts", "faz", "nesil_no", "kume_toplam", "adaylar",
                  "adaylar_ozet", "bosluklar", "nesil_gecmisi"):
            setattr(self, k, m[k])
        self.btc_saatlik = [tuple(x) for x in m["btc_saatlik"]]
        if self.arka == "np":
            self.defter.yukle_npz(os.path.join(dizin, "defter.npz"))
        else:
            self.defter.yukle(m["defter"])
            self.islemler = m["islemler"] or []
        return True
