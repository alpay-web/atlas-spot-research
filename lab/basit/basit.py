"""Basit kurallar ailesi (KARARLAR 2026-12-16 madde 3): günde bir karar, gün-hafta tutma, eşli rastgele kontrol.

Saf Python stdlib. Gerçek emir yok; yalnız TradingView tarayıcısının günlük alanlarını okur (ısınma gerekmez).
Kurallar ve sabitler BASIT.md'de; bir kez DENEMELER.md'ye yazıldıktan sonra değiştirilmez (değişiklik = yeni varyant).

Bileşenler
- kt1_karar: KT1 mutlak trend (konsey tablosu): aday = 30 g getirisi > 0; ilk 5 eşit dilim; BTC 30 g ≤ 0 ise yeni giriş yok;
  en az 7 gün tut; sonra aday ve ilk 10'daysa kal, değilse çık; günlük bakışta -%20 felaket çıkışı. ters=True -> E1.
- eslesik_rastgele: KT1-R / E1-R. Aynı gün, kuralın tuttuğu SAYIDA pozisyon; seçim evrenden rastgele; aynı tutma/çıkış takvimi.
- SepetDefteri: dilim başına 50 USDT, B2 dolum (kotasyon yenilenmeden ya da 180 sn dolmadan dolum yok; alış max(ask, close),
  satış min(bid, close)), komisyon %0,1/taraf.
- UfukMerdiveni (KT5): günde 4 rastgele giriş, her girişe 1 sa / 4 sa / 24 sa / 7 g sabit çıkış; stop yok.
- AlTut: pasif kıyas sepetleri (gölge).
- BasitAile: hepsini tek `gozle(ts, snaps)` çağrısıyla yürüten orkestra; durum JSON'a yazılabilir.
- İstatistik: eşli fark, en büyük düşüş, rastgele kontrol popülasyonuna göre yüzdelik.
"""
import itertools
import math
import random
import statistics

FEE = 0.001                 # her yönde %0,1 (lab/broker.py ile aynı)
B2_BEKLEME_MS = 180_000     # lab/broker.py BookB2.MAX_WAIT_MS ile aynı
DILIM = 50.0                # USDT; KT taslaklarının ortak koşulu
ASGARI_EMIR = 5.0           # USDT; Binance spot asgari emir tutarı (yalnız E2 yeniden dengelemesinde etkili)
GAP_MS = 60_000             # lab/run.py ile aynı: bu kadar görüntü gelmezse "kesinti"
GUN_MS = 86_400_000
KARAR_DK = 10               # günlük karar 00:10 UTC (günlük mum 00:00 UTC'de kapanır)
BTC, ETH = "BINANCE:BTCUSDT", "BINANCE:ETHUSDT"
MALIYET_GIDIS_DONUS = 0.0027  # konsey: komisyon + spread ~%0,27 (KT5 oran paydası)

# Gereken TradingView alanları (zaman dilimsiz = günlük). 2026-12-15 18:00 UTC canlı sorguda sayı döndüğü doğrulandı.
# Perf.1M: son ~1 ay (takvim ayı değil; change|1M = ay mumu başından ve farklı). 30 gün mü, 4 hafta mı: [doğrulanmadı].
BASIT_ALANLAR = ["close", "bid", "ask", "Perf.1M", "ATR"]

KT1_K, KT1_H, KT1_MIN_GUN, KT1_FELAKET = 5, 10, 7, -0.20
E2_HEDEF = 0.03             # E2: günlük ATR/fiyat hedefi %3 (yuvarlak; ~yıllık %30 oynaklık hedefinin karşılığı)


# ---------------- yardımcılar ----------------
def _f(s, k):
    v = (s or {}).get(k)
    if v is None or isinstance(v, bool):
        return None
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def gecerli(s):
    """bid, ask, close pozitif mi (veri yoksa giriş yok)."""
    return all((_f(s, k) or 0) > 0 for k in ("bid", "ask", "close"))


def alis_fiyati(s):
    return max(_f(s, "ask"), _f(s, "close"))


def satis_fiyati(s):
    return min(_f(s, "bid"), _f(s, "close"))


def gun_no(ts):
    return ts // GUN_MS


