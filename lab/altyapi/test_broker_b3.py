"""B3: B2 + görüntüler arası high|1/low|1 dokunuşu. Kotasyon demeti: (bid, ask, close, high|1, low|1, open|1)."""
import json

from hypothesis import given, settings
from hypothesis import strategies as st

from lab.altyapi.broker_b3 import BookB3
from lab.broker import FEE, Book, BookB2


def _ac(b, ts=1, q=(1.0, 1.0, 1.0, 1.0, 1.0, 1.0)):
    """A'yı 1,0'dan alır (B2: kotasyon yenilenmiş olmalı)."""
    b.order("A", "BUY", 0, 1.0, "s", seen=(0.9, 0.9))
    b.on_snapshot(ts, {"A": q})
    assert "A" in b.positions


def sabit(stop=None, hedef=None):
    return lambda p, ts: (stop, hedef)


def test_ara_dip_stopa_degdi_dolum_dip_fiyatindan():
    b = BookB3("t", seviye_fn=sabit(stop=0.97))
    _ac(b)
    # bid hiç 0,97'ye inmedi ama aynı dakikanın low|1'i 0,96'ya indi (yeni dip)
    (t,) = b.on_snapshot(2, {"A": (0.99, 1.0, 0.99, 1.0, 0.96, 1.0)})
    assert t["exit_reason"] == "dokunus_stop" and t["exit_price"] == 0.96      # min(seviye, low)
    assert abs(t["pnl"] - (50 * (1 - FEE) * 0.96 * (1 - FEE) - 50)) < 1e-9
    assert "A" not in b.positions and b.last_exit_ts["A"] == 2


def test_stop_ve_hedef_ayni_aralikta_once_stop():
    b = BookB3("t", seviye_fn=sabit(stop=0.97, hedef=1.03))
    _ac(b)
    (t,) = b.on_snapshot(2, {"A": (1.0, 1.0, 1.0, 1.04, 0.965, 1.0)})
    assert t["exit_reason"] == "dokunus_stop" and t["exit_price"] == 0.965


def test_hedef_dolumu_seviyeden_iyi_olamaz():
    b = BookB3("t", seviye_fn=sabit(hedef=1.05))
    _ac(b)
    (t,) = b.on_snapshot(2, {"A": (1.04, 1.041, 1.045, 1.06, 1.0, 1.0)})
    assert t["exit_reason"] == "dokunus_hedef" and t["exit_price"] == 1.04      # min(hedef, bid, close)
    b2 = BookB3("t", seviye_fn=sabit(hedef=1.05))
    _ac(b2)
    (t,) = b2.on_snapshot(2, {"A": (1.07, 1.071, 1.07, 1.08, 1.0, 1.0)})
    assert t["exit_price"] == 1.05


def test_giris_oncesi_dip_dokunus_sayilmaz():
    b = BookB3("t", seviye_fn=sabit(stop=0.95))
    _ac(b, q=(1.0, 1.0, 1.0, 1.0, 0.90, 0.98))     # dakikanın dibi (0,90) girişten önce oluşmuş
    assert b.on_snapshot(2, {"A": (1.0, 1.0, 1.0, 1.01, 0.90, 0.98)}) == []
    assert "A" in b.positions
    # yeni mum (açılış değişti): tüm aralığı girişten sonra
    (t,) = b.on_snapshot(3, {"A": (1.0, 1.0, 1.0, 1.0, 0.94, 1.0)})
    assert t["exit_price"] == 0.94


def test_yuksek_low_mum_degisimi_sayilir():
    b = BookB3("t", seviye_fn=sabit(stop=0.95))
    _ac(b, q=(1.0, 1.0, 1.0, 1.0, 0.99, 1.0))
    # açılış aynı ama low yükseldi -> yeni mum (aynı mumun dibi yükselemez)
    assert b.on_snapshot(2, {"A": (1.0, 1.0, 1.0, 1.0, 0.995, 1.0)}) == []
    (t,) = b.on_snapshot(3, {"A": (1.0, 1.0, 1.0, 1.0, 0.94, 1.0)})
    assert t["exit_price"] == 0.94


