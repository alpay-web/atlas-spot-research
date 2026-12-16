"""B2i kağıt broker (H4, 2026-12-15): B2 ile aynı, tek fark: karar anındaki kotasyon 180 sn içinde yenilenmezse
emir bayat fiyattan DOLMAZ, İPTAL edilir (B2 bu durumda bayat fiyattan doldurur). Gerçek emir yok.

Kaynak: docs/arastirma/firsat_analizi_2026-12-12.md H4 ("B2'nin bayat ask'tan dolumu sonuçları sistematik
kötüleştiriyor"). 180 sn B2'nin mevcut değeridir; yeni parametre yok. Adlandırma: fırsat raporu bu modele "B3"
diyor; laboratuvarda B3 adı dokunuş broker'ına (broker_b3.py) verildiği için burada B2i denir.

İptal edilen SATIŞ: pozisyon açık kalır; çıkış kuralı sonraki görüntüde koşul sürüyorsa yeniden emir verir.
İptal sayısı `iptal` sayacında tutulur (durumda saklanır).
"""
from dataclasses import dataclass

from lab.broker import BookB2


@dataclass
class BookB2Iptal(BookB2):
    iptal: int = 0

    def on_snapshot(self, ts, quotes):
        kalan = []
        for o in self.pending:
            q = quotes.get(o.symbol)
            bayat = (q is not None and q[0] and q[1] and o.signal_ts < ts
                     and (q[0], q[1]) == (o.seen_bid, o.seen_ask) and ts - o.signal_ts >= self.MAX_WAIT_MS)
            if bayat:
                self.iptal += 1
            else:
                kalan.append(o)
        self.pending = kalan
        return super().on_snapshot(ts, quotes)

    def state(self):
        st = super().state()
        st["iptal"] = self.iptal
        return st

    def load(self, st):
        super().load(st)
        self.iptal = st.get("iptal", 0)
