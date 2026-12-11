"""Kağıt broker: canlı akıştan ileriye doğru, gerçek emir yok.

Dolum kuralı: karar t anındaki anlık görüntüde verilir; emir BİR SONRAKİ anlık görüntünün
ask (alış) / bid (satış) fiyatından dolar. Görülen fiyattan işlem yapılamayacağını ve gecikmeyi
temkinli biçimde hesaba katar. Komisyon her yönde %0,1 (BNB indirimi yok).
Varsayım: 50 USDT'lik emir en iyi seviyeye sığar (TradingView derinlik vermez) — kayıtlarda not edilir.
"""
from dataclasses import dataclass, field, asdict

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

    def order(self, sym, side, ts, price, reason):
        if side == "SELL" and (sym not in self.positions or any(p.symbol == sym for p in self.pending)):
            return False
        if side == "BUY" and not self.can_enter(sym, ts):
            return False
        self.pending.append(Pending(sym, side, ts, price, reason))
        return True

    def on_snapshot(self, ts, quotes):
        """quotes: {symbol: (bid, ask)} from the newest snapshot. Fills pending orders, updates MAE/MFE.
        Returns list of closed trade dicts."""
        done = []
        still = []
        for o in self.pending:
            q = quotes.get(o.symbol)
            if not q or not q[0] or not q[1] or o.signal_ts >= ts:
                still.append(o)
                continue
            bid, ask = q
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
