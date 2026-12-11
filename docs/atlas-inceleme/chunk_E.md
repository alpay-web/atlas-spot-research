# Chunk E review: ATLAS_v95.4.py lines 9237-11398

Coverage: 9237 to 11398. Every line was read in pieces of 400 lines or fewer. I also read these helpers outside the range: `_rsi` 6682, `_dmi_adx` (first copy) 6726, `fetch_klines` 3380, `_get_kline_ttl` 3368, `get_interval_seconds` 3241, `detect_market_regime` 8221, `log_shadow_trade` 8674, `calculate_volatility_position_size` 7840, the FLAG_EXIT caller 5440-5530, the `check_flag_exit` STM line around 9187, and the confluence caller 14640-14800.

Owner config values that matter here: `ai_mode="Score Engine (MTF)"`, `score_enter=80`, `score_exit=75`, `score_hold=60`, `score_panic=50`, `score_w_4h/1h/15m=0.3/0.4/0.3`, `enter_rsi_15m_min=75`, `enter_rsi_1h_min=70`, `enter_rsi_4h_min=55`, `include_open_candle=True`, `rsi_method="sma"`, `low_adx_block=True`, `adx_threshold=25`, `macd_rising_filter=True`, `momentum_filter_enabled=True`, `regime_filter=True`, `sl_pct=1.0`, `tp_pct=9.0`, `trade_amount_type="Sabit Miktar"`, `trade_amount_fixed=50`. The watchlist is small-cap coins: NOM, ZKC, AUCTION, DUSK, GPS, AXL, G.

These keys are not in the config and have no UI widget, so code defaults apply: `bar_sync_mode`, `divergence_threshold`, `divergence_lookback`, `volume_spike_threshold`, `stm_threshold`, `stm_lookback`, `candle_*`, `min_bars_mode`, `enter_rsi_15m_max`, `div_block_enabled`, `stm_block_enabled`.

## Map

| name | line | what it does |
|---|---|---|
| `detect_rsi_divergence_leading` | 9237 | Labels "divergence" by comparing the mean close and mean RSI of the last `lookback` bars against the `lookback` bars before them. Not pivot-based. |
| `detect_volume_spike_leading` | 9307 | Divides last-bar volume by the mean of the previous `lookback` bars. If the ratio is at least the threshold, it sets the direction from the candle colour (SELL_PRESSURE or BUY_PRESSURE). |
| `detect_short_term_momentum_leading` | 9392 | Computes the % change of close over `lookback` bars and buckets it into STRONG_UP, UP, FLAT, DOWN or STRONG_DOWN. |
| `detect_candle_patterns_v2` | 9470 | Detects 9 bearish and 3 bullish candle patterns on the last 5 bars. Returns the first match in a fixed priority order, with tier, strength and a volume flag. |
| `get_candle_block_v2` | 9655 | Turns the v2 pattern into a boolean "block entry" using tier, strength and an optional volume requirement. |
| `detect_candle_patterns_leading` (v1) | 9694 | Older 2-bar pattern detector: shooting star, engulfing, hammer, doji. Duplicates v2 in a weaker form. |
| `_clamp` | 9824 | Clamps a value to 0..1. |
| `_ema` | 9829 | `ewm(span, adjust=False)`. A near-duplicate of `ema()` at 3239. |
| `_sma` | 9834 | Rolling mean. |
| `_bollinger_bands` | 9839 | SMA ± k·std (pandas sample std, ddof=1). |
| `_dmi_adx` | 9848 | Wilder DI+/DI-/ADX. **Duplicate definition**: it redefines `_dmi_adx` from 6726, and this later copy wins at import. |
| `_calculate_tf_score_parts` | 9884 | Computes the normalised 0..1 sub-features for one timeframe (trend, EMA spread, RSI, BB, volume, ADX, DI bias, RSI direction). |
| `atlas_score_mtf` | 10014 | **Core score engine.** Fetches 15m/1h/4h, builds a 0-100 score, applies dynamic thresholds, RSI gates and 5 block filters, and returns ENTER, EXIT, PANIC_EXIT or HOLD plus diagnostics. Also writes shadow trades to SQLite. |
| `_zigzag_last` | 10556 | Returns the most recent ZigZag Buy or Sell row and its index. |
| `_ai_signal_at_index` | 10563 | Returns `AI_Buy` or `AI_Sell` at a given index (ZigZag + AI confirmation mode). |
| `calculate_confluence_score` | 10590 | Builds a 0-100 confluence score (AI, regime, SMC, sentiment, with vetoes), applies a confidence multiplier of 0.7-1.3, and returns the action and size multiplier. **The caller disables it in Score Engine mode** (14672). |
| `fused_signal` | 10943 | Signal router. In Score Engine mode it calls `atlas_score_mtf`, then re-applies ADX, MACD, RSI, DIV and STM filters. It also handles the AI-only and ZigZag modes and a bar-freshness check. Returns `(sig, idx)`. |
| `get_trade_notional` | 11251 | Order notional. Applies smart sizing, then volatility sizing, then fixed amount, then % of balance, times the confluence multiplier. |

