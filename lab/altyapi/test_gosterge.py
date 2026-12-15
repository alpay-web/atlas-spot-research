"""Gösterge motoru testleri: elle hesaplanmış küçük örnekler, iki aile farkları, add/update ve durum (JSON)
özellikleri. pandas varsa atlas_sadik ailesi ATLAS'ın pandas satırlarıyla birebir karşılaştırılır (Mac'te pandas
yoksa bu testler atlanır)."""
import json
import math
import random

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from lab.altyapi import gosterge as g
from lab.altyapi.gosterge import atlas_sadik, tv_uyumlu


def seri(ind, xs):
    return [ind.add(x) for x in xs]


def yakin(a, b, tol=1e-9):
    if a is None or b is None:
        return a is b
    if isinstance(a, tuple):
        return len(a) == len(b) and all(yakin(x, y, tol) for x, y in zip(a, b, strict=True))
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---------------- tv_uyumlu: bilinen değerler ----------------
def test_sma_bilinen():
    assert seri(tv_uyumlu.SMA(3), [1, 2, 3, 4, 5]) == [None, None, 2, 3, 4]


def test_ema_sma_tohumlu():
    # n=3: tohum = ilk 3 değerin ortalaması (2), alfa = 0,5
    assert seri(tv_uyumlu.EMA(3), [1, 2, 3, 4, 5]) == [None, None, 2, 3, 4]


def test_rma_wilder():
    out = seri(tv_uyumlu.RMA(3), [1, 2, 3, 4, 5])
    assert out[:3] == [None, None, 2]
    assert yakin(out[3], 8 / 3) and yakin(out[4], 31 / 9)


def test_rsi_wilder_bilinen():
    # değişimler +1, -1, +1; n=2 -> tohum ag=al=0,5 (RSI 50), sonra ag=0,75 al=0,25 -> 75
    out = seri(tv_uyumlu.RSI(2), [1, 2, 1, 2])
    assert out[:2] == [None, None]
    assert yakin(out[2], 50) and yakin(out[3], 75)


def test_rsi_duz_seri_aileler_ayrisir():
    # Pine: kayıp 0 -> 100. ATLAS (atlas.py:6714-6715): rs = 0/(0+1e-12) = 0 -> RSI 0
    xs = [5.0] * 20
    assert seri(tv_uyumlu.RSI(14), xs)[-1] == 100
    assert seri(atlas_sadik.RSI(14), xs)[-1] == 0


def test_rsi_atlas_sma_farki():
    # ATLAS RSI-SMA aynı veride 50 verir, Wilder 75 (yöntem farkı ölçülebilir)
    out = seri(atlas_sadik.RSI(2), [1, 2, 1, 2])
    assert out[:2] == [None, None]
    assert yakin(out[2], 50, 1e-9) and yakin(out[3], 50, 1e-9)


def test_bb_ddof_bilinen():
    tv = seri(tv_uyumlu.BB(3, 2), [1, 2, 3])[-1]
    at = seri(atlas_sadik.BB(3, 2), [1, 2, 3])[-1]
    assert yakin(tv, (2, 2 + 2 * math.sqrt(2 / 3), 2 - 2 * math.sqrt(2 / 3)))
    assert yakin(at, (2, 4, 0))


def test_atr_bilinen():
    bars = [(10, 8, 9), (11, 9, 10), (15, 10, 14)]   # TR: 2, 2, 5
    out = seri(tv_uyumlu.ATR(2), bars)
    assert out[0] is None and yakin(out[1], 2) and yakin(out[2], 3.5)
    # ATLAS (atlas.py:6718-6721): ewm ilk değerle tohumlanır, maske yok -> ilk bardan değer verir
    at = seri(atlas_sadik.ATR(2), bars)
    assert yakin(at[0], 2) and yakin(at[1], 2) and yakin(at[2], 3.5)


def test_macd_tv_naif_toplu_hesapla_ayni():
    rng = random.Random(3)
    xs = [100 + rng.gauss(0, 1) for _ in range(80)]

    def ema(src, n):
        out, prev, acc, k = [], None, 0.0, 0
        for v in src:
            if v is None:
                out.append(None)
                continue
            if prev is None:
                acc += v
                k += 1
                if k == n:
                    prev = acc / n
                out.append(prev)
                continue
            prev = 2 / (n + 1) * v + (1 - 2 / (n + 1)) * prev
            out.append(prev)
        return out

    f, s = ema(xs, 12), ema(xs, 26)
    m = [a - b if a is not None and b is not None else None for a, b in zip(f, s, strict=True)]
    sig = ema(m, 9)
    out = seri(tv_uyumlu.MACD(), xs)
    for i, v in enumerate(out):
        if sig[i] is None:
            assert v is None or v[1] is None
        else:
            assert yakin(v, (m[i], sig[i], m[i] - sig[i]))


