"""Which coins to watch: TradingView's top-100 crypto by market cap, mapped to Binance spot
USDT pairs that are trading, with each pair's exchange filters."""
import json
import urllib.request
from decimal import Decimal as D

from .execsim import Filters

TV_SCAN = "https://scanner.tradingview.com/coin/scan"
BINANCE = "https://api.binance.com"
STABLES = {"USDT", "USDC", "FDUSD", "TUSD", "DAI", "USDE", "USDS", "PYUSD", "USDD", "BUSD", "USD1",
           "EURC", "EUR", "TRY", "XAUT", "PAXG", "USD0", "RLUSD", "BFUSD", "USDF", "USDTB", "USYC"}


def _get(url, data=None, timeout=20):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "atlas-paper/1.0",
                                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except Exception as e:
        host = url.split("/")[2]
        raise RuntimeError(f"{host} {type(e).__name__} {e}") from e


TV_CRYPTO_SCAN = "https://scanner.tradingview.com/crypto/scan"


def tradingview_top(n=100):
    """Base asset tickers ranked by market cap on TradingView's crypto coins screener.
    Tries the coin screener first, then the crypto (pairs) screener."""
    attempts = [
        (TV_SCAN, {"columns": ["base_currency", "market_cap_calc"],
                   "sort": {"sortBy": "market_cap_calc", "sortOrder": "desc"}, "range": [0, n]}),
        (TV_CRYPTO_SCAN, {"columns": ["base_currency", "market_cap_calc"],
                          "sort": {"sortBy": "market_cap_calc", "sortOrder": "desc"}, "range": [0, n * 5]}),
    ]
    errors = []
    for url, body in attempts:
        try:
            data = _get(url, json.dumps(body).encode())
            out = []
            for row in data.get("data", []):
                base = (row["d"][0] or "").upper()
                if base and base not in out:
                    out.append(base)
                if len(out) >= n:
                    break
            if out:
                return out, url
        except Exception as e:
            errors.append(f"{url}: {type(e).__name__}: {e}")
    raise RuntimeError("TradingView taraması başarısız: " + " | ".join(errors))


def binance_top_by_volume(n=100):
    rows = _get(f"{BINANCE}/api/v3/ticker/24hr")
    usdt = [r for r in rows if r["symbol"].endswith("USDT")]
    usdt.sort(key=lambda r: float(r["quoteVolume"]), reverse=True)
    return [r["symbol"][:-4] for r in usdt[:n * 2]]


def parse_filters(sym_info):
    f = {x["filterType"]: x for x in sym_info["filters"]}
    lot = f.get("LOT_SIZE", {})
    mlot = f.get("MARKET_LOT_SIZE", {})
    price = f.get("PRICE_FILTER", {})
    notional = f.get("NOTIONAL") or f.get("MIN_NOTIONAL") or {}
    step = D(mlot.get("stepSize") or "0") or D(lot["stepSize"])
    if step == 0:
        step = D(lot["stepSize"])
    return Filters(step_size=step, min_qty=D(lot.get("minQty", "0")), tick_size=D(price.get("tickSize", "0")),
                   min_notional=D(notional.get("minNotional", "0")))


def binance_spot_usdt():
    info = _get(f"{BINANCE}/api/v3/exchangeInfo?permissions=SPOT")
    out = {}
    for s in info["symbols"]:
        if s["status"] == "TRADING" and s["quoteAsset"] == "USDT" and s.get("isSpotTradingAllowed", True):
            out[s["baseAsset"]] = (s["symbol"], parse_filters(s))
    return out


def build_universe(n=100):
    """Returns (symbols, filters_by_symbol, skipped_bases). Keeps TradingView's order."""
    try:
        ranked, source = tradingview_top(n)
    except Exception as e:
        ranked, source = binance_top_by_volume(n), f"binance 24s hacim (TradingView hatası: {e})"
    listed = binance_spot_usdt()
    symbols, filters, skipped = [], {}, []
    for base in ranked:
        if base in STABLES:
            skipped.append((base, "stablecoin"))
        elif base in listed:
            sym, flt = listed[base]
            symbols.append(sym)
            filters[sym] = flt
        else:
            skipped.append((base, "Binance spot USDT paritesi yok"))
        if len(symbols) >= n:
            break
    return symbols, filters, skipped, source
