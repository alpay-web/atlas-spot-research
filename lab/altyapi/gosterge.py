"""Artımlı gösterge motoru (saf Python stdlib). İki aile, açıkça ayrı:

- ``tv_uyumlu``: Pine ``ta.*`` tanımları (TradingView alanlarıyla karşılaştırmak için).
  SMA tohumlu EMA/RMA, Wilder RSI (kayıp 0 -> 100), BB ddof=0, ATR = RMA(TR), DMI/ADX (Pine ``ta.dmi`` örneği,
  ``ta.tr`` ilk barda na), MACD 12/26/9. Referans: wickline public/js/indicators.js (MIT) ve Pine belgesi.
- ``atlas_sadik``: ATLAS v95.4 (/home/claude/atlas/src/atlas.py) satırlarıyla birebir:
  - EMA: ``ewm(span, adjust=False)`` ilk değerle tohumlanır; ``min_periods`` yalnız maskeler (3239-3240, 9829-9831).
  - RSI: ``_rsi`` (6682-6716), varsayılan yöntem "sma" (Cutler). ``rs = up/(down+1e-12)``: düz pencerede RSI = 0.
  - BB: ``rolling(n).std()`` pandas ddof=1 (9839-9846, 8184-8189). Bantlar TV'den √(n/(n-1)) kat geniş.
  - ATR: ``tr.ewm(alpha=1/n, adjust=False)``, maske yok, ilk barda TR = H-L (6718-6721).
  - DMI/ADX: varsayılan "9848" sürümü (tf skoru, 9848-9880): -DM koşulu süzülmüş +DM ile kıyaslanır
    (up == dn > 0 iken -DM = dn). "6726" sürümü (make_features, 6726-6765) ham up ile kıyaslar. Paydalarda +1e-12.
  - MACD: ``ema`` (3239, min_periods maskeli) ile 12/26/9 (8175-8177). ATLAS özniteliği (macd-signal)/close*100'dür;
    burada ham değerler döner.
  - make_features'taki ``fillna(50)`` (8130) uygulanmaz; ısınmada değer None'dır.

Arayüz (talipp esinli): ``add(x)`` yeni bar, ``update(x)`` son (açık) barı yeniden hesaplar, ``deger`` son değer,
``n`` bar sayısı, ``durum()``/``yukle()`` JSON'a yazılabilir durum. Isınmada değer None.
Tasarım: her göstergenin durumu değişmez bir demettir; ``_adim(durum, x) -> (yeni_durum, deger)`` saftır.
``update`` son ``add``'den önceki durumdan yeniden adım atar; böylece açık mum istenildiği kadar güncellenebilir.

Kural 2: bu dosya yalnız formül içerir; hiçbir parametre veriye göre seçilmez. Varsayılan uzunluklar
(14, 20, 2, 9/21, 12/26/9) ATLAS ve TradingView varsayılanlarıdır.
"""
from types import SimpleNamespace

EPS_ATLAS = 1e-12


def _tup(x):
    """JSON'dan gelen listeleri demete çevirir (durum demetlerden oluşur)."""
    if isinstance(x, list):
        return tuple(_tup(v) for v in x)
    return x


def hlc(x):
    """Mum girdisi: .high/.low/.close öznitelikli nesne, sözlük ya da (high, low, close) demeti."""
    if hasattr(x, "high"):
        return float(x.high), float(x.low), float(x.close)
    if isinstance(x, dict):
        return float(x["high"]), float(x["low"]), float(x["close"])
    return float(x[0]), float(x[1]), float(x[2])


def kapanis(x):
    if x is None or isinstance(x, (int, float)):
        return x
    if hasattr(x, "close"):
        return float(x.close)
    if isinstance(x, dict):
        return float(x["close"])
    return float(x[2])