def test_yuksek_dusuk_alanlari_yoksa_b2_gibi():
    b3, b2 = BookB3("t", seviye_fn=sabit(stop=0.97)), BookB2("t")
    for b in (b3, b2):
        b.order("A", "BUY", 0, 1.0, "s", seen=(0.9, 0.9))
        b.on_snapshot(1, {"A": (1.0, 1.0, 1.0)})
        assert b.on_snapshot(2, {"A": (0.9, 0.91, 0.9)}) == []
        b.order("A", "SELL", 2, 0.9, "x", seen=(0.9, 0.91))
    (t3,), (t2,) = b3.on_snapshot(3, {"A": (0.89, 0.9, 0.88)}), b2.on_snapshot(3, {"A": (0.89, 0.9, 0.88)})
    assert t3["exit_price"] == t2["exit_price"] == 0.88 and t3["pnl"] == t2["pnl"]


def test_seviye_fn_yoksa_dokunus_yok():
    b = BookB3("t")
    _ac(b)
    assert b.on_snapshot(2, {"A": (0.5, 0.5, 0.5, 1.0, 0.4, 1.0)}) == []


def test_dokunus_bekleyen_satisin_onune_gecer():
    b = BookB3("t", seviye_fn=sabit(stop=0.97))
    _ac(b)
    b.order("A", "SELL", 1, 1.0, "kural", seen=(1.0, 1.0))
    (t,) = b.on_snapshot(2, {"A": (1.01, 1.02, 1.01, 1.0, 0.96, 1.0)})
    assert t["exit_reason"] == "dokunus_stop" and b.pending == []


def test_ic_bar_zirvesi_pozisyon_zirvesine_yansir():
    seen = []
    b = BookB3("t", seviye_fn=lambda p, ts: seen.append(p.high) or (p.high * 0.99, None))
    _ac(b)
    b.on_snapshot(2, {"A": (1.0, 1.0, 1.0, 1.05, 1.0, 1.0)})     # dakikanın tepesi 1,05 (bid hiç görmedi)
    assert b.positions["A"].high == 1.05
    # sonraki aralıkta iz süren stop (önceki zirveden): 1,05 * 0,99 = 1,0395; dip 1,03
    (t,) = b.on_snapshot(3, {"A": (1.04, 1.04, 1.04, 1.05, 1.03, 1.0)})
    assert seen[-1] == 1.05 and t["exit_price"] == 1.03
    assert abs(t["mfe_bp"] - 500) < 1e-6 and t["mae_bp"] == 0


def test_durum_gidis_donus_tabani_korur():
    b = BookB3("t", seviye_fn=sabit(stop=0.95))
    _ac(b, q=(1.0, 1.0, 1.0, 1.0, 0.90, 0.98))
    c = BookB3("t", seviye_fn=sabit(stop=0.95))
    c.load(json.loads(json.dumps(b.state())))
    assert c.on_snapshot(2, {"A": (1.0, 1.0, 1.0, 1.01, 0.90, 0.98)}) == []   # taban korunduğu için dokunuş yok


def test_book_alt_sinifi():
    b = BookB3("t")
    assert isinstance(b, BookB2) and isinstance(b, Book)


fiyat = st.floats(min_value=0.5, max_value=1.5, allow_nan=False)


@settings(max_examples=300)
@given(stop=st.floats(min_value=0.8, max_value=0.999), hedef=st.floats(min_value=1.001, max_value=1.2),
       yol=st.lists(st.tuples(fiyat, fiyat, fiyat, st.booleans()), min_size=1, max_size=15))
def test_dolum_hicbir_zaman_seviyeden_iyi_degil(stop, hedef, yol):
    b = BookB3("t", seviye_fn=sabit(stop=stop, hedef=hedef))
    _ac(b)
    o1 = 1.0
    for i, (a, c, d, yeni) in enumerate(yol, start=2):
        lo, hi = min(a, c, d), max(a, c, d)
        o1 = o1 + 0.001 if yeni else o1
        out = b.on_snapshot(i, {"A": (d, d, d, hi, lo, o1)})
        for t in out:
            if t["exit_reason"] == "dokunus_stop":
                assert t["exit_price"] <= stop
            if t["exit_reason"] == "dokunus_hedef":
                assert t["exit_price"] <= hedef and t["exit_price"] <= d
            assert t["pnl"] <= 50 * (1 - FEE) ** 2 * max(t["exit_price"], 0) - 50 + 1e-9
        if out:
            break
