"""V27–V36 önceden ilan edilmiş değerlendirme raporu (PLAN K13; DENEMELER 2026-12-16 18:45 ve 2026-12-30 06:35 UTC).

Yalnız raporlama ve karar kuralının mekanik uygulaması. Varyantların kodu, kararları ve defterleri değişmez; hiçbir eşik
veya parametre bu raporun çıktısına bakılarak seçilmez. 28 gün dolmadan çıktı "ara bakış — karar değil" diye işaretlenir.

Ölçütler (DENEMELER'deki numaralarla):
- V27/V28 (1) KT1 − KT1-R haftalık eşli fark, %90 GA (normal yaklaşım, basit.eslesik_fark). Aynı biçimde E1 − E1-R.
- V27 (2) KT1 en büyük düşüşü ≤ ALTUT-SEPET'inkinin yarısı.
- V27 (3) Rastgele popülasyon yüzdeliği (M = 1.000, günlük 00:10 kesit kapanışları, basit.rastgele_populasyon).
  KT1'in yolu aynı kapanışlarla yeniden muhasebelenir (basit.yol_getirisi): elma-elma karşılaştırma.
- V27 (4) Kabul ölçütü: dönem sayısı (≥ 3 gün ve ≥ 30 kapanmış işlem, örtüşmeyen), Deflated Sharpe olasılığı,
  rejim (dönemde BTC yönü), tek parite payı.
- KT1b: KT1 − KT1b günlük fark. KT5: ufuk başına |brüt| medyanı / %0,27 ve net ortalama. E2: E2 − E2-K günlük fark, düşüşler.
- V35 (1) KT1 − KT1-A günlük fark; kapı açık/kapalı günler ayrı. (2) KT1-A − KT1-A-R haftalık; kapalı kapı günleri alt kümesi.
  (3) KT1-A ve KT1-A-R en büyük düşüşü.

Uygulama ayrıntıları (2027-01-01, sonuçlara bakılmadan yazıldı; DENEMELER'de belirtilmemiş boşlukları doldurur):
- Günlük getiri = ardışık iki karar kaydı arasındaki defter değeri farkı / sermaye (defterler bileşik büyümez).
  Arada kaçan karar günü varsa (kayıtta kacan_gun > 0) o aralık eşli farklardan çıkarılır (KARARLAR 2026-12-16 madde 5).
- Günlük eşli farkların %90 GA'sı 7 günlük dairesel blok bootstrap ile (M = 1.000, sabit tohum); n < 14 ise GA verilmez.
- Hafta = ISO haftası (basit.hafta_no); haftalık getiri = haftanın son kaydı − önceki haftanın son kaydı (ilk hafta: ilk kayıt).
- DSR (Bailey & López de Prado 2014): SR günlük; deneme sayısı N = DENEMELER.md'deki son "Toplam sınama … → N";
  denemeler arası Sharpe varyansı yetenek yok varsayımıyla V = 1/T (temkinli ve veriden bağımsız).
- Dönem bölme: kapanmış işlemler çıkış zamanına göre sıralanır, açgözlü: ≥ 3 gün ve ≥ 30 işlem dolunca dönem kapanır.

Kullanım: python3 -m lab.basit.degerlendirme <canli dizini>   (ör. canli-veri dalının data/canli'si)
"""
import itertools
import json
import math
import os
import random
import re
import statistics
import sys
from statistics import NormalDist

from lab.basit.basit import (
    BTC,
    DEFTERLER,
    DILIM,
    GUN_MS,
    MALIYET_GIDIS_DONUS,
    UFUKLAR,
    en_buyuk_dusus,
    eslesik_fark,
    hafta_no,
    rastgele_populasyon,
    yol_getirisi,
    yuzdelik,
)
from lab.basit.duyarlilik import VNO, dilimler, oku_jsonl
from lab.paralel import GUN_DILIM

KARAR_GUNU = 28
BLOK, M_BOOT, M_POP = 7, 1000, 1000
TOHUM = 20261216                      # lab/run.py BASIT_TOHUM ile aynı
DONEM_GUN, DONEM_ISLEM = 3, 30
EULER = 0.5772156649015329
_N = NormalDist()


