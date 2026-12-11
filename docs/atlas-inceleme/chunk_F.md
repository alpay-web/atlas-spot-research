# Chunk F review: ATLAS_v95.4.py lines 11399 to 14309

Coverage: 11399 to 14309. Every line was read in pieces of 400 lines or fewer. To check behaviour that this range relies on, I also read these lines outside the range: 1050-1110 (`COIN_SL_TP_PRESETS`, `get_sltp_for_symbol`), 1785-1792 (`_save_config`), 3030-3043 (seeding session_state from config), 6187-6612 (`dynamic_slip_retry_order`, `place_market_order_and_wait`), 6767-6797 (`calculate_dynamic_sl_tp`), 10590-10600 and 10885-10920 (confluence settings), 14715-14730 and 15338-15352 (the callers), 4950-4960 (the LWM UI-signal filter).

## Map

| Name | Line | What it does |
|---|---|---|
| `manual_market_order_for(symbol, side)` | 11399 | Manual BUY/SELL button handler. BUY sends a market buy for a hard-coded 50 quote units with `force_live=True`. SELL sells the tracked qty, or the whole wallet balance if no qty is tracked. On success or on a "no balance" error it closes the DB row and the RAM position. |
| `auto_trade(symbol, signal, ref_px)` | 11470 | Main automatic order path. It reads the global settings, resolves SL/TP (override, preset, global, ATR), then runs the BUY gates: kill-switch, LWM block, cooldown, loss-cooldown, quote ban, max-positions plus a RESERVING slot. It sends the BUY through `dynamic_slip_retry_order` and builds and saves the position (with or without SL/TP), plus analytics, LWM stop, Telegram and webhook. On failure it runs "partial fill recovery" from the wallet balance. SELL marks the position CLOSING, clamps qty to the wallet, places a market SELL with a slippage gate, closes the DB row, starts LWM tracking, or rolls back to OPEN. |
| `check_positions_for_sl_tp_REST(data_results)` | 12205 | REST fallback for SL/TP. For every OPEN/UPDATING_SL position it calls `_evaluate_position_sl_tp` with the REST price, saves the close synchronously and submits `_execute_sl_tp_order` to `_ORDER_EXECUTOR`, or persists a trailing-SL update and resets the status to OPEN. |
| `sync_settings_to_global()` | 12265 | Copies about 120 `st.session_state` keys, each with its own hard-coded fallback, into `_GLOBAL_DATA_STORE["settings"]` (this replaces the whole dict). Starts or stops the position price monitor depending on `enable_sl_tp`. |
| Top-level page setup | 12451-12527 | Clears the loading bar, sets the title, works out the autorefresh interval (bar-sync to :02 of each minute, minimum 2 s), starts the DB writer once, and initialises the watchlist from the global store or a default. |
| Sidebar settings UI | 12529-14303 | All the widgets. They are listed in the settings table below. Includes the shadow-trading "Analiz"/"Güncelle" buttons (12895-12965), scanner "Şimdi Tara"/"Derin Temizlik" cache clears (13307-13351), Telegram test (13362), the coin SL/TP override editor (13467-13567), kill-switch status and unpause (13873-13925), LWM live tracking display (14086-14103), and "Tüm Ayarları Kaydet" (14174-14293). |
| Tail | 14306-14308 | `_cleanup_old_cache_entries()` then `sync_settings_to_global()`. |

## Findings