## Findings

| sev | lines | cat | what is wrong | why it matters for live paper-trading | suggested fix |
|---|---|---|---|---|---|
| high | 11039-11137, 10125-10178 | 1,4 | Every entry safety filter fails **open**. Each sits in `try: ... except: pass`. If the ADX, MACD, RSI, divergence, STM or candle code raises (NaN, KeyError, session_state missing in a thread), the BUY goes through unfiltered. In `atlas_score_mtf` a failed divergence, volume, STM or candle computation leaves the neutral default, so that block disappears without any log. | Under load or with odd data (new listings, zero-volume bars on the small-cap watchlist), the bot enters exactly when its guards are broken. This cannot be seen in logs. | Make filters fail closed (return no signal) and log at least once per symbol per error type. Count filter errors as a health metric. |
| high | 10039-10052, 10323, 10354, 10370; caller 5462 | 1,2 | `atlas_score_mtf` reads `st.session_state` and is also called from the FLAG_EXIT **background thread** (5462). If session_state is unavailable there, the `except` at 10049 sets `use_open_candle=True, bar_sync_mode=False`. The exit check then scores the **open, repainting candle** while entry scored closed bars. The `st.session_state.get` calls at 10323, 10354 and 10370 are not wrapped and can raise out of the ENTER branch. The behaviour depends on the Streamlit version (it may instead silently return an empty state, so defaults apply). | Entry and exit see different data, which is the desync v94 claims to have fixed. Results become nondeterministic between UI and thread. | Pass every setting as an explicit argument or config object. Never read `st.session_state` in signal code. Add a single `use_closed_bars` parameter. |
| high | 5464-5470 (caller) vs 10987-10989 | 1 | Entry and exit use different score weights and thresholds. Entry (fused_signal) uses `score_w_4h/1h/15m` = 0.3/0.4/0.3 from the config. The FLAG_EXIT thread reads keys `w_15m/w_1h/w_4h` and `panic_threshold`, which do not exist, so it uses 0.25/0.40/0.35 and a panic of 45 instead of 50. `fused_signal`'s own defaults (0.50/0.30/0.20) differ from `atlas_score_mtf`'s (0.25/0.40/0.35). Weights are never normalised to sum to 1. | The "same" score differs between entry and exit paths. Backtest parity with live is impossible to reason about. | One `ScoreParams` dataclass, loaded once, shared by entry, exit and backtest. Assert the weights sum to 1. |
| high | 10257-10265, 10302-10309 | 4 | The exit is purely score-based with a very narrow hysteresis. EXIT fires when `SCORE <= exit_thr`. With the owner config (80/75), the band is 5 points normally, **1 point when 4h ADX>35** (enter 78, exit 77) and 9 when ADX≤25. The dynamic rule tightens the band in strong trends, the opposite of what trend-following needs. `hold_floor`, `exit_rsi_15m_max` and `exit_rsi_1h_max` are accepted but **never used** (dead parameters). With the fused defaults (enter 60, exit 60), EXIT wins all ties, so ENTER needs at least 61-63. | Expect flip-flop: enter at 78, exit next bar at 77. Each round trip pays 2× fees plus spread, which can turn a "high win-rate" backtest into a live loser, especially on illiquid small caps. | Require a minimum gap of at least 10 points between enter and exit, or exit on a k-bar confirmation. Drop or implement the dead params. Reconsider the ADX direction. |
| high | 10058-10069; fetch 3396-3405, TTL 3368-3378 | 2 | Closed-bar mode drops `iloc[-1]` from data that may be **cached for up to 0.9 bar** (`intrabar=False` gives TTL = 0.9 × bar length: 4h cached 3.6 h, 1h 54 min, 15m 13.5 min). The TTL is not aligned to bar boundaries. The "last closed" bar can therefore be one full bar staler than necessary, and the bar that gets dropped may already be closed. No look-ahead, but the effective latency is up to about 2 bars per timeframe and varies with when the cache was filled. | A backtest that assumes "decide on the bar that just closed" overstates live performance. | Refetch on bar-close boundaries (TTL = time until the next close plus about 2 s), or drop rows whose `close_time > now`, not blindly the last row. |
| medium | 10041-10048 | 2 | `include_open_candle=True` in the owner config is **silently overridden**: the `bar_sync_mode` default is True inside this function, there is no widget, and `sync_settings_to_global` (12371) stores a default of False. The behaviour depends on which default path is taken. | The owner believes the bot uses intrabar (TradingView-style) data. In the UI thread it uses closed bars, and in other paths it may not. | Make it one explicit setting with one default, and log the effective mode at startup. |
| medium | 9258-9296, 10119-10124, 10324-10326 | 2,6 | The "divergence" is not a divergence. It compares means of two adjacent 20-bar windows on 1h. A bearish result needs mean price up >1% and mean RSI down >3 points. Strength is `|ΔRSI|/15`, and because ΔRSI < -3 already gives strength >0.2, `divergence_threshold=20` (0.20) **never filters anything**: any qualifying case blocks. The `except` writes the error into `detail` and returns zeros (fail-open). | The filter is laggy (window centres are 20 bars apart) and has a hidden on/off threshold. There is no repaint, which is good. | Rename it to "RSI/price drift disagreement" or implement pivot-based divergence that only uses confirmed pivots (pivot + N bars). Make the threshold meaningful. |
| medium | 10131-10136, 9360-9376, 10340 | 2,6 | The volume-spike threshold defaults to **1.0** (the function default is 2.0). So VOL_BLOCK fires on **any red 15m bar whose volume is at or above its 20-bar mean**, which is not a "spike". VOL_BLOCK has no enable flag in the score engine, unlike the other blocks. The block is only applied inside `atlas_score_mtf`; `fused_signal` does not re-check it. | The filter is much more restrictive than its name suggests, and its effect on the claimed backtest stats is unknown. | Expose the threshold, default it to about 2.0, and add `vol_block_enabled`. |
| medium | 10354 vs 11126-11133 vs 9097/9187, 12400 | 1 | The STM threshold sign is inconsistent. The score engine blocks when `mom <= -stm_threshold` (default 1.0, so ≤ -1%). `fused_signal` and `check_flag_exit` block when `mom <= stm_threshold` (default -1.0). `sync_settings_to_global` stores a default of +1.0, so in the thread `mom <= +1.0`, which is every DOWN reading. The results agree only because DOWN already implies ≤ -1%. Any other value diverges. | A latent desync between the entry, re-check and exit paths. | Use one signed parameter, `stm_block_pct=-1.0`, everywhere. |
| medium | 10993-10996, 11084-11087 vs 10021-10022 | 1,6 | RSI gates are checked twice with different defaults. For the 15m max: 85 in the engine, 95 in the fused re-check. For the 15m min: 35 (argument default), 40 (fused) or 35 (re-check). For the 4h min: 35 or 45. The second check in `fused_signal` (11074-11105) is fully redundant with the engine's ENTER branch, as are the DIV and STM re-checks (11107-11138). | Wasted code. When defaults diverge it is unclear which gate actually binds. | Gate once, in one place. |
| medium | 10315 + config | 2 | The strategy buys **overbought** conditions: 15m RSI in [75, 85], 1h RSI ≥70, 4h RSI ≥55, and score ≥78-82. At the same time the score penalises RSI >70 through `rsi_overheat`. Such thresholds are typically tuned on a trending sample ("Backtest v36 optimal", "Walk-Forward ile doğrulanmış", but no out-of-sample evidence appears in the code). RSI uses the `sma` (Cutler) method, not TradingView's Wilder, so the levels do not transfer to TradingView. | This is the top candidate for the "+335%, 83% WR, PF 30.96" overfit. It enters late in momentum bursts on illiquid coins, where slippage is worst. | Re-validate with walk-forward over many coins and regimes, including fees and slippage. Report the trade count. |
| medium | 10329-10394, 8674-8720 | 3,6 | Shadow trades ("what if we had not blocked") are written to SQLite synchronously on every refresh (5-min dedupe). They use a fixed SL of 3% and TP of 5%, not the live 1%/9%. Only the **first** block in the elif chain gets the attribution. They are also written from the FLAG_EXIT thread for symbols already held. | Filter-effectiveness statistics drawn from shadow trades are biased and do not match real exits. SQLite I/O sits in the hot path. | Record all failing blocks per candidate, simulate with the same exit engine, and write asynchronously. |
| medium | 11327-11371; 7868-7869 | 1,4 | Units bug in volatility sizing. `calculate_volatility_position_size` expects `sl_pct` in **percent**, but receives `dynamic_sltp.sl_pct` or `bot_settings.sl_pct`, whose default is the **fraction** 0.03 (the config holds 1.0, in percent). With 0.03, `base_position = balance·2%/0.0003`, which always clips to **80% of balance**. That is then multiplied by `confluence_mult` (up to 1.5), giving **up to 120% of balance**. The log prints `SL=%0.0`. Inactive for the owner today (`vol_sizing_enabled` is absent). | If the owner switches it on, a single trade could take most of the account. | Normalise SL to a fraction everywhere and cap the final notional at the available balance. |
| medium | 11273-11283, 11331-11338, 11384-11390 | 3 | In dry-run, `get_balance` still makes a **signed real-account call** if API keys are present, so paper sizing depends on the live wallet. The fallbacks are inconsistent: smart and volatility sizing assume a balance of 1000, % mode assumes 50, and the live failure path returns 10, knowing it will be skipped. Nothing here checks MIN_NOTIONAL or the step size. | Paper results are not reproducible, and the keys are used even in paper mode. | Paper mode should use a simulated ledger balance, with no key usage. Enforce exchange filters in one place. |
| medium | 10563-10585, 10556-10561, 11190-11199 | 2 | ZigZag + AI mode returns the index of the **pivot bar**. ZigZag pivots are confirmed only after the price has moved `deviation_pct` away, so the pivot index is retroactive. Any backtest that fills at the pivot bar has look-ahead. The 3-bar freshness check (11223-11239) then rejects pivots confirmed more than 3 bars late. Live behaviour therefore differs from the plotted signals. | This mode is not used by the owner, but chart markers and backtest stats from it are invalid. | Timestamp the signal at the confirmation bar, not the pivot bar. |
| low | 11201-11246 | 1 | In Score Engine mode `candidate_idx = df_live.index[-1]` is the close_time of the still-open bar, which is in the future, so `age_seconds` is negative and the freshness check is a no-op. A timezone exception is logged and the signal passes (fail-open). | Harmless but misleading. | Skip the check for Score Engine mode, or use the bar time the engine actually scored. |
| low | 9513-9515 | 2 | The candle v2 volume average includes the current bar (`iloc[-20:]`), so the "spike" compares the bar partly with itself. Three Black Crows requires `o0 < c1` (a gap below the prior close), whereas the classic definition opens inside the prior body. The Evening Star does not require a small middle body to gap. With `min_strength=0.5`, DOJI_AT_HIGH (0.45) and weak HANGING_MAN or HARAMI only block when there is a volume spike. | Pattern semantics deviate from textbook definitions, which matters for anyone reimplementing from names. | Document or fix. See the exact rules below. |
| low | 9984-9985 | 2 | `rsi_direction = sign(rsi[-1] - rsi[-3])` uses a 2-bar difference and raw float signs (never 0 in practice). MOM_BLOCK therefore triggers when both the 15m and 1h RSI fell over 2 bars. | Fine, but call it what it is. | — |
| low | 10003-10011, 10183, 10280 | 6 | Logging is sampled with `random.random()`, so it is nondeterministic. The TF-score exception is logged only 1% of the time. | Errors are effectively invisible. | Use deterministic rate-limited logging. |
| low | 9848 vs 6726; 9829 vs 3239; 9694 vs 9470; 7411 vs 9237 | 6 | Duplicates: `_dmi_adx` is defined twice (the later one wins), `_ema` duplicates `ema`, the v1 and v2 candle detectors overlap, and `detect_rsi_divergence` (7411) overlaps `detect_rsi_divergence_leading`. `detect_short_term_momentum_leading` computes a `strength` that is never used for decisions. | More surface for divergence between paths. | Keep one of each. |
| low | 10590-10941 | 1 | Confluence (not used in Score Engine mode): the score can exceed 100 (×1.3). The confidence volume ratio uses the **open** last bar of `df_live`, so its partial volume makes it systematically low early in a bar (a time-of-bar bias). Regime is computed twice when `low_adx_block` is on. The SELL path labels its actions "ENTRY". MTF and regime vetoes apply to SELL too; exits are exempted only by the caller (14687). | Matters only if the owner switches the mode. | Clamp the score and use closed bars. |
| low | 11019, 11023-11026 | 5 | `st.session_state[f"_score_result_{symbol}"]` and `_GLOBAL_DATA_STORE["score_values"]` grow with every symbol ever scanned and are never pruned. | Slow memory growth with a rotating scanner list. | Prune on watchlist change. |

