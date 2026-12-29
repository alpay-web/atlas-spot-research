"""Uyarlanabilir arama: ardışık yarılama + evrimsel ileri seçim (yalnız keşif fazında).

Her nesil sonunda (kural["nesil_saat"]) aile blokları içinde:
- Puan YALNIZ bu neslin canlı verisiyle (defter katmanı NESIL): Σr / √(n + n0). İşlemsiz üye puanı 0.
- En iyi koru_oran tutulur; geri kalanı budanır. Budanan üye geri gelmez: her üye ziyaret kümesine yazılır ve
  ziyaret edilmiş genom bir daha örneklenmez.
- Boşalan satırların taze_oran'ı ailenin Sobol akışından (küresel keşif), kalanı hayatta kalanların
  komşuluğundan (1-2 boyutta ±1 ızgara adımı, %20 olasılıkla o boyutta rastgele değer) doldurulur.
- Yeni üye boş defterle başlar; hayatta kalanların pozisyonları ve keşif birikimi sürer.
- Kontrol ailesi (rastgele giriş) ve uzayı satır sayısına sığan küçük aileler (basit kurallar) aranmaz: sabit kalır.
Kural 2: arama geçmiş veriyle yapılmaz; her nesil yalnız kendisinden sonra gelen canlı veriyle değerlendirilir.
Çoklu test: ziyaret edilen her üye deneme sayısına girer (Motor.deneme_sayilari).
"""
from __future__ import annotations

import math
import random

from lab.populasyon.defter import NESIL
from lab.populasyon.uzay import alt_tohum, uye_anahtari


def mutasyon(genom, boy, rng, ziyaret, ai, deneme=20):
    """Komşu genom (ziyaret edilmemiş) ya da None."""
    D = len(genom)
    if D == 0:
        return None
    for _ in range(deneme):
        g = list(genom)
        for j in rng.sample(range(D), min(D, rng.choice((1, 2)))):
            if boy[j] <= 1:
                continue
            if rng.random() < 0.2:
                g[j] = rng.randrange(boy[j])
            else:
                adim = rng.choice((-1, 1))
                if not 0 <= g[j] + adim < boy[j]:
                    adim = -adim
                g[j] += adim
        g = tuple(g)
        if g != tuple(genom) and uye_anahtari(ai, g) not in ziyaret:
            return g
    return None


def nesil_puani(n, s1, n0):
    return s1 / math.sqrt(n + n0)


def nesil_sec(motor, ts):
    pop, d, k = motor.pop, motor.defter, motor.kural
    b = motor._acc(NESIL)
    rng = random.Random(alt_tohum(pop.tohum, f"nesil:{motor.nesil_no}"))
    budanan = dogan = mutant = 0
    for ai, ail in enumerate(pop.aileler):
        b0, b1 = pop.bloklar[ai]
        m = b1 - b0
        if ail.kontrol or m < 2 or ail.buyukluk() <= m:
            continue
        satir = list(range(b0, b1))
        satir.sort(key=lambda v: (-nesil_puani(b["n"][v], b["s1"][v], k["nesil_n0"]), v))
        koru = max(1, int(round(m * k["koru_oran"])))
        hayatta, buda = satir[:koru], satir[koru:]
        if not buda:
            continue
        taze = int(round(len(buda) * k["taze_oran"]))
        yeni, gor = [], set()
        for i in range(len(buda) - taze):
            g = mutasyon(pop.genom_al(hayatta[i % koru]), ail.boy, rng, pop.ziyaret, ai)
            if g is not None and g not in gor:
                yeni.append(g)
                gor.add(g)
        mutant += len(yeni)
        yeni += pop.yeni_genomlar(ai, len(buda) - len(yeni))
        for v, g in zip(buda, yeni, strict=True):
            pop.yaz(v, ai, g, ts)
        idx = buda
        if motor.arka == "np":
            import numpy as np
            d.satir_sifirla(np.array(idx))
        else:
            for v in idx:
                d.satir_sifirla(v)
        budanan += len(buda)
        dogan += len(yeni)
    return {"budanan": budanan, "dogan": dogan, "mutant": mutant}