def _dmi_pine_naif(bars, n):
    """Pine ta.dmi belgesindeki örnek (ta.tr ilk barda na), dizi üzerinde düz hesap."""
    def rma(src):
        out, prev, acc, k = [], None, 0.0, 0
        for v in src:
            if v is None:
                out.append(None)
                continue
            if prev is None:
                acc += v
                k += 1
                if k == n:
                    prev = acc / n
                out.append(prev)
                continue
            prev = v / n + (1 - 1 / n) * prev
            out.append(prev)
        return out

    pdm, mdm, tr = [None], [None], [None]
    for i in range(1, len(bars)):
        h, low, _c = bars[i]
        ph, pl, pc = bars[i - 1]
        up, dn = h - ph, pl - low
        pdm.append(up if up > dn and up > 0 else 0.0)
        mdm.append(dn if dn > up and dn > 0 else 0.0)
        tr.append(max(h - low, abs(h - pc), abs(low - pc)))
    t, p, m = rma(tr), rma(pdm), rma(mdm)
    plus = [100 * a / b if a is not None else None for a, b in zip(p, t, strict=True)]
    minus = [100 * a / b if a is not None else None for a, b in zip(m, t, strict=True)]
    dx = [abs(a - b) / ((a + b) or 1) if a is not None else None for a, b in zip(plus, minus, strict=True)]
    adx = [100 * v if v is not None else None for v in rma(dx)]
    return plus, minus, adx


def _rastgele_mumlar(k, tohum=1):
    rng = random.Random(tohum)
    c, out = 100.0, []
    for _ in range(k):
        o = c
        c = o * (1 + rng.gauss(0, 0.01))
        h = max(o, c) * (1 + abs(rng.gauss(0, 0.004)))
        low = min(o, c) * (1 - abs(rng.gauss(0, 0.004)))
        out.append((h, low, c))
    return out


def test_dmi_tv_pine_ornegiyle_ayni():
    bars = _rastgele_mumlar(120)
    plus, minus, adx = _dmi_pine_naif(bars, 14)
    out = seri(tv_uyumlu.DMI(14), bars)
    for i, v in enumerate(out):
        if plus[i] is None:
            assert v is None
        else:
            assert yakin(v, (plus[i], minus[i], adx[i]))
    assert out[-1][2] is not None and 0 <= out[-1][2] <= 100


def test_dmi_atlas_9848_esitlikte_eksi_dm_sayar():
    # atlas.py:9861-9864: minus_dm koşulu süzülmüş plus_dm (0) ile kıyaslanır; up == dn > 0 iken -DM = dn.
    # atlas.py:6740-6741 (make_features) ise ham up ile kıyaslar -> 0.
    bars = [(10, 8, 9), (11, 7, 9)]  # up = 1, dn = 1
    a9848 = atlas_sadik.DMI(1, surum="9848")
    a6726 = atlas_sadik.DMI(1, surum="6726")
    seri(a9848, bars)
    seri(a6726, bars)
    assert a9848.dm_son == (0.0, 1.0)
    assert a6726.dm_son == (0.0, 0.0)


# ---------------- iki aile: BB genişlik oranı ----------------
fiyat = st.floats(min_value=0.01, max_value=1e5, allow_nan=False, allow_infinity=False)


@settings(max_examples=200)
@given(st.lists(fiyat, min_size=20, max_size=60), st.integers(min_value=2, max_value=20))
def test_bb_genislik_orani_sqrt_n_bolu_n_eksi_1(xs, n):
    tv = seri(tv_uyumlu.BB(n, 2), xs)[-1]
    at = seri(atlas_sadik.BB(n, 2), xs)[-1]
    gtv, gat = tv[1] - tv[2], at[1] - at[2]
    assert yakin(tv[0], at[0])
    if gtv > 1e-6 * max(xs):
        assert yakin(gat / gtv, math.sqrt(n / (n - 1)), 1e-6)


@settings(max_examples=200)
@given(st.lists(fiyat, min_size=2, max_size=60))
def test_rsi_her_iki_ailede_0_100(xs):
    for ind in (tv_uyumlu.RSI(14), atlas_sadik.RSI(14), atlas_sadik.RSI(14, yontem="wilder"),
                atlas_sadik.RSI(14, yontem="ema")):
        for v in seri(ind, xs):
            assert v is None or -1e-9 <= v <= 100 + 1e-9


# ---------------- add / update ----------------
def _hepsi():
    return [tv_uyumlu.SMA(5), tv_uyumlu.EMA(5), tv_uyumlu.RMA(5), tv_uyumlu.RSI(5), tv_uyumlu.BB(5, 2),
            tv_uyumlu.MACD(3, 6, 3), atlas_sadik.EMA(5), atlas_sadik.EMA(5, min_periods=5), atlas_sadik.RSI(5),
            atlas_sadik.RSI(5, yontem="wilder"), atlas_sadik.RSI(5, yontem="ema"), atlas_sadik.BB(5, 2),
            atlas_sadik.MACD(3, 6, 3)]


