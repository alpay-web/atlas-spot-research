"""Sadık ATLAS (V25) ve geç giriş freni (V26): ATLAS v95.4 Score Engine (MTF) karar yolunun canlı laboratuvar kopyası.

Kaynak: atlas/src/atlas.py (satır numaraları her fonksiyonun docstring'inde). Formüller oradan birebir alındı;
yaklaşık ya da hesaplanamayan kalemler lab/aileler/SADIK_ATLAS.md'de listeli.

Varsayımlar (önceden ilan edilmiş; geçmiş veriyle ayarlanmadı):
- Ayarlar sahibin config'i + kaydedilmeyen ayarlarda ATLAS UI varsayılanı: grafik TF 5 dk, Bar Sync kapalı
  (açık mum dahil), RSI 15m tavanı 95, RSI yöntemi SMA, min bar "Standart (50/50/50)".
- Barlar yalnız laboratuvarın kendi canlı görüntülerinden (close + görüntü zamanı) kurulur. Gözlenen ilk bar eksik
  olduğu için atılır. Boşluklar doldurulmaz (eksik bar yok sayılır; boşluk sonrası ilk bar boşluğun hareketini taşır).
- Isınma: her TF'de en az 50 bar (açık bar dahil; ATLAS min_bars). En uzun 4 sa: ~200 saat (~8,3 gün).
- Hacim: görüntüde `volume|5`, `volume|15`, `volume|60`, `volume|240` alanı varsa bar hacmi = bar içindeki son değer.
  Alan yoksa ya da pencerede eksik varsa hacim bileşeni NÖTR: vol_ratio = 1,0 (hacim ortalamada), hacim bloğu,
  hacimli mum teyidi ve hacim kliması tetiklenmez. Nötr kalan TF'ler last_reason()'da `hacim_notr` ile görünür.
- Değerlendirme sıklığı 60 sn (ATLAS UI döngüsü); iz süren stop her görüntüde.
- Çağrı sırası sözleşmesi (run.py ile aynı): aynı ts'de önce açık pozisyonlar için exit(), sonra her sembol için entry().
  Pozisyonun açık olduğu, aynı ts'de exit() çağrılmış olmasından anlaşılır.
- Kayıp ölçüsü net (ücret dahil) USDT'den: yüzde = pnl / maliyet * 100 (ATLAS brüt fiyat değişimi kullanır; V25
  tasarımı net ister). Satışta kayma engeli yok (ATLAS hatası düzeltilmiş). Ücretler broker'da.
- Stdlib yalnız (numpy/pandas yok). Sayısal karşılığı pandas'la doğrulandı (test_sadik_atlas.py).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, fields

EPS = 1e-12
TF_MS = {"5m": 300_000, "15m": 900_000, "1h": 3_600_000, "4h": 14_400_000}
HACIM_ALANI = {"5m": "volume|5", "15m": "volume|15", "1h": "volume|60", "4h": "volume|240"}
MAX_BAR = 150          # EMA26/Wilder kalıntı ağırlığı 150 barda < 1e-4; ATLAS 300 bar çeker (yaklaşık)
DEGERLENDIRME_MS = 60_000
BAYAT_SINYAL_MS = 60_000   # run.py GAP_MS ile aynı: daha eski bekleyen sinyal iptal


@dataclass
class Ayarlar:
    """Varsayılanlar = ATLAS / sahibin config'i (V25). Deneysel varyantlar yalnız bu nesneyi değiştirir."""
    w15m: float = 0.30                  # config score_w_15m
    w1h: float = 0.40
    w4h: float = 0.30
    giris_esigi: int = 80               # score_enter
    cikis_esigi: int = 75               # score_exit
    panik_esigi: int = 50               # score_panic
    rsi_kapilari: bool = True           # False = yalnız skor (RSI kapıları ve aşırı alım bloğu yok)
    rsi15_min: float = 75
    rsi15_max: float = 95               # kaydedilmez -> UI varsayılanı 95 (12661)
    rsi1h_min: float = 70
    rsi4h_min: float = 55
    adx_esigi: float = 25               # adx_threshold (düşük ADX bloğu + rejim)
    skor_tavani: int | None = None      # V26: 88 (v40.2 Seçenek B, satır 214-215)
    iz_suren_pct: float | None = 1.0    # None = iz süren stop yok
    zaman_stopu_dk: float | None = None  # ATLAS'ta yok
    smart_exit: bool = True
    rsi_climax: float = 97
    rsi_danger: float = 85
    rsi_warning: float = 90
    bb_exit_pct: float = 5.0
    hacim_klima_kat: float = 5.0
    kovalama_pct: float = 0.20          # dinamik kaymanın son seviyesi (6160-6166)
    lwm: bool = True
    lwm_dusus_pct: float = 2.5          # lwm_min_drop
    lwm_donus_pct: float = 1.0          # lwm_reentry_thr
    lwm_kacis_pct: float = 2.5          # lwm_max_upside
    lwm_skor_min: float = 0.50          # lwm_ai_min
    lwm_maks_giris: int = 20            # lwm_max_reentry
    lwm_ui_sinyal: bool = True          # True: yeniden giriş tam ATLAS sinyali ister (v95); False: v75 "filtreler kapalı"
    cooldown_sn: int = 60
    kayip_cd_esik: tuple = (0.5, 1.0)   # loss_cd_small/large_threshold (%)
    kayip_cd_sn: tuple = (300, 600, 900)
    ks_ardisik: int = 5                 # ks_max_consecutive_loss
    ks_sure_dk: int = 60                # ks_pause_duration
    ks_coin_ardisik: int = 3            # KillSwitchManager varsayılanı (2549)
    ks_coin_sure_dk: int = 30
    isinma_bar: int = 50                # min_bars_mode "Standart (50/50/50)"
    # --- deneysel yeni yöntemler (ATLAS'ta yok; varsayılan kapalı = V25 sadık) ---
    rsi_yontemi: str = "sma"            # "wilder": Wilder (1978) RMA RSI, TradingView ile aynı
    atr_stop_kat: float | None = None   # Chandelier: HWM - k x ATR14(15m); yüzde stop yerine oynaklığa ölçekli
    mom_z_min: float | None = None      # 1 sa oynaklığa normalize 12 saatlik getiri z >= eşik (RSI kapıları yerine)

    @classmethod
    def from_dict(cls, d):
        names = {f.name for f in fields(cls)}
        kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in d.items() if k in names}
        return cls(**kw)


def _clamp(x):
    """atlas.py 9824."""
    return min(1.0, max(0.0, x))