def hafta_no(gun):
    """ISO haftası (Pazartesi başlar). 1970-01-01 Perşembe = gün 0, ilk Pazartesi = gün 4."""
    return (gun + 3) // 7


class KararSaati:
    """Her UTC gününde 00:10'dan sonraki ilk görüntüde bir kez karar. Lab o saatte kapalıysa gün içindeki ilk görüntüde
    (gecikme kaydedilir). Hiç görüntü gelmeyen gün "kaçan karar" sayılır."""

    def __init__(self, dakika=KARAR_DK, son_gun=None):
        self.dakika = dakika
        self.son_gun = son_gun

    def kontrol(self, ts):
        g = gun_no(ts)
        if ts - g * GUN_MS < self.dakika * 60_000:
            return None
        if self.son_gun is not None and g <= self.son_gun:
            return None
        kacan = 0 if self.son_gun is None else g - self.son_gun - 1
        self.son_gun = g
        return g, kacan, ts - (g * GUN_MS + self.dakika * 60_000)


# ---------------- kurallar (saf fonksiyonlar) ----------------
def kt1_karar(snaps, tutulan, gun, evren, K=KT1_K, H=KT1_H, min_gun=KT1_MIN_GUN, felaket=KT1_FELAKET,
              ters=False, kapi=BTC):
    """tutulan: {sembol: (giris_gun, getiri | None)}. Döner: {"kal", "cik": [(sembol, neden)], "gir", "kapi", "aday"}.
    ters=False: KT1 (30 g getirisi > 0, büyükten küçüğe). ters=True: E1 (30 g getirisi < 0, en kötüden). kapi=None: kapı yok."""
    r = {}
    for s in evren:
        sn = snaps.get(s)
        v = _f(sn, "Perf.1M")
        if v is not None and gecerli(sn):
            r[s] = v
    if ters:
        aday = sorted((s for s in r if r[s] < 0), key=lambda s: (r[s], s))
    else:
        aday = sorted((s for s in r if r[s] > 0), key=lambda s: (-r[s], s))
    sira = {s: i for i, s in enumerate(aday)}
    acik = True if kapi is None else (r.get(kapi) is not None and r[kapi] > 0)
    kal, cik = [], []
    for s, (gg, getiri) in sorted(tutulan.items()):
        if getiri is not None and getiri <= felaket:
            cik.append((s, "felaket"))
        elif gun - gg < min_gun or s not in r or sira.get(s, H) < H:   # asgari tutma | veri yok (tutulur) | ilk H
            kal.append(s)
        else:
            cik.append((s, "trend_bitti"))
    cikan = {s for s, _ in cik}
    gir = []
    if acik:
        for s in aday[:K]:
            if len(kal) + len(gir) >= K:
                break
            if s not in tutulan and s not in cikan:
                gir.append(s)
    return {"kal": kal, "cik": cik, "gir": gir, "kapi": acik, "aday": aday}


def eslesik_rastgele(hedef_n, tutulan, gun, havuz, rng, min_gun=KT1_MIN_GUN, felaket=KT1_FELAKET):
    """Eşli rastgele kontrol: karar sonrası pozisyon sayısını kuralınkine (hedef_n) eşitler.
    Önce felaket çıkışı (aynı mekanik kural), fazlaysa en az min_gun tutulmuşlardan rastgele çık, eksikse havuzdan
    (tutulmayan, verisi geçerli) rastgele gir. Döner (kal, cik, gir)."""
    kal, cik = [], []
    for s, (_gg, getiri) in sorted(tutulan.items()):
        if getiri is not None and getiri <= felaket:
            cik.append((s, "felaket"))
        else:
            kal.append(s)
    fazla = len(kal) - hedef_n
    if fazla > 0:
        uygun = [s for s in kal if gun - tutulan[s][0] >= min_gun]
        for s in sorted(rng.sample(uygun, min(fazla, len(uygun)))):
            kal.remove(s)
            cik.append((s, "eslesme"))
    gir = []
    eksik = hedef_n - len(kal)
    if eksik > 0:
        cikan = {s for s, _ in cik}
        aday = [s for s in sorted(havuz) if s not in tutulan and s not in cikan]
        gir = rng.sample(aday, min(eksik, len(aday)))
    return kal, cik, gir