# ---------------- seriler ----------------
def seri(kayitlar, ad):
    """[(gun, deger)] karar kayıtlarından; defter o kayıtta yoksa (henüz canlı değil) atlanır."""
    return [(k["gun"], k["deger"][ad]) for k in kayitlar if ad in k.get("deger", {})]


def gunluk_farklar(kayitlar, ad):
    """{gun: getiri}: gun kaydından bir sonraki kayda defter getirisi (sermaye oranı). Kaçan günlü aralık yok."""
    sermaye = DEFTERLER[ad] * DILIM
    kac = {k["gun"]: k.get("kacan_gun", 0) for k in kayitlar}
    s = seri(kayitlar, ad)
    return {g0: (v1 - v0) / sermaye for (g0, v0), (g1, v1) in itertools.pairwise(s) if not kac.get(g1, 0)}


def haftalik(kayitlar, ad):
    """{hafta: getiri} (sermaye oranı); ilk hafta ilk kayıttan ölçülür."""
    sermaye = DEFTERLER[ad] * DILIM
    s = seri(kayitlar, ad)
    if not s:
        return {}
    son = {}
    for g, v in s:
        son[hafta_no(g)] = v
    out, onceki = {}, s[0][1]
    for h in sorted(son):
        out[h] = (son[h] - onceki) / sermaye
        onceki = son[h]
    return out


def eslesik(a, b, gunler=None):
    """İki {anahtar: getiri} sözlüğünün ortak anahtarlarında (isteğe bağlı alt küme) fark listesi."""
    ortak = sorted(set(a) & set(b) & (set(gunler) if gunler is not None else set(a)))
    return [a[k] - b[k] for k in ortak]


def blok_bootstrap_ga(x, blok=BLOK, M=M_BOOT, tohum=TOHUM, alfa=0.10):
    """Ortalamanın dairesel blok bootstrap GA'sı. Döner {n, ort, ga_alt, ga_ust}; n < 2 × blok ise GA yok."""
    n = len(x)
    if n < 2 * blok:
        return {"n": n, "ort": statistics.fmean(x) if x else None}
    b = blok
    rng = random.Random(f"{tohum}:blok")
    ort = []
    for _ in range(M):
        orn = []
        while len(orn) < n:
            i = rng.randrange(n)
            orn.extend(x[(i + j) % n] for j in range(b))
        ort.append(statistics.fmean(orn[:n]))
    ort.sort()
    return {"n": n, "ort": statistics.fmean(x), "ga_alt": ort[int(alfa / 2 * M)], "ga_ust": ort[int((1 - alfa / 2) * M) - 1]}


# ---------------- Deflated Sharpe ----------------
def deneme_sayisi(denemeler_yolu):
    """DENEMELER.md'deki "Toplam sınama a → b" ifadelerinden en büyük b; bulunamazsa None."""
    if not os.path.exists(denemeler_yolu):
        return None
    with open(denemeler_yolu) as f:
        m = re.findall(r"[Tt]oplam sınama[^\n]*?\d+\s*→\s*(\d+)", f.read())
    return max(map(int, m)) if m else None


def dsr(getiriler, N):
    """Deflated Sharpe olasılığı. getiriler: dönem getirileri (günlük). Döner {T, sr, sr0, dsr} ya da {T}."""
    T = len(getiriler)
    if T < 3 or not N or N < 1:
        return {"T": T}
    m, sd = statistics.fmean(getiriler), statistics.pstdev(getiriler)
    if sd <= 0:
        return {"T": T}
    sr = m / sd
    g3 = sum(((r - m) / sd) ** 3 for r in getiriler) / T
    g4 = sum(((r - m) / sd) ** 4 for r in getiriler) / T
    V = 1 / T
    sr0 = 0.0 if N == 1 else math.sqrt(V) * ((1 - EULER) * _N.inv_cdf(1 - 1 / N) + EULER * _N.inv_cdf(1 - 1 / (N * math.e)))
    payda = 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2
    if payda <= 0:
        return {"T": T, "sr": sr, "sr0": sr0}
    return {"T": T, "sr": sr, "sr0": sr0, "dsr": _N.cdf((sr - sr0) * math.sqrt(T - 1) / math.sqrt(payda))}


