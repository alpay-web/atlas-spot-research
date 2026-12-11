from decimal import Decimal as D

from hypothesis import given, settings, strategies as st

from atlas_paper.execsim import Book, Filters, LimitOrderSim, simulate_market_buy, simulate_market_sell

F = Filters(step_size=D("0.001"), min_qty=D("0.001"), tick_size=D("0.01"), min_notional=D("5"))
FEE = D("0.001")

qty = st.decimals(min_value="0.001", max_value="50", places=3)


@st.composite
def books(draw):
    best_bid = draw(st.decimals(min_value="1", max_value="1000", places=2))
    spread = draw(st.decimals(min_value="0.01", max_value="5", places=2))
    n = draw(st.integers(1, 20))
    gaps = draw(st.lists(st.decimals(min_value="0.01", max_value="3", places=2), min_size=n, max_size=n))
    bid_q = draw(st.lists(qty, min_size=n, max_size=n))
    ask_q = draw(st.lists(qty, min_size=n, max_size=n))
    bids, asks, b, a = [], [], best_bid, best_bid + spread
    for i in range(n):
        if b > 0:
            bids.append((b, bid_q[i]))
        asks.append((a, ask_q[i]))
        b -= gaps[i]
        a += gaps[i]
    return Book(ts_ms=0, bids=bids or [(D("0.01"), D("1"))], asks=asks)


@settings(max_examples=2000)
@given(books(), st.decimals(min_value="1", max_value="100000", places=2))
def test_buy_never_spends_more_than_budget_and_never_beats_best_ask(book, budget):
    f = simulate_market_buy(book, budget, FEE, F)
    if f.rejected:
        return
    assert f.quote <= budget
    assert f.avg_price >= book.asks[0][0]
    assert f.avg_price <= book.asks[f.levels_used - 1][0]
    assert f.slippage_bps >= 0
    assert f.net_qty < f.filled_qty


@settings(max_examples=2000)
@given(books(), st.decimals(min_value="0.001", max_value="1000", places=4))
def test_sell_never_sells_more_than_asked_and_never_beats_best_bid(book, q):
    f = simulate_market_sell(book, q, FEE, F)
    if f.rejected:
        return
    assert f.filled_qty <= q
    assert f.avg_price <= book.bids[0][0]
    assert f.slippage_bps >= 0
    assert f.net_quote < f.quote


@settings(max_examples=1000)
@given(qty, qty, st.lists(st.tuples(qty, st.booleans()), max_size=30))
def test_limit_order_never_overfills(order_qty, ahead, trades):
    o = LimitOrderSim(side="BUY", price=D("10"), qty=order_qty, queue_ahead=ahead, placed_ms=0)
    for i, (q, maker) in enumerate(trades):
        o.on_trade(D("10"), q, maker, i)
        assert D(0) <= o.filled_qty <= order_qty
        assert o.queue_ahead >= 0
