"""Run the owner's ATLAS signal logic as written, on data we supply.

The signal waterfall of the main loop (ATLAS lines 14610-14893) and the Smart Exit
block (15126-15197) are taken verbatim from the owner's file and executed per symbol.
Nothing here re-implements the strategy.

Safety: every path that could reach the exchange is cut. `requests` refuses all calls
made inside this process while the bridge is loaded, and the order/telegram functions
of the original are replaced with ones that raise or do nothing.
"""
import json
import textwrap

import requests

from . import original_loader

SIGNAL_BLOCK = (14610, 14893)      # patch live bar .. sentiment filter (inclusive)
SMART_EXIT_BLOCK = (15126, 15197)  # smart_exit_display = "-" .. its except handler
INTERVAL_MAP = {"1dk": "1m", "5dk": "5m", "15dk": "15m", "1s": "1h", "4s": "4h", "1g": "1d"}


class NetworkBlocked(RuntimeError):
    pass


def _block_requests():
    def refuse(self, method, url, *a, **k):
        raise NetworkBlocked(f"original ATLAS code tried to call {method} {url}; blocked in paper mode")
    requests.sessions.Session.request = refuse


def _slice(lines, start, end):
    return textwrap.dedent("".join(lines[start - 1:end]))


class OriginalAtlas:
    def __init__(self, atlas_path, settings, kline_source, position_lookup):
        """kline_source(symbol, interval, limit) -> DataFrame in fetch_klines format.
        position_lookup(symbol) -> dict like the original position, or None."""
        _block_requests()
        self.ns = original_loader.load(atlas_path, settings)
        self.state = self.ns["_SESSION_STATE"]
        ns = self.ns

        def fetch_klines(exchange, symbol, interval, limit, intrabar=None):
            return kline_source(symbol, interval, limit)

        def no_orders(*a, **k):
            raise NetworkBlocked("order placement is disabled in paper mode")

        ns["fetch_klines"] = fetch_klines
        ns["get_position_copy"] = lambda s: (dict(position_lookup(s)) if position_lookup(s) else None)
        for name in ("_api_post_order", "place_market_order_and_wait", "dynamic_slip_retry_order",
                     "auto_trade", "manual_market_order_for", "_execute_sl_tp_order"):
            ns[name] = no_orders
        ns["send_telegram"] = lambda *a, **k: None

        with open(atlas_path, encoding="utf-8") as f:
            lines = f.readlines()
        self._signal_code = compile(_slice(lines, *SIGNAL_BLOCK), f"{atlas_path}:{SIGNAL_BLOCK}", "exec")
        self._exit_code = compile(_slice(lines, *SMART_EXIT_BLOCK), f"{atlas_path}:{SMART_EXIT_BLOCK}", "exec")
        self.int_str = INTERVAL_MAP[self.state.get("interval_select", "5dk")]

    def evaluate(self, symbol, live_price):
        """One pass of the owner's main loop for one symbol. Returns the final signal
        and the intermediate values the loop computed."""
        st = self.state
        df_base = self.ns["fetch_klines"](st.get("exchange"), symbol, self.int_str, 8000)
        if df_base is None or not live_price or live_price <= 0:
            return {"symbol": symbol, "final_sig": None, "skipped": "no data"}
        local = {
            "symbol": symbol, "df_base": df_base, "live_price": float(live_price),
            "use_ai": st.get("use_ai", True), "ai_mode": st.get("ai_mode"),
            "exchange": st.get("exchange"), "int_str": self.int_str,
            "depth": st.get("depth"), "deviation": st.get("deviation"), "backstep": st.get("backstep"),
            "ai_buy_thr": float(st.get("ai_buy_thr", 0.8)), "ai_sell_thr": float(st.get("ai_sell_thr", 0.7)),
            "ref_px": float(live_price),
        }
        scope = dict(self.ns)
        scope.update(local)
        exec(self._signal_code, scope)
        exec(self._exit_code, scope)
        score = st.get(f"_score_result_{symbol}") or {}
        return {
            "symbol": symbol,
            "final_sig": scope.get("final_sig"),
            "final_idx": str(scope.get("final_idx")),
            "market_regime": scope.get("market_regime"),
            "score": score.get("score"),
            "action": score.get("action"),
            "smart_exit": self.ns["_GLOBAL_DATA_STORE"].get("smart_exit_signals", {}).get(symbol),
        }


def load_settings(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