class Gosterge:
    """Temel sınıf. Alt sınıflar ``_bas()`` ve ``_adim(s, x)`` tanımlar."""

    def __init__(self):
        self._s = self._bas()
        self._onceki = None
        self.deger = None
        self.n = 0

    def _bas(self):
        raise NotImplementedError

    def _adim(self, s, x):
        raise NotImplementedError

    def add(self, x):
        self._onceki = self._s
        self._s, self.deger = self._adim(self._s, x)
        self.n += 1
        return self.deger

    def update(self, x):
        """Son girdiyi x ile değiştirir (açık mum). Hiç girdi yoksa add gibi davranır."""
        if self._onceki is None:
            return self.add(x)
        self._s, self.deger = self._adim(self._onceki, x)
        return self.deger

    ekle = add
    guncelle = update

    def durum(self):
        return {"s": self._s, "o": self._onceki, "d": self.deger, "n": self.n}

    def yukle(self, d):
        self._s = _tup(d["s"])
        self._onceki = _tup(d["o"])
        self.deger = _tup(d["d"])
        self.n = d["n"]


# ======================= ortak adım fonksiyonları (saf) =======================
def _sma_adim(n, w, x):
    if x is None:
        return w, None
    w = (w + (x,))[-n:]
    return w, (sum(w) / n if len(w) == n else None)


def _ema_sma_tohum_adim(n, alpha, s, x):
    """Pine ta.ema / ta.rma: ilk n değerin SMA'sı tohum. None girdi atlanır."""
    k, acc, prev = s
    if x is None:
        return s, None
    if prev is None:
        k, acc = k + 1, acc + x
        if k == n:
            prev = acc / n
        return (k, acc, prev), prev
    prev = alpha * x + (1 - alpha) * prev
    return (k, acc, prev), prev


_EMA_BAS = (0, 0.0, None)


def _ewm_adim(alpha, min_periods, s, x):
    """pandas ewm(adjust=False): ilk geçerli değerle tohum; min_periods yalnız maskeler. None girdi atlanır
    (öndeki NaN'ler için pandas davranışı)."""
    k, prev = s
    if x is None:
        return s, None
    prev = x if prev is None else alpha * x + (1 - alpha) * prev
    k += 1
    return (k, prev), (prev if k >= min_periods else None)


_EWM_BAS = (0, None)


def _bb_deger(w, n, mult, ddof):
    if len(w) < n:
        return None
    m = sum(w) / n
    sd = (sum((v - m) ** 2 for v in w) / (n - ddof)) ** 0.5
    return (m, m + mult * sd, m - mult * sd)


def _tr(h, low, pc):
    return max(h - low, abs(h - pc), abs(low - pc))


# ======================= tv_uyumlu =======================
class TvSMA(Gosterge):
    def __init__(self, n):
        self.n_ = n
        super().__init__()

    def _bas(self):
        return ()

    def _adim(self, s, x):
        return _sma_adim(self.n_, s, kapanis(x))


class TvEMA(Gosterge):
    """Pine ta.ema: SMA tohumlu, alfa = 2/(n+1)."""

    def __init__(self, n, alpha=None):
        self.n_, self.alpha = n, (2 / (n + 1) if alpha is None else alpha)
        super().__init__()

    def _bas(self):
        return _EMA_BAS

    def _adim(self, s, x):
        return _ema_sma_tohum_adim(self.n_, self.alpha, s, kapanis(x))


class TvRMA(TvEMA):
    """Pine ta.rma (Wilder): alfa = 1/n, SMA tohumlu."""

    def __init__(self, n):
        super().__init__(n, 1 / n)


class TvRSI(Gosterge):
    """Pine ta.rsi: kazanç/kayıp RMA; kayıp 0 -> 100, kazanç 0 -> 0."""

    def __init__(self, n=14):
        self.n_ = n
        super().__init__()

    def _bas(self):
        return (None, _EMA_BAS, _EMA_BAS)

    def _adim(self, s, x):
        x = kapanis(x)
        prev, sg, sl = s
        if prev is None:
            return (x, sg, sl), None
        ch = x - prev
        a = 1 / self.n_
        sg, ag = _ema_sma_tohum_adim(self.n_, a, sg, max(ch, 0.0))
        sl, al = _ema_sma_tohum_adim(self.n_, a, sl, max(-ch, 0.0))
        if ag is None:
            v = None
        elif al == 0:
            v = 100.0
        elif ag == 0:
            v = 0.0
        else:
            v = 100 - 100 / (1 + ag / al)
        return (x, sg, sl), v


