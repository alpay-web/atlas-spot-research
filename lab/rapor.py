"""Kapanan işlemlerin özeti: USDT ve yüzde. Kullanım: python -m lab.rapor"""
import json
import os
from collections import defaultdict

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "canli", "trades.jsonl")


def ozet(trades):
    by = defaultdict(list)
    for t in trades:
        by[t["variant"]].append(t)
    rows = []
    for v, ts in sorted(by.items()):
        cost = sum(t["cost"] for t in ts)
        pnl = sum(t["pnl"] for t in ts)
        rows.append({"varyant": v, "islem": len(ts), "kazanan": sum(t["pnl"] > 0 for t in ts),
                     "toplam_usdt": round(pnl, 4), "ortalama_yuzde": round(pnl / cost * 100, 2)})
    return rows


if __name__ == "__main__":
    trades = [json.loads(line) for line in open(PATH)] if os.path.exists(PATH) else []
    for t in trades:
        print(f'{t["variant"]} {t["symbol"].split(":")[1]}: {t["cost"]:.2f} → {t["proceeds"]:.2f} USDT '
              f'({t["pnl"]:+.2f} USDT, %{t["pnl"] / t["cost"] * 100:+.2f}), en iyi %{t["mfe_bp"] / 100:+.2f}, '
              f'en kötü %{t["mae_bp"] / 100:+.2f}, {t["hold_s"] / 60:.0f} dk, çıkış: {t["exit_reason"]}')
    for r in ozet(trades):
        print(r)
