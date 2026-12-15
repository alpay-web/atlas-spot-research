"""Kaçan fırsat analisti: canlı piyasanın sunduğu (maliyet sonrası) kâr fırsatlarını, laboratuvar
varyantlarının o anlardaki davranışıyla karşılaştırır.

YALNIZCA ANALİZ. Fırsat tespiti ileriye bakar (t anından sonraki fiyatları kullanır); bu yüzden hiçbir
strateji kararına girmez, hiçbir parametre buradan seçilmez. Çıktılar yalnızca ileriye dönük, yeni kayıtlı
varyantlarla canlıda test edilecek hipotez üretmek içindir.

Saf Python standart kütüphanesi (Mac'te de çalışır). Ağ isteği yok, emir yok.

Kullanım:
    python -m lab.analiz.firsat <snap_dizini> <trades.jsonl> <signals.jsonl> -o <rapor.md>
        [--durum state.json] [--bosluk gaps.jsonl] [--esik 1.0] [--ikincil 0.5] [--mae -0.5] [--son-saat 24]

Fiyat modeli (temkinli): alış = max(ask, son fiyat), satış = min(bid, son fiyat); gidiş-dönüş
komisyonu %0,1 + %0,1. TradingView bid/ask dakikalarca bayat kalabildiği için yükselişlerdeki kâr
olduğundan az, düşüşlerdeki zarar olduğundan çok görünebilir; bilinçli olarak kötümser.
Not: bp (baz puan) yalnız kod içinde kullanılır; rapora % ve USDT yazılır.
"""
import argparse
import bisect
import collections
import glob
import gzip
import json
import os
import random
import time

from lab.strategies import ENTRIES, VARIANTS, f1_veto

FEE = 0.001                 # lab/broker.py ile aynı (her yön)
DK = 60_000
POZ_USDT = 50.0             # laboratuvardaki pozisyon büyüklüğü (lab/broker.py Book.quote)
MAX_OPEN = 3                # lab/broker.py Book.max_open
COOLDOWN_MS = 900_000       # lab/broker.py Book.cooldown_s
B2_BEKLEME_MS = 180_000     # lab/broker.py BookB2.MAX_WAIT_MS
UFUK_ADI = {15 * DK: "15 dk", 60 * DK: "1 sa", 240 * DK: "4 sa"}


# ---------------- fiyat ve getiri ----------------
def alis_fiyati(g):
    vals = [g.get(k) for k in ("ask", "close") if g.get(k)]
    return max(vals) if vals else None


def satis_fiyati(g):
    vals = [g.get(k) for k in ("bid", "close") if g.get(k)]
    return min(vals) if vals else None


def net_bp(alis, satis):
    """Gidiş-dönüş komisyonu düşülmüş net getiri (bp)."""
    return (satis * (1 - FEE) ** 2 / alis - 1) * 1e4


def yuzde(bp, isaret=True):
    """Kullanıcıya: bp → '%+1,23'."""
    if bp is None:
        return "—"
    v = f"{bp / 100:+.2f}" if isaret else f"{bp / 100:.2f}"
    return "%" + v.replace(".", ",")


def usdt(bp, poz=POZ_USDT):
    if bp is None:
        return "—"
    return f"{poz * bp / 1e4:+.2f}".replace(".", ",") + " USDT"


def saat(ms):
    return time.strftime("%m-%d %H:%M", time.gmtime(ms / 1000))


def kisa(sym):
    return sym.split(":")[-1]


# ---------------- veri yükleme ----------------
def goruntu_yukle(dizin):
    """snap_*.jsonl.gz → [(ts, {sembol: alanlar})], zamana göre sıralı, tekrarsız."""
    seen = {}
    for fn in sorted(glob.glob(os.path.join(dizin, "snap_*.jsonl.gz"))):
        with gzip.open(fn, "rt") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue      # yarım yazılmış son satır
                seen[r["ts"]] = r["d"]
    return sorted(seen.items())


def jsonl_yukle(yol):
    if not yol or not os.path.exists(yol):
        return []
    out = []
    with open(yol) as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def segmentle(ts, bosluk_ms=60_000):
    """Kesintisiz veri parçaları: [(ilk_idx, son_idx)]."""
    if not ts:
        return []
    out, bas = [], 0
    for i in range(1, len(ts)):
        if ts[i] - ts[i - 1] > bosluk_ms:
            out.append((bas, i - 1))
            bas = i
    out.append((bas, len(ts) - 1))
    return out


def _seriler(goruntuler):
    ts = [t for t, _ in goruntuler]
    semboller = sorted({s for _, d in goruntuler for s in d})
    alis = {s: [alis_fiyati(d[s]) if s in d else None for _, d in goruntuler] for s in semboller}
    satis = {s: [satis_fiyati(d[s]) if s in d else None for _, d in goruntuler] for s in semboller}
    return ts, alis, satis


# ---------------- ileri bakış (yalnız analiz) ----------------
def ileri_bakis(ts, alis, satis, i, ufuk_ms, son_idx, esik_bp=100):
    """t=ts[i]'de temkinli alışla girilseydi, ufuk içinde (son_idx'e kadar) ulaşılabilir en iyi net getiri.
    mae_bp: tepeye kadarki en kötü brüt an; mae_esige_kadar_bp: eşiğe ilk ulaşılana kadarki en kötü brüt an."""
    a = alis[i]
    if not a:
        return None
    en_iyi, tepe, mae, son, son_bp = None, None, 0.0, i, None
    esik_ts, mae_esik, kosan_mae = None, None, 0.0
    j = i + 1
    while j <= son_idx and ts[j] - ts[i] <= ufuk_ms:
        sv = satis[j]
        son = j
        if sv:
            brut = (sv / a - 1) * 1e4
            kosan_mae = min(kosan_mae, brut)
            n = net_bp(a, sv)
            son_bp = n
            if en_iyi is None or n > en_iyi:
                en_iyi, tepe, mae = n, ts[j], kosan_mae
            if esik_ts is None and n >= esik_bp:
                esik_ts, mae_esik = ts[j], kosan_mae
        j += 1
    if en_iyi is None:
        return None
    gecen = ts[son] - ts[i]
    return {"en_iyi_bp": en_iyi, "tepe_ts": tepe, "mae_bp": mae, "kapsam": min(1.0, gecen / ufuk_ms),
            "tam": gecen >= ufuk_ms - 15_000, "esik_ts": esik_ts, "mae_esige_kadar_bp": mae_esik, "son_bp": son_bp}


def temiz_mi(r, esik_bp=100, mae_sinir_bp=-50):
    """Temiz fırsat: maliyet sonrası ≥ eşik, eşiğe ulaşana kadar en kötü an ≥ sınır."""
    return (r is not None and r["en_iyi_bp"] >= esik_bp and r.get("esik_ts") is not None
            and r["mae_esige_kadar_bp"] >= mae_sinir_bp)