class _BB(Gosterge):
    DDOF = 0

    def __init__(self, n=20, mult=2.0):
        self.n_, self.mult = n, mult
        super().__init__()

    def _bas(self):
        return ()

    def _adim(self, s, x):
        x = kapanis(x)
        w = (s + (x,))[-self.n_:]
        return w, _bb_deger(w, self.n_, self.mult, self.DDOF)


class TvBB(_BB):
    """Değer: (orta, üst, alt). Pine ta.stdev sapmalı (ddof=0)."""
    DDOF = 0


class TvATR(Gosterge):
    """Pine ta.atr: RMA(ta.tr(true)); ilk barda TR = H-L."""

    def __init__(self, n=14):
        self.n_ = n
        super().__init__()

    def _bas(self):
        return (None, _EMA_BAS)

    def _adim(self, s, x):
        h, low, c = hlc(x)
        pc, sr = s
        tr = h - low if pc is None else _tr(h, low, pc)
        sr, v = _ema_sma_tohum_adim(self.n_, 1 / self.n_, sr, tr)
        return (c, sr), v


class TvDMI(Gosterge):
    """Pine ta.dmi(diLen, adxLen) belgesindeki örnek. Değer: (+DI, -DI, ADX); ADX ısınırken (+DI, -DI, None).
    TR ilk barda na (ta.tr = ta.tr(false)); TR ortalaması 0 ise DI önceki değerinde kalır (fixnan)."""

    def __init__(self, n=14, adx_n=None):
        self.n_, self.adx_n = n, (adx_n or n)
        self.dm_son = None
        super().__init__()

    def _bas(self):
        return (None, None, None, _EMA_BAS, _EMA_BAS, _EMA_BAS, _EMA_BAS, 0.0, 0.0)

    def _adim(self, s, x):
        h, low, c = hlc(x)
        ph, pl, pc, st, sp, sm, sa, lp, lm = s
        if ph is None:
            return (h, low, c, st, sp, sm, sa, lp, lm), None
        up, dn = h - ph, pl - low
        pdm = up if (up > dn and up > 0) else 0.0
        mdm = dn if (dn > up and dn > 0) else 0.0
        self.dm_son = (pdm, mdm)
        a = 1 / self.n_
        st, t = _ema_sma_tohum_adim(self.n_, a, st, _tr(h, low, pc))
        sp, p = _ema_sma_tohum_adim(self.n_, a, sp, pdm)
        sm, m = _ema_sma_tohum_adim(self.n_, a, sm, mdm)
        if t is None:
            return (h, low, c, st, sp, sm, sa, lp, lm), None
        if t != 0:
            lp, lm = 100 * p / t, 100 * m / t
        tot = lp + lm
        sa, adx = _ema_sma_tohum_adim(self.adx_n, 1 / self.adx_n, sa, abs(lp - lm) / (tot if tot != 0 else 1))
        return (h, low, c, st, sp, sm, sa, lp, lm), (lp, lm, None if adx is None else 100 * adx)


class TvMACD(Gosterge):
    """Değer: (macd, sinyal, histogram); sinyal ısınırken (macd, None, None)."""

    def __init__(self, hizli=12, yavas=26, sinyal=9):
        self.f, self.y, self.g = hizli, yavas, sinyal
        super().__init__()

    def _bas(self):
        return (_EMA_BAS, _EMA_BAS, _EMA_BAS)

    def _adim(self, s, x):
        x = kapanis(x)
        sf, sy, sg = s
        sf, f = _ema_sma_tohum_adim(self.f, 2 / (self.f + 1), sf, x)
        sy, y = _ema_sma_tohum_adim(self.y, 2 / (self.y + 1), sy, x)
        m = f - y if (f is not None and y is not None) else None
        sg, sig = _ema_sma_tohum_adim(self.g, 2 / (self.g + 1), sg, m)
        if m is None:
            return (sf, sy, sg), None
        return (sf, sy, sg), (m, sig, None if sig is None else m - sig)


# ======================= atlas_sadik =======================
class AtlasEMA(Gosterge):
    """atlas.py:9829-9831 ``_ema`` (min_periods=0) ve 3239-3240 ``ema`` (min_periods=n)."""

    def __init__(self, n, min_periods=0):
        self.n_, self.mp = n, min_periods
        super().__init__()

    def _bas(self):
        return _EWM_BAS

    def _adim(self, s, x):
        return _ewm_adim(2 / (self.n_ + 1), self.mp, s, kapanis(x))


