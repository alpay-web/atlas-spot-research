# Chunk A review: ATLAS_v95.4.py lines 1-2516

Coverage: read lines 1 to 2516 (all of them, in pieces of at most 400 lines). Outside the range I only looked at call sites to confirm behaviour: lines 2850-2866, 3010-3024, 4095-4116, and grep hits for LWM config writes at 13942-14022.

## Map

| Name | Line | What it does |
|---|---|---|
| Header changelog | 1-296 | Version history (v25 to v95.4), shadow-trading design notes, TODO SQL, and the claimed AVAX 180-day backtest numbers (+335%, WR 83.1%, PF 30.96). |
| Imports | 298-330 | stdlib, numpy/pandas/plotly/requests/streamlit/websocket. Optional xgboost and ta. `sys`, `ThreadPoolExecutor` and `atexit` are imported more than once. |
| `_lwm_log` | 341 | Writes an LWM log line through `_append_log_txt`, or falls back to print. |
| `LWMTrackingStatus` | 348 | Enum: waiting_drop / tracking_lwm / ready_reentry / stopped. Never used (the code uses plain strings). |
| `LWMTrackingData` | 355 | Dataclass for tracking data. Never used (the code uses dicts). |
| `LWMReentryManager` | 373 | Low-water-mark re-entry state machine run after an SL or SELL exit. |
| `.__init__` | 382 | Points `config` at the module-global `_GLOBAL_LWM_CONFIG`, takes the global RLock, sets up stats counters. |
| `._tracking` | 400 | Property that returns every tracking record from storage. |
| `.is_enabled` | 405 | True if `enabled` OR `sell_enabled`, in either the config or the global settings. |
| `.start_tracking` | 420 | Creates or refreshes a tracking record after an exit. Checks the max-symbols limit and the start score threshold. |
| `.update` | 502 | Runs on each price tick. Applies the score floor and the reentry-count limit, then calls the handler for the current state and saves the record. |
| `._handle_waiting_drop_v70` | 548 | Abandons tracking if price is `max_upside%` above the SL price. Tracks the low. Moves to tracking_lwm once price is `min_drop%` below the SL price. |
| `._handle_tracking_lwm_v70` | 575 | Abandons on upside, tracks the low, and moves to ready_reentry when price is at least `lwm*(1+thr%)` and `last_pup >= 0.5`. |
| `.should_reentry` | 616 | If status is ready_reentry and there have been at least `min_price_updates` updates, sets status to `stopped` and returns True. |
| `.get_reentry_price` / `.get_tracking_data` | 636 / 644 | Read accessors. |
| `.stop_tracking` / `._stop_tracking` | 649 / 653 | Deletes the record and bumps the stats counter. |
| `.mark_reentry_done` | 675 | Adds 1 to `reentry_count`. At the limit it stops tracking, otherwise it sets status back to waiting_drop with `lwm = reentry_price`. |
| `.get_all_tracking` / `.get_stats` | 697 / 706 | Lists records (`get_all_tracking` leaves out stopped ones) and returns stats. |
| `_GLOBAL_LWM_CONFIG` / `_GLOBAL_LWM_LOCK` | 722 / 735 | LWM defaults (thr 0.7, drop 0.5, ai_min 0.2, max 15, upside 3.0, timeout 24h, max symbols 10, min updates 5). |
| `_init_lwm_table` | 741 | Does nothing. |
| `_get_lwm_storage` | 757 | `st.cache_resource` dict holding the tracking records and an RLock. This is the real LWM storage, in RAM. |
| `_lwm_db_save/_delete/_get_all/_get` | 766-791 | Copy-in/copy-out access to the RAM storage. The "_db_" names are misleading. |
| `_get_cached_lwm_manager` | 804 | Cached singleton manager. Loads LWM parameters from atlas_config.json once. |
| `get_lwm_manager` | 841 | Returns the singleton and copies `enabled`/`sell_enabled` into the current rerun's `_GLOBAL_LWM_CONFIG`, which is a different dict from the one the manager uses (see F12). |
| Cache dicts | 873-900 | Module-level kline / AI / top-movers / MTF(300s) / SMC(30s) / sentiment(30s) / active-symbols(3600s) caches, each with a lock. |
| `_ensure_cache_fresh` | 904 | Clears the kline, AI and movers caches when a new browser session starts. |
| Page setup / progress bar / autorefresh import | 935-957 | Streamlit page setup. |
| `API_CONFIG` | 964 | REST and WS URLs for Binance.com and Binance TR. |
| `LWM_REENTRY_CONFIG` | 984 | Second copy of the LWM config. Unused. |
| `get_api_url` | 995 | Picks the TR or global URL. |
| `safe_decimal_conversion` | 1009 | Converts int/float/str to Decimal. Anything else returns the default. |
| `dry_run` global default | 1025 | `globals()['dry_run'] = True`. |
| `_get_global_data_store` | 1031 | `cache_resource` store for settings, positions, ws_data and status. |
| `COIN_SL_TP_PRESETS` | 1050 | SL/TP/exit presets for 17 coins. |
| `get_sltp_for_symbol` | 1074 | SL/TP source, in priority order: manual override, then preset (if `smart_preset_enabled`), then global ATR, then global fixed. |
| `_get_deleted_positions_set` / `_get_ai_train_times_dict` | 1129 / 1137 | Cached set and dict. |
| `_get_symbol_loss_cooldown_dict` | 1151 | Cached per-symbol loss-cooldown map. |
| `_get_loss_cooldown_seconds` | 1158 | Maps loss % to a cooldown: above large thr gives large_cd, above small thr gives medium_cd, otherwise small_cd. Reads `st.session_state`. |
| `_set_loss_cooldown` | 1176 | Stores the cooldown entry (reads `st.session_state`). |
| `_check_loss_cooldown` | 1205 | Returns (blocked, remaining, info) and deletes the entry once it has expired. |
| `safe_lock` | 1235 | Lock with a timeout. Raises TimeoutError if it cannot acquire. |
| `_VALID_STATE_TRANSITIONS` | 1261 | Position state machine. |
| `atomic_state_transition` | 1271 | Checks the expected-to-target transition and writes an updated copy to RAM only. |
| `get_position_copy` | 1320 | Locked shallow copy of a position. |
| `update_position_fields` | 1330 | Locked field update, skipped for deleted symbols, optionally gated on status. |
| `safe_lock_retry` | 1365 | Lock with a retry loop (see F17). |
| `RETRY_LIMITS` / `STATE_TIMEOUTS` | 1394 / 1402 | Constant tables. |
| `cleanup_stale_ws_references` | 1412 | Clears references to a dead WS thread. |
| `get_order_executor` / `_shutdown_executor` | 1436 / 1447 | Cached ThreadPoolExecutor with 10 workers, shut down at exit. |
| `_SESSION_ID` / `_THREADS_STARTED` | 1477 | Per-rerun globals. |
| `_get_position_price_monitor_state` | 1484 | Cached state for the monitor thread. |
| `_WS_MESSAGE_PROCESSOR` | 1496 | ThreadPoolExecutor with 12 workers, NOT cached (a new one is created on every rerun). |
| `get_db_queue` / `get_db_writer_state` | 1504 / 1515 | Cached Queue(2000) and writer state. |
| `_db_writer_worker` | 1527 | Async writer: takes (symbol, pos) from the queue and does INSERT OR REPLACE only if its timestamp is newer than the DB row. |
| `_start_db_writer` / `_stop_db_writer` | 1624 / 1639 | Start and stop the writer thread. |
| `_cleanup_thread_pool` | 1651 | Shuts down the WS pool at exit. |
| `DB_FILE`, `LOG_TXT`, `CONFIG_FILE` | 1671-1673 | Relative paths, so they depend on the working directory. |
| `now_tr_str` / `_rerun` | 1678 / 1681 | Helpers. |
| `_sampled_log` | 1698 | Logs 1 in N calls per category. |
| `_append_log_txt` | 1716 | Rotating file logger. Drops a message if the same text after its first ':' was logged in the last 5 s. |
| `_load_config` / `_save_config` | 1775 / 1785 | Read and write atlas_config.json. The write is not atomic. |
| `fix_stuck_positions` | 1796 | Resets UPDATING_* and CLOSING rows older than 60 s (or with retry_count>5) to OPEN, then copies the DB into RAM. |
| `check_and_fix_stuck_positions_loop` | 1908 | Every 60 s: runs `fix_stuck_positions`, then adds DB positions missing from RAM. |
| `start_position_fix_thread` / `stop_position_fix_thread` | 1968 / 1995 | Thread lifecycle, kept in a non-cached global. |
| `update_position_status_with_timeout` | 2004 | DB-only status update that also counts retries. The `timeout` argument is unused. |
| `get_db_conn` | 2064 | Context manager: global lock, new sqlite connection, commit, close, with a retry loop (broken, see F6). |
| `_append_trade_log` | 2142 | Writes the trade row to the log file and to the `trade_logs` table (checks the column on every call). |
| `init_db` | 2166 | Sets WAL mode and creates the positions, trade_logs and trade_analytics tables, plus migrations. |
| `save_trade_analytics_entry` | 2308 | Inserts an OPEN analytics row (side is always LONG). |
| `close_trade_analytics` | 2337 | Closes the newest OPEN row and stores gross pnl%, R-multiple and duration. On a loss it sets the loss cooldown. |
| `calculate_performance_metrics` | 2399 | Win rate, avg win/loss, expectancy, max consecutive losses, summed pnl% (30 s cache). |
| `check_kill_switch` | 2485 | Over the last 20 trades: stop if max consecutive losses >= N, expectancy < min, or WR < 25% with at least 10 trades. |