# ---------------------------------------------------------------- bar deposu
class BarDeposu:
    """Her sembol ve TF için [t, o, h, l, c, v] barları. JSON'a doğrudan yazılabilir."""

    def __init__(self, max_bar=MAX_BAR):
        self.max_bar = max_bar
        self.d = {}   # sym -> tf -> {"kapali": [...], "acik": bar|None, "eksik": bool}
        self.surum = {}   # sym -> guncelle sayacı (yalnız bellek içi önbellek anahtarı; state()'e girmez)
        self._onb = {}    # (sym, tf, min_bars, rsi_yontemi) -> (imza, tf_parcalari sonucu)

    def guncelle(self, sym, ts, close, hacimler=None):
        if close is None or not close > 0:
            return
        self.surum[sym] = self.surum.get(sym, 0) + 1
        for tf, ms in TF_MS.items():
            st = self.d.setdefault(sym, {}).setdefault(tf, {"kapali": [], "acik": None, "eksik": True})
            t0 = ts - ts % ms
            v = (hacimler or {}).get(tf)
            a = st["acik"]
            if a is None:
                st["acik"] = [t0, close, close, close, close, v]
            elif t0 < a[0]:
                continue                                  # sırası bozuk görüntü
            elif t0 == a[0]:
                a[2] = max(a[2], close)
                a[3] = min(a[3], close)
                a[4] = close
                if v is not None:
                    a[5] = v
            else:
                if not st["eksik"]:
                    st["kapali"].append(a)
                    del st["kapali"][:-self.max_bar + 1]
                st["acik"] = [t0, close, close, close, close, v]
                st["eksik"] = False

    def bars(self, sym, tf):
        st = self.d.get(sym, {}).get(tf)
        if not st or st["acik"] is None:
            return []
        return st["kapali"] + ([] if st["eksik"] else [st["acik"]])

    def state(self):
        return {"max_bar": self.max_bar, "d": self.d}

    def load(self, st):
        self.max_bar = st.get("max_bar", MAX_BAR)
        self.d = st.get("d", {})
        self.surum, self._onb = {}, {}

    def _imza(self, sym, tf):
        st = self.d.get(sym, {}).get(tf)
        if not st or st["acik"] is None:
            return (self.surum.get(sym, 0), None)
        k = st["kapali"]
        return (self.surum.get(sym, 0), st["eksik"], len(k), k[-1][0] if k else None, tuple(st["acik"]))

    def parcalar(self, sym, tf, min_bars=50, rsi_yontemi="sma"):
        """tf_parcalari(self.bars(sym, tf), ...) ile aynı sonuç; aynı bar durumunda tekrar hesaplanmaz.
        Birden çok varyant aynı depoyu paylaştığında (V25/V26/XA-XF) aynı turda bir kez hesaplanır.
        Saf bellek içi önbellek: davranışı değiştirmez (anahtar barların imzasıdır)."""
        k = (sym, tf, min_bars, rsi_yontemi)
        imza = self._imza(sym, tf)
        c = self._onb.get(k)
        if c is not None and c[0] == imza:
            return c[1]
        v = tf_parcalari(self.bars(sym, tf), min_bars, rsi_yontemi)
        self._onb[k] = (imza, v)
        return v


# ---------------------------------------------------------------- göstergeler (pandas karşılıkları)
def ewm(xs, alpha, min_periods=0):
    """pandas .ewm(alpha=..., adjust=False, min_periods=...).mean(); yalnız baştaki None'lar desteklenir."""
    out, y, n = [], None, 0
    for x in xs:
        if x is not None:
            y = x if y is None else (1 - alpha) * y + alpha * x
            n += 1
        out.append(y if (y is not None and n >= max(min_periods, 1)) else None)
    return out


def ema(xs, span, min_periods=0):
    """_ema (9829) ve ema (3239, min_periods=length)."""
    return ewm(xs, 2.0 / (span + 1), min_periods)


def rolling_mean(xs, w):
    out = []
    for i in range(len(xs)):
        win = xs[i - w + 1:i + 1] if i >= w - 1 else None
        out.append(None if win is None or any(v is None for v in win) else sum(win) / w)
    return out


def rolling_std(xs, w):
    """pandas rolling std (ddof=1)."""
    out = []
    for i in range(len(xs)):
        if i < w - 1:
            out.append(None)
            continue
        win = xs[i - w + 1:i + 1]
        m = sum(win) / w
        out.append(math.sqrt(max(0.0, sum((v - m) ** 2 for v in win) / (w - 1))))
    return out


def rsi_sma(closes, n=14):
    """_rsi(method="sma") 6682-6716 (Cutler RSI)."""
    d = [None] + [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    up = [None if x is None else max(x, 0.0) for x in d]
    dn = [None if x is None else -min(x, 0.0) for x in d]
    mu, md = rolling_mean(up, n), rolling_mean(dn, n)
    return [None if a is None or b is None else 100.0 - 100.0 / (1.0 + a / (b + EPS)) for a, b in zip(mu, md)]


def rsi_wilder(closes, n=14):
    """_rsi(method="wilder") 6700-6705: RMA = ewm(alpha=1/n, min_periods=n)."""
    d = [None] + [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    mu = ewm([None if x is None else max(x, 0.0) for x in d], 1.0 / n, n)
    md = ewm([None if x is None else -min(x, 0.0) for x in d], 1.0 / n, n)
    return [None if a is None or b is None else 100.0 - 100.0 / (1.0 + a / (b + EPS)) for a, b in zip(mu, md)]


def rsi_hesapla(closes, yontem="sma"):
    return rsi_wilder(closes) if yontem == "wilder" else rsi_sma(closes)


def mom_z(closes, ufuk=12, pencere=48):
    """Deneysel (ATLAS'ta yok): z = ln(c_t / c_{t-ufuk}) / (sigma * sqrt(ufuk)); sigma = son `pencere` barın log
    getirilerinin örneklem std'si. Zaman serisi momentumunun oynaklığa ölçekli hali (Moskowitz, Ooi, Pedersen 2012).
    Veri yetersizse None."""
    if len(closes) < pencere + 1 or len(closes) < ufuk + 1:
        return None
    r = [math.log(closes[i] / closes[i - 1]) for i in range(len(closes) - pencere, len(closes))]
    m = sum(r) / len(r)
    sd = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
    if sd <= 0:
        return None
    return math.log(closes[-1] / closes[-1 - ufuk]) / (sd * math.sqrt(ufuk))


def bollinger(closes, n=20, k=2.0):
    """_bollinger_bands 9839-9845."""
    mid, sd = rolling_mean(closes, n), rolling_std(closes, n)
    up = [None if m is None else m + s * k for m, s in zip(mid, sd)]
    lo = [None if m is None else m - s * k for m, s in zip(mid, sd)]
    return mid, up, lo


def dmi_adx(highs, lows, closes, n=14):
    """_dmi_adx 9848-9881 (modülde son tanım; 6726'daki tanımı ezer). minus_dm, DEĞİŞTİRİLMİŞ plus_dm ile
    karşılaştırılır: eşitlikte (+DM == -DM > 0) -DM korunur. Birebir alındı."""
    m = len(closes)
    tr, pdm, mdm = [], [], []
    for i in range(m):
        if i == 0:
            tr.append(highs[0] - lows[0])
            pdm.append(0.0)
            mdm.append(0.0)
            continue
        tr.append(max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1])))
        p, q = highs[i] - highs[i - 1], -(lows[i] - lows[i - 1])
        p = p if (p > q and p > 0) else 0.0
        q = q if (q > p and q > 0) else 0.0
        pdm.append(p)
        mdm.append(q)
    a = 1.0 / n
    atr_s, ps, ms = ewm(tr, a, n), ewm(pdm, a, n), ewm(mdm, a, n)
    pdi = [None if t is None else 100 * x / (t + EPS) for x, t in zip(ps, atr_s)]
    mdi = [None if t is None else 100 * x / (t + EPS) for x, t in zip(ms, atr_s)]
    dx = [None if x is None else 100 * abs(x - y) / (x + y + EPS) for x, y in zip(pdi, mdi)]
    return pdi, mdi, ewm(dx, a, n)