class AtlasRSI(Gosterge):
    """atlas.py:6682-6716 ``_rsi``. yontem: "sma" (ATLAS varsayılanı, 5381/8094/10042), "wilder", "ema"."""

    def __init__(self, n=14, yontem="sma"):
        if yontem not in ("sma", "wilder", "ema"):
            raise ValueError(yontem)
        self.n_, self.yontem = n, yontem
        super().__init__()

    def _bas(self):
        return (None, (), ()) if self.yontem == "sma" else (None, _EWM_BAS, _EWM_BAS)

    def _adim(self, s, x):
        x = kapanis(x)
        prev, su, sd = s
        if prev is None:
            return (x, su, sd), None
        d = x - prev
        up, dn = max(d, 0.0), max(-d, 0.0)
        if self.yontem == "sma":
            su, mu = _sma_adim(self.n_, su, up)
            sd, md = _sma_adim(self.n_, sd, dn)
        elif self.yontem == "wilder":
            su, mu = _ewm_adim(1 / self.n_, self.n_, su, up)
            sd, md = _ewm_adim(1 / self.n_, self.n_, sd, dn)
        else:
            su, mu = _ewm_adim(2 / (self.n_ + 1), 0, su, up)
            sd, md = _ewm_adim(2 / (self.n_ + 1), 0, sd, dn)
        if mu is None or md is None:
            return (x, su, sd), None
        rs = mu / (md + EPS_ATLAS)
        return (x, su, sd), 100.0 - 100.0 / (1.0 + rs)


class AtlasBB(_BB):
    """atlas.py:9839-9846: rolling(n).std() -> ddof=1."""
    DDOF = 1


class AtlasATR(Gosterge):
    """atlas.py:6718-6721: tr.ewm(alpha=1/n, adjust=False), maske yok; ilk barda TR = H-L."""

    def __init__(self, n=14):
        self.n_ = n
        super().__init__()

    def _bas(self):
        return (None, _EWM_BAS)

    def _adim(self, s, x):
        h, low, c = hlc(x)
        pc, se = s
        tr = h - low if pc is None else _tr(h, low, pc)
        se, v = _ewm_adim(1 / self.n_, 0, se, tr)
        return (c, se), v


class AtlasDMI(Gosterge):
    """atlas.py:9848-9880 (surum="9848", tf skoru) veya 6726-6765 (surum="6726", make_features).
    İlk barda +DM = -DM = 0 (pandas where NaN -> 0), TR = H-L. Değer: (+DI, -DI, ADX)."""

    def __init__(self, n=14, surum="9848"):
        if surum not in ("9848", "6726"):
            raise ValueError(surum)
        self.n_, self.surum = n, surum
        self.dm_son = None
        super().__init__()

    def _bas(self):
        return (None, None, None, _EWM_BAS, _EWM_BAS, _EWM_BAS, _EWM_BAS)

    def _adim(self, s, x):
        h, low, c = hlc(x)
        ph, pl, pc, st, sp, sm, sa = s
        if ph is None:
            pdm = mdm = 0.0
            tr = h - low
        else:
            up, dn = h - ph, pl - low
            pdm = up if (up > dn and up > 0) else 0.0
            ref = pdm if self.surum == "9848" else up
            mdm = dn if (dn > ref and dn > 0) else 0.0
            tr = _tr(h, low, pc)
        self.dm_son = (pdm, mdm)
        a = 1 / self.n_
        st, t = _ewm_adim(a, self.n_, st, tr)
        sp, p = _ewm_adim(a, self.n_, sp, pdm)
        sm, m = _ewm_adim(a, self.n_, sm, mdm)
        if t is None:
            return (h, low, c, st, sp, sm, sa), None
        pdi = 100 * p / (t + EPS_ATLAS)
        mdi = 100 * m / (t + EPS_ATLAS)
        dx = 100 * abs(pdi - mdi) / (pdi + mdi + EPS_ATLAS)
        sa, adx = _ewm_adim(a, self.n_, sa, dx)
        return (h, low, c, st, sp, sm, sa), (pdi, mdi, adx)


