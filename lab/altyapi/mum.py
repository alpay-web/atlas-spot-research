"""TradingView 1 dk alanlarından mum kaydı, üst zaman dilimlerine toplama ve canlı gösterge defteri (saf stdlib).

Girdi: her görüntüde sembol başına ``open|1, high|1, low|1, close|1, volume|1`` (TV'nin o anki 1 dk mumu).
TV bu mumun başlangıç zamanını vermez; mum, görüntü saatinin UTC dakikasına konur. Akış ~15-30 sn gecikebildiği
için şu ayıklama kuralları uygulanır (wickline chart-view.js:2160-2215 deseninden uyarlanmıştır):

1. Bir önceki görüntüyle birebir aynı -> ``yinelenen``, yok sayılır (bilgi taşımaz).
2. Açılış, açık mumunkiyle aynı:
   - mum büyüyorsa (h >=, l <=, hacim >=) aynı mumun güncellemesidir; dakika bitmiş olsa bile ``tolerans_ms``
     içinde gelirse (``gecikme_ms``, varsayılan 30 sn) açık mum güncellenir (gecikmeli görüntü),
   - mum küçülmüşse ve saat hâlâ aynı dakikadaysa aynı mumun eski halidir -> ``bayat``;
     saat yeni dakikadaysa hacim sıfırlanmış yeni mumdur (düz fiyatta açılış aynı kalabilir).
3. Açılış son kapanan mumunkiyle aynı ve o mumun içinde kalıyorsa (h <=, l >=, hacim <=) kapanmış mumun
   bayat tekrarıdır -> ``bayat``.
4. Aksi halde yeni mum: başlangıç = max(görüntünün dakikası, açık mum + 1 dk). Saat dakikasından farklı bir
   başlangıca itildiyse ``belirsiz=True`` işaretlenir.
Açık mum, dakika bitiminden ``tolerans_ms`` (60 sn) sonra hâlâ yenisi gelmediyse zaman aşımıyla kapanır.

Üst zaman dilimleri (5/15/60/240 dk) UTC ızgarasında kapanan 1 dk mumlardan kurulur (wickline aggregateUtc);
``n`` alanı içerdiği 1 dk mum sayısıdır (eksik dakika varsa n < dk). Göstergeler açık mumla (repaint, TV ve
ATLAS include_open_candle gibi) güncellenir. Isınma geçmiş 1 dk mumlarla yapılabilir (GUNLUK 2026-12-12 09:00
KARARI: ısıtmak serbest, parametre ayarı yasak).
"""
import gzip
import json
import os
import time
from dataclasses import asdict, dataclass, replace

from lab.altyapi.gosterge import GostergeSeti

ALANLAR_1M = ["open|1", "high|1", "low|1", "close|1", "volume|1"]
DK_MS = 60_000


@dataclass
class Mum:
    t: int            # başlangıç (UTC ms)
    o: float
    h: float
    l: float
    c: float
    v: float
    n: int = 1        # 1 dk mumda: gözlem sayısı; üst zaman diliminde: içerdiği 1 dk mum sayısı
    belirsiz: bool = False

    # gosterge.hlc() için
    @property
    def high(self):
        return self.h

    @property
    def low(self):
        return self.l

    @property
    def close(self):
        return self.c


def _mum(d):
    return None if d is None else Mum(**d)


def gozlem_al(snap):
    """TV satırından (o, h, l, c, v); eksik veya tutarsızsa None."""
    try:
        o, h, low, c, v = (snap.get(k) for k in ALANLAR_1M)
    except AttributeError:
        return None
    if any(not isinstance(x, (int, float)) or isinstance(x, bool) for x in (o, h, low, c, v)):
        return None
    if h < low or not (low <= o <= h) or not (low <= c <= h) or v < 0 or low <= 0:
        return None
    return float(o), float(h), float(low), float(c), float(v)


class MumKurucu:
    """Tek sembolün 1 dk mumlarını TV görüntülerinden kurar."""

    def __init__(self, tolerans_ms=60_000, gecikme_ms=30_000):
        self.tol, self.gecikme = tolerans_ms, gecikme_ms
        self.acik = None
        self.kapanan = None
        self.son = None
        self.sayac = {"yinelenen": 0, "bayat": 0, "zaman_asimi": 0}

    def kapat_eski(self, ts):
        if self.acik and ts >= self.acik.t + DK_MS + self.tol:
            m, self.acik = self.acik, None
            self.kapanan = m
            self.sayac["zaman_asimi"] += 1
            return [m]
        return []

    def gozle(self, ts, o, h, low, c, v):
        """Bir görüntü işler; kapanan 1 dk mumları döndürür."""
        out = self.kapat_eski(ts)
        tup = (o, h, low, c, v)
        if tup == self.son:
            self.sayac["yinelenen"] += 1
            return out
        kova = ts // DK_MS * DK_MS
        cur = self.acik
        if cur and o == cur.o:
            buyuyor = h >= cur.h and low <= cur.l and v >= cur.v
            if buyuyor and ts < cur.t + DK_MS + self.gecikme:
                cur.h, cur.l, cur.c, cur.v, cur.n = h, low, c, v, cur.n + 1
                self.son = tup
                return out
            if kova <= cur.t:
                self.sayac["bayat"] += 1
                return out
        k = self.kapanan
        if k and o == k.o and h <= k.h and low >= k.l and v <= k.v and (cur is None or o != cur.o):
            self.sayac["bayat"] += 1
            return out
        bas = kova if cur is None else max(kova, cur.t + DK_MS)
        if cur:
            out.append(cur)
            self.kapanan = cur
        self.acik = Mum(bas, o, h, low, c, v, 1, bas != kova)
        self.son = tup
        return out

    def durum(self):
        return {"tol": self.tol, "gecikme": self.gecikme, "acik": self.acik and asdict(self.acik),
                "kapanan": self.kapanan and asdict(self.kapanan), "son": self.son, "sayac": self.sayac}

    def yukle(self, d):
        self.tol, self.gecikme = d["tol"], d.get("gecikme", 30_000)
        self.acik, self.kapanan = _mum(d["acik"]), _mum(d["kapanan"])
        self.son = tuple(d["son"]) if d["son"] else None
        self.sayac = dict(d["sayac"])


