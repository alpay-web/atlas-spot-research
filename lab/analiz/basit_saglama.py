"""Basit aile karar sağlaması (PLAN K17) — canlı program, önceden ilan edilmiş kuralı mı uyguluyor?

Kullanım: python3 -m lab.analiz.basit_saglama <canli dizini>   (ör. canli-veri dalındaki data/canli)

Her `basit_gunluk.jsonl` kaydı, AYNI döngü anında (aynı ts) alınan `kesit.jsonl` görüntüsüyle yeniden hesaplanır.
Kural DENEMELER 2026-12-16 18:45 (V27–V34) ve 2026-12-30 06:35 (V35/V36) metninden BAĞIMSIZ olarak yazıldı
(lab/basit/basit.py'nin kt1_karar'ı çağrılmaz). Rastgele eşler (KT1-R, E1-R, KT1-A-R) tanımı gereği yalnız aynı
üreticiyle (tohum 20261216, f"{tohum}:{gün}:{ad}-R") yeniden oynatılabilir; orada basit.eslesik_rastgele kullanılır ve
sınanan şey belirlenimcilik ile gün gün durum sürekliliğidir.

Kontroller (getiriye bakılmaz; kazanan/kaybeden, fark, GA hesaplanmaz):
1. Zaman: gün = ts // gün, gecikme = ts − (gün 00:10), kaçan gün = ardışık kayıt farkı − 1.
2. Kaynak: kaydın ts'iyle aynı kesit var mı; kesitte evren kaç parite.
3. Kural (KT1, KT1-A, E1, KT1b): aday sayısı, kapı, çıkışlar (felaket / trend_bitti), girişler, hedef pozisyon sayısı.
4. Rastgele eşler: r_gir / r_cik yeniden oynatma; hedef_n ile karar sonrası pozisyon sayısı.
5. Süreklilik: ertesi kayıttaki pozisyonlar = bugünkü − çıkan + giren (dolum kaybı / kesinti iptali yakalanır).
6. E2 ağırlıkları: min(1, %3 / (ATR / close)); E2-K = o güne kadarki E2 ağırlıklarının ortalaması.
7. Değerleme: lot kümesi state.json'dakiyle aynı olan günlerde değer = nakit + Σ adet × min(bid, close).

Kesit AYRI bir TradingView isteğidir (aynı döngü turunda, birkaç saniye sonra); Perf.1M canlı fiyatı içerdiği için sınırdaki
pariteler iki istekte farklı sıralanabilir. Bu yüzden her farklılık üç sınıftan birine girer: "uyumlu", "sınırda" (fark,
sınır değerine SINIR_PP yüzde puanından yakın paritelerle açıklanıyor) ya da "UYUŞMAZLIK" (açıklanamıyor → hata adayı).
SINIR_PP, DEGER_PAY, AGIRLIK_PAY ve FELAKET_PAY veri kalitesi toleranslarıdır (strateji parametresi değil); veri görülmeden, iki istek
arasındaki saniyelik fiyat oynaması ölçeğinden yazıldı.
"""
import json
import os
import random
import sys

from lab.basit import basit as b

SINIR_PP = 0.5                 # Perf.1M yüzde puanı: sınırdaki sıralama farkı toleransı
DEGER_PAY = 0.003              # değerleme farkı / sermaye
AGIRLIK_PAY = 0.01             # E2 ağırlık göreli farkı
FELAKET_PAY = 0.02             # giriş fiyatı kesitten yaklaşık alındığında felaket eşiği (-%20) çevresindeki belirsizlik
GUN_MS = 86_400_000
TOHUM = 20261216               # lab/run.py BASIT_TOHUM (DENEMELER 2026-12-16)
KURALLAR = {"KT1": {"ters": False, "kapi": True}, "KT1-A": {"ters": False, "kapi": False},
            "E1": {"ters": True, "kapi": False}}
K, H, MIN_GUN, FELAKET = 5, 10, 7, -0.20        # DENEMELER 2026-12-16 18:45 V27
E2_HEDEF = 0.03
BTC, ETH = "BINANCE:BTCUSDT", "BINANCE:ETHUSDT"