def e2_agirlik(s, hedef=E2_HEDEF):
    """E2 oynaklık hedefi: ağırlık = min(1, hedef / (günlük ATR14 / fiyat)). Veri yoksa None."""
    atr, c = _f(s, "ATR"), _f(s, "close")
    if not atr or not c or atr <= 0 or c <= 0:
        return None
    return min(1.0, hedef / (atr / c))


# ---------------- mevcut arayüz uyarlayıcıları (lab/strategies.py imzası) ----------------
def g_mutlak_trend(s, ctx):
    """ENTRIES imzası. Yalnız günlük karar görüntüsünde (ctx["basit_karar"] True) ve 30 g getirisi > 0 ve BTC'ninki > 0 ise.
    Evren BTC/ETH ile sınırlanır ve Book.max_open ≥ 2 ise KT1b ile aynıdır (2 paritede sıralama ve ilk 10 bağlayıcı değil)."""
    if not ctx.get("basit_karar") or not gecerli(s):
        return False
    v, b = _f(s, "Perf.1M"), _f(ctx.get("btc"), "Perf.1M")
    return v is not None and b is not None and v > 0 and b > 0


def e_mutlak_trend(p, s, ctx):
    """EXITS imzası. Günlük karar görüntüsünde: -%20 felaket; 7 günden önce çıkış yok; sonra 30 g getirisi ≤ 0 ise çık."""
    if not ctx.get("basit_karar"):
        return None
    px = min(s["bid"], s["close"]) if s.get("close") else s["bid"]
    if px / p.entry_price - 1 <= KT1_FELAKET:
        return "felaket"
    if gun_no(ctx["ts"]) - gun_no(p.entry_ts) < KT1_MIN_GUN:
        return None
    v = _f(s, "Perf.1M")
    if v is not None and v <= 0:
        return "trend_bitti"
    return None


