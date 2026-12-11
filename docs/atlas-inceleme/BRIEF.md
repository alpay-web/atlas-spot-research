# ATLAS v95.4 line-by-line review brief

File: /home/claude/atlas/ATLAS_v95.4.py (16,646 lines, Streamlit crypto trading bot for Binance spot, Turkish comments).
Config the owner runs with: /home/claude/atlas/atlas_config.redacted.json (keys redacted).

The owner's goal: paper-trade this strategy on LIVE public market data with REALISTIC execution
(latency, order-book depth, queue position, partial fills, slippage, fees, exchange filters),
on the TradingView top-100 crypto list, and iterate until it is genuinely profitable after costs.
Your review feeds that rebuild. Be skeptical: the header claims backtest results like
"+335%, win rate 83%, profit factor 30.96" — treat those as red flags to explain, not as facts.

## Your job
Read EVERY line of your assigned range. Use the Read tool on the file in pieces of at most 400 lines
(offset/limit) until you have covered the whole range; do not skim or grep instead of reading.
You may read outside your range only to understand a function your range calls.
Do NOT run the file, do NOT make any network call, do NOT modify the file.

Apply these lenses (they come from skills the owner installed: Karpathy guidelines, Trail of Bits
sharp-edges / differential-review, Cloudflare security-audit, Superpowers systematic-debugging,
Addy Osmani performance/security):
1. Correctness bugs: wrong logic, wrong units (% vs fraction), off-by-one, wrong comparisons,
   exceptions swallowed, state that can desync (RAM vs SQLite vs session_state), dead code paths.
2. Backtest/live-signal validity: look-ahead bias, using the still-open candle ("include_open_candle"),
   repainting indicators (zigzag, swing points, divergence), training/test leakage in the AI model,
   thresholds tuned on one coin/period (overfitting), survivorship bias in the scanner.
3. Execution realism: how orders are placed/filled, slippage handling, fees (are they counted?),
   LOT_SIZE / MIN_NOTIONAL / tick size, partial fills, latency, rate limits, what a market order
   would really cost vs the book.
4. Risk: position sizing, SL/TP/trailing logic, kill switch, re-entry loops (LWM), cooldowns.
5. Security & sharp edges: secret handling, logging of secrets, unsafe defaults, injection,
   thread safety/races, unbounded growth, things that can silently place real orders.
6. Complexity (Karpathy): needless code, duplicated functions (note duplicates with line numbers).

## Output
Write your findings to /home/claude/atlas/review/chunk_<LETTER>.md with:
- `Coverage:` first and last line you actually read (must equal your range).
- `Map:` one line per function/class in your range: name, line, what it does (plain, short).
- `Findings:` a table: severity (critical/high/medium/low), lines, category (1-6 above), what is wrong,
  why it matters for live paper-trading, suggested fix. Quote at most one short code fragment per finding.
- `Strategy notes:` the actual entry/exit rules, indicators and parameters you saw, precisely enough
  that someone could reimplement the signal logic without the UI.
Then reply with a 10-line summary of the most important findings.
