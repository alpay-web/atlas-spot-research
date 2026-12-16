"""Records TradingView's live snapshot of the Binance spot top-100 (by market cap) every N seconds.

Public scanner endpoint, one request per poll. No orders, no keys.
Output: rows appended to data/tv_YYYYMMDD_HH.csv (UTC hour files).
"""
import csv
import json
import os
import sys
import time
import urllib.request

SCAN_COIN = "https://scanner.tradingview.com/coin/scan"
SCAN_CRYPTO = "https://scanner.tradingview.com/crypto/scan"
STABLES = {"USDT", "USDC", "FDUSD", "TUSD", "DAI", "USDE", "USDS", "PYUSD", "USDD", "BUSD", "USD1", "EURC",
           "EUR", "TRY", "XAUT", "PAXG", "USD0", "RLUSD", "BFUSD", "USDF", "USDTB", "USYC", "BSC-USD", "SUSDE", "SUSDS"}
COLS = ["close", "bid", "ask", "volume", "change|1", "change|5", "change|15", "change|60", "change",
        "RSI|15", "RSI|60", "RSI|240", "ADX|60", "ATR|15", "ATR|60", "Volatility.D", "update_mode"]


def post(url, body):
    if url not in (SCAN_COIN, SCAN_CRYPTO):   # yalnızca halka açık TradingView tarayıcısı; kimlik doğrulama yok
        raise ValueError(f"izin verilmeyen adres: {url}")
    # güvenlik (S310): adres yukarıda iki sabit TradingView adresiyle sınırlı
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "atlas-research/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def universe(n=100):
    ranked = post(SCAN_COIN, {"columns": ["base_currency", "market_cap_calc"],
                              "sort": {"sortBy": "market_cap_calc", "sortOrder": "desc"}, "range": [0, 300]})
    bases = []
    for row in ranked["data"]:
        b = (row["d"][0] or "").upper()
        if b and b not in STABLES and b not in bases:
            bases.append(b)
    listed = post(SCAN_CRYPTO, {"filter": [{"left": "exchange", "operation": "equal", "right": "BINANCE"},
                                           {"left": "currency", "operation": "equal", "right": "USDT"},
                                           {"left": "type", "operation": "equal", "right": "spot"}],
                                "columns": ["base_currency"], "range": [0, 2000]})
    on_binance = {(r["d"][0] or "").upper(): r["s"] for r in listed["data"]}
    tickers = [on_binance[b] for b in bases if b in on_binance][:n]
    missing = [b for b in bases[:n] if b not in on_binance]
    return tickers, missing


def snapshot(tickers):
    d = post(SCAN_CRYPTO, {"symbols": {"tickers": tickers}, "columns": COLS})
    return d["data"]


def main(out_dir="data", every=20, hours=24.0):
    os.makedirs(out_dir, exist_ok=True)
    tickers, missing = universe()
    with open(os.path.join(out_dir, "universe.json"), "w") as f:
        json.dump({"tickers": tickers, "missing_on_binance": missing, "ts": time.time()}, f, indent=1)
    print(f"{len(tickers)} parite izleniyor; Binance'te olmayan: {missing[:20]}", flush=True)
    end = time.time() + hours * 3600
    while time.time() < end:
        t0 = time.time()
        try:
            rows = snapshot(tickers)
            ts = int(t0 * 1000)
            path = os.path.join(out_dir, time.strftime("tv_%Y%m%d_%H.csv", time.gmtime(t0)))
            new = not os.path.exists(path)
            with open(path, "a", newline="") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["ts_ms", "symbol"] + COLS)
                for r in rows:
                    w.writerow([ts, r["s"]] + r["d"])
        except Exception as e:  # noqa: BLE001 - kaydedici her hatada sürer
            print(time.strftime("%H:%M:%S"), "hata:", type(e).__name__, str(e)[:200], flush=True)
        time.sleep(max(1.0, every - (time.time() - t0)))


if __name__ == "__main__":
    main(*(sys.argv[1:2] or ["data"]))