def _hepsi_mum():
    return [tv_uyumlu.ATR(5), tv_uyumlu.DMI(5), atlas_sadik.ATR(5), atlas_sadik.DMI(5),
            atlas_sadik.DMI(5, surum="6726")]


@settings(max_examples=150)
@given(st.lists(fiyat, min_size=1, max_size=40), st.lists(fiyat, min_size=1, max_size=5))
def test_update_son_girdiyi_yeniden_hesaplar(xs, ara):
    """Açık mum: add(a), update(b1), update(b2)... == add(son b) ile kurulan seri."""
    for mk in range(len(_hepsi())):
        a, b = _hepsi()[mk], _hepsi()[mk]
        for x in xs[:-1]:
            a.add(x)
            b.add(x)
        a.add(xs[-1])
        for y in ara:
            va = a.update(y)
        vb = b.add(ara[-1])
        assert yakin(va, vb) and a.n == b.n


mum = st.tuples(fiyat, st.floats(min_value=0, max_value=0.05), st.floats(min_value=0, max_value=1)).map(
    lambda t: (t[0] * (1 + t[1]), t[0], t[0] * (1 + t[1] * t[2])))


@settings(max_examples=100)
@given(st.lists(mum, min_size=1, max_size=40), st.lists(mum, min_size=1, max_size=4))
def test_update_mum_gostergeleri(xs, ara):
    for mk in range(len(_hepsi_mum())):
        a, b = _hepsi_mum()[mk], _hepsi_mum()[mk]
        for x in xs[:-1]:
            a.add(x)
            b.add(x)
        a.add(xs[-1])
        for y in ara:
            va = a.update(y)
        assert yakin(va, b.add(ara[-1]))


def test_update_ilk_degerden_once_add_gibi_davranir():
    e = tv_uyumlu.EMA(2)
    assert e.update(1.0) is None and e.n == 1


@settings(max_examples=80)
@given(st.lists(fiyat, min_size=1, max_size=40), fiyat, fiyat)
def test_durum_json_gidis_donus(xs, y, z):
    for mk in range(len(_hepsi())):
        a = _hepsi()[mk]
        for x in xs:
            a.add(x)
        b = _hepsi()[mk]
        b.yukle(json.loads(json.dumps(a.durum())))
        assert yakin(a.deger, b.deger)
        assert yakin(a.update(y), b.update(y))   # update kaydedilmiş önceki durumu da kullanır
        assert yakin(a.add(z), b.add(z))


def test_mum_girdisi_nesne_sozluk_veya_demet():
    class M:
        high, low, close = 11.0, 9.0, 10.0

    for x in (M(), {"high": 11.0, "low": 9.0, "close": 10.0}, (11.0, 9.0, 10.0)):
        a = tv_uyumlu.ATR(1)
        assert a.add(x) == 2.0


# ---------------- gösterge seti ----------------
def test_set_anahtarlari_ve_ailesi():
    bars = _rastgele_mumlar(80)
    for aile in ("tv", "atlas"):
        s = g.GostergeSeti(aile)
        for h, low, c in bars:
            s.ekle({"open": c, "high": h, "low": low, "close": c, "volume": 1.0})
        d = s.degerler()
        for k in ("EMA9", "EMA21", "RSI", "ADX", "ADX+DI", "ADX-DI", "BB.upper", "BB.lower", "BB.basis", "ATR",
                  "MACD.macd", "MACD.signal"):
            assert d[k] is not None, (aile, k)
    tv, at = g.GostergeSeti("tv"), g.GostergeSeti("atlas")
    for h, low, c in bars:
        tv.ekle((h, low, c))
        at.ekle((h, low, c))
    gtv = tv.degerler()["BB.upper"] - tv.degerler()["BB.lower"]
    gat = at.degerler()["BB.upper"] - at.degerler()["BB.lower"]
    assert yakin(gat / gtv, math.sqrt(20 / 19), 1e-9)


def test_set_guncelle_ve_durum():
    bars = _rastgele_mumlar(40, 7)
    a, b = g.GostergeSeti("tv"), g.GostergeSeti("tv")
    for x in bars[:-1]:
        a.ekle(x)
        b.ekle(x)
    a.ekle(bars[0])
    a.guncelle(bars[-1])
    b.ekle(bars[-1])
    assert a.degerler() == b.degerler()
    c = g.GostergeSeti("tv")
    c.yukle(json.loads(json.dumps(a.durum())))
    assert c.degerler() == a.degerler()
    with pytest.raises(ValueError):
        g.GostergeSeti("baska")


