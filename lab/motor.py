"""Laboratuvar çekirdeği (G/Ç yok): bir TradingView görüntüsünü işler. run.py ağ ve dosyaları, replay.py kuru
çalıştırmayı yönetir. Gerçek emir yok.

Sıra (her görüntü):
1. Boşluk (> 60 sn): bütün defterlerde bekleyen alışlar iptal (eski run.py ile aynı).
2. V01-V24: eski run.py döngüsünün AYNISI, aynı `rng` ile (lab/test_regresyon.py bunu eski döngünün kopyasıyla
   karşılaştırır). Yalnız eklenenler: ctx["symbol"], varyant başına istisna yakalama, X2 için sinyal toplama
   (davranışa dokunmaz).
3. Ortak bileşenler: İ4 tazelik, fiyat adımı belleği, piyasa genişliği, Sadık ATLAS bar deposu, X1/X6 canlı
   etiketleyicileri, 1 dk mum defteri. Bir bileşen hata verirse ona bağlı varyantlar devre dışı kalır.
4. V25-V53 (lab/yeni_varyantlar.py). Yeni R0'lar varyant başına ayrı rastgele üretici kullanır.
Bir varyantın istisnası yakalanır, `hatalar` listesine yazılır ve o varyant devre dışı bırakılır (durumda saklanır;
yeniden açmak için state.json'daki "devre_disi" kaydı silinir).
"""
import random
import time
import traceback
from collections import deque
from types import SimpleNamespace

from lab.aileler.ogrenen import ACIStop, MetaFiltre, ThompsonHedge
from lab.aileler.sadik_atlas import HACIM_ALANI, Ayarlar, BarDeposu, SadikAtlas
from lab.altyapi.broker_b2i import BookB2Iptal
from lab.altyapi.broker_b3 import BookB3
from lab.altyapi.mum import MumDefteri
from lab.broker import Book, BookB2
from lab.strategies import BROKER, ENTRIES, EXITS, VARIANTS, f1_veto
from lab.yeni_varyantlar import (
    R0_OLASILIK,
    SEVIYE,
    TASLAK,
    YENI,
    YENI_ENTRIES,
    YENI_EXITS,
    AdimBellegi,
    Tazelik,
    f1_adim_duyarli,
)

GAP_MS = 60_000
BTC = "BINANCE:BTCUSDT"
GOLGE_ALANLAR = ("RSI|15", "RSI|60", "ADX|60", "BB.upper|15", "EMA9|15")
GOLGE_ARALIK_MS = 15 * 60_000
DURUM_SURUMU = 2


def _bosluktan_etkilendi(t, bosluklar):
    return any(t["entry_ts"] < b and t["exit_ts"] > a for a, b in bosluklar)