def atr(highs, lows, closes, n=14):
    """_atr 6718-6721 (min_periods yok)."""
    tr = [highs[0] - lows[0]] + [max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
                                 for i in range(1, len(closes))]
    return ewm(tr, 1.0 / n)


def macd_hist(closes):
    """atlas_score_mtf 10097-10110: EMA12-EMA26, sinyal EMA9, histogram."""
    e12, e26 = ema(closes, 12), ema(closes, 26)
    line = [a - b for a, b in zip(e12, e26)]
    sig = ema(line, 9)
    return [a - b for a, b in zip(line, sig)]


def _cols(bars):
    return ([b[1] for b in bars], [b[2] for b in bars], [b[3] for b in bars], [b[4] for b in bars],
            [b[5] for b in bars])


def _mean_skip(xs):
    v = [x for x in xs if x is not None]
    return sum(v) / len(v) if v else None


# ---------------------------------------------------------------- skor motoru
def tf_parcalari(bars, min_bars=50, rsi_yontemi="sma"):
    """_calculate_tf_score_parts 9884-10011. Hacim eksikse vol_ratio = 1,0 (nötr)."""
    if len(bars) < min_bars:
        return None
    _, h, lo, c, v = _cols(bars)
    ef, es = ema(c, 9)[-1], ema(c, 21)[-1]
    _, bu, bl = bollinger(c)
    rsi = rsi_hesapla(c, rsi_yontemi)
    pdi, mdi, adx = dmi_adx(h, lo, c)
    if rsi[-1] is None or adx[-1] is None:
        return None
    win = v[-20:]
    hacim_notr = any(x is None for x in win)
    vol_ratio = 1.0 if hacim_notr else v[-1] / max(sum(win) / 20, EPS)
    bb_pos = (c[-1] - bl[-1]) / (bu[-1] - bl[-1] + EPS)
    r, rp = rsi[-1], (rsi[-3] if len(rsi) > 3 else rsi[-1])
    return {
        "trend_up": _clamp(((c[-1] - es) / (es + EPS) * 100 + 3) / 6),
        "ema_spread": _clamp(((ef - es) / (es + EPS) * 100 + 2) / 4),
        "rsi_bull": _clamp((r - 30) / 40), "rsi_overheat": _clamp((r - 70) / 15),
        "bb_strength": _clamp(bb_pos), "bb_walk": _clamp((bb_pos - 0.5) / 0.5),
        "vol_boost": _clamp(0.3 + 0.7 * _clamp((vol_ratio - 0.5) / 1.5)),
        "adx_strength": _clamp((adx[-1] - 15) / 30), "di_bias": _clamp((pdi[-1] - mdi[-1]) / 40 + 0.5),
        "raw_rsi": r, "raw_adx": adx[-1], "rsi_direction": float((r > rp) - (r < rp)),
        "vol_ratio": vol_ratio, "hacim_notr": hacim_notr, "rsi_series": rsi,
    }


def diverjans(c1h, rsi1h, lookback=20):
    """detect_rsi_divergence_leading 9237-9301 (ortalamalar NaN atlar)."""
    if len(c1h) < lookback * 2 + 5:
        return 0.0
    p1, p2 = _mean_skip(c1h[-2 * lookback:-lookback]), _mean_skip(c1h[-lookback:])
    r1, r2 = _mean_skip(rsi1h[-2 * lookback:-lookback]), _mean_skip(rsi1h[-lookback:])
    if p1 is None or p1 <= 0 or None in (r1, r2):
        return 0.0
    if (p2 - p1) / p1 * 100 > 1.0 and r2 - r1 < -3:
        return round(min(1.0, abs(r2 - r1) / 15), 3)
    return 0.0


def hacim_baskisi(bars15, lookback=20, esik=1.0):
    """detect_volume_spike_leading 9307-9386: hacim >= esik x önceki 20 bar ort. VE kırmızı mum -> SELL_PRESSURE.
    Hacim eksikse False (nötr)."""
    if len(bars15) < lookback + 5:
        return False
    vols = [b[5] for b in bars15[-(lookback + 1):]]
    if any(x is None for x in vols):
        return False
    avg = sum(vols[:-1]) / lookback
    if avg <= 0:
        return False
    last = bars15[-1]
    return vols[-1] / avg >= esik and last[4] < last[1]


def stm_blok(c15, lookback=7, esik=1.0):
    """detect_short_term_momentum_leading 9392-9463 + blok koşulu 10354 (yüzde round(.,2))."""
    if len(c15) < lookback + 1 or c15[-(lookback + 1)] <= 0:
        return False
    m = (c15[-1] - c15[-(lookback + 1)]) / c15[-(lookback + 1)] * 100
    return m <= -1.0 and round(m, 2) <= -esik


