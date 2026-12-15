"""B3 kağıt broker: B2 + görüntüler arası dokunuş (gerçek emir yok).

TradingView görüntüleri ~10 sn aralıklı ve fiyat basamaklı atlıyor (XLM: zirve %+1,28 görüldü, başabaş eşiği
%+0,25 atlandı, %0,00'dan çıktı). B3, iki görüntü arasında dakikanın ``high|1``/``low|1`` değerinin bir
stop/hedef seviyesine değip değmediğine bakar (wickline backtest/paper kuralından uyarlama, öneri 4):

- Aralığın uç değerleri: ``open|1`` değiştiyse ya da high|1 düştü / low|1 yükseldiyse yeni dakika mumu
  başlamıştır, mumun tüm high/low'u aralığa aittir. Aynı mumdaysa yalnız YENİ uç (high|1 arttıysa high,
  low|1 azaldıysa low) aralığa aittir; mumun girişten önceki uçları dokunuş sayılmaz.
- Stop: aralık dibi <= stop -> dokunuş; dolum min(stop, dip) (temkinli taraf, seviyenin kendisi değil).
- Hedef: aralık tepesi >= hedef -> dokunuş; dolum min(hedef, bid, close) (seviyeden iyi olamaz).
- İkisi birden değdiyse önce stop (temkinli).
- Dokunuş, bekleyen SATIŞ emrinin önüne geçer (aralıkta gerçekleşmiştir); o emir silinir.
- Seviyeler ``seviye_fn(pozisyon, ts) -> (stop | None, hedef | None)`` ile verilir ve pozisyonun BU görüntüden
  önceki durumuyla hesaplanır. Dokunuş kontrolünden sonra pozisyonun zirve/dip (p.high/p.low) değerine aralığın
  yeni uçları da katılır (B1/B2 yalnız bid'i izler; B3 iz süren stopları dakika içi zirveden hesaplar).
- Komisyon her yönde %0,1 (broker.FEE). Kotasyon demeti: (bid, ask, close, high|1, low|1, open|1); son üç alan
  yoksa B3 aynen B2 gibi davranır. Alış dolumları B2 ile aynıdır.

Bilinen sınır: aynı mum içinde, önceki uçlar aşılmadan seviyeye dönüp gelen dokunuşlar görülemez; görüntü
arasında mum değişirse eski mumun son saniyeleri kaybolur. Kural 4: B1/B2 ve V01-V24 değişmez; B3 yeni varyant demektir.
"""
from collections.abc import Callable
from dataclasses import dataclass, field

from lab.broker import FEE, BookB2


def _uc_alanlar(q):
    if q is None or len(q) < 6 or q[3] is None or q[4] is None:
        return None
    return q[3], q[4], q[5]


@dataclass
class BookB3(BookB2):
    seviye_fn: Callable | None = None
    son_mum: dict = field(default_factory=dict)   # sym -> (open|1, high|1, low|1) son görüntüde
    UC_GUNCELLE = True

    def _aralik(self, sym, q):
        """(aralık tepesi | None, aralık dibi | None); taban yoksa (None, None)."""
        cur, prev = _uc_alanlar(q), self.son_mum.get(sym)
        if cur is None or prev is None:
            return None, None
        h1, l1, o1 = cur
        po, ph, pl = prev
        if o1 != po or h1 < ph or l1 > pl:
            return h1, l1
        return (h1 if h1 > ph else None), (l1 if l1 < pl else None)

    def _kapat(self, p, ts, fiyat, neden, seviye):
        proceeds = p.qty * fiyat * (1 - FEE)
        t = {"variant": self.name, "symbol": p.symbol, "entry_ts": p.entry_ts, "exit_ts": ts,
             "entry_price": p.entry_price, "exit_price": fiyat, "cost": p.cost, "proceeds": proceeds,
             "pnl": proceeds - p.cost, "pnl_bp": (proceeds / p.cost - 1) * 1e4,
             "mfe_bp": (p.high / p.entry_price - 1) * 1e4, "mae_bp": (p.low / p.entry_price - 1) * 1e4,
             "hold_s": (ts - p.entry_ts) / 1000, "entry_reason": p.reason, "exit_reason": neden,
             "entry_slip_bp": (p.entry_price / p.signal_price - 1) * 1e4 if p.signal_price else None,
             "exit_slip_bp": (seviye / fiyat - 1) * 1e4 if fiyat else None, "dokunus": True, "seviye": seviye}
        del self.positions[p.symbol]
        self.pending = [o for o in self.pending if not (o.symbol == p.symbol and o.side == "SELL")]
        self.closed.append(t)
        self.last_exit_ts[p.symbol] = ts
        return t

    def on_snapshot(self, ts, quotes):
        done, araliklar = [], {}
        for sym, p in list(self.positions.items()):
            q = quotes.get(sym)
            hi, lo = self._aralik(sym, q)
            araliklar[sym] = (hi, lo)
            if self.seviye_fn is None or (hi is None and lo is None):
                continue
            stop, hedef = self.seviye_fn(p, ts)
            if stop is not None and lo is not None and lo <= stop:
                self._uc_kat(p, hi, lo)
                done.append(self._kapat(p, ts, min(stop, lo), "dokunus_stop", stop))
            elif hedef is not None and hi is not None and hi >= hedef:
                son = [x for x in (q[0], q[2] if len(q) > 2 else None) if x]
                self._uc_kat(p, hi, lo)
                done.append(self._kapat(p, ts, min([hedef] + son), "dokunus_hedef", hedef))
        done += super().on_snapshot(ts, quotes)
        for sym, p in self.positions.items():
            if sym in araliklar:
                self._uc_kat(p, *araliklar[sym])
            cur = _uc_alanlar(quotes.get(sym))
            if cur is not None:
                self.son_mum[sym] = (cur[2], cur[0], cur[1])
        for sym in list(self.son_mum):
            if sym not in self.positions:
                del self.son_mum[sym]
        return done

    def _uc_kat(self, p, hi, lo):
        if not self.UC_GUNCELLE:
            return
        if hi is not None:
            p.high = max(p.high, hi)
        if lo is not None:
            p.low = min(p.low, lo)

    def state(self):
        st = super().state()
        st["son_mum"] = self.son_mum
        return st

    def load(self, st):
        super().load(st)
        self.son_mum = {k: tuple(v) for k, v in st.get("son_mum", {}).items()}
