"""Canlıda öğrenen deneysel katman: X1 çevrimiçi meta-filtre, X2 nakit kollu Thompson/Hedge dağıtıcı,
X6 uyarlanabilir conformal (ACI) stop/hedef. Tasarım: docs/arastirma/deneysel_yontemler.md §2-§5, §9, §13.

Kural 2 uyumu (GUNLUK 2026-12-12 08:40 KARAR): öğrenme kuralı, hiperparametreler, özellik listesi ve etiket tanımı
aşağıdaki sabitlerde donmuştur; değişiklik = yeni varyant. Ağırlıklar yalnızca canlı akıştan ve etiket ufku
dolduktan sonra güncellenir (önce tahmin, sonra öğren). Geçmiş veriyle ön eğitim yok.

Saf Python (stdlib). Ağ isteği yok, emir yok, diske yazmaz: kalıcılık state()/load() ile çağırana bırakılır.
Görüntü (snapshot) biçimi lab/run.py ile aynı: {sembol: {"close", "bid", "ask", "RSI|15", ...}}; ts milisaniye.
"""
import bisect
import copy
import math
import random

from lab.strategies import g1_erken_momentum

DK_MS = 60_000
UCRET = 0.001                  # her yönde %0,1 (lab/broker.py FEE ile aynı)
B2_BEKLEME_MS = 180_000        # B2: kotasyon yenilenmezse en fazla 180 sn beklenir (lab/broker.py BookB2)

# ---- X1 (deneysel_yontemler.md §3, §4, §13) ----
X1_BARIYER = 0.006             # ±%0,6 üçlü bariyer
X1_UFUK_MS = 30 * DK_MS        # 30 dk etiket ufku
X1_ESIK = 0.70                 # p̂(y30=1) ≥ 0,70 ise kabul (başabaş 0,67 + tampon)
X1_ADAY_ADIM_MS = 15 * DK_MS   # parite başına 15 dk'da bir karşı-olgusal aday
X1_ISINMA = 2000               # ilk 2.000 etiketli aday boyunca yalnız gölge
X1_LR = 0.01                   # SGD(0,01)
X1_L2 = 0.001
HACIM_YARI_OMUR_DK = 60        # volume|1 EWMean yarı ömrü (X4'teki "60 dk EWMean" ile aynı)

# ---- X2 (§5, §13) ---- birim: işlem başı net getiri, yüzde
X2_ONSEL_STD = 0.5
X2_GURULTU_STD = 1.0
X2_INDIRIM = 0.99              # kol başına her yeni işlemde eski bilgiye indirim (etkin bellek ~100 işlem)
X2_ETA = 1.0                   # Hedge öğrenme hızı (yüzde başına)

# ---- X6 (§9.1, §13) ----
X6_ALFA = 0.10                 # hedef: stopa dokunma oranı %10 (kapsama %90)
X6_GAMMA = 0.005               # ACI adımı (Gibbs & Candès 2021)
X6_ISINMA = 200                # dilim başına ≥200 canlı aday olmadan yedek değerler
X6_YEDEK_STOP = 0.025          # yedek stop %-2,5
X6_YEDEK_AKTIVASYON = 0.008    # yedek iz aktivasyonu %0,8
X6_UFUK_MS = 60 * DK_MS        # mae60 / mfe60
X6_DILIM = 3                   # Mondrian: σ'nın kesitsel tersilleri
VOL_YARI_OMUR_DK = 60          # 1 dk getiri EW std yarı ömrü (§6 CUSUM ile aynı)
VOL_MIN_GETIRI = 60            # σ, bir yarı ömür (60 adet 1 dk getiri) birikmeden tanımsız

Z_SINIR = 1e6                  # yalnız sayısal koruma (taşma); gerçek veride etkisiz

OZELLIKLER = [
    "change_5", "change_15", "change_60",          # TV change|5/15/60 (%)
    "rsi_15", "rsi_60", "rsi_240",                 # TV RSI
    "adx_15", "adx_60",                            # TV ADX
    "ema_fark_15", "ema_fark_60",                  # (EMA9 − EMA21) / close
    "bb_yuzde_b",                                  # (close − BB.lower|15) / (BB.upper|15 − BB.lower|15)
    "spread_yuzde",                                # (ask − bid) / orta × 100
    "hacim_log_oran",                              # log(volume|1 / parite EWMean'i, tamamlanmış dakikalar)
    "btc_change_5", "btc_change_15",               # BTC change|5/15
    "kesit_sira_60",                               # paritenin change|60 yüzdelik sırası (0..1)
    "saat_sin", "saat_cos",                        # UTC saati
    "tazelik_sn",                                  # son close değişiminden beri geçen saniye
]


