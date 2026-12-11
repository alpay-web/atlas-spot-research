# Non-price data for crypto spot trading: on-chain, derivatives as spot signals, sentiment, macro/correlation, events

Scope note: research done 2026-12-11. The sandbox could not reach the live APIs (api.alternative.me, fapi.binance.com, CoinGecko, DefiLlama and Coin Metrics were all blocked by the proxy) or the GitHub API, so availability claims come from provider docs fetched via WebFetch and are not live-tested. About 20 tool calls were used.

## Q1. Which sources have documented predictive power for spot returns (intraday to multi-day), and which are mostly narrative?

### Takeaway
The best academic support is for **exchange flows**: changes in exchange reserves, and especially **USDT/stablecoin net inflows to exchanges** at intraday horizons. There is also evidence that **futures basis/carry predicts crash risk**, which is about the tails rather than the direction. **Raw funding rates, the Fear & Greed index, tweet sentiment and ETF flows** show weak or no directional predictive power over short horizons. ETF flows in particular follow price rather than lead it. Vendor "on-chain ML" claims (Glassnode's STH-SOPR and % entities in profit) are not reproducible from public information. Exchange-listing effects are real but short-lived and decay within one to two weeks.

### Cited Findings

**On-chain: exchange flows and reserves (strongest evidence)**
- Hoang & Baur, "Loaded for bear: Bitcoin private wallets, exchange reserves and prices", *Journal of Banking & Finance* vol. 144 (2022). Changes in exchange reserves are negatively related to both contemporaneous and future BTC returns. Inflows to exchanges signal more selling pressure and outflows signal less. Flows onto exchanges tend to *follow* large negative shocks and rising volatility. The abstract gives no horizon. — [RePEc/JBF](https://ideas.repec.org/a/eee/jbfina/v144y2022ics0378426622002023.html)
- Chi, Chu & Hao, "Return and Volatility Forecasting Using On-Chain Flows in Cryptocurrency Markets" (arXiv 2411.06327v2), using data from 2017 to 2023 at 1–6 hour intraday horizons:
  - USDT net inflows to exchanges *positively* predict BTC and ETH returns at several intraday intervals.
  - ETH net inflows *negatively* predict ETH returns at all intraday intervals.
  - BTC net inflows generally have **no** predictive power for BTC returns, except at the 4-hour horizon.
  - — [arXiv](https://arxiv.org/abs/2411.06327)
  - Caveat: the abstract's wording ("strongly predict") is looser than its detailed results.

**On-chain valuation metrics (MVRV, SOPR, NVT)**
- Glassnode (12 Feb 2024) trained an ML long-only BTC model and ranked features by SHAP. The top features were **% entities in profit** and **STH-SOPR**. No horizon, Sharpe ratio or return figures are given in the text. Glassnode withholds the transformations and states that "the direct application of these base metrics alone does not replicate the outcomes". Live results are Enterprise-only. — [Glassnode Insights](https://research.glassnode.com/the-predictive-power-of-glassnode-data/)
- I found no peer-reviewed out-of-sample test of MVRV or NVT as short-horizon (intraday to multi-day) spot predictors. These metrics are mostly used as cycle-level (months) regime gauges. See Gaps.

**Derivatives used as spot signals**
- BitMEX Research tested 524 XBTUSD funding periods from March 2017 onward and found raw funding has **no significant predictive power** for the next 8-hour return. Extreme funding used as a contrarian signal at ±1σ/±2σ (σ = 17.13 bps) gave directional hit rates of 44–53%, roughly coin-flip:

  | Funding band | n | Hit rate |
  |---|---|---|
  | −2σ | 21 | 47.6% |
  | −1σ | 62 | 53.2% |
  | +1σ | 81 | 45.7% |
  | +2σ | 36 | 44.4% |

  Profit came mainly from *collecting funding*, not from the price move. The sample is small. — [BitMEX blog](https://www.bitmex.com/blog/xbtusd-funding-mean-reversion-strategy)
- Schmeling, Schrimpf & Todorov, "Crypto carry", BIS WP 1087 (April 2023):
  - The futures–spot basis (carry) averages more than 10% p.a. and can reach 60% p.a.
  - Carry is driven by a convenience yield that reflects trend-chasing by small investors seeking leveraged upside, plus scarce arbitrage capital.
  - **High carry predicts future price crashes.** Rising carry goes with rising crash-insurance prices.
  - Liquidations and margin spikes occur during drawdowns.
  - — [BIS](https://www.bis.org/publ/work1087.htm)
  - Implication: basis and funding are useful as a **crowding/crash-risk filter** rather than a directional entry signal.
- Other items seen but not verified (search results only): K33 Research argued that persistently negative perp funding marks bottoms ([The Block](https://www.theblock.co/amp/post/315831/perp-signal-bitcoin-bottom-bullish-year-end-k33)), and there is an arXiv paper on funding-rate modelling ([arXiv 1912.03270](https://www.arxiv.org/abs/1912.03270)). Both are sell-side or unverified, so give them low weight.

**Sentiment**
- Jeleskovic & Mackay (arXiv 2401.00603, Dec 2023) studied informative tweets from "foundation channels":
  - These tweets were followed by statistically significant return increases within 15 minutes, strongest in the first 3 minutes.
  - **Sentiment itself had no discernible impact.** Tweet quality and volume mattered more.
  - A simple trading algorithm's benefit was **not statistically significant**.
  - — [arXiv](https://arxiv.org/abs/2401.00603v1)
- Fear & Greed index (alternative.me) composition:
  - Volatility 25%, Momentum/Volume 25%, Social Media 15%, Surveys 15% (paused), Dominance 10%, Google Trends 10%.
  - It covers BTC only.
  - — [alternative.me](https://alternative.me/crypto/fear-and-greed-index/)
  - Inference: the index is built largely from past price and volatility, so it is mechanically lagging and partly redundant with price features.
- A peer-reviewed F&G study exists in *Review of Behavioral Finance* (doi 10.1108/RBF-08-2023-0224), but the page was captcha-blocked and its findings were not verified. — [Emerald](https://emerald.com/insight/content/doi/10.1108/RBF-08-2023-0224)
- Sentiment/LASSO-VAR forecasting papers were found but not read: [arXiv 2210.00883](https://arxiv.org/pdf/2210.00883) and [Guidolin & Ionta 2026](https://iris.unibocconi.it/retrieve/ca0d5636-301d-4177-b28c-1e88a6b6cdb1/Guidolin%20and%20Ionta%20JIFMIM%202026.pdf).
- Liu & Tsyvinski, "Risks and Returns of Cryptocurrency", *Review of Financial Studies* 34(6):2689–2727 (2021). — [RePEc](https://econpapers.repec.org/RePEc:oup:rfinst:v:34:y:2021:i:6:p:2689-2727.); [SSRN](https://papers.ssrn.com/abstract=3226806). The abstract could not be fetched (the NBER site was down). From background knowledge, not verified this session: the paper reports that crypto momentum and investor-attention proxies (Google searches, Twitter post counts) predict returns at daily to weekly horizons, while stock-market factors and macro factors do not explain them. Treat this as unverified.

**Macro / ETF flows**
- DWF Labs (reported 22 Oct 2026) studied 694 trading days of US spot BTC ETF flows from January 2024:
  - Daily flows correlate **0.54 with price change over the prior 5 sessions** but only **0.03 with the next 5 days**. Flows follow price rather than predict it.
  - There were outflows in 7 of 8 drawdowns of 15% or more, and inflows in all 9 rallies of that size.
  - — [Cointelegraph](https://cointelegraph.com/news/bitcoin-etf-flows-follow-price-trends-dwf-labs)
  - Note: this is an industry (market-maker) report, not peer-reviewed.
- No sources on DXY, rates or Nasdaq lead-lag predictive power were fetched. See Gaps.

**Listing events**
- Li, Luo, Wang & Wei, "Cryptocurrency Exchange Listings" (AFT 2025):
  - Listings on Coinbase and Binance show positive short-run abnormal returns, significantly larger on Coinbase.
  - Binance-listed tokens backed by Binance's own venture arm tend to have weaker fundamentals.
  - Across 80 exchanges, stricter regulation is linked to higher listing returns.
  - — [Dagstuhl LIPIcs](https://drops.dagstuhl.de/storage/00lipics/lipics-vol354-aft2025/html/LIPIcs.AFT.2025.11/LIPIcs.AFT.2025.11.html)
- The TIE (2026) studied 1,844 listing events across Binance, Coinbase, OKX, Bybit, Kraken, Upbit and Bithumb from January 2023 to June 2026:
  - Prices show a pre-listing run-up, a modest bump, and then **mean-revert within about 1–2 weeks** (BTC-adjusted D+1, D+7 and D+14).
  - **No exchange consistently delivers a better BTC-adjusted return.**
  - Bybit shows the largest post-listing volume lift.
  - — [The TIE](https://www.thetie.io/insights/what-does-an-exchange-listing-actually-deliver-in-2026)
  - Coverage of the "Binance effect" fading appears in other outlets but was not verified: [Cointelegraph](https://cointelegraph.com/news/crypto-exchange-listing-conundrum-continues-why-newly-listed-tokens-crash) and [CMC](https://coinmarketcap.com/community/post/355395210).

### Inferences

**Ranking of evidence for spot signals at intraday to multi-day horizons**
1. Exchange stablecoin and asset netflows: peer-reviewed or arXiv evidence at intraday horizons, though BTC's own flows are weak.
2. Listing announcements: event alpha that is fast and decays within about 2 weeks, so it is hard to capture after the announcement.
3. Basis/funding extremes as a crash-risk and crowding filter: the BIS evidence supports risk management rather than direction.
4. Tweet volume and attention spikes: minute-level effects that are not clearly tradable.

**Mostly narrative at short horizons**
- Raw funding as a direction signal
- The Fear & Greed index (built from lagging price inputs)
- NLP sentiment polarity
- ETF flows (they lag price)
- MVRV, NVT and SOPR (cycle-scale tools; vendor ML claims are not reproducible)

**Practical design for spot trading**
- Use derivatives and sentiment data as **regime and risk filters**: reduce exposure when funding, basis and open interest are extreme and crowded.
- Use stablecoin exchange inflows and exchange reserves as **slow-to-medium tilt features**.
- Validate every feature with walk-forward out-of-sample tests, because published effects are small and not stable over time.

### Gaps
- No verified peer-reviewed results on open interest, liquidations or the long/short ratio as spot return predictors.
- No verified studies on DXY, rates or Nasdaq correlation, BTC dominance or alt beta as short-horizon predictors.
- No verified studies on the price impact of token unlocks. Industry reports exist (e.g. Keyrock/Tokenomist), but none were fetched.
- The F&G peer-reviewed study (RBF) and Liu & Tsyvinski findings could not be read directly.
- Whale-transaction alerts (e.g. Whale Alert) have no verified predictive evidence.

## Q2. Which data are available free, ideally with no API key?

### Takeaway
Binance USDⓈ-M futures market-data endpoints are free and mostly need no key, but the ratio, open-interest and basis statistics keep only about **30 days of history**, so you must store them yourself. alternative.me's F&G API is free, with an attribution requirement. Glassnode has **no free API**: access needs a paid plan and a key. Coin Metrics Community (free, keyless) and DefiLlama stablecoins (free, keyless) are commonly used, but this session could not verify their terms (the Coin Metrics docs redirected to a login page).

### Cited Findings
- Binance USDⓈ-M futures market-data endpoints (none needs an API key, except the two Top Trader ratios, which the docs list with the `X-MBX-APIKEY` header):

  | Endpoint | Path | Weight | History |
  |---|---|---|---|
  | Open interest stats | `/futures/data/openInterestHist` | 0 | latest 1 month |
  | Basis | `/futures/data/basis` | 0 | latest 30 days |
  | Global long/short account ratio | `/futures/data/globalLongShortAccountRatio` | 0 | latest 30 days |
  | Taker buy/sell volume | `/futures/data/takerlongshortRatio` | 0 | latest 30 days |
  | Top trader long/short position ratio | `/futures/data/topLongShortPositionRatio` | 0 | latest 30 days |
  | Top trader long/short account ratio | `/futures/data/topLongShortAccountRatio` | not stated | latest 30 days |
  | Aggregate trades | `/fapi/v1/aggTrades` | 20 | past 48 hours, windows under 1 hour |

  - Periods run from 5m to 12h, and the docs truncate one further period value.
  - — [Binance developer docs](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Open-Interest-Statistics)
  - The docs page fetched did not show the funding-rate history endpoint (`/fapi/v1/fundingRate`), so this session did not confirm its key requirement or depth. It is commonly used keyless.
- alternative.me Fear & Greed:
  - Endpoint: `GET https://api.alternative.me/fng/` with params `limit`, `format` (json/csv) and `date_format`.
  - Commercial use is allowed if the source attribution is shown next to the data.
  - The page does not say whether a key is needed. In practice the API is keyless, but this was not live-tested.
  - — [alternative.me](https://alternative.me/crypto/fear-and-greed-index/)
- Glassnode API:
  - The full API requires a **Professional** subscription.
  - The **Advanced** tier gets a "Light API" with `1d` resolution only, 14 days of history, 50 calls per day and no bulk endpoints.
  - Both need a key generated in Glassnode Studio, and requests use credits.
  - — [Glassnode docs](https://docs.glassnode.com/basic-api/api)
- CryptoQuant publishes exchange-flow charts, such as all-stablecoin (ERC20) exchange netflow. — [CryptoQuant](https://cryptoquant.com/asset/stablecoin/chart/exchange-flows/exchange-netflow-total). API pricing was not verified.
- Coin Metrics offers a "Community API", but its docs now redirect to a Talos login page (`kb.talostrading.com`), which suggests Coin Metrics docs moved under Talos. Terms were not verified. — [redirect observed](https://docs.coinmetrics.io/access-our-data/community-api)

### Inferences
- A practical free stack:
  - Binance futures public endpoints for funding, OI, basis and L/S ratios. Poll and store them continuously because history is about 30 days.
  - alternative.me for F&G.
  - DefiLlama for stablecoin supply.
  - CoinGecko public/demo for BTC dominance and market caps.
  - Coin Metrics Community for MVRV and similar metrics.
  - yfinance or FRED for DXY, Nasdaq and rates.
  - pytrends for Google Trends (unofficial and often rate-limited).
- These hosts are inferred, not verified this session: DefiLlama, CoinGecko and Coin Metrics availability and terms should be confirmed.
- Long funding-rate history is free from Binance's own funding-rate endpoint, which pages back to listing. Long OI and L/S history requires paid vendors such as Coinglass, Laevitas, Glassnode or CryptoQuant, or self-collection.

### Gaps
- Live checks of the keyless status and rate limits for alternative.me, Binance `fundingRate`, CoinGecko, DefiLlama and Coin Metrics were blocked by sandbox network policy.
- Pricing for Coinglass, CryptoQuant and Santiment free tiers was not fetched.

## Q3. Best GitHub repos and libraries for collecting and using these data

### Takeaway
Only ccxt was verified this session (via its GitHub page); the GitHub API was blocked. ccxt is the standard unified exchange library and also exposes funding rates, OI and similar data.

### Cited Findings
- **ccxt/ccxt**:
  - About 44.7k stars and 8.9k forks, MIT license.
  - Supports 104 exchanges, plus prediction markets (Polymarket, Kalshi, Limitless).
  - Available in JS/TS, Python, C#, PHP, Go, Java and Rust.
  - Has more than 101k commits; the latest commit date was not shown (page snapshot from 2026-11-05).
  - — [GitHub](https://github.com/ccxt/ccxt)

### Inferences
These candidates are listed from background knowledge and were **not verified** this session, so check stars and activity before citing:
- freqtrade/freqtrade: GPL-3, a bot with backtesting and a FreqAI ML feature pipeline.
- binance/binance-connector-python and the futures connector: official, MIT.
- man-c/pycoingecko: MIT, a CoinGecko wrapper.
- GeneralMills/pytrends: unofficial Google Trends; may be archived.
- ranaroussi/yfinance: Apache-2.0, for DXY, Nasdaq and ETF prices.
- coinmetrics/api-client-python.
- DefiLlama/defillama-server (and its API docs).
- hummingbot/hummingbot: Apache-2.0.
- jesse-ai/jesse.
- Snscrape-based Twitter scraping is largely broken since X's API changes. Reddit data via PRAW.

### Gaps
- Star counts, licenses and last-commit dates for every repo except ccxt (GitHub API access was blocked in this session).
