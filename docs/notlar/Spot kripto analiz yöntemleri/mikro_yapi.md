# Crypto Spot Market Microstructure & Execution on Binance (short-horizon, retail) — as of Dec 2026

Scope note: Spot only was requested. Several of the best recent crypto LOB studies use Binance **perpetual futures** data, not spot. They are flagged as such below and should be read as close but not identical evidence for spot.

## Q1. What do studies find about order book imbalance / order flow predicting crypto returns, and at what horizon?

### Takeaway
Order-flow / trade-flow imbalance is the strongest and most consistent short-horizon feature in crypto LOB studies. It explains price changes over the same interval well and has some predictive power at seconds horizons (e.g. 3 s). Spread and VWAP-to-mid deviation also matter. Predictive power is weaker when spreads are wide, and it rarely survives realistic costs. The only statistically significant profits come from gross, latency-free taker backtests on mid/small caps. Maker strategies were not significant and were hurt by adverse selection.

### Cited Findings
- **Explainable Patterns in Cryptocurrency Microstructure (arXiv 2602.00776, 2026).**
  - Data: Binance **Futures perpetual** order books and trades at 1-second frequency, Jan 1 2022 – Oct 12 2025, for BTC, LTC, ETC, ENJ and ROSE (market-cap ranks 1/20/40/60/100).
  - Target: 3-second mid-price log return. Model: CatBoost with a direction-aware GMADL loss, walk-forward CV with a purge gap, and SHAP for interpretation. — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
  - Order flow imbalance, bid-ask spread and VWAP-to-mid deviations dominate SHAP importance. Feature rankings are reported as highly correlated across assets. — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
  - The effect of imbalance is mostly monotone and flattens at extremes. Wider spreads go with weaker predictability. Imbalance effects are argued to be stronger for assets with a larger relative tick size. — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
  - Taker strategy, annualized return (ARC): ENJ 4.06, ETC 5.78, ROSE 7.00, versus BTC 0.13 and LTC 0.07. Only ETC, ENJ and ROSE are significant at 5%, and ROSE's result is largely driven by the Oct 10 2025 crash. — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
  - Maker strategy: BTC ARC 2.93, ENJ −0.81, ETC −0.07. No maker strategy was statistically significant. The maker strategy suffered large losses from adverse selection in the Oct 10 2025 flash crash. — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
  - Caveats: taker results are gross of fees, and the authors say "Latency is not explicitly modeled; results should be interpreted as an upper bound in the fastest regime." — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
