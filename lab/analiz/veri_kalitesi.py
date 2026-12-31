"""Veri kalitesi denetçisi (PLAN K11) — canlı kayıtların YAPISINA bakar, sonucuna bakmaz.

Kullanım: python3 -m lab.analiz.veri_kalitesi <canli dizini>   (ör. canli-veri dalındaki data/canli veya /var/lib/atlas/canli)

Kapsam: kesit.jsonl (P1), basit_gunluk.jsonl (V27–V36), basit_kt5.jsonl (V30), yukselen.jsonl (Y1).
Getiri, IC, t ya da kazanan/kaybeden HESAPLANMAZ; yalnız sayım, zaman, eksik alan ve tutarlılık. K7'nin 28 gün öncesi
"yalnız veri kalitesi" raporu bunu kullanır. Eşikler veri kalitesi eşikleridir (strateji parametresi değil); veri
görülmeden, kayıt biçiminden yazıldı:
- GEC_ESIK_DK: bir kaydın planlanan anından bu kadar dakika sonra alınması "geç" sayılır.
- Gün devri bayatlığı (K10 bulgusu, JASMY 30 Ara): 00:10 UTC kesitinde günlük mum yeni açıldıysa hacim ~10 dakikalıktır ve
  önceki 20:10 kesitinin (aynı paritenin) hacminden küçük olmalıdır. Hacim önceki kesitteki kadar ya da büyükse mum devrilmemiştir.
- Donmuş fiyat: close ve hacim önceki 4 saatlik kesitle birebir aynı.
- Kotasyon uyumsuzluğu: close, [bid, ask] aralığının KOTASYON_PAYI kadar dışında; geniş spread: (ask-bid)/orta > GENIS_SPREAD.
- Kısa geçmiş: Perf.1M == Perf.3M ise TradingView pencereyi dolduramamış, ikisini de listelenmeden bu yana getiriden
  hesaplamıştır (30 g getirisi aslında "listelenmeden beri" getiridir). SMA50/SMA20 boşsa parite 50/20 günden gençtir.
- Defter eksikliği yalnız defter bir kez kayda girdikten SONRA sayılır (yeni varyantın canlıya alınmadan önceki günleri hata değil).
"""
import json
import os
import sys
from collections import Counter, defaultdict

from lab import paralel as p
from lab import yukselen as y
from lab.basit import basit as b

GEC_ESIK_DK = 30
KOTASYON_PAYI = 0.02
GENIS_SPREAD = 0.01
UFUK_TOLERANS_MS = 15 * 60_000
SAAT_MS = 3_600_000
GUN_MS = 86_400_000
ORNEK = 5                       # raporda her bulgu için gösterilen en fazla örnek


def _oku(yol):
    if not os.path.exists(yol):
        return None
    out, bozuk = [], 0
    with open(yol) as f:
        for satir in f:
            if satir.strip():
                try:
                    out.append(json.loads(satir))
                except ValueError:
                    bozuk += 1
    return out, bozuk


def _bosluklar(sayilar):
    """Sıralı tam sayılarda eksik olanlar ve tekrar edenler."""
    c = Counter(sayilar)
    if not c:
        return [], []
    eksik = [n for n in range(min(c), max(c) + 1) if n not in c]
    return eksik, sorted(n for n, k in c.items() if k > 1)


def _kisa(s):
    return s.split(":")[-1].removesuffix("USDT")


