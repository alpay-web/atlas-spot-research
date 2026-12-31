"""V27–V36 duyarlılık satırları (PLAN K12; önceden ilan: docs/arastirma/veri_kalitesi.md, 2026-12-31).

Yalnız raporlama. Varyantların kodu, kararları ve defterleri değişmez; deneme sayısı artmaz; karar kuralının yerine geçmez.
Ana sonucun yanına üç çıkarma satırı yazılır. Tanımlar P1 ile aynı (lab/paralel.py `duyarlilik_kumeleri`):
- bayat: girişin karar günündeki 00:10 UTC kesitinde günlük mumu devrilmemiş parite (hacim önceki 20:10 kesitinden büyük/eşit);
- kisa_gecmis: Perf.1M = Perf.3M (TradingView pencereyi dolduramıyor, getiri listelenmeden beri);
- genis_spread: kesitte (ask - bid) / orta > %1.

Günlük defterler (KT1, KT1-R, KT1b, E1, E1-R, E2, E2-K, KT1-A, KT1-A-R): birim = giriş lotu ("dilim"). Kapananlar
basit_trades.jsonl'den, açıklar state.json'daki lotlardan (son temkinli fiyat, çıkış komisyonu düşülmeden; defterin
getiri() tanımıyla aynı) gelir. Lotun bayrakları giriş günü g'nin 00:10 kesitinden (dilim = g × 6) okunur.
"X hariç" = bayraklı dilimlerin kârı/zararı çıkarılmış toplam, defterin sermayesine oranla. Strateji yeniden çalıştırılmaz:
çıkarılan dilimin yerine başka parite seçilmiş sayılmaz (P1'den farkı bu).
KT5 (V30): birim = giriş; bayraklar girişin düştüğü 4 saatlik dilimin kesitinden. KT5 günlük alan okumadığı için bayat
satırı uygulanmaz. Geç kollar (gec=True) KT5 özeti gibi dışarıda.

Kullanım: python3 -m lab.basit.duyarlilik <canli dizini>   (ör. canli-veri dalının data/canli'si)
"""
import json
import os
import sys

from lab.basit.basit import DEFTERLER, DILIM, GUN_MS, UFUKLAR
from lab.paralel import DILIM_MS, GUN_DILIM, KAYMA_MS, duyarlilik_kumeleri

VNO = {"KT1": "V27", "KT1-R": "V28", "KT1b": "V29", "KT5": "V30", "E1": "V31", "E1-R": "V32", "E2": "V33",
       "E2-K": "V34", "KT1-A": "V35", "KT1-A-R": "V36"}
CIKARMALAR = (("bayat", "Bayat hariç"), ("kisa_gecmis", "Kısa geçmiş hariç"), ("genis_spread", "Spread > %1 hariç"))


def oku_jsonl(yol):
    if not os.path.exists(yol):
        return []
    with open(yol) as f:
        return [json.loads(x) for x in f if x.strip()]