class Toplayici:
    """Kapanan 1 dk mumlardan ``dk`` dakikalık UTC ızgarası mumları."""

    def __init__(self, dk):
        self.dk = dk
        self.p = dk * DK_MS
        self.cur = None
        self.son_t = None

    def ekle(self, m):
        """Kapanan bir 1 dk mum ekler; kapanan üst zaman dilimi mumlarını döndürür. Eski/yinelenen dakika yok sayılır."""
        if self.son_t is not None and m.t <= self.son_t:
            return []
        self.son_t = m.t
        k = m.t // self.p * self.p
        out = []
        if self.cur and self.cur.t != k:
            out.append(self.cur)
            self.cur = None
        if self.cur is None:
            self.cur = Mum(k, m.o, m.h, m.l, m.c, m.v, 1, m.belirsiz)
        else:
            c = self.cur
            c.h, c.l, c.c, c.v, c.n = max(c.h, m.h), min(c.l, m.l), m.c, c.v + m.v, c.n + 1
            c.belirsiz = c.belirsiz or m.belirsiz
        return out

    def kismi(self, acik1m=None):
        """Şu anki (kapanmamış) üst zaman dilimi mumu; açık 1 dk mum verilirse onu da katar. Durumu değiştirmez."""
        if acik1m is None or (self.son_t is not None and acik1m.t <= self.son_t):
            return replace(self.cur) if self.cur else None
        k = acik1m.t // self.p * self.p
        if self.cur is None or self.cur.t != k:
            return Mum(k, acik1m.o, acik1m.h, acik1m.l, acik1m.c, acik1m.v, 1, acik1m.belirsiz)
        c = self.cur
        return Mum(c.t, c.o, max(c.h, acik1m.h), min(c.l, acik1m.l), acik1m.c, c.v + acik1m.v, c.n + 1,
                   c.belirsiz or acik1m.belirsiz)

    def durum(self):
        return {"dk": self.dk, "cur": self.cur and asdict(self.cur), "son_t": self.son_t}

    def yukle(self, d):
        self.__init__(d["dk"])
        self.cur, self.son_t = _mum(d["cur"]), d["son_t"]


class TfGosterge:
    """Bir zaman dilimi için GostergeSeti'ni kapanan ve açık (kısmi) mumlarla doğru sırada besler:
    yeni mum -> add, aynı mumun yeni hali -> update."""

    def __init__(self, aile):
        self.g = GostergeSeti(aile)
        self.acik_t = None

    def kapanan(self, m):
        if self.acik_t == m.t:
            self.g.guncelle(m)
        elif self.acik_t is None or m.t > self.acik_t:
            self.g.ekle(m)
        else:
            return          # m.t < acik_t: bu mum yeni kovaya geçilirken son haliyle zaten işlendi
        self.acik_t = None

    def acik(self, m):
        if m is None or (self.acik_t is not None and m.t < self.acik_t):
            return          # daha yeni bir kova zaten açıldı
        if self.acik_t == m.t:
            self.g.guncelle(m)
        else:
            self.g.ekle(m)
            self.acik_t = m.t

    def durum(self):
        return {"g": self.g.durum(), "acik_t": self.acik_t}

    def yukle(self, d):
        self.g.yukle(d["g"])
        self.acik_t = d["acik_t"]


