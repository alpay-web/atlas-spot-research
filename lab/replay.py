"""Kuru çalıştırma (yalnız hata ayıklama): kaydedilmiş snap_*.jsonl.gz görüntülerini Laboratuvar'dan geçirir.

python3 -m lab.replay [--taslak] [dosya.gz ...]   (dosya verilmezse data/canli/mac/snap_*.jsonl.gz)

Ağ yok. Çıktılar geçici bir klasöre yazılır, data/canli'ye DOKUNMAZ. Amaç: çökme olmadığını, hataların ve döngü
süresinin görülmesi. Sonuçlar parametre ayarı için KULLANILMAZ (kural 2); işlem sayıları yalnız akışın çalıştığını gösterir.
"""
import collections
import glob
import os
import sys
import tempfile
import time

from lab import run
from lab.motor import Laboratuvar


def kuru_calistir(dosyalar, taslak=False, cikti=None):
    cikti = cikti or tempfile.mkdtemp(prefix="lab_replay_")
    lab = Laboratuvar(0, taslak=taslak)
    n, hatalar, kap, sureler = 0, [], collections.Counter(), []
    for ts, snaps in run.snap_kayitlari(dosyalar):
        r = run.isle(lab, ts, ts / 1000, snaps, out=cikti)
        hatalar += r["hatalar"]
        kap.update(t["variant"] for t in r["kapanan"])
        sureler.append(r["sure_ms"])
        n += 1
    run.kaydet(lab, [], cikti, agir=True)                     # durum yazımı da denenir (geçici klasöre)
    return {"goruntu": n, "varyant": len(lab.books), "kapanan": sum(kap.values()), "varyant_islem": dict(sorted(kap.items())),
            "hata": len(hatalar), "ilk_hata": hatalar[:1], "devre_disi": lab.devre_disi,
            "dongu_max_ms": round(max(sureler, default=0), 1), "dongu_son_saat": lab.sure_ozeti(),
            "cikti": cikti}


if __name__ == "__main__":
    a = sys.argv[1:]
    taslak = "--taslak" in a
    dosyalar = [x for x in a if x != "--taslak"] or glob.glob(os.path.join(run.OUT, "mac", "snap_*.jsonl.gz"))
    t0 = time.time()
    for k, v in kuru_calistir(dosyalar, taslak).items():
        print(f"{k}: {v}")
    print(f"süre: {time.time() - t0:.1f} sn")
