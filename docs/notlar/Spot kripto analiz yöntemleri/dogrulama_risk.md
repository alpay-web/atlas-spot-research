# Honest Validation and Risk Management for a Retail Crypto Spot Trader (backtest, then paper, then live)

Scope note: research done 2026-12-11. GitHub API access was blocked in this session, so star counts and last-commit dates could NOT be verified; PyPI metadata (latest version, release date, license) was used instead. Several "pitfall" topics (open-candle use, repainting zigzag/pivots, in-sample ML predictions) are standard practitioner knowledge; I found no primary source for them within the tool budget, so they are listed under Inferences/Gaps rather than Cited Findings.

## Q1. How many trades / how long a paper-trading period is needed to tell skill from luck at typical crypto Sharpe ratios?

### Takeaway
Months of paper trading cannot statistically confirm skill at realistic Sharpe ratios: even a single, pre-registered strategy with annualized SR around 1 needs roughly 3 years of daily returns to reach 95% confidence, and selecting among many backtested variants raises the bar further (Deflated Sharpe / MinBTL). Paper trading is mainly for checking that the execution pipeline matches the backtest, not for proving edge.

### Cited Findings
- Probabilistic Sharpe Ratio (PSR): PSR(SR0) = Φ( (SR̂ − SR0)·√(T−1) / √(1 − γ3·SR̂ + ((γ4 − 1)/4)·SR̂²) ). SR̂ is the non-annualized sample Sharpe, T is the number of returns, γ3 is skewness, and γ4 is Pearson kurtosis (normal = 3, NOT excess kurtosis). This implies Var(SR̂) ≈ (1 − γ3·SR̂ + (γ4−1)/4·SR̂²)/(T−1). — [QuantT: Deflated Sharpe Ratio](https://www.quantt.co.uk/resources/deflated-sharpe-ratio)
- Minimum Track Record Length (MinTRL) example: an observed annualized SR needs about 3 years of daily returns for 95% confidence, reducible to 2 years for SR above 1.15. This assumes a single trial. — [Wikipedia: Deflated Sharpe ratio](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio)
- MinTRL is implemented in R `PerformanceAnalytics::MinTrackRecord(R, Rf, refSR, p=0.95, ..., ignore_skewness, ignore_kurtosis)`. It returns `min_TRL`, `IS_SR_SIGNIFICANT` and `num_of_extra_obs_needed`. refSR is non-annualized. — [rdrr.io MinTrackRecord](https://rdrr.io/cran/PerformanceAnalytics/man/MinTrackRecord.html)
- MinTRL was designed for a single track record (N = 1). Minimum Backtest Length (MinBTL) answers a different question: how long a backtest must be to avoid picking a skill-less strategy among N alternatives. — [Bailey, Borwein, López de Prado, Zhu, "Pseudo-Mathematics and Financial Charlatanism"](https://carmamaths.org/jon/backtest.pdf)
- Harvey & Liu: the number of observations links SR to the t-stat (t ≈ SR × √T, with SR annualized and T in years). A t-ratio of 3.0 is highly significant in a single test but may not be once multiple tests are considered. — [Harvey & Liu, "Backtesting" (JPM 2015)](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF)
- Hold-out guideline cited in the PBO paper (Weiss and Kulikowski): do not rely on a simple hold-out with fewer than about 1,000 observations. — [Bailey et al., "The Probability of Backtest Overfitting"](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf)

### Inferences
- Worked arithmetic, my own, from the PSR formula assuming normal returns and one-sided 95% (z = 1.645): years needed ≈ (z / SR_annual)². That gives SR 0.5 → about 10.8 years, SR 1.0 → about 2.7 years, SR 1.5 → about 1.2 years, SR 2.0 → about 0.7 years. Negative skew and fat tails, both typical of crypto, increase the required length through the variance term.
- Per-trade version (inference): if each trade's mean/std ratio is s, you need roughly n ≈ (z/s)² × (1 − γ3·s + (γ4−1)/4·s²) trades. A typical swing strategy has s around 0.1–0.2 per trade, which means about 70–270+ independent trades for 95% confidence before any multiple-testing adjustment. "30 trades" is far too few.
- Practical recommendation: pre-register the exact strategy and parameters before paper trading so N = 1 for the forward test. Run paper trading for at least 2–3 months and roughly 50–100 trades. The goal is to measure implementation shortfall, not to prove edge. Then go live at small size and keep accumulating the track record, judging it against MinTRL/PSR as it grows.
- What to log in paper/live trading (inference/best practice): signal timestamp and the bar/candle it was computed on; intended vs. actual fill price, i.e. slippage; fees; order type; latency; position size and the risk-model inputs behind it; stop levels; equity curve; and a reason code for every trade. Compare each forward trade to what the backtest engine would have produced on the same data. This is the key check that the pipeline is free of look-ahead.

### Gaps
- I found no peer-reviewed source that gives a crypto-specific required paper-trading length. The numbers above are derived from the general PSR/MinTRL formulas.
- I could not retrieve the closed-form MinTRL equation from a primary page. Its standard form, from Bailey & López de Prado 2012, "The Sharpe Ratio Efficient Frontier," [Journal of Risk](https://www.risk.net/journal-risk/2223785/sharpe-ratio-efficient-frontier), is MinTRL = 1 + [1 − γ3·SR + (γ4−1)/4·SR²]·(z_α/(SR − SR*))². This should be verified against that paper.

## Q2. What does the evidence say about stop-loss and trailing-stop rules?

### Takeaway
Theory (Kaminski & Lo) says stop-losses must lower expected return if returns are a random walk. They can add return only when there is momentum/serial correlation or regime switching, and they hurt under mean reversion. Empirically, short-horizon stops mostly hurt, while longer-horizon stops can raise Sharpe through lower volatility. Crypto trend-following papers report trailing stops as a major contributor, but these are single-paper backtests with their own overfitting risk.

### Cited Findings
- Stopping premium = expected-return difference between the stop-loss strategy and the base portfolio. Under IID random-walk returns the premium is always negative (−p_o·π), so stops only pull you out of the higher-yielding asset. — [Kaminski & Lo, "When Do Stop-Loss Rules Stop Losses?" (J. Financial Markets 2014)](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- Under momentum (AR(1), ρ > 0) the premium can be positive. A sufficient condition is ρ ≥ per-period Sharpe ratio, measured at the same frequency. Under mean reversion (ρ < 0) stops hurt expected return to first order. Under regime switching, stops help only if they identify the low-return regime accurately enough. — [Kaminski & Lo](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- Empirical results (daily S&P 500 and 10-year Treasury futures, Jan 1993–Nov 2011): short-horizon (daily/weekly) stop rules mostly had negative premiums. Horizons longer than a month could give positive premiums and often lower volatility. In one monthly calibration, return rose about 1.5%, volatility fell about 5%, and Sharpe rose by up to about 20%. — [Kaminski & Lo](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- Crypto trend-following, 150+ Binance perpetuals ("AdaptiveTrend"): removing the dynamic ATR trailing stop dropped Sharpe from 2.41 to 1.68 and deepened max drawdown from −12.7% to −22.4%. The authors say the stop "contributes the most to performance." A vol-scaled TSMOM baseline with a 10% vol target got Sharpe 1.83 and max drawdown −16.1%; BTC buy-and-hold had Sharpe 0.17 and max drawdown −64.1%. Sharpe fell from 2.87 at 0 bps costs to 1.62 at 12 bps. — [arXiv 2602.11708](https://arxiv.org/html/2602.11708v1)
- Caveats on that paper: the evaluation period is stated inconsistently (2022–2024 vs. Jan 2022–Oct 2025), survivorship bias in the coin universe is not addressed, and it uses perpetuals, not spot. — [arXiv 2602.11708](https://arxiv.org/html/2602.11708v1)

### Inferences
- Crypto shows time-series momentum at multi-week horizons and mean reversion at very short horizons. Together with Kaminski & Lo, this suggests trailing stops fit trend-following systems, while tight stops on short-term mean-reversion entries are likely to destroy value. Test stops as part of the strategy, inside the same walk-forward/CPCV, and count each stop variant as a trial for DSR/PBO.
- Cost sensitivity matters a lot: a Sharpe that falls by about 40% between 0 and 12 bps means spot traders paying around 10 bps taker fees plus spread should model realistic costs.

### Gaps
- I found no independent, out-of-sample replication of crypto trailing-stop benefits. Reported Sharpe ratios above 2 should be treated as likely inflated.

## Q3. Concrete formulas for Deflated Sharpe and PBO, plus validation methods and backtest pitfalls

### Takeaway
DSR = PSR evaluated at a hurdle SR0 equal to the expected maximum Sharpe of N skill-less trials. PBO (via CSCV) is the share of train/test splits in which the in-sample winner falls to or below the out-of-sample median. Both require honestly counting every variant you tried.

### Cited Findings
- **Expected maximum SR (hurdle):** SR0 = √Var{SR̂_n} · [ (1 − γ)·Φ⁻¹(1 − 1/N) + γ·Φ⁻¹(1 − 1/(N·e)) ], where γ ≈ 0.5772 is the Euler–Mascheroni constant, N is the number of independent trials, and Var{SR̂_n} is the cross-sectional variance of the trial Sharpes. **DSR = PSR(SR0).** — [QuantT](https://www.quantt.co.uk/resources/deflated-sharpe-ratio); original: [Bailey & López de Prado, SSRN 2460551](https://papers.ssrn.com/abstract=2460551)
- Worked DSR example: T = 60 monthly returns, annualized SR 1.5 (monthly 0.433), skew −1, kurtosis 6, N = 100, cross-trial SD 0.15. That gives SR0 ≈ 0.380 (about 1.32 annualized), z ≈ 0.317 and **DSR ≈ 0.62**, well below a 0.95 threshold. Conventions: use non-annualized SR, Pearson kurtosis, count all trials, and estimate trial variance from the real trial set. — [QuantT](https://www.quantt.co.uk/resources/deflated-sharpe-ratio)
- Effective N can be estimated by clustering correlated trials (ONC algorithm, hierarchical clustering). — [Wikipedia: Deflated Sharpe ratio](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio)
- **MinBTL** ≈ [ ((1−γ)·Φ⁻¹(1−1/N) + γ·Φ⁻¹(1−1/(N·e))) / E[max_N] ]² years, with the looser bound MinBTL < 2·ln(N)/E[max_N]². With 5 years of data, try no more than 45 independent configurations, or an in-sample SR of about 1 is almost guaranteed even when the true SR is 0. With 2 years, about 7 configurations. N = 10 gives an expected max in-sample SR of about 1.57, and 7 binary parameters (N = 128) give more than 2.6. — [Bailey, Borwein, López de Prado, Zhu](https://carmamaths.org/jon/backtest.pdf)
- **PBO via CSCV:** (1) Build a T×N matrix M of returns, one column per trial. (2) Split it by rows into S equal blocks. (3) For each of the C(S, S/2) combinations, use half the blocks as in-sample J and the rest as out-of-sample J̄. (4) Find the in-sample best n*, its OOS rank r̄, ω̄ = r̄/(N+1) and λ = ln(ω̄/(1−ω̄)). (5) PBO = ∫_{−∞}^{0} f(λ)dλ, i.e. the fraction of splits where the IS winner lands at or below the OOS median. S = 16 is recommended (12,780 combinations). Also report performance degradation (regress OOS SR on IS SR; a negative slope means overfitting) and probability of loss, P[OOS return of n* < 0], which can be high even when PBO is low. — [Bailey, Borwein, López de Prado, Zhu, "The Probability of Backtest Overfitting"](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf); [SSRN 2326253](https://papers.ssrn.com/abstract=2326253)
- **Harvey & Liu haircut:** convert SR to a t-stat and p-value, adjust for M tests (Bonferroni = strictest; Holm = step-down; BHY = false discovery rate control, which the authors favor), then convert back. The haircut is nonlinear: usually above 50% for SR below 0.4 and at most 25% for SR above 1.0. Example: SR 0.75 over 20 years with N = 200 tests falls to about 0.32. Example: SR 1.0 over 120 months, 100 tests, correlation 0.4 → BHY-adjusted 0.438 (a 52% haircut). — [Harvey & Liu](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF)
- **Purging, embargo and CPCV:** purging removes training observations whose label windows overlap the test period. An embargo drops a buffer after each test fold; for example, a 5% embargo on 1,000 observations drops 50. CPCV splits the data into N groups and tests on every combination of k groups, giving C(N,k) splits. With N = 6 and k = 2 that is 15 splits and 5 backtest paths (φ = k/N·C(N,k), formula inferred from the example). This yields a distribution of performance rather than the single path that walk-forward gives; walk-forward's single path makes it high-variance. The Wikipedia page carries deletion and conflict-of-interest flags. — [Wikipedia: Purged cross-validation](https://en.wikipedia.org/wiki/Purged_cross-validation)
- Crypto application: deep RL crypto trading paper that uses CPCV/PBO-style hypothesis testing to reject overfitted agents. — [arXiv 2209.05559](https://arxiv.org/pdf/2209.05559)

### Inferences (backtest pitfalls; practitioner knowledge, no primary source fetched)
- Look-ahead and open candle: compute signals only on closed bars and fill at the next bar's open plus slippage. Using the current, unclosed candle's close/high/low in a signal is look-ahead.
- Repainting indicators: zigzag and swing-pivot indicators confirm a pivot only N bars later. A backtest must use the confirmation time, not the pivot bar. Otherwise entries happen at exact tops and bottoms, which is impossible live.
- Survivorship bias: a coin universe built from today's top-N by market cap excludes delisted or dead coins (LUNA, FTT, etc.). Use point-in-time universes, including delisted pairs.
- In-sample ML predictions: model predictions used in a backtest must be out-of-fold (purged/embargoed). Normalizations and feature selection fitted on the full sample also leak.
- Data snooping: log every variant tried, since N feeds into DSR, MinBTL and the Harvey–Liu haircut.

### Gaps
- No primary or academic citation was gathered for open-candle, repainting or survivorship issues in crypto specifically.
- I did not retrieve Arian et al. (2024), the CPCV vs. walk-forward comparison.

## Q4. Risk management (sizing, drawdown limits, kill switches, correlation) and the best open-source repos

### Takeaway
Volatility-scaled sizing is the best-supported sizing approach in the crypto trend literature fetched. Kelly sizing should be fractional at most. On tooling, the actively maintained Python stack (as of Nov–Dec 2026 PyPI releases) is quantstats for reporting, empyrical-reloaded and pyfolio-reloaded for metrics and tear sheets, skfolio for CPCV and portfolio risk, and vectorbt for fast parameter sweeps. pypbo is an unmaintained/unpublished GitHub repo.

### Cited Findings
- Vol-scaled TSMOM with a 10% annualized vol target in crypto: Sharpe 1.83, max drawdown −16.1%, versus unscaled TSMOM-1M at Sharpe 0.65 and max drawdown −34.8%, and equal-weight buy-and-hold at max drawdown −72.4%. In bear regimes the adaptive strategy still averaged −4.2% annualized (Sharpe −0.31). — [arXiv 2602.11708](https://arxiv.org/html/2602.11708v1)
- PyPI metadata (checked 2026-12-11 via pypi.org JSON API; GitHub stars could not be fetched):
  - `quantstats` 0.0.86, released 2026-09-27, Apache-2.0 (ranaroussi/quantstats)
  - `quantstats-lumi` 1.1.6 (Lumiwealth fork), released 2026-11-12, Apache
  - `empyrical` (original Quantopian) 0.5.5, last release 2020-10-13, Apache-2.0, effectively abandoned
  - `empyrical-reloaded` 0.7.3, released 2026-11-16, Apache-2.0 (stefan-jansen)
  - `pyfolio-reloaded` 0.10.3, released 2026-12-02, Apache-2.0
  - `skfolio` 1.15.10, released 2026-12-02, BSD-3-Clause
  - `vectorbt` 1.2.2, released 2026-11-28
  - `timeseriescv` (purged K-fold) 0.2, last release 2018-09-07, MIT
  - `pypbo` and `mlfinlab`: not available as normal public PyPI packages (lookup returned no info). mlfinlab moved to a commercial license.
  - Source: [PyPI JSON API](https://pypi.org/pypi/quantstats/json) (same endpoint per package)
- R `PerformanceAnalytics` includes MinTrackRecord (and PSR). — [rdrr.io](https://rdrr.io/cran/PerformanceAnalytics/man/MinTrackRecord.html)
- A multiple-testing / DSR notebook is in Stefan Jansen's ML4T repo (08_ml4t_workflow/01_multiple_testing). — [GitHub ML4T](https://www.github.com/stefan-jansen/machine-learning-for-trading/blob/main/08_ml4t_workflow/01_multiple_testing)

### Inferences
- Sizing hierarchy for a retail spot trader:
  1. Fixed-fractional risk per trade (e.g. 0.5–1% of equity at risk, with position = risk / (entry − stop)).
  2. Volatility targeting (position = target vol / realized vol, e.g. ATR- or 20–60-day EWMA-based).
  3. Kelly f* = μ/σ² for continuous returns, or p − (1−p)/b for binary bets. Kelly is very sensitive to estimation error in μ, so use at most ¼–½ Kelly. With a backtest-estimated edge, deflate μ (e.g. scale by the Harvey–Liu haircut) before applying Kelly.
- Altcoin correlation: altcoins tend to be highly correlated with BTC, and correlations rise in selloffs. N altcoin positions therefore behave like far fewer independent bets. Cap total crypto beta/exposure and use portfolio-level vol targeting (e.g. skfolio covariance estimators) rather than per-position sizing alone.
- Drawdown limits and kill switches: set a pre-committed max drawdown, e.g. halt or halve size if the live drawdown exceeds about 1.5× the worst backtest/CPCV-path drawdown, or if live Sharpe falls outside the paper/backtest confidence band. Add operational kill switches for API errors, slippage above a threshold, or position mismatches. These are design recommendations, not sourced findings.

### Gaps
- GitHub stars, license confirmation and last-commit dates for quantstats, pypbo (esvhd/pypbo), empyrical forks, skfolio and vectorbt were NOT verified: GitHub API access was blocked in this session.
- No primary source was fetched for Kelly/fractional Kelly (Thorp, MacLean–Ziemba) or for altcoin correlation statistics. Those claims above are background knowledge only.
- The Springer paper (Financial Markets and Portfolio Management, DOI 10.1007/s11408-025-00474-9) that the search surfaced on crypto risk could not be fetched.
