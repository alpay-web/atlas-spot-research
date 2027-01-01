import json

import pytest

from lab.analiz import v25_degerlendirme as vd
from lab.basit.basit import GUN_MS

T0 = 20816 * GUN_MS                                  # 2026-12-29 00:00 UTC


def _t(v, i, pnl, sym="BINANCE:AAAUSDT", hold_s=3600, gun_adim=0.2):
    g = T0 + int(i * gun_adim * GUN_MS)
    return {"variant": v, "symbol": sym, "entry_ts": g, "exit_ts": g + hold_s * 1000, "cost": 50.0, "pnl": pnl,
            "hold_s": hold_s, "exit_reason": "iz"}


def _yaz(yol, satirlar):
    with open(yol, "w") as f:
        f.writelines(json.dumps(x) + "\n" for x in satirlar)


def test_kesinti_etkili_motor_tanimi():
    t = {"entry_ts": 100, "exit_ts": 200}
    assert vd.kesinti_etkili(t, [(150, 160)])
    assert vd.kesinti_etkili(t, [(50, 101)])
    assert not vd.kesinti_etkili(t, [(200, 300)])
    assert not vd.kesinti_etkili(t, [(0, 100)])


def test_ozet_saat_basi_ve_cikis():
    t = [_t("V25", 0, 1.0, hold_s=3600), _t("V25", 1, -0.5, hold_s=7200)]
    o = vd.ozet(t)
    assert o["n"] == 2 and o["kazanan"] == 1
    assert o["ort"] == pytest.approx((0.02 - 0.01) / 2)
    assert o["saat_basi"] == pytest.approx(0.5 / (50 * 1 + 50 * 2))
    assert o["cikis"]["iz"] == 2


def test_welch_ga_n_esigi_ve_ayrisma():
    assert "ga_alt" not in vd.welch_ga([0.01] * 28 + [0.02], [0.0] * 40)
    a = [0.01 + 0.001 * (i % 3) for i in range(30)]
    b = [0.0 + 0.001 * (i % 3) for i in range(30)]
    r = vd.welch_ga(a, b)
    assert r["fark"] == pytest.approx(0.01) and r["ayrisir"]
    r2 = vd.welch_ga(b, b)
    assert not r2["ayrisir"]


def test_kontrol_populasyonu_deterministik():
    a, b = [0.02] * 10, [0.0, 0.01, -0.01, 0.005] * 10
    r1, r2 = vd.kontrol_populasyonu(a, b), vd.kontrol_populasyonu(a, b)
    assert r1 == r2 and r1["gecer"] and r1["yuzdelik"] == 1.0
    assert not vd.kontrol_populasyonu([-0.02] * 10, b)["gecer"]
    assert vd.kontrol_populasyonu([], b) is None


def test_paylar():
    t = [_t("V25", 0, 3.0, "BINANCE:AUSDT"), _t("V25", 1, 1.0, "BINANCE:BUSDT"), _t("V25", 2, -2.0, "BINANCE:BUSDT")]
    p = vd.paylar(t)
    assert p[0] == pytest.approx(1.5) and p[1] == "AUSDT" and p[2] == pytest.approx(1.5)
    assert vd.paylar([_t("V25", 0, -1.0)]) is None


def test_isinma_tahmini_4s_hiza(tmp_path):
    ts = T0 + 21 * 3_600_000 + 33 * 60_000                           # 21:33 → dilim 20:00
    _yaz(tmp_path / "errors_son200.jsonl", [{"ts": ts, "bilgi": "sadik_isinma 139 goruntu"}, {"ts": ts + 5, "err": "x"}])
    assert vd.isinma_tahmini(tmp_path) == T0 + 20 * 3_600_000 + 49 * 4 * 3_600_000
    assert vd.isinma_tahmini(tmp_path / "yok") is None


def test_rapor_uctan_uca(tmp_path):
    iz = [_t("V25", i, 0.5 if i % 3 else -0.2) for i in range(70)]
    kt = [_t("V26", i, -0.1 if i % 2 else 0.05, sym="BINANCE:BBBUSDT") for i in range(70)]
    bozuk = _t("V25", 5.5, 9.0, hold_s=60)                             # kesintiyle örtüşür → ölçüte girmez
    _yaz(tmp_path / "trades.jsonl", iz + kt + [bozuk, _t("V18", 0, 1.0)])
    _yaz(tmp_path / "gaps.jsonl", [{"from": bozuk["entry_ts"] + 10, "to": bozuk["entry_ts"] + 20}])
    _yaz(tmp_path / "kesit.jsonl", [{"ts": T0 + 600_000, "dilim": 20816 * 6, "d": {"BINANCE:BTCUSDT": {"close": 100.0}}},
                                     {"ts": T0 + 20 * GUN_MS, "dilim": (20816 + 20) * 6,
                                      "d": {"BINANCE:BTCUSDT": {"close": 90.0}}}])
    den = tmp_path / "DENEMELER.md"
    den.write_text("Toplam sınama 78 → 90.\n")
    s = vd.rapor(str(tmp_path), str(den), simdi=T0 + 10 * GUN_MS)
    assert "ARA BAKIŞ — KARAR DEĞİL" in s
    assert "V25 1, V26 0" in s                                          # kesinti etkili sayısı
    assert "| V25 | 70 |" in s and "| V26 | 70 |" in s
    assert "ayrışıyor" in s
    assert "N = 90" in s
    son = vd.rapor(str(tmp_path), str(den), simdi=T0 + 30 * GUN_MS)
    assert "KARAR ÇIKTISI" in son and "ARA BAKIŞ" not in son
    assert "parite payı %100,0 (AAAUSDT)" in son
