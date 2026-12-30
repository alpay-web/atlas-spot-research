"""Y1: seçim yalnız karar listesinden; dolum sonraki görüntüden; hata, kesinti ve yeniden başlatma."""
import json

import pytest

from lab import run
from lab import yukselen as y

T0 = y.SAAT_MS * 1000 + y.KAYMA_MS


def _piyasa(kat=1.0):
    d = {f"BINANCE:S{i:02d}USDT": {"close": 100 * (kat if i < 10 else 1), "bid": 99.9 * (kat if i < 10 else 1),
                                   "ask": 100.1 * (kat if i < 10 else 1), "24h_close_change|5": 50 - i,
                                   "24h_vol|5": 2e6} for i in range(60)}
    d["BINANCE:KUCUKUSDT"] = {"close": 1, "bid": 1, "ask": 1, "24h_close_change|5": 900, "24h_vol|5": 5e5}
    d["BINANCE:USDCUSDT"] = {"close": 1, "bid": 1, "ask": 1, "24h_close_change|5": 800, "24h_vol|5": 9e9}
    return d


def test_secim_hacim_ve_sabit_coin():
    g = y.sec(_piyasa())
    assert g["yukselen"] == [f"BINANCE:S{i:02d}USDT" for i in range(10)] and len(g["evren"]) == 60
    assert g["dusen"] == [f"BINANCE:S{i:02d}USDT" for i in range(50, 60)]


def test_bir_saat_sonra_kapanir_ve_maliyet_dusulur():
    o = y.Olcer()
    assert o.gozle(T0, _piyasa) == [] and o.son is None
    assert o.gozle(T0 + 30_000, lambda: 1 / 0) == []                       # 60 sn dolmadan istek yok
    # Listeyle dolum arasında %10 yükseldi: giriş yeni fiyattan
    assert o.gozle(T0 + 60_000, lambda: _piyasa(1.1)) == [] and o.son == 1000
    o = y.Olcer(json.loads(json.dumps(o.durum())))                         # yeniden başlatma
    o.gozle(T0 + y.SAAT_MS, lambda: _piyasa(1.1))
    r, = o.gozle(T0 + y.SAAT_MS + 60_000, lambda: _piyasa(1.21))
    assert r["ufuk"] == "1s" and r["yukselen_brut"] == pytest.approx(0.10)
    assert r["yukselen"]["S00"] == pytest.approx(99.9 * 1.21 * 0.999 / (100.1 * 1.1 * 1.001) - 1, abs=1e-5)
    assert r["dusen"]["S55"] == pytest.approx(99.9 * 0.999 / (100.1 * 1.001) - 1, abs=1e-5)


def test_gec_kalan_saat_atlanir_ve_hata_tekrar_denenir(tmp_path, monkeypatch):
    o = y.Olcer()
    assert o.gozle(T0 + y.EN_GEC_MS + 1, lambda: 1 / 0) == []
    say = []

    def post(url, sorgu):
        say.append(1)
        if len(say) == 1:
            raise OSError("ağ")
        return {"data": [{"s": s, "d": [v[a] for a in y.ALANLAR]} for s, v in _piyasa().items()]}
    monkeypatch.setattr(run.tv, "post", post)
    for k in range(20):
        run.yukselen_isle(o, T0 + k * 10_000, out=str(tmp_path))
    assert o.son == 1000 and len(say) == 3
    assert "yukselen: OSError" in (tmp_path / "errors.jsonl").read_text()
    assert y.durum_oku(tmp_path / "yukselen_durum.json")["son"] == 1000


def test_degerlendirme_gunleri_birlestirir():
    sat = [{"saat": 24 * g + h, "ufuk": "1s", "yukselen": {"A": 0.01 + g / 1e4}, "dusen": {}, "evren_net": 0.0}
           for g in range(6) for h in range(24)]
    r, = y.degerlendir(sat)
    assert r["gun"] == 6 and r["fark"] == pytest.approx(0.01025)