## Strategy notes (Score Engine MTF, which is what the owner runs)

### Data
- Binance `/api/v3/klines`, limit 300, for 15m, 1h and 4h. The DataFrame index is the bar **close_time** (UTC).
- In closed-bar mode (the effective default), drop the last row of each timeframe. A reimplementation should instead keep only bars with `close_time <= now`.
- When aligning in a backtest, use for each timeframe the latest bar whose close_time ≤ decision time.

### Indicators per timeframe (`_calculate_tf_score_parts`, needs ≥50 bars per TF by default)
- `ema_fast` = EMA(close, 9) and `ema_slow` = EMA(close, 21), both pandas `ewm(span, adjust=False)`.
- `BB` = SMA(close, 20) ± 2·std(close, 20), sample std.
- `RSI(14)` uses `method="sma"`: `up = max(Δ,0)`, `dn = max(-Δ,0)`, `RS = SMA14(up) / (SMA14(dn) + 1e-12)`, `RSI = 100 - 100/(1+RS)`. This is not Wilder.
- `vol_ma` = SMA(volume, 20).
- DI+/DI-/ADX(14) use Wilder smoothing: `ewm(alpha=1/14, min_periods=14, adjust=False)` on TR, +DM and -DM. +DM = up-move if up > down and up > 0, otherwise 0 (and symmetrically for -DM). `DX = 100·|DI+ - DI-| / (DI+ + DI-)`, and ADX is the same ewm of DX.
- Return None if the last RSI or ADX is NaN.

