"""Kağıt broker: canlı akıştan ileriye doğru, gerçek emir yok.

Dolum kuralı: karar t anındaki anlık görüntüde verilir; emir BİR SONRAKİ anlık görüntünün
ask (alış) / bid (satış) fiyatından dolar. Görülen fiyattan işlem yapılamayacağını ve gecikmeyi
temkinli biçimde hesaba katar. Komisyon her yönde %0,1 (BNB indirimi yok).
Varsayım: 50 USDT'lik emir en iyi seviyeye sığar (TradingView derinlik vermez) — kayıtlarda not edilir.
"""
from dataclasses import dataclass, field, asdict
from typing import Optional

FEE = 0.001


@dataclass
class Position:
    symbol: str
    entry_ts: int
    entry_price: float     # ask at fill
    qty: float             # coins after buy fee
    cost: float            # USDT spent
    signal_ts: int
    signal_price: float    # price seen when deciding
    high: float            # highest bid since entry
    low: float             # lowest bid since entry
    reason: str = ""


@dataclass
class Pending:
    symbol: str
    side: str
    signal_ts: int
    signal_price: float
    reason: str
    seen_bid: Optional[float] = None
    seen_ask: Optional[float] = None


@dataclass
class Book:
    """One variant's paper account."""
    name: str
    quote: float = 50.0
    max_open: int = 3
    cooldown_s: int = 900
    positions: dict = field(default_factory=dict)
    pending: list = field(default_factory=list)
    last_exit_ts: dict = field(default_factory=dict)
    closed: list = field(default_factory=list)

    def can_enter(self, sym, ts):
        if sym in self.positions or any(p.symbol == sym for p in self.pending):
            return False
        busy = len(self.positions) + sum(1 for p in self.pending if p.side == "BUY")
        if busy >= self.max_open:
            return False
        return ts - self.last_exit_ts.get(sym, -10**15) >= self.cooldown_s * 1000

    def order(self, sym, side, ts, price, reason, seen=(None, None)):
        if side == "SELL" and (sym not in self.positions or any(p.symbol == sym for p in self.pending)):
            return False
        if side == "BUY" and not self.can_enter(sym, ts):
            return False
        self.pending.append(Pending(sym, side, ts, price, reason, seen[0], seen[1]))
        return True

    def on_snapshot(self, ts, quotes):
        """quotes: {symbol: (bid, ask)} from the newest snapshot. Fills pending orders, updates MAE/MFE.
        Returns list of closed trade dicts."""
        done = []
        still = []
        for o in self.pending:
            q = quotes.get(o.symbol)
            px = self._fill_prices(o, q, ts) if q and q[0] and q[1] and o.signal_ts < ts else None
            if px is None:
                still.append(o)
                continue
            bid, ask = px
            if o.side == "BUY":
                qty = self.quote / ask * (1 - FEE)
                self.positions[o.symbol] = Position(o.symbol, ts, ask, qty, self.quote, o.signal_ts,
                                                    o.signal_price, bid, bid, o.reason)
            else:
                p = self.positions.pop(o.symbol)
                proceeds = p.qty * bid * (1 - FEE)
                t = dict(variant=self.name, symbol=p.symbol, entry_ts=p.entry_ts, exit_ts=ts,
                         entry_price=p.entry_price, exit_price=bid, cost=p.cost, proceeds=proceeds,
                         pnl=proceeds - p.cost, pnl_bp=(proceeds / p.cost - 1) * 1e4,
                         mfe_bp=(p.high / p.entry_price - 1) * 1e4, mae_bp=(p.low / p.entry_price - 1) * 1e4,
                         hold_s=(ts - p.entry_ts) / 1000, entry_reason=p.reason, exit_reason=o.reason,
                         entry_slip_bp=(p.entry_price / p.signal_price - 1) * 1e4 if p.signal_price else None,
                         exit_slip_bp=(o.signal_price / bid - 1) * 1e4 if bid else None)
                self.closed.append(t)
                self.last_exit_ts[o.symbol] = ts
                done.append(t)
        self.pending = still
        for sym, p in self.positions.items():
            q = quotes.get(sym)
            if q and q[0]:
                p.high = max(p.high, q[0])
                p.low = min(p.low, q[0])
        return done

    def _fill_prices(self, o, q, ts):
        """B1: bir sonraki görüntünün bid/ask'ı."""
        return q[0], q[1]

    def cancel_buys(self):
        """Veri kesintisinden sonra: eski sinyalle bekleyen alışlar iptal; satışlar ilk yeni fiyattan dolar."""
        n = sum(1 for p in self.pending if p.side == "BUY")
        self.pending = [p for p in self.pending if p.side != "BUY"]
        return n

    def state(self):
        return {"name": self.name, "positions": {k: asdict(v) for k, v in self.positions.items()},
                "pending": [asdict(p) for p in self.pending], "last_exit_ts": self.last_exit_ts}

    def load(self, st):
        self.positions = {k: Position(**v) for k, v in st.get("positions", {}).items()}
        self.pending = [Pending(**p) for p in st.get("pending", [])]
        self.last_exit_ts = st.get("last_exit_ts", {})


class BookB2(Book):
    """B2 (2026-12-11): TradingView bid/ask ~2 dk bayat kalabiliyor. Karar anındaki kotasyon değişmeden
    dolum yok (en fazla 180 sn beklenir); alış max(ask, close), satış min(bid, close) — temkinli taraf."""
    MAX_WAIT_MS = 180_000

    def _fill_prices(self, o, q, ts):
        bid, ask = q[0], q[1]
        close = q[2] if len(q) > 2 and q[2] else None
        refreshed = (bid, ask) != (o.seen_bid, o.seen_ask)
        if not refreshed and ts - o.signal_ts < self.MAX_WAIT_MS:
            return None
        if close:
            return min(bid, close), max(ask, close)
        return bid, ask
