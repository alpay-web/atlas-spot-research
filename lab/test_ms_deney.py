"""M1: sentetik akışta bilinen sinyali bulur, gecikmeyle erimesini ölçer, rastgelede bulmaz."""
import random

from lab import ms_deney as m


def _akis(avantaj, n=6000, tohum=2):
    """Her 100 ms bir kotasyon; güçlü defter dengesi, sonraki 100 ms'lik hareketin yönünü `avantaj` bp kaydırır."""
    rng, k, f, t = random.Random(tohum), m.Toplayici(), 100.0, 1_000_000.0
    yon = 0
    for i in range(n):
        f *= 1 + (rng.gauss(0, 0.2) + avantaj * yon) / 1e4
        yon = rng.choice((-1, 0, 0, 1))
        bq, aq = (99, 1) if yon > 0 else (1, 99) if yon < 0 else (50, 50)
        k.ekle(t, {"data": {"s": "ETHUSDT", "b": f * 0.99999, "a": f * 1.00001, "B": bq, "A": aq}})
        k.ekle(t, {"data": {"e": "aggTrade", "s": "ETHUSDT", "E": t - 30, "q": "1", "m": bool(i % 2)}})
        t += 100
    return k


def test_sinyal_bulunur_ve_gecikmeyle_erir():
    r = m.analiz(_akis(1.0))
    s = r["sinyal"]["100"]
    assert s["denge@0ms"]["ort_bp"] > 0.9 and s["denge@0ms"]["t"] > 10
    assert abs(s["denge@100ms"]["ort_bp"]) < 0.1                       # bir adım geç kalınca avantaj biter
    assert abs(s["rastgele@0ms"]["t"]) < 3
    assert r["veri_gecikmesi_ms"]["p50"] == 30
    assert r["kahin"]["100"]["maliyeti_asan_oran"] == 0                # yön hep bilinse bile maliyet aşılmaz


def test_avantaj_yoksa_bulunmaz():
    assert abs(m.analiz(_akis(0.0))["sinyal"]["100"]["denge@0ms"]["t"]) < 3


def test_erisim_reddi_yalniz_kaydedilir(tmp_path, monkeypatch):
    import sys
    import types

    def red(*a, **k):
        raise OSError("451")
    monkeypatch.setitem(sys.modules, "websocket", types.SimpleNamespace(create_connection=red))
    assert "451" in m.calistir(str(tmp_path / "x.jsonl"), 1)["hata"]


def test_fiyat_orneklenmeden_izlenir():
    """Sürüm 1 hatası: fiyat da 100 ms'de bir örneklenince 100 ms ufku ve kısa gecikmeler hep sıfır çıkıyordu."""
    k, f, t = m.Toplayici(), 100.0, 1_000_000.0
    for i in range(20_000):                                            # her 7 ms'de bir küçük, tek yönlü hareket
        f *= 1 + 0.01 / 1e4
        k.ekle(t, {"data": {"s": "ETHUSDT", "b": f * 0.99999, "a": f * 1.00001, "B": 99, "A": 1}})
        t += 7
    r = m.analiz(k)
    assert 0.13 < r["kahin"]["100"]["ort_hareket_bp"] < 0.15           # 100/7 adım x 0,01 bp
    assert r["sinyal"]["100"]["denge@10ms"]["ort_bp"] > 0.13
