import os

import numpy as np
import pandas as pd
import pytest
import requests

from atlas_paper.original_bridge import OriginalAtlas, NetworkBlocked, load_settings

ATLAS = os.environ.get("ATLAS_FILE", os.path.join(os.path.dirname(__file__), "..", "ATLAS_v95.4.py"))
SETTINGS = os.path.join(os.path.dirname(__file__), "..", "effective_settings.json")
MS = {"5m": 300_000, "15m": 900_000, "1h": 3_600_000, "4h": 14_400_000}


def klines(interval, n, trend, seed):
    rng = np.random.default_rng(seed)
    step = MS[interval]
    close = 100 * np.exp(np.cumsum(rng.normal(trend, 0.004, n)))
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.003, n))
    low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.003, n))
    vol = rng.uniform(100, 300, n)
    end = 1_765_000_000_000
    open_time = np.arange(end - n * step, end, step)
    df = pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": vol,
                       "open_time": pd.to_datetime(open_time, unit="ms", utc=True)})
    df.index = pd.to_datetime(open_time + step - 1, unit="ms", utc=True)
    df.index.name = "time"
    return df


@pytest.fixture(scope="module")
def atlas(tmp_path_factory):
    os.chdir(tmp_path_factory.mktemp("atlasrun"))
    positions = {}
    def source(symbol, interval, limit):
        n = min(int(limit), 1000)
        return klines(interval, n, trend=0.002 if symbol == "UPUSDT" else -0.002, seed=hash((symbol, interval)) % 1000)
    a = OriginalAtlas(ATLAS, load_settings(SETTINGS), source, positions.get)
    a.positions = positions
    return a


def test_original_code_runs_one_pass_per_symbol(atlas):
    for sym in ("UPUSDT", "DOWNUSDT"):
        r = atlas.evaluate(sym, live_price=100.0)
        assert r["final_sig"] in (None, "BUY", "SELL")
        assert r["score"] is not None and 0 <= r["score"] <= 100


def test_strong_uptrend_scores_higher_than_downtrend(atlas):
    up = atlas.evaluate("UPUSDT", 100.0)["score"]
    down = atlas.evaluate("DOWNUSDT", 100.0)["score"]
    assert up > down


def test_any_http_call_is_refused():
    with pytest.raises(NetworkBlocked):
        requests.get("https://api.binance.com/api/v3/ping", timeout=1)


def test_order_functions_cannot_place_orders(atlas):
    for name in ("place_market_order_and_wait", "_api_post_order", "auto_trade", "_execute_sl_tp_order"):
        with pytest.raises(NetworkBlocked):
            atlas.ns[name]("Binance Global", "BTCUSDT", "BUY")