| Sev | Lines | Cat | What is wrong | Why it matters for live paper-trading | Suggested fix |
|---|---|---|---|---|---|
| critical | 11718, 11830-11841, 11915-11916, 12104, 6604 | 1, 3 | **Dry-run never opens or closes a position.** In dry-run, `place_market_order_and_wait` marks the row `"⚪"`, and the comment at 6601 says this is deliberate. `auto_trade` only treats `ok == "🟢"` as a fill, so the "POZİSYON AÇILDI (DRY-RUN/RAM)" branches cannot run. A dry-run BUY falls into the failure/"partial fill recovery" branch, and a dry-run SELL rolls the position back to OPEN. | Today there is no working paper-trading mode. Any "dry-run" result the owner saw did not come from this path. | Write a real paper broker: simulated fills against the live order book (walk depth for market orders, fees, filters), its own paper position/PnL store, and fills marked as successful. |
| critical | 6370, 6418, 6505, 6580-6593 (called from 11702, 12098) | 3, 5 | Dry-run still needs **real API keys and real balances**. It reads `get_balance` for the quote and base assets and skips the BUY if the real wallet is below min-notional. A dry-run SELL sizes from the real base balance. | Paper trading cannot run without live trade keys. Paper results depend on whatever happens to be in the real account. | Paper mode should use a virtual balance and public market data only, with no keys. |
| critical | 11412, 11424 | 5 | Manual BUY passes `force_live=True`, so the UI "AL" button places a **real market order even when Dry-Run is on**. The amount is hard-coded to `D("50")` quote units (50 TRY is under min-notional on Binance TR), and **no position is recorded**, so SL/TP never manages the coins it buys. | A real order can go out from what the user believes is a simulation, and the bought coins are not tracked. | Respect `dry_run`, use the configured size, and register the position the same way as `auto_trade`. |
| high | 11417, 6433-6436 | 5, 4 | Manual SELL with no tracked position passes qty 0, which means "sell entire wallet balance" of the base asset, including holdings the bot never bought. | This can liquidate the user's own long-term holdings. | Never sell more than the bot-tracked qty. Refuse when nothing is tracked. |
| high | 11940-12011, 12085-12090 | 4, 5 | "Partial fill recovery" adopts **any** wallet balance of the base asset (≥ min-notional) as a bot position priced at the *current* price. It does this in dry-run too, into RAM. The SELL path then sells the **whole wallet** if it holds more than 105% of the DB qty. | A failed or slip-blocked BUY can turn the user's own coins into a bot position with a fake entry price, and the next SELL dumps them. PnL and stats are wrong. | Reconcile only from this order's `clientOrderId` fills (`myTrades`/`allOrders`) and never use the wallet balance. |
| high | 11662-11668, 11772-11775, 11866-11873, 6301, 6556 | 1, 4 | The reservation expires after 30 s, but one BUY can take up to 3×`dynamic_slip_delay` (default 15 s) plus an 18 s fill wait, so 33 s or more. A second thread can then "take over" the reservation. The first thread gets a real fill, sees `RESERVATION HIJACKED` or `RACE CONDITION`, and **returns without saving the position**. | Real coins are bought but untracked, and a double buy is possible. | Never drop a filled order. Merge the fill into the existing position. Make the reservation timeout longer than the worst-case order latency, or use a per-symbol lock. |
| high | 12098-12102, 12191-12196, 6388-6396 | 4, 3 | The signal SELL goes through `slip_block_thr` (owner: 0.2%). `_slip_exceeded` for SELL blocks when `ref - live > thr`, which means **exits are refused when price falls fast**. The position is reset to OPEN and waits for the next signal. | Losses can grow without limit while the bot repeatedly refuses to exit in a drop. In backtests, this kind of gate makes exits look better than they would be. | Never slippage-gate protective exits. Model real exit cost from depth instead. |
| high | 12201-12203 vs 12177-12188 | 1 | The SELL error classification is string-matched on Turkish and English text. Any note containing "insufficient" (for example a Binance `-2010` error caused by a locked balance) **deletes the position from DB and RAM** while the coins may still be held. | The position desyncs from the account and the coins are left unmanaged. | Classify on Binance error codes. Re-query the balance before closing the record. |
| high | 12265-12437 together with conditional widgets 12554, 12570, 12717, 12748, 12779, 12810, 13086, 13105, 13159, 13426, 13586, 13668, 13697, 13828, 13884, 13954, 14034, 14127 | 1 | Streamlit removes the session_state of widgets that were not rendered in a run. Any setting behind an `if` then silently reverts to the **sync fallback**, and that fallback often differs from both the UI default and the saved config. Examples: unchecking "use_ai" sets global `ai_mode` to `"ZigZag + AI onay"` (12336) while the UI says "ZigZag-only" (13273). The Score Engine RSI caps fall back to `enter_rsi_15m_max=85` and `enter_rsi_4h_min=45` (UI 95 and 35). `lwm_ui_buy_signal_filter` falls back to True. | What the threads trade on is not what the UI shows. Reproducing a run is impossible. | Keep one settings dataclass with one set of defaults. Persist values independently of widget rendering (keys not owned by widgets, or `st.session_state[k] = st.session_state[k]`). |
| high | 14174-14290, 1785-1790 | 1, 6 | `_save_config` **overwrites** `config.json` with only the keys listed, which is about 75 of about 120. It drops `interval_select`, depth/deviation/backstep, `bar_sync_mode`, `enter_rsi_15m_max`, candle/divergence/volume-spike/STM/shadow, `min_bars_mode`, `partial_tp_*`, `dynamic_slip_*`, `max_open_positions`, `entry_offset`/`strong_entry_threshold`/`weak_offset`/`near_miss_distance`/`size_mult_*`, `smc_exit_filter`, `vol_sizing_enabled`, `scanner_mode`, `exit_block_mode`. | Every restart returns to defaults for those keys. The owner's config shows this: none of them are present. Whatever produced the claimed backtest numbers cannot be reproduced from config. | Save the full settings object and merge with the existing file. Version it. |
| high | 13392, 12271, 15342, 12466-12527 | 5, 1 | Every browser tab or session runs the whole script and calls `sync_settings_to_global()`, which **replaces** the global settings, including `dry_run`, API keys and `enable_sl_tp`. `enable_auto_trade` is session-local and not synced. Two tabs with different dry_run or auto-trade states fight each other, and each tab with auto-trade runs its own signal loop. | Live vs dry-run can flip every refresh, and orders can be duplicated. | Hold settings in one process-level store that the UI edits explicitly. Run trading in one worker, not inside Streamlit reruns. |
| high | 12271-12273, 14178-14184, 13533-13534, 13370 | 5 | API key, secret, Telegram token and webhook URL are kept in the global settings dict (passed whole as `bot_settings` into order code) and written **plaintext** to `config.json`. The keys are also seeded into session_state (3034-3043). | A leaked config or log dump gives full account access. Live trade keys are not needed for paper trading. | Use env/keyring. Never put secrets into a settings dict that gets passed around or saved. Paper mode should need no keys. |
| medium | 12478-12479, 13911-13912 (also 14584, 16007) | 1 | When bar-sync is on, `import datetime` at module scope **rebinds the global `datetime` class to the module**. Later code in the same run that calls `datetime.fromisoformat` or `datetime.now()` fails; at 13911 the bare `except` hides it. Line 14584 uses `datetime.datetime.now()`, which fails when bar-sync is **off**. | The kill-switch remaining-time display breaks, and the code after 14478 behaves differently depending on a checkbox. | Use `from datetime import datetime as _dt` locally, or `time.time()`. |
| medium | 12476-12492 | 2 | "Bar Sync" refreshes at :02 of every minute using the local wall clock, whatever the bar interval is (default 5m, signal TFs 15m/1h/4h). It does not make data closed-bar, and `include_open_candle` defaults to True (12587, 12370). | Live signals use forming candles (repainting), so a closed-bar backtest does not match live. | Trigger on exchange-time bar close of the signal TF, use only closed bars, and set `include_open_candle=False` by default. |
| medium | 11472-11566 | 5 | `_global_settings_lock` is held while doing ATR maths, taking `_KLINE_CACHE_LOCK`, and random logging. `bot_settings` is a reference to the shared dict, read again later outside the lock (11612, 11645). | Lock-order inversion can deadlock, and settings can be read torn. | Copy the settings under the lock (`dict(...)`), release it, then compute. |
| medium | 11794 | 1 | `'df_live' in dir()` is always False inside `auto_trade`, so `regime` is always "unknown" in analytics. `st.session_state` is read from what may be a worker thread (11791, 11887), and the exception is swallowed. | Analytics used to "tune" filters are missing their inputs. | Pass the regime and score into `auto_trade` explicitly. |
| medium | 11718-11762, 12111-12119 | 3 | Fees are ignored. `entry_price` is the raw avg price and `qty` is the gross `executedQty` (the commission may have been taken in the base asset). PnL in Telegram and analytics is gross. The only fee handling is a 0.2% headroom at 6518. | Win rate and PF are overstated. With a 1% trailing stop and 0.1%×2 taker fees, fees are about 20% of every stop-out. | Record commission from the fills and compute net PnL everywhere. |
| medium | 6277, 11702-11712 | 3 | The "slippage" gate compares the live last/WS price with `ref_px` (the signal reference, a pivot or bar low/high), not with book depth. The dynamic version waits up to 15 s and re-checks. It is an entry-drift filter, not slippage, and the sleep blocks the calling Streamlit thread. | It does not model the real market-order cost (spread plus depth walk) and adds hidden latency. | Estimate fill VWAP from the L2 book for the order size, and gate on that. |
| medium | 11604-11636 | 4 | The buy cooldown timestamp is set **before** the order. A failed or blocked BUY still starts the 60 s cooldown. The cooldown only applies between BUYs, so a SELL followed by an immediate re-BUY is only limited by LWM and loss-cooldown. | Cooldown semantics are unclear for the backtest/live comparison. | Stamp the cooldown on fill and on exit. Document it. |
| medium | 13405 | 1 | `st.slider(..., 1, 100, 10.0)` mixes int bounds with a float default. Streamlit raises a mixed-type error, so choosing "Yüzdesel (%)" crashes the sidebar. | Percent sizing is unusable. | Use consistent types. |
| medium | 13618-13624 | 1 | The `sl_pct` minimum is 0.01 in trailing mode and 0.1 in fixed mode, and the key is shared. A trailing value below 0.1 (the fallback default is **0.03%**) raises a below-min error when the user switches to Fixed. A 0.03% trailing stop is also below one tick or the spread on most coins. | Crash, plus a nonsensical default. If a backtest used a 0.03% trailing stop on bar data, it would produce exactly the "83% WR" kind of artefact. | Use separate keys per mode. Set a realistic minimum (≥ 2×spread+fees). |
| medium | 12289/12293 (dup), 12288-12289, 13589-13596, 1107, 6767 | 1, 6 | The ATR TP multiplier default is **3.0** in sync, save and `auto_trade`, but **7.0** in the UI, `get_sltp_for_symbol` and `calculate_dynamic_sl_tp`. `atr_tp_mult` is assigned twice in sync. | Turning ATR on gives a different R:R depending on which path read it. | Use one default. |
| medium | 12336, 14201, 12555 | 1 | The `ai_mode` default is "ZigZag + AI onay" in sync and save but "Score Engine (MTF)" in the UI. `interval_select` falls back to "15dk" in sync but "5dk" in the UI (12539). The watchlist default mixes `BTCTRY` with USDT pairs (12358, 12519, 13471). | Mode and TF depend on which code path ran first. | Use one defaults table. |
| medium | 12380-12383 vs 12655-12671 | 2 | The entry RSI defaults differ: sync 40/85/65/45 vs UI 35/95/65/35, with comments saying "BACKTEST UYUMLU". The owner config has 75/–/70/55 and no 15m max. | The rules are curve-fit per version, and the effective rule set is undocumented. | Freeze and version the rule set, and test it walk-forward. |
| medium | 13736-13740, owner config | 4 | No validation of the Smart Exit tier ordering. The owner config has `rsi_warning=90 > rsi_danger=85`, `rsi_climax=97`, with `smart_exit_auto` and `volume_climax_auto` both True. | The tier logic is inverted. Auto exits fire on rules that conflict. | Enforce warning < danger < climax. |
| medium | 13882-13903, 14287-14288 | 4, 1 | Kill-switch settings mutate `ks_mgr.config` directly on every rerun from the widget state. The saved `ks_max_consecutive_loss`/`ks_pause_duration` are never read back (no reader in the file). There is no daily-loss or drawdown limit in the UI, only consecutive losses. | The protection resets on restart and is weak. | Persist the kill-switch config and add max daily loss and max drawdown. |
| medium | 12205-12261 | 4 | REST SL/TP uses whatever price `data_results` holds. Its age depends on refresh (owner `refresh_interval_sec=60`; 4 s only when WS is off and positions exist). There is no staleness check. The close is saved as CLOSING *before* the executor runs, so if the executor queue stalls the position stays CLOSING and needs `fix_stuck_positions` (60 s). | Stops can execute late at stale prices. | Timestamp prices and reject stale ones. Use the WS book price for stops. |
| low | 13149, 12365, 14256 | 6 | `confluence_enabled` is set to a local False in Score Engine mode, but the key falls back to True in sync. No code outside UI, sync and save reads it, so it is a dead setting. `smc_exit_filter`, `exit_block_mode` and `ai_prob_thr` are also only written, never consumed (grep). | It gives the user a false sense of control. | Delete or wire up. |
| low | 14090 | 1 | Reads `st.session_state["ai_mode_select"]`, which does not exist (the key is `ai_mode`), so the label is always "Skor". | Cosmetic. | Fix the key. |
| low | 12531, 13009, 13400, 13572 | 1 | `.index(config_value)` raises ValueError if the config holds an unknown string. `smc_exit_filter` index expects an int while sync stores the label string (12350). `candle_version`/`candle_min_tier` ignore config (index hard-coded). | Startup crash on an edited config. | Validate against the options and fall back. |
| low | 12544-12546 | 1 | ZigZag depth 15, deviation 1.2 and backstep 2 are hard-coded slider defaults, not read from or saved to config. | ZigZag parameters reset every restart. | Persist them. |
| low | 12941-12954 | 5 | The shadow update opens `sqlite3.connect("atlas_trades.db")` directly with a relative path and calls `api.binance.com` with no exchange selection, swallowing all errors. | It can update the wrong DB or use the wrong venue. | Use `get_db_conn()` and the shared HTTP client. |
| low | 11959, 12075 | 1 | `symbol.replace("USDT","").replace("BUSD","").replace("USDC","")` breaks for symbols such as `USDCUSDT` or `BUSDUSDT`. `base_asset_of()` already exists (6418). | The wrong asset balance is read. | Use the exchangeInfo base asset. |
| low | 11506-11511, 11564, 11715 | 6 | Logging is sampled with `random.randint`. | Errors are missed non-deterministically. | Use rate-limited logging keyed by symbol and event. |
| low | 11680-11697 | 6 | The position check is repeated right after the same check under the lock (the comment admits it is redundant). The analytics-entry and LWM-stop blocks are duplicated between the SL/TP and no-SL/TP branches (11746-11841 vs 11847-11916). The recovered-position dict misses the partial-TP and ATR fields. | It is easy for the two branches to drift apart, and they already have. | Use one `open_position()` helper. |

