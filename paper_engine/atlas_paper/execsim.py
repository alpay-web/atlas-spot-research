"""Realistic fills for virtual orders, from a live order book and trade stream.

Market orders walk the visible book levels. Limit orders sit in a simulated queue:
they fill only after the volume that was ahead of them has traded (or been cancelled).
All amounts are Decimal so exchange step/tick rounding is exact.
"""
from dataclasses import dataclass, field
from decimal import Decimal as D, ROUND_DOWN
from typing import List, Optional, Tuple

Level = Tuple[D, D]  # (price, qty)


@dataclass
class Book:
    ts_ms: int
    bids: List[Level]  # best (highest) first
    asks: List[Level]  # best (lowest) first

    @property
    def mid(self) -> D:
        return (self.bids[0][0] + self.asks[0][0]) / 2


@dataclass(frozen=True)
class Filters:
    step_size: D
    min_qty: D
    tick_size: D
    min_notional: D


@dataclass
class Fill:
    side: str
    filled_qty: D = D(0)
    avg_price: D = D(0)
    quote: D = D(0)          # quote value traded, before fees
    fee: D = D(0)            # in base asset for buys, quote asset for sells
    levels_used: int = 0
    fully_filled: bool = False
    slippage_bps: float = 0.0
    rejected: Optional[str] = None
    book_ts_ms: int = 0

    @property
    def net_qty(self) -> D:   # coins received after a buy
        return self.filled_qty - self.fee

    @property
    def net_quote(self) -> D:  # quote received after a sell
        return self.quote - self.fee


def round_step(qty: D, step: D) -> D:
    return (qty / step).to_integral_value(rounding=ROUND_DOWN) * step


def _slippage_bps(side: str, avg: D, mid: D) -> float:
    diff = (avg - mid) if side == "BUY" else (mid - avg)
    return float(diff / mid * 10000)


def simulate_market_buy(book: Book, quote_amount: D, fees: D, filters: Filters) -> Fill:
    """Market BUY with quoteOrderQty: spend up to quote_amount walking the asks."""
    fill = Fill(side="BUY", book_ts_ms=book.ts_ms)
    if quote_amount < filters.min_notional:
        fill.rejected = "MIN_NOTIONAL"
        return fill
    remaining = quote_amount
    qty = D(0)
    for price, level_qty in book.asks:
        if remaining <= 0:
            break
        take = min(level_qty, remaining / price)
        qty += take
        remaining -= take * price
        fill.levels_used += 1
    qty = round_step(qty, filters.step_size)
    fill.fully_filled = remaining <= book.asks[0][0] * filters.step_size
    if qty < filters.min_qty:
        fill.rejected = "MIN_QTY"
        return fill
    fill.quote = _cost_of(book.asks, qty)
    fill.filled_qty = qty
    fill.avg_price = fill.quote / qty
    fill.fee = qty * fees
    fill.slippage_bps = _slippage_bps("BUY", fill.avg_price, book.mid)
    return fill


def simulate_market_sell(book: Book, base_qty: D, fees: D, filters: Filters) -> Fill:
    fill = Fill(side="SELL", book_ts_ms=book.ts_ms)
    qty = round_step(base_qty, filters.step_size)
    if qty < filters.min_qty:
        fill.rejected = "MIN_QTY"
        return fill
    available = sum(q for _, q in book.bids)
    take = min(qty, available)
    if take * book.bids[0][0] < filters.min_notional:
        fill.rejected = "MIN_NOTIONAL"
        return fill
    fill.quote = _cost_of(book.bids, take)
    fill.filled_qty = take
    fill.avg_price = fill.quote / take
    fill.levels_used = _levels_for(book.bids, take)
    fill.fully_filled = take == qty
    fill.fee = fill.quote * fees
    fill.slippage_bps = _slippage_bps("SELL", fill.avg_price, book.mid)
    return fill


def _cost_of(levels: List[Level], qty: D) -> D:
    left, cost = qty, D(0)
    for price, level_qty in levels:
        take = min(level_qty, left)
        cost += take * price
        left -= take
        if left <= 0:
            break
    return cost


def _levels_for(levels: List[Level], qty: D) -> int:
    left, n = qty, 0
    for _, level_qty in levels:
        if left <= 0:
            break
        left -= level_qty
        n += 1
    return n


@dataclass
class LimitOrderSim:
    """A virtual resting limit order. It is not in the real book, so every visible
    quantity at its price at placement time is ahead of it in the queue."""
    side: str
    price: D
    qty: D
    queue_ahead: D
    placed_ms: int
    filled_qty: D = D(0)
    done_ms: Optional[int] = None
    _level_qty: Optional[D] = None
    _traded_since_update: D = D(0)

    def __post_init__(self):
        if self._level_qty is None:
            self._level_qty = self.queue_ahead

    def _hits_us(self, price: D, buyer_is_maker: bool) -> bool:
        # A resting BUY is hit by sellers (buyer is the maker); a resting SELL by buyers.
        return buyer_is_maker if self.side == "BUY" else not buyer_is_maker

    def _through(self, price: D) -> bool:
        return price < self.price if self.side == "BUY" else price > self.price

    def on_trade(self, price: D, qty: D, buyer_is_maker: bool, ts_ms: int) -> None:
        if self.done_ms is not None or not self._hits_us(price, buyer_is_maker):
            return
        if self._through(price):
            self._fill(self.qty - self.filled_qty, ts_ms)
            return
        if price != self.price:
            return
        self._traded_since_update += qty
        eat_ahead = min(self.queue_ahead, qty)
        self.queue_ahead -= eat_ahead
        left = qty - eat_ahead
        if left > 0:
            self._fill(min(left, self.qty - self.filled_qty), ts_ms)

    def on_level_qty(self, new_qty: D, ts_ms: int) -> None:
        """Visible quantity at our price changed. A drop not explained by trades is
        cancellations, spread over the queue in proportion (ahead vs behind us)."""
        old = self._level_qty
        drop = old - new_qty - self._traded_since_update
        if drop > 0 and old > 0 and self.queue_ahead > 0:
            self.queue_ahead = max(D(0), self.queue_ahead - drop * self.queue_ahead / old)
        self._level_qty = new_qty
        self._traded_since_update = D(0)

    def _fill(self, qty: D, ts_ms: int) -> None:
        self.filled_qty += qty
        if self.filled_qty >= self.qty:
            self.filled_qty = self.qty
            self.done_ms = ts_ms