def mum_v2(bars, volume_mult=1.5):
    """detect_candle_patterns_v2 9470-9652 (yalnız ayı formasyonları + bilgi amaçlı boğalar atlandı; blok için
    yalnız ayılar önemli, ilk eşleşen döner). Hacim eksikse volume_spike=False (nötr)."""
    none = {"pattern": "NONE", "direction": "NEUTRAL", "strength": 0.0, "tier": 0}
    if len(bars) < 5:
        return none
    (o0, h0, l0, c0), (o1, h1, l1, c1), (o2, h2, l2, c2), (_, _, _, c3) = \
        [tuple(bars[-k][1:5]) for k in (1, 2, 3, 4)]
    c4 = bars[-5][4]
    vol0 = bars[-1][5]
    vols = [b[5] for b in bars[-20:]] if len(bars) >= 20 else [vol0]
    if vol0 is None or any(x is None for x in vols):
        vs = False
    else:
        avg = sum(vols) / len(vols)
        vs = vol0 > avg * volume_mult if avg > 0 else False

    def props(o, h, lo, c):
        body, rng = abs(c - o), h - lo
        return {"body": body, "range": rng, "upper": h - max(o, c), "lower": min(o, c) - lo,
                "g": c > o, "r": c < o, "br": body / max(rng, 0.0001)}
    cu, pr, p2 = props(o0, h0, l0, c0), props(o1, h1, l1, c1), props(o2, h2, l2, c2)

    def out(p, s, t):
        return {"pattern": p, "direction": "BEARISH", "strength": s, "tier": t}
    if (cu["r"] and pr["r"] and p2["r"] and c0 < c1 < c2 and o0 < c1 and o1 < c2
            and cu["br"] > 0.5 and pr["br"] > 0.5 and p2["br"] > 0.5):
        return out("THREE_BLACK_CROWS", min(1.0, 0.85 + (0.15 if vs else 0)), 1)
    if p2["g"] and p2["br"] > 0.5 and pr["br"] < 0.3 and cu["r"] and cu["br"] > 0.5 and c0 < (o2 + c2) / 2:
        gap = l1 > max(o2, c2)
        return out("EVENING_STAR", min(1.0, 0.80 + (0.10 if gap else 0) + (0.10 if vs else 0)), 1)
    if cu["r"] and pr["g"] and o0 >= c1 and c0 <= o1 and cu["body"] > pr["body"]:
        s = min(0.85, 0.6 + cu["body"] / max(pr["body"], 0.0001) * 0.1)
        return out("BEARISH_ENGULFING", min(1.0, s + 0.15) if vs else s, 1 if vs else 2)
    if cu["br"] < 0.1 and cu["upper"] > cu["range"] * 0.6 and cu["lower"] < cu["range"] * 0.1:
        return out("GRAVESTONE_DOJI", min(1.0, 0.70 + (0.15 if vs else 0)), 2)
    if pr["g"] and cu["r"] and o0 > c1 and c0 < (o1 + c1) / 2 and c0 > o1:
        pen = (c1 - c0) / max(pr["body"], 0.0001)
        return out("DARK_CLOUD_COVER", min(1.0, min(0.75, 0.55 + pen * 0.1) + (0.10 if vs else 0)), 2)
    ubr = cu["upper"] / max(cu["body"], 0.0001)
    if ubr >= 2 and cu["lower"] <= cu["body"] and cu["br"] < 0.4:
        s = min(0.75, 0.5 + ubr * 0.05)
        return out("SHOOTING_STAR", min(1.0, s + 0.15) if vs else s, 2 if vs else 3)
    if (pr["g"] and cu["r"] and pr["br"] > 0.5 and cu["br"] < 0.5 and o0 < c1 and c0 > o1
            and h0 <= h1 and l0 >= l1):
        s = min(0.55, 0.4 + pr["body"] / max(cu["body"], 0.0001) * 0.02) + (0.10 if vs else 0)
        return out("BEARISH_HARAMI", min(0.70, s), 3)
    lbr = cu["lower"] / max(cu["body"], 0.0001)
    if c1 > c4 and c1 > c3 and lbr >= 2 and cu["upper"] <= cu["body"] and cu["br"] < 0.4:
        s = min(0.55, 0.4 + lbr * 0.03) + (0.10 if vs else 0)
        return out("HANGING_MAN", min(0.70, s), 3)
    if cu["br"] < 0.1 and len(bars) >= 20 and h0 >= max(b[2] for b in bars[-20:]) * 0.995:
        return out("DOJI_AT_HIGH", min(0.60, 0.45 + (0.10 if vs else 0)), 3)
    return none


def mum_blok(bars1h, min_strength=0.5, min_tier=3):
    """get_candle_block_v2 9655-9683."""
    i = mum_v2(bars1h)
    return (i["direction"] == "BEARISH" and 0 < i["tier"] <= min_tier and i["strength"] >= min_strength), i