def _sayi(v):
    """Sonlu sayı ise float, değilse None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    v = float(v)
    return v if math.isfinite(v) else None


def _alis_px(s):
    """Temkinli alış: max(ask, close) (B2 ile aynı)."""
    xs = [v for v in (_sayi(s.get("ask")), _sayi(s.get("close"))) if v and v > 0]
    return max(xs) if xs else None


def _cikis_px(s):
    """Temkinli / taze çıkış: min(bid, close) (B2 ve E8 ile aynı)."""
    xs = [v for v in (_sayi(s.get("bid")), _sayi(s.get("close"))) if v and v > 0]
    return min(xs) if xs else None


def _sigmoid(t):
    if math.isnan(t):
        return 0.5
    if t >= 0:
        return 1.0 / (1.0 + math.exp(-t))
    e = math.exp(t)
    return e / (1.0 + e)


# =====================================================================================================
class OnlineLogit:
    """Çevrimiçi lojistik regresyon. River `StandardScaler | LogisticRegression(SGD(lr), l2)` eşdeğeri:
    learn() önce çevrimiçi ortalama/varyansı (Welford, ddof=0) günceller, sonra standartlaştırıp bir gradyan adımı atar.
    Eksik/NaN özellik: z = 0 (o anki ortalamaya eşit) ve standartlaştırıcıyı güncellemez. L2 yalnız ağırlıklara."""

    def __init__(self, n, lr=X1_LR, l2=X1_L2, optimizer="sgd"):
        if optimizer not in ("sgd", "adagrad"):
            raise ValueError(optimizer)
        self.n, self.lr, self.l2, self.optimizer = n, lr, l2, optimizer
        self.w = [0.0] * n
        self.b = 0.0
        self.say = [0] * n
        self.ortalama = [0.0] * n
        self.m2 = [0.0] * n
        self.g2 = [0.0] * n
        self.g2_b = 0.0
        self.n_ogrenilen = 0

    def _z(self, x):
        z = []
        for i in range(self.n):
            v = _sayi(x[i])
            if v is None or self.say[i] < 2:
                z.append(0.0)
                continue
            sd = math.sqrt(self.m2[i] / self.say[i])
            zi = (v - self.ortalama[i]) / sd if sd > 0 else 0.0
            if math.isnan(zi):
                zi = 0.0
            z.append(max(-Z_SINIR, min(Z_SINIR, zi)))
        return z

    def _p(self, z):
        return _sigmoid(self.b + sum(w * v for w, v in zip(self.w, z)))

    def predict_proba(self, x):
        """P(y=1 | x). Modeli değiştirmez."""
        return self._p(self._z(x))

    def learn(self, x, y):
        for i in range(self.n):
            v = _sayi(x[i])
            if v is None:
                continue
            self.say[i] += 1
            d = v - self.ortalama[i]
            self.ortalama[i] += d / self.say[i]
            self.m2[i] += d * (v - self.ortalama[i])
        z = self._z(x)
        g = self._p(z) - (1.0 if y else 0.0)
        for i in range(self.n):
            gi = g * z[i] + self.l2 * self.w[i]
            if self.optimizer == "sgd":
                self.w[i] -= self.lr * gi
            else:
                self.g2[i] += gi * gi
                self.w[i] -= self.lr * gi / (math.sqrt(self.g2[i]) + 1e-8)
        if self.optimizer == "sgd":
            self.b -= self.lr * g
        else:
            self.g2_b += g * g
            self.b -= self.lr * g / (math.sqrt(self.g2_b) + 1e-8)
        self.n_ogrenilen += 1

    _ALANLAR = ("n", "lr", "l2", "optimizer", "w", "b", "say", "ortalama", "m2", "g2", "g2_b", "n_ogrenilen")

    def state(self):
        return {k: copy.deepcopy(getattr(self, k)) for k in self._ALANLAR}

    def load(self, st):
        for k in self._ALANLAR:
            setattr(self, k, copy.deepcopy(st[k]))


# =====================================================================================================
class BarrierLabeler:
    """Gecikmeli etiket kuyruğu (CF-etiketleyici, §3). Aday anı t0'da kaydedilir; giriş t0'dan SONRAKİ ilk görüntüde
    temkinli fiyattan (max(ask, close); `seen` verilirse B2 gibi kotasyon yenilenene ya da 180 sn dolana kadar beklenir)
    dolar. Yol yalnız t0 < ts ≤ t0 + ufuk görüntülerinden, çıkış tarafı min(bid, close) ile izlenir.

    y: önce üst bariyer (giriş × (1 + b)) → 1; önce alt (giriş × (1 − b)) → 0; ikisi de yoksa ufuktaki net getiri
    (iki komisyon sonrası) > 0 → 1. mae/mfe: ufuk içindeki en kötü/en iyi an (0 ile kırpılmış, kesir).
    Sızıntı güvencesi: bariyere erken dokunulsa bile kayıt YALNIZCA ts ≥ t0 + ufuk olduğunda döndürülür."""

    def __init__(self, bariyer=X1_BARIYER, ufuk_ms=X1_UFUK_MS, ucret=UCRET, bekleme_ms=B2_BEKLEME_MS):
        self.bariyer, self.ufuk_ms, self.ucret, self.bekleme_ms = bariyer, ufuk_ms, ucret, bekleme_ms
        self.adaylar = []
        self.dusen = 0              # ufuk dolana kadar dolmayan / fiyat görmeyen aday sayısı

    @property
    def acik(self):
        return len(self.adaylar)

    def ekle(self, ts, symbol, x, entry_px=None, seen=None, meta=None):
        self.adaylar.append({
            "ts": int(ts), "symbol": symbol, "x": None if x is None else list(x),
            "meta": copy.deepcopy(meta) if meta else {},
            "entry_px": entry_px, "giris_ts": int(ts) if entry_px else None,
            "seen": None if seen is None else list(seen), "son_ts": int(ts),
            "y": None, "neden": None, "dokunma_ts": None, "mae": 0.0, "mfe": 0.0, "son_px": None})

    def _isle(self, a, ts, s):
        if a["entry_px"] is None:
            alis = _alis_px(s)
            if alis is None:
                return
            if a["seen"] is not None and [s.get("bid"), s.get("ask")] == a["seen"] and ts - a["ts"] < self.bekleme_ms:
                return
            a["entry_px"], a["giris_ts"] = alis, ts
        px = _cikis_px(s)
        if px is None:
            return
        g = px / a["entry_px"] - 1
        a["son_px"] = px
        a["mae"] = min(a["mae"], g)
        a["mfe"] = max(a["mfe"], g)
        if a["y"] is None:
            if px >= a["entry_px"] * (1 + self.bariyer):
                a["y"], a["neden"], a["dokunma_ts"] = 1, "ust", ts
            elif px <= a["entry_px"] * (1 - self.bariyer):
                a["y"], a["neden"], a["dokunma_ts"] = 0, "alt", ts

    def gozle(self, ts, snaps):
        """Yeni görüntüyü işler; ufku dolmuş adayların etiketlerini döndürür (başka hiçbir şeyi değil)."""
        hazir, kalan = [], []
        for a in self.adaylar:
            bitis = a["ts"] + self.ufuk_ms
            if a["son_ts"] < ts <= bitis:
                a["son_ts"] = ts
                s = snaps.get(a["symbol"])
                if s:
                    self._isle(a, ts, s)
            if ts < bitis:
                kalan.append(a)
            elif a["entry_px"] is None or a["son_px"] is None:
                self.dusen += 1
            else:
                hazir.append(self._sonuc(a, ts))
        self.adaylar = kalan
        return hazir

    def _sonuc(self, a, ts):
        r = (1 - self.ucret) ** 2 * a["son_px"] / a["entry_px"] - 1
        y = a["y"] if a["y"] is not None else (1 if r > 0 else 0)
        return {"ts": a["ts"], "symbol": a["symbol"], "x": a["x"], "meta": a["meta"], "y": y,
                "neden": a["neden"] or "sure", "dokunma_ts": a["dokunma_ts"], "r": r, "mae": a["mae"], "mfe": a["mfe"],
                "entry_px": a["entry_px"], "giris_ts": a["giris_ts"], "hazir_ts": ts}

    def state(self):
        return {"ayar": {"bariyer": self.bariyer, "ufuk_ms": self.ufuk_ms, "ucret": self.ucret,
                         "bekleme_ms": self.bekleme_ms},
                "adaylar": copy.deepcopy(self.adaylar), "dusen": self.dusen}

    def load(self, st):
        for k, v in st["ayar"].items():
            setattr(self, k, v)
        self.adaylar = copy.deepcopy(st["adaylar"])
        self.dusen = st["dusen"]


# =====================================================================================================
class OzellikKurucu:
    """X1 özellik vektörü (OZELLIKLER sırasıyla). Yalnız o anki görüntü + canlı başladığından beri tutulan bellek.
    Her turda bir kez guncelle(ts, snaps), sonra parite başına vektor(sym, s, ctx)."""

    def __init__(self, hacim_yari_omur_dk=HACIM_YARI_OMUR_DK):
        self.hacim_yari_omur_dk = hacim_yari_omur_dk
        self.hafiza = {}            # sym -> {"dk", "hacim", "ewm", "close", "degisim_ts"}
        self.sira = {}              # bu turun change|60 kesitsel sırası

    def guncelle(self, ts, snaps):
        a = 1 - 0.5 ** (1 / self.hacim_yari_omur_dk)
        m = ts // DK_MS
        for sym, s in snaps.items():
            h = self.hafiza.setdefault(sym, {"dk": m, "hacim": None, "ewm": None, "close": None, "degisim_ts": None})
            if m < h["dk"]:
                continue
            if m > h["dk"]:
                if h["hacim"] is not None:          # tamamlanan dakikanın son volume|1 değeri
                    h["ewm"] = h["hacim"] if h["ewm"] is None else h["ewm"] + a * (h["hacim"] - h["ewm"])
                h["dk"], h["hacim"] = m, None
            v = _sayi(s.get("volume|1"))
            if v is not None:
                h["hacim"] = v
            c = _sayi(s.get("close"))
            if c is not None:
                if h["close"] is not None and c != h["close"]:
                    h["degisim_ts"] = ts
                h["close"] = c
        vals = sorted((v, sym) for sym, s in snaps.items() if (v := _sayi(s.get("change|60"))) is not None)
        n = len(vals)
        self.sira = {sym: (i / (n - 1) if n > 1 else 0.5) for i, (_, sym) in enumerate(vals)}

    def vektor(self, sym, s, ctx):
        f = _sayi
        close = f(s.get("close"))

        def oran(a, b):
            a, b = f(s.get(a)), f(s.get(b))
            return (a - b) / close if a is not None and b is not None and close else None

        up, lo = f(s.get("BB.upper|15")), f(s.get("BB.lower|15"))
        bb = (close - lo) / (up - lo) if close is not None and up is not None and lo is not None and up > lo else None
        bid, ask = f(s.get("bid")), f(s.get("ask"))
        spread = (ask - bid) / ((ask + bid) / 2) * 100 if bid and ask and bid > 0 and ask > 0 else None
        h = self.hafiza.get(sym, {})
        v, ewm = f(s.get("volume|1")), h.get("ewm")
        hacim = math.log(v / ewm) if v and ewm and v > 0 and ewm > 0 else None
        btc = ctx.get("btc") or {}
        ts = ctx["ts"]
        saat = (ts / 3_600_000) % 24
        taze = (ts - h["degisim_ts"]) / 1000 if h.get("degisim_ts") is not None else None
        return [f(s.get("change|5")), f(s.get("change|15")), f(s.get("change|60")),
                f(s.get("RSI|15")), f(s.get("RSI|60")), f(s.get("RSI|240")),
                f(s.get("ADX|15")), f(s.get("ADX|60")),
                oran("EMA9|15", "EMA21|15"), oran("EMA9|60", "EMA21|60"),
                bb, spread, hacim,
                f(btc.get("change|5")), f(btc.get("change|15")),
                self.sira.get(sym),
                math.sin(2 * math.pi * saat / 24), math.cos(2 * math.pi * saat / 24),
                taze]

    def state(self):
        return {"ayar": {"hacim_yari_omur_dk": self.hacim_yari_omur_dk},
                "hafiza": copy.deepcopy(self.hafiza), "sira": dict(self.sira)}

    def load(self, st):
        self.hacim_yari_omur_dk = st["ayar"]["hacim_yari_omur_dk"]
        self.hafiza = copy.deepcopy(st["hafiza"])
        self.sira = dict(st["sira"])


# =====================================================================================================
class MetaFiltre:
    """X1: "maliyeti aşar mı" çevrimiçi meta-filtresi.

    - tur(ts, snaps, ctx): her turda BİR kez. Sırası: (1) ufku dolan 15 dk adaylarının etiketiyle model.learn,
      (2) gölge sinyal adaylarının sonuçları, (3) özellik belleği, (4) yeni 15 dk adayları: önce tahmin (p ve taban
      oran kaydedilir), sonra kuyruğa. Model YALNIZ bu sistematik aday akışından öğrenir.
    - karar(sym, s, ctx): temel giriş sinyali geldiğinde. Isınmada (n_ogrenilen < isinma) daima ret ("isinma");
      sonra p̂ ≥ esik ise "kabul", değilse "ret". Her dal gölgede aynı bariyerle etiketlenir (parite başına aynı anda
      en çok bir açık gölge kaydı). Gölge kayıtları modeli eğitmez, yalnız değerlendirme içindir.
    - giris(s, ctx): lab arayüzüne uygun giriş fonksiyonu; ctx["symbol"] gerekir.
    """

    def __init__(self, temel=None, esik=X1_ESIK, isinma=X1_ISINMA, bariyer=X1_BARIYER, ufuk_ms=X1_UFUK_MS,
                 aday_adim_ms=X1_ADAY_ADIM_MS, lr=X1_LR, l2=X1_L2):
        self.temel = temel or g1_erken_momentum
        self.esik, self.isinma, self.aday_adim_ms = esik, isinma, aday_adim_ms
        self.model = OnlineLogit(len(OZELLIKLER), lr, l2)
        self.ozellik = OzellikKurucu()
        self.etiketleyici = BarrierLabeler(bariyer, ufuk_ms)
        self.golge = BarrierLabeler(bariyer, ufuk_ms)
        self.son_slot = {}
        self.aday_sayisi = 0
        self.taban = {"n": 0, "pozitif": 0}
        self.metrik = {"n": 0, "logloss_model": 0.0, "logloss_taban": 0.0, "brier_model": 0.0, "brier_taban": 0.0}
        self.sayac = {"kabul": 0, "ret": 0, "isinma": 0}

    def _taban_p(self):
        """Taban oran modeli: şimdiye kadar öğrenilen etiketlerin Laplace düzeltmeli oranı (ek hiperparametre yok)."""
        return (self.taban["pozitif"] + 1) / (self.taban["n"] + 2)

    def _metrik_ekle(self, r):
        y = r["y"]
        for ad, p in (("model", r["meta"]["p"]), ("taban", r["meta"]["p_taban"])):
            p = min(max(p, 1e-12), 1 - 1e-12)
            self.metrik["logloss_" + ad] += -math.log(p if y else 1 - p)
            self.metrik["brier_" + ad] += (p - y) ** 2
        self.metrik["n"] += 1
        self.taban["n"] += 1
        self.taban["pozitif"] += y

    def tur(self, ts, snaps, ctx):
        ogrenilen = self.etiketleyici.gozle(ts, snaps)
        for r in ogrenilen:
            self.model.learn(r["x"], r["y"])
            self._metrik_ekle(r)
        golge = self.golge.gozle(ts, snaps)
        self.ozellik.guncelle(ts, snaps)
        slot = ts // self.aday_adim_ms
        c = {**ctx, "ts": ts}
        for sym, s in snaps.items():
            if self.son_slot.get(sym) == slot or _alis_px(s) is None:
                continue
            self.son_slot[sym] = slot
            x = self.ozellik.vektor(sym, s, c)
            meta = {"p": self.model.predict_proba(x), "p_taban": self._taban_p()}
            self.etiketleyici.ekle(ts, sym, x, seen=(s.get("bid"), s.get("ask")), meta=meta)
            self.aday_sayisi += 1
        return {"ogrenilen": ogrenilen, "golge": golge}

    def karar(self, sym, s, ctx):
        x = self.ozellik.vektor(sym, s, ctx)
        p = self.model.predict_proba(x)
        if self.model.n_ogrenilen < self.isinma:
            dal = "isinma"
        else:
            dal = "kabul" if p >= self.esik else "ret"
        self.sayac[dal] += 1
        if not any(a["symbol"] == sym for a in self.golge.adaylar):
            self.golge.ekle(ctx["ts"], sym, x, seen=(s.get("bid"), s.get("ask")), meta={"p": p, "dal": dal})
        return {"kabul": dal == "kabul", "p": p, "dal": dal}

    def giris(self, s, ctx):
        if not self.temel(s, ctx):
            return False
        return self.karar(ctx["symbol"], s, ctx)["kabul"]

    def state(self):
        return {"ayar": {"esik": self.esik, "isinma": self.isinma, "aday_adim_ms": self.aday_adim_ms},
                "model": self.model.state(), "ozellik": self.ozellik.state(),
                "etiketleyici": self.etiketleyici.state(), "golge": self.golge.state(),
                "son_slot": dict(self.son_slot), "aday_sayisi": self.aday_sayisi, "taban": dict(self.taban),
                "metrik": dict(self.metrik), "sayac": dict(self.sayac)}

    def load(self, st):
        for k, v in st["ayar"].items():
            setattr(self, k, v)
        self.model.load(st["model"])
        self.ozellik.load(st["ozellik"])
        self.etiketleyici.load(st["etiketleyici"])
        self.golge.load(st["golge"])
        self.son_slot = dict(st["son_slot"])
        self.aday_sayisi = st["aday_sayisi"]
        self.taban, self.metrik, self.sayac = dict(st["taban"]), dict(st["metrik"]), dict(st["sayac"])


# =====================================================================================================
class ThompsonHedge:
    """X2: nakit kollu meta-dağıtıcı. Kol = varyant; ödül = o varyantın gölge defterinde kapanan işlemin net getirisi (%).

    thompson (kayıtlı birincil, §13): kol başına bilinen gürültülü Normal-Normal posterior (önsel N(0, 0,5²),
      gözlem gürültüsü std 1), her yeni gözlemde kolun eski bilgisine 0,99 indirim. Nakit θ = 0 sabit.
      karar(kol): bütün kollar için θ örneklenir; sinyal veren kolun θ'sı en büyük VE > 0 ise True.
    hedge (ayrı varyant olur): w_i ∝ exp(η · indirimli toplam getiri_i), nakit için toplam 0.
      karar(kol): kolun indirimli toplamı en büyük VE > 0 (yani ağırlığı en büyük ve nakitten büyük) ise True.
    allocate(): kol ağırlıkları (nakit dahil, toplam 1). Thompson'da P(kol en iyi), n_ornek Monte Carlo ile.
    rng enjekte edilebilir (deterministik test). rng durumu state()'e yazılmaz."""

    NAKIT = "NAKIT"

    def __init__(self, kollar=(), mod="thompson", onsel_std=X2_ONSEL_STD, gurultu_std=X2_GURULTU_STD,
                 indirim=X2_INDIRIM, eta=X2_ETA, rng=None):
        if mod not in ("thompson", "hedge"):
            raise ValueError(mod)
        self.mod, self.onsel_std, self.gurultu_std, self.indirim, self.eta = mod, onsel_std, gurultu_std, indirim, eta
        self.kollar = {}
        for k in kollar:
            self._kol(k)
        self.rng = rng or random.Random()

    def _kol(self, kol):
        if kol == self.NAKIT:
            raise ValueError("nakit kolu sabittir")
        return self.kollar.setdefault(kol, {"n": 0.0, "s": 0.0})

    def guncelle(self, kol, getiri_yuzde):
        k = self._kol(kol)
        k["n"] = self.indirim * k["n"] + 1.0
        k["s"] = self.indirim * k["s"] + float(getiri_yuzde)

    def islem_guncelle(self, t):
        """lab trades.jsonl satırı: variant + pnl_bp (bp yalnız kod içinde; burada yüzdeye çevrilir)."""
        r = t.get("pnl_bp")
        r = r / 100.0 if r is not None else t["pnl"] / t["cost"] * 100.0
        self.guncelle(t["variant"], r)

    def posterior(self, kol):
        if kol == self.NAKIT:
            return 0.0, 0.0
        k = self._kol(kol)
        s2 = self.gurultu_std ** 2
        prec = 1.0 / self.onsel_std ** 2 + k["n"] / s2
        return (k["s"] / s2) / prec, 1.0 / math.sqrt(prec)

    def ornekle(self):
        th = {k: self.rng.gauss(*self.posterior(k)) for k in sorted(self.kollar)}
        th[self.NAKIT] = 0.0
        return th

    def karar(self, kol):
        self._kol(kol)
        if self.mod == "thompson":
            th = self.ornekle()
            return th[kol] > 0 and th[kol] >= max(th.values())
        s = {k: v["s"] for k, v in self.kollar.items()}
        return s[kol] > 0 and s[kol] >= max(s.values())

    def allocate(self, n_ornek=1000):
        if self.mod == "hedge":
            puan = {k: self.eta * v["s"] for k, v in self.kollar.items()}
            puan[self.NAKIT] = 0.0
            m = max(puan.values())
            e = {k: math.exp(v - m) for k, v in puan.items()}
            z = sum(e.values())
            return {k: v / z for k, v in e.items()}
        say = dict.fromkeys(list(self.kollar) + [self.NAKIT], 0)
        for _ in range(n_ornek):
            th = self.ornekle()
            say[max(th, key=th.get)] += 1
        return {k: v / n_ornek for k, v in say.items()}

    def state(self):
        return {"ayar": {"mod": self.mod, "onsel_std": self.onsel_std, "gurultu_std": self.gurultu_std,
                         "indirim": self.indirim, "eta": self.eta},
                "kollar": copy.deepcopy(self.kollar)}

    def load(self, st):
        for k, v in st["ayar"].items():
            setattr(self, k, v)
        self.kollar = copy.deepcopy(st["kollar"])