All features below use the last bar. `clamp` is to [0, 1].
- `trend_up = clamp((100·(close-ema21)/ema21 + 3)/6)`
- `ema_spread = clamp((100·(ema9-ema21)/ema21 + 2)/4)`
- `rsi_bull = clamp((RSI-30)/40)`
- `rsi_overheat = clamp((RSI-70)/15)`
- `bb_pos = (close-lower)/(upper-lower)`
- `bb_strength = clamp(bb_pos)`
- `bb_walk = clamp((bb_pos-0.5)/0.5)`
- `vol_ratio = vol/vol_ma`
- `vol_boost = clamp(0.3 + 0.7·clamp((vol_ratio-0.5)/1.5))`
- `adx_strength = clamp((ADX-15)/30)`
- `di_bias = clamp((DI+ - DI-)/40 + 0.5)`
- `rsi_direction = sign(RSI[-1] - RSI[-3])`

### Score
Let w4, w1 and w15 be the timeframe weights (owner: 0.3/0.4/0.3).
- `TREND = Σ_tf w_tf·(0.6·trend_up + 0.4·ema_spread)`
- `MOM = Σ w_tf·rsi_bull`
- `BB = Σ w_tf·(0.7·bb_strength + 0.3·bb_walk)`
- `VOL = 0.6·vol_boost_15m + 0.4·vol_boost_1h` (fixed weights)
- `REG = Σ w_tf·(0.7·adx_strength + 0.3·di_bias)`
- `RISK = 0.65·(0.5·oh15 + 0.3·oh1h + 0.2·oh4h) + 0.35·clamp((50 - RSI_4h)/10)`, where `oh` is `rsi_overheat`
- `SCORE = round(100·clamp(0.28·TREND + 0.22·MOM + 0.15·BB + 0.12·VOL + 0.23·REG - 0.15·RISK))`