# ---------------- kesit.jsonl ----------------
def kesit_denetle(satirlar):
    satirlar = sorted(satirlar, key=lambda r: r["dilim"])
    eksik, tekrar = _bosluklar([r["dilim"] for r in satirlar])
    r = {"kayit": len(satirlar), "gunluk": sum(1 for s in satirlar if s["dilim"] % p.GUN_DILIM == 0),
         "eksik_dilim": eksik, "tekrar_dilim": tekrar,
         "gec": [(s["dilim"], s.get("gec_dk")) for s in satirlar if (s.get("gec_dk") or 0) > GEC_ESIK_DK],
         "parite": [len(s["d"]) for s in satirlar], "az_parite": [s["dilim"] for s in satirlar if len(s["d"]) < p.ASGARI_PARITE],
         "eksik_alan": Counter(), "aralik_disi": [], "ters_kotasyon": [], "genis_spread": [], "kotasyon_uyumsuz": [],
         "gun_devri_bayat": [], "gun_devri_bilinmiyor": 0, "donmus": [], "hacim_geriledi": [], "kopya": [],
         "evren_giren": [], "evren_cikan": [], "kisa_gecmis": set()}
    onceki = None
    for s in satirlar:
        d, dl = s["d"], s["dilim"]
        gunluk = dl % p.GUN_DILIM == 0
        komsu = onceki["d"] if onceki is not None and onceki["dilim"] == dl - 1 else None
        imza = defaultdict(list)
        for sym, v in d.items():
            for a in p.ALANLAR:
                if v.get(a) is None:
                    r["eksik_alan"][a] += 1
            c, bid, ask = v.get("close"), v.get("bid"), v.get("ask")
            if (c is not None and c <= 0) or (v.get("ATR") is not None and v["ATR"] <= 0) \
                    or (v.get("RSI") is not None and not 0 <= v["RSI"] <= 100) \
                    or any(v.get(a) is not None and v[a] <= -100 for a in ("Perf.W", "Perf.1M", "Perf.3M", "change")):
                r["aralik_disi"].append((dl, _kisa(sym)))
            if bid and ask:
                if bid > ask:
                    r["ters_kotasyon"].append((dl, _kisa(sym), round(1e4 * (bid / ask - 1), 1)))
                elif (ask - bid) / ((ask + bid) / 2) > GENIS_SPREAD:
                    r["genis_spread"].append((dl, _kisa(sym), round(100 * (ask - bid) / ((ask + bid) / 2), 2)))
                if c and not bid * (1 - KOTASYON_PAYI) <= c <= ask * (1 + KOTASYON_PAYI):
                    r["kotasyon_uyumsuz"].append((dl, _kisa(sym)))
            if v.get("Perf.1M") is not None and v.get("Perf.1M") == v.get("Perf.3M"):
                r["kisa_gecmis"].add(_kisa(sym))
            if c is not None and v.get("volume") is not None:
                imza[(c, v["volume"])].append(_kisa(sym))
            o = komsu.get(sym) if komsu else None
            hv, ov = v.get("volume"), (o or {}).get("volume")
            if gunluk:
                if hv is None or ov is None:
                    r["gun_devri_bilinmiyor"] += 1
                elif hv >= ov:
                    r["gun_devri_bayat"].append((dl, _kisa(sym)))
            elif hv is not None and ov is not None and hv < ov:
                r["hacim_geriledi"].append((dl, _kisa(sym)))
            if o and c is not None and c == o.get("close") and hv is not None and hv == ov:
                r["donmus"].append((dl, _kisa(sym)))
        r["kopya"] += [(dl, sorted(x)) for x in imza.values() if len(x) > 1]
        if onceki is not None:
            r["evren_giren"] += [(dl, _kisa(x)) for x in sorted(set(d) - set(onceki["d"]))]
            r["evren_cikan"] += [(dl, _kisa(x)) for x in sorted(set(onceki["d"]) - set(d))]
        onceki = s
    r["kisa_gecmis"] = sorted(r["kisa_gecmis"])
    return r