## Findings

| Sev | Lines | Cat | What is wrong | Why it matters for live paper-trading | Suggested fix |
|---|---|---|---|---|---|
| critical | 1045, 1122-1124, 1134, 1144-1145, 1156, 1496, 1668-1669, 1676, 873-900 | 1,5 | Locks and plain globals are rebuilt on every Streamlit rerun because the script is re-executed, but the data they guard lives in `st.cache_resource` (`_GLOBAL_DATA_STORE`, `_DELETED_POSITIONS`, `_SYMBOL_LOSS_COOLDOWN`). Threads started in an earlier rerun keep the old lock objects, so the main thread and the background threads lock different `Lock()` objects around the same dict. The comment at 869-871 ("global dicts survive reruns") is false. `_db_lock` has the same problem, so DB access is not serialised across reruns. | Mutual exclusion is effectively gone between the UI run and the monitor, WS and fix threads. Position RAM state can be lost to updates that interleave. Paper P&L will be wrong in ways that are hard to reproduce. | Put every lock in the same `cache_resource` object as the data it guards (or in a real module imported by the app). Better still, run the engine as a separate process and let Streamlit only read it. |
| critical | 1676, 1968-1993, 1496 | 1,5 | `_POSITION_FIX_THREAD` and `_WS_MESSAGE_PROCESSOR` are not cached. The "already running" check (1973) only sees the current rerun's dict, and the caller at 3017-3021 is gated only by per-browser `session_state`. Each new tab or F5 starts another fix thread, and each rerun creates a new 12-worker pool that is never shut down. | Several fix/sync threads end up resetting CLOSING rows and resurrecting positions at the same time. Threads and executors grow without bound. | Keep a single engine singleton for thread handles (`cache_resource`), or move the threads out of the Streamlit process entirely. |
| high | 1840-1845 | 3,4 | A position stuck in `CLOSING` for 60 s is reset to `OPEN` with no check of whether the sell order actually filled. | With real orders this can sell twice, or try to sell a balance that is no longer there. In paper mode a close can be counted twice, or a closed position revived. A realistic simulator needs a definite order state. | Reconcile against the order status (by clientOrderId) or the simulated fill book before changing state. Never move CLOSING to OPEN blindly. |
| high | 1861-1898, 1929-1957 | 1 | The DB-to-RAM "sync" replaces the RAM position with a stripped 8-field dict whenever the status differs, and adds any DB row that is missing from RAM. It never checks `_DELETED_POSITIONS`. The stripped dict drops trailing high-water mark, entry time, score, source, and so on. The "always sync" block (1857) only runs when stuck rows were found. | Trailing-SL state is silently lost, so stops jump. A position closed in RAM whose DB delete is still pending or failed comes back as a zombie and gets traded again. | Keep one authoritative store with a full schema. Merge fields instead of replacing the dict. Respect the deleted set. |
| high | 1574-1589 | 1 | Async writer: when the DB row is missing, `db_timestamp=0`, so any stale queued update re-INSERTs a position that was already closed and deleted. INSERT OR REPLACE also writes only 9 columns. | Closed positions can reappear after an async trailing update, and `fix_stuck_positions` then loads them back into RAM. | Use UPDATE (not upsert) for async trailing writes. Store a closed/tombstone flag or version and refuse writes after close. |
| high | 2064-2140 | 1 | `get_db_conn` is a `@contextmanager` whose retry loop can `yield` a second time. If the body raises "database is locked", the generator catches it and yields again, so Python raises `RuntimeError: generator didn't stop after throw()`. The retry never works, and the caller just sees an exception. The error message says "10sn" but the timeout is 15 s. | Under write contention, analytics closes and trade logs fail with a confusing error. The paper ledger then has gaps (OPEN rows that never close). | Retry only around `connect()`, not around the yield. Better: one writer connection plus a queue, or a small DB access layer. |
| high | 2337-2384, 1163-1167, 1178 | 1,4 | `close_trade_analytics` calls `_set_loss_cooldown` inside the open DB transaction, and that function reads `st.session_state` from whatever thread is closing the position, often a background monitor thread with no ScriptRunContext. If that access raises, the error passes through `get_db_conn`, which rolls back the CLOSED update. Even if it does not raise, the UI slider values are ignored in threads. | If it raises, the analytics row stays OPEN forever and the loss cooldown never applies, which affects the kill-switch statistics. If it does not raise, cooldowns use defaults rather than the UI settings. | Pass settings in explicitly from `_GLOBAL_DATA_STORE["settings"]`. Set the cooldown after the commit. |
| high | 2361, 2363 | 3 | `pnl_pct` is gross `(exit-entry)/entry`: no fees, no slippage, and it ignores partial fills. `r_multiple = pnl_pct/sl_pct`, but `sl_pct` can be an ATR multiplier (ATR mode) or a fraction (the 0.03 default, see F10), so R is meaningless. The kill switch and every reported metric are built on this. | Paper results will overstate performance by about 0.2% per round trip (Binance taker fees on both sides) plus spread and slippage. That is decisive for a strategy that re-enters on 0.7-1% bounces. | Store fill-weighted entry and exit, fees (commission and asset), and the realised quote P&L. Compute net pnl. Store `sl_pct` as a real % distance from entry. |
| high | 548-614, 722-734, header 66-76 | 2,4 | LWM re-entry rebuys after a stop-out once price bounces `thr%` off the low. It allows up to 15-20 re-entries per symbol, and the re-entry gate is just `last_pup >= 0.5`. In the owner's config the min drop (2.5%) equals the abandon upside (2.5%), and the thresholds were tuned on a single coin (AVAX, 180 days). | This is averaging into a falling asset after the strategy's own stop has fired. 20 re-entries times about 0.2% fees each, with no edge after costs, is a likely loss engine. The header's PF 30.96 and WR 83% from one coin's optimisation (stages 21-38) are classic overfitting. | Treat LWM as a separate strategy and evaluate it walk-forward across the top-100 universe with costs. Cap re-entries at 1-2. Add a time-based cooldown and a reset rule tied to the regime. |
| medium | 731, 991, 502-546 | 4 | `tracking_timeout_hours` (24) is never enforced anywhere in `update()`. `stopped_by_timeout` stays at 0. | A tracking record can sit for days and then trigger a re-entry long after the context that justified it has gone. | Check `now - sl_exit_time > timeout` in `update` and stop tracking. |
| medium | 616-634, 463-465, 706-713 | 1,4 | `should_reentry` marks the record `stopped` but keeps it. Stopped records still count toward `max_tracking_symbols` (463) and are listed in `get_stats` "active". The filter-failure path elsewhere has to restore the state (the v95.3 patch). | Ten stale records block any new tracking. The state machine leaks across modules. | Use one explicit transition such as `claim_reentry()` that returns a token, plus commit/abort. Count only non-stopped records. |
| medium | 675-695 | 4 | After a re-entry the status goes back to `waiting_drop` with `lwm=reentry_price`, while the position is open, so `update()` keeps running the drop and re-entry logic. Whether that leads to a second buy depends on the caller. `sl_exit_price` is not reset either. | Possible pyramiding into an open position, and abandon/drop levels measured from the old SL price. | Add an explicit `paused_in_position` state that `update()` ignores until the next exit. |
| medium | 405-418 | 4 | `is_enabled` ORs `enabled` and `sell_enabled`, so turning off one path (the owner has `lwm_sell_enabled: false`) does not disable the manager. Each path has to check its own flag. | A path the user believes is disabled can still trigger. | Pass the path type into `start_tracking` and check the matching flag. |
| medium | 1117-1118 | 1 | Unit mismatch in the fallback: `sl_pct` defaults to `0.03` (looks like a fraction) while `tp_pct` defaults to `9.0` (a percent). The owner's config has `sl_pct: 1.0`. If the key is missing, the stop is 0.03%. | Instant stop-outs on a fresh config. Also feeds the broken R-multiple. | Pick one unit (percent) and validate config on load. |
| medium | 1050-1072, 1074-1121 | 2 | Per-coin SL/TP/exit presets labelled "walk-forward results" cover only 17 hand-picked coins. Everything else falls back to globals. `atr_tp_mult` is 3.0 in the config but the code comment says the backtest used 7.0. | Survivorship and overfitting: presets were chosen on known winners and do not generalise to the top-100 list. | Derive SL/TP from volatility (ATR percentile) for every coin, validated out of sample. |
| medium | 2485-2510, 2452-2460 | 4 | The kill switch uses the maximum losing streak in the last 20 trades rather than the current streak. Once tripped it stays tripped until those trades roll out, though resuming is up to the caller. The caller (15994) uses `min_expectancy=-2.0`, which is -2% per trade and very lax. Metrics use gross P&L with equal weights (summed %), ignoring position size. | Halt and resume behaviour is unpredictable, and the protection only reacts to large losses. | Use current drawdown in quote currency, the current streak, and a daily loss limit, all on net P&L. |
| medium | 1733-1741 | 5,1 | Log dedup hashes the text after the first ':' and drops repeats within 5 s, including trade and error lines (for example two identical SL lines for different fills, or repeated "DB write failed"). The dedup cache is a plain global (reset every rerun) shared by all threads. | Audit-trail gaps make it hard to reconcile paper fills. | Never dedup trade or order events. Use structured logging with a separate trade journal table. |
| medium | 1785-1790, 1671-1673 | 5 | Config is written non-atomically (open with "w"), so a crash mid-write corrupts it and `_load_config` then returns `{}`, falling back to defaults (LWM on, etc.). All paths are relative to the working directory. | An empty config silently falls back to the risky defaults. | Write to a temp file then `os.replace`. Use absolute paths. Fail loudly if config is missing. |
| low | 1366-1382 | 1 | `safe_lock_retry` is a `@contextmanager` with `return` after yield inside a for loop. That is fine, but retrying the same blocking acquire adds nothing over a single longer timeout. Unused in this range. | None directly. | Delete it. |
| low | 1025 | 5 | `dry_run` defaults to True. That is safe, but the safety relies on scattered `settings.get("dry_run", True)` reads (3938, 4216, 4713, ...), and `dry_run` is not persisted in config. | One wrong key path and a real order could go out. | Replace with a single `ExecutionMode` enum injected into an order gateway. In the rebuild, the paper simulator should have no live-order code path at all. |
| low | 1159-1174 | 4 | Loss cooldown is 300/600/900 s based on loss size, with thresholds 0.5% and 1.0%. Nothing in this range shows whether LWM re-entry respects it. | LWM may re-enter during a loss cooldown (check chunk containing 4669/11620). | Apply the cooldown in one central pre-trade gate. |
| low | 348-371, 793-795, 837-839, 984-993, 741-743, 1388, 1394-1406, 1477-1478 | 6 | Dead code: the enum and dataclass, `_LWM_RAM_*`, `_LWM_MANAGER_*`, `LWM_REENTRY_CONFIG`, `_init_lwm_table`, `_QUEUE_OVERFLOW_COUNT`, `RETRY_LIMITS`/`STATE_TIMEOUTS` (not referenced in range), `_THREADS_STARTED`. `return True, "ok"` appears twice (499-500). Imports duplicated (`sys` at 298/318, `ThreadPoolExecutor` at 322/1427, `atexit` at 1428/1650). | Noise that hides the real logic. | Delete. |
| low | 841-854, 804-826 | 1 | `get_lwm_manager` writes `enabled`/`sell_enabled` into the current rerun's `_GLOBAL_LWM_CONFIG`, but the cached manager holds the dict from the first rerun, so the write has no effect. (The UI at 13942-14022 writes `lwm_mgr.config` directly, which does work.) The initial load from atlas_config.json swallows all errors. | Confusing; config drift between the UI and the manager is possible. | One config object owned by the engine, loaded and validated once. |
| low | 757-791, header 81-84, 29-38 | 1,6 | LWM state is RAM-only (`cache_resource`) even though the header and comments say SQLite. Positions are in SQLite, so after a restart they are restored without their LWM context. | State is inconsistent after a restart. | Persist the state, or document it as ephemeral and rebuild it at startup. |
| low | 1286-1318 | 1 | `atomic_state_transition` changes only RAM. The DB status is changed separately (`update_position_status_with_timeout`, 2004), so the two can disagree, and `fix_stuck_positions` then treats the DB as master. | Status desync between RAM and the DB. | Use one store, with an in-memory cache written through to it. |
| low | 2426-2427 | 5 | `LIMIT {last_n}` is built with an f-string. It is an int today, but it is an injection pattern. | Minor. | Bind it as a parameter. |
| low | 2152-2157 | 6 | `_append_trade_log` probes and ALTERs the `client_order_id` column on every write. All values are stored as TEXT. | Extra work, and numeric fields are hard to query. | Migrate once and use REAL columns. |