class _Seyrek:
    """Seyrek tablo: aralıkta en büyük değerin (soldaki) indeksi ve en küçük değer, O(1) sorgu.
    None değerler max için -sonsuz, min için +sonsuz sayılır."""

    def __init__(self, v):
        n = len(v)
        self.v = [x if x else float("-inf") for x in v]
        self.vmin = [x if x else float("inf") for x in v]
        self.mx = [list(range(n))]
        self.mn = [self.vmin[:]]
        k = 1
        while (1 << k) <= n:
            pm, pn, h = self.mx[-1], self.mn[-1], 1 << (k - 1)
            vv = self.v
            self.mx.append([pm[i] if vv[pm[i]] >= vv[pm[i + h]] else pm[i + h] for i in range(n - (1 << k) + 1)])
            self.mn.append([min(pn[i], pn[i + h]) for i in range(n - (1 << k) + 1)])
            k += 1

    def argmax(self, lo, hi):
        k = (hi - lo + 1).bit_length() - 1
        a, b = self.mx[k][lo], self.mx[k][hi - (1 << k) + 1]
        return a if self.v[a] >= self.v[b] else b

    def min(self, lo, hi):
        k = (hi - lo + 1).bit_length() - 1
        return min(self.mn[k][lo], self.mn[k][hi - (1 << k) + 1])

    def ilk_buyukesit(self, lo, hi, hedef):
        """[lo, hi] içinde değeri ≥ hedef olan ilk indeks (yoksa None)."""
        for k in range(len(self.mx) - 1, -1, -1):
            if lo + (1 << k) - 1 <= hi and self.v[self.mx[k][lo]] < hedef:
                lo += 1 << k
        return lo if lo <= hi and self.v[lo] >= hedef else None


def ileri_seri(ts, alis, satis, bas, son, ufuk_ms, esik_bp=100):
    """ileri_bakis'in bir segmentteki tüm başlangıçlar için hızlı sürümü (seyrek tablo; Mac'te saatlik
    çalıştırmada 24 saatlik veri için). Sonuç ileri_bakis ile aynıdır (testte doğrulanır)."""
    sv = satis[bas:son + 1]
    st = _Seyrek(sv)
    out = []
    n = len(sv)
    e = 0
    carpan = (1 - FEE) ** 2
    for i in range(n):
        a = alis[bas + i]
        e = max(e, i)
        while e + 1 < n and ts[bas + e + 1] - ts[bas + i] <= ufuk_ms:
            e += 1
        if not a or e == i:
            out.append(None)
            continue
        j = st.argmax(i + 1, e)
        if not sv[j]:
            out.append(None)
            continue
        en_iyi = net_bp(a, sv[j])
        mae = min(0.0, (st.min(i + 1, j) / a - 1) * 1e4)
        hedef = a * (1 + esik_bp / 1e4) / carpan
        k = st.ilk_buyukesit(i + 1, e, hedef)
        if k is not None and net_bp(a, sv[k]) < esik_bp:      # kayan nokta sınırı
            k2 = st.ilk_buyukesit(k + 1, e, hedef * (1 + 1e-12)) if k < e else None
            k = k2
        esik_ts = ts[bas + k] if k is not None else None
        mae_esik = min(0.0, (st.min(i + 1, k) / a - 1) * 1e4) if k is not None else None
        son_bp = None
        for q in range(e, i, -1):
            if sv[q]:
                son_bp = net_bp(a, sv[q])
                break
        gecen = ts[bas + e] - ts[bas + i]
        out.append({"en_iyi_bp": en_iyi, "tepe_ts": ts[bas + j], "mae_bp": mae, "kapsam": min(1.0, gecen / ufuk_ms),
                    "tam": gecen >= ufuk_ms - 15_000, "esik_ts": esik_ts, "mae_esige_kadar_bp": mae_esik,
                    "son_bp": son_bp})
    return out


def firsatlari_bul(goruntuler, ufuk_ms, esik_bp=100, mae_sinir_bp=-50, bosluk_ms=60_000):
    """Her parite için temiz fırsat başlangıçlarını bulur ve aynı hareketi tek kayıtta toplar:
    yeni bir başlangıç, açık kümenin tepe zamanından önceyse aynı harekettir."""
    ts, alis, satis = _seriler(goruntuler)
    out = []
    for bas, son in segmentle(ts, bosluk_ms):
        for sym in alis:
            a, sv = alis[sym], satis[sym]
            c = None
            rs = ileri_seri(ts, a, sv, bas, son, ufuk_ms, esik_bp)
            for i in range(bas, son + 1):
                r = rs[i - bas]
                if not temiz_mi(r, esik_bp, mae_sinir_bp):
                    continue
                if c is not None and ts[i] <= c["tepe_ts"]:
                    c["son_bas_ts"] = ts[i]
                    if r["en_iyi_bp"] > c["en_iyi_bp"]:
                        c.update(ideal_ts=ts[i], en_iyi_bp=r["en_iyi_bp"], mae_bp=r["mae_bp"])
                    c["tepe_ts"] = max(c["tepe_ts"], r["tepe_ts"])
                    continue
                if c is not None:
                    out.append(c)
                c = {"sembol": sym, "ufuk_ms": ufuk_ms, "bas_ts": ts[i], "son_bas_ts": ts[i], "ideal_ts": ts[i],
                     "tepe_ts": r["tepe_ts"], "en_iyi_bp": r["en_iyi_bp"], "mae_bp": r["mae_bp"],
                     "tam": r["tam"]}
            if c is not None:
                out.append(c)
    out.sort(key=lambda f: -f["en_iyi_bp"])
    return out


# ---------------- giriş koşullarının ayrıştırılması ----------------
def _ar(v, lo, hi):
    return None if v is None else lo <= v <= hi


def _gt(a, b):
    return None if a is None or b is None else a > b


def _ge(a, b):
    return None if a is None or b is None else a >= b


def alt_kosullar(giris, g):
    """lab/strategies.py giriş fonksiyonlarının alt koşulları: [(ad, True/False/None)]. None = veri yok.
    Testte strateji fonksiyonlarıyla birebir aynı sonucu verdiği doğrulanır."""
    x = g.get
    if giris == "G0":
        return [("RSI15 75-85", _ar(x("RSI|15"), 75, 85)), ("RSI60>=70", _ge(x("RSI|60"), 70)),
                ("RSI240>=55", _ge(x("RSI|240"), 55)), ("EMA15 hizali", _gt(x("EMA9|15"), x("EMA21|15"))),
                ("EMA60 hizali", _gt(x("EMA9|60"), x("EMA21|60"))), ("ADX60>=25", _ge(x("ADX|60"), 25))]
    if giris == "G1":
        return [("RSI15 55-70", _ar(x("RSI|15"), 55, 70)), ("RSI60 55-75", _ar(x("RSI|60"), 55, 75)),
                ("EMA15 hizali", _gt(x("EMA9|15"), x("EMA21|15"))),
                ("EMA60 hizali", _gt(x("EMA9|60"), x("EMA21|60"))),
                ("1s mum yesil", _gt(x("close|60"), x("open|60")))]
    if giris == "G2":
        return [("close>BB.ust15", _gt(x("close"), x("BB.upper|15"))), ("ADX15>25", _gt(x("ADX|15"), 25)),
                ("RSI60>55", _gt(x("RSI|60"), 55))]
    if giris == "G3":
        return [("EMA60 hizali", _gt(x("EMA9|60"), x("EMA21|60"))), ("close>EMA21_60", _gt(x("close"), x("EMA21|60"))),
                ("RSI15 35-48", _ar(x("RSI|15"), 35, 48)), ("5dk degisim>0", _gt(x("change|5"), 0))]
    if giris == "G4":
        return [("close<BB.alt15", _gt(x("BB.lower|15"), x("close"))),
                ("RSI15<30", None if x("RSI|15") is None else x("RSI|15") < 30), ("RSI240>=40", _ge(x("RSI|240"), 40))]
    return [("rastgele", None)]


_ALAN = {"RSI15": "RSI|15", "RSI60": "RSI|60", "RSI240": "RSI|240", "ADX60": "ADX|60", "ADX15": "ADX|15"}