# ---------------- kağıt defter (B2) ----------------
class SepetDefteri:
    """Dilimli kağıt defter. Her giriş sabit DILIM USDT (bileşik büyüme yok; nakit eksiye düşebilir = muhasebe kolaylığı).
    Hesap getirisi = (değer - sermaye) / sermaye, sermaye = dilim_sayisi × DILIM."""

    def __init__(self, ad, dilim_sayisi):
        self.ad = ad
        self.sermaye = dilim_sayisi * DILIM
        self.nakit = self.sermaye
        self.lotlar = {}      # sembol -> {qty, maliyet, giris_ts, giris_fiyat, giris_gun, neden, kacan, son_fiyat}
        self.bekleyen = []    # {sembol, yon, usdt|qty, sinyal_ts, gorulen, neden, gun}
        self.kapanan = []

    # emir
    def emir_al(self, sym, usdt, ts, s, neden, gun):
        self.bekleyen.append({"sembol": sym, "yon": "AL", "usdt": usdt, "sinyal_ts": ts, "neden": neden, "gun": gun,
                              "gorulen": [_f(s, "bid"), _f(s, "ask")]})

    def emir_sat(self, sym, ts, s, neden, qty=None):
        if sym not in self.lotlar or any(o["sembol"] == sym and o["yon"] == "SAT" for o in self.bekleyen):
            return False
        self.bekleyen.append({"sembol": sym, "yon": "SAT", "qty": qty, "sinyal_ts": ts, "neden": neden,
                              "gorulen": [_f(s, "bid"), _f(s, "ask")]})
        return True

    def alislari_iptal(self):
        n = sum(1 for o in self.bekleyen if o["yon"] == "AL")
        self.bekleyen = [o for o in self.bekleyen if o["yon"] != "AL"]
        return n

    # dolum
    def gozle(self, ts, snaps):
        biten, kalan = [], []
        for o in self.bekleyen:
            s = snaps.get(o["sembol"])
            if not (ts > o["sinyal_ts"] and gecerli(s)):
                kalan.append(o)
                continue
            yenilendi = [_f(s, "bid"), _f(s, "ask")] != o["gorulen"]
            if not yenilendi and ts - o["sinyal_ts"] < B2_BEKLEME_MS:
                kalan.append(o)
                continue
            if o["yon"] == "AL":
                self._al(o, ts, alis_fiyati(s))
            else:
                t = self._sat(o, ts, satis_fiyati(s))
                if t:
                    biten.append(t)
        self.bekleyen = kalan
        for sym, lot in self.lotlar.items():
            if gecerli(snaps.get(sym)):
                lot["son_fiyat"] = satis_fiyati(snaps[sym])
        return biten

    def _al(self, o, ts, px):
        usdt = o["usdt"]
        qty = usdt / px * (1 - FEE)
        self.nakit -= usdt
        lot = self.lotlar.get(o["sembol"])
        if lot:
            lot["qty"] += qty
            lot["maliyet"] += usdt
        else:
            self.lotlar[o["sembol"]] = {"qty": qty, "maliyet": usdt, "giris_ts": ts, "giris_fiyat": px,
                                        "giris_gun": o["gun"], "neden": o["neden"], "kacan": 0, "son_fiyat": px}

    def _sat(self, o, ts, px):
        lot = self.lotlar[o["sembol"]]
        qty = lot["qty"] if o.get("qty") is None else min(o["qty"], lot["qty"])
        pay = qty / lot["qty"]
        gelir = qty * px * (1 - FEE)
        maliyet = lot["maliyet"] * pay
        self.nakit += gelir
        t = {"defter": self.ad, "sembol": o["sembol"], "giris_ts": lot["giris_ts"], "cikis_ts": ts,
             "giris_fiyat": lot["giris_fiyat"], "cikis_fiyat": px, "maliyet": maliyet, "gelir": gelir,
             "pnl": gelir - maliyet, "pnl_yuzde": (gelir / maliyet - 1) * 100, "tutma_gun": (ts - lot["giris_ts"]) / GUN_MS,
             "giris_nedeni": lot["neden"], "cikis_nedeni": o["neden"], "kismi": pay < 1 - 1e-12,
             "kacan_karar": lot["kacan"], "kesinti_etkili": lot["kacan"] > 0}
        if pay >= 1 - 1e-12:
            del self.lotlar[o["sembol"]]
        else:
            lot["qty"] -= qty
            lot["maliyet"] -= maliyet
        self.kapanan.append(t)
        return t

    # görünüm
    def tutulan(self):
        """{sembol: (giris_gun, getiri)}; getiri son temkinli fiyata göre (giriş fiyatı ve komisyon dahil değil)."""
        return {s: (lot["giris_gun"], lot["son_fiyat"] / lot["giris_fiyat"] - 1) for s, lot in self.lotlar.items()}

    def deger(self):
        return self.nakit + sum(lot["qty"] * lot["son_fiyat"] for lot in self.lotlar.values())

    def getiri(self):
        return self.deger() / self.sermaye - 1

    def kacan_isaretle(self, n):
        for lot in self.lotlar.values():
            lot["kacan"] += n

    def durum(self):
        return {"nakit": self.nakit, "lotlar": self.lotlar, "bekleyen": self.bekleyen}

    def yukle(self, d):
        self.nakit, self.lotlar, self.bekleyen = d["nakit"], d["lotlar"], d["bekleyen"]


class AlTut:
    """Pasif kıyas (gölge, işlem yok): ilk görüntüde verisi geçerli olan semboller eşit ağırlıkla alınmış sayılır."""

    def __init__(self, semboller):
        self.semboller = sorted(semboller)
        self.taban, self.son = {}, {}

    def gozle(self, ts, snaps):
        if not self.taban:
            self.taban = {s: alis_fiyati(snaps[s]) for s in self.semboller if gecerli(snaps.get(s))}
        for s in self.taban:
            if gecerli(snaps.get(s)):
                self.son[s] = satis_fiyati(snaps[s])

    def getiri(self):
        if not self.taban:
            return None
        g = [self.son.get(s, p) * (1 - FEE) ** 2 / p - 1 for s, p in self.taban.items()]
        return sum(g) / len(g)

    def durum(self):
        return {"taban": self.taban, "son": self.son}

    def yukle(self, d):
        self.taban, self.son = d["taban"], d["son"]