def _oku_jsonl(yol):
    if not os.path.exists(yol):
        return []
    with open(yol) as f:
        return [json.loads(x) for x in f if x.strip()]


def _sayi(s, k):
    v = (s or {}).get(k)
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _gecerli(s):
    return all((_sayi(s, k) or 0) > 0 for k in ("bid", "ask", "close"))


def _satis(s):
    return min(_sayi(s, "bid"), _sayi(s, "close"))


class Sonuc:
    def __init__(self):
        self.satirlar = {"uyumlu": 0, "sınırda": [], "UYUŞMAZLIK": [], "doğrulanamadı": []}

    def ekle(self, sinif, metin=None):
        if sinif == "uyumlu":
            self.satirlar["uyumlu"] += 1
        else:
            self.satirlar[sinif].append(metin)


# ---------------- ilandan bağımsız kural ----------------
def aday_listesi(kesit, evren, ters):
    """30 g getirisi (Perf.1M) > 0 olanlar büyükten küçüğe (ters: < 0, en kötüden); bid/ask/close geçerli olmalı."""
    r = {s: _sayi(kesit.get(s), "Perf.1M") for s in evren if _gecerli(kesit.get(s))}
    r = {s: v for s, v in r.items() if v is not None}
    if ters:
        return sorted((s for s in r if r[s] < 0), key=lambda s: (r[s], s)), r
    return sorted((s for s in r if r[s] > 0), key=lambda s: (-r[s], s)), r


def beklenen_karar(kesit, evren, tutulan, gun, ters, kapili):
    """tutulan: {sembol: (giris_gun | None, getiri | None)}. Döner beklenen kal, cik [(s, neden)], gir, kapi, aday, r."""
    aday, r = aday_listesi(kesit, evren, ters)
    sira = {s: i for i, s in enumerate(aday)}
    kapi = (r.get(BTC) or 0) > 0 if kapili else True
    kal, cik, belirsiz = [], [], []
    for s, (gg, getiri) in sorted(tutulan.items()):
        if getiri is not None and getiri <= FELAKET:
            cik.append((s, "felaket"))
        elif gg is None:
            belirsiz.append(s)
            kal.append(s)
        elif gun - gg < MIN_GUN or s not in r or sira.get(s, H) < H:
            kal.append(s)
        else:
            cik.append((s, "trend_bitti"))
    cikan = {s for s, _ in cik}
    gir = []
    if kapi:
        for s in aday[:K]:
            if len(kal) + len(gir) >= K:
                break
            if s not in tutulan and s not in cikan:
                gir.append(s)
    return {"kal": kal, "cik": cik, "gir": gir, "kapi": kapi, "aday": aday, "r": r, "belirsiz": belirsiz}


def _sinirda(fark_semboller, r, sinir):
    """Farklı çıkan sembollerin hepsi sınır değerine SINIR_PP'den yakınsa True."""
    return sinir is not None and all(s in r and abs(r[s] - sinir) <= SINIR_PP for s in fark_semboller)