def dilimler(islemler, basit_durum):
    """[{defter, sembol, gun, pnl, acik}]; anahtar (defter, sembol, giris_ts): kısmi satışlar ve açık kalan kısım birleşir."""
    out = {}
    for t in islemler:
        k = (t["defter"], t["sembol"], t["giris_ts"])
        r = out.setdefault(k, {"defter": k[0], "sembol": k[1], "gun": k[2] // GUN_MS, "pnl": 0.0, "acik": False})
        r["pnl"] += t["pnl"]
    for ad, d in ((basit_durum or {}).get("defter") or {}).items():
        for s, lot in d["lotlar"].items():
            k = (ad, s, lot["giris_ts"])
            r = out.setdefault(k, {"defter": ad, "sembol": s, "gun": lot["giris_gun"], "pnl": 0.0, "acik": True})
            r["pnl"] += lot["qty"] * lot["son_fiyat"] - lot["maliyet"]
            r["acik"] = True
    return sorted(out.values(), key=lambda r: (r["defter"], r["gun"], r["sembol"]))


def bayraklar(sembol, dilim_no, kumeler, kayitli):
    """{ad: True/False} ya da None (o dilimde kesit yoksa: bilinmiyor)."""
    if dilim_no not in kayitli:
        return None
    return {ad: sembol in kumeler[ad].get(dilim_no, ()) for ad, _ in CIKARMALAR}


def defter_tablosu(dilim_listesi, kesit):
    kumeler = duyarlilik_kumeleri(kesit)
    kayitli = {r["dilim"] for r in kesit}
    sonuc = {}
    for ad, n in DEFTERLER.items():
        sermaye = n * DILIM
        ds = [r for r in dilim_listesi if r["defter"] == ad]
        b = [(r, bayraklar(r["sembol"], r["gun"] * GUN_DILIM, kumeler, kayitli)) for r in ds]
        satir = {"sermaye": sermaye, "dilim": len(ds), "acik": sum(r["acik"] for r in ds),
                 "pnl": sum(r["pnl"] for r in ds), "bilinmiyor": sum(f is None for _, f in b)}
        for k, _ in CIKARMALAR:
            cik = [r for r, f in b if f and f[k]]
            satir[k] = {"n": len(cik), "pnl": satir["pnl"] - sum(r["pnl"] for r in cik),
                        "pariteler": sorted({r["sembol"].split(":")[-1] for r in cik})}
        sonuc[ad] = satir
    return sonuc


def kt5_tablosu(kollar, kesit):
    kumeler = duyarlilik_kumeleri(kesit)
    kayitli = {r["dilim"] for r in kesit}
    sonuc = {}
    for u in UFUKLAR:
        k = [x for x in kollar if x["ufuk"] == u and not x["gec"]]
        b = [(x, bayraklar(x["sembol"], (x["giris_ts"] - KAYMA_MS) // DILIM_MS, kumeler, kayitli)) for x in k]
        satir = {"n": len(k), "net": _ort([x["net"] for x in k]), "bilinmiyor": sum(f is None for _, f in b)}
        for ad, _ in CIKARMALAR[1:]:
            kalan = [x for x, f in b if not (f and f[ad])]
            satir[ad] = {"n": len(k) - len(kalan), "net": _ort([x["net"] for x in kalan])}
        sonuc[u] = satir
    return sonuc


def _ort(x):
    return sum(x) / len(x) if x else None


def _usdt(pnl, sermaye):
    return f"{pnl:+.2f} USDT (%{100 * pnl / sermaye:+.2f})".replace(".", ",")


def _yuzde(x):
    return "-" if x is None else f"%{100 * x:+.2f}".replace(".", ",")


def rapor(dizin):
    kesit = oku_jsonl(os.path.join(dizin, "kesit.jsonl"))
    durum = {}
    yol = os.path.join(dizin, "state.json")
    if os.path.exists(yol):
        with open(yol) as f:
            durum = json.load(f).get("basit") or {}
    ds = dilimler(oku_jsonl(os.path.join(dizin, "basit_trades.jsonl")), durum)
    t = defter_tablosu(ds, kesit)
    y = ["# V27–V36 duyarlılık satırları (raporlama; karar kuralı değil)", "",
         (f"Kesit: {len(kesit)} görüntü. Günlük defterler: kapanan + açık dilimler (açıklar son temkinli fiyattan, çıkış "
          "komisyonu düşülmeden). Hücre: kalan toplam kâr/zarar ve sermayeye oranı; [çıkarılan dilim sayısı]."), "",
         "| Varyant | Dilim (açık) | Ana | " + " | ".join(b for _, b in CIKARMALAR) + " | Kesitsiz dilim |",
         "|---|---|---|---|---|---|---|"]
    for ad, r in t.items():
        h = " | ".join(f"{_usdt(r[k]['pnl'], r['sermaye'])} [{r[k]['n']}]" for k, _ in CIKARMALAR)
        y.append(f"| {VNO[ad]} {ad} | {r['dilim']} ({r['acik']}) | {_usdt(r['pnl'], r['sermaye'])} | {h} | {r['bilinmiyor']} |")
    isimler = [(f"{VNO[ad]} {ad}", b, r[k]["pariteler"]) for ad, r in t.items() for k, b in CIKARMALAR if r[k]["n"]]
    if isimler:
        y += ["", "Çıkarılan pariteler: " + "; ".join(f"{v} {b.lower()}: {', '.join(p)}" for v, b, p in isimler)]
    k5 = kt5_tablosu(oku_jsonl(os.path.join(dizin, "basit_kt5.jsonl")), kesit)
    y += ["", "V30 KT5 (giriş başı ortalama net; bayat satırı uygulanmaz: KT5 günlük alan okumaz)", "",
          "| Ufuk | Giriş | Ana | " + " | ".join(b for _, b in CIKARMALAR[1:]) + " | Kesitsiz |", "|---|---|---|---|---|---|"]
    for u, r in k5.items():
        h = " | ".join(f"{_yuzde(r[ad]['net'])} [{r[ad]['n']}]" for ad, _ in CIKARMALAR[1:])
        y.append(f"| {u} | {r['n']} | {_yuzde(r['net'])} | {h} | {r['bilinmiyor']} |")
    return "\n".join(y)


if __name__ == "__main__":
    print(rapor(sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "canli")))
