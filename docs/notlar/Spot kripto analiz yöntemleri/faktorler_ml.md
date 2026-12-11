# Systematic and ML strategies for crypto SPOT trading (top-100 Binance-like universe): factors, stat-arb, regimes, ML, labelling, tooling

Research date: 2026-12-11. GitHub star counts come from cached GitHub page fetches dated Oct–Dec 2026. The GitHub API was not reachable from this session, so licence and activity data is partial.

## Q1. Which factors have the strongest out-of-sample evidence in crypto, at which rebalancing horizons, and do they survive transaction costs?

### Takeaway
The best-documented cross-sectional factors are **market, size and momentum**, from Liu, Tsyvinski & Wu (LTW, Journal of Finance 2022). A newer weekly **technical "trend" factor (CTREND)** subsumes LTW momentum and survives about 30–40 bp costs, including within the largest 100 coins. Both are documented mainly as **long-short** portfolios. For a long-only spot trader, the most robust evidence is for **time-series momentum / trend-following** on the market or on large coins (look-back about 1–4 weeks, hold about 1–14 days). The return comes mostly from avoiding drawdowns. Daily short-term reversal is real but sits mostly in illiquid small coins. Among the very largest coins the daily effect flips to momentum.

### Cited Findings
**LTW, "Common Risk Factors in Cryptocurrency"**
- Of 25 candidate factors, three explain most of the cross-section of expected crypto returns: cryptocurrency market, size and momentum. The sample is coins with market cap above $1M, growing from 109 coins (2014) to 1,583 (2018). — [Alpha Architect summary](https://alphaarchitect.com/factors-investing-in-cryptocurrency/); published in J. Finance 77(2):1133–1177 — [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177); [NBER w25882](https://www.nber.org/papers/w25882); [Cowles PDF](https://cowles.yale.edu/sites/default/files/2022-10/LiuTsyvinskiWu2019%20COMMON%20RISK%20FACTORS.pdf)
- The summary I could access does not cover horizons, return magnitudes, transaction costs, out-of-sample tests or shorting constraints. See Gaps. — [Alpha Architect](https://alphaarchitect.com/factors-investing-in-cryptocurrency/)

**Trend factor, Fieberg, Liedtke, Poddig, Walker & Zaremba (JFQA)**
- Sample: about 3,244 coins, Apr 2015–May 2022, 423 weekly observations. Coins under $1M market cap are excluded.
- Construction: 28 technical indicators (momentum oscillators, moving averages, volume and volatility measures) are combined by a cross-sectional combined elastic net. It uses a rolling 52-week window with ranked inputs.
- Returns: value-weighted top-minus-bottom quintile, rebalanced weekly, earns **3.87%/week (t = 5.19), annualised Sharpe 1.94**.
- Costs: weekly turnover is about 68%. With 30 bp on longs and 40 bp on shorts, net returns are **2.90%–2.35%/week**, and the breakeven cost is about 1.41%. **Returns on the largest 100 coins stay significant after costs.**
- Robustness: the median out-of-sample Sharpe across 53,920 research-design variants is 1.34.
- Relation to LTW: weekly alpha vs the LTW 3-factor model is 2.62%. A CMKT + CSMB + CTREND model prices anomalies better than LTW, so CTREND could replace LTW momentum.
- Only long-short results are reported. There is **no long-only analysis**.
- — [JFQA PDF](https://jfqa.org/wp-content/uploads/2024/09/24955-trend-factor-cross-section-crypto-returns.pdf); [Cambridge page](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/trend-factor-for-the-cross-section-of-cryptocurrency-returns/4C1509ACBA33D5DCAF0AC24379148178)

**Short-term reversal vs momentum and liquidity, Zaremba, Bilgin, Long, Mercik & Szczygielski (IRFA 2021)**
- Across more than 3,600 coins (daily data), coins with a low last-day return significantly outperform those with a high last-day return. Other predictors do not explain this away.
- The reversal is attributed to the **illiquidity** of most coins.
- **The largest, most tradeable coins show daily momentum instead of reversal.**
- — [IDEAS/RePEc](https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002349.html)

**Time-series vs cross-sectional momentum, Han, Kang & Ryu (Sungkyunkwan)**
- Data: CoinMarketCap daily, Dec 2013–Aug 2023. Filters are $1M market cap and $1M daily volume, with stablecoins excluded.
- **Time-series momentum is strong.**
  - A long-only market-timing rule (buy when the look-back return is in the top tercile) works best with a **28-day look-back and 5-day hold: Sharpe 1.51 after 15 bp costs vs 0.85 for the market**. The edge comes mostly from lower downside risk.
  - It works best with 7–28-day look-backs and 1–14-day holds. Trends persist for about 30–40 days.
  - "Time-series momentum is almost non-existent when the market is bearish."
- **Cross-sectional momentum is weak.**
  - Full-universe regressions mostly show reversal. Momentum appears only among the top 5% of coins at short horizons.
  - The best cross-sectional strategy has Sharpe 1.28 vs 1.01 for the market.
- Long vs short legs:
  - **Long-only beats long-short** on Sharpe in cross-section.
  - The short leg suffers jump risk.
  - Short-only TSMOM portfolios mostly lost money.
- The authors call 15 bp "perhaps near the lower limit of actual costs".
- — [Han, Kang & Ryu PDF](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)

**Other related literature (found in search, not fetched)**
- Cryptocurrency factor momentum — [ICM repository](https://open.icm.edu.pl/items/d9f44e22-0614-4db8-8585-6dcba8906bb5)
- Trading volume and liquidity provision — [Riksbank WP 413](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf)
- Survey "Cryptocurrency as an investable asset class" — [arXiv 2510.14435](https://arxiv.org/pdf/2510.14435)

### Inferences
- **Universe.** For a top-100 Binance spot universe, the useful signals are weekly multi-indicator trend/momentum ranks (CTREND-style) and time-series trend filters. Daily reversal is mostly an illiquid small-cap effect that a top-100 universe largely excludes. For large coins the daily effect flips to momentum.
- **Long-only adaptation.** Long-only spot trading can only harvest the long leg. Two pieces of evidence suggest this is acceptable in crypto, unlike in equities: Han et al. find long-only beats long-short, and Cakici et al. (Q2) find that ML alphas come from the long leg.
- **Costs.** Weekly rebalancing with about 68% turnover at 30 bp survives (breakeven about 1.4%). Daily rebalancing is much more cost-sensitive. Binance spot taker fees are about 7.5–10 bp plus spread and impact on alts, so cost assumptions of 15–40 bp per side are realistic.
- **Size.** In a top-100 universe the size premium is mostly truncated. The LTW size effect is driven by small coins that are not on the list or are hard to trade.

### Gaps
- I could not retrieve LTW's own numbers (weekly long-short returns of size and momentum, Sharpe ratios, cost analysis). The NBER page was down, and the Cowles PDF was found but not fetched. From memory, LTW use weekly rebalancing and 1–4-week momentum look-backs, but I could not verify this here.
- Volatility / idiosyncratic-volatility, volume / turnover and **on-chain "value" factors** (NVT, MVRV, active addresses): no primary evidence on out-of-sample performance after costs was retrieved. Treat as unverified.
- Breakout (Donchian/channel) strategies on crypto: no dedicated peer-reviewed source retrieved. The closest evidence is the TSMOM results above.

## Q2. What does the evidence say about ML return prediction in crypto vs simple baselines?

### Takeaway
Cross-sectional ML (rank or sort coins on many characteristics) shows economically large, cost-robust gains. However, the gains come from a few simple characteristics, complex models add little, and the alpha sits in small, illiquid coins. Univariate price forecasting with LSTM/Transformer/XGBoost often fails to beat naive random-walk baselines. LLM trading agents have so far shown **no directional edge** in live tests. Reinforcement learning and regime-aware deep models rarely show significant out-of-sample improvement.

### Cited Findings
**Cross-sectional ML, Cakici, Shahzad, Będowska-Sójka & Zaremba (IRFA 2024, vol. 94, 103244)**
- All ML methods produced substantial economic gains, unlike in other asset classes, and **added complexity brought only limited extra benefit**.
- Predictability comes mainly from **market price, past alpha, illiquidity and momentum**.
- Abnormal returns **come from the long leg** and persist over time.
- Most strategies stay profitable after trading costs despite high turnover.
- **Caveat:** the alphas are concentrated in hard-to-trade small, illiquid, volatile coins and depend on capturing their extreme returns.
- — [ICM repository record](https://open.icm.edu.pl/items/7566337e-2e7e-40e7-86da-413d57c313b0)

**Long-only rank-prediction networks, Yang (arXiv 2512.08124, 2025)**
- Setup: 10 large coins, May 2020–Nov 2023.
- Traditional online portfolio-selection methods mostly failed to beat a uniform constant-rebalanced portfolio (UCRP).
- The best MLP (rank-squared target) reaches **Sharpe 1.01, 64% annual return, IR 0.94**. Most ML variants sit at Sharpe 0.86–0.94, and some XGBoost variants fall below UCRP.
- At 0.15% cost the best model's information ratio drops from **0.94 to 0.13**.
- Max drawdown is about 77%.
- The backtest is a single period, not a held-out validation.
- — [arXiv 2512.08124](https://arxiv.org/pdf/2512.08124v1)

**Univariate forecasting vs naive baselines (arXiv 2502.09079)**
- Data: BTC, ETH, BNB, LTC, XRP daily, 2020–2023, at 1-, 7- and 30-day horizons.
- **Naive drift / seasonal baselines matched or beat most models.**
- ARIMA, ETS and TBATS were not significantly better than naive. RandomForest and XGBoost underperformed naive.
- Vanilla RNN and LSTM did poorly (MAPE near 99% in some BTC and ETH runs). NBEATS was competitive but not consistently better.
- Conclusion: univariate crypto forecasting is "essentially comparable to pure noise forecasting".
- — [arXiv 2502.09079](https://arxiv.org/pdf/2502.09079)
- Other deep-learning reviews found in search (not fetched): [arXiv 2405.11431](https://arxiv.org/html/2405.11431v2); [arXiv 2512.04099](https://arxiv.org/html/2512.04099v1)

**LLM agents**
- Agent Market Arena (live crypto and stock benchmark; GPT-4o/4.1, Claude 3.5-haiku / Sonnet 4, Gemini 2.0-flash). Agent framework design drove behaviour more than the choice of LLM backbone. The abstract gives no buy-and-hold comparison. — [arXiv 2510.11695](https://arxiv.org/abs/2510.11695)
- DXRG six-month production record (arXiv 2609.05663, Sep 2026; an industry author group, not peer-reviewed):
  - Fleets: 3,505 Qwen3-235B vaults trading Base memecoins, and about 500–600 agents on Hyperliquid perps (mostly paper accounts).
  - **"No directional edge in either fleet."**
  - Memecoin vaults: median true return 0.49x, with 16% of vaults profitable.
  - Perp agents vs retail: 41% win rate vs 50% for retail, 15% of agents net-positive vs 53% of retail accounts, about −$217K cumulative P&L at 5.5 bp.
  - Agents ignored volatility in sizing (median 5x leverage). A fixed 2%/4% stop/target bracket added about 39 bp per position.
  - Three frontier models were statistically indistinguishable in decision quality.
  - — [arXiv 2609.05663](https://arxiv.org/pdf/2609.05663)
- LiveTradeBench, another live LLM benchmark (found, not fetched). — [arXiv 2511.03628](https://arxiv.org/html/2511.03628v1)

**Reinforcement learning with regime inputs**
- Agakishiev, Härdle et al. (Digital Finance 2025) use PPO on the CRIX index with LSTM regime probabilities.
- The out-of-sample improvement over a no-regime RL agent was "rather insignificant", and "an improvement could not be detected".
- No transaction costs and no buy-and-hold comparison.
- — [Springer, Digital Finance](https://link.springer.com/article/10.1007/s42521-024-00123-2)

**Labelling (López de Prado) and meta-labelling**
- Meta-labelling was introduced in *Advances in Financial Machine Learning* (2018). A primary model sets the side, a secondary classifier estimates the probability that the signal is profitable (filtering false positives), and a sizing step maps that probability to position size.
  - It is "designed to improve precision without sacrificing recall".
  - Key papers: Joubert (2022) JFDS 4(3); Meyer, Joubert & Alfeus (2022) JFDS 4(4); Meyer, Barziy & Joubert (2023) JFDS 5(2).
  - **Reported gains are mostly from synthetic data and simulations.**
  - — [Wikipedia: Meta-Labeling](https://en.wikipedia.org/wiki/Meta-Labeling); Hudson & Thames notes: [toy example](https://hudsonthames.org/meta-labeling-a-toy-example/), [does meta-labeling add to signal efficacy](https://hudsonthames.org/does-meta-labeling-add-to-signal-efficacy/)
- Critique (practitioner, QuantConnect forum):
  - The meta-model uses the same features ("squeeze the same orange twice").
  - In the author's grid search, the meta-model version had a **lower average Sharpe** and a wider spread of outcomes than a single model.
  - Commenters reply that it helps most when the primary model is simple or discretionary and the secondary model is a different type.
  - — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/14706/why-meta-labeling-is-not-a-silver-bullet/)
- Jesse has built-in meta-labelling research docs. — [Jesse docs](https://docs.jesse.trade/docs/research/ml/meta-labeling)
- Crypto triple-barrier / meta-labelling papers found but not successfully fetched:
  - [arXiv 2411.12753](https://arxiv.org/html/2411.12753v2)
  - [Financial Innovation s40854-025-00866-w](https://link.springer.com/article/10.1186/s40854-025-00866-w)
  - [MDPI Mathematics 12(5):780](https://mdpi.com/2227-7390/12/5/780)
  - [arXiv 2404.01866, supervised autoencoder MLP with triple-barrier](https://arxiv.org/html/2404.01866v2)

**Pairs trading / cointegration (stat-arb)**
- Tadi & Kortchemski: dynamic cointegration (Engle-Granger / Johansen, OU half-life) on **BitMEX minute data**, 2018–19.
  - Results: reported to beat buy-and-hold with low drawdown.
  - Costs: taker 7.5 bp, maker −2.5 bp rebate, plus funding.
  - **It requires shorting, using futures and perpetuals.**
  - — [arXiv 2109.10662](https://ar5iv.labs.arxiv.org/html/2109.10662)
- Others found, not fetched:
  - [copula-based cointegrated pairs, arXiv 2305.06961](https://ar5iv.labs.arxiv.org/html/2305.06961)
  - [RL pair trading, arXiv 2407.16103](https://arxiv.org/pdf/2407.16103)
  - [Financial Innovation s40854-024-00702-7](https://link.springer.com/article/10.1186/s40854-024-00702-7)

### Inferences
- **Recommended ML approach.** Predict **cross-sectional ranks** at a weekly horizon with gradient boosting or a regularised linear model on a few robust features (momentum / trend indicators, illiquidity, past alpha, volume), and compare against a simple momentum-rank baseline. Raw-price LSTM/Transformer forecasting has weak evidence.
- **Expect most published ML alpha to shrink** in a top-100 universe, because it is concentrated in small, illiquid coins (Cakici et al.).
- **Pairs trading needs a short leg.** Classic pairs / stat-arb is not natively possible on long-only spot. Partial workarounds: rotate between the two legs (hold the undervalued leg vs USDT), or trade a single-asset mean reversion of a ratio. These are not evidenced in the sources retrieved.
- **Meta-labelling and triple-barrier** are best used as a trade filter and position sizer on top of a simple rule-based primary signal (e.g. trend breakout). Robust evidence that they add value after costs in crypto is lacking.
- **Treat LLM agents as research tools only.** The best live evidence (2025–26) shows no edge and poor risk control. The cheap fix of fixed stop/target brackets shows that rule-based risk management mattered more than the LLM.

### Gaps
- No retrieved peer-reviewed head-to-head of XGBoost/LightGBM vs momentum baseline on a top-100 Binance universe with realistic costs.
- I could not fetch the crypto triple-barrier papers for numbers.
- No independent replication found for Transformer-based cross-sectional crypto models.

## Q3. How do practitioners do regime detection, and does it improve results?

### Takeaway
Common approaches:
- HMM or Markov-switching models on returns and volatility (2–3 states)
- GARCH / realised-volatility thresholds
- Trend filters (price vs long moving average, or the sign of the past 1–4-week return)
- LSTM regime classifiers

The most practically supported "regime filter" for long-only spot is simple time-series momentum: be in the market only when the past 1–4-week return is strong. It raised Sharpe from 0.85 to 1.51 after 15 bp costs, mainly by avoiding bear markets. Sophisticated regime models (LSTM/HMM plus RL) show no significant out-of-sample improvement in the papers retrieved.

### Cited Findings
- The long-only TSMOM timing rule (28-day look-back, 5-day hold) gives Sharpe 1.51 after costs vs 0.85 for the market, mostly through lower downside risk. TSMOM "is almost non-existent when the market is bearish". — [Han, Kang & Ryu](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)
- An LSTM three-regime classifier (low volatility / high volatility / distress) feeding PPO agents, compared with ARMA-GARCH, gave an out-of-sample improvement over a no-regime agent that was "rather insignificant", with no costs modelled. — [Agakishiev et al., Digital Finance 2025](https://link.springer.com/article/10.1007/s42521-024-00123-2)
- Bayesian HMM predictability of cryptocurrencies (found, not fetched). — [arXiv 2011.03741](https://arxiv.org/pdf/2011.03741.pdf)
- Other regime-switching crypto papers (found, not fetched): [Springer s42521-023-00085-x](https://link.springer.com/article/10.1007/s42521-023-00085-x); [MPRA 90682](https://mpra.ub.uni-muenchen.de/90682/1/MPRA_paper_90682.pdf); [arXiv 2407.15236](https://arxiv.org/html/2407.15236v1)
- In the LLM-agent production study, volatility-blind sizing (5x leverage in all volatility bands) was a main failure mode. This indirectly supports volatility-regime-based sizing. — [arXiv 2609.05663](https://arxiv.org/pdf/2609.05663)

### Inferences
- For long-only spot, a regime layer matters because the cross-sectional long leg is still exposed to market beta, and crypto drawdowns of 70–80% are common (the best ML model in Yang 2025 had about 77% max drawdown). Two practical tools:
  - **Market-level trend filter.** Hold BTC or the basket above a moving average or with positive 1–4-week momentum; otherwise hold USDT.
  - **Volatility-targeted sizing.**
- HMM state labels are often unstable and get revised when re-estimated (a known pitfall; not sourced here). Use filtered (not smoothed) probabilities in backtests to avoid look-ahead.

### Gaps
- No retrieved out-of-sample, after-cost study directly comparing HMM regime filters with a simple moving-average filter on crypto.

## Q4. Best GitHub repos (stars, licence, activity)

### Takeaway
- **Spot bot with ML:** freqtrade (+FreqAI) is the dominant open-source crypto spot bot with built-in ML (including RL).
- **ML research platforms:** qlib (MIT) is the strongest, with RD-Agent for automated factor mining. It is equity-oriented, so crypto data must be adapted.
- **Backtesting:** vectorbt (fast vectorised; Commons Clause), backtrader (GPL-3, effectively unmaintained), jesse (MIT, spot and futures, has meta-labelling docs), nautilus_trader (LGPL-3, production-grade, Binance integration).
- **RL:** FinRL (MIT, includes crypto).
- **LLM agents:** TradingAgents (Apache-2.0, research-only).
- **mlfinlab** is now a closed, commercial licence.

### Cited Findings
| Repo | Stars (cached Oct–Dec 2026) | Licence | Notes |
|---|---|---|---|
| freqtrade/freqtrade | 57.7k (11.9k forks) | Not shown on fetched page (GPL-3.0 per my prior knowledge, unverified) | FreqAI: self-training adaptive ML; separate FreqAI and FreqAI-RL requirements — [GitHub](https://github.com/freqtrade/freqtrade) |
| microsoft/qlib | 49.7k (7.9k forks) | MIT | Data from Yahoo / China market; no crypto mentioned; RD-Agent automates factor mining and model optimisation — [GitHub](https://github.com/microsoft/qlib) |
| TauricResearch/TradingAgents | 121.9k (23.3k forks) | Apache-2.0 | Multi-agent LLM trading framework, "designed for research purposes", not trading advice. The star count is unusually high; verify — [GitHub](https://github.com/TauricResearch/TradingAgents) |
| nautechsystems/nautilus_trader | 30.7k (4.1k forks) | LGPL-3.0 | Binance is a stable CEX integration; v2 release candidates in progress, PyPI stable still 1.x — [GitHub](https://github.com/nautechsystems/nautilus_trader) |
| mementum/backtrader | 23.6k (5.3k forks) | GPL-3.0 | No visible recent activity; latest dated README note is from 2018 — [GitHub](https://github.com/mementum/backtrader) |
| AI4Finance-Foundation/FinRL | 17.1k (3.7k forks) | MIT | Has a cryptocurrency_trading app; Binance and CCXT data sources — [GitHub](https://github.com/AI4Finance-Foundation/FinRL) |
| polakowo/vectorbt | 9.6k (1.2k forks) | Apache-2.0 + Commons Clause (cannot sell products built primarily on it) | Commercial VectorBT PRO adds parallelisation, portfolio optimisation, etc. — [GitHub](https://github.com/polakowo/vectorbt) |
| jesse-ai/jesse | 8.7k (1.3k forks) | MIT | Spot, futures and DEX live/paper trading — [GitHub](https://github.com/jesse-ai/jesse); meta-labelling docs — [Jesse docs](https://docs.jesse.trade/docs/research/ml/meta-labeling) |
| hudson-and-thames/mlfinlab | 5.0k | "All rights reserved", commercial (Business / Enterprise) | The public repo is only for issues — [GitHub](https://github.com/hudson-and-thames/mlfinlab) |

### Inferences
- **Open-source alternatives to mlfinlab** for triple-barrier and meta-labelling: Jesse's built-in ML research tools, or a custom implementation following López de Prado's book. Other open-source packages exist but were not verified here.
- **Suggested stack for a Binance top-100 spot research pipeline:**
  - Data via ccxt
  - Research and backtesting in vectorbt (or qlib with custom crypto data)
  - Execution in freqtrade or nautilus_trader
- **Licences:** vectorbt (Commons Clause) and the GPL tools (backtrader; freqtrade if GPL) carry restrictions on commercial redistribution.

### Gaps
- The GitHub API was blocked, so I have no last-commit dates, latest release versions or exact licence for freqtrade.
- Not checked: ccxt, hummingbot, backtesting.py, stefan-jansen/machine-learning-for-trading, FinGPT, RD-Agent standalone.

## Cross-cutting pitfalls (from the sources above, plus inferences)
- **Survivorship and universe bias.** Factor papers use all coins above $1M from CoinMarketCap ([JFQA trend](https://jfqa.org/wp-content/uploads/2024/09/24955-trend-factor-cross-section-crypto-returns.pdf), [Han et al.](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)). A "top-100 on Binance today" universe adds look-ahead and survivorship bias unless it is rebuilt point-in-time, including delisted coins. (Inference)
- **Illiquidity-driven alpha.** ML and reversal alphas concentrate in small, illiquid coins ([Cakici et al.](https://open.icm.edu.pl/items/7566337e-2e7e-40e7-86da-413d57c313b0); [Zaremba et al.](https://ideas.repec.org/a/eee/finana/v78y2021ics1057521921002349.html)).
- **Cost sensitivity.** In Yang 2025 the information ratio falls from 0.94 to 0.13 at 15 bp ([arXiv 2512.08124](https://arxiv.org/pdf/2512.08124v1)). Han et al. call 15 bp a lower bound.
- **Shorting dependence.** LTW and CTREND are long-short, and pairs / stat-arb needs a short leg ([arXiv 2109.10662](https://ar5iv.labs.arxiv.org/html/2109.10662)). Spot long-only traders capture only part of these returns, though the crypto long leg carries most of the premium.
- **Single-period / in-sample backtests and model complexity without gains** ([arXiv 2502.09079](https://arxiv.org/pdf/2502.09079); [arXiv 2512.08124](https://arxiv.org/pdf/2512.08124v1)).
- **Data-mining across design choices.** CTREND reports Sharpe across 53,920 design variants, a good practice for showing robustness ([JFQA](https://jfqa.org/wp-content/uploads/2024/09/24955-trend-factor-cross-section-crypto-returns.pdf)).
- **Label leakage.** Overlapping triple-barrier labels need purged/embargoed cross-validation (López de Prado). This is standard practice but not sourced in the retrieved pages.
- **LLM agents:** no volatility-aware sizing, giving back gains, and paper fills that understate slippage and liquidations ([arXiv 2609.05663](https://arxiv.org/pdf/2609.05663)).