## Strategy notes (what is specified in lines 1-2516)

LWM (Low-Water-Mark) re-entry, a re-buy after an SL or SELL exit:
- Start (`start_tracking`): on exit at price `SL` with current score `pup` (0-1 scale). Skip if disabled, already tracking (unless it is a fast path from a previous LWM entry), 10 or more symbols are tracked, or `pup < ai_start_threshold`. Initial state is `waiting_drop`. The v40.3 note says `skip_waiting=False` is always used now.
- Every price update (`update`): if `pup < ai_min_threshold`, stop. If `reentry_count >= max_reentry_count`, stop.
  - `waiting_drop`: if price is at least `SL*(1+max_upside%)`, abandon. Track `lwm = min(price)`. If price is at most `SL*(1-min_drop%)`, move to `tracking_lwm`.
  - `tracking_lwm`: if price is at least `SL*(1+max_upside%)`, abandon. If price < lwm, set a new low. If price is at least `lwm*(1+reentry_thr%)` and `last_pup >= 0.5` (hard-coded), move to `ready_reentry` with `reentry_price=price`.
- Re-entry only fires once `price_update_count >= 5` (counts calls, not bars). The caller then applies optional filters (UI BUY signal, regime, SMC, low ADX, MACD rising, bullish div/candle/STM, buy pressure; outside this chunk).
- After a re-entry fill, `reentry_count += 1`, `lwm = reentry_price`, and the state goes back to `waiting_drop`.
- Defaults in code: thr 0.7%, drop 0.5%, ai_min/start 0.20, max reentries 15, upside 3.0%, max symbols 10, min updates 5, timeout 24h (not enforced).
- Owner config: `lwm_enabled` true, `lwm_sell_enabled` false, `lwm_reentry_thr` 1.0, `lwm_min_drop` 2.5, `lwm_ai_min` 0.5, `lwm_max_reentry` 20, `lwm_max_upside` 2.5, `lwm_use_filters` true, and every LWM filter flag true.