# ---------------- dönem, rejim, yoğunlaşma ----------------
def donemler(islemler, ad):
    """Örtüşmeyen dönemler: [{bas, son, n, pnl, tamam}]. Son (eksik) dönem tamam=False."""
    t = sorted((x for x in islemler if x["defter"] == ad and not x.get("kesinti_etkili")), key=lambda x: x["cikis_ts"])
    out, cur = [], None
    for x in t:
        if cur is None:
            cur = {"bas": x["giris_ts"], "son": x["cikis_ts"], "n": 0, "pnl": 0.0, "tamam": False}
        cur["son"] = x["cikis_ts"]
        cur["n"] += 1
        cur["pnl"] += x["pnl"]
        if cur["n"] >= DONEM_ISLEM and cur["son"] - cur["bas"] >= DONEM_GUN * GUN_MS:
            cur["tamam"] = True
            out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def btc_yonu(kapanis, bas_gun, son_gun):
    """Dönemde BTC 00:10 kapanışı değişimi; veri yoksa None."""
    a, b = kapanis.get(bas_gun, {}).get(BTC), kapanis.get(son_gun, {}).get(BTC)
    return b / a - 1 if a and b else None


def en_buyuk_pay(dilim_listesi, ad):
    """Toplam kâr > 0 ise en büyük tek parite kârının toplama oranı ve paritesi; değilse None."""
    p = {}
    for r in dilim_listesi:
        if r["defter"] == ad:
            p[r["sembol"]] = p.get(r["sembol"], 0.0) + r["pnl"]
    top = sum(p.values())
    if top <= 0 or not p:
        return None
    s = max(p, key=p.get)
    return p[s] / top, s.split(":")[-1]