def atlas_skor(b15, b1h, b4h, a: Ayarlar, parcalar=None):
    """atlas_score_mtf 10014-10552: skor, eşikler, RSI kapıları ve DIV/VOL/STM/CANDLE/MOM blokları.
    Döner: dict (score, action, gate, ...) ya da yetersiz veride None.
    parcalar: önceden hesaplanmış (p15, p1, p4) tf_parcalari sonuçları (BarDeposu.parcalar önbelleği)."""
    if parcalar is None:
        parcalar = tuple(tf_parcalari(b, a.isinma_bar, a.rsi_yontemi) for b in (b15, b1h, b4h))
    p15, p1, p4 = parcalar
    if p15 is None or p1 is None or p4 is None:
        return None
    w15, w1, w4 = a.w15m, a.w1h, a.w4h
    trend = sum(w * (0.6 * p["trend_up"] + 0.4 * p["ema_spread"]) for w, p in ((w4, p4), (w1, p1), (w15, p15)))
    mom = w4 * p4["rsi_bull"] + w1 * p1["rsi_bull"] + w15 * p15["rsi_bull"]
    bb = sum(w * (0.7 * p["bb_strength"] + 0.3 * p["bb_walk"]) for w, p in ((w4, p4), (w1, p1), (w15, p15)))
    vol = 0.6 * p15["vol_boost"] + 0.4 * p1["vol_boost"]
    reg = sum(w * (0.7 * p["adx_strength"] + 0.3 * p["di_bias"]) for w, p in ((w4, p4), (w1, p1), (w15, p15)))
    r_over = 0.5 * p15["rsi_overheat"] + 0.3 * p1["rsi_overheat"] + 0.2 * p4["rsi_overheat"]
    risk = 0.65 * r_over + 0.35 * _clamp((50 - p4["raw_rsi"]) / 10)
    raw = 0.28 * trend + 0.22 * mom + 0.15 * bb + 0.12 * vol + 0.23 * reg - 0.15 * risk
    score = round(100 * _clamp(raw))
    adx4 = p4["raw_adx"]
    enter_thr, exit_thr = a.giris_esigi, a.cikis_esigi
    if adx4 > 35:
        enter_thr, exit_thr = enter_thr - 2, exit_thr + 2
    elif adx4 <= 25:
        enter_thr, exit_thr = enter_thr + 2, exit_thr - 2
    r15, r1, r4 = p15["raw_rsi"], p1["raw_rsi"], p4["raw_rsi"]
    c15, c1 = [b[4] for b in b15], [b[4] for b in b1h]
    div = diverjans(c1, p1["rsi_series"]) if len(b1h) >= 50 else 0.0
    vol_blk = hacim_baskisi(b15) if len(b15) >= 30 else False
    stm = stm_blok(c15) if len(b15) >= 12 else False
    mum_blk, mum = mum_blok(b1h)
    aligned = (p15["rsi_direction"] + p1["rsi_direction"]) / 2
    if a.rsi_kapilari:
        rsi_ok = a.rsi15_min <= r15 <= a.rsi15_max and r4 >= a.rsi4h_min and r1 >= a.rsi1h_min
        overbought = r15 > a.rsi15_max and r4 >= a.rsi4h_min and r1 >= a.rsi1h_min
    else:
        rsi_ok, overbought = True, False
    if score <= a.panik_esigi and p15["vol_boost"] >= 0.6:
        action, gate = "PANIC_EXIT", "PANIC_EXIT"
    elif score <= exit_thr:
        action, gate = "EXIT", "EXIT"
    elif score >= enter_thr and rsi_ok:
        action = "HOLD"
        if div >= 0.20:
            gate = "DIV_BLOCK"
        elif vol_blk:
            gate = "VOL_BLOCK"
        elif stm:
            gate = "STM_BLOCK"
        elif mum_blk:
            gate = "CANDLE_v2_BLOCK"
        elif aligned <= -0.5:
            gate = "MOM_BLOCK"
        else:
            action, gate = "ENTER", "ENTER"
    elif score >= enter_thr and overbought:
        action, gate = "HOLD", "RSI_OVERBOUGHT_BLOCK"
    elif score >= enter_thr:
        action, gate = "HOLD", "RSI_BLOCK"
    else:
        action, gate = "HOLD", "HOLD"
    hist = macd_hist(c1) if len(c1) >= 30 else [0.0, 0.0]
    return {
        "score": score, "score_raw": raw, "action": action, "gate": gate,
        "thresholds": {"enter": enter_thr, "exit": exit_thr, "panic": a.panik_esigi},
        "breakdown": {k: round(v * 100, 2) for k, v in
                      (("TREND", trend), ("MOM", mom), ("BB", bb), ("VOL", vol), ("REG", reg), ("RISK", risk))},
        "rsi": {"15m": r15, "1h": r1, "4h": r4}, "adx": {"15m": p15["raw_adx"], "1h": p1["raw_adx"], "4h": adx4},
        "vol_boost_15m": p15["vol_boost"], "mom_aligned": aligned, "div_bearish": div, "candle": mum["pattern"],
        "macd_hist": hist[-1], "macd_hist_prev": hist[-2] if len(hist) >= 2 else 0.0,
        "hacim_notr": [tf for tf, p in (("15m", p15), ("1h", p1)) if p["hacim_notr"]],
    }


# ---------------------------------------------------------------- 5 dk: rejim, SMC, Smart Exit
def rejim(bars5, adx_esigi=25.0):
    """detect_market_regime 8221-8284. Döner (rejim, adx)."""
    _, h, lo, c, _ = _cols(bars5)
    e8, e21 = ema(c, 8, 8)[-1], ema(c, 21, 21)[-1]
    ema_bull = e8 is not None and e21 is not None and e8 > e21
    pdi, mdi, adx = dmi_adx(h, lo, c, 14)
    a, di_bull = adx[-1], (pdi[-1] or 0) > (mdi[-1] or 0)
    if a is None:
        a, di_bull = 25.0, ema_bull
    if a > adx_esigi:
        r = "bull" if (ema_bull and di_bull) else ("bear" if (not ema_bull and not di_bull) else "range")
    else:
        r = "range"
    return r, a


def _swings(h, lo, left, right):
    """find_swing_points_smc 6803-6835."""
    n = len(h)
    sh, sl = [None] * n, [None] * n
    for i in range(left, n - right):
        if h[i] >= max(h[i - left:i]) and h[i] >= max(h[i + 1:i + right + 1]):
            sh[i] = h[i]
        if lo[i] <= min(lo[i - left:i]) and lo[i] <= min(lo[i + 1:i + right + 1]):
            sl[i] = lo[i]
    return sh, sl


def smc_sinyal(bars5, lookback=72, min_strength=1):
    """get_smc_signal 7054-7163 (find_order_blocks 6837, find_bos 6907, find_liquidity_sweeps 6968).
    Not: açık bar daima OB'ye dokunduğu için (yaş <= 72 < 100) OB_BUY fiilen hiç tetiklenmez; kod aynen taşındı."""
    o, h, lo, c, _ = _cols(bars5)
    n, idx, price = len(c), len(c) - 1, c[-1]
    signal, strength = None, 0
    at = atr(h, lo, c)
    obs = []
    for i in range(2, n - 1):
        av = at[i]
        if not abs(c[i] - o[i]) > av * 1.0:
            continue
        if c[i] > o[i] and c[i - 1] < o[i - 1]:
            obs.append(["BULLISH", i - 1])
        elif c[i] < o[i] and c[i - 1] > o[i - 1]:
            obs.append(["BEARISH", i - 1])
    for typ, j in obs:
        s, e = j + 1, min(j + 100, n)
        mit = s < e and (any(x <= h[j] for x in lo[s:e]) if typ == "BULLISH" else any(x >= lo[j] for x in h[s:e]))
        if mit or idx - j > lookback:
            continue
        if lo[j] <= price <= h[j]:
            strength += 1
            signal = "BUY" if typ == "BULLISH" else "SELL"
            break
    sh, sl = _swings(h, lo, 4, 4)
    bos, lsh, lsl = [], None, None          # find_bos'taki trend yalnız BOS/ChoCH etiketini seçer; sinyale etkisiz
    for i in range(8, n):
        if sh[i] is not None:
            lsh = sh[i]
        if sl[i] is not None:
            lsl = sl[i]
        if lsh is None or lsl is None:
            continue
        if c[i] > lsh:
            bos.append((i, "BULLISH"))
            lsh = c[i]
        elif c[i] < lsl:
            bos.append((i, "BEARISH"))
            lsl = c[i]
    for i, typ in reversed(bos):
        if idx - i <= lookback:
            if typ == "BULLISH" and signal != "SELL":
                strength += 1
                signal = signal or "BUY"
                break
            if typ == "BEARISH" and signal != "BUY":
                strength += 1
                signal = signal or "SELL"
                break
    sweeps, ah, al = [], {}, {}
    for i in range(n):
        if sh[i] is not None:
            ah[i] = sh[i]
        if sl[i] is not None:
            al[i] = sl[i]
        for j, sp in list(ah.items()):
            if j >= i - 4 or sp <= 0:
                continue
            if 0.1 <= (h[i] - sp) / sp * 100 <= 2.0:
                rev = i + 3 < n and all(x < sp for x in c[i + 1:i + 4])
                sweeps.append((i, "HIGH", rev))
                del ah[j]
                break
        for j, sp in list(al.items()):
            if j >= i - 4 or sp <= 0:
                continue
            if 0.1 <= (sp - lo[i]) / sp * 100 <= 2.0:
                rev = i + 3 < n and all(x > sp for x in c[i + 1:i + 4])
                sweeps.append((i, "LOW", rev))
                del al[j]
                break
    for i, typ, rev in reversed(sweeps):
        if idx - i <= lookback and rev:
            if typ == "LOW" and signal != "SELL":
                strength += 1
                signal = signal or "BUY"
                break
            if typ == "HIGH" and signal != "BUY":
                strength += 1
                signal = signal or "SELL"
                break
    return signal if strength >= min_strength else None