SL/TP selection (`get_sltp_for_symbol`):
- Priority: manual override, then the preset table (only if `smart_preset_enabled`, which is false in the owner config), then global ATR (`atr_sl_enabled` false; mult 3.5 SL / 3.0 TP in config), then global fixed (`sl_pct` 1.0, `tp_pct` 9.0 in config).
- The config also has `sl_tp_mode_radio` set to "Trailing SL" (the trailing logic is outside this chunk).
- Preset `exit` is a per-coin score EXIT threshold (55-65).

Header-documented entry/exit rules (implemented outside this chunk):
- ENTER: score >= threshold, RSI_15m >= Y, RSI_1h >= Z, RSI_4h >= W (v29). Optional momentum filter blocks entry when RSI 1h and 4h are both falling. Optional MACD-rising filter (1h histogram > 0 and rising). Low-ADX block uses 1h ADX.
- Leading-indicator blocks: DIV (RSI divergence, 1h), VOL spike (15m), STM (5-bar 15m change, about -2%), CANDLE (shooting star / engulfing / hammer / doji, 1h).
- EXIT: score <= X, RSI_15m < Y, RSI_1h < Z.
- v95.4 tiers: ENTRY = min_score + entry_offset (was +10), STRONG = 90, WEAK display = -15, near-miss = -5, size multipliers 1.5 / 1.0 / 0.7.

Risk:
- Per-symbol loss cooldown after a losing close: loss <= 0.5% gives 300 s; 0.5-1.0% gives 600 s; above 1.0% gives 900 s.
- Kill switch over the last 20 closed trades (at least 5): stop if max losing streak >= 5, expectancy < min (caller passes -2.0%), or WR < 25% with at least 10 trades.
- Shadow trading: a hypothetical trade is logged on each block, with a 48 h timeout and the outcome judged as SL or TP hit first.
- Header backtest claims: AVAX 180 days only, +335%, WR 83.1%, PF 30.96, reached after parameter optimisation stages 21-38. In-sample, one coin, and no evidence fees or slippage were included. Treat as overfit.