# ---------------- rastgele popülasyon ----------------
def gunluk_kapanislar(kesit):
    """{gun: {sembol: close}} yalnız 00:10 UTC dilimlerinden (dilim % 6 == 0)."""
    out = {}
    for r in kesit:
        if r["dilim"] % GUN_DILIM == 0:
            out[r["dilim"] // GUN_DILIM] = {s: v["close"] for s, v in r["d"].items() if v.get("close")}
    return out


def populasyon_yuzdeligi(kayitlar, kapanis, ad="KT1", M=M_POP, tohum=TOHUM):
    """KT1'in kapanışlarla yeniden muhasebelenmiş getirisi ve M rastgele yol içindeki yüzdeliği.
    Kayıtların ilk günü kesitsizse ve kural o gün pozisyon aldıysa hesaplanmaz (neden döner)."""
    k = [x for x in kayitlar if ad in x]
    if not k:
        return {"neden": "kayıt yok"}
    bas = next((i for i, x in enumerate(k) if x["gun"] in kapanis), None)
    if bas is None:
        return {"neden": "00:10 kesiti yok"}
    if any(x[ad]["gir"] for x in k[:bas]):
        return {"neden": "ilk girişler kesitten önce"}
    k = k[bas:]
    if any(x["gun"] not in kapanis for x in k):
        return {"neden": "00:10 kesitinde boşluk"}
    kap = [kapanis[x["gun"]] for x in k]
    olay = [(x[ad]["gir"], [c[0] for c in x[ad]["cik"]]) for x in k]
    kendi = yol_getirisi(kap, olay, DEFTERLER[ad])
    pop = rastgele_populasyon(kap, [x[ad]["hedef_n"] for x in k], M=M, tohum=tohum, dilim_sayisi=DEFTERLER[ad])
    return {"gun": len(k), "getiri": kendi, "yuzdelik": yuzdelik(kendi, pop), "pop_medyan": statistics.median(pop),
            "pop_95": sorted(pop)[int(0.95 * M) - 1]}


# ---------------- rapor ----------------
def _y(x, ondalik=2):
    return "-" if x is None else f"%{100 * x:+.{ondalik}f}".replace(".", ",")


def _s(x, bicim=".3f"):
    return format(x, bicim).replace(".", ",")


def _ga(r):
    if r.get("ort") is None:
        return f"n = {r['n']} (yetersiz)"
    if r.get("ga_alt") is None:
        return f"n = {r['n']}, ort. {_y(r['ort'], 3)} (GA için yetersiz)"
    return f"n = {r['n']}, ort. {_y(r['ort'], 3)}, %90 GA [{_y(r['ga_alt'], 3)}; {_y(r['ga_ust'], 3)}]"


def _ort_ga(fark, gunluk=True):
    return _ga(blok_bootstrap_ga(fark) if gunluk else eslesik_fark(fark, [0.0] * len(fark)))


def rapor(dizin, denemeler_yolu=None):
    kayitlar = oku_jsonl(os.path.join(dizin, "basit_gunluk.jsonl"))
    kesit = oku_jsonl(os.path.join(dizin, "kesit.jsonl"))
    islemler = oku_jsonl(os.path.join(dizin, "basit_trades.jsonl"))
    durum = {}
    yol = os.path.join(dizin, "state.json")
    if os.path.exists(yol):
        with open(yol) as f:
            durum = json.load(f).get("basit") or {}
    kapanis = gunluk_kapanislar(kesit)
    N = deneme_sayisi(denemeler_yolu or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "DENEMELER.md"))
    gun = {ad: len(seri(kayitlar, ad)) for ad in DEFTERLER}
    ara = min(gun.values(), default=0) < KARAR_GUNU
    d = {ad: gunluk_farklar(kayitlar, ad) for ad in DEFTERLER}
    w = {ad: haftalik(kayitlar, ad) for ad in DEFTERLER}
    kapi = {x["gun"]: x["KT1"]["kapi"] for x in kayitlar if "KT1" in x}
    acik_g = [g for g, v in kapi.items() if v]
    kapali_g = [g for g, v in kapi.items() if not v]

    def dd(ad):
        return en_buyuk_dusus([v for _, v in seri(kayitlar, ad)])

    def dd_ref(ad):
        return en_buyuk_dusus([1 + x["getiri"][ad] for x in kayitlar if ad in x.get("getiri", {})])

    y = ["# V27–V36 önceden ilan edilmiş değerlendirme", "",
         (f"**{'ARA BAKIŞ — KARAR DEĞİL' if ara else 'KARAR GÜNÜ'}.** Karar kaydı: "
          + ", ".join(f"{VNO[a]} {gun[a]}" for a in DEFTERLER) + f" gün (karar eşiği {KARAR_GUNU}). "
          f"Kaçan karar günü: {sum(x.get('kacan_gun', 0) for x in kayitlar)}. Deneme sayısı N = {N}."), "",
         "Getiriler defter sermayesine oranla, maliyet (B2 dolum, %0,1/taraf) sonrası; açık pozisyonlar son temkinli fiyattan.", "",
         "## V27 KT1 / V28 KT1-R", "",
         f"- (1) KT1 − KT1-R haftalık: {_ort_ga(eslesik(w['KT1'], w['KT1-R']), gunluk=False)}",
         f"- (1) günlük (bilgi): {_ort_ga(eslesik(d['KT1'], d['KT1-R']))}",
         f"- (2) En büyük düşüş: KT1 {_y(dd('KT1'))}, ALTUT-SEPET {_y(dd_ref('ALTUT-SEPET'))} (ölçüt: KT1 ≤ yarısı)"]
    p = populasyon_yuzdeligi(kayitlar, kapanis)
    if "neden" in p:
        y.append(f"- (3) Rastgele popülasyon: hesaplanmadı ({p['neden']}).")
    else:
        y.append(f"- (3) Rastgele popülasyon (M = {M_POP}, {p['gun']} gün, 00:10 kapanışları): KT1 {_y(p['getiri'])}, "
                 f"yüzdelik {_s(p['yuzdelik'])} (ölçüt ≥ 0,95); popülasyon medyanı {_y(p['pop_medyan'])}, "
                 f"%95 noktası {_y(p['pop_95'])}.")
    y += ["", "## Kabul ölçütü (4) — tüm defterler", "",
          "| Varyant | Gün | Toplam | En büyük düşüş | DSR (SR / SR₀, günlük) | Tamam dönem (açık işlem) | Dönemler net, BTC | En büyük parite payı |",
          "|---|---|---|---|---|---|---|---|"]
    ds = dilimler(islemler, durum)
    for ad in DEFTERLER:
        s = seri(kayitlar, ad)
        top = (s[-1][1] / (DEFTERLER[ad] * DILIM) - 1) if s else None
        r = dsr([d[ad][g] for g in sorted(d[ad])], N)
        dsr_s = (f"{_s(r['dsr'])} ({_s(r['sr'], '+.3f')} / {_s(r['sr0'])})" if "dsr" in r
                 else f"- (T = {r['T']})")
        dn = donemler(islemler, ad)
        tamam = [x for x in dn if x["tamam"]]
        dn_s = "; ".join(f"{_s(x['pnl'], '+.2f')} USDT, BTC {_y(btc_yonu(kapanis, x['bas'] // GUN_MS, x['son'] // GUN_MS), 1)}"
                         for x in tamam) or "-"
        pay = en_buyuk_pay(ds, ad)
        pay_s = "-" if pay is None else f"%{100 * pay[0]:.0f} {pay[1]}"
        y.append(f"| {VNO[ad]} {ad} | {gun[ad]} | {_y(top)} | {_y(dd(ad))} | {dsr_s} | {len(tamam)} "
                 f"({sum(x['n'] for x in dn if not x['tamam'])}) | {dn_s} | {pay_s} |")
    y += ["", ("Ölçüt: ≥ 3 tamam dönemin hepsi pozitif (biri aday seçiminden sonra), DSR > 0,95, rastgele popülasyonda "
               "üst %5, bir yükselen ve bir düşen/yatay BTC döneminde zarar yok, tek parite payı ≤ %50."), "",
          "## V29 KT1b", "", (f"- KT1 − KT1b günlük: {_ort_ga(eslesik(d['KT1'], d['KT1b']))}; "
                              f"en büyük düşüş KT1b {_y(dd('KT1b'))}, ALTUT-BTCETH {_y(dd_ref('ALTUT-BTCETH'))}"), "",
          "## V30 KT5 ufuk merdiveni", "", "| Ufuk | n | |brüt| medyanı / %0,27 | Net ortalama |", "|---|---|---|---|"]
    kollar = [x for x in oku_jsonl(os.path.join(dizin, "basit_kt5.jsonl")) if not x.get("gec")]
    for u in UFUKLAR:
        k = [x for x in kollar if x["ufuk"] == u]
        if k:
            oran = statistics.median(abs(x["brut"]) for x in k) / MALIYET_GIDIS_DONUS
            y.append(f"| {u} | {len(k)} | {_s(oran, '.2f')} | {_y(statistics.fmean(x['net'] for x in k))} |")
        else:
            y.append(f"| {u} | 0 | - | - |")
    y += ["", "## V31 E1 / V32 E1-R", "", f"- E1 − E1-R haftalık: {_ort_ga(eslesik(w['E1'], w['E1-R']), gunluk=False)}",
          f"- günlük (bilgi): {_ort_ga(eslesik(d['E1'], d['E1-R']))}", "",
          "## V33 E2 / V34 E2-K", "", (f"- E2 − E2-K günlük: {_ort_ga(eslesik(d['E2'], d['E2-K']))}; "
                                       f"en büyük düşüş E2 {_y(dd('E2'))}, E2-K {_y(dd('E2-K'))}"), "",
          "## V35 KT1-A / V36 KT1-A-R", "",
          f"- (1) KT1 − KT1-A günlük (kapının değeri): tümü {_ort_ga(eslesik(d['KT1'], d['KT1-A']))}",
          f"  - kapı açık günler: {_ort_ga(eslesik(d['KT1'], d['KT1-A'], acik_g))}",
          f"  - kapı kapalı günler: {_ort_ga(eslesik(d['KT1'], d['KT1-A'], kapali_g))}",
          f"- (2) KT1-A − KT1-A-R haftalık: {_ort_ga(eslesik(w['KT1-A'], w['KT1-A-R']), gunluk=False)}",
          f"  - kapalı kapı günleri (günlük; düşen piyasada momentum): {_ort_ga(eslesik(d['KT1-A'], d['KT1-A-R'], kapali_g))}",
          (f"- (3) En büyük düşüş: KT1-A {_y(dd('KT1-A'))}, KT1-A-R {_y(dd('KT1-A-R'))} "
           f"(ALTUT-SEPET yalnız bilgi: {_y(dd_ref('ALTUT-SEPET'))})")]
    return "\n".join(y)


if __name__ == "__main__":
    print(rapor(sys.argv[1] if len(sys.argv) > 1 else os.path.join("data", "canli")))