# ---------------- basit_gunluk.jsonl ----------------
def gunluk_denetle(satirlar):
    satirlar = sorted(satirlar, key=lambda r: r["gun"])
    eksik, tekrar = _bosluklar([r["gun"] for r in satirlar])
    r = {"kayit": len(satirlar), "eksik_gun": eksik, "tekrar_gun": tekrar,
         "gec": [(s["gun"], s.get("gecikme_dk")) for s in satirlar if (s.get("gecikme_dk") or 0) > GEC_ESIK_DK],
         "kacan": [(s["gun"], s["kacan_gun"]) for s in satirlar if s.get("kacan_gun")],
         "ts_uyumsuz": [s["gun"] for s in satirlar if s.get("ts") is not None and s["ts"] // GUN_MS != s["gun"]],
         "eksik_defter": [], "fazla_pozisyon": []}
    gorulen = set()
    for s in satirlar:
        gorulen |= set(s.get("deger", {})) & set(b.DEFTERLER)
        eksik_d = sorted(gorulen - set(s.get("deger", {})))
        if eksik_d:
            r["eksik_defter"].append((s["gun"], eksik_d))
        for ad, poz in (s.get("pozisyon") or {}).items():
            if ad in b.DEFTERLER and len(poz) > b.DEFTERLER[ad]:
                r["fazla_pozisyon"].append((s["gun"], ad, len(poz)))
    return r


# ---------------- basit_kt5.jsonl ----------------
def kt5_denetle(satirlar):
    r = {"kayit": len(satirlar), "ufuk": dict(Counter(s["ufuk"] for s in satirlar)),
         "gec": sum(1 for s in satirlar if s.get("gec")), "ufuk_sapmasi": [], "bilinmeyen_ufuk": []}
    for s in satirlar:
        h = b.UFUKLAR.get(s["ufuk"])
        if h is None:
            r["bilinmeyen_ufuk"].append(s["ufuk"])
        elif abs(s["cikis_ts"] - s["giris_ts"] - h) > UFUK_TOLERANS_MS:
            r["ufuk_sapmasi"].append((_kisa(s["sembol"]), s["ufuk"], round((s["cikis_ts"] - s["giris_ts"]) / 60_000)))
    return r


# ---------------- yukselen.jsonl ----------------
def yukselen_denetle(satirlar):
    r = {"kayit": len(satirlar), "ufuk": {}, "az_evren": [], "eksik_grup": [], "ufuk_sapmasi": []}
    for u, n in y.UFUKLAR.items():
        x = [s for s in satirlar if s["ufuk"] == u]
        eksik, tekrar = _bosluklar([s["saat"] for s in x])
        r["ufuk"][u] = {"kayit": len(x), "eksik_saat": eksik, "tekrar_saat": tekrar}
        for s in x:
            if abs(s["cikis_ts"] - s["giris_ts"] - n * SAAT_MS) > UFUK_TOLERANS_MS:
                r["ufuk_sapmasi"].append((s["saat"], u, round((s["cikis_ts"] - s["giris_ts"]) / 60_000)))
    for s in satirlar:
        if s.get("evren_n", 0) < y.ASGARI_PARITE:
            r["az_evren"].append((s["saat"], s["ufuk"], s.get("evren_n")))
        for g in ("yukselen", "dusen"):
            if len(s.get(g) or {}) < y.GRUP:
                r["eksik_grup"].append((s["saat"], s["ufuk"], g, len(s.get(g) or {})))
    return r


# ---------------- rapor ----------------
def denetle(dizin):
    out = {}
    for ad, fn in (("kesit", kesit_denetle), ("basit_gunluk", gunluk_denetle), ("basit_kt5", kt5_denetle),
                   ("yukselen", yukselen_denetle)):
        o = _oku(os.path.join(dizin, ad + ".jsonl"))
        if o is None:
            out[ad] = None
            continue
        satirlar, bozuk = o
        out[ad] = fn(satirlar)
        out[ad]["bozuk_satir"] = bozuk
    return out


def _liste(x):
    if not x:
        return "yok"
    return f"{len(x)} — " + ", ".join(str(e) for e in x[:ORNEK]) + (" …" if len(x) > ORNEK else "")


def _satir(ad, x):
    return f"- {ad}: {_liste(x)}"


def rapor(r):
    s = ["# Veri kalitesi (yalnız yapı; getiriye bakılmadı)", ""]
    k = r.get("kesit")
    s.append("## kesit.jsonl (P1)")
    if k is None:
        s.append("- dosya yok")
    else:
        s += [f"- kayıt {k['kayit']} (günlük 00:10 dilimi {k['gunluk']}), bozuk satır {k['bozuk_satir']}",
              f"- parite sayısı: en az {min(k['parite'], default=0)}, en çok {max(k['parite'], default=0)}",
              _satir("eksik dilim", k["eksik_dilim"]), _satir("tekrar dilim", k["tekrar_dilim"]),
              _satir(f"geç (> {GEC_ESIK_DK} dk)", k["gec"]), _satir(f"az parite (< {p.ASGARI_PARITE})", k["az_parite"]),
              "- eksik alan: " + (", ".join(f"{a} {n}" for a, n in k["eksik_alan"].most_common()) or "yok"),
              _satir("aralık dışı değer", k["aralik_disi"]), _satir("ters kotasyon (bid > ask, bp)", k["ters_kotasyon"]),
              _satir(f"geniş spread (> %{100 * GENIS_SPREAD:.0f})", k["genis_spread"]),
              _satir(f"close kotasyon dışında (± %{100 * KOTASYON_PAYI:.0f})", k["kotasyon_uyumsuz"]),
              _satir("gün devri bayat (00:10'da mum devrilmemiş)", k["gun_devri_bayat"]),
              f"- gün devri sınanamadı (önceki 20:10 kesiti ya da hacim yok): {k['gun_devri_bilinmiyor']} parite-gün",
              _satir("donmuş fiyat (close ve hacim 4 saat aynı)", k["donmus"]),
              _satir("gün içinde hacim geriledi", k["hacim_geriledi"]), _satir("kopya (aynı close ve hacim)", k["kopya"]),
              _satir("kısa geçmiş (Perf.1M = Perf.3M; 30 g getirisi listelenmeden beri)", k["kisa_gecmis"]),
              _satir("evrene giren", k["evren_giren"]), _satir("evrenden çıkan", k["evren_cikan"])]
    g = r.get("basit_gunluk")
    s += ["", "## basit_gunluk.jsonl (V27–V36)"]
    if g is None:
        s.append("- dosya yok")
    else:
        s += [f"- kayıt {g['kayit']}, bozuk satır {g['bozuk_satir']}", _satir("eksik gün", g["eksik_gun"]),
              _satir("tekrar gün", g["tekrar_gun"]), _satir(f"geç karar (> {GEC_ESIK_DK} dk)", g["gec"]),
              _satir("kaçan gün", g["kacan"]), _satir("ts ile gün uyumsuz", g["ts_uyumsuz"]),
              _satir("eksik defter (kayda girdikten sonra)", g["eksik_defter"]), _satir("dilim sayısını aşan pozisyon", g["fazla_pozisyon"])]
    t = r.get("basit_kt5")
    s += ["", "## basit_kt5.jsonl (V30)"]
    if t is None:
        s.append("- dosya yok")
    else:
        uf = ", ".join(f"{u} {n}" for u, n in sorted(t["ufuk"].items())) or "-"
        s += [f"- kayıt {t['kayit']} ({uf}), kesintiye düşen {t['gec']}, bozuk satır {t['bozuk_satir']}",
              _satir("ufuk süresi sapması (> 15 dk)", t["ufuk_sapmasi"]), _satir("bilinmeyen ufuk", t["bilinmeyen_ufuk"])]
    u = r.get("yukselen")
    s += ["", "## yukselen.jsonl (Y1)"]
    if u is None:
        s.append("- dosya yok")
    else:
        s.append(f"- kayıt {u['kayit']}, bozuk satır {u['bozuk_satir']}")
        for ad, x in u["ufuk"].items():
            s.append(f"- {ad}: kayıt {x['kayit']}; eksik saat {_liste(x['eksik_saat'])}; tekrar {_liste(x['tekrar_saat'])}")
        s += [_satir(f"az evren (< {y.ASGARI_PARITE})", u["az_evren"]), _satir(f"eksik grup (< {y.GRUP})", u["eksik_grup"]),
              _satir("ufuk süresi sapması (> 15 dk)", u["ufuk_sapmasi"])]
    return "\n".join(s)


if __name__ == "__main__":
    print(rapor(denetle(sys.argv[1] if len(sys.argv) > 1 else "data/canli")))
