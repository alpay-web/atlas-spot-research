"""V25 Sadık ATLAS / V26 eşli rastgele — önceden ilan edilmiş değerlendirmenin mekanik uygulaması (PLAN K16).

Dayanak: DENEMELER 2026-12-12 09:00 (kabul ölçütü), 2026-12-16 (V25/V26 kaydı: "V25 yalnız V26'dan ayrışırsa bilgi taşıyor";
işlem başı ve tutma-saati başı karşılaştırma, çıkış nedeni dağılımı) ve 2027-01-02 01:30 İstanbul (uygulama ayrıntıları;
sunucuda hiç V25/V26 işlemi yokken yazıldı). Bu araç hiçbir eşik seçmez; varyant kodu ve defterleri değişmez.
Sunucu başlangıcından 28 gün dolmadan çıktı "ARA BAKIŞ — KARAR DEĞİL" (KARARLAR 2026-12-31). Rapor USDT ve % ile.

Kullanım: python3 -m lab.analiz.v25_degerlendirme <canli dizini>   (canli-veri dalının data/canli'si)
"""
import math
import os
import random
import statistics as st
import sys
from collections import Counter
from datetime import datetime, timezone

from lab.basit.basit import GUN_MS, yuzdelik
from lab.basit.degerlendirme import btc_yonu, deneme_sayisi, donemler, dsr, gunluk_kapanislar
from lab.basit.duyarlilik import oku_jsonl

ADAY, KONTROL = "V25", "V26"
KARAR_GUNU = 28
MIN_N = 30
Z90 = 1.645
M_POP, TOHUM = 1000, 20261216
PAY_SINIR = 0.5
ISINMA_BAR, BAR4S_MS = 50, 4 * 3_600_000


def kesinti_etkili(t, bosluklar):
    """motor._bosluktan_etkilendi ile aynı tanım."""
    return any(t["entry_ts"] < b and t["exit_ts"] > a for a, b in bosluklar)


def bosluklar(dizin):
    return [(g["from"], g["to"]) for g in oku_jsonl(os.path.join(dizin, "gaps.jsonl"))]


def getiri(t):
    return t["pnl"] / t["cost"] if t.get("cost") else 0.0


def ozet(islemler):
    """Bir varyantın kesintisiz işlem özeti."""
    n = len(islemler)
    if not n:
        return {"n": 0}
    g = [getiri(t) for t in islemler]
    saat = sum(t["cost"] * t["hold_s"] / 3600 for t in islemler)
    return {"n": n, "usdt": sum(t["pnl"] for t in islemler), "kazanan": sum(t["pnl"] > 0 for t in islemler),
            "ort": st.fmean(g), "saat_basi": sum(t["pnl"] for t in islemler) / saat if saat > 0 else None,
            "tutma_medyan_dk": st.median(t["hold_s"] for t in islemler) / 60,
            "cikis": Counter(t.get("exit_reason") or "?" for t in islemler)}


def welch_ga(a, b, z=Z90):
    """ort(a) − ort(b) ve normal yaklaşımla %90 GA; iki kolda da n ≥ MIN_N değilse yalnız fark."""
    if not a or not b:
        return {"na": len(a), "nb": len(b)}
    r = {"na": len(a), "nb": len(b), "fark": st.fmean(a) - st.fmean(b)}
    if len(a) >= MIN_N and len(b) >= MIN_N:
        h = z * math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))
        r.update(ga_alt=r["fark"] - h, ga_ust=r["fark"] + h, ayrisir=not (r["fark"] - h <= 0 <= r["fark"] + h))
    return r


def kontrol_populasyonu(aday_g, kontrol_g, M=M_POP, tohum=TOHUM):
    """V26 getirilerinden V25'in işlem sayısı kadar iadeli örneklem ortalamaları; V25 ortalamasının yüzdeliği."""
    if len(aday_g) < 1 or len(kontrol_g) < 1:
        return None
    rng = random.Random(tohum)
    n = len(aday_g)
    pop = sorted(st.fmean(rng.choices(kontrol_g, k=n)) for _ in range(M))
    kendi = st.fmean(aday_g)
    return {"ort": kendi, "yuzdelik": yuzdelik(kendi, pop), "p95": pop[int(0.95 * M) - 1], "gecer": kendi > pop[int(0.95 * M) - 1]}


