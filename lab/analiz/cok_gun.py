"""Çok günlü ek analiz (kaçan fırsat analistinin eki): gün gün fırsat sayımı, yakalama/kaçırma, piyasa bağlamı,
fırsat rejimi, rastgele kontrol karşılaştırması, 12-12 hipotezlerinin (H1-H7) kalıp kontrolü ve veri kalitesi.

YALNIZCA ANALİZ. İleri bakış (t anından sonraki fiyatlar) yalnız burada kullanılır; hiçbir strateji kararına girmez,
hiçbir eşik/parametre buradan seçilmez (CLAUDE.md kural 2). Analizde kullanılan "filtresiz G4" ve "genişlik şartlı G3"
gibi tanımlar yalnız betimleme içindir; strateji dosyasına girmez, kayıtlı varyant değildir.

Saf standart kütüphane. Ağ isteği yok, emir yok. bp yalnız kod içinde; rapora % ve USDT yazılır.

Kullanım:
    python -m lab.analiz.cok_gun <snap_dizini> <trades.jsonl> <signals.jsonl> -o <rapor.md>
        [--durum state.json] [--bosluk gaps.jsonl] [--hatalar errors.jsonl]
"""
import argparse
import collections
import math
import statistics
import time

from lab.analiz import firsat as F
from lab.strategies import BROKER, ENTRIES, VARIANTS, f1_veto

DK = F.DK
GENISLIK_COGUNLUK = 0.5     # "çoğunluk" (> %50): 12-12 raporundaki H6 tanımı; ayar değil


# ---------------- yardımcılar ----------------
def gun(ms):
    return time.strftime("%m-%d", time.gmtime(ms / 1000))


def genislik(d):
    """Görüntüdeki paritelerin 5 dk değişimi pozitif olanların oranı (piyasa genişliği)."""
    v = [g.get("change|5") for g in d.values() if g.get("change|5") is not None]
    return sum(1 for x in v if x > 0) / len(v) if v else None


def analiz_ctx(ts, d):
    """firsat._ctx + genişlik (yalnız analiz girişleri için)."""
    c = F._ctx(ts, d)
    c["genislik"] = genislik(d)
    return c


def g4_filtresiz(s, ctx):
    """ANALİZ TANIMI (H5): G4 eksi 4 sa RSI şartı. Strateji değildir."""
    if not F._ok if False else not all(s.get(k) is not None for k in ("close", "BB.lower|15", "RSI|15")):
        return False
    return s["close"] < s["BB.lower|15"] and s["RSI|15"] < 30


def g3_genislik(s, ctx):
    """ANALİZ TANIMI (H6): G3 + paritelerin çoğunluğu (> %50) 5 dk'da pozitif. Strateji değildir."""
    gn = ctx.get("genislik")
    return ENTRIES["G3"](s, ctx) and gn is not None and gn > GENISLIK_COGUNLUK


ANALIZ_GIRISLERI = {"G3": ENTRIES["G3"], "G3+genişlik": g3_genislik, "G4": ENTRIES["G4"],
                    "G4 filtresiz": g4_filtresiz}


