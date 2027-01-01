"""M1 milisaniye ölçümü — önceden ilan edilmiş 7 gün karar kuralının mekanik uygulaması (PLAN K14).

Dayanak: DENEMELER 2026-12-29 21:00 UTC (kural), 2026-12-30 01:55 UTC (sürüm 2, 7 gün sürüm 2'den başlar) ve
2027-01-01 09:30 İstanbul (uygulama ayrıntıları; sonuçlara bakılmadan yazıldı). Bu araç hiçbir eşik seçmez; eşikler kayıttan:
- Kahin: bir ufukta maliyeti (%0,20 + spread) aşan pencere oranı < %5 ise o ufuk kalıcı kapanır.
- Sinyal: 250 ms gecikmeli brüt kazanç − (%0,20 + spread), UTC günleri arası t ≥ 3 ve ortalama > 0 ise varyant adayı.
  Hiçbiri aday değilse milisaniye konusu kapanır. Rastgele yalnız kontroldür.
Pencere dolmadan çıktı "ARA BAKIŞ — KARAR DEĞİL" diye işaretlenir. bp yalnız kodda; rapor % ile.

Kullanım: python3 -m lab.analiz.m1_karar <canli dizini>   (ör. canli-veri dalının data/canli'si; ms_deney.jsonl okunur)
"""
import json
import math
import os
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

from lab import ms_deney as ms

KAHIN_ESIK = 0.05
T_ESIK = 3.0
KARAR_GECIKME_MS = 250
PENCERE_GUN = 7
EN_AZ_GUN = 5
BEKLENEN_KOSU_GUN = 24                  # saatte bir 10 dk (yalnız veri kalitesi satırı için)
SINYALLER = ("denge", "akis", "btc_oncu")
KONTROL = "rastgele"
SURUM = 2


def oku(yol):
    out, bozuk = [], 0
    if not os.path.exists(yol):
        return out, bozuk
    with open(yol) as f:
        for satir in f:
            if satir.strip():
                try:
                    out.append(json.loads(satir))
                except ValueError:
                    bozuk += 1
    return out, bozuk


def _gun(z):
    return date.fromisoformat(z[:10])


def ayir(satirlar):
    """Sürüm 2 başarılı koşular, hata satırları (sürüm 2 başladıktan sonra) ve sürüm 1 sayısı; pencere günleri."""
    basarili = sorted((x for x in satirlar if x.get("surum") == SURUM and "hata" not in x), key=lambda x: x["zaman"])
    if not basarili:
        return {"kosu": [], "hata": [], "surum1": len(satirlar), "pencere": [], "pencere_disi": 0}
    bas = basarili[0]["zaman"]
    pencere = [_gun(bas) + timedelta(days=i) for i in range(PENCERE_GUN)]
    icinde = [x for x in basarili if _gun(x["zaman"]) <= pencere[-1]]
    hata = [x for x in satirlar if "hata" in x and x.get("zaman", "") >= bas and _gun(x["zaman"]) <= pencere[-1]]
    surum1 = sum(1 for x in satirlar if x.get("surum") != SURUM and "hata" not in x)
    return {"kosu": icinde, "hata": hata, "surum1": surum1, "pencere": pencere,
            "pencere_disi": len(basarili) - len(icinde)}


def kahin(kosular):
    """Ufuk başına n ağırlıklı maliyeti aşan oran ve ortalama mutlak hareket (bp)."""
    top = defaultdict(lambda: [0, 0.0, 0.0])
    for k in kosular:
        for h, v in (k.get("kahin") or {}).items():
            n = v.get("n", 0)
            if n:
                t = top[int(h)]
                t[0] += n
                t[1] += v["maliyeti_asan_oran"] * n
                t[2] += v["ort_hareket_bp"] * n
    return {h: {"n": n, "oran": a / n, "hareket_bp": m / n} for h, (n, a, m) in sorted(top.items())}


def _spread(kosu, sinyal):
    sp = kosu.get("spread_bp") or {}
    v = [x for p, x in sp.items() if not (sinyal == "btc_oncu" and p == "btcusdt")]
    return st.fmean(v) if v else None