class MumDefteri:
    """Tüm semboller: 1 dk kurucu + üst zaman dilimi toplayıcıları + iki aile gösterge.

    gozle(ts, snaps) -> [(sembol, tf_dk, Mum)] kapanan mumlar (tf_dk=1 dahil). alanlar(sym, aile) TV adlarıyla
    {"RSI|15": .., "EMA9|60": .., "BB.upper|15": .., "ADX|60": .., "close|60": ..} döndürür (açık mum dahil).
    """

    def __init__(self, tfs=(5, 15, 60, 240), aileler=("tv", "atlas"), tolerans_ms=60_000):
        self.tfs, self.aileler, self.tol = tuple(tfs), tuple(aileler), tolerans_ms
        self.k = {}      # sym -> MumKurucu
        self.t = {}      # sym -> {tf: Toplayici}
        self.g = {}      # sym -> {aile: {tf: TfGosterge}}

    def _sembol(self, sym):
        if sym not in self.k:
            self.k[sym] = MumKurucu(self.tol)
            self.t[sym] = {tf: Toplayici(tf) for tf in self.tfs}
            self.g[sym] = {a: {tf: TfGosterge(a) for tf in self.tfs} for a in self.aileler}

    def _kapanan_1m(self, sym, m):
        out = [(sym, 1, m)]
        for tf, top in self.t[sym].items():
            for b in top.ekle(m):
                out.append((sym, tf, b))
                for a in self.aileler:
                    self.g[sym][a][tf].kapanan(b)
        return out

    def _acik_guncelle(self, sym):
        a1 = self.k[sym].acik
        for tf in self.tfs:
            top = self.t[sym][tf]
            if top.cur and a1 and a1.t > top.son_t and a1.t // top.p * top.p != top.cur.t:
                # açık 1 dk yeni kovada: eski kova tamamlandı (henüz "kapanmadı"); önce son haliyle işlenir
                for a in self.aileler:
                    self.g[sym][a][tf].acik(replace(top.cur))
            m = self.acik(sym, tf)
            for a in self.aileler:
                self.g[sym][a][tf].acik(m)

    def gozle(self, ts, snaps):
        out = []
        for sym, s in snaps.items():
            self._sembol(sym)
            gz = gozlem_al(s)
            kap = self.k[sym].gozle(ts, *gz) if gz else self.k[sym].kapat_eski(ts)
            for m in kap:
                out += self._kapanan_1m(sym, m)
            self._acik_guncelle(sym)
        for sym in self.k.keys() - snaps.keys():
            for m in self.k[sym].kapat_eski(ts):
                out += self._kapanan_1m(sym, m)
                self._acik_guncelle(sym)
        return out

    def isit(self, sym, mumlar_1m):
        """Geçmiş (kapanmış) 1 dk mumlarla göstergeleri ısıtır. Yalnız durum başlatma; parametre seçimi yok."""
        self._sembol(sym)
        for m in mumlar_1m:
            self._kapanan_1m(sym, m)
        self._acik_guncelle(sym)

    def acik(self, sym, tf):
        if sym not in self.k:
            return None
        a1 = self.k[sym].acik
        if tf == 1:
            return replace(a1) if a1 else None
        return self.t[sym][tf].kismi(a1)

    def alanlar(self, sym, aile="tv"):
        out = {}
        if sym not in self.k:
            return out
        for tf in self.tfs:
            for k, v in self.g[sym][aile][tf].g.degerler().items():
                out[f"{k}|{tf}"] = v
            m = self.acik(sym, tf)
            for ad, deg in (("open", "o"), ("high", "h"), ("low", "l"), ("close", "c"), ("volume", "v")):
                out[f"{ad}|{tf}"] = getattr(m, deg) if m else None
        return out

    def durum(self):
        return {"tfs": self.tfs, "aileler": self.aileler, "tol": self.tol,
                "s": {sym: {"k": self.k[sym].durum(), "t": {str(tf): t.durum() for tf, t in self.t[sym].items()},
                            "g": {a: {str(tf): x.durum() for tf, x in d.items()} for a, d in self.g[sym].items()}}
                      for sym in self.k}}

    def yukle(self, d):
        if tuple(d["tfs"]) != self.tfs or tuple(d["aileler"]) != self.aileler:
            raise ValueError("defter yapılandırması uyuşmuyor")
        for sym, sd in d["s"].items():
            self._sembol(sym)
            self.k[sym].yukle(sd["k"])
            for tf in self.tfs:
                self.t[sym][tf].yukle(sd["t"][str(tf)])
                for a in self.aileler:
                    self.g[sym][a][tf].yukle(sd["g"][a][str(tf)])


# ---------------- saatlik gzip ----------------
def yaz_saatlik(dizin, kayitlar, onek="mum1m"):
    """[(sembol, Mum)] kayıtlarını mumun başlangıç saatine (UTC) göre ``{onek}_YYYYMMDD_HH.jsonl.gz`` dosyalarına ekler."""
    gruplar = {}
    for sym, m in kayitlar:
        ad = time.strftime(f"{onek}_%Y%m%d_%H.jsonl.gz", time.gmtime(m.t / 1000))
        gruplar.setdefault(ad, []).append({"s": sym, **asdict(m)})
    if gruplar:
        os.makedirs(dizin, exist_ok=True)
    for ad, satirlar in gruplar.items():
        with gzip.open(os.path.join(dizin, ad), "at") as f:
            for r in satirlar:
                f.write(json.dumps(r, separators=(",", ":")) + "\n")


def oku_saatlik(yol):
    out = []
    with gzip.open(yol, "rt") as f:
        for satir in f:
            d = json.loads(satir)
            sym = d.pop("s")
            out.append((sym, Mum(**d)))
    return out
