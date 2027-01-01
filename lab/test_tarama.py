"""Y2: seçimler ATLAS formülünün pandas kopyasıyla aynı; TV eşlemesi; akış ve erişim reddi."""
import random
import urllib.error

import pytest

from lab import run
from lab import tarama as t

T0 = t.y.SAAT_MS * 1000 + t.Tarayici.kayma


def _piyasa(tohum=1, n=120):
    r = random.Random(tohum)
    d = {}
    for i in range(n):
        c = r.uniform(0.01, 100)
        d[f"C{i:03d}USDT"] = {"close": c, "bid": c * 0.999, "ask": c * 1.001, "high": c * r.uniform(1, 1.4),
                              "low": c * r.uniform(0.7, 1), "hacim": 10 ** r.uniform(5, 9), "islem": int(10 ** r.uniform(2, 6)),
                              "degisim": r.gauss(0, 12)}
    d["JUPUSDT"] = {**d["C000USDT"], "degisim": 500, "hacim": 1e9, "islem": 10**6}
    return d


def _atlas(piyasa, mod):
    """atlas.py 3757-3834'ün pandas satırları (ağ ve günlük satırları olmadan)."""
    np, pd = pytest.importorskip("numpy"), pytest.importorskip("pandas")
    df = pd.DataFrame([{"symbol": s, "priceChangePercent": v["degisim"], "quoteVolume": v["hacim"], "highPrice": v["high"],
                        "lowPrice": v["low"], "lastPrice": v["close"], "count": v["islem"]} for s, v in piyasa.items()])
    for pat in t.HARIC:
        df = df[~df["symbol"].str.contains(pat, case=False)]
    df = df[df["quoteVolume"] >= 500000]
    df = df[df["count"] >= 1000].copy()
    df["volatility"] = ((df["highPrice"] - df["lowPrice"]) / df["lastPrice"]) * 100
    df["momentum"] = df["priceChangePercent"]
    df["liquidity"] = np.log10(df["quoteVolume"] * df["count"] + 1)
    for col in ["volatility", "momentum", "liquidity"]:
        a, b = df[col].min(), df[col].max()
        df[f"{col}_norm"] = (df[col] - a) / (b - a)
    if mod == "atlas_yukselen":
        df["final_score"] = df["momentum_norm"]
    elif mod == "atlas_volatil":
        df["final_score"] = df["volatility_norm"] * 0.6 + df["liquidity_norm"] * 0.4
    else:
        df["final_score"] = df["volatility_norm"] * 0.35 + df["momentum_norm"] * 0.35 + df["liquidity_norm"] * 0.30
    df = df[df["priceChangePercent"] > -15]
    return df.sort_values(by="final_score", ascending=False).head(7)["symbol"].tolist()


@pytest.mark.parametrize("tohum", range(8))
def test_atlas_ile_ayni(tohum):
    b = _piyasa(tohum)
    g = t.sec({"binance": b, "tv": []})
    for mod in t.AGIRLIK:
        assert g[mod] == _atlas(b, mod)


def test_tv_eslemesi_fiyatla():
    b = {s: {**v, "hacim": 1e7, "islem": 5000} for s, v in _piyasa().items()}
    f = {s: v["close"] for s, v in b.items()}
    tv = [["YOK", 90, 1.0], ["c001", 80, f["C001USDT"] * 1.01], ["C002", 70, f["C002USDT"] * 3], ["C003", 60, f["C003USDT"]]]
    assert t.sec({"binance": b, "tv": tv})["tv_sayfa"] == ["C001USDT", "C003USDT"]


def test_akis_ve_red(tmp_path, monkeypatch):
    asama = []

    def cek(karar):
        asama.append(karar)
        return {"binance": _piyasa(), "tv": []} if karar else _piyasa()
    monkeypatch.setattr(t, "cek", cek)
    o = t.Tarayici()
    for s in (0, 1):
        for k in range(8):
            run.tarama_isle(o, T0 + s * t.y.SAAT_MS + k * 10_000, out=str(tmp_path))
    assert asama == [True, False, True, False]
    r, = t.p.oku(tmp_path / "tarama.jsonl")
    assert r["ufuk"] == "1s" and len(r["atlas_dengeli"]) == 7 and r["atlas_dengeli_brut"] == 0 and r["tv_sayfa"] == {}

    def red(karar):
        asama.append("red")
        raise urllib.error.HTTPError("u", 451, "x", None, None)
    monkeypatch.setattr(t, "cek", red)
    for k in range(30):
        run.tarama_isle(o, T0 + 5 * t.y.SAAT_MS + k * 10_000, out=str(tmp_path))
    assert asama.count("red") == 1 and o.kapali


def test_fiyat_farki(tmp_path, monkeypatch):
    b = {"AUSDT": {"bid": 99.0, "ask": 101.0}, "BUSDT": {"bid": 10.0, "ask": 10.0}, "CUSDT": {"bid": 0.0, "ask": 1.0}}
    k = t.fiyat_farki({"BINANCE:AUSDT": {"close": 101.0}, "BINANCE:BUSDT": {"close": 10.0}, "BINANCE:CUSDT": {"close": 1}}, b)
    assert k["n"] == 2 and k["en_kotu"] == {"A": 1.0, "B": 0.0}
    monkeypatch.setattr(t, "cek", lambda karar: {"binance": _piyasa(), "tv": []} if karar else _piyasa())
    o, snaps = t.Tarayici(), {f"BINANCE:{s}": v for s, v in _piyasa().items()}
    for i in range(8):
        run.tarama_isle(o, T0 + i * 10_000, out=str(tmp_path), snaps=snaps)
    r, = t.p.oku(tmp_path / "fiyat_kontrol.jsonl")
    assert r["n"] == 121 and r["p95"] < 1e-9