def smart_exit(bars5, a: Ayarlar):
    """check_smart_exit 7595-7837 + otomatik satış koşulu 15181-15188 (CRITICAL/HIGH ve HARD_EXIT).
    Otomatik satmayan LOW/MEDIUM tetikleyiciler (supply zone, detaylı diverjans, warning bandı) atlandı.
    Döner: tetikleyici adı ya da None."""
    if len(bars5) < 50:
        return None
    _, h, _, c, v = _cols(bars5)
    rsi = rsi_hesapla(c, a.rsi_yontemi)
    r = rsi[-1]
    if r is None:
        return None
    mid, sd = rolling_mean(c, 20)[-1], rolling_std(c, 20)[-1]
    bb_up = mid + 2 * sd
    if r > a.rsi_climax:
        return "RSI_CLIMAX"
    if r > a.rsi_danger:
        rh = max(x for x in rsi[-5:] if x is not None)
        if c[-1] >= max(h[-5:]) * 0.998 and r < rh - 2.0:
            return "RSI_DIVERGENCE_DANGER"
    if (h[-1] - bb_up) / bb_up * 100 > a.bb_exit_pct and r > a.rsi_warning:
        return "BB_BLAST"
    win = v[-20:]
    if len(bars5) >= 30 and not any(x is None for x in win):      # detect_volume_climax 7490-7551
        vs = sum(win) / 20
        if vs != 0 and h[-1] > bb_up * 1.01 and v[-1] / vs >= a.hacim_klima_kat:
            return "VOLUME_CLIMAX"
    return None