def ortalama(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def welch_t(a, b):
    """İki örnek ortalama farkı için Welch t (betimleyici; gözlemler bağımsız değil)."""
    if len(a) < 2 or len(b) < 2:
        return None
    va, vb = statistics.variance(a), statistics.variance(b)
    se = math.sqrt(va / len(a) + vb / len(b))
    return (statistics.mean(a) - statistics.mean(b)) / se if se > 0 else None


# ---------------- 1. fırsat sayımı ----------------
def firsat_sayimi(goruntuler, esikler=(50, 100), ufuklar=(15 * DK, 60 * DK, 240 * DK), mae_sinir_bp=-50):
    """{(gün, eşik_bp, ufuk_ms): {"n": küme sayısı, "tam": tam pencereli}}. Kümeler firsat.firsatlari_bul ile."""
    out = collections.defaultdict(lambda: {"n": 0, "tam": 0})
    for e in esikler:
        for u in ufuklar:
            for f in F.firsatlari_bul(goruntuler, u, e, mae_sinir_bp):
                k = (gun(f["bas_ts"]), e, u)
                out[k]["n"] += 1
                out[k]["tam"] += bool(f["tam"])
    return dict(out)


# ---------------- 2. yakalama / kaçırma ----------------
def birincil_durum(dav):
    """Bir fırsatın tek etiketli sonucu (öncelik: girdi > veto > kitap > koşul)."""
    durumlar = [d for d in dav.values()]
    if any(d["durum"] == "girdi" for d in durumlar):
        return "girdi"
    for tur in ("veto", "kitap", "emir_verildi"):
        n = collections.Counter(d["neden"] for d in durumlar if d["durum"] == tur)
        if n:
            return f"{tur}: {n.most_common(1)[0][0]}"
    return "koşul yok"


def yakalama_ozeti(davranis, varyantlar=None):
    """Gün bazında: fırsat, yakalanan (en az bir varyant girdi), kârla yakalanan, birincil neden dağılımı,
    varyant×fırsat durum dağılımı ve varyant bazında yakalama/koşul-doğru oranları."""
    varyantlar = varyantlar or VARIANTS
    out = {}
    for f, dav in davranis:
        k = gun(f["bas_ts"])
        o = out.setdefault(k, {"n": 0, "yakalanan": 0, "karli": 0, "pot_bp": 0.0, "birincil": collections.Counter(),
                               "durum": collections.Counter(), "varyant": collections.defaultdict(collections.Counter)})
        o["n"] += 1
        o["pot_bp"] += f["en_iyi_bp"]
        o["birincil"][birincil_durum(dav).split(":")[0] if birincil_durum(dav).startswith("koşul")
                      else birincil_durum(dav)] += 1
        girdi = [d for d in dav.values() if d["durum"] == "girdi"]
        o["yakalanan"] += bool(girdi)
        o["karli"] += any(d["islem"]["pnl_bp"] > 0 for d in girdi)
        for v, d in dav.items():
            o["durum"][d["durum"]] += 1
            o["varyant"][v][d["durum"]] += 1
    return out


# ---------------- 3. piyasa bağlamı ----------------
def piyasa_baglami(goruntuler, ust=5):
    """Gün bazında BTC yönü, genişlik ve en çok yükselen/düşen pariteler (o günün ilk → son görüntüsü)."""
    gunler = collections.defaultdict(list)
    for t, d in goruntuler:
        gunler[gun(t)].append((t, d))
    out = {}
    for k, gs in sorted(gunler.items()):
        ilk, son = gs[0][1], gs[-1][1]
        btc = [d.get("BINANCE:BTCUSDT", {}).get("close") for _, d in gs]
        btc = [x for x in btc if x]
        deg = {}
        for sym in son:
            a, b = ilk.get(sym, {}).get("close"), son[sym].get("close")
            if a and b:
                deg[sym] = (b / a - 1) * 1e4
        gn = [genislik(d) for _, d in gs]
        gn = [x for x in gn if x is not None]
        sirali = sorted(deg.items(), key=lambda x: -x[1])
        out[k] = {"bas": gs[0][0], "son": gs[-1][0], "goruntu": len(gs),
                  "btc_bp": (btc[-1] / btc[0] - 1) * 1e4 if len(btc) > 1 else None,
                  "btc_aralik_bp": (max(btc) / min(btc) - 1) * 1e4 if btc else None,
                  "btc_rsi240": son.get("BINANCE:BTCUSDT", {}).get("RSI|240"),
                  "yukselen_orani": sum(1 for x in deg.values() if x > 0) / len(deg) if deg else None,
                  "medyan_bp": statistics.median(deg.values()) if deg else None,
                  "genislik_ort": ortalama(gn), "genislik_min": min(gn) if gn else None,
                  "genislik_max": max(gn) if gn else None,
                  "yukselen": sirali[:ust], "dusen": sirali[::-1][:ust]}
    return out


GENISLIK_KOVALARI = ((0.0, 0.3, "< %30"), (0.3, 0.5, "%30-50"), (0.5, 0.7, "%50-70"), (0.7, 1.01, "≥ %70"))


def kova(x):
    if x is None:
        return "veri yok"
    for lo, hi, ad in GENISLIK_KOVALARI:
        if lo <= x < hi:
            return ad
    return "veri yok"


def firsat_rejimi(adaylar, goruntuler):
    """Fırsatların ideal başlangıcındaki genişlik ve BTC 1 sa yönü; taban = tüm görüntülerin dağılımı."""
    by_ts = dict(goruntuler)
    taban, firsat = collections.Counter(), collections.Counter()
    btc_yon = collections.Counter()
    for _t, d in goruntuler:
        taban[kova(genislik(d))] += 1
    for f in adaylar:
        d = by_ts.get(f["ideal_ts"], {})
        firsat[kova(genislik(d))] += 1
        c = d.get("BINANCE:BTCUSDT", {}).get("change|60")
        btc_yon["veri yok" if c is None else ("BTC 1 sa yukarı" if c > 0 else "BTC 1 sa aşağı/yatay")] += 1
    return {"taban": taban, "firsat": firsat, "btc": btc_yon}


# ---------------- 4. rastgele kontrol karşılaştırması ----------------
def bosluk_etiketi(t, bosluklar):
    """İşlemin içinden geçtiği en uzun veri boşluğu (saat) ya da None."""
    en = None
    for b in bosluklar or []:
        if t["entry_ts"] < b["to"] and t["exit_ts"] > b["from"]:
            sa = (b["to"] - b["from"]) / 3_600_000
            en = sa if en is None else max(en, sa)
    return en


def eslesen_kontrol(v, varyantlar=None):
    """Aynı çıkış, veto ve dolum modeline sahip rastgele (R0) varyant; yoksa None."""
    varyantlar = varyantlar or VARIANTS
    g, e, vt = varyantlar[v]
    if g == "R0":
        return None
    for k, (g2, e2, vt2) in varyantlar.items():
        if g2 == "R0" and e2 == e and vt2 == vt and BROKER(k) == BROKER(v):
            return k
    return None


def _istat(ts):
    p = [t["pnl_bp"] for t in ts]
    return {"n": len(p), "kazanan": sum(1 for t in ts if t.get("pnl", 0) > 0),
            "ort_bp": statistics.mean(p) if p else None, "medyan_bp": statistics.median(p) if p else None,
            "usdt": sum(t.get("pnl", 0) for t in ts),
            "se_bp": statistics.stdev(p) / math.sqrt(len(p)) if len(p) > 1 else None, "_p": p}


def kontrol_karsilastirma(islemler, bosluklar=None, varyantlar=None):
    """Varyant bazında boşluksuz/boşluklu işlem istatistiği ve eş rastgele kontrolle fark (Welch t, betimleyici)."""
    varyantlar = varyantlar or VARIANTS
    by = collections.defaultdict(lambda: {"bosluksuz": [], "bosluklu": []})
    for t in islemler:
        by[t["variant"]]["bosluklu" if bosluk_etiketi(t, bosluklar) else "bosluksuz"].append(t)
    out = {}
    for v in varyantlar:
        x = {k: _istat(by[v][k]) for k in ("bosluksuz", "bosluklu")}
        k = eslesen_kontrol(v, varyantlar)
        x["kontrol"] = k
        if k:
            c = _istat(by[k]["bosluksuz"])
            x["fark_bp"] = (x["bosluksuz"]["ort_bp"] - c["ort_bp"]
                            if x["bosluksuz"]["n"] and c["n"] else None)
            x["t"] = welch_t(x["bosluksuz"]["_p"], c["_p"])
        out[v] = x
    return out


def aile_ozeti(islemler, bosluklar=None, varyantlar=None):
    """Giriş ailesi (G0-G4, R0) bazında boşluksuz işlemler (aynı sinyal birden çok varyantta sayılır)."""
    varyantlar = varyantlar or VARIANTS
    by = collections.defaultdict(list)
    for t in islemler:
        if not bosluk_etiketi(t, bosluklar) and t["variant"] in varyantlar:
            by[varyantlar[t["variant"]][0]].append(t)
    return {g: _istat(ts) for g, ts in sorted(by.items())}


def bosluk_grubu_ozeti(islemler, bosluklar=None, varyantlar=None):
    """Boşluktan etkilenen işlemler, geçtikleri en uzun boşluğa ve sinyal/rastgele ayrımına göre."""
    varyantlar = varyantlar or VARIANTS
    by = collections.defaultdict(list)
    for t in islemler:
        sa = bosluk_etiketi(t, bosluklar)
        if sa is None:
            continue
        grup = "≥ 24 sa" if sa >= 24 else ("1-24 sa" if sa >= 1 else "< 1 sa")
        tur = "rastgele (R0)" if varyantlar.get(t["variant"], ("?",))[0] == "R0" else "sinyal"
        by[(grup, tur)].append(t)
    return {k: _istat(v) for k, v in sorted(by.items())}


# ---------------- 5. hipotez kontrolleri ----------------
def pencerede_dogru(f, goruntuler, fn):
    """Fırsat penceresinde [bas, tepe) analiz girişi fn en az bir kez doğru muydu?"""
    sym = f["sembol"]
    for t, d in goruntuler:
        if f["bas_ts"] <= t < f["tepe_ts"] and sym in d and d[sym].get("ask") and fn(d[sym], analiz_ctx(t, d)):
            return True
    return False


def kosul_isabeti_ek(goruntuler, ufuk_ms, girisler=None, bosluk_ms=60_000):
    """firsat.kosul_isabeti'nin analiz girişleriyle (genişlik bağlamlı) sürümü; 'TUM' taban."""
    girisler = girisler or ANALIZ_GIRISLERI
    ts, alis, satis = F._seriler(goruntuler)
    bir = {g: F._Birikim() for g in (*girisler, "TUM")}
    for bas, son in F.segmentle(ts, bosluk_ms):
        ctxs = [analiz_ctx(ts[i], goruntuler[i][1]) for i in range(bas, son + 1)]
        for sym in alis:
            rs = F.ileri_seri(ts, alis[sym], satis[sym], bas, son, ufuk_ms)
            for i in range(bas, son + 1):
                r = rs[i - bas]
                if r is None:
                    continue
                bir["TUM"].ekle(r, sym)
                g = goruntuler[i][1].get(sym)
                if not g or not g.get("ask"):
                    continue
                for ad, fn in girisler.items():
                    if fn(g, ctxs[i - bas]):
                        bir[ad].ekle(r, sym)
    return {g: b.ozet() for g, b in bir.items()}


def limit_analizi(davranis, kitap):
    """'limit_dolu' kitap engelleri: o anda açık/bekleyen pozisyon sayısı; 5 yuvayla girilebilir miydi?"""
    out = []
    for f, dav in davranis:
        for v, d in dav.items():
            if d["durum"] == "kitap" and d["neden"] == "limit_dolu":
                ts0 = f["ideal_ts"] + d["ilk_dogru_dk"] * DK
                n = kitap.dolu_sayisi(v, ts0)
                out.append({"varyant": v, "sembol": f["sembol"], "ts": ts0, "dolu": n, "bes_yuva_yeter": n < 5,
                            "olasi_veto": d.get("olasi_veto"), "en_iyi_bp": f["en_iyi_bp"]})
    return out


def spread_kapsami(adaylar, goruntuler, sinir_bp=5):
    """Fırsatların ne kadarı F1 spread vetosunun yapısal olarak dışladığı paritelerde?"""
    ys = F.yapisal_spread(goruntuler, sinir_bp)
    tum = {s for _, d in goruntuler for s in d}
    by = collections.Counter(gun(f["bas_ts"]) for f in adaylar if f["sembol"] in ys)
    hep = collections.Counter(gun(f["bas_ts"]) for f in adaylar)
    return {"yapisal": len(ys), "parite": len(tum), "gun_yapisal": by, "gun_hepsi": hep}


def bayat_dolum(ia):
    """Giriş dolumunun o anki son fiyata uzaklığı, dolum modeline göre (B1/B2)."""
    out = {}
    for b in ("B1", "B2"):
        v = [r["giris_fark_bp"] for r in ia if r.get("giris_fark_bp") is not None and BROKER(r["variant"]) == b]
        out[b] = {"n": len(v), "ort_bp": ortalama(v), "buyuk": sum(1 for x in v if x >= 25),
                  "p90_bp": sorted(v)[int(0.9 * (len(v) - 1))] if v else None}
    return out


def b1_b2_ciftleri(islemler, bosluklar=None):
    """Kuralı aynı, dolum modeli farklı çiftler (DENEMELER.md: V13-V18 = V01/V04/V05/V11/V09/V08)."""
    ciftler = (("V01", "V13"), ("V04", "V14"), ("V05", "V15"), ("V11", "V16"), ("V09", "V17"), ("V08", "V18"))
    by = collections.defaultdict(list)
    for t in islemler:
        if not bosluk_etiketi(t, bosluklar):
            by[t["variant"]].append(t["pnl_bp"])
    return [(a, b, len(by[a]), ortalama(by[a]), len(by[b]), ortalama(by[b])) for a, b in ciftler]


def basabas_ozeti(islemler, bosluklar=None):
    """Başabaş çıkışları gün bazında (boşluksuz): adet, kazanan, ort. sonuç, ort. kayıtlı brüt MFE."""
    by = collections.defaultdict(list)
    for t in islemler:
        if t.get("exit_reason") == "basabas" and not bosluk_etiketi(t, bosluklar):
            by[gun(t["entry_ts"])].append(t)
    return {k: {"n": len(v), "kazanan": sum(1 for t in v if t["pnl_bp"] > 0),
                "ort_bp": ortalama([t["pnl_bp"] for t in v]), "mfe_bp": ortalama([t.get("mfe_bp") for t in v]),
                "kari_verdi": sum(1 for t in v if (t.get("mfe_bp") or 0) >= 60 and t["pnl_bp"] <= 0)}
            for k, v in sorted(by.items())}


def tutma_karsi_olgusal(ia):
    """Boşluksuz işlemlerde gerçekleşen sonuç ile 15 dk / 1 sa tutma karşı-olgusalı (yalnız ölçülebilenler)."""
    out = {}
    for ad, alan in (("15 dk", "tut_15dk_bp"), ("1 sa", "tut_1s_bp"), ("4 sa", "tut_4s_bp")):
        for tur in ("sinyal", "rastgele (R0)"):
            rs = [r for r in ia if not r["bosluk_etkili"] and r.get(alan) is not None
                  and (VARIANTS.get(r["variant"], ("?",))[0] == "R0") == (tur != "sinyal")]
            out[(ad, tur)] = {"n": len(rs), "gercek_bp": ortalama([r["pnl_bp"] for r in rs]),
                              "tutsa_bp": ortalama([r[alan] for r in rs]),
                              "daha_iyi": sum(1 for r in rs if r[alan] > r["pnl_bp"])}
    return out


# ---------------- 6. veri kalitesi ----------------
def tazelik(goruntuler, alanlar=("close", "bid", "ask"), bosluk_ms=60_000):
    """Her alan için: ardışık 10 sn adımlarında değişme payı ve değerin yaşı (son değişimden beri geçen süre)
    dağılımı (saniye). Yaş, parça başında ilk değişim görülene kadar sayılmaz (sansürlü)."""
    ts = [t for t, _ in goruntuler]
    out = {}
    for alan in alanlar:
        degisti = adim = 0
        yaslar = []
        parite_pay = []
        semboller = sorted({s for _, d in goruntuler for s in d})
        for sym in semboller:
            pd = pa = 0
            for bas, son in F.segmentle(ts, bosluk_ms):
                son_deg = None
                onceki = goruntuler[bas][1].get(sym, {}).get(alan)
                for i in range(bas + 1, son + 1):
                    v = goruntuler[i][1].get(sym, {}).get(alan)
                    if v is None or onceki is None:
                        onceki = v
                        continue
                    adim += 1
                    pa += 1
                    if v != onceki:
                        degisti += 1
                        pd += 1
                        son_deg = ts[i]
                    if son_deg is not None:
                        yaslar.append((ts[i] - son_deg) / 1000)
                    onceki = v
            if pa:
                parite_pay.append(pd / pa)
        yaslar.sort()
        parite_pay.sort()

        def q(v, p):
            return v[int(p * (len(v) - 1))] if v else None
        out[alan] = {"adim": adim, "degisme_payi": degisti / adim if adim else None,
                     "yas_medyan_sn": q(yaslar, 0.5), "yas_p90_sn": q(yaslar, 0.9), "yas_p99_sn": q(yaslar, 0.99),
                     "parite_pay_p10": q(parite_pay, 0.1), "parite_pay_medyan": q(parite_pay, 0.5),
                     "parite_pay_p90": q(parite_pay, 0.9)}
    return out


def aralik_dagilimi(goruntuler, bosluk_ms=60_000):
    """Parça içi görüntü aralıkları (sn) sayımı."""
    ts = [t for t, _ in goruntuler]
    return collections.Counter(round((b - a) / 1000) for a, b in zip(ts, ts[1:]) if b - a <= bosluk_ms)


def hata_turu(err):
    e = err.lower()
    if "_ssl" in e or "handshake" in e:
        return "TLS el sıkışma zaman aşımı"
    if "nodename" in e or "servname" in e:
        return "DNS çözümleme hatası"
    if "tunnel" in e:
        return "vekil tüneli hatası"
    if "refused" in e or "errno 61" in e or "errno 111" in e:
        return "bağlantı reddi"
    if "timed out" in e or "timeout" in e:
        return "okuma zaman aşımı"
    if "errno 51" in e or "unreachable" in e:
        return "ağa ulaşılamıyor"
    return "diğer"


def bosluk_nedenleri(bosluklar, hatalar):
    """Her veri boşluğu için errors.jsonl'daki hata türleri ve saatlik hata yoğunluğu.
    Süreç ağ hatasıyla çalışıyorsa her denemede (≈ 10-40 sn) hata yazar: saatte ≈ 90-360 kayıt. Saatte ≈ 1 kayıt,
    sürecin çoğunlukla askıda (bilgisayar uykuda) olduğunu düşündürür (çıkarım, doğrulanmadı)."""
    out = []
    for b in bosluklar or []:
        hs = [h for h in hatalar if b["from"] - 15_000 <= h["ts"] <= b["to"] + 15_000]
        sa = (b["to"] - b["from"]) / 3_600_000
        saatlik = collections.Counter(int((h["ts"] - b["from"]) // 3_600_000) for h in hs)
        seyrek = sum(1 for k in range(int(sa)) if saatlik.get(k, 0) <= 3)
        out.append({"from": b["from"], "to": b["to"], "saat": sa, "hata": len(hs),
                    "turler": collections.Counter(hata_turu(h.get("err", "")) for h in hs),
                    "saatte": len(hs) / sa if sa > 0 else None, "seyrek_saat": seyrek,
                    "son_yogun": max((h["ts"] for h in hs if saatlik[int((h["ts"] - b["from"]) // 3_600_000)] > 3),
                                     default=None)})
    return out


# ---------------- rapor ----------------
def _y(bp, isaret=True):
    return F.yuzde(bp, isaret)


def rapor_uret(goruntuler, islemler, sinyaller, durum=None, bosluklar=None, hatalar=None, varyantlar=None):
    varyantlar = varyantlar or VARIANTS
    bosluklar = bosluklar or []
    ts = [t for t, _ in goruntuler]
    if not ts:
        return "# Çok günlü ek analiz\n\nGörüntü verisi yok.\n"
    t0, t1 = ts[0], ts[-1]
    sinyaller = [r for r in sinyaller if t0 - DK <= r["ts"] <= t1 + DK]
    sig = F.sinyal_indeksi(sinyaller)
    kitap = F.Kitap(islemler, F.kitap_acik(durum))
    for t in islemler:
        t["_bosluk"] = bosluk_etiketi(t, bosluklar) is not None
    adaylar = F.aday_firsatlar(goruntuler)
    davranis = [(f, F.program_davranisi(f, goruntuler, varyantlar, sig, kitap)) for f in adaylar]
    gunler = sorted({gun(t) for t in ts})
    L = []
    w = L.append
    w("# Çok günlü ek analiz (otomatik)\n")
    w(f"Üretildi: {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}. Veri: {len(ts)} görüntü, "
      f"{F.saat(t0)} – {F.saat(t1)} UTC, günler: {', '.join(gunler)}.\n")
    w("> **İleri bakış yalnız analizde.** Bu bölümdeki fırsatlar ve karşı-olgusallar geleceğe bakılarak bulunur; "
      "hiçbir sayı strateji kararına/parametresine girmez. \"G4 filtresiz\" ve \"G3+genişlik\" yalnız betimleyici "
      "analiz tanımlarıdır, kayıtlı varyant değildir.\n")

    # A. fırsat sayımı
    w("## A. Gün gün fırsat sayısı (küme)\n")
    fs = firsat_sayimi(goruntuler)
    w("| Gün | Görüntü | ≥ %0,5 / 15 dk | ≥ %0,5 / 1 sa | ≥ %0,5 / 4 sa | ≥ %1 / 15 dk | ≥ %1 / 1 sa | ≥ %1 / 4 sa |")
    w("|---|---|---|---|---|---|---|---|")
    say_g = collections.Counter(gun(t) for t in ts)
    for k in [*gunler, "Toplam"]:
        hucre = []
        for e in (50, 100):
            for u in (15 * DK, 60 * DK, 240 * DK):
                if k == "Toplam":
                    n = sum(v["n"] for (g, e2, u2), v in fs.items() if e2 == e and u2 == u)
                    tm = sum(v["tam"] for (g, e2, u2), v in fs.items() if e2 == e and u2 == u)
                else:
                    x = fs.get((k, e, u), {"n": 0, "tam": 0})
                    n, tm = x["n"], x["tam"]
                hucre.append(f"{n} ({tm} tam)")
        w(f"| {k} | {say_g[k] if k != 'Toplam' else len(ts)} | " + " | ".join(hucre) + " |")
    w("\nTanım: temiz fırsat (eşiğe kadar en kötü an ≥ %−0,5), aynı hareket tek küme. \"tam\" = ufuk boyunca veri "
      "kesintisiz. En uzun kesintisiz parça 97 dk olduğundan 4 sa ufku hiçbir zaman tam değildir.\n")

    # B. yakalama
    w("## B. Yakalanan / kaçan (örnek kümesi: A 15 dk + A 1 sa + B ≥ %0,5 15 dk, çakışanlar tek)\n")
    yo = yakalama_ozeti(davranis, varyantlar)
    w("| Gün | Fırsat | En az bir varyant girdi | Kârla kapanan/duran giriş | Hiç girilmedi | Toplam potansiyel "
      "(50 USDT) |")
    w("|---|---|---|---|---|---|")
    top = collections.Counter()
    for k, o in sorted(yo.items()):
        w(f"| {k} | {o['n']} | {o['yakalanan']} | {o['karli']} | {o['n'] - o['yakalanan']} | {F.usdt(o['pot_bp'])} |")
        top.update(n=o["n"], y=o["yakalanan"], k=o["karli"])
    w(f"| Toplam | {top['n']} | {top['y']} | {top['k']} | {top['n'] - top['y']} | "
      f"{F.usdt(sum(o['pot_bp'] for o in yo.values()))} |\n")
    w("Birincil kaçırma nedeni (fırsat başına tek etiket; öncelik girdi > veto > kitap > koşul):\n")
    tum_neden = collections.Counter()
    for o in yo.values():
        tum_neden.update(o["birincil"])
    w("| Neden | " + " | ".join(sorted(yo)) + " | Toplam |")
    w("|---|" + "---|" * (len(yo) + 1))
    for n, c in tum_neden.most_common():
        w(f"| {n} | " + " | ".join(str(yo[k]["birincil"][n]) for k in sorted(yo)) + f" | {c} |")
    w("")
    w("Varyant×fırsat kararları (durum dağılımı):\n")
    w("| Gün | girdi | veto | kitap | koşul yok | rastgele tetiklenmedi |")
    w("|---|---|---|---|---|---|")
    for k, o in sorted(yo.items()):
        d = o["durum"]
        hep = sum(d.values())
        w(f"| {k} | " + " | ".join(F.oran(d[x] / hep) for x in ("girdi", "veto", "kitap", "kosul", "rastgele")) + " |")
    w("")
    w("Varyant bazında: girdi / koşul doğru (girdi + veto + kitap) / fırsat, gün gün:\n")
    w("| Varyant | Aile | " + " | ".join(sorted(yo)) + " | Toplam girdi | Toplam koşul doğru |")
    w("|---|---|" + "---|" * (len(yo) + 2))
    for v, (g, e, vt) in varyantlar.items():
        hucre, tg, td, tn = [], 0, 0, 0
        for k in sorted(yo):
            c = yo[k]["varyant"][v]
            n = yo[k]["n"]
            dg = c["girdi"] + c["veto"] + c["kitap"]
            hucre.append(f"{c['girdi']}/{dg}/{n}")
            tg, td, tn = tg + c["girdi"], td + dg, tn + n
        w(f"| {v} | {g}/{e}/{'veto' if vt else '—'}/{BROKER(v)} | " + " | ".join(hucre)
          + f" | {F.oran(tg / tn)} | {F.oran(td / tn)} |")
    w("")

    # C. piyasa bağlamı
    w("## C. Piyasa bağlamı (gün bazında, o günün ilk → son görüntüsü)\n")
    pb = piyasa_baglami(goruntuler)
    w("| Gün | Kapsam (UTC) | BTC değişim | BTC aralık | BTC RSI 4s (son) | Yükselen parite | Medyan parite | "
      "Ort. genişlik (5 dk) | Genişlik min–maks |")
    w("|---|---|---|---|---|---|---|---|---|")
    for k, x in pb.items():
        w(f"| {k} | {F.saat(x['bas'])[6:]} – {F.saat(x['son'])[6:]} | {_y(x['btc_bp'])} | {_y(x['btc_aralik_bp'], False)} | "
          f"{(x['btc_rsi240'] or 0):.0f} | {F.oran(x['yukselen_orani'])} | {_y(x['medyan_bp'])} | "
          f"{F.oran(x['genislik_ort'])} | {F.oran(x['genislik_min'])}–{F.oran(x['genislik_max'])} |")
    w("")
    for k, x in pb.items():
        w(f"- **{k}** en çok yükselen: " + ", ".join(f"{F.kisa(s)} {_y(v)}" for s, v in x["yukselen"])
          + "; en çok düşen: " + ", ".join(f"{F.kisa(s)} {_y(v)}" for s, v in x["dusen"]) + ".")
    w("")
    fr = firsat_rejimi(adaylar, goruntuler)
    w("Fırsatların ideal başlangıcındaki piyasa genişliği (paritelerin 5 dk değişimi pozitif olanların oranı):\n")
    w("| Genişlik | Tüm görüntülerin payı | Fırsatların payı | Fırsat sayısı |")
    w("|---|---|---|---|")
    nt, nf = sum(fr["taban"].values()), sum(fr["firsat"].values())
    for _lo, _hi, ad in GENISLIK_KOVALARI:
        w(f"| {ad} | {F.oran(fr['taban'][ad] / nt)} | {F.oran(fr['firsat'][ad] / nf) if nf else '—'} | "
          f"{fr['firsat'][ad]} |")
    w(f"\nBTC 1 sa yönü (fırsat başında): {dict(fr['btc'])}.\n")

    # D. kontrol karşılaştırması
    w("## D. Bilgi tabanlı varyantlar ve rastgele kontroller (tüm kapanmış işlemler, trades.jsonl)\n")
    kk = kontrol_karsilastirma(islemler, bosluklar, varyantlar)
    w("| Varyant | Aile | Boşluksuz işlem | Kazanan | Ort. sonuç (± st. hata) | Toplam | Eş kontrol | Kontrol ort. | "
      "Fark | Welch t | Boşluklu işlem | Boşluklu ort. |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for v, x in kk.items():
        b, bl = x["bosluksuz"], x["bosluklu"]
        k = x["kontrol"]
        ko = kk[k]["bosluksuz"]["ort_bp"] if k else None
        g, e, vt = varyantlar[v]
        se = f" (± {_y(b['se_bp'], False)})" if b["se_bp"] is not None else ""
        tt = x.get("t")
        w(f"| {v} | {g}/{e}/{'veto' if vt else '—'}/{BROKER(v)} | {b['n']} | {b['kazanan']} | {_y(b['ort_bp'])}{se} | "
          f"{F.sayi(b['usdt'], 2, True)} USDT | {k or '—'} | {_y(ko)} | {_y(x.get('fark_bp'))} | "
          f"{'—' if tt is None else F.sayi(tt, 1, True)} | {bl['n']} | {_y(bl['ort_bp'])} |")
    w("\nEş kontrol: aynı çıkış, veto ve dolum modeline sahip R0 varyantı (E5/E6/E7/E8 için eş kontrol yok). "
      "Welch t betimleyicidir: aynı sinyal birden çok varyantta tekrar eder, işlemler bağımsız değildir.\n")
    w("| Giriş ailesi (boşluksuz, tüm varyantlar birlikte) | İşlem | Kazanan | Ort. sonuç | Medyan | Toplam |")
    w("|---|---|---|---|---|---|")
    for g, x in aile_ozeti(islemler, bosluklar, varyantlar).items():
        w(f"| {g} | {x['n']} | {x['kazanan']} | {_y(x['ort_bp'])} | {_y(x['medyan_bp'])} | "
          f"{F.sayi(x['usdt'], 2, True)} USDT |")
    w("\n| Boşluktan etkilenen işlemler (geçtiği en uzun boşluk) | Tür | İşlem | Kazanan | Ort. sonuç | Toplam |")
    w("|---|---|---|---|---|---|")
    for (grp, tur), x in bosluk_grubu_ozeti(islemler, bosluklar, varyantlar).items():
        w(f"| {grp} | {tur} | {x['n']} | {x['kazanan']} | {_y(x['ort_bp'])} | {F.sayi(x['usdt'], 2, True)} USDT |")
    w("")

    # E. hipotezler
    w("## E. 12-12 hipotezlerinin kalıp kontrolü (betimleme)\n")
    sk = spread_kapsami(adaylar, goruntuler)
    w(f"**H1 spread:** F1 sınırını en dar anında bile aşan parite {sk['yapisal']} / {sk['parite']}. Bu paritelerdeki "
      "fırsat payı gün gün: " + ", ".join(f"{k} {sk['gun_yapisal'][k]}/{sk['gun_hepsi'][k]}" for k in sorted(sk["gun_hepsi"]))
      + ".")
    sv = collections.Counter()
    for f, dav in davranis:
        if any(d["durum"] == "veto" and d["neden"] == "spread" and varyantlar[v][0] != "R0" for v, d in dav.items()):
            sv[gun(f["bas_ts"])] += 1
    w(f"Bilgi tabanlı bir varyantın koşulu doğruyken spread vetosuna takılan fırsat: {dict(sorted(sv.items()))}.\n")
    va = {}
    for k in gunler:
        gk = [x for x in goruntuler if gun(x[0]) == k]
        sk_ = [r for r in sinyaller if gun(r["ts"]) == k]
        va[k] = F.veto_analizi(sk_, gk, 15 * DK)
    w("| Gün | Karar | Benzersiz (parite, an) | 15 dk içinde maliyeti aşan pay | ≥ %0,5 pay | 15 dk sonunda ort. |")
    w("|---|---|---|---|---|---|")
    for k in gunler:
        for kr in ("spread", "girdi", "asya_gecesi", "btc_sok"):
            x = va[k].get(kr)
            if x:
                w(f"| {k} | {kr} | {x['kayit']} | {F.oran(x['pozitif_oran'])} | {F.oran(x['yarim_oran'])} | "
                  f"{_y(x['ort_son_bp'])} |")
    w("")
    w("**H2 başabaş:** başabaş çıkışları (boşluksuz), giriş gününe göre:\n")
    w("| Giriş günü | Başabaş çıkışı | Kazanan | Ort. sonuç | Ort. kayıtlı brüt MFE | MFE ≥ %0,6 iken ≤ 0 kapanan |")
    w("|---|---|---|---|---|---|")
    for k, x in basabas_ozeti(islemler, bosluklar).items():
        w(f"| {k} | {x['n']} | {x['kazanan']} | {_y(x['ort_bp'])} | {_y(x['mfe_bp'])} | {x['kari_verdi']} |")
    w("")
    ia = [r for r in F.islem_analizi(islemler, goruntuler, bosluklar) if r["kapsam"] != "veri_yok"]
    w("**H3 tutma süresi:** boşluksuz, görüntüyle ölçülebilen işlemlerde gerçekleşen sonuç ve sabit süre tutma "
      "karşı-olgusalı (yalnız ölçülebilenler):\n")
    w("| Ufuk | Tür | İşlem | Gerçekleşen ort. | Tutsaydı ort. | Tutmak daha iyi |")
    w("|---|---|---|---|---|---|")
    for (u, tur), x in tutma_karsi_olgusal(ia).items():
        w(f"| {u} | {tur} | {x['n']} | {_y(x['gercek_bp'])} | {_y(x['tutsa_bp'])} | {x['daha_iyi']}/{x['n']} |")
    w("")
    w("**H4 bayat dolum:** giriş dolumunun o anki son fiyata uzaklığı (görüntüyle örtüşen işlemler):\n")
    w("| Dolum | İşlem | Ort. fark | %90'lık dilim | ≥ %0,25 olan |")
    w("|---|---|---|---|---|")
    for b, x in bayat_dolum(ia).items():
        w(f"| {b} | {x['n']} | {_y(x['ort_bp'])} | {_y(x['p90_bp'])} | {x['buyuk']} |")
    w("\n| Çift (aynı kural) | B1 işlem | B1 ort. | B2 işlem | B2 ort. |")
    w("|---|---|---|---|---|")
    for a, b, na, oa, nb, ob in b1_b2_ciftleri(islemler, bosluklar):
        w(f"| {a} / {b} | {na} | {_y(oa)} | {nb} | {_y(ob)} |")
    w("")
    w("**H5 / H6:** analiz girişlerinin 15 dk ileri bakış özeti (betimleme):\n")
    ki = kosul_isabeti_ek(goruntuler, 15 * DK)
    w("| Analiz girişi | (Parite, an) | Parite | Maliyeti aşan pay | ≥ %0,5 pay | 15 dk sonunda ort. |")
    w("|---|---|---|---|---|---|")
    for g, x in ki.items():
        w(f"| {'Tüm anlar (taban)' if g == 'TUM' else g} | {x['n']} | {x['parite']} | {F.oran(x['pozitif_oran'])} | "
          f"{F.oran(x['yarim_oran'])} | {_y(x['ort_son_bp'])} |")
    h5 = [(f, pencerede_dogru(f, goruntuler, g4_filtresiz), pencerede_dogru(f, goruntuler, ENTRIES["G4"]))
          for f, _ in davranis]
    yalniz = [f for f, a, b in h5 if a and not b]
    w(f"\nFırsat penceresinde \"G4 filtresiz\" doğru: {sum(1 for _, a, _b in h5 if a)} / {len(h5)}; mevcut G4 doğru: "
      f"{sum(1 for *_x, b in h5 if b)}; yalnız 4 sa RSI şartı yüzünden kapalı kalan: {len(yalniz)}"
      + (" (" + ", ".join(f"{F.kisa(f['sembol'])} {F.saat(f['ideal_ts'])} {_y(f['en_iyi_bp'])}" for f in yalniz) + ")"
         if yalniz else "") + ".")
    h6 = [(f, pencerede_dogru(f, goruntuler, g3_genislik), pencerede_dogru(f, goruntuler, ENTRIES["G3"]))
          for f, _ in davranis]
    w(f"Fırsat penceresinde G3 doğru: {sum(1 for *_x, b in h6 if b)} / {len(h6)}; G3+genişlik doğru: "
      f"{sum(1 for _, a, _b in h6 if a)}.\n")
    la = limit_analizi(davranis, kitap)
    w(f"**H7 pozisyon limiti:** koşul doğruyken 'limit_dolu' engeli {len(la)} varyant×fırsat; bunların "
      f"{sum(1 for x in la if x['bes_yuva_yeter'])}'inde o an dolu yuva < 5 (5 yuvayla girilebilirdi).\n")
    if la:
        w("| Varyant | Parite | Engel anı (UTC) | Dolu yuva | 5 yuva yeterdi | Fırsat |")
        w("|---|---|---|---|---|---|")
        for x in sorted(la, key=lambda x: x["ts"]):
            w(f"| {x['varyant']} | {F.kisa(x['sembol'])} | {F.saat(x['ts'])} | {x['dolu']} | "
              f"{'evet' if x['bes_yuva_yeter'] else 'hayır'} | {_y(x['en_iyi_bp'])} |")
        w("")

    # F. veri kalitesi
    w("## F. Veri kalitesi\n")
    ad = aralik_dagilimi(goruntuler)
    w(f"Parça içi görüntü aralığı (sn → adet): {dict(ad.most_common(6))}.\n")
    w("| Veri boşluğu (UTC) | Süre | errors.jsonl kaydı | Saatte | Hata türleri | ≤ 3 kayıtlı (sessiz) saat | "
      "Son yoğun hata |")
    w("|---|---|---|---|---|---|---|")
    for x in bosluk_nedenleri(bosluklar, hatalar or []):
        w(f"| {F.saat(x['from'])} – {F.saat(x['to'])} | {F.sayi(x['saat'], 1)} sa | {x['hata']} | "
          f"{F.sayi(x['saatte'] or 0, 0)} | " + ", ".join(f"{k} {n}" for k, n in x["turler"].most_common(3))
          + f" | {x['seyrek_saat']} | {F.saat(x['son_yogun']) if x['son_yogun'] else '—'} |")
    w("")
    w("| Alan | 10 sn adım | Değişme payı | Değer yaşı medyan | %90 | %99 | Parite başına değişme payı (%10 / medyan / %90) |")
    w("|---|---|---|---|---|---|---|")
    for a, x in tazelik(goruntuler).items():
        w(f"| {a} | {x['adim']} | {F.oran(x['degisme_payi'])} | {x['yas_medyan_sn']:.0f} sn | {x['yas_p90_sn']:.0f} sn | "
          f"{x['yas_p99_sn']:.0f} sn | {F.oran(x['parite_pay_p10'])} / {F.oran(x['parite_pay_medyan'])} / "
          f"{F.oran(x['parite_pay_p90'])} |")
    w("\nDeğer yaşı: her görüntüde alanın son değişiminden beri geçen süre (parça başında ilk değişime kadar "
      "sayılmaz). Değişmeyen değer, fiyat hareket etmediği için de olabilir; düşük fiyatlı paritelerde fiyat adımı "
      "büyük olduğundan doğal olarak daha seyrek değişir.\n")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m lab.analiz.cok_gun", description=__doc__.split("\n")[0])
    ap.add_argument("snap_dizini")
    ap.add_argument("trades")
    ap.add_argument("signals")
    ap.add_argument("-o", "--cikti", required=True)
    ap.add_argument("--durum")
    ap.add_argument("--bosluk")
    ap.add_argument("--hatalar")
    a = ap.parse_args(argv)
    g = F.goruntu_yukle(a.snap_dizini)
    md = rapor_uret(g, F.jsonl_yukle(a.trades), F.jsonl_yukle(a.signals), durum=F.durum_yukle(a.durum),
                    bosluklar=F.jsonl_yukle(a.bosluk), hatalar=F.jsonl_yukle(a.hatalar))
    with open(a.cikti, "w") as fh:
        fh.write(md)
    print(f"rapor yazıldı: {a.cikti} ({len(g)} görüntü)")


if __name__ == "__main__":
    main()
