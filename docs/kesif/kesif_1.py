"""Bir kerelik keşif (betimleyici). Hiçbir parametre buradan türetilmez. Aylık 1 dk kapanışlar, Eylül-Kasım 2026."""
import glob, os, sys, json
import numpy as np
import pandas as pd

HIST = "/home/claude/live/hist"
HOR = [5, 15, 60, 240, 1440]
rows, hourly, btc = [], np.zeros(24), None
syms = sorted(os.listdir(HIST))
for s in syms:
    fs = sorted(glob.glob(f"{HIST}/{s}/{s}-1m-2026-0[9].csv") + glob.glob(f"{HIST}/{s}/{s}-1m-2026-1[01].csv"))
    if not fs:
        continue
    d = pd.concat([pd.read_csv(f, header=None, usecols=[0, 4], names=["t", "c"]) for f in fs])
    d = d[pd.to_numeric(d["t"], errors="coerce").notna()].astype(float).drop_duplicates("t")
    c = d["c"].to_numpy()
    if len(c) < 50000 or c.min() <= 0:
        continue
    r = {"sym": s, "n": len(c)}
    for h in HOR:
        x = c[h::h] / c[:-h:h] - 1            # örtüşmeyen pencereler
        r[f"med{h}"] = float(np.median(np.abs(x)) * 100)
        r[f"gt03_{h}"] = float((np.abs(x) > 0.003).mean() * 100)   # |hareket| > %0,30 (yaklaşık gidiş-dönüş maliyetinin 1,5 katı)
        r[f"up{h}"] = float((x > 0).mean() * 100)
    ret1 = np.abs(np.diff(c) / c[:-1])
    t = (d["t"].to_numpy()[1:] // 1000 // 3600 % 24).astype(int)
    hourly += np.bincount(t, weights=ret1, minlength=24)[:24] / np.maximum(np.bincount(t, minlength=24)[:24], 1) / len(syms)
    rows.append(r)
df = pd.DataFrame(rows)
print("parite:", len(df))
for h in HOR:
    print(f"{h:>5} dk: medyan |hareket| %{df[f'med{h}'].median():.3f}; pencerelerin %{df[f'gt03_{h}'].median():.1f}'i |hareket| > %0,30; yükselen pencere %{df[f'up{h}'].median():.1f}")
hh = hourly / hourly.mean()
print("saat (UTC) -> 1 dk ortalama mutlak getirinin günlük ortalamaya oranı:")
print(" ".join(f"{i:02d}:{v:.2f}" for i, v in enumerate(hh)))
json.dump({"ozet": df.drop(columns="sym").median().to_dict(), "saatlik": hh.tolist()}, open("/home/claude/atlas-spot-research/docs/kesif/kesif_1.json", "w"), indent=1)
