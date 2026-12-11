from lab.rapor import ozet, satir


def test_ozet_usdt_ve_yuzde():
    t = [{"variant": "V07", "pnl": -0.2, "cost": 50.0}, {"variant": "V07", "pnl": 0.5, "cost": 50.0}]
    s = ozet(t)["V07"]
    assert s["islem"] == 2 and s["kazanan"] == 1
    assert satir("V07", s) == "V07: 2 işlem, 1 kazançlı, net +0.30 USDT (+0.30%)"
