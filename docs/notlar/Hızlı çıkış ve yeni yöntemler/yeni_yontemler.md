# Short-horizon (minutes-to-days) crypto effects that could seed new long-only spot methods for Binance top-100 coins (2023-2026 evidence)

Scope note: about 30 tool calls covered lead-lag, intraday momentum/reversal, seasonality, liquidation cascades, stablecoin mints, listings, round numbers, spoofing, HAR-RV and Binance public streams. Several topics (spoofing, round-number returns, funding-settlement return drift, the "10am US-open drop", post-liquidation rebound magnitudes) returned no rigorous source with effect sizes. They are listed under Gaps and not invented. Some cited papers are older than 2023 but were the best primary source found. Their years are stated.

## Q1: Which effects show statistically robust, out-of-sample predictability at intraday horizons, and how large are they relative to ~0.2% round-trip costs?

### Takeaway
The strongest documented intraday predictability is (a) BTC leading small or illiquid altcoins by about 1 minute on Binance, and (b) volatility, volume and illiquidity seasonality together with volatility persistence (HAR-RV). Both are robust, but (a) is a tiny edge per trade. A ~0.2% round trip almost certainly kills it as a standalone strategy (the paper assumes a 0.02% fee), and (b) predicts risk, not direction. Directional intraday rules (session momentum/reversal) do not survive multiple-testing correction or realistic costs. Daily cross-sectional reversal is large in equal-weighted form but is weak or negative net of costs on Binance and in value-weighted form, and it partly needs shorting.

### Cited Findings
**BTC to altcoin lead-lag (1-minute)**
- Kurihara & Matsumoto, "Price Transmission from Bitcoin to Altcoins: High-Frequency Evidence and Implications for Trading Strategy", Asia-Pacific Financial Markets (2026), 1-minute Binance data. BTC leads small-cap altcoins. ETH and LTC react at lag 0 with no lagged response. Small caps (QKC, BIFI, CITY) peak in cross-correlation at about 1 minute after BTC. GNO and PIVX show a similar 1-minute lag. — [Kurihara & Matsumoto 2026](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/)
- Same paper: BTC returns Granger-cause every tested altcoin at 5% in both Bull and Bear regimes, and the reverse mostly fails. The VAR coefficient on 1-minute-lagged BTC is 0.1 or more for PIVX and QKC and 0.05 or less for the others. Lead-lag sensitivity correlates with log trade count (0.561 Bull, 0.483 Bear). — [Kurihara & Matsumoto 2026](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/)
- Same paper: a LightGBM lag strategy with an assumed **0.02% fee** beat buy-and-hold for small caps out of sample (e.g. Bear regime QKC 116% vs -9%, PIVX 69% vs -12%; Bull regime QKC 59% vs 7%). It did not help for ETH or LTC. The Sideways regime was weakest. Caveats: few assets, one exchange, short windows, and the edge may fade. — [Kurihara & Matsumoto 2026](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/)