def basarisiz_kosullar(giris, g, degerli=False):
    out = []
    for ad, v in alt_kosullar(giris, g):
        if v is True:
            continue
        if not degerli:
            out.append(ad)
            continue
        if v is None:
            out.append(f"{ad} (veri yok)" if ad != "rastgele" else ad)
            continue
        alan = _ALAN.get(ad.split(" ")[0].split(">")[0].split("<")[0])
        out.append(f"{ad} ({g[alan]:.0f})" if alan and g.get(alan) is not None else ad)
    if not out and any(v is None for _, v in alt_kosullar(giris, g)):
        out.append("veri yok")
    return out


# ---------------- sinyal kayıtları ve kitap ----------------
def sinyal_indeksi(sinyaller):
    idx = collections.defaultdict(list)
    for r in sinyaller:
        idx[(r["variant"], r["symbol"])].append((r["ts"], r.get("veto"), r.get("placed")))
    for v in idx.values():
        v.sort()
    return idx


class Kitap:
    """Varyant hesaplarının yeniden kurulumu: işlem kayıtlarından (ve varsa state.json'dan) hangi anda hangi
    pozisyonların açık olduğu. Koşul doğru olduğu halde sinyal kaydı yoksa girişi kitap engellemiştir
    (lab/broker.py Book.can_enter: aynı parite açık/bekliyor, en fazla 3 pozisyon, 15 dk bekleme)."""

    def __init__(self, islemler, acik=None):
        self.islemler = collections.defaultdict(list)
        for t in islemler:
            self.islemler[t["variant"]].append(t)
        self.acik = acik or {}

    def _acik_semboller(self, v, ts):
        s = {t["symbol"] for t in self.islemler.get(v, []) if t["entry_ts"] <= ts < t["exit_ts"]}
        s |= {sym for sym, gts in self.acik.get(v, []) if gts <= ts}
        return s

    def neden(self, v, sym, ts):
        acik = self._acik_semboller(v, ts)
        bekleyen = {t["symbol"] for t in self.islemler.get(v, []) if ts < t["entry_ts"] <= ts + B2_BEKLEME_MS}
        if sym in acik or sym in bekleyen:
            return "zaten_acik"
        if len(acik | bekleyen) >= MAX_OPEN:
            return "limit_dolu"
        cikislar = [t["exit_ts"] for t in self.islemler.get(v, []) if t["symbol"] == sym and t["exit_ts"] <= ts]
        if cikislar and ts - max(cikislar) < COOLDOWN_MS:
            return "cooldown"
        return "bilinmiyor"

    def eslesen_islem(self, v, sym, bas, bit):
        c = [t for t in self.islemler.get(v, []) if t["symbol"] == sym and t["entry_ts"] < bit and t["exit_ts"] > bas]
        return min(c, key=lambda t: t["entry_ts"]) if c else None


# ---------------- programın davranışı ----------------
def _ctx(ts, d):
    return {"ts": ts, "utc_hour": time.gmtime(ts / 1000).tm_hour, "btc": d.get("BINANCE:BTCUSDT"),
            "rng": random.Random(0)}


def program_davranisi(f, goruntuler, varyantlar, sig_idx, kitap):
    """Bir fırsat penceresinde [ilk temiz başlangıç, tepe) her varyant ne yaptı?
    durum: girdi | veto | kitap | kosul | rastgele | emir_verildi."""
    sym, bas, bit = f["sembol"], f["bas_ts"], f["tepe_ts"]
    pencere = [(t, d) for t, d in goruntuler if bas <= t < bit and sym in d]
    ideal = next((d[sym] for t, d in goruntuler if t == f["ideal_ts"] and sym in d), None)
    out = {}
    for v, (giris, _cikis, veto) in varyantlar.items():
        t = kitap.eslesen_islem(v, sym, bas, bit)
        if t is not None:
            out[v] = {"durum": "girdi", "neden": t.get("exit_reason"), "islem": t,
                      "gecikme_dk": (t["entry_ts"] - f["ideal_ts"]) / DK}
            continue
        kayit = [r for r in sig_idx.get((v, sym), []) if bas <= r[0] < bit]
        vetolar = collections.Counter(r[1] for r in kayit if r[1])
        if vetolar:
            out[v] = {"durum": "veto", "neden": vetolar.most_common(1)[0][0], "adet": sum(vetolar.values())}
            continue
        if any(r[2] for r in kayit):
            out[v] = {"durum": "emir_verildi", "neden": "emir verildi, işlem kaydı yok (açık kalmış olabilir)"}
            continue
        if giris == "R0":
            out[v] = {"durum": "rastgele", "neden": "rastgele giriş tetiklenmedi"}
            continue
        dogru = [(ts, d) for ts, d in pencere if d[sym].get("ask") and ENTRIES[giris](d[sym], _ctx(ts, d))]
        if dogru:
            ts0, d0 = dogru[0]
            vt = f1_veto(d0[sym], _ctx(ts0, d0)) if veto else None
            out[v] = {"durum": "kitap", "neden": kitap.neden(v, sym, ts0), "olasi_veto": vt,
                      "ilk_dogru_dk": (ts0 - f["ideal_ts"]) / DK}
            continue
        sayac = collections.Counter()
        en_az = None
        for _ts, d in pencere:
            b = basarisiz_kosullar(giris, d[sym])
            sayac.update(b)
            en_az = len(b) if en_az is None else min(en_az, len(b))
        neden = ", ".join(basarisiz_kosullar(giris, ideal, degerli=True)) if ideal else "veri yok"
        out[v] = {"durum": "kosul", "neden": neden, "en_cok": sayac.most_common(1)[0][0] if sayac else None,
                  "en_az_eksik": en_az}
    return out


# ---------------- alınan işlemler ----------------
def islem_analizi(islemler, goruntuler, bosluklar=None, bosluk_ms=60_000):
    ts, _alis, satis = _seriler(goruntuler)
    segs = segmentle(ts, bosluk_ms)
    out = []
    for t in islemler:
        r = dict(t)
        r.update(en_iyi_bp=None, yakalama=None, tut_15dk_bp=None, tut_1s_bp=None, tut_4s_bp=None, kapsam="veri_yok",
                 giris_fark_bp=None, cikis_fark_bp=None)
        r["bosluk_etkili"] = any(t["entry_ts"] < b["to"] and t["exit_ts"] > b["from"] for b in (bosluklar or []))
        sv = satis.get(t["symbol"])
        i = bisect.bisect_left(ts, t["entry_ts"] - 15_000)
        if sv is None or i >= len(ts) or abs(ts[i] - t["entry_ts"]) > 15_000:
            out.append(r)
            continue
        son = next(s for b, s in segs if b <= i <= s)
        giris = t["entry_price"]
        # dolum fiyatının o anki son fiyata uzaklığı (bayat kotasyon etkisi)
        c0 = goruntuler[i][1].get(t["symbol"], {}).get("close")
        r["giris_fark_bp"] = (giris / c0 - 1) * 1e4 if c0 else None
        k = bisect.bisect_left(ts, t["exit_ts"] - 15_000)
        if k < len(ts) and abs(ts[k] - t["exit_ts"]) <= 15_000:
            c1 = goruntuler[k][1].get(t["symbol"], {}).get("close")
            r["cikis_fark_bp"] = (t["exit_price"] / c1 - 1) * 1e4 if c1 and t.get("exit_price") else None
        r["kapsam"] = "tam" if t["exit_ts"] <= ts[son] + 15_000 else "kismi"
        en_iyi = None
        j = i
        while j <= son and ts[j] <= t["exit_ts"]:
            if ts[j] > t["entry_ts"] - 1 and sv[j]:
                n = net_bp(giris, sv[j])
                en_iyi = n if en_iyi is None else max(en_iyi, n)
            j += 1
        r["en_iyi_bp"] = en_iyi
        if en_iyi is not None and en_iyi > 0:
            r["yakalama"] = t["pnl_bp"] / en_iyi
        for ad, h in (("tut_15dk_bp", 15 * DK), ("tut_1s_bp", 60 * DK), ("tut_4s_bp", 240 * DK)):
            hedef = t["entry_ts"] + h
            if hedef > ts[son] + 15_000:
                continue
            k = bisect.bisect_right(ts, hedef, i, son + 1) - 1
            while k > i and not sv[k]:
                k -= 1
            if sv[k]:
                r[ad] = net_bp(giris, sv[k])
        out.append(r)
    return out