If any timeframe has insufficient data, return score 50 and HOLD.

### Dynamic thresholds (from 4h ADX)

| 4h ADX | enter | exit |
|---|---|---|
| > 35 | E-2 | X+2 |
| ≤ 25 | E+2 | X-2 |
| otherwise | E | X |

The owner has E=80, X=75.

### Decision (first match wins)
1. `SCORE ≤ panic (50) and vol_boost_15m ≥ 0.6` → **PANIC_EXIT**.
2. `SCORE ≤ exit_thr` → **EXIT**.
3. `SCORE ≥ enter_thr` and `75 ≤ RSI15 ≤ 85` and `RSI1h ≥ 70` and `RSI4h ≥ 55` (owner values; the 85 is a default) → candidate ENTER. It then goes through blocks a to e in this order, and the first one that hits gives HOLD:
   - a. **DIV_BLOCK** (1h, lookback 20, needs ≥50 bars): `p1 = mean(close[-40:-20])`, `p2 = mean(close[-20:])`, and the same for RSI. Block if `100·(p2-p1)/p1 > 1` **and** `RSI2 - RSI1 < -3`. The threshold 0.20 is always met.
   - b. **VOL_BLOCK** (15m): `ratio = vol[-1] / mean(vol[-21:-1])`. Block if `ratio ≥ 1.0` and `close[-1] < open[-1]`.
   - c. **STM_BLOCK** (15m, lookback 7): `m = 100·(close[-1]/close[-8] - 1)`. Block if `m ≤ -1.0`.
   - d. **CANDLE_BLOCK** (1h, v2, min_tier 3, min_strength 0.5, volume_mult 1.5): see the patterns below. Block if a bearish pattern has strength ≥ 0.5.
   - e. **MOM_BLOCK**: `(rsi_direction_15m + rsi_direction_1h)/2 ≤ -0.5`.
   - If none of these hit → **ENTER**.