## Settings table (UI key → default → config key → global fallback)

"UI default" is the value the widget uses when the key is missing from config. "Sync fallback" is the value from `sync_settings_to_global`, which is used when the widget was not rendered. "Saved" shows whether the key is written by the save button and the fallback it uses there. "Owner" is the value in `atlas_config.redacted.json`. Unless noted, the config key and the session key have the same name.

| Session/config key | Widget (line) | UI default | Sync fallback (line) | Saved? (fallback) | Owner |
|---|---|---|---|---|---|
| exchange | selectbox 12531 | "Binance TR" | None (12274) | yes | Binance Global |
| api_key_input / secret_input | text_input 12533-34 | "" | None | yes (plaintext) | redacted |
| interval_select | selectbox 12540 (1dk/5dk/15dk/1s/4s → 1m/5m/15m/1h/4h) | session or **"5dk"**; not from config | **"15dk"** (12355) | **no** | (absent) |
| depth / deviation / backstep | sliders 12544-46 | 15 / 1.2 / 2 (hard-coded) | not synced | no | absent |
| use_ai | checkbox 12552 | True | True | yes | True |
| ai_mode | radio 12564 | "Score Engine (MTF)" | **"ZigZag + AI onay"** | yes ("ZigZag + AI onay") | Score Engine (MTF) |
| bar_sync_mode | checkbox 12577 | False | False | **no** | absent |
| include_open_candle | checkbox 12585 | **True** | True | yes | True |
| rsi_method | selectbox 12596 (wilder/ema/sma) | "sma" | "sma" | yes | sma |
| score_enter / score_exit / score_hold / score_panic | sliders 12607-12627 (0-90) | 60 / 60 / 55 / 25 | 60/60/55/25 | yes | 80 / 75 / 60 / 50 |
| score_w_4h / _1h / _15m | sliders 12635-39 | 0.35/0.35/0.30 (sum only warned) | same | yes | 0.3/0.4/0.3 |
| enter_rsi_15m_min | slider 12654 (30-90 step 5) | **35** | **40** | yes (40) | 75 |
| enter_rsi_15m_max | slider 12660 (50-99) | **95** | **85** | **no** | absent → 95 |
| enter_rsi_1h_min | 12665 | 65 | 65 | yes | 70 |
| enter_rsi_4h_min | 12670 | **35** | **45** | yes (45) | 55 |
| exit_rsi_15m_max / exit_rsi_1h_max | 12679/12684 | 75 / 65 | 75 / 65 | yes | 80 / 80 |
| momentum_filter_enabled | 12697 | True (block if 15m+1h momentum ≤ -0.5) | True | yes | True |
| divergence_enabled / _lookback / _threshold | 12711/12720/12728 | True / 20 (5-20) / 20 (10-50) | True/20/20 | no | absent |
| volume_spike_enabled / _threshold / _lookback | 12742/12751/12759 | True / 1.0x / 20 | True/1.0/20 | no | absent |
| stm_enabled / stm_lookback / stm_threshold | 12773/12782/12790 | True / 7 / 1.0% | True/7/1.0 | no | absent |
| candle_enabled / candle_version / candle_min_tier / candle_min_strength | 12804/12812/12827/12840 | True / 2 (index fixed) / 3 (index fixed) / 0.5 | True/2/3/0.5 | no | absent |
| shadow_trading_enabled | 12863 | True | True | no | absent |
| exit_block_mode | selectbox 12873 | "log" | not synced, not consumed | no | absent |
| min_bars_mode | radio 12975 | "Standart (50/50/50)" | not synced (read from session at 10075) | no | absent |
| ai_train_mode | radio 13005 (120/300/600/1200 bars) | "Riskli (300 Bar)" | same | yes | Yüksek Risk (120 Bar) |
| ai_thr_mode | 13014 | "Otomatik (ADX/EMA/ATR)" | same | yes | Manuel (slaytlarla) |
| ai_buy_thr / ai_sell_thr | 13023-24 (only when Manuel) | 0.80 / 0.70 | same | yes | 0.92 / 0.49 |
| ai_intrabar | 13028 | False | False | yes | True |
| ai_train_bars | 13261 (300-10000) | 8000 | 8000 | yes | 8000 |
| regime_filter | 13042 | False | False | yes | True |
| adx_threshold | 13051 (15-50) | 25 | 25 | yes | 25 |
| low_adx_block | 13060 | False | False | yes | True |
| macd_rising_filter | 13069 | True | True | yes | True |
| mtf_filter / mtf_ema_period | 13078 / 13088 (50/100/200) | False / 200 | False / 200 | yes | False / 200 |
| smc_filter / smc_min_strength / smc_exit_filter | 13098/13107/13116 | False / 1 / index 0 | False/1/"0 - Kapalı…" | filter+strength yes; exit no | True / 1 / – |
| sentiment_filter | 13130 | False | False | yes | False |
| confluence_enabled | 13152 (hidden in Score Engine) | True | True | yes | True (dead) |
| min_buy_score / min_sell_score | 13163/13171 (30-90 step 5) | 70 / 50 | 70/50 | yes | 70 / 50 |
| entry_offset / strong_entry_threshold / weak_offset / near_miss_distance | 13185/13193/13202/13210 | 10 / 90 / 15 / 5 | not synced (read from session at 14715) | no | absent |
| size_mult_strong / _entry / _weak | 13221/13229/13237 | 1.5 / 1.0 / 0.7 | not synced | no | absent |
| enable_scanner / scanner_quote / scanner_top_n / scanner_mode / scanner_min_vol / scanner_interval_min | 13277/13282/13285/13291/13296/13299 | False / TRY if Binance TR else USDT / 7 / "En Çok Yükselenler" / 500k TRY or 1M USDT / 30 min | not synced | yes except scanner_mode | True / USDT / 7 / – / 500000 / 240 |
| enable_telegram_checkbox / telegram_token_input / telegram_chat_id_input / webhook_url | 13355-13370 | False / "" / "" / "" | same | yes | True / redacted / redacted / "" |
| enable_auto_trade | 13374 | **False, not from config** | not synced (session-local, 15342) | no | – |
| max_open_positions | 13380 (1-100) | **3, not from config** | 3 | **no** | – |
| use_ws | 13388 | True | True | yes | True |
| dry_run | 13392 | **True, not from config** | True | no | – |
| trade_amount_type | 13399 | "Sabit Miktar" | same | yes | Sabit Miktar |
| trade_amount_pct | 13405 (1-100, crashes on float) | 10.0 | 10.0 | yes | 10.0 |
| trade_amount_fixed | 13409 (10-100000 quote) | 50.0 | 50.0 | yes | 50.0 |
| slip_block_thr_pct | 13412 (0-3%) | 0.5% | 0.5 | yes | 0.2 |
| dynamic_slip_enabled / dynamic_slip_base / dynamic_slip_delay | 13419/13430/13438 | True / 0.05% (levels ×1,2,3,4) / 5 s | True/0.05/5.0 | **no** | absent → on |
| enable_sl_tp | 13453 | False | False | yes | True |
| smart_preset_enabled | 13459 | True | True | yes | False |
| coin_sltp_overrides | editor 13467-13567 (FIXED SL 3%/TP 9%; ATR 3×/6×; exit 60) | {} | {} | yes | {} |
| sl_tp_mode_radio | 13570 ("Sabit SL/TP" / "İz Süren Stop (Trailing SL)") | "Sabit SL/TP" | same | yes | Trailing |
| atr_sl_enabled / atr_sl_mult / atr_tp_mult | 13579/13590/13597 | False / 3.5 / **7.0** | False / 3.5 / **3.0** | yes (3.0) | False / 3.5 / 3.0 |
| sl_pct | 13623 (trailing 0.01-10 step 0.01; fixed 0.1-10) | 0.03 if trailing else 2.0 | **0.03** | yes (0.03) | **1.0** |
| tp_pct | 13640 (0.1-10; disabled in trailing/ATR) | 3.0 | 3.0 | yes | 9.0 |
| partial_tp_enabled / partial_tp1_mult / partial_tp2_mult | 13660/13672/13679 (×SL%) | False / 1.5 / 3.0 | same | **no** | absent |
| smart_exit_enabled / smart_exit_auto | 13690/13768 | False / False | same | yes | True / True |
| rsi_climax / rsi_danger / rsi_warning | 13722/13729/13736 | 85 / 80 / 70 (5m preset 80/75/65) | same | yes | 97 / 85 / **90** |
| bb_exit_pct / volume_climax_mult / volume_climax_auto | 13745/13752/13760 | 2.0% / 3.0x / False (5m preset 1.0/2.0) | same | yes | 5.0 / 5.0 / True |
| flag_exit_enabled | 13789 | False | False | yes | False |
| vol_sizing_enabled | 13812 | False | False | **no** | absent |
| smart_sizing_enabled | 13821 | False | False | yes | False |
| base_risk_pct | 13830 (0.5-5) | 2.0 | 2.0 | yes | 2.0 |
| kill_switch_enabled | 13876 | False | False | yes | True |
| ks_max_consecutive_loss / ks_pause_duration | 13887/13896 | ks_mgr.config (5 / 60 min) | not synced | saved but **never loaded** | 5 / 60 |
| lwm_enabled (session key `lwm_enabled_checkbox`) | 13934 | lwm_mgr.config, then config, then True | True | yes | True |
| lwm_sell_enabled (`lwm_sell_enabled_checkbox`) | 13946 | same, True | True | yes | False |
| lwm_reentry_thr / lwm_min_drop / lwm_ai_min | 13957/13968/13988 | 0.7% / 0.5% / 0.20 (×100 = score in Score Engine) | same | yes | 1.0 / 2.5 / 0.5 |
| lwm_max_reentry / lwm_max_upside | 14001/14014 | 15 / 3.0% | same | yes | 20 / 2.5 |
| lwm_use_filters | 14026 | False | False | yes | True |
| lwm_bullish_div/buy_pressure/bullish_stm/bullish_candle_filter | 14038-14067 | False ×4 | False ×4 | yes | True ×4 |
| lwm_ui_buy_signal_filter | 14070 | True | True (also when hidden) | yes | True |
| cooldown_seconds | 14109 (30-300 step 30) | 60 | 60 | yes | 60 |
| loss_cooldown_enabled / loss_cd_small_threshold / loss_cd_large_threshold / loss_cd_small_sec / loss_cd_medium_sec / loss_cd_large_sec | 14120-14165 | True / 0.5% / 1.0% / 300 / 600 / 900 s | same | yes | same |
| refresh_interval_sec | 14297 (3-60) | 10 | not synced | yes | 60 |
| ai_prob_thr | none | – | – | saved only (dead) | 0.6 |