def islem_ozeti(islemler, bosluklar=None, mfe_esik_bp=60):
    """Görüntüden bağımsız, tüm kapanmış işlemler: veri boşluğundan etkilenen/etkilenmeyen ayrımı, çıkış nedeni
    dağılımı (yalnız boşluksuz) ve 'kâr gördü (brüt MFE ≥ eşik) ama zararla kapandı' listesi."""
    def bosluk(t):
        return any(t["entry_ts"] < b["to"] and t["exit_ts"] > b["from"] for b in (bosluklar or []))

    def ozet(ts):
        return {"n": len(ts), "usdt": sum(t.get("pnl", 0) for t in ts),
                "kazanan": sum(1 for t in ts if t.get("pnl", 0) > 0),
                "ort_bp": sum(t["pnl_bp"] for t in ts) / len(ts) if ts else None}

    bl = [t for t in islemler if bosluk(t)]
    bs = [t for t in islemler if not bosluk(t)]
    neden = collections.defaultdict(list)
    for t in bs:
        neden[t.get("exit_reason")].append(t)
    nd = {}
    for k, ts in neden.items():
        nd[k] = {**ozet(ts), "ort_mfe_bp": sum(t.get("mfe_bp") or 0 for t in ts) / len(ts)}
    kv = [t for t in bs if (t.get("mfe_bp") or 0) >= mfe_esik_bp and t["pnl_bp"] <= 0]
    return {"bosluklu": ozet(bl), "bosluksuz": ozet(bs), "neden": nd,
            "kari_verdi": sorted(kv, key=lambda t: -t["mfe_bp"])}