def gunluk(kosular, sinyal, ufuk, gecikme=KARAR_GECIKME_MS):
    """UTC günü → (n ağırlıklı brüt bp, n ağırlıklı spread bp, n)."""
    anahtar = f"{sinyal}@{gecikme}ms"
    birik = defaultdict(lambda: [0, 0.0, 0.0])
    for k in kosular:
        v = ((k.get("sinyal") or {}).get(str(ufuk)) or {}).get(anahtar) or {}
        sp = _spread(k, sinyal)
        if "ort_bp" not in v or sp is None:
            continue
        b = birik[_gun(k["zaman"])]
        b[0] += v["n"]
        b[1] += v["ort_bp"] * v["n"]
        b[2] += sp * v["n"]
    return {g: (b / n, s / n, n) for g, (n, b, s) in sorted(birik.items()) if n}


def gunler_arasi(x):
    if len(x) < 2:
        return {"gun": len(x), "ort": st.fmean(x) if x else None, "t": None}
    sap = st.stdev(x)
    ort = st.fmean(x)
    return {"gun": len(x), "ort": ort, "t": ort / (sap / math.sqrt(len(x))) if sap else None}


def sinyal_sinama(kosular, sinyal, ufuk):
    g = gunluk(kosular, sinyal, ufuk)
    fazla = [b - (ms.KOMISYON_BP + s) for b, s, _ in g.values()]
    r = gunler_arasi(fazla)
    r["brut_bp"] = st.fmean(b for b, _, _ in g.values()) if g else None
    r["maliyet_bp"] = st.fmean(ms.KOMISYON_BP + s for _, s, _ in g.values()) if g else None
    r["n"] = sum(n for _, _, n in g.values())
    r["aday"] = (sinyal != KONTROL and r["gun"] >= EN_AZ_GUN and r["ort"] is not None and r["ort"] > 0
                 and r["t"] is not None and r["t"] >= T_ESIK)
    return r


def havuz_brut(kosular, sinyal, ufuk, gecikme):
    """Bilgi: tüm pencere boyunca n ağırlıklı brüt (bp)."""
    g = gunluk(kosular, sinyal, ufuk, gecikme)
    n = sum(x[2] for x in g.values())
    return (sum(x[0] * x[2] for x in g.values()) / n) if n else None


def karar(satirlar, simdi=None):
    a = ayir(satirlar)
    simdi = datetime.now(timezone.utc) if simdi is None else simdi
    kosular = a["kosu"]
    gunler = sorted({_gun(k["zaman"]) for k in kosular})
    tamam = bool(a["pencere"]) and simdi.date() > a["pencere"][-1]
    kh = kahin(kosular)
    sin = {(s, h): sinyal_sinama(kosular, s, h) for s in SINYALLER + (KONTROL,) for h in ms.UFUKLAR_MS}
    if not tamam:
        durum = "ARA BAKIŞ — KARAR DEĞİL"
    elif len(gunler) < EN_AZ_GUN:
        durum = "YETERSİZ VERİ"
    else:
        durum = "KARAR GÜNÜ"
    return {"durum": durum, "ayir": a, "gunler": gunler, "kahin": kh, "sinyal": sin,
            "kapanan_ufuk": [h for h, v in kh.items() if v["oran"] < KAHIN_ESIK],
            "aday": [k for k, v in sin.items() if v["aday"]]}


def _p(bp, ondalik=3):
    return "-" if bp is None else f"%{bp / 100:+.{ondalik}f}".replace(".", ",")


def _o(x, ondalik=2):
    return "-" if x is None else f"%{100 * x:.{ondalik}f}".replace(".", ",")


def _t(x):
    return "-" if x is None else f"{x:+.2f}".replace(".", ",")


def _ufuk(h):
    return f"{h} ms" if h < 1000 else f"{h // 1000} sn"


