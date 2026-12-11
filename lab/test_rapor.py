from lab.rapor import ozet


def test_ozet_reports_usdt_and_percent():
    t = [{"variant": "V1", "cost": 50, "pnl": -0.2}, {"variant": "V1", "cost": 50, "pnl": 0.5}]
    (r,) = ozet(t)
    assert r["toplam_usdt"] == 0.3 and r["ortalama_yuzde"] == 0.3 and r["kazanan"] == 1