4. `SCORE ≥ enter_thr` but the RSI gates fail → HOLD (RSI_BLOCK or RSI_OVERBOUGHT_BLOCK).
5. Otherwise → HOLD.

### `fused_signal` post-filters on ENTER (all fail-open)
- If `low_adx_block` is on, run `detect_market_regime(df_live)` and drop the signal when ADX(14) **on the chart interval** is below 25.
- **MACD rising** on closed 1h bars: EMA12 - EMA26, signal EMA9, histogram in bps of price. Require `hist > 0` and `hist > hist_prev`.
- Re-check RSI, DIV and STM (redundant with the engine).
- Then the caller (outside this range) applies `regime_filter`: no BUY if `market_regime == "bear"`.

### Signal mapping
- EXIT or PANIC_EXIT → `SELL`.
- ENTER → `BUY`.
- The exit has no RSI condition.
- SL, TP and trailing exits live elsewhere. The owner runs a trailing SL with 1% / 9%.

### Candle v2 patterns (c0 = last bar, c1 = previous, c2, c3, c4)

Definitions used by the rules:
- `body = |c-o|`
- `range = h-l`
- `upper = h - max(o,c)`
- `lower = min(o,c) - l`
- `br = body/max(range, 1e-4)`
- `vs` = vol0 > 1.5 × mean(vol of the last 20 bars, including c0)

