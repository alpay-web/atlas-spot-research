"""Kullanıcı raporu: USDT ve yüzde. (bp yalnızca kod içinde kalır.)  python -m lab.rapor"""
import json
import os
import time

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "canli")


def oku(ad):
    yol = os.path.join(OUT, ad)
    if not os.path.exists(yol):
        return []
    with open(yol) as f:
        return [json.loads(satir) for satir in f if satir.strip()]


def ozet(islemler):
    """Varyant başına kapanmış işlem özeti; pnl USDT, oranlar yüzde."""
    sonuc = {}
    for t in islemler:
        s = sonuc.setdefault(t["variant"], {"islem": 0, "usdt": 0.0, "maliyet": 0.0, "kazanan": 0})
        s["islem"] += 1
        s["usdt"] += t["pnl"]
        s["maliyet"] += t["cost"]
        s["kazanan"] += t["pnl"] > 0
    return sonuc


def satir(ad, s):
    yuzde = s["usdt"] / s["maliyet"] * 100 if s["maliyet"] else 0.0
    return f"{ad}: {s['islem']} işlem, {s['kazanan']} kazançlı, net {s['usdt']:+.2f} USDT ({yuzde:+.2f}%)"


def main():
    islemler = oku("trades.jsonl")
    with open(os.path.join(OUT, "heartbeat.json")) as f:
        hb = json.load(f)
    print(f"Son görüntü: {hb['time_utc']} UTC, {hb['symbols']} parite")
    print("Açık pozisyon:", {k: len(v) for k, v in hb["open"].items()} or "yok")
    ozetler = ozet(islemler)
    for ad in sorted(ozetler):
        print(satir(ad, ozetler[ad]))
    for t in islemler[-10:]:
        sure = t["hold_s"] / 60
        print(f"  {t['variant']} {t['symbol'].split(':')[1]}: {t['pnl']:+.2f} USDT ({t['pnl'] / t['cost'] * 100:+.2f}%), "
              f"{sure:.0f} dk, çıkış: {t['exit_reason']}; en yüksek {t['mfe_bp'] / 100:+.2f}%, en düşük {t['mae_bp'] / 100:+.2f}%")
    print(time.strftime("(rapor %F %T UTC)", time.gmtime()))


if __name__ == "__main__":
    main()
