from decimal import Decimal as D

import pytest

from atlas_paper.execsim import Book, Filters, simulate_market_buy, simulate_market_sell, LimitOrderSim

F = Filters(step_size=D("0.001"), min_qty=D("0.001"), tick_size=D("0.01"), min_notional=D("5"))
FEE = D("0.001")


def book():
    return Book(
        ts_ms=1000,
        bids=[(D("99.9"), D("1")), (D("99.8"), D("2")), (D("99.5"), D("5"))],
        asks=[(D("100.0"), D("1")), (D("100.1"), D("2")), (D("100.5"), D("5"))],
    )


def test_market_buy_walks_ask_levels_and_reports_vwap():
    fill = simulate_market_buy(book(), quote_amount=D("200.2"), fees=FEE, filters=F)
    # 1 @ 100.0 = 100, then 1 @ 100.1 = 100.1 -> 2 units for 200.1, remaining 0.1 quote buys 0.000999 -> rounds to 0.000
    assert fill.filled_qty == D("2.000")
    assert fill.avg_price == D("100.05")
    assert fill.fully_filled
    assert fill.levels_used == 2


def test_market_buy_fee_is_charged_in_base_asset():
    fill = simulate_market_buy(book(), quote_amount=D("100"), fees=FEE, filters=F)
    assert fill.filled_qty == D("1.000")
    assert fill.net_qty == D("0.999")  # 0.1% taker fee taken from the bought coin


def test_market_buy_slippage_is_measured_against_mid():
    fill = simulate_market_buy(book(), quote_amount=D("200.1"), fees=FEE, filters=F)
    mid = (D("99.9") + D("100.0")) / 2
    assert fill.slippage_bps == pytest.approx(float((D("100.05") - mid) / mid * 10000), rel=1e-9)


def test_market_buy_larger_than_visible_depth_is_partial():
    fill = simulate_market_buy(book(), quote_amount=D("10000"), fees=FEE, filters=F)
    assert not fill.fully_filled
    assert fill.filled_qty == D("8")


def test_market_buy_below_min_notional_is_rejected():
    fill = simulate_market_buy(book(), quote_amount=D("4"), fees=FEE, filters=F)
    assert fill.rejected == "MIN_NOTIONAL"
    assert fill.filled_qty == 0


def test_market_sell_rounds_qty_down_to_step_and_walks_bids():
    fill = simulate_market_sell(book(), base_qty=D("2.0009"), fees=FEE, filters=F)
    assert fill.filled_qty == D("2.000")
    assert fill.avg_price == D("99.85")
    assert fill.net_quote == D("199.7") * (1 - FEE)


def test_limit_buy_fills_only_after_queue_ahead_is_traded_through():
    o = LimitOrderSim(side="BUY", price=D("99.9"), qty=D("0.5"), queue_ahead=D("1"), placed_ms=1000)
    o.on_trade(price=D("99.9"), qty=D("0.8"), buyer_is_maker=True, ts_ms=1100)
    assert o.filled_qty == 0
    o.on_trade(price=D("99.9"), qty=D("0.5"), buyer_is_maker=True, ts_ms=1200)
    assert o.filled_qty == D("0.3")
    o.on_trade(price=D("99.9"), qty=D("1"), buyer_is_maker=True, ts_ms=1300)
    assert o.filled_qty == D("0.5")
    assert o.done_ms == 1300


def test_limit_buy_ignores_trades_where_buyer_was_taker():
    o = LimitOrderSim(side="BUY", price=D("99.9"), qty=D("0.5"), queue_ahead=D("0"), placed_ms=0)
    o.on_trade(price=D("99.9"), qty=D("5"), buyer_is_maker=False, ts_ms=10)
    assert o.filled_qty == 0


def test_limit_buy_fully_fills_when_price_trades_through_level():
    o = LimitOrderSim(side="BUY", price=D("99.9"), qty=D("0.5"), queue_ahead=D("100"), placed_ms=0)
    o.on_trade(price=D("99.8"), qty=D("0.01"), buyer_is_maker=True, ts_ms=50)
    assert o.filled_qty == D("0.5")


def test_limit_queue_shrinks_proportionally_on_cancellations():
    o = LimitOrderSim(side="BUY", price=D("99.9"), qty=D("1"), queue_ahead=D("4"), placed_ms=0)
    o.on_level_qty(D("6"), ts_ms=10)  # our order is virtual: the 4 visible are all ahead of us; 2 more joined behind
    o.on_level_qty(D("3"), ts_ms=20)  # 3 cancelled, no trades: those ahead shrink by 4/6 of the cancellations
    assert o.queue_ahead == D("2")