Patterns are checked in this order; the first match is returned.

| # | pattern | direction | rule | tier | strength |
|---|---|---|---|---|---|
| 1 | THREE_BLACK_CROWS | bearish | c0, c1 and c2 all red; c0 < c1 < c2 (closes); o0 < c1; o1 < c2; all br > 0.5 | 1 | 0.85, +0.15 if vs |
| 2 | EVENING_STAR | bearish | c2 green with br > 0.5; c1 br < 0.3; c0 red with br > 0.5; close0 < midpoint of c2's body | 1 | 0.8, +0.1 if l1 > top of c2's body (gap), +0.1 if vs |
| 3 | BEARISH_ENGULFING | bearish | c0 red, c1 green, o0 ≥ c1, close0 ≤ o1, body0 > body1 | 1 if vs, else 2 | min(0.85, 0.6 + 0.1·ratio), +0.15 if vs |
| 4 | GRAVESTONE_DOJI | bearish | br < 0.1, upper > 0.6·range, lower < 0.1·range | 2 | 0.70, +0.15 if vs |
| 5 | DARK_CLOUD_COVER | bearish | c1 green, c0 red, o0 > c1, o1 < close0 < midpoint of c1's body | 2 | min(0.75, 0.55 + 0.1·pen) + 0.1 if vs |
| 6 | SHOOTING_STAR | bearish | upper/body ≥ 2, lower ≤ body, br < 0.4 | 2 if vs, else 3 | min(0.75, 0.5 + 0.05·u/b), +0.15 if vs |
| 7 | BEARISH_HARAMI | bearish | c1 green with br > 0.5; c0 red with br < 0.5; o0 < c1; close0 > o1; h0 ≤ h1; l0 ≥ l1 | 3 | ≤ 0.55, +0.1 if vs, capped at 0.70 |
| 8 | HANGING_MAN | bearish | c1 > c4 and c1 > c3; lower/body ≥ 2; upper ≤ body; br < 0.4 | 3 | min(0.55, 0.4 + 0.03·l/b) + 0.1 if vs |
| 9 | DOJI_AT_HIGH | bearish | br < 0.1 and h0 ≥ 0.995 × max(high over the last 20 bars) | 3 | 0.45, +0.1 if vs |
| 10 | MORNING_STAR | bullish | — | — | — |
| 11 | BULLISH_ENGULFING | bullish | — | — | — |
| 12 | HAMMER | bullish | — | — | — |

The bullish patterns (10-12) never affect decisions.

### Sizing (owner)
Fixed 50 quote × `confluence_mult`. In Score Engine mode the confluence multiplier is 1.0, because confluence is disabled there.

### Reimplementation caveats
- Use the same RSI method (Cutler SMA) or recalibrate the thresholds.
- Decide on closed bars only, and fetch them at bar close.
- The strategy is long-only momentum chasing on overbought RSI with a 5-point score hysteresis. Expect many short round trips, so model fees and slippage on every exit.