class AtlasMACD(Gosterge):
    """atlas.py:8175-8177 (ema = 3239 sürümü, min_periods maskeli). Değer: (macd, sinyal, histogram)."""

    def __init__(self, hizli=12, yavas=26, sinyal=9):
        self.f, self.y, self.g = hizli, yavas, sinyal
        super().__init__()

    def _bas(self):
        return (_EWM_BAS, _EWM_BAS, _EWM_BAS)

    def _adim(self, s, x):
        x = kapanis(x)
        sf, sy, sg = s
        sf, f = _ewm_adim(2 / (self.f + 1), self.f, sf, x)
        sy, y = _ewm_adim(2 / (self.y + 1), self.y, sy, x)
        m = f - y if (f is not None and y is not None) else None
        sg, sig = _ewm_adim(2 / (self.g + 1), self.g, sg, m)
        if m is None:
            return (sf, sy, sg), None
        return (sf, sy, sg), (m, sig, None if sig is None else m - sig)


tv_uyumlu = SimpleNamespace(SMA=TvSMA, EMA=TvEMA, RMA=TvRMA, RSI=TvRSI, BB=TvBB, ATR=TvATR, DMI=TvDMI, MACD=TvMACD)
atlas_sadik = SimpleNamespace(SMA=TvSMA, EMA=AtlasEMA, RSI=AtlasRSI, BB=AtlasBB, ATR=AtlasATR, DMI=AtlasDMI,
                              MACD=AtlasMACD)


# ======================= gösterge seti =======================
class GostergeSeti:
    """Bir sembol ve bir zaman dilimi için lab'ın kullandığı göstergeler. Anahtarlar TradingView alan adlarına
    benzer (zaman dilimi eki entegrasyonda eklenir: "RSI" -> "RSI|15").

    aile="tv": EMA9/21 (Pine), RSI14 Wilder, ADX14 (ta.dmi), BB20/2 ddof=0, ATR14, MACD 12/26/9.
    aile="atlas": EMA9/21 ``_ema`` (9829, maskesiz; ATLAS tf skoru min_bars=50 ister), RSI14 "sma", DMI "9848",
    BB20/2 ddof=1, ATR14 (6718), MACD (8175).
    """

    def __init__(self, aile="tv"):
        if aile == "tv":
            f = tv_uyumlu
            self._g = {"EMA9": f.EMA(9), "EMA21": f.EMA(21), "RSI": f.RSI(14), "DMI": f.DMI(14),
                       "BB": f.BB(20, 2.0), "ATR": f.ATR(14), "MACD": f.MACD()}
        elif aile == "atlas":
            f = atlas_sadik
            self._g = {"EMA9": f.EMA(9), "EMA21": f.EMA(21), "RSI": f.RSI(14, "sma"), "DMI": f.DMI(14, "9848"),
                       "BB": f.BB(20, 2.0), "ATR": f.ATR(14), "MACD": f.MACD()}
        else:
            raise ValueError(f"bilinmeyen aile: {aile}")
        self.aile = aile

    def ekle(self, mum):
        for ind in self._g.values():
            ind.add(mum)
        return self.degerler()

    def guncelle(self, mum):
        for ind in self._g.values():
            ind.update(mum)
        return self.degerler()

    add, update = ekle, guncelle

    @property
    def n(self):
        return self._g["EMA9"].n

    def degerler(self):
        g = self._g
        dmi, bb, macd = g["DMI"].deger, g["BB"].deger, g["MACD"].deger
        return {"EMA9": g["EMA9"].deger, "EMA21": g["EMA21"].deger, "RSI": g["RSI"].deger,
                "ADX": dmi[2] if dmi else None, "ADX+DI": dmi[0] if dmi else None, "ADX-DI": dmi[1] if dmi else None,
                "BB.basis": bb[0] if bb else None, "BB.upper": bb[1] if bb else None,
                "BB.lower": bb[2] if bb else None, "ATR": g["ATR"].deger,
                "MACD.macd": macd[0] if macd else None, "MACD.signal": macd[1] if macd else None}

    def durum(self):
        return {"aile": self.aile, "g": {k: v.durum() for k, v in self._g.items()}}

    def yukle(self, d):
        if d["aile"] != self.aile:
            raise ValueError("aile uyuşmuyor")
        for k, v in d["g"].items():
            self._g[k].yukle(v)