# ---------------------------------------------------------------- strateji
class SadikAtlas:
    def __init__(self, gec_giris_freni: bool = False, ayarlar: Ayarlar | None = None, depo: BarDeposu | None = None):
        """depo: birden çok varyant tek bar deposunu paylaşabilir (sembol başına ~50 KB JSON). Paylaşılan depo
        state()'e yazılmaz; sahibi ayrıca saklar. Aynı görüntüyle tekrar güncelleme etkisizdir (idempotent)."""
        a = ayarlar or Ayarlar()
        if gec_giris_freni and a.skor_tavani is None:
            a.skor_tavani = 88
        self.a = a
        self.bars = depo if depo is not None else BarDeposu()
        self._depo_paylasimli = depo is not None
        self.skor = {}          # sym -> son skor (LWM için; yoksa 50, ATLAS 4669)
        self.sinyal = {}        # sym -> son değerlendirmede tam giriş sinyali ("UI BUY", 4958-4969)
        self.son_giris_deg = {}
        self.son_cikis_deg = {}
        self.son_islem = {}     # sym -> ts (60 sn cooldown, last_buy_timestamps)
        self.kayip_cd = {}      # sym -> bitiş ts
        self.islemler = []      # [ts, sym, yüzde] son 20 (global)
        self.coin_islem = {}    # sym -> son 20 yüzde
        self.ks = {"paused_until": None, "last_pause_end": None, "coins": {}}
        self.lwm = {}
        self.bekleyen = {}      # sym -> {"ref", "ts"}
        self.hwm = {}           # sym -> [entry_ts, hwm]
        self.acik_ts = {}
        self.cikis_sebebi = {}
        self.gerekce = {}

    # ---- veri
    def on_snapshot(self, ts_ms, snapshot_by_symbol):
        for sym, s in snapshot_by_symbol.items():
            self.bars.guncelle(sym, ts_ms, s.get("close"), {tf: s.get(f) for tf, f in HACIM_ALANI.items()})

    def isindi(self, sym):
        return all(len(self.bars.bars(sym, tf)) >= self.a.isinma_bar for tf in TF_MS)

    def last_reason(self, symbol):
        return self.gerekce.get(symbol)

    def _r(self, sym, ts, karar, kapi, **kw):
        self.gerekce[sym] = {"ts": ts, "karar": karar, "kapi": kapi, **kw}

    # ---- değerlendirme
    def _skor(self, sym):
        a = self.a
        p = tuple(self.bars.parcalar(sym, tf, a.isinma_bar, a.rsi_yontemi) for tf in ("15m", "1h", "4h"))
        return atlas_skor(self.bars.bars(sym, "15m"), self.bars.bars(sym, "1h"), self.bars.bars(sym, "4h"), a, p)

    def _degerlendir(self, sym):
        """Tam giriş sinyali (G5 madde 1-10 + V26 freni). Döner (sinyal, kapı, skor_dict)."""
        b5 = self.bars.bars(sym, "5m")
        sk = self._skor(sym)
        if sk is None:
            return False, "YETERSIZ_VERI", None
        self.skor[sym] = sk["score"]
        if sk["action"] != "ENTER":
            return False, sk["gate"], sk
        if self.a.mom_z_min is not None:
            z = mom_z([b[4] for b in self.bars.bars(sym, "1h")])
            if z is None or z < self.a.mom_z_min:
                return False, "MOM_Z_BLOCK", sk
        if self.a.skor_tavani is not None and sk["score"] > self.a.skor_tavani:
            return False, "GEC_GIRIS_FRENI", sk
        _, adx5 = rejim(b5, self.a.adx_esigi)
        if adx5 < self.a.adx_esigi:                                   # 11037-11050
            return False, "LOW_ADX_BLOCK", sk
        if not (sk["macd_hist"] > 0 and sk["macd_hist"] > sk["macd_hist_prev"]):   # 11052-11072
            return False, "MACD_RISING_BLOCK", sk
        if len(b5) > 50 and rejim(b5, self.a.adx_esigi)[0] == "bear":  # 14786-14791
            return False, "REGIME_BEAR", sk
        if len(b5) >= 50 and smc_sinyal(b5) != "BUY":                 # 14811-14831
            return False, "SMC_BLOCK", sk
        return True, "SINYAL", sk

    def _kill_switch(self, sym, ts):
        """KillSwitchManager.check_can_trade 2580-2660; kayıp = yüzde <= 0."""
        k, a = self.ks, self.a
        if k["paused_until"] is not None:
            if ts >= k["paused_until"]:
                k["paused_until"], k["last_pause_end"] = None, ts
            else:
                return "KILL_SWITCH_PAUSED"
        cu = k["coins"].get(sym)
        if cu is not None:
            if ts >= cu:
                del k["coins"][sym]
            else:
                return "KILL_SWITCH_COIN"
        if k["last_pause_end"] is not None and ts - k["last_pause_end"] < 5 * 60_000:
            return None
        son = [x[2] for x in self.islemler[-20:]]
        if len(son) >= 5:
            streak = best = 0
            for p in reversed(son):
                streak = streak + 1 if p <= 0 else 0
                best = max(best, streak)
            if best >= a.ks_ardisik:
                k["paused_until"] = ts + a.ks_sure_dk * 60_000
                return "KILL_SWITCH_TRIGGER"
        n = 0
        for p in reversed(self.coin_islem.get(sym, [])):
            if p > 0:
                break
            n += 1
        if n >= a.ks_coin_ardisik:          # Not: süre bitince seri aynıysa hemen yeniden tetiklenir (ATLAS'taki gibi)
            k["coins"][sym] = ts + a.ks_coin_sure_dk * 60_000
            return "KILL_SWITCH_COIN_TRIGGER"
        return None

    def _yonetim(self, sym, ts, lwm_dahil=True):
        ks = self._kill_switch(sym, ts)
        if ks:
            return ks
        if lwm_dahil and self._lwm_aktif(sym):
            return "LWM_TAKIP"
        if ts - self.son_islem.get(sym, -10**15) < self.a.cooldown_sn * 1000:
            return "COOLDOWN"
        if ts < self.kayip_cd.get(sym, -10**15):
            return "KAYIP_COOLDOWN"
        return None

    # ---- LWM (LWMReentryManager 373-713)
    def _lwm_aktif(self, sym):
        d = self.lwm.get(sym)
        return self.a.lwm and d is not None and d["status"] != "stopped"

    def _lwm_baslat(self, sym, fiyat):
        a = self.a
        if not a.lwm:
            return
        ex = self.lwm.get(sym)
        if ex is not None:
            if ex["status"] != "stopped":
                return                                      # already_tracking
            del self.lwm[sym]
        if len(self.lwm) >= 10 or self.skor.get(sym, 50) / 100 < a.lwm_skor_min:
            return
        self.lwm[sym] = {"sl": fiyat, "lwm": fiyat, "status": "waiting_drop", "count": 0, "reentry_price": 0.0,
                         "updates": 0}

    def _lwm_guncelle(self, sym, px):
        """update 502-546; True = yeniden giriş denemesi (REENTRY)."""
        d, a = self.lwm.get(sym), self.a
        if not self._lwm_aktif(sym) or px is None:
            return False
        d["updates"] += 1
        pup = self.skor.get(sym, 50) / 100
        if pup < a.lwm_skor_min or d["count"] >= a.lwm_maks_giris:
            del self.lwm[sym]
            return False
        if d["status"] == "ready_reentry":
            return True
        if px >= d["sl"] * (1 + a.lwm_kacis_pct / 100):
            del self.lwm[sym]                               # tren kaçtı
            return False
        if d["status"] == "waiting_drop":
            d["lwm"] = min(d["lwm"], px)
            if px <= d["sl"] * (1 - a.lwm_dusus_pct / 100):
                d["status"] = "tracking_lwm"
            return False
        if px < d["lwm"]:
            d["lwm"] = px
            return False
        if px >= d["lwm"] * (1 + a.lwm_donus_pct / 100) and pup >= 0.5:
            d["status"], d["reentry_price"] = "ready_reentry", px
            return True
        return False

    def _lwm_yeniden_giris(self, sym, ts):
        """should_reentry 616-634 + _handle_lwm_reentry 4679-5160. Düzeltme: kill switch ve kayıp cooldown'u da."""
        d = self.lwm[sym]
        if d["updates"] < 5:
            return None
        engel = self._yonetim(sym, ts, lwm_dahil=False)
        if engel is None and self.a.lwm_ui_sinyal and not self.sinyal.get(sym):
            engel = "LWM_UI_SINYAL_YOK"
        if engel:
            return engel                                    # durum ready_reentry olarak kalır (restore)
        d["count"] += 1
        if d["count"] >= self.a.lwm_maks_giris:
            del self.lwm[sym]
        else:
            d["status"], d["lwm"] = "waiting_drop", d["reentry_price"]
        self.son_islem[sym] = ts
        return "GIRIS"

    # ---- API
    def entry(self, symbol, s, ctx):
        ts, sym, a = ctx["ts"], symbol, self.a
        if self.acik_ts.get(sym) == ts:
            return False
        close = s.get("close")
        bek = self.bekleyen.pop(sym, None)
        if bek is not None:                                 # kovalamama teyidi (dinamik kayma 6187-6332)
            px = max(x for x in (s.get("ask"), close) if x) if (s.get("ask") or close) else None
            if ts - bek["ts"] > BAYAT_SINYAL_MS or px is None:
                self._r(sym, ts, "red", "BAYAT_SINYAL", ref=bek["ref"])
                return False
            if px > bek["ref"] * (1 + a.kovalama_pct / 100):
                self._r(sym, ts, "red", "KOVALAMA", ref=bek["ref"], fiyat=px)
                return False
            self._r(sym, ts, "giris", "ENTER", ref=bek["ref"], fiyat=px, **bek["ozet"])
            return True
        if self._lwm_guncelle(sym, close):
            sonuc = self._lwm_yeniden_giris(sym, ts)
            if sonuc == "GIRIS":
                self._r(sym, ts, "giris", "LWM_REENTRY", skor=self.skor.get(sym), lwm=dict(self.lwm.get(sym, {})))
                return True
            if sonuc:
                self._r(sym, ts, "red", sonuc, lwm=dict(self.lwm[sym]))
        if ts - self.son_giris_deg.get(sym, -10**15) < DEGERLENDIRME_MS:
            return False
        self.son_giris_deg[sym] = ts
        if not self.isindi(sym):
            self._r(sym, ts, "isinma", "ISINMA", bar={tf: len(self.bars.bars(sym, tf)) for tf in TF_MS},
                    gereken=a.isinma_bar)
            return False
        ok, kapi, sk = self._degerlendir(sym)
        self.sinyal[sym] = ok
        ozet = _ozet(sk)
        if not ok:
            self._r(sym, ts, "red", kapi, **ozet)
            return False
        engel = self._yonetim(sym, ts)
        if engel:
            self._r(sym, ts, "red", engel, **ozet)
            return False
        self.son_islem[sym] = ts
        if not close:
            return False
        self.bekleyen[sym] = {"ref": close, "ts": ts, "ozet": ozet}
        self._r(sym, ts, "bekle", "KOVALAMA_TEYIDI", ref=close, **ozet)
        return False

    def exit(self, p, s, ctx):
        ts, sym, a = ctx["ts"], p.symbol, self.a
        self.acik_ts[sym] = ts
        h = self.hwm.get(sym)
        if h is None or h[0] != p.entry_ts:
            h = self.hwm[sym] = [p.entry_ts, p.entry_price]
        close, bid = s.get("close"), s.get("bid")
        px = min(x for x in (bid, close) if x) if (bid or close) else None
        why = None
        if a.iz_suren_pct is not None and px is not None and px <= h[1] * (1 - a.iz_suren_pct / 100):
            why = "ATLAS_IZ_SUREN"
        elif a.atr_stop_kat is not None and px is not None and self._atr_stop(sym, h[1], px):
            why = "ATR_IZ_SUREN"
        elif a.zaman_stopu_dk is not None and ts - p.entry_ts >= a.zaman_stopu_dk * 60_000:
            why = "ZAMAN_STOPU"
        if close and close > h[1]:
            h[1] = close
        if why is None and ts - self.son_cikis_deg.get(sym, -10**15) >= DEGERLENDIRME_MS and self.isindi(sym):
            self.son_cikis_deg[sym] = ts
            sk = self._skor(sym)
            if sk is not None:
                self.skor[sym] = sk["score"]
                if sk["action"] == "PANIC_EXIT":
                    why = "ATLAS_PANIK"
                elif sk["action"] == "EXIT":
                    why = "ATLAS_SKOR_CIKIS"
            if why is None and a.smart_exit:
                t = smart_exit(self.bars.bars(sym, "5m"), a)
                why = f"SMART_{t}" if t else None
            if why:
                self.son_islem[sym] = ts                    # 15502: SELL sinyali zaman damgası
            self._r(sym, ts, "cikis" if why else "tut", why or "TUT", hwm=h[1], **_ozet(sk))
        elif why:
            self._r(sym, ts, "cikis", why, hwm=h[1], fiyat=px)
        if why:
            self.cikis_sebebi[sym] = why
        return why

    def _atr_stop(self, sym, hwm, px):
        b = self.bars.bars(sym, "15m")
        if len(b) < 15:
            return False
        at = atr([x[2] for x in b], [x[3] for x in b], [x[4] for x in b])[-1]
        return px <= hwm - self.a.atr_stop_kat * at

    def on_exit(self, symbol, ts, exit_price, pnl, reason=None, cost=50.0):
        sym = symbol
        reason = reason or self.cikis_sebebi.pop(sym, "")
        pct = pnl / cost * 100
        self.islemler = (self.islemler + [[ts, sym, pct]])[-20:]
        self.coin_islem[sym] = (self.coin_islem.get(sym, []) + [pct])[-20:]
        if pct < 0:                                         # _set_loss_cooldown 1158-1203
            lo, hi = self.a.kayip_cd_esik
            sec = self.a.kayip_cd_sn[2] if -pct > hi else (self.a.kayip_cd_sn[1] if -pct > lo else self.a.kayip_cd_sn[0])
            self.kayip_cd[sym] = ts + sec * 1000
        self.hwm.pop(sym, None)
        self.acik_ts.pop(sym, None)
        if "IZ_SUREN" in str(reason).upper():               # 4120-4128: yalnız SL/TRAILING sonrası
            self._lwm_baslat(sym, exit_price)

    # ---- kalıcılık
    _ALANLAR = ("skor", "sinyal", "son_giris_deg", "son_cikis_deg", "son_islem", "kayip_cd", "islemler",
                "coin_islem", "ks", "lwm", "bekleyen", "hwm", "acik_ts", "cikis_sebebi")

    def state(self):
        st = {k: getattr(self, k) for k in self._ALANLAR}
        if not self._depo_paylasimli:
            st["bars"] = self.bars.state()
        st["ayarlar"] = asdict(self.a)
        return st

    def load(self, st):
        for k in self._ALANLAR:
            if k in st:
                setattr(self, k, st[k])
        if "bars" in st and not self._depo_paylasimli:
            self.bars.load(st["bars"])