# ---------------- KT5 ufuk merdiveni ----------------
UFUKLAR = {"1s": 3_600_000, "4s": 14_400_000, "24s": GUN_MS, "7g": 7 * GUN_MS}


class UfukMerdiveni:
    """KT5: her UTC gününde 4 rastgele an (gün başında, tohum+gün ile belirlenir; yeniden başlatmada aynı). O andan sonraki
    ilk görüntü 5 dk içindeyse rastgele bir parite alınır (B2), değilse giriş "kaçtı" (veri yoksa giriş yok).
    Her girişe dört gölge çıkış: 1 sa, 4 sa, 24 sa, 7 g (B2 satış). Çıkış görüntüsü vadeden max(5 dk, ufkun %2'si)
    fazla gecikirse kol `gec=True` (kanıt dışı, KARARLAR madde 5)."""

    def __init__(self, tohum=0, gunluk=4, tolerans_ms=300_000):
        self.tohum, self.gunluk, self.tolerans = tohum, gunluk, tolerans_ms
        self.plan_gun, self.plan = None, []
        self.acik, self.biten, self.kacan = [], [], 0

    def _plan_kur(self, g):
        self.kacan += sum(1 for p in self.plan if p["durum"] == "bekliyor")
        rng = random.Random(f"{self.tohum}:{g}:KT5")
        self.plan = [{"t": g * GUN_MS + rng.randrange(GUN_MS), "durum": "bekliyor"} for _ in range(self.gunluk)]
        self.plan.sort(key=lambda p: p["t"])
        self.plan_gun = g

    def _dolum(self, o, ts, s):
        if not (ts > o["sinyal_ts"] and gecerli(s)):
            return False
        return [_f(s, "bid"), _f(s, "ask")] != o["gorulen"] or ts - o["sinyal_ts"] >= B2_BEKLEME_MS

    def gozle(self, ts, snaps, evren):
        if gun_no(ts) != self.plan_gun:
            self._plan_kur(gun_no(ts))
        for i, p in enumerate(self.plan):
            if p["durum"] != "bekliyor" or ts < p["t"]:
                continue
            havuz = [s for s in sorted(evren) if gecerli(snaps.get(s))]
            if ts - p["t"] > self.tolerans or not havuz:
                p["durum"] = "kacti"
                self.kacan += 1
                continue
            sym = random.Random(f"{self.tohum}:{self.plan_gun}:{i}:KT5-sec").choice(havuz)
            p["durum"] = "girdi"
            s = snaps[sym]
            self.acik.append({"sembol": sym, "giris": {"sinyal_ts": ts, "gorulen": [_f(s, "bid"), _f(s, "ask")]},
                              "giris_ts": None, "cikislar": {}})
        biten = []
        kalan = []
        for g in self.acik:
            s = snaps.get(g["sembol"])
            if g["giris_ts"] is None:
                if self._dolum(g["giris"], ts, s):
                    g["giris_ts"], g["giris_px"], g["giris_close"] = ts, alis_fiyati(s), _f(s, "close")
                kalan.append(g)
                continue
            for u, h in UFUKLAR.items():
                c = g["cikislar"].get(u)
                vade = g["giris_ts"] + h
                if c is None and ts >= vade:
                    gec = ts - vade > max(self.tolerans, 0.02 * h)
                    g["cikislar"][u] = c = {"sinyal_ts": ts, "gorulen": [_f(s, "bid"), _f(s, "ask")], "gec": gec}
                if c is not None and "cikis_ts" not in c and self._dolum(c, ts, s):
                    px = satis_fiyati(s)
                    c.update(cikis_ts=ts, brut=_f(s, "close") / g["giris_close"] - 1,
                             net=px * (1 - FEE) ** 2 / g["giris_px"] - 1)
                    kol = {"sembol": g["sembol"], "ufuk": u, "giris_ts": g["giris_ts"], "cikis_ts": ts,
                           "brut": c["brut"], "net": c["net"], "gec": c["gec"]}
                    self.biten.append(kol)
                    biten.append(kol)
            if all("cikis_ts" in g["cikislar"].get(u, {}) for u in UFUKLAR):
                continue
            kalan.append(g)
        self.acik = kalan
        return biten

    def alislari_iptal(self):
        self.acik = [g for g in self.acik if g["giris_ts"] is not None]

    def ozet(self, maliyet=MALIYET_GIDIS_DONUS):
        out = {}
        for u in UFUKLAR:
            k = [x for x in self.biten if x["ufuk"] == u and not x["gec"]]
            if not k:
                out[u] = {"n": 0}
                continue
            med = statistics.median(abs(x["brut"]) for x in k)
            out[u] = {"n": len(k), "net_ort": sum(x["net"] for x in k) / len(k), "brut_mutlak_medyan": med,
                      "hareket_maliyet_orani": med / maliyet, "gec_dislanan": sum(1 for x in self.biten
                                                                                 if x["ufuk"] == u and x["gec"])}
        return out

    def durum(self):
        return {"plan_gun": self.plan_gun, "plan": self.plan, "acik": self.acik, "biten": self.biten, "kacan": self.kacan}

    def yukle(self, d):
        self.plan_gun, self.plan, self.acik = d["plan_gun"], d["plan"], d["acik"]
        self.biten, self.kacan = d["biten"], d["kacan"]