The ATR sub-keys are mapped inside `auto_trade` too. `get_sltp_for_symbol` has this priority: manual override (FIXED: SL%/TP%; ATR: multipliers), then the preset if `smart_preset_enabled`, then the global setting. A FIXED preset or override replaces `sl_pct`/`tp_pct`. An ATR one forces `atr_sl_enabled=True` and uses its multipliers.

## Strategy notes

These are the parameters, rules and execution behaviour visible in this range. The signal computation itself lives elsewhere, and the rules below come from the UI captions and help text.

- **Signal engine (owner: "Score Engine (MTF)")**: the score is built from EMA, Bollinger, RSI, volume and DMI/ADX on the fixed TFs 15m/1h/4h, weighted 4h 0.30, 1h 0.40, 15m 0.30 (owner). RSI method is "sma" (not Wilder), and the open candle is included (`include_open_candle=True`), so this repaints.
  - ENTER: Score ≥ `score_enter` (owner 80), 15m RSI in [`enter_rsi_15m_min` 75, `enter_rsi_15m_max` 95], 1h RSI ≥ 70, 4h RSI ≥ 55. This is a momentum/overbought chase.
  - EXIT: Score ≤ `score_exit` (75), 15m RSI < `exit_rsi_15m_max` (80), 1h RSI < 80. There is also HOLD floor 60 and PANIC 50.