def rapor(dizin, simdi=None):
    satirlar, bozuk = oku(os.path.join(dizin, "ms_deney.jsonl"))
    r = karar(satirlar, simdi)
    a = r["ayir"]
    if not a["pencere"]:
        return "# M1 karar kuralı\n\nSürüm 2 başarılı koşu yok."
    p0, p1 = a["pencere"][0], a["pencere"][-1]
    say = Counter(_gun(k["zaman"]) for k in a["kosu"])
    hsay = Counter(_gun(k["zaman"]) for k in a["hata"])
    gec = [k["veri_gecikmesi_ms"]["p50"] for k in a["kosu"] if "veri_gecikmesi_ms" in k]
    eksik_parite = sum(1 for k in a["kosu"] if len(k.get("ornek") or {}) < len(ms.PARITELER))
    y = ["# M1 milisaniye ölçümü — önceden ilan edilmiş karar kuralı", "",
         (f"**{r['durum']}.** Pencere {p0} – {p1} UTC ({PENCERE_GUN} gün, sürüm 2); karar {p1 + timedelta(days=1)} 00:00 UTC'den sonra. "
          f"Geçerli gün {len(r['gunler'])} (en az {EN_AZ_GUN})."), "",
         "## Veri kalitesi", "",
         (f"- Başarılı koşu {len(a['kosu'])}, hata {len(a['hata'])}, sürüm 1 (karara girmez) {a['surum1']}, "
          f"pencere sonrası {a['pencere_disi']}, bozuk satır {bozuk}. Beklenen günde {BEKLENEN_KOSU_GUN} koşu."),
         "- Gün başına koşu (hata): " + ", ".join(f"{g.strftime('%d.%m')} {say.get(g, 0)} ({hsay.get(g, 0)})"
                                                for g in a["pencere"] if g <= max(say, default=p0)),
         (f"- Veri gecikmesi (koşu p50'lerinin ortancası): {st.median(gec):.0f} ms; 5 paritenin tamamı olmayan koşu: {eksik_parite}."
          if gec else "- Veri gecikmesi kaydı yok."), "",
         "## (1) Kahin tavanı — yön hep bilinse maliyeti aşan oran", "",
         "| Ufuk | Pencere | Ort. mutlak hareket | Maliyeti aşan | Sonuç (< %5 → kapanır) |", "|---|---|---|---|---|"]
    for h, v in r["kahin"].items():
        y.append(f"| {_ufuk(h)} | {v['n']} | {_p(v['hareket_bp'], 4).replace('+', '')} | {_o(v['oran'])} | "
                 f"{'kapanır' if v['oran'] < KAHIN_ESIK else 'açık'} |")
    y += ["", f"## (2) Sinyaller — {KARAR_GECIKME_MS} ms gecikmeli brüt − (%0,20 + spread), UTC günleri arası", "",
          "| Sinyal | Ufuk | Gün | n | Brüt | Maliyet | Fazla (ort.) | t | Aday (t ≥ 3, fazla > 0) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for (s, h), v in r["sinyal"].items():
        aday = "kontrol" if s == KONTROL else ("EVET" if v["aday"] else "hayır")
        y.append(f"| {s} | {_ufuk(h)} | {v['gun']} | {v['n']} | {_p(v['brut_bp'], 4)} | {_p(v['maliyet_bp'])} | "
                 f"{_p(v['ort'])} | {_t(v['t'])} | {aday} |")
    y += ["", "## Bilgi — gecikmeye göre havuzlanmış brüt (karar değil)", "",
          "| Sinyal | Ufuk | " + " | ".join(f"{g} ms" for g in ms.GECIKMELER_MS) + " |",
          "|---|---|" + "---|" * len(ms.GECIKMELER_MS)]
    kosular = a["kosu"]
    for s in SINYALLER + (KONTROL,):
        for h in ms.UFUKLAR_MS:
            y.append(f"| {s} | {_ufuk(h)} | " + " | ".join(_p(havuz_brut(kosular, s, h, g), 4) for g in ms.GECIKMELER_MS) + " |")
    y += ["", "## Sonuç", ""]
    if r["durum"] != "KARAR GÜNÜ":
        y.append(f"- {r['durum']}: kural uygulanmaz; aşağıdaki satır yalnız mekanik önizlemedir.")
    kap = ", ".join(_ufuk(h) for h in r["kapanan_ufuk"]) or "yok"
    y.append(f"- Kahin ölçütüyle kapanan ufuklar: {kap}.")
    if r["aday"]:
        y.append("- Varyant adayı (yeni kayıt, rastgele eşiyle; 12 sınama eklenir): "
                 + ", ".join(f"{s} @ {_ufuk(h)}" for s, h in r["aday"]) + ".")
    else:
        y.append("- Aday sinyal yok → milisaniye konusu kapanır (sunucudaki saatlik M1 işinin durdurulması ana sohbetin kararı).")
    return "\n".join(y)


if __name__ == "__main__":
    print(rapor(sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "canli")))