# =====================================================================================================
class VolTakip:
    """Parite başına 1 dk seyreltilmiş close serisi (her dakikanın son görüntüsü), log getirilerin EW ortalama/varyansı
    (yarı ömür 60 dk). σ = EW std × √60 (saatlik ölçek), en az VOL_MIN_GETIRI getiri birikince tanımlı.
    dilim(): σ'nın kesitsel tersili (0 düşük, 2 yüksek oynaklık)."""

    def __init__(self, yari_omur_dk=VOL_YARI_OMUR_DK, min_getiri=VOL_MIN_GETIRI, dilim_sayisi=X6_DILIM):
        self.yari_omur_dk, self.min_getiri, self.dilim_sayisi = yari_omur_dk, min_getiri, dilim_sayisi
        self.h = {}

    def guncelle(self, ts, snaps):
        a = 1 - 0.5 ** (1 / self.yari_omur_dk)
        m = ts // DK_MS
        for sym, s in snaps.items():
            c = _sayi(s.get("close"))
            if c is None or c <= 0:
                continue
            h = self.h.get(sym)
            if h is None:
                self.h[sym] = {"dk": m, "close": c, "onceki": None, "ort": 0.0, "var": 0.0, "n": 0}
                continue
            if m < h["dk"]:
                continue
            if m > h["dk"]:
                if h["onceki"] is not None:
                    r = math.log(h["close"] / h["onceki"])
                    if h["n"] == 0:
                        h["ort"], h["var"] = r, 0.0
                    else:
                        d = r - h["ort"]
                        inc = a * d
                        h["ort"] += inc
                        h["var"] = (1 - a) * (h["var"] + d * inc)
                    h["n"] += 1
                h["onceki"], h["dk"] = h["close"], m
            h["close"] = c

    def sigma(self, sym):
        h = self.h.get(sym)
        if not h or h["n"] < self.min_getiri:
            return None
        return math.sqrt(max(h["var"], 0.0)) * math.sqrt(60)

    def dilimler(self):
        """{sym: (σ, dilim)} — σ'sı tanımlı ve > 0 olan pariteler."""
        sg = {s: v for s in self.h if (v := self.sigma(s))}
        xs = sorted(sg.values())
        n = len(xs)
        return {s: (v, min(self.dilim_sayisi - 1, self.dilim_sayisi * bisect.bisect_left(xs, v) // n))
                for s, v in sg.items()}

    def dilim(self, sym):
        d = self.dilimler().get(sym)
        return d[1] if d else None

    def state(self):
        return {"ayar": {"yari_omur_dk": self.yari_omur_dk, "min_getiri": self.min_getiri,
                         "dilim_sayisi": self.dilim_sayisi}, "h": copy.deepcopy(self.h)}

    def load(self, st):
        for k, v in st["ayar"].items():
            setattr(self, k, v)
        self.h = copy.deepcopy(st["h"])


# =====================================================================================================
class ACIStop:
    """X6: uyarlanabilir conformal (ACI) stop ve iz aktivasyonu.

    Veri: tur() her turda; 15 dk'da bir parite başına aday (σ ve oynaklık dilimi kaydedilir), 60 dk ufuk dolunca
    MAE_z = mae60/σ ve MFE_z = mfe60/σ ilgili dilimin canlı örneklemine eklenir (geçmiş veri yok).
    Seviyeler (dilimde ≥ isinma örnek varken): L = MAE_z'nin α_t alt yüzdeliği (⌊α_t(n+1)⌋. en küçük; α_t ≤ 0 ise
    minimum, ≥ 1 ise maksimum); stop = giriş × (1 + L·σ); iz aktivasyonu = giriş × (1 + medyan(MFE_z)·σ);
    iz mesafesi = |L|·σ/2. Aksi hâlde yedek: stop %-2,5, aktivasyon %0,8, iz %1,25 (aynı formülle stop/2).
    ACI: her kapanan pozisyonda err = 1{taze fiyat stopa dokundu}; α_{t+1} = α_t + γ(α − err). Yalnız conformal
    seviyeli planlar α'yı günceller. Plan girişten sonraki ilk exit() çağrısında (ya da plan_kur ile) donar.
    exit(): taze fiyat min(bid, close). E8'den kalan parçalar aynen: ilerleme yok (30 dk, +20 bp), 24 s, BTC şoku.
    """

    def __init__(self, alfa=X6_ALFA, gamma=X6_GAMMA, isinma=X6_ISINMA, yedek_stop=X6_YEDEK_STOP,
                 yedek_aktivasyon=X6_YEDEK_AKTIVASYON, ufuk_ms=X6_UFUK_MS, aday_adim_ms=X1_ADAY_ADIM_MS, vol=None):
        self.alfa, self.gamma, self.isinma = alfa, gamma, isinma
        self.yedek_stop, self.yedek_aktivasyon, self.aday_adim_ms = yedek_stop, yedek_aktivasyon, aday_adim_ms
        self.vol = vol or VolTakip()
        self.etiketleyici = BarrierLabeler(X1_BARIYER, ufuk_ms)   # bariyer burada kullanılmaz; yalnız mae/mfe
        self.alfa_t = alfa
        d = self.vol.dilim_sayisi
        self.mae_z = {i: [] for i in range(d)}
        self.mfe_z = {i: [] for i in range(d)}
        self.planlar = {}
        self.son_slot = {}
        self.isabet_n = 0
        self.kapanan_n = 0

    # ---- canlı dağılım ----
    def tur(self, ts, snaps, ctx=None):
        sonuc = self.etiketleyici.gozle(ts, snaps)
        for r in sonuc:
            sg = r["meta"]["sigma"]
            self.gozlem_ekle(r["meta"]["dilim"], r["mae"] / sg, r["mfe"] / sg)
        self.vol.guncelle(ts, snaps)
        slot = ts // self.aday_adim_ms
        dl = self.vol.dilimler()
        for sym, s in snaps.items():
            if self.son_slot.get(sym) == slot or sym not in dl or _alis_px(s) is None:
                continue
            self.son_slot[sym] = slot
            sg, d = dl[sym]
            self.etiketleyici.ekle(ts, sym, None, seen=(s.get("bid"), s.get("ask")), meta={"sigma": sg, "dilim": d})
        return sonuc

    def gozlem_ekle(self, dilim, mae_z, mfe_z):
        bisect.insort(self.mae_z.setdefault(dilim, []), mae_z)
        bisect.insort(self.mfe_z.setdefault(dilim, []), mfe_z)

    @staticmethod
    def _alt_yuzdelik(xs, a):
        n = len(xs)
        if a <= 0:
            return xs[0]
        if a >= 1:
            return xs[-1]
        k = math.floor(a * (n + 1))
        return xs[0] if k < 1 else xs[min(k, n) - 1]

    @staticmethod
    def _medyan(xs):
        n = len(xs)
        return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2

    def seviyeler(self, dilim, sigma):
        """Kesir cinsinden: stop (negatif), aktivasyon, iz mesafesi; kaynak 'aci' ya da 'yedek'."""
        xs = self.mae_z.get(dilim, []) if dilim is not None else []
        if not sigma or sigma <= 0 or len(xs) < self.isinma:
            return {"stop": -self.yedek_stop, "aktivasyon": self.yedek_aktivasyon, "iz": self.yedek_stop / 2,
                    "kaynak": "yedek"}
        L = self._alt_yuzdelik(xs, self.alfa_t)
        M = self._medyan(self.mfe_z[dilim])
        return {"stop": L * sigma, "aktivasyon": M * sigma, "iz": abs(L) * sigma / 2, "kaynak": "aci"}

    def aci_guncelle(self, err):
        self.alfa_t += self.gamma * (self.alfa - err)
        self.kapanan_n += 1
        self.isabet_n += err

    def kapsama(self):
        return {"n": self.kapanan_n, "isabet": self.isabet_n,
                "oran": self.isabet_n / self.kapanan_n if self.kapanan_n else None, "alfa_t": self.alfa_t}

    # ---- pozisyon tarafı ----
    @staticmethod
    def _anahtar(p, ctx):
        return f"{(ctx or {}).get('varyant', '')}|{p.symbol}|{p.entry_ts}|{p.entry_price!r}"

    def plan_kur(self, p, ctx=None, sigma=None, dilim=None):
        if sigma is None and dilim is None:
            sigma, dilim = self.vol.sigma(p.symbol), self.vol.dilim(p.symbol)
        lv = self.seviyeler(dilim, sigma)
        e = p.entry_price
        plan = {"stop_px": e * (1 + lv["stop"]), "aktivasyon_px": e * (1 + lv["aktivasyon"]), "iz": lv["iz"],
                "kaynak": lv["kaynak"], "tepe": e, "dokundu": False, "alfa_t": self.alfa_t,
                "sigma": sigma, "dilim": dilim}
        self.planlar[self._anahtar(p, ctx)] = plan
        return plan

    def exit(self, p, s, ctx):
        plan = self.planlar.get(self._anahtar(p, ctx)) or self.plan_kur(p, ctx)
        px = _cikis_px(s)
        if px is None:
            return None
        if px <= plan["stop_px"]:
            plan["dokundu"] = True
            return "aci_stop"
        plan["tepe"] = max(plan["tepe"], px)
        if plan["tepe"] >= plan["aktivasyon_px"] and px <= plan["tepe"] * (1 - plan["iz"]):
            return "aci_iz"
        age = (ctx["ts"] - p.entry_ts) / 1000
        if age >= 1800 and (p.high / p.entry_price - 1) * 1e4 < 20:
            return "ilerleme_yok"
        if age >= 86400:
            return "zaman_siniri"
        btc = ctx.get("btc") or {}
        if p.symbol != "BINANCE:BTCUSDT" and btc.get("change|5") is not None and btc["change|5"] < -0.5:
            return "btc_sok_cikis"
        return None

    def kapanis(self, p, ctx=None):
        """Pozisyon kapandığında çağrılır. Conformal planda err döndürür ve α_t'yi günceller; yedekte None."""
        plan = self.planlar.pop(self._anahtar(p, ctx), None)
        if plan is None or plan["kaynak"] != "aci":
            return None
        err = 1 if plan["dokundu"] else 0
        self.aci_guncelle(err)
        return err

    def state(self):
        return {"ayar": {"alfa": self.alfa, "gamma": self.gamma, "isinma": self.isinma, "yedek_stop": self.yedek_stop,
                         "yedek_aktivasyon": self.yedek_aktivasyon, "aday_adim_ms": self.aday_adim_ms},
                "alfa_t": self.alfa_t, "vol": self.vol.state(), "etiketleyici": self.etiketleyici.state(),
                "mae_z": {str(k): list(v) for k, v in self.mae_z.items()},
                "mfe_z": {str(k): list(v) for k, v in self.mfe_z.items()},
                "planlar": copy.deepcopy(self.planlar), "son_slot": dict(self.son_slot),
                "isabet_n": self.isabet_n, "kapanan_n": self.kapanan_n}

    def load(self, st):
        for k, v in st["ayar"].items():
            setattr(self, k, v)
        self.alfa_t = st["alfa_t"]
        self.vol.load(st["vol"])
        self.etiketleyici.load(st["etiketleyici"])
        self.mae_z = {int(k): list(v) for k, v in st["mae_z"].items()}
        self.mfe_z = {int(k): list(v) for k, v in st["mfe_z"].items()}
        self.planlar = copy.deepcopy(st["planlar"])
        self.son_slot = dict(st["son_slot"])
        self.isabet_n, self.kapanan_n = st["isabet_n"], st["kapanan_n"]