# ---------------- pandas ile ATLAS satır sadakati ----------------
def test_atlas_sadik_pandas_ile_birebir():
    pd = pytest.importorskip("pandas")
    bars = _rastgele_mumlar(150, 11)
    bars[40:56] = [(bars[39][2],) * 3] * 16       # düz pencere: ATLAS RSI 0 davranışı da sınanır
    df = pd.DataFrame(bars, columns=["high", "low", "close"])
    close = df["close"]

    # atlas.py:6682-6716 _rsi(method="sma" / "wilder" / "ema")
    def _rsi(series, length=14, method="ema"):
        delta = series.diff()
        up = delta.clip(lower=0)
        down = -1 * delta.clip(upper=0)
        if method == "wilder":
            alpha = 1.0 / length
            ma_up = up.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
            ma_down = down.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
        elif method == "ema":
            ma_up = up.ewm(span=length, adjust=False).mean()
            ma_down = down.ewm(span=length, adjust=False).mean()
        else:
            ma_up = up.rolling(window=length).mean()
            ma_down = down.rolling(window=length).mean()
        rs = ma_up / (ma_down + 1e-12)
        return 100.0 - (100.0 / (1.0 + rs))

    # atlas.py:6718-6721 _atr
    def _atr(df, length=14):
        hl = df["high"] - df["low"]
        hc = (df["high"] - df["close"].shift(1)).abs()
        lc = (df["low"] - df["close"].shift(1)).abs()
        tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
        return tr.ewm(alpha=1 / length, adjust=False).mean()

    # atlas.py:9848-9880 _dmi_adx (tf skoru)
    def _dmi_adx(df, length=14):
        high, low, close = df["high"], df["low"], df["close"]
        tr = pd.concat([high - low, (high - close.shift(1)).abs(), (low - close.shift(1)).abs()], axis=1).max(axis=1)
        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)
        alpha = 1.0 / length
        atr_smooth = tr.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
        plus_dm_smooth = plus_dm.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
        minus_dm_smooth = minus_dm.ewm(alpha=alpha, min_periods=length, adjust=False).mean()
        plus_di = 100 * plus_dm_smooth / (atr_smooth + 1e-12)
        minus_di = 100 * minus_dm_smooth / (atr_smooth + 1e-12)
        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-12)
        return plus_di, minus_di, dx.ewm(alpha=alpha, min_periods=length, adjust=False).mean()

    def ema3239(s, length):   # atlas.py:3239-3240
        return s.ewm(span=length, adjust=False, min_periods=length).mean()

    def _ema(s, length):      # atlas.py:9829-9831
        return s.ewm(span=length, adjust=False).mean()

    def karsilastir(beklenen, out, tol=1e-9):
        for i, v in enumerate(out):
            e = beklenen.iloc[i]
            if pd.isna(e):
                assert v is None, i
            else:
                assert v is not None and abs(v - e) <= tol * max(1, abs(e)), (i, v, e)

    for yontem in ("sma", "wilder", "ema"):
        karsilastir(_rsi(close, 14, yontem), seri(atlas_sadik.RSI(14, yontem=yontem), close.tolist()), 1e-7)
    karsilastir(_atr(df, 14), seri(atlas_sadik.ATR(14), bars))
    karsilastir(ema3239(close, 21), seri(atlas_sadik.EMA(21, min_periods=21), close.tolist()))
    karsilastir(_ema(close, 9), seri(atlas_sadik.EMA(9), close.tolist()))
    p, m, a = _dmi_adx(df, 14)
    out = seri(atlas_sadik.DMI(14), bars)
    karsilastir(p, [v and v[0] for v in out], 1e-7)
    karsilastir(m, [v and v[1] for v in out], 1e-7)
    karsilastir(a, [v and v[2] for v in out], 1e-7)
    # atlas.py:9839-9846 _bollinger_bands (rolling std, ddof=1)
    mid = close.rolling(20).mean()
    std = close.rolling(20).std()
    bb = seri(atlas_sadik.BB(20, 2), close.tolist())
    karsilastir(mid + 2 * std, [v and v[1] for v in bb], 1e-7)
    karsilastir(mid - 2 * std, [v and v[2] for v in bb], 1e-7)
    # atlas.py:8175-8177 MACD (ema = 3239 sürümü)
    macd = ema3239(close, 12) - ema3239(close, 26)
    sig = ema3239(macd, 9)
    out = seri(atlas_sadik.MACD(), close.tolist())
    karsilastir(macd, [v and v[0] for v in out])
    karsilastir(sig, [v and v[1] for v in out])
    # düz pencerede (16 bar) RSI-SMA tam 0
    rsi = seri(atlas_sadik.RSI(14), close.tolist())
    assert rsi[55] == 0