def _ozet(sk):
    if not sk:
        return {}
    return {"skor": sk["score"], "esikler": sk["thresholds"], "bilesenler": sk["breakdown"],
            "rsi": {k: round(v, 2) for k, v in sk["rsi"].items()}, "skor_kapisi": sk["gate"],
            "hacim_notr": sk["hacim_notr"]}


# Önerilen deneysel ayar setleri (SADIK_ATLAS.md §5). Değerler yuvarlak/teorik; geçmiş veriyle ayarlanmadı.
# Kayda (DENEMELER.md) ana oturum karar verir; kaydedildikten sonra değiştirilmez.
DENEYSEL = {
    "XA_erken_giris": {"giris_esigi": 65, "cikis_esigi": 60, "rsi_kapilari": False},
    "XB_yalniz_skor": {"rsi_kapilari": False},
    "XC_skor_zaman": {"iz_suren_pct": None, "zaman_stopu_dk": 240},
    "XD_lwm_firsat": {"giris_esigi": 65, "cikis_esigi": 60, "rsi_kapilari": False, "lwm_ui_sinyal": False},
    "XE_oynaklik": {"rsi_kapilari": False, "mom_z_min": 2.0, "iz_suren_pct": None, "atr_stop_kat": 3.0},
    "XF_wilder_rsi": {"rsi_yontemi": "wilder"},
}


def deneysel(ad):
    return SadikAtlas(False, Ayarlar(**DENEYSEL[ad]))