# ---------------- orkestra ----------------
DEFTERLER = {"KT1": 5, "KT1-R": 5, "KT1b": 2, "E1": 5, "E1-R": 5, "E2": 2, "E2-K": 2,
             "KT1-A": 5, "KT1-A-R": 5}          # V35/V36 (2026-12-30): KT1'in BTC kapısız eşi ve rastgele kontrolü


class BasitAile:
    """Tek giriş noktası: run.py her görüntüde `olay = aile.gozle(ts, snaps)` çağırır; olay["islemler"], olay["kt5"],
    olay["gunluk"] jsonl'a yazılır; aile.durum() state'e konur. snaps: {sembol: {alan: değer}} (BASIT_ALANLAR dahil)."""

    def __init__(self, evren, tohum=0, kt5=True):
        self.evren = sorted(evren)
        self.tohum = tohum
        self.saat = KararSaati()
        self.defter = {ad: SepetDefteri(ad, n) for ad, n in DEFTERLER.items()}
        self.referans = {"ALTUT-SEPET": AlTut(self.evren), "ALTUT-BTCETH": AlTut([BTC, ETH])}
        self.kt5 = UfukMerdiveni(tohum) if kt5 else None
        self.e2_gecmis = {BTC: [], ETH: []}
        self.son_hafta = None
        self.son_ts = None

    def gozle(self, ts, snaps):
        olay = {"islemler": [], "kt5": [], "gunluk": None, "kesinti": None}
        if self.son_ts is not None and ts - self.son_ts > GAP_MS:   # veri yoksa giriş yok
            n = sum(d.alislari_iptal() for d in self.defter.values())
            if self.kt5:
                self.kt5.alislari_iptal()
            olay["kesinti"] = {"from": self.son_ts, "to": ts, "iptal_alis": n}
        self.son_ts = ts
        for d in self.defter.values():
            olay["islemler"] += d.gozle(ts, snaps)
        for r in self.referans.values():
            r.gozle(ts, snaps)
        if self.kt5:
            olay["kt5"] = self.kt5.gozle(ts, snaps, self.evren)
        k = self.saat.kontrol(ts)
        if k:
            g, kacan, gecikme = k
            if kacan:
                for d in self.defter.values():
                    d.kacan_isaretle(kacan)
            olay["gunluk"] = self._karar(ts, g, snaps, kacan, gecikme)
        return olay

    def _uygula(self, d, cik, gir, ts, g, snaps, neden):
        for s, why in cik:
            d.emir_sat(s, ts, snaps.get(s), why)
        for s in gir:
            d.emir_al(s, DILIM, ts, snaps[s], neden, g)

    def _kt_cifti(self, ad, ts, g, snaps, ters, kapi):
        d = self.defter[ad]
        k = kt1_karar(snaps, d.tutulan(), g, self.evren, ters=ters, kapi=kapi)
        self._uygula(d, k["cik"], k["gir"], ts, g, snaps, ad)
        n = len(k["kal"]) + len(k["gir"])
        r = self.defter[ad + "-R"]
        havuz = [s for s in self.evren if gecerli(snaps.get(s)) and _f(snaps[s], "Perf.1M") is not None]
        rng = random.Random(f"{self.tohum}:{g}:{ad}-R")
        _kal, cik, gir = eslesik_rastgele(n, r.tutulan(), g, havuz, rng)
        self._uygula(r, cik, gir, ts, g, snaps, ad + "-R")
        return {"kapi": k["kapi"], "aday_sayisi": len(k["aday"]), "hedef_n": n, "gir": k["gir"],
                "cik": k["cik"], "r_gir": gir, "r_cik": cik}

    def _e2(self, ad, ts, g, snaps, agirlik):
        d = self.defter[ad]
        out = {}
        for s, w in agirlik.items():
            sn = snaps.get(s)
            if w is None or not gecerli(sn):
                continue
            lot = d.lotlar.get(s)
            simdi = lot["qty"] * satis_fiyati(sn) if lot else 0.0
            fark = DILIM * w - simdi
            if fark >= ASGARI_EMIR:
                d.emir_al(s, fark, ts, sn, ad, g)
            elif fark <= -ASGARI_EMIR and lot:
                d.emir_sat(s, ts, sn, "yeniden_dengele", qty=min(lot["qty"], -fark / satis_fiyati(sn)))
            out[s] = round(w, 4)
        return out

    def _karar(self, ts, g, snaps, kacan, gecikme):
        rapor = {"gun": g, "ts": ts, "gecikme_dk": round(gecikme / 60_000, 1), "kacan_gun": kacan}
        rapor["KT1"] = self._kt_cifti("KT1", ts, g, snaps, ters=False, kapi=BTC)
        rapor["E1"] = self._kt_cifti("E1", ts, g, snaps, ters=True, kapi=None)
        rapor["KT1-A"] = self._kt_cifti("KT1-A", ts, g, snaps, ters=False, kapi=None)
        d = self.defter["KT1b"]
        k = kt1_karar(snaps, d.tutulan(), g, [BTC, ETH], kapi=BTC)
        self._uygula(d, k["cik"], k["gir"], ts, g, snaps, "KT1b")
        rapor["KT1b"] = {"kapi": k["kapi"], "gir": k["gir"], "cik": k["cik"]}
        if hafta_no(g) != self.son_hafta:           # E2 haftalık: haftanın ilk karar günü (normalde Pazartesi)
            self.son_hafta = hafta_no(g)
            w = {s: e2_agirlik(snaps.get(s)) for s in (BTC, ETH)}
            for s, v in w.items():
                if v is not None:
                    self.e2_gecmis[s].append(v)
            ort = {s: (sum(h) / len(h) if h else None) for s, h in self.e2_gecmis.items()}
            rapor["E2"] = self._e2("E2", ts, g, snaps, w)
            rapor["E2-K"] = self._e2("E2-K", ts, g, snaps, ort)
        rapor["deger"] = {ad: round(d.deger(), 4) for ad, d in self.defter.items()}
        rapor["getiri"] = {ad: d.getiri() for ad, d in self.defter.items()}
        rapor["getiri"].update({ad: r.getiri() for ad, r in self.referans.items()})
        rapor["pozisyon"] = {ad: sorted(d.lotlar) for ad, d in self.defter.items()}
        return rapor

    def durum(self):
        return {"son_gun": self.saat.son_gun, "son_hafta": self.son_hafta, "son_ts": self.son_ts,
                "e2_gecmis": self.e2_gecmis, "defter": {a: d.durum() for a, d in self.defter.items()},
                "referans": {a: r.durum() for a, r in self.referans.items()},
                "kt5": self.kt5.durum() if self.kt5 else None}

    def yukle(self, d):
        self.saat.son_gun, self.son_hafta, self.son_ts = d["son_gun"], d["son_hafta"], d["son_ts"]
        self.e2_gecmis = d["e2_gecmis"]
        for a, x in d["defter"].items():
            self.defter[a].yukle(x)
        for a, x in d["referans"].items():
            self.referans[a].yukle(x)
        if self.kt5 and d.get("kt5"):
            self.kt5.yukle(d["kt5"])


