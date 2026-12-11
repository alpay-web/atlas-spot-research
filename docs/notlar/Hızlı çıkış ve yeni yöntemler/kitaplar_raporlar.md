# Books and industry reports on systematic short-horizon trading and crypto markets: lessons for a fast, loss-averse crypto spot system

Notes are as of 11 Dec 2026. Labels used throughout:
- **[BOOK-TOC]**: taken from the publisher's or a library's table of contents.
- **[BOOK-PREVIEW]**: taken from the O'Reilly preview of the book itself.
- **[AUTHOR-BLOG]**: taken from the author's own blog.
- **[SUMMARY]**: taken from secondary or press coverage, not from the original report or book.
- **[UNVERIFIED-RECALL]**: the researcher's background knowledge of the book. It was NOT confirmed by a source fetched in this session, so the report writer should treat it as a lead to check, not as a cited fact.

Corporate note: the Amberdata blog URLs now redirect to a Kaiko press release titled "Kaiko acquires Amberdata in landmark digital asset data consolidation". Amberdata research therefore appears to be under Kaiko now. Source: redirect seen when fetching [blog.amberdata.io](https://blog.amberdata.io/the-rhythm-of-liquidity-temporal-patterns-in-market-depth). The date of the deal was not confirmed.

---

## Q1. What do these authors agree on about stops, sizing and trading frequency for a small retail account?

### Takeaway
The verified sources agree on three points:
- Costs, not signal ideas, set how fast a small account can trade. Carver's rule is to spend no more than 1/3 of the expected pre-cost Sharpe ratio on costs.
- Leverage and size, not stop-losses, are the main risk tool. Chan calls stop-losses "obvious but often problematic".
- Any edge found by searching many rules must be deflated for data-mining bias before it is trusted (Aronson, López de Prado, Davey).

For a fast crypto spot system this means: few trades, mostly maker fills, volatility-scaled position size, and stops chosen to suit the strategy type rather than as a reflex.

### Cited findings

**Carver: trading speed and cost budget [AUTHOR-BLOG]**
- Carver's objective is to maximise expected returns after costs, where total annual cost = holding cost + (trading cost × number of trades). Costs are expressed in Sharpe-ratio units: cost divided by the instrument's annualised standard deviation. — [Carver, "How fast should we trade?", qoppac, Apr 2020](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
- **Speed limit:** do not spend more than one third of the expected pre-cost Sharpe ratio on costs. The formula is: max trades per year = [(expected SR / 3) − holding cost] / cost per trade. — [qoppac 2020](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
- **Worked example:** Carver assumes a realistic single-instrument SR of about 0.24, which gives a cost budget of about 0.08 SR per year. For Eurodollar (0.0058 SR per trade, 0.026 SR per year holding cost) that allows about 9.3 trades per year. He maps stop width X (as a fraction of annual volatility) to trade frequency:

  | Stop width X | Trades per year |
  |---|---|
  | 0.3 | ~11.9 |
  | 0.4 | ~7.8 |
  | 0.5 | ~5.4 |

  — [qoppac 2020](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
- **Law of Active Management:** it says SR grows with the square root of trade frequency, but Carver treats it as an upper bound that fails at fast speeds. His very fast moving-average rule had a pre-cost SR of 0.07 against a theoretical 1.68. — [qoppac 2020](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
- **Execution:** market orders typically cost half the spread. Carver pays about a quarter of the spread using a simple execution algorithm. He recommends:
  - dropping rules that break the speed limit;
  - keeping at least three variations of a rule;
  - buffering or smoothing positions to cut turnover.

  — [qoppac 2020](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)

**Chan: risk management [BOOK-PREVIEW, Algorithmic Trading, Ch. 8 "Risk Management"]**
- Section list: Optimal Leverage, Constant Proportion Portfolio Insurance, Stop Loss, Risk Indicators. — [O'Reilly preview](https://www.oreilly.com/library/view/algorithmic-trading-winning/9781118746912/OEBPS/9781118746912_epub_c08.htm)
- Chan argues that loss aversion is not rational and that the goal is "the maximization of long-term equity growth". He writes that "the key concept in risk management is the prudent use of leverage", which is optimised with the Kelly formula or numerically. He describes the stop loss as an obvious but often problematic way to limit drawdowns, and CPPI as a way to cap drawdown while keeping upside. — [O'Reilly preview](https://www.oreilly.com/library/view/algorithmic-trading-winning/9781118746912/OEBPS/9781118746912_epub_c08.htm)

**Davey: development process [BOOK-TOC, Building Winning Algorithmic Trading Systems]**

| Chapter | Topic |
|---|---|
| 5 | Testing and Evaluating a Trading System |
| 12 | Limited Testing |
| 13 | In-Depth Testing / Walk-Forward Analysis |
| 14 | Monte Carlo Analysis and Incubation |
| 16 | Position Sizing and Money Management |
| 17 | Documenting the Process |
| 18–19 | Worked example: walk-forward, Monte Carlo, incubation |

Source: [University of Patras library TOC](https://find.library.upatras.gr/Record/ocn876833561/TOC?lng=en).

**López de Prado: relevant chapters [BOOK-TOC, Advances in Financial Machine Learning]** — [Wiley TOC PDF](https://catalogimages.wiley.com/images/db/pdf/9781119482086.toc.pdf)

| Topic | Chapter / section |
|---|---|
| Triple-Barrier labelling | 3.4 |
| Learning side and size | 3.5 |
| Meta-labelling | 3.6–3.7 |
| Sample uniqueness and sequential bootstrap | Ch. 4 |
| Why K-fold CV fails; purged K-fold and embargo | 7.3–7.4 |
| Bet sizing from predicted probabilities, averaging active bets, size discretisation, dynamic bet sizes and limit prices | 10.3–10.6 |
| "Even if your backtest is flawless, it is probably wrong" | 11.3 |
| Combinatorial purged CV (CPCV) | 12.4–12.5 |
| Probabilistic and Deflated Sharpe Ratio | 14.7.2–14.7.3 |
| Structural breaks: CUSUM, SADF | Ch. 17 |
| Microstructural features: Kyle, Amihud and Hasbrouck lambdas; VPIN | Ch. 19 |

**Aronson: data-mining bias [BOOK-PREVIEW, Evidence-Based Technical Analysis, Ch. 9 case study; theory in Ch. 6]**
- Aronson says traditional significance tests are unsuitable for rules found by data mining. Ch. 6 contains "Data-Mining Bias: An Effect With Two Causes". The tests used are White's Reality Check and Monte Carlo permutation. — [O'Reilly Ch. 9 preview](https://www.oreilly.com/library/view/evidence-based-technical-analysis/9780470008744/xhtml/Chapter09.html)
- In his case study, 6,402 rules were tested on the S&P 500. None beat the null at 0.05 after the correction, even though the best rule earned 10.25% a year on detrended data. — [O'Reilly Ch. 9 preview](https://www.oreilly.com/library/view/evidence-based-technical-analysis/9780470008744/xhtml/Chapter09.html)

### Inferences
- **Cost budget for small crypto accounts.** For a high-frequency spot strategy, costs per trade are about taker fee + half spread + slippage. Example: about 10 bps taker plus 1–3 bps half-spread on BTC. Applying Carver's 1/3 rule shows that a few hundred round trips per year quickly use up any realistic gross SR. Maker-first execution is the largest lever. The Kim–Hansen fee figures in Q2 show that a 0.5 bp gross edge per trade is wiped out by a 2–5 bp fee.
- **Where the sources agree.** Chan, Carver and López de Prado all treat sizing and leverage as the main risk tool and stops as secondary. Aronson, López de Prado and Davey all demand out-of-sample or multiple-testing deflation.
- **Stops as part of the exit design.** For a "loss-averse" design, the defensible version is to treat the stop as part of the labelled exit design and test it: the triple barrier (AFML 3.4) does this. A discretionary add-on stop is not defensible in the same way. Carver's table shows that tighter stops raise turnover in a predictable way, so stop width has to be checked against the speed limit.

### Book claims not verified this session [UNVERIFIED-RECALL]
These are leads only. They were not fetched from a source, so do not cite them as fact.
- **Chan.** *Algorithmic Trading* Ch. 8 reportedly argues that stops suit momentum strategies but conflict with mean-reversion logic. It also recommends half-Kelly in practice. *Quantitative Trading* Ch. 6 covers Kelly and money management. *Machine Trading* covers ML, risk and optimisation.
- **Carver.**
  - *Systematic Trading*: volatility targeting; the "half-Kelly or less" recommendation; Sharpe expectations at or below 0.5 for a single rule; costs as a fraction of SR.
  - *Leveraged Trading*: aimed at small retail accounts. It covers minimum capital, a single "Starter System" with a stop-loss tied to volatility, and a cost-based speed check.
  - *Advanced Futures Trading Strategies*: buffering, dynamic optimisation, and fast mean-reversion strategies.
- **Clenow, *Following the Trend*.** ATR-based risk-parity sizing and a trailing stop of about 3 ATR.
- **Kaufman, *Trading Systems and Methods*.** Efficiency ratio / adaptive moving average; extensive chapters on risk control and system testing.
- **Grimes, *The Art and Science of Technical Analysis*.** Argues most patterns have a marginal edge; stops belong at points that invalidate the trade.
- **Harris, *Trading and Exchanges*.** Bid-ask spread components (order processing, inventory, adverse selection); limit orders as free options that informed traders pick off; liquidity providers vs takers.

### Gaps
- No chapter-level material was fetched for Carver's books, Clenow, Kaufman, Grimes, Harris, Chan's *Quantitative Trading* or *Machine Trading*, or Davey's sizing content. The book paywalls and the 15-call budget blocked this. The report writer should not attribute specific numbers to these books without checking.

---

## Q2. What intraday liquidity and volatility seasonality do crypto industry reports document?

### Takeaway
Since the US spot ETFs launched, BTC liquidity has become a weekday, US-hours market:
- US sessions carry about 47% of spot volume, up from about 38% before the ETFs.
- Weekend spreads roughly double.
- Order-book depth peaks around 11:00 UTC and is about 42% lower by 21:00 UTC (Binance, mid-2025).

Large dislocations often begin on weekends. Within each hour, activity and absolute returns burst at :00, :15, :30 and :45. This pattern is separate from funding times (00:00, 08:00 and 16:00 UTC).

### Cited findings

**Weekday vs weekend, and US-hours concentration (Kaiko via press) [SUMMARY]**
- US sessions account for 47% of global BTC spot volume, up from 38% before the ETF launch. US-hours monthly volume rose from about $77B (late 2023) to about $105B (2025). IBIT trades $16–18B a day, close to Binance and more than double Coinbase's $6–8B. Sources: Kaiko, Mar 30 2026, via [DailyCoin, Apr 4 2026](https://dailycoin.com/bitcoins-weekend-gap-etfs-shift-liquidity-to-u-s-hours/); the 47% figure is also in [CryptoSlate, Apr 2026](https://cryptoslate.com/how-institutions-made-bitcoin-a-weekday-market-so-retail-takes-on-all-the-weekend-risk/).
- BTC-USDT average bid-ask spread is 0.012% on weekdays and 0.028% on weekends. Total activity is about 20–40% lower on weekends. This is **unattributed** in the article. — [DailyCoin](https://dailycoin.com/bitcoins-weekend-gap-etfs-shift-liquidity-to-u-s-hours/)
- Weekday volume is roughly double weekend volume, and the gap widened through 2025–2026. — [CryptoSlate, Apr 2026, citing Kaiko "crypto's fragmentation problem"](https://cryptoslate.com/how-institutions-made-bitcoin-a-weekday-market-so-retail-takes-on-all-the-weekend-risk/)
- Earlier Kaiko coverage of the same trend: weekend trading fell to all-time lows after the ETF approvals. — [The Block](https://www.theblock.co/amp/post/302705/bitcoin-sees-all-time-low-weekend-trading-levels-following-etf-approvals-kaiko); [The Block, Feb 2024](https://www.theblock.co/news/markets/2024-02-27-bitcoin-weekend-trading-279353)

**Venue depth (Kaiko 1% depth, Jan 2025 – Apr 2026) [SUMMARY]** — [CryptoSlate](https://cryptoslate.com/how-institutions-made-bitcoin-a-weekday-market-so-retail-takes-on-all-the-weekend-risk/)

| Venue | 1% depth |
|---|---|
| Binance | ~$30M |
| Coinbase | $16–20M |
| Gemini, Bybit, OKX | $10–15M |

**Weekend dislocations [SUMMARY]** — [CryptoSlate](https://cryptoslate.com/how-institutions-made-bitcoin-a-weekday-market-so-retail-takes-on-all-the-weekend-risk/)
- In the Oct 2025 tariff sell-off, BTC quotes diverged by $643 across Binance, OKX and Bybit for several minutes.
- In the Mar 2026 Middle East escalation, the cost of trading BTC-USDT on Bybit rose 230% above normal.
- Both episodes started on weekends.
- On Sat 1 Feb 2026, about $2.2B was liquidated within 24h.

**Hour of day (Amberdata "Rhythm of Liquidity") [SUMMARY]**
- The study used more than 50,000 minutes of BTC/FDUSD order-book data on Binance in mid-2025. Liquidity peaks around 11:00 UTC and is about 42% lower by 21:00 UTC. — [DailyCoin](https://dailycoin.com/bitcoins-weekend-gap-etfs-shift-liquidity-to-u-s-hours/)
- The original report is [here](https://go.amberdata.io/the-rhythm-of-liquidity-temporal-patterns-in-market-depth-amberdata-1), but it was not readable because the blog redirects to Kaiko.
- CryptoSlate (Jan 2026) says depth and spreads "can vary by session" and that books look liquid in overlapping business hours and "noticeably thinner at other times". It also cites a ~30% drop in aggregated 2% depth from prior highs. — [CryptoSlate, Jan 2026](https://cryptoslate.com/bitcoin-trades-bleed-cash-during-these-toxic-hours-because-market-depth-is-a-total-illusion-right-now/)

**US open and older evidence [SUMMARY, 2022–23]**
- Coin Metrics: volume peaks in US equity hours, "especially at the opening bell".
- Genesis Volatility: realised volatility is lower on weekends.
- Analyst Cantering Clark: weekend institutional participation drops and bot and market-maker activity rises.
- Source: [CoinDesk Learn, updated Nov 2023](https://www.coindesk.com/learn/is-there-a-best-time-to-trade-crypto-heres-what-the-data-says)

**Quarter-hour effect and funding times (Kim & Hansen, UNC, arXiv 2607.09426, Aug 2026)** — [IDEAS/RePEc abstract](https://ideas.repec.org/p/arx/papers/2607.09426.html); [CryptoSlate, Sep 2026](https://cryptoslate.com/the-invisible-opening-bell-inside-cryptos-endless-trading-day/)
- **Sample:** six Binance perpetuals (BTC, ETH, XRP, SOL, DOGE, ADA), Jan 2021 – Oct 2024.
- **Bursts:** volatility and volume burst at 1-, 5- and 15-minute marks, strongest at the top of the hour. In the first 10 seconds of a quarter-hour, there are 26% more trades, 32% more dollar volume and 26% larger absolute returns.
- **Cause:** these bursts coincide with less round trade sizes, which the authors link to algorithmic trading.
- **Funding times:** Binance funding was at 00:00, 08:00 and 16:00 UTC. Removing those windows left the effect largely intact. The :15/:30/:45 pattern survives even without top-of-hour observations.
- **Predictability:**
  - direction correct 56.6% of the time;
  - out-of-sample R² 3.4%; AUC 0.60;
  - gross return about 0.51 bp per trade;
  - fees in the sample were 5 bp taker and 2 bp maker.
- **Longer horizon:** order imbalance in the first 10 seconds predicts returns over the next 4–12 hours.
- Bybit shows a similar structure.

**Weekly and day-of-week timing for trend strategies (Concretum Group, 2018–2025)** — [Concretum](https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/)
- **Benchmark:** a volatility-targeted, high-frequency long–short trend ensemble. Gross SR is about 1.6, against just under 0.8 for vol-targeted long-only.
- **Monday Asia open:** returns are strongly positive from about 19:00 New York time on Sunday (Tokyo open) for about 24 hours. This "Monday Asia Open Effect" has been much stronger since mid-2020.
- **US Sunday morning:** returns are negative, with choppy, mean-reverting prices.

**Academic background (not fetched; titles only)**
- "The crypto world trades at tea time" (Rev. Quant. Fin. Acc., 2025). — [IDEAS](https://ideas.repec.org/a/kap/rqfnac/v64y2025i1d10.1007_s11156-024-01304-1.html)

### Inferences
- **Fills and cost assumptions.** Liquidity is highest in the European morning through the US session (~11:00 UTC through the US open). It is thinnest in late US and early Asia hours (~21:00 UTC onward) and at weekends. A fast spot system should assume costs about 2× higher at weekends and in late UTC hours. It should either widen thresholds or cut size then.
- **Weekend risk.** Weekend tail events with venue dislocation argue for smaller weekend exposure, or no new positions, in a loss-averse design.
- **Clock-time bursts.** Quarter-hour and top-of-hour bursts mean execution that avoids the first ~10 seconds of :00/:15/:30/:45 may reduce slippage. Alternatively, signals could use that order flow. Note that the documented gross edge (0.5 bp) is below taker fees.

### Gaps
- Exact hour-by-hour profiles were not obtained. The Kaiko and Amberdata originals are paywalled or redirect.
- No specific Binance Research, Glassnode, CryptoQuant, Coinbase Institutional or K33 seasonality figures were retrieved for 2024–2026. Do not attribute seasonality numbers to those firms without checking.
- Funding-time price effects on **spot** were not directly documented. The only evidence found is Kim–Hansen, which shows the intraday pattern is not driven by funding.
- The weekend spread figures (0.012% vs 0.028%) are unattributed.

---

## Q3. Which concrete rules or tests could be adopted directly?

### Takeaway
Rules and tests that can be adopted directly:
- Carver's cost speed limit.
- López de Prado's triple-barrier labels with purged/embargoed CV, CPCV and the Deflated Sharpe Ratio.
- Aronson's White's Reality Check or Monte Carlo permutation for any rule search.
- Davey's walk-forward → Monte Carlo → incubation pipeline.
- Time-of-day and weekend cost multipliers based on Kaiko and Amberdata findings.

### Cited findings and the rules they support
1. **Speed limit.** Max trades per year = [(expected SR / 3) − holding cost] / cost per trade, with costs in SR units. Reject any variant that breaks it. — [Carver](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
2. **Execution assumption.** Model half the spread for market orders. Aim for about a quarter spread with simple passive execution. Use buffering to cut turnover. — [Carver](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
3. **Stop width and turnover.** Pick the stop width X (as a fraction of annual volatility) together with the turnover it implies (X 0.3 → ~12 trades per year, 0.4 → ~8, 0.5 → ~5 in Carver's example). — [Carver](https://qoppac.blogspot.com/2020/04/how-fast-should-we-trade.html)
4. **Labelling and validation.** Label with a triple barrier: profit-take, stop and time limit (AFML 3.4). Use meta-labelling for sizing (3.6–3.7). Validate with purged K-fold plus embargo (7.4) and CPCV (12.4). Report PSR and DSR (14.7.2–14.7.3). Watch for regime breaks with CUSUM or SADF (Ch. 17). — [Wiley TOC](https://catalogimages.wiley.com/images/db/pdf/9781119482086.toc.pdf)
5. **Multiple-testing correction.** Apply White's Reality Check or Monte Carlo permutation to the best of N searched rules. Aronson's 6,402-rule S&P study found nothing significant. — [Aronson Ch. 9](https://www.oreilly.com/library/view/evidence-based-technical-analysis/9780470008744/xhtml/Chapter09.html)
6. **Development pipeline.** Limited testing → walk-forward (Ch. 13) → Monte Carlo of the trade sequence → live incubation before capital (Ch. 14, 19). — [Davey TOC](https://find.library.upatras.gr/Record/ocn876833561/TOC?lng=en)
7. **Leverage and drawdown control.** Use Kelly-based or growth-optimal leverage, scaled down. Consider CPPI-style drawdown control. Treat stops as a tested component, not an assumed benefit. — [Chan Ch. 8 preview](https://www.oreilly.com/library/view/algorithmic-trading-winning/9781118746912/OEBPS/9781118746912_epub_c08.htm)
8. **Session and weekend cost filters.** Apply higher cost assumptions or smaller size at weekends (spread about 2.3×, unattributed) and after about 21:00 UTC (depth about 42% below the 11:00 UTC peak). — [DailyCoin citing Kaiko/Amberdata](https://dailycoin.com/bitcoins-weekend-gap-etfs-shift-liquidity-to-u-s-hours/)
9. **Clock-time execution.** Avoid aggressive fills in the first 10 seconds of quarter-hours, or test order imbalance there as a 4–12 hour signal. Funding hours (00/08/16 UTC) are not the driver. — [Kim & Hansen via CryptoSlate](https://cryptoslate.com/the-invisible-opening-bell-inside-cryptos-endless-trading-day/)
10. **Time-of-week conditioning.** Test the effect for trend signals: the Sunday 19:00 ET Asia-open window has been favourable and US Sunday morning unfavourable. Treat it as a hypothesis that must pass point 5. — [Concretum](https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/)

### Inferences
- **Suggested test stack for the system:** fee-aware backtest by hour and weekday → speed-limit check → CPCV + DSR → permutation test across all searched variants → walk-forward → paper and live incubation with small size.
- **Fees vs edge.** Most of the documented intraday edges are sub-basis-point gross (Kim–Hansen) or depend on high-frequency trend rules with gross SR around 1.6 (Concretum). A retail spot system paying taker fees probably cannot harvest them directly. The time-of-day findings are more useful as **cost and risk filters** than as alpha.

### Gaps
- Book-specific sizing formulas (Carver's volatility-target formula, Clenow's ATR sizing, Davey's fixed-fractional examples) were not verified from sources in this session.
- No source here gives numbers on how often stops help or hurt in crypto spot specifically.