class Laboratuvar:
    def __init__(self, tohum, yeni=None, mum=True, taslak=False):
        """yeni: açık yeni varyantlar (varsayılan YENI = V25, V26). taslak=True: kayıtsız TASLAK varyantlar da
        (yalnız test/geliştirme; canlıda açmadan önce DENEMELER.md'ye kayıt şart)."""
        self.rng = random.Random(tohum)                  # V01-V24: eski run.py ile aynı kullanım
        self.yeni = dict(YENI if yeni is None else yeni)
        if taslak:
            self.yeni.update(TASLAK)
        self.books = {n: (BookB2(n) if BROKER(n) == "B2" else Book(n)) for n in VARIANTS}
        for n, sp in self.yeni.items():
            self.books[n] = self._defter_kur(sp)
        self.rng_yeni = {n: random.Random(f"{tohum}:{n}") for n, sp in self.yeni.items() if sp.giris == "R0"}
        self.depo = BarDeposu()
        self.sadik = {n: SadikAtlas(sp.fren, Ayarlar(**sp.sadik), depo=self.depo)
                      for n, sp in self.yeni.items() if sp.cikis == "SADIK"}
        self.mf = MetaFiltre()
        self.aci = ACIStop()
        self.th = ThompsonHedge(list(VARIANTS), rng=random.Random(f"{tohum}:X2"))
        self.tazelik = Tazelik()
        self.adim = AdimBellegi()
        self.defter = MumDefteri() if mum else None
        self.son_golge = 0
        self.devre_disi = {}
        self.bilesen_hata = set()
        self.last_ts = None
        self.bosluklar = []
        self.sureler = deque(maxlen=360)               # son ~1 saatin işlem süreleri (ms)

    # ------------------------------------------------------------------ kurulum
    def _defter_kur(self, sp):
        if sp.dolum == "B3":
            return BookB3(sp.ad, max_open=sp.max_open, seviye_fn=SEVIYE[sp.cikis])
        if sp.dolum == "B2I":
            return BookB2Iptal(sp.ad, max_open=sp.max_open)
        if sp.dolum == "B2":
            return BookB2(sp.ad, max_open=sp.max_open)
        return Book(sp.ad, max_open=sp.max_open)

    def _bagimlilar(self, bilesen):
        y = self.yeni
        if bilesen == "sadik":
            return [n for n, sp in y.items() if sp.cikis == "SADIK"]
        if bilesen == "x1":
            return [n for n, sp in y.items() if sp.giris == "X1"]
        if bilesen == "x6":
            return [n for n, sp in y.items() if sp.cikis == "ACI"]
        if bilesen == "x2":
            return [n for n, sp in y.items() if sp.giris == "X2"]
        if bilesen == "tazelik":
            return [n for n, sp in y.items() if sp.tazelik]
        if bilesen == "adim":
            return [n for n, sp in y.items() if sp.veto == "F1A"]
        return []

    def _hata(self, ad, ts, exc, out, bilesen=False):
        out["hatalar"].append({"ts": ts, "variant" if not bilesen else "bilesen": ad,
                               "err": f"{type(exc).__name__}: {exc}"[:300], "tb": traceback.format_exc()[-1500:]})
        if bilesen:
            self.bilesen_hata.add(ad)
            for n in self._bagimlilar(ad):
                self.devre_disi.setdefault(n, {"ts": ts, "neden": f"bilesen:{ad}"})
        else:
            self.devre_disi[ad] = {"ts": ts, "neden": f"{type(exc).__name__}: {exc}"[:200]}

    def _bilesen(self, ad, ts, out, fn):
        if ad in self.bilesen_hata:
            return None
        try:
            return fn()
        except Exception as e:  # noqa: BLE001 - bir bileşenin hatası lab'ı düşürmemeli
            self._hata(ad, ts, e, out, bilesen=True)
            return None

    # ------------------------------------------------------------------ ana adım
    def adim_isle(self, ts, snaps, utc_hour):
        """Bir görüntüyü işler. Döner: {"kapanan", "sinyaller", "hatalar", "bosluk", "ek": {dosya: [satır]},
        "mum1m": [(sym, Mum)], "sure_ms"}."""
        p0 = time.perf_counter()
        out = {"kapanan": [], "sinyaller": [], "hatalar": [], "bosluk": None, "ek": {}, "mum1m": []}
        if self.last_ts and ts - self.last_ts > GAP_MS:
            n = sum(b.cancel_buys() for b in self.books.values())
            out["bosluk"] = {"from": self.last_ts, "to": ts, "cancelled_buys": n}
            self.bosluklar.append((self.last_ts, ts))
        self.last_ts = ts
        quotes = {s: (v.get("bid"), v.get("ask"), v.get("close")) for s, v in snaps.items()}
        ctx = {"ts": ts, "utc_hour": utc_hour, "btc": snaps.get(BTC), "rng": self.rng}
        kol_sinyal = self._eski_varyantlar(ts, snaps, quotes, ctx, out)
        x2_acik = any(sp.giris == "X2" for sp in self.yeni.values())
        for t in out["kapanan"] if x2_acik else ():
            if t["variant"] in VARIANTS and not _bosluktan_etkilendi(t, self.bosluklar):
                self._bilesen("x2", ts, out, lambda t=t: self.th.islem_guncelle(t))
        if self.yeni:
            self._yeni_varyantlar(ts, snaps, utc_hour, kol_sinyal, out)
        out["sure_ms"] = (time.perf_counter() - p0) * 1000
        self.sureler.append(out["sure_ms"])
        return out

    def _eski_varyantlar(self, ts, snaps, quotes, ctx, out):
        """Eski run.py döngüsü (V01-V24), aynen."""
        kol_sinyal = []
        signals = out["sinyaller"]
        for name, (g, e, veto) in VARIANTS.items():
            if name in self.devre_disi:
                continue
            b = self.books[name]
            try:
                out["kapanan"] += b.on_snapshot(ts, quotes)
                for sym, p in list(b.positions.items()):
                    s = snaps.get(sym)
                    if s and s.get("bid"):
                        ctx["symbol"] = sym
                        why = EXITS[e](p, s, ctx)
                        if why:
                            b.order(sym, "SELL", ts, s["bid"], why, seen=(s["bid"], s["ask"]))
                for sym, s in snaps.items():
                    ctx["symbol"] = sym
                    if not s.get("ask") or not ENTRIES[g](s, ctx):
                        continue
                    v = f1_veto(s, ctx) if veto else None
                    if v is None:
                        kol_sinyal.append((name, sym))
                    placed = False if v else b.order(sym, "BUY", ts, s["ask"], g, seen=(s["bid"], s["ask"]))
                    if placed or v:
                        signals.append({"ts": ts, "variant": name, "symbol": sym, "ask": s["ask"], "bid": s["bid"],
                                        "veto": v, "placed": placed})
            except Exception as exc:  # noqa: BLE001 - tek varyantın hatası lab'ı düşürmemeli
                self._hata(name, ts, exc, out)
        return kol_sinyal

    # ------------------------------------------------------------------ yeni varyantlar
    def _ortak(self, ts, snaps, ctx, out):
        self._bilesen("tazelik", ts, out, lambda: self.tazelik.guncelle(ts, snaps))
        self._bilesen("adim", ts, out, lambda: self.adim.guncelle(snaps))
        if self.sadik:
            def _depo():
                for sym, s in snaps.items():
                    self.depo.guncelle(sym, ts, s.get("close"), {tf: s.get(f) for tf, f in HACIM_ALANI.items()})
            self._bilesen("sadik", ts, out, _depo)
        if any(sp.giris == "X1" for sp in self.yeni.values()):
            r = self._bilesen("x1", ts, out, lambda: self.mf.tur(ts, snaps, ctx))
            if r:
                out["ek"]["x1_ogrenilen.jsonl"] = [
                    {"ts": x["ts"], "symbol": x["symbol"], "y": x["y"], "r": x["r"], "neden": x["neden"],
                     "p": x["meta"]["p"], "p_taban": x["meta"]["p_taban"]} for x in r["ogrenilen"]]
                out["ek"]["x1_golge.jsonl"] = [{k: v for k, v in x.items() if k != "x"} for x in r["golge"]]
        if any(sp.cikis == "ACI" for sp in self.yeni.values()):
            r = self._bilesen("x6", ts, out, lambda: self.aci.tur(ts, snaps, ctx))
            if r:
                out["ek"]["x6_ornek.jsonl"] = [{"ts": x["ts"], "symbol": x["symbol"], "mae": x["mae"], "mfe": x["mfe"],
                                                "sigma": x["meta"]["sigma"], "dilim": x["meta"]["dilim"]} for x in r]
        if self.defter is not None:
            def _mum():
                kap = self.defter.gozle(ts, snaps)
                out["mum1m"] = [(s, m) for s, tf, m in kap if tf == 1]
                if ts - self.son_golge >= GOLGE_ARALIK_MS:
                    self.son_golge = ts
                    out["ek"]["golge.jsonl"] = self._golge(ts, snaps)
            self._bilesen("mum", ts, out, _mum)

    def _golge(self, ts, snaps):
        """Gösterge motoru ile TV alanlarının karşılaştırması (karar vermez; motorun sağlaması)."""
        rows = []
        for sym, s in snaps.items():
            a = self.defter.alanlar(sym, "tv")
            d = {k: [s.get(k), a.get(k)] for k in GOLGE_ALANLAR if a.get(k) is not None and s.get(k) is not None}
            if d:
                rows.append({"ts": ts, "symbol": sym, "tv_motor": d})
        return rows

    def _yeni_varyantlar(self, ts, snaps, utc_hour, kol_sinyal, out):
        ch = [s.get("change|5") for s in snaps.values() if s.get("change|5") is not None]
        ctx = {"ts": ts, "utc_hour": utc_hour, "btc": snaps.get(BTC),
               "genislik_5": (sum(1 for x in ch if x > 0) / len(ch)) if ch else None}
        self._ortak(ts, snaps, ctx, out)
        q3 = {s: (v.get("bid"), v.get("ask"), v.get("close")) for s, v in snaps.items()}
        q6 = {s: (v.get("bid"), v.get("ask"), v.get("close"), v.get("high|1"), v.get("low|1"), v.get("open|1"))
              for s, v in snaps.items()}
        for name, sp in self.yeni.items():
            if name in self.devre_disi:
                continue
            try:
                self._yeni_adim(name, sp, ts, snaps, q6 if sp.dolum == "B3" else q3, ctx, kol_sinyal, out)
            except Exception as exc:  # noqa: BLE001 - tek varyantın hatası lab'ı düşürmemeli
                self._hata(name, ts, exc, out)

    def _cikis_fn(self, name, sp):
        if sp.cikis == "SADIK":
            return self.sadik[name].exit
        if sp.cikis == "ACI":
            return self.aci.exit
        if sp.cikis == "KOL":
            return lambda p, s, c: EXITS[VARIANTS[p.reason][1]](p, s, c)
        return YENI_EXITS.get(sp.cikis) or EXITS[sp.cikis]

    def _yeni_adim(self, name, sp, ts, snaps, quotes, ctx, kol_sinyal, out):
        b = self.books[name]
        c = dict(ctx, varyant=name)
        kap = b.on_snapshot(ts, quotes)
        out["kapanan"] += kap
        for t in kap:
            if sp.cikis == "SADIK":
                self.sadik[name].on_exit(t["symbol"], t["exit_ts"], t["exit_price"], t["pnl"],
                                         reason=t["exit_reason"], cost=t["cost"])
            elif sp.cikis == "ACI":
                self.aci.kapanis(SimpleNamespace(symbol=t["symbol"], entry_ts=t["entry_ts"],
                                                 entry_price=t["entry_price"]), c)
        cikis = self._cikis_fn(name, sp)
        for sym, p in list(b.positions.items()):
            s = snaps.get(sym)
            if s and s.get("bid"):
                c["symbol"] = sym
                why = cikis(p, s, c)
                if why:
                    b.order(sym, "SELL", ts, s["bid"], why, seen=(s["bid"], s["ask"]))
        if sp.giris in ("X2", "X2K"):
            self._meta_giris(name, sp, b, ts, snaps, kol_sinyal, out)
            return
        sadik = self.sadik.get(name) if sp.giris == "SADIK" else None
        rng = self.rng_yeni.get(name)
        giris = YENI_ENTRIES.get(sp.giris) or ENTRIES.get(sp.giris)
        for sym, s in snaps.items():
            c["symbol"] = sym
            ek = {}
            if sadik is not None:
                ok = sadik.entry(sym, s, c)                       # her sembol için çağrılmalı (SADIK_ATLAS.md §1)
                if ok:
                    lr = sadik.last_reason(sym) or {}
                    ek = {"kapi": lr.get("kapi"), "skor": lr.get("skor")}
            elif not s.get("ask"):
                continue
            elif rng is not None:
                ok = rng.random() < R0_OLASILIK
                if ok and sp.giris_isinma:
                    ok = self.sadik[name].isindi(sym)
            elif sp.giris == "X1":
                ok = ENTRIES["G1"](s, c)
            else:
                ok = giris(s, c)
            if not ok or not s.get("ask"):
                continue
            if sp.veto == "F1":
                v = f1_veto(s, c)
            elif sp.veto == "F1A":
                v = f1_adim_duyarli(s, c, self.adim.d.get(sym))
            else:
                v = None
            i4 = self.tazelik.veto(sym, ts)
            if sp.tazelik and v is None:
                v = i4
            if sp.giris == "X1" and v is None:
                k = self.mf.karar(sym, s, c)
                ek = {"p": round(k["p"], 4), "dal": k["dal"]}
                if not k["kabul"]:
                    v = "x1_" + k["dal"]
            neden = ek.get("kapi") or sp.giris
            placed = False if v else b.order(sym, "BUY", ts, s["ask"], neden, seen=(s["bid"], s["ask"]))
            if placed or v:
                out["sinyaller"].append({"ts": ts, "variant": name, "symbol": sym, "ask": s["ask"], "bid": s["bid"],
                                         "veto": v, "placed": placed, "i4": i4, **ek})

    def _meta_giris(self, name, sp, b, ts, snaps, kol_sinyal, out):
        """X2 / X2K: V01-V24'ten (kendi vetosu temiz) gelen sinyaller, kol sırasıyla. Emir nedeni = kol adı."""
        for kol, sym in kol_sinyal:
            s = snaps[sym]
            if not b.can_enter(sym, ts):
                continue
            i4 = self.tazelik.veto(sym, ts) if sp.tazelik else None
            if i4:
                continue
            if sp.giris == "X2" and not self.th.karar(kol):
                continue
            placed = b.order(sym, "BUY", ts, s["ask"], kol, seen=(s["bid"], s["ask"]))
            out["sinyaller"].append({"ts": ts, "variant": name, "symbol": sym, "ask": s["ask"], "bid": s["bid"],
                                     "veto": None, "placed": placed, "kol": kol})

    # ------------------------------------------------------------------ ısınma
    def isit_sadik(self, kayitlar):
        """Sadık ATLAS bar deposunu laboratuvarın kendi geçmiş görüntüleriyle ısıtır (GUNLUK 2026-12-12 09:00/09:20
        KARARI). Yalnız bar kurar; hiçbir karar verilmez, hiçbir parametre seçilmez. kayitlar: [(ts, snaps)]."""
        n = 0
        for ts, snaps in kayitlar:
            for sym, s in snaps.items():
                self.depo.guncelle(sym, ts, s.get("close"), {tf: s.get(f) for tf, f in HACIM_ALANI.items()})
            n += 1
        return n

    # ------------------------------------------------------------------ durum
    def durum(self):
        """Küçük durum (her 30 sn): defterler + öğrenen olmayan küçük bellekler + X2 + Sadık strateji durumu."""
        return {"surum": DURUM_SURUMU, "books": {n: b.state() for n, b in self.books.items()},
                "devre_disi": self.devre_disi, "bilesen_hata": sorted(self.bilesen_hata),
                "kucuk": {"tazelik": self.tazelik.state(), "adim": self.adim.state(), "x2": self.th.state(),
                          "sadik": {n: st.state() for n, st in self.sadik.items()}, "son_golge": self.son_golge}}

    def agir_durum(self):
        """Büyük durum (seyrek): Sadık bar deposu, X1, X6, mum defteri."""
        return {"surum": DURUM_SURUMU, "sadik_depo": self.depo.state(), "x1": self.mf.state(), "x6": self.aci.state(),
                "mum": self.defter.durum() if self.defter is not None else None}

    def yukle(self, st, agir=None):
        """Eski (sürüm 1: yalnız ts/tickers/books) ve yeni durumu yükler. Açık pozisyonlar korunur."""
        for name, b in self.books.items():
            if name in st.get("books", {}):
                b.load(st["books"][name])
        self.last_ts = st.get("ts")
        self.devre_disi = dict(st.get("devre_disi", {}))
        k = st.get("kucuk", {})
        if "tazelik" in k:
            self.tazelik.load(k["tazelik"])
        if "adim" in k:
            self.adim.load(k["adim"])
        if "x2" in k:
            self.th.load(k["x2"])
        for n, s in k.get("sadik", {}).items():
            if n in self.sadik:
                self.sadik[n].load(s)
        self.son_golge = k.get("son_golge", 0)
        if agir:
            if agir.get("sadik_depo"):
                self.depo.load(agir["sadik_depo"])
            if agir.get("x1"):
                self.mf.load(agir["x1"])
            if agir.get("x6"):
                self.aci.load(agir["x6"])
            if agir.get("mum") and self.defter is not None:
                self.defter.yukle(agir["mum"])

    def sure_ozeti(self):
        xs = sorted(self.sureler)
        if not xs:
            return {}
        return {"son_ms": round(self.sureler[-1], 1), "medyan_ms": round(xs[len(xs) // 2], 1),
                "p95_ms": round(xs[min(len(xs) - 1, int(len(xs) * 0.95))], 1), "max_ms": round(xs[-1], 1),
                "n": len(xs)}