# ---------------- istatistik ----------------
def gunluk_getiriler(degerler):
    return [b / a - 1 for a, b in itertools.pairwise(degerler) if a]


def en_buyuk_dusus(degerler):
    tepe, dd = -math.inf, 0.0
    for v in degerler:
        tepe = max(tepe, v)
        if tepe > 0:
            dd = min(dd, v / tepe - 1)
    return dd


def eslesik_fark(a, b, z=1.645):
    """a, b: aynı dönemlerin getirileri (ör. haftalık KT1 ve KT1-R). Ortalama fark ve normal yaklaşımla %90 GA."""
    d = [x - y for x, y in zip(a, b, strict=True)]
    n = len(d)
    if n < 2:
        return {"n": n}
    m, sd = statistics.fmean(d), statistics.stdev(d)
    h = z * sd / math.sqrt(n)
    return {"n": n, "ort": m, "sd": sd, "ga_alt": m - h, "ga_ust": m + h}


def gereken_donem(ort_fark, sd_fark, z=1.645):
    """Tek yönlü %95 ile ort_fark'ı sıfırdan ayırmak için gereken dönem sayısı (kaba): (z·sd/ort)²."""
    return math.inf if ort_fark <= 0 else (z * sd_fark / ort_fark) ** 2


def yol_getirisi(kapanislar, olaylar, dilim_sayisi=KT1_K, maliyet_taraf=MALIYET_GIDIS_DONUS / 2):
    """Günlük kapanışlarla basit muhasebe. kapanislar: [{sembol: fiyat}] gün sırasıyla; olaylar: [(gir, cik)] aynı uzunlukta
    (cik: sembol listesi). Her giriş DILIM; dönem sonunda açıklar son fiyattan kapatılmış sayılır. Getiri = PnL / sermaye."""
    tut, son, pnl = {}, {}, 0.0
    for px, (gir, cik) in zip(kapanislar, olaylar, strict=True):
        son.update(px)
        for s in cik:
            if s in tut:
                pnl += DILIM * (son[s] / tut.pop(s) * (1 - maliyet_taraf) / (1 + maliyet_taraf) - 1)
        for s in gir:
            if s in px and s not in tut:
                tut[s] = px[s]
    for s, p0 in tut.items():
        pnl += DILIM * (son[s] / p0 * (1 - maliyet_taraf) / (1 + maliyet_taraf) - 1)
    return pnl / (dilim_sayisi * DILIM)