def paylar(islemler):
    """(en büyük parite payı, parite, en büyük tek işlem payı); toplam kâr ≤ 0 ise None."""
    top = sum(t["pnl"] for t in islemler)
    if top <= 0:
        return None
    p = {}
    for t in islemler:
        p[t["symbol"]] = p.get(t["symbol"], 0.0) + t["pnl"]
    s = max(p, key=p.get)
    return p[s] / top, s.split(":")[-1], max(t["pnl"] for t in islemler) / top


def isinma_tahmini(dizin):
    """sadik_isinma kaydından 50. 4 saatlik barın açılış zamanı (ms); kayıt yoksa None."""
    bas = None
    for ad in ("errors.jsonl", "errors_son200.jsonl"):
        for r in oku_jsonl(os.path.join(dizin, ad)):
            if str(r.get("bilgi", "")).startswith("sadik_isinma"):
                bas = r["ts"] if bas is None else min(bas, r["ts"])
    if bas is None:
        return None
    return (bas // BAR4S_MS + ISINMA_BAR - 1) * BAR4S_MS


def _y(x, ondalik=2):
    return "-" if x is None else f"%{100 * x:+.{ondalik}f}".replace(".", ",")


def _p(x):
    return f"%{100 * x:.1f}".replace(".", ",")


def _u(x):
    return f"{x:+.2f} USDT".replace(".", ",")


def _z(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def rapor(dizin, denemeler_yolu=None, simdi=None):
    tum = [t for t in oku_jsonl(os.path.join(dizin, "trades.jsonl")) if t.get("variant") in (ADAY, KONTROL)]
    bos = bosluklar(dizin)
    temiz = {v: [t for t in tum if t["variant"] == v and not kesinti_etkili(t, bos)] for v in (ADAY, KONTROL)}
    etkili = Counter(t["variant"] for t in tum if kesinti_etkili(t, bos))
    kesit = oku_jsonl(os.path.join(dizin, "kesit.jsonl"))
    kapanis = gunluk_kapanislar(kesit)
    N = deneme_sayisi(denemeler_yolu or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "DENEMELER.md"))
    simdi = simdi if simdi is not None else int(datetime.now(timezone.utc).timestamp() * 1000)
    bas = min((r["ts"] for r in kesit if "ts" in r), default=None)
    gun = (simdi - bas) / GUN_MS if bas else 0.0
    ara = gun < KARAR_GUNU

    s = ["# V25 Sadık ATLAS / V26 eşli rastgele — önceden ilan edilmiş değerlendirme", ""]
    s.append("**ARA BAKIŞ — KARAR DEĞİL**" if ara else "**KARAR ÇIKTISI**")
    s.append(f"- Sunucu başlangıcı: {_z(bas) if bas else '-'}; geçen {gun:.1f} gün (karar {KARAR_GUNU}. günde).".replace(".", ",", 1))
    it = isinma_tahmini(dizin)
    if it:
        durum = "geçti" if simdi >= it else "bekleniyor"
        s.append(f"- Isınma tahmini (50 × 4 sa bar): {_z(it)} ({durum}; tahmin, karar değil).")
    s.append(f"- Kesintiyle örtüşen, ölçüte girmeyen işlem: V25 {etkili.get(ADAY, 0)}, V26 {etkili.get(KONTROL, 0)}.")
    s.append(f"- Deneme sayısı N = {N if N else '-'}.")
    s.append("")
    s.append("## İşlem özeti (kesintisiz)")
    s.append("| Varyant | İşlem | Kazanan | Net | İşlem başı | Tutma-saati başı | Tutma medyanı |")
    s.append("|---|---|---|---|---|---|---|")
    oz = {v: ozet(temiz[v]) for v in (ADAY, KONTROL)}
    for v, o in oz.items():
        if not o["n"]:
            s.append(f"| {v} | 0 | - | - | - | - | - |")
            continue
        s.append(f"| {v} | {o['n']} | {o['kazanan']} | {_u(o['usdt'])} | {_y(o['ort'], 3)} | {_y(o['saat_basi'], 4)} | "
                 f"{o['tutma_medyan_dk']:.0f} dk |".replace(".", ","))
    for v, o in oz.items():
        if o["n"]:
            s.append(f"- {v} çıkış nedenleri: " + ", ".join(f"{k} {c}" for k, c in o["cikis"].most_common()))
    s.append("")
    ga, gb = [getiri(t) for t in temiz[ADAY]], [getiri(t) for t in temiz[KONTROL]]
    w = welch_ga(ga, gb)
    s.append("## V25 − V26 (işlem başı net getiri farkı)")
    if "fark" not in w:
        s.append(f"- Yetersiz: V25 {w['na']}, V26 {w['nb']} işlem.")
    elif "ga_alt" not in w:
        s.append(f"- Fark {_y(w['fark'], 3)} (V25 {w['na']}, V26 {w['nb']} işlem; GA için iki kolda ≥ {MIN_N} gerekli).")
    else:
        s.append(f"- Fark {_y(w['fark'], 3)}, %90 GA [{_y(w['ga_alt'], 3)}; {_y(w['ga_ust'], 3)}] → "
                 + ("ayrışıyor (bilgi taşıyor)" if w["ayrisir"] else "ayrışmıyor"))
    s.append("")
    s.append("## Kabul ölçütü (2026-12-12)")
    s.append("- (1) Dayanak: ATLAS v95.4 bilgi birikimi (SADIK_ATLAS.md), sonuçlardan önce yazıldı.")
    dn = donemler([{"defter": ADAY, "giris_ts": t["entry_ts"], "cikis_ts": t["exit_ts"], "pnl": t["pnl"]}
                   for t in temiz[ADAY]], ADAY)
    tamam = [d for d in dn if d["tamam"]]
    s.append(f"- (2) Tamamlanan dönem: {len(tamam)} / 3 gerekli; pozitif: {sum(d['pnl'] > 0 for d in tamam)}.")
    for i, d in enumerate(dn, 1):
        y = btc_yonu(kapanis, d["bas"] // GUN_MS, d["son"] // GUN_MS)
        rej = "-" if y is None else ("yükselen" if y > 0 else "düşen/yatay")
        s.append(f"  - Dönem {i}{'' if d['tamam'] else ' (eksik)'}: {_z(d['bas'])} → {_z(d['son'])}, {d['n']} işlem, "
                 f"{_u(d['pnl'])}, BTC {_y(y)} ({rej})")
    r = dsr(ga, N)
    s.append(f"- (3a) DSR (işlem başı SR, T = {r['T']}): " + (f"{r['dsr']:.3f}".replace(".", ",") + " (eşik 0,95)"
                                                               if "dsr" in r else "hesaplanamaz"))
    kp = kontrol_populasyonu(ga, gb)
    s.append("- (3b) V26 popülasyonu (M = 1.000): " + ("yetersiz" if kp is None else
             f"V25 ort. {_y(kp['ort'], 3)}, yüzdelik {_p(kp['yuzdelik'])}, 95. yüzdelik {_y(kp['p95'], 3)} → "
             + ("geçer" if kp["gecer"] else "geçmez")))
    rejimler = set()
    for d in tamam:
        y = btc_yonu(kapanis, d["bas"] // GUN_MS, d["son"] // GUN_MS)
        if y is not None and d["pnl"] >= 0:
            rejimler.add("yükselen" if y > 0 else "düşen/yatay")
    s.append(f"- (4) Zarar etmediği rejimler (tamamlanan dönemler): {', '.join(sorted(rejimler)) or '-'} (ikisi de gerekli).")
    p = paylar(temiz[ADAY])
    s.append("- (5) B2 dolum (kayıtla). " + ("Toplam kâr ≤ 0, pay hesaplanmaz." if p is None else
             f"En büyük parite payı {_p(p[0])} ({p[1]}), en büyük tek işlem payı {_p(p[2])} (sınır %50)."))
    if not ara:
        s.append("")
        s.append("Karar satırı ana sohbetin/sahibin değerlendirmesine bırakılır; araç yalnız ölçütleri uygular.")
    return "\n".join(s)


if __name__ == "__main__":
    print(rapor(sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "canli")))