- **Entry veto filters** (each blocks ENTER):
  - Momentum filter: 15m+1h momentum ≤ -0.5.
  - Bearish RSI divergence: lookback 20, minimum strength 20%. Swing-based, so it may repaint.
  - Red volume spike: ≥ 1.0× the 20-bar average volume, which with a threshold of 1.0 means any above-average red bar.
  - STM: drop of at least 1.0% over the last 7 bars.
  - Bearish candle pattern of tier ≤ 3 and strength ≥ 0.5. Tier 1: evening star, three black crows. Tier 2: bearish engulfing, dark cloud, gravestone. Tier 3: shooting star, hanging man, harami, doji.
  - MACD rising: histogram > 0 and above the previous bar.
  - Regime BEAR block (owner on).
  - Low-ADX block: ADX < 25 (owner on).
  - SMC ≥ 1 concept (owner on).
  - MTF EMA200 on the higher TF (owner off).
  - Min bars: 50/50/50 (or 30/20/10, or 20/20/20).
- **Confluence** (computed even in Score Engine mode, at 14715): AI 50, SMC 25, Regime 20, Sentiment 5. MTF is a veto. Tiers: WEAK ≥ `min_buy_score` (70) with size ×0.7, ENTRY ≥ 70+`entry_offset`(10) = 80 with ×1.0, STRONG ≥ 90 with ×1.5. The multiplier scales the trade notional in `get_trade_notional`.
- **Sizing**: fixed 50 quote, or % of quote balance. Optional volatility sizing (risk$ = balance × `base_risk_pct` 2% / SL%). Optional smart sizing: score ≥ 70 gives 1.5x, 60-70 gives 1x, < 60 gives 0.7x; BULL 1x, RANGE 0.6x, BEAR 0.4x; 3 losses in a row gives 0.5x. Maximum 3 open positions. BUY affordability is capped at 99.8% of the free quote.
- **Order execution**: market BUY by `quoteOrderQty`, with a fallback to `quantity` rounded to step. Market SELL by base qty clamped to the wallet. The fill is polled every 0.4 s for up to 18 s. Entry gate: live (WS < 60 s old, else REST last/avgPrice) vs `ref_px`, with thresholds 0.05%, 0.10%, 0.15%, 0.20% and 5 s waits between them. The exit gate uses fixed `slip_block_thr_pct` (owner 0.2%). There is no depth/VWAP model and no fee accounting.
- **Stops and exits** (owner: trailing):
  - Trailing: SL = entry×(1−1.0%), the HWM is stored in the `tp` field, and the SL trails at 1.0% below the HWM. In fixed mode SL = entry×(1−sl%) and TP = entry×(1+tp%).
  - ATR mode: SL% = clamp(ATR14%×3.5, 0.5, 8) and TP% = clamp(ATR14%×mult, 1, 15). The value is cached for 5 minutes and computed from the KLINE cache of whatever TF is cached.
  - Partial TP: TP1 = SL%×1.5 and TP2 = SL%×3.0, 50/50 split, then the SL moves to breakeven.
  - Smart exit (owner auto on): RSI climax 97 means a hard exit. In the danger tier (85) it sells with divergence, otherwise it tightens the stop to 0.5%. In the warning tier (90, inverted vs danger) it sells 50% with divergence. It also exits on a BB overshoot of 5% and on a volume climax of 5× (auto).
  - FLAG_EXIT (off): exit as soon as any of these fails: 15m RSI in 35-95, 1h RSI ≥ 65, 4h RSI ≥ 35, MACD rising, no bearish divergence, no STM drop.