def rastgele_populasyon(kapanislar, sayilar, M=1000, tohum=0, min_gun=KT1_MIN_GUN, felaket=KT1_FELAKET,
                        dilim_sayisi=KT1_K):
    """Sonradan kurulan kontrol popülasyonu: KT1-R'nin kuralıyla (aynı günlük pozisyon sayısı, aynı asgari tutma, felaket,
    rastgele seçim) M bağımsız rastgele yol; her birinin yol_getirisi. Parametre ayarı yok: yalnız şans dağılımı."""
    out = []
    for m in range(M):
        rng = random.Random(f"{tohum}:pop:{m}")
        tut, son, olaylar = {}, {}, []
        for g, (px, n) in enumerate(zip(kapanislar, sayilar, strict=True)):
            son.update(px)
            tutulan = {s: (gg, son[s] / p0 - 1) for s, (gg, p0) in tut.items()}
            _kal, cik, gir = eslesik_rastgele(n, tutulan, g, list(px), rng, min_gun, felaket)
            for s, _ in cik:
                tut.pop(s)
            for s in gir:
                tut[s] = (g, px[s])
            olaylar.append((gir, [s for s, _ in cik]))
        out.append(yol_getirisi(kapanislar, olaylar, dilim_sayisi))
    return out


def yuzdelik(x, populasyon):
    """x'in popülasyondaki yüzdeliği [0, 1] (eşitlikler yarım sayılır)."""
    if not populasyon:
        return None
    alt = sum(1 for v in populasyon if v < x)
    esit = sum(1 for v in populasyon if v == x)
    return (alt + 0.5 * esit) / len(populasyon)