**Intraday session momentum/reversal (time-series)**
- Wu & Pinsky (JRFM, Sept 2026), hourly Kraken BTC and ETH, 2016-2025, two 12-hour sessions and 25 rule combinations. Best BTC rule: reversal in both sessions (day starting 08:00 UTC). Best ETH rule: long overnight plus daytime reversal (day starting 05:00 UTC). The edges over buy-and-hold were **not statistically significant** (paired bootstrap), and Hansen's SPA test did not reject after searching 300 combinations. In the holdout (select 2016-2020, test 2021-2025), the ETH rule held but the BTC rule underperformed buy-and-hold. — [Wu & Pinsky 2026](https://www.mdpi.com/1911-8074/19/9/692)
- Same paper: at just 2 bps per unit of turnover, BTC terminal wealth fell from 95,015 (zero cost) to 21,258, against 20,212 for buy-and-hold. That is almost the whole edge gone at 2 bps, far below a 20 bp round trip. ETH wealth fell from 18.4M (0 bp) to 4.26M (2 bp). The authors conclude these are "asset-specific historical patterns, not a stable or readily implementable profit opportunity." — [Wu & Pinsky 2026](https://www.mdpi.com/1911-8074/19/9/692)

**Cross-sectional short-term reversal (daily) and trend (weekly)**
- Bianchi, Babiak & Dickerson (CERGE-EI WP 730, 2022), daily rebalancing at 00:00 UTC. Equal-weighted reversal earns about 2.2% per day gross, value-weighted about 0.6% per day. Low-volume conditioning raises the EW return to about 1.22% per day. Net of 30/40 bp costs, EW low-volume reversal is about 0.73% per day and significant. VW low-volume reversal is about 0.13% net and insignificant. **On Binance USDT pairs specifically, the net return is negative.** The strategy is long-short. — [Bianchi et al. 2022](https://www.cerge-ei.cz/pdf/wp/Wp730.pdf)
- Fieberg, Liedtke, Poddig, Walker & Zaremba, "A Trend Factor for the Cross Section of Cryptocurrency Returns", JFQA 60(7), Nov 2025. CTREND, built from 28 technical indicators with an elastic net and weekly rebalancing, gives a top-minus-bottom quintile spread of 3.87% per week (t = 5.19), Sharpe 1.94. Cost assumptions are 30 bp long and 40 bp short. This is weekly, not intraday, but it is a long-leg candidate horizon for a days-scale spot strategy. — [Fieberg et al. 2025, JFQA](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S0022109024000747)

**Volatility clustering / HAR-RV**
- arXiv 2507.22409 (July 2025), 5-minute Binance data, 6 cryptocurrencies, 2019-03 to 2025-03, last 300 days held out. Log-HAR-type models reach **out-of-sample R² of about 0.77** for realized volatility, while GARCH models are often negative. The best is Lasso-SA-Log-HAR-RS (R² 0.776 over 300 days). Simpler Log-HAR-RV is best at a 22-step horizon. Jump decomposition can add error at long horizons. Caveat: the author line on the page contains placeholder names. — [arXiv 2507.22409](https://arxiv.org/html/2507.22409v1)

**Stablecoin (USDT) mint signal**
- Saggu (arXiv 2501.05232, Jan 2025; earlier version in Finance Research Letters 2022), USDT data 2014-2021. BTC responds positively to USDT minting over **5-30 minute** windows, and the response starts to decline after 60 minutes. The response to mints and burns is asymmetric. The effect is larger when the mint coincides with positive sentiment and a Whale Alert tweet. The page gave no effect size in bps. — [Saggu 2025](https://ideas.repec.org/p/arx/papers/2501.05232.html)

**Listing shocks**
- Li, Luo, Wang & Wei (AFT 2025 extended abstract; SSRN 4715718). Listings on both Coinbase and Binance show positive short-term abnormal returns, and Coinbase's are significantly larger. Binance-listed tokens that Binance's venture arms invested in have weaker fundamentals. Across 80 exchanges, stricter regulation goes with higher short-term listing returns. Magnitudes and timing are not in the abstract. — [Li et al. 2025](https://drops.dagstuhl.de/storage/00lipics/lipics-vol354-aft2025/html/LIPIcs.AFT.2025.11/LIPIcs.AFT.2025.11.html)

### Inferences
- The BTC lead-lag at about 1 minute is real but is a fraction of a percent per move. With ~0.2% round-trip costs, as a market-taker it would be best used to **time or veto entries** in illiquid alts (e.g. delay a buy if BTC fell sharply in the last 1-3 minutes) rather than as a standalone signal. It does not pay for its own round trip.
- Directional time-of-day rules for BTC and ETH look like data-mining artefacts (they fail SPA and break at 2 bp). Do not build a strategy on them.
- Daily or weekly cross-sectional signals (trend/CTREND-style; reversal conditioned on low volume) are the only "return" effects with sizes large enough to exceed ~0.2%. Most evidence is long-short and equal-weighted, and the Binance-specific reversal result is negative net. A long-only, top-100, liquidity-weighted version must be re-tested before use.
- HAR-RV is highly forecastable (R² about 0.75 out of sample) and is best used for position sizing, stop distance, and "volatility breakout" regime gating, not as a direction signal.

### Gaps
- No 2023-2026 paper was found that quantifies **intraday cross-sectional momentum/reversal on Binance top-100 with costs of ~0.2% round trip**. Bianchi et al. is daily and pre-2023. I found no reliable study of a pure "volatility breakout" (e.g. Donchian or ATR) rule on crypto with costs and out-of-sample tests.
- Stablecoin mint effect sizes in bps are not given on the page. The data end in 2021 and may not hold in 2025-2026.
- Listing abnormal-return magnitudes and windows (minutes vs days) and post-listing drift were not available from the abstract. Delisting evidence was not found in an academic source.
- Round-number effects: only order-book **clustering** evidence was found (Han 2024, below), not return predictability at round prices.

## Q2: Which effects could serve as fast loss-avoidance filters?

### Takeaway
The best-supported filters are: (1) a BTC-move veto for small or illiquid alts (BTC leads by about 1 minute), (2) avoid trading during low-liquidity hours (East Asian night on Binance, weekends, around the top-of-hour and funding-time bursts at 00/08/16 UTC) or use HAR-RV regime gates, and (3) treat the first 30-60 minutes after a liquidation-cascade onset as "no entry", since nearly all forced selling happens then. Cascades themselves cannot be reliably predicted ahead of time.

### Cited Findings
**Liquidation cascades**
- Garcia Seuma (arXiv 2608.03616, Aug 2026), Binance USDT-M perps (22-30 symbols, 5-minute data, seven cascades 2022-2025) plus Hyperliquid fills. **87.8% of post-onset forced selling occurred in the first 30 minutes and 96.5% within one hour.** Total amplification was tracked over about 15.7 hours for October 2025 (the largest cascade on record). The branching ratio was about 0.1-0.2 (subcritical). The paper does **not** report rebound magnitudes. — [Garcia Seuma 2026a](https://arxiv.org/pdf/2608.03616)
- Same paper: no single early-warning indicator was reliable across events (the pre-onset branching rise was not significant vs placebo, Fisher p = 0.062), and no pre-cascade scalar graded severity. — [Garcia Seuma 2026a](https://arxiv.org/pdf/2608.03616)
- Garcia Seuma (arXiv 2607.27070, Jul 2026), seven BTCUSDT-perp cascades on Binance. No price, leverage or order-flow metric warned before all seven. Critical-slowing-down in price appeared in 5 of 7, missing the tariff-news events of Feb and Oct 2025. Taker-flow variance fell before all 6 events with data (4 below the 5th percentile of a 300-onset placebo), but it is a population-level precursor, not a per-crash alarm. — [CryptoSlate summary](https://cryptoslate.com/new-bitcoin-study-shows-the-strongest-recurring-liquidation-warning-signs-cannot-warn-of-an-individual-crash/); [arXiv 2607.27070](https://arxiv.org/abs/2607.27070)

**Liquidity and volatility seasonality (illiquid hours)**
- Hansen, Kim & Kimbrough, "Periodicity in Cryptocurrency Volatility and Liquidity" (arXiv 2109.12142; a search listing indicates publication in J. Financial Econometrics 22(1), 2024). BTC and ETH on Binance, Coinbase and Uniswap: volatility is high around 16 UTC and lowest near 5 UTC. Volume and volatility spike at 0h and 16h, with a smaller spike at 8h, which the authors link to perpetual funding times. **Binance relative illiquidity (Amihud) is about 30% higher during East Asian night.** Volatility bursts in the first minute of each hour, with medium bursts at :15, :30 and :45. Weekends, especially Saturday, have lower volatility and volume. — [Hansen et al. arXiv](https://arxiv.org/pdf/2109.12142); [RePEc listing](https://econpapers.repec.org/RePEc:oup:jfinec:v:22:y:2024:i:1:p:224-251.)
- MDPI JRFM 19(9):707 (2026), via CryptoSlate, 87,672 hourly Kraken XBT/USD observations 2016-2025. The 13:00-21:59 UTC window (37.5% of the day) carried **50.6% of BTC daily realized variance in 2022-2025** (38.4% in 2016-2018). The peak-volatility hour shifts from 14 to 15 UTC with US daylight saving, so it tracks the NY clock. On NYSE weekday holidays, the US-hours variance share falls from 55.7% to about 41.9%. The weekend/weekday volatility ratio fell from 0.96 (2016) to 0.60 (2024) and 0.64 (2025). The volume ratio was 0.43 (2024) and 0.46 (2025). The main structural break was Nov 2021, with no break at the Jan 2024 spot-ETF approval. ETH and XRP show rising US-hours shares. — [CryptoSlate on MDPI 19/9/707](https://cryptoslate.com/crypto-never-closes-but-bitcoin-ethereum-xrp-and-solana-now-move-on-wall-street-time/)
- Drexler, Guettler & Sun (Chicago Fed WP 2026-16). BTC's beta to US stocks became significantly positive around 2020. The late-regime Dow beta is 1.317 and the NASDAQ beta 0.428 (Bai-Perron, 30-minute returns during US hours). The paper's text and table are internally inconsistent on the size. — [Chicago Fed WP 2026-16](https://www.chicagofed.org/-/media/publications/working-papers/2026/wp2026-16.pdf?sc_lang=en)

**BTC-drop veto**
- BTC Granger-causes altcoins at the 1-minute horizon, and small or illiquid alts lag by about 1 minute. — [Kurihara & Matsumoto 2026](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/)

**Order-book walls / round numbers**
- Han (J. Behavioral & Experimental Finance 41, 2024), 10-minute order-book snapshots of 5 crypto assets on a US exchange (Jan-Aug 2020). Orders cluster at round prices (.00, .50), more so at higher price levels, with greater cumulative depth and farther from the best price. Far-from-best clustered quotes have a strong positive price impact, which the author reads as informative. — [Han 2024](https://ideas.repec.org/a/eee/beexfi/v41y2024ics221463502400008x.html)

### Inferences
- **Filter 1, BTC shock veto:** block new alt entries if BTC 1-5 minute return is below a threshold (e.g. a z-score from HAR or rolling vol). This is justified by the 1-minute lead. The edge is largest for low-trade-count alts, which in a top-100 universe means the bottom liquidity tier.
- **Filter 2, cascade cooldown:** when the `!forceOrder@arr` sell-side (long liquidation) notional across symbols spikes, block entries for about 30-60 minutes. The 87.8% / 96.5% figures show forced selling is front-loaded. Whether a post-cascade **rebound** is a profitable long entry is not documented with effect sizes in the sources found, so treat it as a hypothesis to backtest. Re-entry after the 60-minute mark is the more defensible design.
- **Filter 3, liquidity clock:** avoid market-taking during about 00-06 UTC on Binance (illiquidity about 30% higher in East Asian night), weekends (volume about 45% of weekday), the first minute of each hour, and the 00/08/16 UTC funding prints, where volatility spikes widen effective spreads. The US session (13-22 UTC) carries about half of daily variance, so breakout-style entries have more follow-through room but also more noise. Use HAR-RV forecasts to scale stops rather than a fixed %.
- Cascades are not predictable ex ante, so filters must be **reactive** (fast detection) rather than predictive.
- The US equity beta (Dow beta about 1.3 post-2020, with inconsistencies) suggests a US-index drop at the 13:30/14:30 UTC open could be used as a veto like the BTC one. This needs an external equities feed, and no paper found tested it as a trading filter.

### Gaps
- No academic source found with **post-liquidation-cascade rebound** magnitudes or win rates, for BTC or alts.
- No rigorous 2023-2026 study found on the "BTC drops around the US open / 10am ET" claim. Only press coverage turned up in search, and it was not fetched or verified.
- No direction-of-return study of **funding-settlement times** (e.g. drift before or after 00/08/16 UTC) with costs was found. Only volume and volatility spikes are documented.
- **Spoofing / order-book walls:** arXiv 2504.15908 ("Learning the Spoofability of Limit Order Books...") and a GRU spoofing-detection paper (arXiv 2110.03687) exist but were not read. I found no study quantifying returns after crypto "walls" appear or vanish, so this is unsupported as a signal.
- Day-of-week **return** (not volatility) effects robust in 2023-2026 were not found.

## Q3: Which data are freely available from Binance public endpoints to compute these live?

### Takeaway
Nearly all of the inputs above can be computed live from Binance public websocket streams with no API key. Spot klines and trades give the BTC lead-lag veto, HAR-RV and seasonality. The futures `!forceOrder@arr` stream gives the cascade detector, with a known sampling limitation. `!markPrice@arr@1s` gives funding rates and next funding time. Stablecoin mint data are not on Binance.

### Cited Findings
- `!forceOrder@arr` (USDT-M futures, all-market liquidations) updates every 1000 ms. **For each symbol, only the largest liquidation within each 1000 ms window is pushed**, and nothing is sent if there was none. The payload includes symbol, side, type, time in force, quantities, prices, status and trade time. `{symbol}@forceOrder` has the same limit for one symbol. — [Binance USDⓈ-M Futures WS docs](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/All-Market-Liquidation-Order-Streams)
- `{symbol}@markPrice@1s` and `!markPrice@arr@1s` (or 3s) carry the mark price, index price, funding rate and **next funding time**. — [Binance docs](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/All-Market-Liquidation-Order-Streams)
- `{symbol}@aggTrade` (100 ms; excludes insurance-fund and ADL trades), `{symbol}@kline_{interval}` (250 ms updates), and `!ticker@arr` / `!miniTicker@arr` (1000 ms, changed tickers only) are public. — [Binance docs](https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-market-streams/All-Market-Liquidation-Order-Streams)
- The papers above built their signals from Binance 1-minute klines (lead-lag), 5-minute klines (HAR-RV; cascade panels) and 5-minute derivatives metrics (open interest, taker buy/sell, positioning). — [Kurihara & Matsumoto 2026](https://t2r2.star.titech.ac.jp/rrws/file/CTT100941776/ATD100000413/); [arXiv 2507.22409](https://arxiv.org/html/2507.22409v1); [CryptoSlate on 2607.27070](https://cryptoslate.com/new-bitcoin-study-shows-the-strongest-recurring-liquidation-warning-signs-cannot-warn-of-an-individual-crash/)

### Inferences
- Because forceOrder is **sampled** (largest per symbol per second), summed notional understates true liquidations in a cascade. Use it as a relative intensity index (z-score vs. a rolling baseline, counting symbols with liquidations in the last N seconds) rather than as an absolute volume.
- Signal mapping: BTC veto = spot `btcusdt@kline_1m` or `aggTrade`. HAR-RV = 5-minute klines (REST history plus stream). Seasonality = a UTC clock. Cascade = `!forceOrder@arr` plus open interest (futures REST `openInterest` / `futures/data` stats; not verified in this session). Funding clock = `!markPrice@arr@1s`. Order-book walls = spot `depth` streams (not verified here, and no supporting evidence).
- USDT mint and burn events come from on-chain data or Whale Alert, not Binance. They need an external, free on-chain source.

### Gaps
- I did not verify spot-market depth-stream limits or the futures `openInterestHist` / `takerlongshortRatio` REST endpoint limits in this session.
- I did not fetch Binance's announcements API or feed for listing and delisting detection, so the latency and availability of such a feed are unverified.