# ---------------- denetçi ----------------
class Saglama:
    def __init__(self, gunluk, kesitler, durum, tohum=TOHUM, islemler=None):
        self.gunluk = sorted(gunluk, key=lambda x: x["ts"])
        self.kesit = {k["ts"]: k["d"] for k in kesitler if isinstance(k.get("d"), dict)}
        self.gun_kesit = {kayit["gun"]: self.kesit.get(kayit["ts"]) for kayit in self.gunluk}
        self.durum = (durum or {}).get("basit") or {}
        self.tohum = tohum
        self.sonuc = Sonuc()
        self.giris_gunu = {}            # (defter, sembol) -> giriş günü (gir kaydından)
        self.islem_fiyat = {(t["defter"], t["sembol"], t["giris_ts"] // GUN_MS): t["giris_fiyat"]
                            for t in (islemler or []) if "giris_fiyat" in t}

    def _lot(self, defter, s):
        return ((self.durum.get("defter") or {}).get(defter) or {}).get("lotlar", {}).get(s)

    def _giris_fiyati(self, defter, s, gg):
        """Giriş fiyatı: basit_trades.jsonl → state.json açık lotu → giriş günü kesitinden yaklaşık max(ask, close).
        Döner (fiyat | None, yaklaşık_mı)."""
        if gg is None:
            return None, False
        if (defter, s, gg) in self.islem_fiyat:
            return self.islem_fiyat[(defter, s, gg)], False
        lot = self._lot(defter, s)
        if lot and lot.get("giris_gun") == gg:
            return lot["giris_fiyat"], False
        k = (self.gun_kesit.get(gg) or {}).get(s)
        if _gecerli(k):
            return max(_sayi(k, "ask"), _sayi(k, "close")), True
        return None, False

    def _tutulan(self, defter, semboller, kesit, log_cik, yer):
        """{sembol: (giriş günü, getiri)}. Getiri bilinmiyorsa ya da yaklaşık ve felaket eşiğine FELAKET_PAY'den
        yakınsa o paritenin felaket kararı kayıttan alınır (doğrulanamadı / sınırda olarak yazılır); geri kalan her
        karar (sıra, giriş, rastgele oynatma) bağımsız kontrol edilir."""
        felaket_log = {s for s, why in log_cik if why == "felaket"}
        out = {}
        for s in semboller:
            gg = self.giris_gunu.get((defter, s))
            lot = self._lot(defter, s)
            if gg is None and lot:
                gg = lot.get("giris_gun")
            px0, yaklasik = self._giris_fiyati(defter, s, gg)
            getiri = _satis(kesit[s]) / px0 - 1 if px0 and _gecerli(kesit.get(s)) else None
            if getiri is None:
                if s in felaket_log:
                    self.sonuc.ekle("doğrulanamadı", f"{yer}: {_kisa(s)} felaket çıkışı (giriş fiyatı yok)")
                    getiri = -1.0
            elif yaklasik and abs(getiri - FELAKET) <= FELAKET_PAY:
                benim = getiri <= FELAKET
                if benim != (s in felaket_log):
                    self.sonuc.ekle("sınırda", f"{yer}: {_kisa(s)} felaket eşiğinde (yaklaşık getiri "
                                               f"%{_yp(100 * getiri)}; kayıt {'felaket' if s in felaket_log else 'kal'})")
                getiri = -1.0 if s in felaket_log else 0.0
            out[s] = (gg, getiri)
        return out

    def calistir(self):
        onceki = None
        for kayit in self.gunluk:
            self._zaman(kayit, onceki)
            kesit = self.kesit.get(kayit["ts"])
            g = kayit["gun"]
            if kesit is None:
                self.sonuc.ekle("doğrulanamadı", f"gün {_tarih(g)}: aynı ts'li kesit yok (karar sağlanamadı)")
            else:
                evren = sorted(kesit)
                for ad, k in KURALLAR.items():
                    if ad in kayit:
                        self._kural(kayit, ad, kesit, evren, k["ters"], k["kapi"])
                        self._rastgele(kayit, ad, kesit, evren)
                if "KT1b" in kayit:
                    self._kural(kayit, "KT1b", kesit, [BTC, ETH], False, True)
                self._e2(kayit, kesit)
            if onceki:
                self._sureklilik(onceki, kayit)
            self._girisleri_isle(kayit)
            onceki = kayit
        self._degerleme()
        return self.sonuc

    # 1. zaman
    def _zaman(self, kayit, onceki):
        g, ts = kayit["gun"], kayit["ts"]
        hata = []
        if ts // GUN_MS != g:
            hata.append(f"gün {g} ≠ ts günü {ts // GUN_MS}")
        gec = round((ts - (g * GUN_MS + 10 * 60_000)) / 60_000, 1)
        if abs(gec - kayit.get("gecikme_dk", gec)) > 0.11:
            hata.append(f"gecikme {kayit.get('gecikme_dk')} dk ≠ {gec} dk")
        if onceki and kayit.get("kacan_gun") != g - onceki["gun"] - 1:
            hata.append(f"kaçan gün {kayit.get('kacan_gun')} ≠ {g - onceki['gun'] - 1}")
        if hata:
            self.sonuc.ekle("UYUŞMAZLIK", f"gün {_tarih(g)} zaman: " + "; ".join(hata))
        else:
            self.sonuc.ekle("uyumlu")

    # 3. kural
    def _kural(self, kayit, ad, kesit, evren, ters, kapili):
        g, log = kayit["gun"], kayit[ad]
        yer = f"gün {_tarih(g)} {ad}"
        tut = self._tutulan(ad, kayit["pozisyon"].get(ad, []), kesit, log["cik"], yer)
        e = beklenen_karar(kesit, evren, tut, g, ters, kapili)
        r = e["r"]
        for s in e["belirsiz"]:
            self.sonuc.ekle("doğrulanamadı", f"{yer}: {s.split(':')[-1]} giriş günü bilinmiyor")
        # kapı
        if e["kapi"] != log["kapi"]:
            btc = r.get(BTC)
            sinif = "sınırda" if btc is not None and abs(btc) <= SINIR_PP else "UYUŞMAZLIK"
            self.sonuc.ekle(sinif, f"{yer}: kapı kayıtta {log['kapi']}, kesitte {e['kapi']} (BTC 30 g %{_yp(btc)})")
        else:
            self.sonuc.ekle("uyumlu")
        # aday sayısı (KT1b kaydında yok)
        if "aday_sayisi" in log:
            n, fark = len(e["aday"]), log["aday_sayisi"] - len(e["aday"])
            if fark == 0:
                self.sonuc.ekle("uyumlu")
            else:
                yakin = sum(1 for v in r.values() if abs(v) <= SINIR_PP)
                sinif = "sınırda" if abs(fark) <= yakin else "UYUŞMAZLIK"
                self.sonuc.ekle(sinif, f"{yer}: aday sayısı kayıtta {log['aday_sayisi']}, kesitte {n} "
                                       f"(±{_yp(SINIR_PP)[1:]} yüzde puan bandında {yakin} parite)")
        # çıkışlar
        lc = {(s, why) for s, why in log["cik"]}
        ec = set(e["cik"])
        if lc == ec:
            self.sonuc.ekle("uyumlu")
        else:
            self.sonuc.ekle("UYUŞMAZLIK", f"{yer}: çıkış kayıtta {_liste(lc)}, beklenen {_liste(ec)}")
        # girişler
        lg, eg = set(log["gir"]), set(e["gir"])
        if lg == eg:
            self.sonuc.ekle("uyumlu")
        else:
            sinir = r.get(e["aday"][K - 1]) if len(e["aday"]) >= K else (0.0 if e["aday"] else None)
            sinif = "sınırda" if _sinirda(lg ^ eg, r, sinir) else "UYUŞMAZLIK"
            self.sonuc.ekle(sinif, f"{yer}: giriş kayıtta {_liste(lg)}, beklenen {_liste(eg)}")
        if "hedef_n" in log and lg == eg:          # giriş farkı zaten yukarıda sınıflandı
            n = len(e["kal"]) + len(e["gir"])
            self.sonuc.ekle("uyumlu" if n == log["hedef_n"] else "UYUŞMAZLIK",
                            f"{yer}: hedef pozisyon kayıtta {log['hedef_n']}, beklenen {n}")

    # 4. rastgele eş
    def _rastgele(self, kayit, ad, kesit, evren):
        g, log = kayit["gun"], kayit[ad]
        rad = ad + "-R"
        if rad not in kayit["pozisyon"] or "r_gir" not in log:
            return
        yer = f"gün {_tarih(g)} {rad}"
        tut = self._tutulan(rad, kayit["pozisyon"][rad], kesit, log["r_cik"], yer)
        havuz = [s for s in evren if _gecerli(kesit.get(s)) and _sayi(kesit[s], "Perf.1M") is not None]
        rng = random.Random(f"{self.tohum}:{g}:{rad}")
        tut_b = {s: (gg if gg is not None else -10**9, getiri) for s, (gg, getiri) in tut.items()}
        _kal, cik, gir = b.eslesik_rastgele(log["hedef_n"], tut_b, g, havuz, rng)
        lc, ec = {tuple(x) for x in log["r_cik"]}, {tuple(x) for x in cik}
        if sorted(log["r_gir"]) == sorted(gir) and lc == ec:
            self.sonuc.ekle("uyumlu")
        else:
            sinif = "sınırda" if len(havuz) != len([s for s in evren if s in kesit]) else "UYUŞMAZLIK"
            self.sonuc.ekle(sinif, f"{yer}: yeniden oynatma farklı — giriş kayıtta {_liste(log['r_gir'])}, "
                                   f"oynatma {_liste(gir)}; çıkış kayıtta {_liste(lc)}, oynatma {_liste(ec)}")

    # 5. süreklilik
    def _sureklilik(self, onceki, kayit):
        for ad, poz in onceki["pozisyon"].items():
            if ad in ("E2", "E2-K") or ad not in kayit["pozisyon"]:
                continue
            ana = ad.removesuffix("-R")
            log = onceki.get(ana)
            if not log:
                continue
            cik, gir = (log.get("r_cik", []), log.get("r_gir", [])) if ad.endswith("-R") else (log["cik"], log["gir"])
            bek = (set(poz) - {s for s, _ in cik}) | set(gir)
            gercek = set(kayit["pozisyon"][ad])
            if bek == gercek:
                self.sonuc.ekle("uyumlu")
            else:
                self.sonuc.ekle("UYUŞMAZLIK", f"gün {_tarih(kayit['gun'])} {ad}: pozisyon {_liste(gercek)}, "
                                              f"önceki karardan beklenen {_liste(bek)} (dolum kaybı / kesinti?)")

    def _girisleri_isle(self, kayit):
        for ad in list(KURALLAR) + ["KT1b"]:
            log = kayit.get(ad)
            if not log:
                continue
            for s in log["gir"]:
                self.giris_gunu[(ad, s)] = kayit["gun"]
            for s in log.get("r_gir", []):
                self.giris_gunu[(ad + "-R", s)] = kayit["gun"]

    # 6. E2
    def _e2(self, kayit, kesit):
        if "E2" not in kayit:
            return
        g = kayit["gun"]
        gecmis = self.__dict__.setdefault("_e2_gecmis", {BTC: [], ETH: []})
        for s in (BTC, ETH):
            k = kesit.get(s)
            atr, c = _sayi(k, "ATR"), _sayi(k, "close")
            w = min(1.0, E2_HEDEF / (atr / c)) if atr and c else None
            if w is not None:
                gecmis[s].append(w)
            ort = sum(gecmis[s]) / len(gecmis[s]) if gecmis[s] else None
            for ad, bek in (("E2", w), ("E2-K", ort)):
                v = (kayit.get(ad) or {}).get(s)
                if v is None or bek is None:
                    self.sonuc.ekle("doğrulanamadı", f"gün {_tarih(g)} {ad} {s.split(':')[-1]}: ağırlık yok")
                elif abs(v / bek - 1) <= AGIRLIK_PAY:
                    self.sonuc.ekle("uyumlu")
                else:
                    self.sonuc.ekle("UYUŞMAZLIK", f"gün {_tarih(g)} {ad} {s.split(':')[-1]}: ağırlık kayıtta {v:.4f}, "
                                                  f"kesitten {bek:.4f}")

    # 7. değerleme
    def _degerleme(self):
        defterler = self.durum.get("defter") or {}
        for ad, d in defterler.items():
            lot = d.get("lotlar", {})
            if d.get("bekleyen"):
                continue
            son_giris = max((x["giris_ts"] for x in lot.values()), default=0)
            if ad in ("E2", "E2-K"):           # haftalık dengeleme lot adedini giriş zamanını değiştirmeden değiştirir
                son_giris = max([son_giris] + [(k["gun"] + 1) * GUN_MS - 1 for k in self.gunluk if "E2" in k])
            for kayit in self.gunluk:
                kesit = self.kesit.get(kayit["ts"])
                if (kesit is None or ad not in kayit.get("deger", {}) or kayit["ts"] <= son_giris
                        or set(kayit["pozisyon"].get(ad, [])) != set(lot)):
                    continue
                if not all(_gecerli(kesit.get(s)) for s in lot):
                    continue
                v = d["nakit"] + sum(x["qty"] * _satis(kesit[s]) for s, x in lot.items())
                sermaye = b.DEFTERLER[ad] * b.DILIM
                fark = kayit["deger"][ad] - v
                if abs(fark) <= DEGER_PAY * sermaye:
                    self.sonuc.ekle("uyumlu")
                else:
                    self.sonuc.ekle("UYUŞMAZLIK", f"gün {_tarih(kayit['gun'])} {ad}: değer kayıtta "
                                                  f"{kayit['deger'][ad]:.2f} USDT, kesitten {v:.2f} USDT "
                                                  f"(fark {fark:+.2f} USDT, %{100 * fark / sermaye:+.2f})")


def _tarih(g):
    import datetime as dt
    return (dt.date(1970, 1, 1) + dt.timedelta(days=g)).isoformat()


def _yp(v):
    return "—" if v is None else f"{v:+.2f}".replace(".", ",")


def _kisa(e):
    if isinstance(e, (tuple, list)):
        return f"{str(e[0]).split(':')[-1]}:{e[1]}"
    return str(e).split(":")[-1]


def _liste(x):
    return "[" + ", ".join(sorted(_kisa(e) for e in x)) + "]"


def rapor(dizin):
    gunluk = _oku_jsonl(os.path.join(dizin, "basit_gunluk.jsonl"))
    kesit = _oku_jsonl(os.path.join(dizin, "kesit.jsonl"))
    yol = os.path.join(dizin, "state.json")
    durum = None
    if os.path.exists(yol):
        with open(yol) as f:
            durum = json.load(f)
    islemler = _oku_jsonl(os.path.join(dizin, "basit_trades.jsonl"))
    if not gunluk:
        return "# Basit aile karar sağlaması\n\nbasit_gunluk.jsonl yok ya da boş.\n", 0
    s = Saglama(gunluk, kesit, durum, islemler=islemler).calistir().satirlar
    n_uy = len(s["UYUŞMAZLIK"])
    out = ["# Basit aile karar sağlaması (PLAN K17)", "",
           (f"Kaynak: {dizin} — {len(gunluk)} karar günü ({_tarih(gunluk[0]['gun'])} → {_tarih(gunluk[-1]['gun'])}), "
            f"{len(kesit)} kesit. Getiriye bakılmaz."), "",
           (f"**Sonuç:** {s['uyumlu']} kontrol uyumlu, {len(s['sınırda'])} sınırda (iki ayrı istek arası fark, "
            f"±{_yp(SINIR_PP)[1:]} yüzde puan), {len(s['doğrulanamadı'])} doğrulanamadı, **{n_uy} UYUŞMAZLIK**."), ""]
    if not os.path.exists(os.path.join(dizin, "basit_trades.jsonl")):
        out += [("Not: basit_trades.jsonl bu dizinde yok — henüz kapanan basit işlem yok (dolum fiyatları ve felaket çıkışı giriş fiyatları yalnız "
                 "state.json'daki açık lotlardan, kapanmışlarınki giriş günü kesitinden yaklaşık alınır)."), ""]
    for sinif in ("UYUŞMAZLIK", "sınırda", "doğrulanamadı"):
        if s[sinif]:
            out.append(f"## {sinif} ({len(s[sinif])})")
            out += [f"- {x}" for x in s[sinif]]
            out.append("")
    return "\n".join(out), n_uy


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.splitlines()[2])
        return 2
    metin, _ = rapor(argv[0])
    print(metin)
    return 0


if __name__ == "__main__":
    sys.exit(main())