- **Silantyev (2019), "Order flow analysis of cryptocurrency markets", Digital Finance 1:191–218.**
  - Data: BitMEX XBTUSD perpetual.
  - Trade flow imbalance explains contemporaneous price changes better than aggregate order flow imbalance. Price change is strongly linear in order flow imbalance over large enough intervals.
  - Thin depth and low book-update arrival rates are the main ways crypto microstructure differs from established markets. — [Springer](https://link.springer.com/doi/10.1007/s42521-019-00007-w)
- **Daily-horizon study of Bitcoin on Bitstamp (2013–2023), Review of Quantitative Finance and Accounting (Springer s11156-023-01148-1).**
  - Order imbalance (B−S)/(B+S) has a contemporaneous linear R² of only 0.013, and the relation is nonlinear.
  - Lagged imbalance is significant in some rolling windows. Granger tests point more often from imbalance to returns than the reverse (average p 0.216 vs 0.445).
  - No trading strategy is tested. — [Springer](https://link.springer.com/article/10.1007/s11156-023-01148-1)
- **Stoikov (2018), "The micro-price: a high-frequency estimator of future prices", Quantitative Finance 18(12):1959–1966.** The micro-price (mid adjusted for imbalance and spread) is "empirically a better predictor of short-term prices than the mid-price or the weighted mid-price." — [RePEc/IDEAS](https://ideas.repec.org/a/taf/quantf/v18y2018i12p1959-1966.html)
- **Briola, Bartolucci, Aste (2024), "Deep Limit Order Book Forecasting" (arXiv 2403.09267).** This uses NASDAQ equities, not crypto, but the lesson carries over.
  - Microstructural characteristics determine how well deep LOB models work.
  - "Strong forecasting performance does not necessarily yield actionable trading signals," and standard ML metrics are inadequate. The authors propose judging forecasts by the probability of predicting complete transactions correctly.
  - They release the open-source LOBFrame codebase. — [arXiv 2403.09267](https://arxiv.org/abs/2403.09267)
- Other related crypto LOB papers came up in search but were not read in full: Hawkes-based crypto forecasting with LOB data ([arXiv 2312.16190](https://arxiv.org/pdf/2312.16190)) and fragmentation/cross-impact in Bitcoin markets ([arXiv 2108.09750](https://arxiv.org/pdf/2108.09750)).

### Inferences
- Useful horizon: roughly 1 s to a few tens of seconds for OFI, trade-flow imbalance and microprice signals. At daily horizons the effect is weak (R² ≈ 1%).
- Definitions for a simulator:
  - Order book imbalance (OBI): (bid_qty − ask_qty) / (bid_qty + ask_qty) at level 1 or summed over N levels.
  - Order flow imbalance (OFI, Cont-style): the net change in best-bid queue minus the net change in best-ask queue, accounting for price moves.
  - Trade flow imbalance / CVD: the signed aggressor volume, cumulated. On Binance the aggressor side comes from the `m` (buyer-is-maker) flag in trade streams.
- The predicted 3-second moves on liquid pairs are usually smaller than a round-trip taker fee of 0.15–0.20% (see Q4). The 2602.00776 result (significant only for mid/small caps, gross, no latency, maker strategies not significant) implies retail profitability after costs is doubtful. This is an inference; the paper does not report fee-adjusted figures.
- Larger relative tick size (common for low-priced altcoins) makes OBI more predictive. It also means the spread is often one tick wide, so its relative cost is large.

### Gaps
- I did not find a peer-reviewed study that applies the Cont–Kukanov–Stoikov OFI regression specifically to **Binance spot** and reports R² by horizon.
- I found no study that reports net-of-fee P&L for a retail-latency spot trader at regular fees of 0.1% / 0.075%.

## Q2. What are realistic spreads, depth and slippage for Binance spot top-100 USDT pairs (large vs small caps)?

### Takeaway
I found no current (2026) primary source with numeric spread and depth tables per Binance spot pair. Kaiko (2023) shows that Binance dominates volume and that altcoin depth is concentrated and falling. For a ~50 USDT market order, slippage on nearly any top-100 USDT pair should be about half the spread, because 50 USDT almost always fits inside level 1. This is an inference, not a measured figure.

### Cited Findings
- Kaiko (Jul 2023): Binance held 30.7% of global market depth and 64.3% of global trade volume in 2023. The top 8 venues held 91.7% of depth. Binance's depth share fell from 42% to 30.7%, and its altcoin depth fell by more than $10mn year over year. — [Kaiko, Crypto Liquidity Concentration Report](https://www.kaiko.com/resources/the-crypto-liquidity-concentration-report)
- Kaiko (Jul 2023): 0.1% depth recovered more than wider bands after FTX, while 1%, 2% and 4% depth stayed mostly flat. Most altcoin liquidity sits in the top 10 altcoins. — [Kaiko](https://www.kaiko.com/resources/the-crypto-liquidity-concentration-report)
- Wider spreads go with weaker predictability across BTC → rank-100 coins in Binance futures data. — [arXiv 2602.00776](https://arxiv.org/html/2602.00776v1)
- Crypto microstructure is characterized by thin depth and low update arrival rates (BitMEX study). — [Silantyev 2019](https://link.springer.com/doi/10.1007/s42521-019-00007-w)

### Inferences
- Rule of thumb, unverified and should be measured: BTCUSDT and ETHUSDT trade at a one-tick spread (fractions of a basis point). Mid-cap pairs commonly sit around 1–5 bps, and rank-80 to rank-100 pairs can show 5–20+ bps at times. Treat these as hypotheses.
- How to measure spreads directly:
  - Use the `bookTicker` stream, or REST `/api/v3/ticker/bookTicker` and `/api/v3/depth`.
  - Compute the relative spread (ask − bid)/mid and the USDT depth within ±0.1% and ±1% for each symbol.
  - Log these over a week, since they vary strongly by hour of day and volatility.
- For a 50 USDT order:
  - Cost ≈ half spread + taker fee. Impact beyond level 1 is negligible except on very thin pairs and during crashes.
  - The fee (7.5–10 bps per side) usually dominates on large caps. On small caps the spread can rival or exceed the fee.

### Gaps
- No 2026 per-symbol spread or depth statistics for Binance spot were retrieved. The Kaiko figures are from 2023, and the 1% depth values appear only in charts.
- Glassnode spot order-book metrics ([research.glassnode.com](https://research.glassnode.com/spot-orderbook-metrics/)) and newer Kaiko rankings were found but not read.

## Q3. How should a paper-trading simulator model latency, queue position, partial fills and fees?

### Takeaway
Use hftbacktest's framework as the reference design:
- Separate feed latency, order-entry latency and response latency, ideally interpolated from latency you measure live.
- Model queue position probabilistically, with RiskAverse as the conservative baseline.
- Choose between no-partial-fill and partial-fill exchange models.
- Apply fees per fill.
Replay backtests cannot capture market impact, so orders must be small. That holds at 50 USDT.

### Cited Findings
- **Latency types in hftbacktest:**
  - Feed latency: from exchange event to local receipt, tracked with exchange and local timestamps.
  - Order entry latency: from sending a request to matching-engine processing.
  - Order response latency: from engine processing back to local receipt. Fill notifications are also affected. — [hftbacktest Latency Models](https://hftbacktest.readthedocs.io/en/latest/latency_models.html)
- **Latency models:**
  - ConstantLatency.
  - IntpOrderLatency: interpolates recorded live order latencies. It is "most accurate" given fine-grained data, collected by regularly submitting unexecutable orders.
  - FeedLatency: derives artificial order latency from feed latency when no order-latency data exists.
  - Custom models via a Rust trait. — [hftbacktest Latency Models](https://hftbacktest.readthedocs.io/en/latest/latency_models.html)
- **Exchange (fill) models:**
  - NoPartialFillExchange (default): a buy fills if its price is at or above the best ask, or above a sell trade price, or if it is at the front of the queue at the trade price. "Regardless of the quantity at the best, liquidity-taking orders will be fully executed at the best."
  - PartialFillExchange: adds partial fills from the remaining trade quantity when the order is at the front of the queue. — [hftbacktest Order Fill](https://hftbacktest.readthedocs.io/en/latest/order_fill.html)
- **Queue models:**
  - RiskAverseQueueModel is "the most conservative model in terms of the chance of fill in the queue". Cancellations are assumed to happen only at the tail, so the order advances only when trades occur.
  - ProbQueueModel lets decreases happen ahead of or behind the order, with probability f via PowerProbQueueFunc (1–3) or LogProbQueueFunc (f = log(1+x)). Any valid f must satisfy f(0)=0 and f(1)=1. It is based on Rigtorp's approach. — [hftbacktest Order Fill](https://hftbacktest.readthedocs.io/en/latest/order_fill.html)
- **Limitations:**
  - Replay has no market impact, so orders must be small: "In the end, you must test it in a live market."
  - Only Market-By-Price data is supported. Without Market-By-Order (L3) data, queue position has to be modelled. — [hftbacktest Order Fill](https://hftbacktest.readthedocs.io/en/latest/order_fill.html)
- The hftbacktest tutorial compares SquareProbQueueModel, LogProbQueueModel2 and PowerProbQueueModel3 equity curves, using interpolated live latency and no partial fills. It stresses calibrating the queue model by comparing backtest results with live results. — [hftbacktest Probability Queue Models tutorial](https://hftbacktest.readthedocs.io/en/latest/tutorials/Probability%20Queue%20Models.html)
- **Binance latency context:**
  - Binance's WS API and FIX "go straight to AWS Tokyo".
  - Glassnode's protocol comparison from a Tokyo co-located probe shows WS ≈ 0.7 ms vs FIX ≈ 4.6 ms. These figures are not labelled per venue.
  - binance.com blocks WS and FIX from US IPs. Spot FIX requires VIP tier. — [Glassnode Latency Monitor](https://latency.glassnode.com/cex/about)

### Inferences
- A recommended retail simulator design (my synthesis):
  1. Rebuild the L2 book from the `@depth@100ms` diff stream plus a REST snapshot, and add `@trade` and `@bookTicker`.
  2. Add a measured feed latency (local receive time − exchange `E`/`T`).
  3. Add order latency of roughly 20–300 ms for a retail home connection outside Tokyo, sampled from a measured distribution rather than set constant. This range is an assumption; measure it with unexecutable test orders as hftbacktest suggests.
  4. Market orders: walk the book at decision time + latency, not at signal time.
  5. Limit orders: place them at the back of the queue, and advance them with the RiskAverse model as a baseline or a Prob model as an optimistic variant.
  6. Fill only on trades at or through your price.
  7. Apply the maker or taker fee per fill.
  8. Account for adverse selection: limit fills tend to happen just before the price moves against you.
- Binance spot public depth is aggregated by price level (L2), so queue position on spot must be modelled. It cannot be observed.
- A 100 ms depth update speed means the book seen by a retail feed is coarse compared with the matching engine. Signals at sub-second horizons are therefore hard to act on.

### Gaps
- I found no published measurements of Binance spot order-entry round-trip latency for retail locations (e.g. Europe or Turkey to Tokyo).
- Binance does not publish matching-engine internal latency.

## Q4. Current Binance spot fee schedule and API/WebSocket limits

### Takeaway
Regular users pay 0.100% maker and taker on spot, or 0.075% when fees are paid in BNB (25% off). Reaching VIP 3 (0.040% / 0.060%) requires at least $20M 30-day volume plus at least 100 BNB, so VIP is out of reach for a 50 USDT trader. The API allows 6,000 request weight per minute per IP, 50 orders per 10 s and 160,000 orders per day per account, and 24-hour WebSocket connections.

### Cited Findings
- **Spot fee schedule, Binance fee page (retrieved Dec 2026).** Each row reads: tier — 30-day volume / BNB holding — maker / taker — maker / taker with BNB 25% off.
  - Regular: < $1M (or ≥ 0 BNB) — 0.100% / 0.100% — 0.075% / 0.075%
  - VIP1: ≥ $1M and ≥ 5 BNB — 0.090% / 0.100% — 0.0675% / 0.075%
  - VIP2: ≥ $5M and ≥ 25 BNB — 0.080% / 0.100% — 0.060% / 0.075%
  - VIP3: ≥ $20M and ≥ 100 BNB — 0.040% / 0.060% — 0.030% / 0.045%
  - VIP4: ≥ $75M — 0.040% / 0.052%
  - VIP5: ≥ $150M — 0.025% / 0.031%
  - VIP9: ≥ $4B and ≥ 5,500 BNB — 0.011% / 0.023% — 0.00825% / 0.01725%
  - USDC pairs: taker 0.095% at Regular (0.07125% with BNB), with a standard maker fee.
  - Volume counts Spot, Margin, Convert, Copy Trading and Trading Bots.
  - VIP1 and above require **both** the volume and the BNB thresholds.
  - The page shows no effective date. — [Binance Fee Schedule](https://www.binance.com/en/fee/schedule)
- **Spot WebSocket API rate limits** (page last modified Dec 9 2026). The page says live values should be queried via `exchangeInfo`.
  - REQUEST_WEIGHT is 6,000 per minute per IP, shared across connections. Connecting costs 2 weight.
  - Going over the limit returns 429 with `retryAfter`. Repeated violations lead to a 418 IP ban lasting 2 minutes to 3 days.
  - ORDERS is 50 per 10 s and 160,000 per day per account, shared across API keys.
  - Up to 300 connection attempts per 5 minutes per IP.
  - Connections are valid for 24 hours, with a `serverShutdown` event sent before disconnect.
  - The server pings every 20 s, and the connection drops if no pong arrives within a minute. — [Binance WS API rate limits](https://developers.binance.com/docs/binance-spot-api-docs/websocket-api/rate-limits)
- **Market data streams:**
  - Endpoints: wss://stream.binance.com:9443 or :443.
  - Diff depth `{symbol}@depth@1000ms|100ms`.
  - Partial book `{symbol}@depth{5|10|20}@1000ms|100ms`.
  - `@trade` (raw), `@aggTrade`, `@blockTrade`, and real-time `@bookTicker`.
  - Local book maintenance uses the `U`/`u` update IDs plus the snapshot `lastUpdateId`.
  - Timestamps are shown in ms on the page. — [Binance WebSocket Streams](https://developers.binance.com/docs/binance-spot-api-docs/web-socket-streams)

### Inferences
- **Break-even for a retail round trip:**
  - Taker–taker: 0.20% (0.15% with BNB) plus about one full spread.
  - Maker–maker: 0.15% with BNB, but with fill uncertainty and adverse selection.
  - So a short-horizon signal needs an expected move of more than about 15–25 bps per trade. That is far larger than typical 3-second moves on large caps.
- **Fees vs order size:** a 50 USDT taker fill costs about 0.05 USDT (0.0375 with BNB). The cost is proportional, so order size does not matter for fees, but it limits how many trades the edge can cover.
- **Fee promotions:** Binance has periodically run zero-fee promotions on specific pairs. Kaiko links Binance's 2022–23 volume-share rise to one. Check current promotions per pair before assuming 0.1%. — [Kaiko](https://www.kaiko.com/resources/the-crypto-liquidity-concentration-report)

### Gaps
- The fee page gives no effective date, and I did not confirm any pair-specific zero-fee or low-fee promotions as of Dec 2026.
- I did not retrieve combined-stream limits (streams per connection, inbound messages per second) for market-data streams from the current docs. Older docs stated 1,024 streams per connection and 5 incoming messages per second, but this is unverified for 2026.
- I did not verify whether SBE or microsecond timestamp options currently exist for spot market data.

## Q5. Best GitHub repos for microstructure data and simulation

### Takeaway
- **hftbacktest** (MIT, Rust + Python): the best fit for queue- and latency-aware tick backtesting.
- **NautilusTrader** (LGPL-3.0): the most complete production-grade event-driven platform, with stable Binance and Tardis adapters.
- **cryptofeed** (AGPL): normalized live L2/L3 feeds from about 30 venues, Binance included.
- **tardis-dev** (MPL-2.0): historical tick-level data, paid with an API key.

### Cited Findings
- **nkaz001/hftbacktest:**
  - About 5.0k stars, 951 forks, MIT licence, 1,038 commits. Rust core with a Python package (Python 3.11+, Numba JIT).
  - Simulates queue position and feed plus order latency, and rebuilds books from L2/L3 data.
  - Supports multi-asset and multi-exchange backtests. The live bot supports Binance Futures and Bybit, Rust only.
  - Snapshot dated Oct 2026. — [GitHub](https://github.com/nkaz001/hftbacktest)
- **nautechsystems/nautilus_trader:**
  - About 30.7k stars, 4.1k forks, LGPL-3.0. Rust core with Python bindings via PyO3. A v2 release-candidate line (2.0.0rcN) exists.
  - Backtests on quote tick, trade tick, bar and order book data at nanosecond resolution.
  - Binance adapter: stable. Tardis data adapter: stable.
  - Snapshot dated Oct 2026. — [GitHub](https://github.com/nautechsystems/nautilus_trader)
- **bmoscon/cryptofeed:**
  - About 3.0k stars, 776 forks, AGPL licence. Python 3.13+.
  - About 30 exchanges, including Binance spot, futures and US.
  - Channels: L1/L2/L3 books, trades, ticker, funding, open interest, liquidations and more.
  - Data arrives as normalized Decimal objects. Backends include Redis, Kafka, Postgres, QuestDB and ClickHouse. Feeds can be recorded and replayed via pcap.
  - Snapshot dated Nov 2026. — [GitHub](https://github.com/bmoscon/cryptofeed)
- **tardis-dev/tardis-python:**
  - 147 stars, 20 forks, MPL-2.0. Python 3.10+, installed with `pip install tardis-dev`.
  - Tick-level historical data in exchange-native format, with replay and CSV datasets (`trades`, `incremental_book_L2`). Binance examples are included. Requires an API key.
  - Snapshot dated Sep 2026. — [GitHub](https://github.com/tardis-dev/tardis-python)
- **LOBFrame** (Briola et al.): an open-source framework for large-scale LOB processing and evaluating deep LOB forecasts. — [arXiv 2403.09267](https://arxiv.org/abs/2403.09267)

### Inferences
- A practical retail stack:
  1. Record your own Binance spot `depth@100ms`, `trade` and `bookTicker` streams via cryptofeed or a thin custom client. Free, but you only get data from the day you start.
  2. Or buy Tardis history.
  3. Convert to hftbacktest format and backtest with the RiskAverse and Prob queue models and measured latency.
  4. Optionally move to NautilusTrader for paper or live trading with the Binance adapter.
- hftbacktest's live connector targets Binance **Futures**, not spot. Spot live execution would need NautilusTrader, ccxt or a custom client (inference from the README feature list).
- **Licences:** AGPL (cryptofeed) has copyleft obligations if you distribute it or offer it as a network service. MIT (hftbacktest) is the most permissive.

### Gaps
- The GitHub API was not reachable from this session, so star counts come from cached page snapshots (Sep–Nov 2026) and may be slightly stale.
- Release dates and last-commit dates could not be confirmed for any repo.
- No stats were collected for hummingbot, ccxt, freqtrade or tardis-machine.