- **Re-entry, cooldowns, kill-switch**:
  - Per-symbol BUY cooldown of 60 s, stamped before the order.
  - Loss cooldown: under 0.5% loss gives 300 s, 0.5-1.0% gives 600 s, over 1.0% gives 900 s.
  - Quote-insufficient ban of 60 s.
  - Kill switch (owner on): 5 losses in a row pause trading for 60 minutes.
  - LWM re-entry after an SL (and after a SELL if enabled, owner off): wait for a drop of ≥ 2.5% from the exit, then re-enter on a 1.0% bounce off the low-water mark, up to 20 times per symbol. It is abandoned at +2.5% upside or when score/100 falls below 0.5. With the owner's filters on, re-entry needs bullish divergence, a buy-pressure volume spike, bullish STM, a bullish candle and a UI BUY signal.
  - The AI BUY is blocked while a symbol is in LWM tracking.
- **Universe**: the scanner picks the top 7 USDT pairs by "En Çok Yükselenler" (top gainers) with 24h volume ≥ 500k, every 240 minutes. The owner's watchlist is small-cap gainers (NOM, ZKC, AUCTION, DUSK, GPS, AXL, G). This is selection and survivorship bias toward pumped coins, combined with momentum-chase entry thresholds.

## 10-line summary

1. **Dry-run is broken**: dry-run fills are marked "⚪" and `auto_trade` only accepts "🟢", so no paper position is ever opened or closed (11718, 6604). There is no working paper mode today.
2. Dry-run still needs real API keys and real wallet balances (6370, 6505, 6584), so paper trading cannot be separated from the live account.
3. The manual BUY button sends a **real** order even in dry-run (`force_live=True`, 11424), for a hard-coded 50 quote units, and records no position.
4. Manual SELL and "partial fill recovery" adopt or sell the **whole wallet balance** of the coin (11417, 11940-12011, 12085-12090), including coins the bot never bought.
5. The 30 s reservation expiry is shorter than the worst-case order time (about 33 s+). A filled order can be dropped as "hijacked" and left untracked, and a double buy is possible (11664, 11773).
6. SELL exits are blocked when price falls faster than the 0.2% "slippage" gate (12098, 6388). Exits get refused in exactly the drops where they matter most.
7. Settings drift: hidden widgets fall back to sync defaults that differ from the UI and the config. `_save_config` overwrites the file and drops about 45 keys, including the bar interval, RSI caps, dynamic slip and max positions. Multiple browser tabs overwrite the global settings, including `dry_run`.
8. Fees are never counted in entry price or PnL. The "slippage" check is last price vs signal price, not order-book depth. `include_open_candle=True` with RSI "sma" makes live signals repaint, and bar-sync fires every minute regardless of TF.
9. The owner's config is a momentum chase on scanned top-gainer small caps: 15m RSI ≥ 75, 1h ≥ 70, score ≥ 80, 1% trailing stop. Fees of about 0.2% per round trip eat a large share of each stop. The Smart Exit tiers are inverted (warning 90 > danger 85).
10. Smaller items: the `import datetime` shadowing bug (12478), a percent-sizing slider type crash (13405), an sl_pct min/max crash, and dead settings (`confluence_enabled`, `exit_block_mode`, `smc_exit_filter`, `ai_prob_thr`; kill-switch keys saved but never loaded). Secrets are stored in plaintext config and in the shared settings dict.