# ---------------- kesitsel özet ----------------
def kesitsel_ozet(goruntuler, bosluk_ms=60_000):
    ts, alis, _satis = _seriler(goruntuler)
    out = []
    for bas, son in segmentle(ts, bosluk_ms):
        btc = [goruntuler[i][1].get("BINANCE:BTCUSDT", {}).get("close") for i in (bas, son)]
        hareket, yukselen, n = [], 0, 0
        for sym in alis:
            c = [goruntuler[i][1].get(sym, {}).get("close") for i in range(bas, son + 1)]
            c = [x for x in c if x]
            if len(c) < 2:
                continue
            n += 1
            hareket.append((max(c) / min(c) - 1) * 1e4)
            yukselen += c[-1] > c[0]
        hareket.sort()
        out.append({"bas": ts[bas], "son": ts[son], "dk": (ts[son] - ts[bas]) / DK, "goruntu": son - bas + 1,
                    "btc_bp": (btc[1] / btc[0] - 1) * 1e4 if all(btc) else None,
                    "btc_rsi60": goruntuler[bas][1].get("BINANCE:BTCUSDT", {}).get("RSI|60"),
                    "aralik_medyan_bp": hareket[len(hareket) // 2] if hareket else None,
                    "yukselen_orani": yukselen / n if n else None, "parite": n})
    return out


# ---------------- sinyal isabeti ve veto analizi ----------------
class _Birikim:
    """İleri bakış sonuçlarının bellek dostu özeti."""

    def __init__(self):
        self.n = self.poz = self.yarim = self.n_tam = 0
        self.top = self.top_son = 0.0
        self.pariteler = set()

    def ekle(self, r, sym=None):
        if r is None:
            return
        self.n += 1
        self.top += r["en_iyi_bp"]
        self.poz += r["en_iyi_bp"] > 0
        self.yarim += r["en_iyi_bp"] >= 50
        if r["tam"] and r["son_bp"] is not None:
            self.n_tam += 1
            self.top_son += r["son_bp"]
        if sym:
            self.pariteler.add(sym)

    def ozet(self):
        n = self.n
        return {"n": n, "ort_en_iyi_bp": self.top / n if n else None, "pozitif_oran": self.poz / n if n else None,
                "yarim_oran": self.yarim / n if n else None, "n_tam": self.n_tam,
                "ort_son_bp": self.top_son / self.n_tam if self.n_tam else None, "parite": len(self.pariteler)}


def _ileri_ozet(rs):
    b = _Birikim()
    for r in rs:
        b.ekle(r)
    return b.ozet()


def kosul_isabeti(goruntuler, ufuk_ms, girisler=("G0", "G1", "G2", "G3", "G4"), bosluk_ms=60_000):
    """Giriş koşulunun doğru olduğu (parite, an)'larda ileriye bakışlı getiri; 'TUM' = tüm anlar (taban).
    Betimleme: sinyal rastgele bir andan daha iyi an seçiyor mu?"""
    ts, alis, satis = _seriler(goruntuler)
    bir = {g: _Birikim() for g in (*girisler, "TUM")}
    for bas, son in segmentle(ts, bosluk_ms):
        ctxs = [_ctx(ts[i], goruntuler[i][1]) for i in range(bas, son + 1)] if girisler else None
        for sym in alis:
            rs = ileri_seri(ts, alis[sym], satis[sym], bas, son, ufuk_ms)
            for i in range(bas, son + 1):
                r = rs[i - bas]
                if r is None:
                    continue
                bir["TUM"].ekle(r, sym)
                g = goruntuler[i][1].get(sym)
                if not girisler or not g or not g.get("ask"):
                    continue
                for gi in girisler:
                    if ENTRIES[gi](g, ctxs[i - bas]):
                        bir[gi].ekle(r, sym)
    return {g: b.ozet() for g, b in bir.items()}


def _min_spread(goruntuler):
    m = {}
    for _, d in goruntuler:
        for sym, g in d.items():
            if g.get("ask") and g.get("bid") and g["ask"] > g["bid"]:
                x = g["ask"] - g["bid"]
                m[sym] = min(m.get(sym, x), x)
    return m


def yapisal_spread(goruntuler, sinir_bp=5):
    """Bu veride en dar spread'i bile sınırı aşan pariteler: {sembol: en dar spread (bp)}.
    Bunlar F1 spread vetosu yüzünden (fiyat adımı nedeniyle) yapısal olarak hiç girilemez."""
    out = {}
    for _, d in goruntuler:
        for sym, g in d.items():
            a, b = g.get("ask"), g.get("bid")
            if a and b and a > b:
                sp = (a - b) / ((a + b) / 2) * 1e4
                out[sym] = min(out.get(sym, sp), sp)
    return {s: v for s, v in out.items() if v > sinir_bp}


def veto_analizi(sinyaller, goruntuler, ufuk_ms, bosluk_ms=60_000):
    """Sinyal kayıtlarını (veto nedeni / girdi) benzersiz (parite, an) olarak gruplar ve ileri getirisini ölçer.
    spread vetosunda: medyan spread ve 'tek fiyat adımı' (paritenin gözlenen en dar spread'i) oranı."""
    ts, alis, satis = _seriler(goruntuler)
    pos = {t: i for i, t in enumerate(ts)}
    son_idx = {}
    for bas, son in segmentle(ts, bosluk_ms):
        for i in range(bas, son + 1):
            son_idx[i] = son
    mins = _min_spread(goruntuler)
    gruplar = collections.defaultdict(dict)
    for r in sinyaller:
        k = r.get("veto") or ("girdi" if r.get("placed") else None)
        if k:
            gruplar[k][(r["symbol"], r["ts"])] = r
    out = {}
    for k, rows in gruplar.items():
        rs, sp, tek = [], [], 0
        for (sym, t), r in rows.items():
            i = pos.get(t)
            if i is not None and sym in alis:
                rs.append(ileri_bakis(ts, alis[sym], satis[sym], i, ufuk_ms, son_idx[i]))
            a, b = r.get("ask"), r.get("bid")
            if a and b:
                sp.append((a - b) / ((a + b) / 2) * 1e4)
                if sym in mins and a - b <= mins[sym] * 1.5:
                    tek += 1
        sp.sort()
        out[k] = {**_ileri_ozet(rs), "kayit": len(rows),
                  "medyan_spread_bp": sp[len(sp) // 2] if sp else None,
                  "tek_tik_orani": tek / len(sp) if sp else None}
    return out


# ---------------- açık (gerçekleşmemiş) pozisyonlar ----------------
def acik_pozisyonlar(durum, goruntuler):
    """state.json'daki açık pozisyonların son görüntüye göre temkinli (min(bid, son fiyat)) net durumu.
    Kapanmış işlemler tek başına yanlı örnektir: uzun tutulan kazananlar henüz trades.jsonl'da değildir."""
    if not durum or not goruntuler:
        return []
    son_ts, son = goruntuler[-1]
    out = []
    for v, b in sorted(durum.get("books", {}).items()):
        for sym, p in b.get("positions", {}).items():
            sv = satis_fiyati(son[sym]) if sym in son else None
            e = p.get("entry_price")
            if not e:
                continue
            out.append({"variant": v, "symbol": sym, "entry_ts": p.get("entry_ts"), "entry_price": e,
                        "tepe_brut_bp": (p["high"] / e - 1) * 1e4 if p.get("high") else None,
                        "dip_brut_bp": (p["low"] / e - 1) * 1e4 if p.get("low") else None,
                        "anlik_bp": net_bp(e, sv) if sv else None, "son_ts": son_ts})
    return out


# ---------------- rapor ----------------
YAKALAMA_MIN_BP = 25   # yakalama oranı yalnız tutarken en iyi an ≥ %0,25 ise anlamlı (küçük paydada oran patlar)


def sayi(x, nd=1, isaret=False):
    return (f"{x:+.{nd}f}" if isaret else f"{x:.{nd}f}").replace(".", ",")


def oran(x):
    return "—" if x is None else ("%" + f"{x * 100:.1f}".replace(".", ","))


def _ozet_satir(dav):
    """Aynı sonuçlu varyantları grupla: 'V05,V11 → veto: spread; V07 → girdi ...'."""
    grup = collections.defaultdict(list)
    for v, d in sorted(dav.items()):
        if d["durum"] == "girdi":
            t = d["islem"]
            k = (f"girdi ({d['gecikme_dk']:+.0f} dk), çıkış {t.get('exit_reason')}, sonuç {yuzde(t['pnl_bp'])}"
                 + (", boşluktan etkilendi" if t.get("_bosluk") else ""))
        elif d["durum"] == "kosul":
            k = f"koşul yok: {d['neden']}"
        elif d["durum"] == "kitap":
            k = f"koşul doğruydu, kitap engeli: {d['neden']}"
        elif d["durum"] == "veto":
            k = f"koşul doğruydu, veto: {d['neden']}"
        else:
            k = d["neden"]
        grup[k].append(v)
    return "; ".join(f"{','.join(vs)} → {k}" for k, vs in sorted(grup.items(), key=lambda x: x[1][0]))


def aday_firsatlar(goruntuler, esik_bp=100, mae_sinir_bp=-50, ikincil_esik_bp=50, ufuklar=(15 * DK, 60 * DK)):
    """Örnek listesi için katmanlı fırsatlar: önce ana eşik (her ufuk), sonra ikincil eşik (ilk ufuk).
    Aynı parite ve çakışan pencereler tek kayıt; daha üst katman ve daha büyük getiri öncelikli."""
    katman = []
    for u in ufuklar:
        katman += [dict(f, katman="A") for f in firsatlari_bul(goruntuler, u, esik_bp, mae_sinir_bp)]
    if ikincil_esik_bp and ikincil_esik_bp < esik_bp:
        katman += [dict(f, katman="B") for f in firsatlari_bul(goruntuler, ufuklar[0], ikincil_esik_bp, mae_sinir_bp)]
    katman.sort(key=lambda f: (f["katman"], -f["en_iyi_bp"]))
    secili = []
    for f in katman:
        if any(f["sembol"] == s["sembol"] and f["bas_ts"] <= s["tepe_ts"] and s["bas_ts"] <= f["tepe_ts"]
               for s in secili):
            continue
        secili.append(f)
    return secili


def _varyant_tablosu(w, davranis, varyantlar):
    w("| Varyant | Giriş/Çıkış/Veto | Fırsat | Girdi | Veto | Kitap engeli | Koşul yok | Rastgele | "
      "Fırsat potansiyeli | Girilenlerde gerçekleşen |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    pot = sum(f["en_iyi_bp"] for f, _ in davranis)
    for v, (g, e, vt) in varyantlar.items():
        c = collections.Counter(d[v]["durum"] for _, d in davranis)
        ger = [d[v]["islem"]["pnl_bp"] for _, d in davranis if d[v]["durum"] == "girdi"]
        w(f"| {v} | {g}/{e}/{'var' if vt else 'yok'} | {len(davranis)} | {c['girdi']} | {c['veto']} | {c['kitap']} | "
          f"{c['kosul']} | {c['rastgele']} | {usdt(pot)} | {usdt(sum(ger)) if ger else '—'} |")
    w("")


def rapor_uret(goruntuler, islemler, sinyaller, durum=None, bosluklar=None, esik_bp=100, mae_sinir_bp=-50,
               ufuklar=(15 * DK, 60 * DK, 240 * DK), varyantlar=None, ikincil_esik_bp=50):
    varyantlar = varyantlar or VARIANTS
    ts = [t for t, _ in goruntuler]
    if not ts:
        return "# Kaçan fırsat analizi\n\nGörüntü verisi yok.\n"
    t0, t1 = ts[0], ts[-1]
    sinyaller = [r for r in sinyaller if t0 - DK <= r["ts"] <= t1 + DK]
    sig = sinyal_indeksi(sinyaller)
    kitap = Kitap(islemler, kitap_acik(durum))
    for t in islemler:
        t["_bosluk"] = any(t["entry_ts"] < b["to"] and t["exit_ts"] > b["from"] for b in (bosluklar or []))
    u0 = ufuklar[0]
    L = []
    w = L.append
    w("# Kaçan fırsat analizi — \"Kâr edilebilirdi ama program şöyle davrandı\"\n")
    w(f"Üretildi: {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}. Veri: {len(ts)} görüntü (10 sn), "
      f"{saat(t0)} – {saat(t1)} UTC.\n")
    w(f"Tanımlar: temkinli alış max(ask, son fiyat), satış min(bid, son fiyat); gidiş-dönüş komisyonu %0,2 düşülür. "
      f"**Temiz fırsat (A)** = maliyet sonrası ≥ {yuzde(esik_bp, False)} ve eşiğe ulaşana kadar en kötü an ≥ "
      f"{yuzde(mae_sinir_bp)}. **İkincil (B)** = aynı tanım, eşik {yuzde(ikincil_esik_bp, False)} "
      f"({UFUK_ADI.get(u0)}). Aynı hareketin ardışık başlangıçları tek kayıttır. Pozisyon {POZ_USDT:.0f} USDT.\n")
    w("> **Uyarı (ileri bakış):** fırsatlar geleceğe bakılarak bulunur. Bu rapor yalnız betimleme ve hipotez "
      "üretimi içindir; buradan eşik/parametre seçip stratejiye koymak ileri bakış yanlılığıdır ve yasaktır.\n")

    # 1. kesit
    w("## 1. Piyasa kesiti ve rejim\n")
    w("| Parça (UTC) | Süre | BTC değişim | BTC RSI 1s (başta) | Parite başına medyan fiyat aralığı | "
      "Yükselen parite oranı |")
    w("|---|---|---|---|---|---|")
    for k in kesitsel_ozet(goruntuler):
        w(f"| {saat(k['bas'])} – {saat(k['son'])[6:]} | {k['dk']:.0f} dk | {yuzde(k['btc_bp'])} | "
          f"{k['btc_rsi60'] or 0:.0f} | {yuzde(k['aralik_medyan_bp'], False)} | {oran(k['yukselen_orani'])} |")
    w("")
    w("| Ufuk | (Parite, an) başlangıcı | Maliyeti aşan pay | ≥ %0,5 pay | Temiz fırsat A (küme) | "
      "Tam pencereli |")
    w("|---|---|---|---|---|---|")
    for u in ufuklar:
        fs = firsatlari_bul(goruntuler, u, esik_bp, mae_sinir_bp)
        rs = kosul_isabeti(goruntuler, u, girisler=())["TUM"]
        w(f"| {UFUK_ADI.get(u, f'{u // DK} dk')} | {rs['n']} | {oran(rs['pozitif_oran'])} | {oran(rs['yarim_oran'])} | "
          f"{len(fs)} | {sum(1 for f in fs if f['tam'])} |")
    w("\nNot: veri parçaları ufuktan kısaysa pencere parçanın sonunda kesilir (\"tam pencereli\" sütunu); "
      "bu ufuklardaki sayılar alt sınırdır.\n")

    adaylar = aday_firsatlar(goruntuler, esik_bp, mae_sinir_bp, ikincil_esik_bp, ufuklar[:2])
    davranis = [(f, program_davranisi(f, goruntuler, varyantlar, sig, kitap)) for f in adaylar]
    dav_a = [(f, d) for f, d in davranis if f["katman"] == "A"]

    # 2. pariteler
    w("## 2. En çok fırsat veren pariteler (A + B)\n")
    say = collections.defaultdict(list)
    for f in adaylar:
        say[f["sembol"]].append(f["en_iyi_bp"])
    w("| Parite | Fırsat | En iyi | Toplam potansiyel (50 USDT) |")
    w("|---|---|---|---|")
    for sym, v in sorted(say.items(), key=lambda x: (-len(x[1]), -max(x[1])))[:15]:
        w(f"| {kisa(sym)} | {len(v)} | {yuzde(max(v))} | {usdt(sum(v))} |")
    w("")

    # 3. örnekler
    w("## 3. En çarpıcı örnekler (en fazla 10)\n")
    sirali = sorted(davranis, key=lambda x: -x[0]["en_iyi_bp"])
    for n, (f, dav) in enumerate(sirali[:10], 1):
        w(f"**{n}. {kisa(f['sembol'])} — {saat(f['ideal_ts'])} UTC [{f['katman']}, {UFUK_ADI.get(f['ufuk_ms'])}]:** "
          f"ideal girişte maliyet sonrası {yuzde(f['en_iyi_bp'])} ({usdt(f['en_iyi_bp'])}) vardı; tepe "
          f"{saat(f['tepe_ts'])[6:]}, yol üstündeki en kötü an {yuzde(f['mae_bp'])}. Program: {_ozet_satir(dav)}.\n")

    # 4. varyant
    w("## 4. Varyant bazında: kaçırılan ve yakalanan\n")
    w(f"### Temiz fırsatlar (A, {len(dav_a)} adet)\n")
    _varyant_tablosu(w, dav_a, varyantlar)
    w(f"### Tüm fırsatlar (A + B, {len(davranis)} adet)\n")
    _varyant_tablosu(w, davranis, varyantlar)
    w("### Neden girmedi? (giriş ailesi bazında, fırsat penceresinde en sık başarısız alt koşul)\n")
    aile = collections.defaultdict(collections.Counter)
    veto_say, kitap_say, en_az = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    for _f, dav in davranis:
        goruldu = set()
        for v, d in dav.items():
            g = varyantlar[v][0]
            if d["durum"] == "kosul" and g not in goruldu:
                goruldu.add(g)
                if d.get("en_cok"):
                    aile[g][d["en_cok"]] += 1
                if d.get("en_az_eksik") is not None:
                    en_az[g].append(d["en_az_eksik"])
            elif d["durum"] == "veto":
                veto_say[d["neden"]] += 1
            elif d["durum"] == "kitap":
                kitap_say[d["neden"]] += 1
    for g in sorted(aile):
        ea = en_az[g]
        w(f"- {g}: " + ", ".join(f"{k} ({n})" for k, n in aile[g].most_common(4))
          + (f" — pencerede en yakın an ortalama {sayi(sum(ea) / len(ea))} alt koşul eksik" if ea else ""))
    w(f"- Veto nedenleri (varyant×fırsat): {dict(veto_say) or '—'}")
    w(f"- Kitap engelleri (varyant×fırsat): {dict(kitap_say) or '—'}\n")

    # 5. sinyal isabeti
    w(f"## 5. Giriş koşulu doğruyken piyasa ne yaptı? ({UFUK_ADI.get(u0)} ileri bakış, betimleme)\n")
    ki = kosul_isabeti(goruntuler, u0)
    w(f"| Giriş | (Parite, an) | Parite | Ort. ulaşılabilir en iyi | Maliyeti aşan pay | ≥ %0,5 pay | "
      f"{UFUK_ADI.get(u0)} sonunda ort. (tam pencere) |")
    w("|---|---|---|---|---|---|---|")
    for g, k in ki.items():
        w(f"| {'Tüm anlar (taban)' if g == 'TUM' else g} | {k['n']} | {k['parite']} | {yuzde(k['ort_en_iyi_bp'])} | "
          f"{oran(k['pozitif_oran'])} | {oran(k['yarim_oran'])} | {yuzde(k['ort_son_bp'])} |")
    w("\nNot: aynı paritenin ardışık anları birbirine bağımlıdır; bu tablo istatistiksel test değildir.\n")

    # 6. veto
    w(f"## 6. Veto edilen sinyaller kâr kaçırdı mı? ({UFUK_ADI.get(u0)} ileri bakış)\n")
    va = veto_analizi(sinyaller, goruntuler, u0)
    w("| Karar | Benzersiz (parite, an) | Ölçülebilen | Ort. ulaşılabilir en iyi | Maliyeti aşan pay | ≥ %0,5 pay | "
      "Medyan spread | Tek fiyat adımı payı |")
    w("|---|---|---|---|---|---|---|---|")
    for k, x in sorted(va.items(), key=lambda kv: -kv[1]["kayit"]):
        w(f"| {k} | {x['kayit']} | {x['n']} | {yuzde(x['ort_en_iyi_bp'])} | {oran(x['pozitif_oran'])} | "
          f"{oran(x['yarim_oran'])} | {yuzde(x['medyan_spread_bp'], False)} | {oran(x['tek_tik_orani'])} |")
    ys = yapisal_spread(goruntuler, 5)
    w(f"\nF1 spread sınırı (%0,05) en dar anında bile aşılan, yani yapısal olarak hiç girilemeyen parite: {len(ys)} / "
      f"{len({s for _, d in goruntuler for s in d})}"
      + (": " + ", ".join(f"{kisa(s)} ({yuzde(v, False)})" for s, v in sorted(ys.items(), key=lambda x: -x[1]))
         if ys else "") + ".")
    w("\n\"Tek fiyat adımı payı\": spread, paritenin bu veride görülen en dar spread'inin 1,5 katından küçük — "
      "yani veto edilen spread çoğunlukla paritenin yapısal (fiyat adımı kaynaklı) asgari spread'i.\n")

    # 7. işlemler
    w("## 7. Alınan işlemler: ne kadarını yakaladı, çıkış olmasaydı ne olurdu\n")
    io = islem_ozeti(islemler, bosluklar)
    w("### Tüm kapanmış işlemler (görüntü verisinden bağımsız)\n")
    w("| Grup | İşlem | Kazanan | Toplam | Ort. sonuç |")
    w("|---|---|---|---|---|")
    for ad, k in (("Veri boşluğundan etkilenmeyen", "bosluksuz"), ("Veri boşluğu boyunca açık kalan", "bosluklu")):
        x = io[k]
        w(f"| {ad} | {x['n']} | {x['kazanan']} | {sayi(x['usdt'], 2, True)} USDT | {yuzde(x['ort_bp'])} |")
    w("\n| Çıkış nedeni (boşluksuz) | İşlem | Kazanan | Ort. sonuç | Ort. kayıtlı brüt MFE |")
    w("|---|---|---|---|---|")
    for k, x in sorted(io["neden"].items(), key=lambda kv: -kv[1]["n"]):
        w(f"| {k} | {x['n']} | {x['kazanan']} | {yuzde(x['ort_bp'])} | {yuzde(x['ort_mfe_bp'])} |")
    kv = io["kari_verdi"]
    w(f"\n**Kâr gördü ama zararla/başabaşta kapandı** (brüt MFE ≥ %0,60, sonuç ≤ 0; boşluksuz): {len(kv)} işlem.\n")
    if kv:
        w("| Varyant | Parite | Giriş (UTC) | Kayıtlı brüt MFE | Sonuç | Çıkış nedeni |")
        w("|---|---|---|---|---|---|")
        for t in kv[:20]:
            w(f"| {t['variant']} | {kisa(t['symbol'])} | {saat(t['entry_ts'])} | {yuzde(t['mfe_bp'])} | "
              f"{yuzde(t['pnl_bp'])} | {t.get('exit_reason')} |")
        w("")
    w("### Görüntü verisiyle örtüşen işlemler\n")
    ia = [r for r in islem_analizi(islemler, goruntuler, bosluklar) if r["kapsam"] != "veri_yok"]
    for r in ia:
        if r["en_iyi_bp"] is None or r["en_iyi_bp"] < YAKALAMA_MIN_BP:
            r["yakalama"] = None
    w(f"Görüntü verisiyle örtüşen kapanmış işlem: {len(ia)} (diğerleri veri kapsamı dışında). "
      f"\"Tutarken en iyi\": giriş fiyatından, tutulan süre içinde (veri varsa) temkinli satışla ulaşılabilecek en iyi "
      f"net sonuç. \"Kayıtlı brüt MFE\": laboratuvarın bid ile tuttuğu en yüksek an (komisyonsuz).\n")
    w("| Varyant | Parite | Giriş (UTC) | Süre | Çıkış nedeni | Sonuç | Giriş dolumu − son fiyat | "
      "Tutarken en iyi | Kayıtlı brüt MFE | Yakalama | 15 dk tutsa | 1 sa tutsa | 4 sa tutsa | Not |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(ia, key=lambda r: (r["entry_ts"], r["variant"])):
        yk = "—" if r["yakalama"] is None else f"%{r['yakalama'] * 100:.0f}"
        notlar = (["boşluk"] if r["bosluk_etkili"] else []) + (["çıkış veri dışında"] if r["kapsam"] == "kismi" else [])
        w(f"| {r['variant']} | {kisa(r['symbol'])} | {saat(r['entry_ts'])} | {(r['exit_ts'] - r['entry_ts']) / DK:.0f} dk | "
          f"{r['exit_reason']} | {yuzde(r['pnl_bp'])} | {yuzde(r['giris_fark_bp'])} | {yuzde(r['en_iyi_bp'])} | "
          f"{yuzde(r.get('mfe_bp'))} | {yk} | "
          f"{yuzde(r['tut_15dk_bp'])} | {yuzde(r['tut_1s_bp'])} | {yuzde(r['tut_4s_bp'])} | {', '.join(notlar)} |")
    w("")
    w("### Çıkış nedeni dağılımı (boşluktan etkilenenler hariç)\n")
    w("| Çıkış nedeni | İşlem | Ort. sonuç | Ort. kayıtlı brüt MFE | Ort. 15 dk tutsa | 15 dk tutmak daha iyi |")
    w("|---|---|---|---|---|---|")
    grp = collections.defaultdict(list)
    for r in ia:
        if not r["bosluk_etkili"]:
            grp[r["exit_reason"]].append(r)
    for k, rs in sorted(grp.items(), key=lambda x: -len(x[1])):
        def ort(a, rs=rs):
            v = [r[a] for r in rs if r.get(a) is not None]
            return sum(v) / len(v) if v else None
        iyi = [r for r in rs if r["tut_15dk_bp"] is not None]
        daha = sum(1 for r in iyi if r["tut_15dk_bp"] > r["pnl_bp"])
        w(f"| {k} | {len(rs)} | {yuzde(ort('pnl_bp'))} | {yuzde(ort('mfe_bp'))} | {yuzde(ort('tut_15dk_bp'))} | "
          f"{daha}/{len(iyi)} |")
    w("")
    ap = acik_pozisyonlar(durum, goruntuler)
    if ap:
        w("### Hâlâ açık pozisyonlar (gerçekleşmemiş; state.json + son görüntü)\n")
        w(f"Kapanmış işlemler yanlı bir örnektir: uzun tutulan kazananlar henüz kapanmadı. Anlık sonuç "
          f"{saat(ap[0]['son_ts'])} UTC görüntüsünden, temkinli satış fiyatıyla ve komisyon düşülerek.\n")
        w("| Varyant | Parite | Giriş (UTC) | Tepe (brüt) | Dip (brüt) | Anlık net | Anlık (50 USDT) |")
        w("|---|---|---|---|---|---|---|")
        for r in sorted(ap, key=lambda r: -(r["anlik_bp"] or -1e9)):
            w(f"| {r['variant']} | {kisa(r['symbol'])} | {saat(r['entry_ts'])} | {yuzde(r['tepe_brut_bp'])} | "
              f"{yuzde(r['dip_brut_bp'])} | {yuzde(r['anlik_bp'])} | {usdt(r['anlik_bp'])} |")
        w("")
    w("## 8. Kâr edilebilirdi ama program şöyle davrandı — otomatik çıkarımlar\n")
    for c in cikarimlar(davranis, ia, varyantlar, ki, va, ap):
        w(f"- {c}")
    w("")
    return "\n".join(L) + "\n"


def cikarimlar(davranis, ia, varyantlar, ki=None, va=None, ap=None):
    """Sayılara dayalı kısa cümleler (betimleme; tek dönem, düşük örnek)."""
    out = []
    n = len(davranis)
    if not n:
        out.append("Bu veri aralığında tanıma uyan fırsat yok.")
    else:
        pot = sum(f["en_iyi_bp"] for f, _ in davranis)
        hic = sum(1 for _, d in davranis if all(x["durum"] != "girdi" for x in d.values()))
        out.append(f"{n} fırsatın {hic}'ine hiçbir varyant girmedi; toplam potansiyel (her birine 50 USDT) {usdt(pot)}.")
        kos = sum(1 for _, d in davranis for x in d.values() if x["durum"] == "kosul")
        hep = sum(1 for _, d in davranis for x in d.values())
        out.append(f"Varyant×fırsat kararlarının {oran(kos / hep)}'inde giriş koşulu fırsat penceresi boyunca hiç "
                   "sağlanmadı: kaçırmanın ana nedeni veto ya da limit değil, giriş tanımı.")
        for v, (g, _e, _vt) in varyantlar.items():
            if g == "R0":
                continue
            c = collections.Counter(d[v]["durum"] for _, d in davranis)
            if c["veto"] >= max(1, n // 3):
                vn = collections.Counter(d[v]["neden"] for _, d in davranis if d[v]["durum"] == "veto").most_common(1)
                out.append(f"{v}: {n} fırsatın {c['veto']}'inde giriş koşulu doğruydu ama veto etti (en sık: {vn[0][0]}).")
            if c["kitap"] >= max(1, n // 4):
                kn = collections.Counter(d[v]["neden"] for _, d in davranis if d[v]["durum"] == "kitap").most_common(1)
                out.append(f"{v}: {c['kitap']} fırsatta koşul doğruydu ama hesap doluydu/bekliyordu (en sık: {kn[0][0]}).")
        gec = [d[v]["gecikme_dk"] for _, d in davranis for v in d if d[v]["durum"] == "girdi"]
        if gec:
            out.append(f"Fırsata girilen {len(gec)} varyant-durumunda giriş, ideal başlangıca göre ortalama "
                       f"{sayi(sum(gec) / len(gec), isaret=True)} dk (eksi = fırsattan önce girip pozisyonda bekliyordu).")
    if ki:
        taban = ki["TUM"]
        for g, k in ki.items():
            if g != "TUM" and k["n"] and taban["pozitif_oran"] is not None:
                out.append(f"{g} koşulu doğruyken maliyeti aşan pay {oran(k['pozitif_oran'])} "
                           f"(taban {oran(taban['pozitif_oran'])}; {k['n']} an, {k['parite']} parite).")
    if va and "spread" in va:
        x = va["spread"]
        out.append(f"Spread vetosu {x['kayit']} benzersiz (parite, an) engelledi; medyan spread "
                   f"{yuzde(x['medyan_spread_bp'], False)}, %{(x['tek_tik_orani'] or 0) * 100:.0f}'i tek fiyat adımı "
                   f"genişliğinde. Bu anların {oran(x['pozitif_oran'])}'inde {UFUK_ADI[15 * DK]} içinde maliyeti aşan an vardı.")
    temiz = [r for r in ia if not r["bosluk_etkili"] and r["tut_15dk_bp"] is not None]
    if temiz:
        daha = sum(1 for r in temiz if r["tut_15dk_bp"] > r["pnl_bp"])
        out.append(f"Alınan {len(temiz)} işlemin {daha}'inde yalnızca 15 dk tutmak, gerçekleşen çıkıştan daha iyi "
                   f"olurdu (karşı-olgusal; tek dönem).")
    pozitif = [r for r in ia if r.get("mfe_bp") is not None]
    if pozitif:
        m = sum(1 for r in pozitif if r["mfe_bp"] >= 20)
        out.append(f"Veriyle örtüşen {len(pozitif)} işlemin yalnız {m}'inde kayıtlı brüt MFE gidiş-dönüş komisyonunu "
                   f"(%0,2) aştı: kapanan işlemlerde sorun çoğunlukla çıkış değil, girişten sonra kâr alanı oluşmaması.")
    fark = [r for r in ia if r.get("giris_fark_bp") is not None]
    if fark:
        buyuk = [r for r in fark if r["giris_fark_bp"] >= 25]
        out.append(f"Veriyle örtüşen {len(fark)} işlemin {len(buyuk)}'inde giriş dolumu o anki son fiyatın en az %0,25 "
                   f"üstünde (bayat ask); bu işlemlerin ortalama sonucu "
                   f"{yuzde(sum(r['pnl_bp'] for r in buyuk) / len(buyuk)) if buyuk else '—'}.")
    if ap:
        kaz = [r for r in ap if r["anlik_bp"] is not None and r["anlik_bp"] > 0]
        if kaz:
            top = sum(r["anlik_bp"] for r in kaz)
            out.append(f"Buna karşılık {len(ap)} açık pozisyonun {len(kaz)}'i şu an kârda (toplam {usdt(top)}); "
                       f"kapanmış işlem istatistikleri kazananları henüz içermiyor.")
    return out


def durum_yukle(yol):
    if not yol or not os.path.exists(yol):
        return None
    with open(yol) as fh:
        return json.load(fh)


def kitap_acik(durum):
    if not durum:
        return None
    return {n: [(sym, p.get("entry_ts", 0)) for sym, p in b.get("positions", {}).items()]
            for n, b in durum.get("books", {}).items()}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m lab.analiz.firsat", description=__doc__.split("\n")[0])
    ap.add_argument("snap_dizini")
    ap.add_argument("trades")
    ap.add_argument("signals")
    ap.add_argument("-o", "--cikti", required=True)
    ap.add_argument("--durum", help="state.json (o an açık pozisyonlar, isteğe bağlı)")
    ap.add_argument("--bosluk", help="gaps.jsonl (veri boşlukları, isteğe bağlı)")
    ap.add_argument("--esik", type=float, default=1.0, help="temiz fırsat eşiği, %% (tanım; ayar değil)")
    ap.add_argument("--ikincil", type=float, default=0.5, help="ikincil (betimleyici) eşik, %%")
    ap.add_argument("--mae", type=float, default=-0.5, help="eşiğe kadar izin verilen en kötü an, %%")
    ap.add_argument("--son-saat", type=float, default=0, help="yalnız son N saatin görüntüleri (0 = hepsi)")
    a = ap.parse_args(argv)
    g = goruntu_yukle(a.snap_dizini)
    if a.son_saat and g:
        g = [x for x in g if x[0] >= g[-1][0] - a.son_saat * 3_600_000]
    md = rapor_uret(g, jsonl_yukle(a.trades), jsonl_yukle(a.signals), durum=durum_yukle(a.durum),
                    bosluklar=jsonl_yukle(a.bosluk), esik_bp=a.esik * 100, mae_sinir_bp=a.mae * 100,
                    ikincil_esik_bp=a.ikincil * 100)
    with open(a.cikti, "w") as fh:
        fh.write(md)
    print(f"rapor yazıldı: {a.cikti} ({len(g)} görüntü)")


if __name__ == "__main__":
    main()
