# A23 Stage13 checkpoint/resume validation (2026-12-31)

## Verdict

**PASS ? checkpoint/resume and watchdog mechanics only.** Run R41 is paused after 501/5,193 batches (9.65%). This is not a completed portfolio replay or a PnL/terminal-flat PASS.

## Runtime replay

- Run: A23-STAGE13-S1-S9-3M-250M-20261231-R41
- Initial capital: 250,000,000 KRW; approved validation-only margin cap: 50%.
- 501/5,193 batches; 21,854 events; 12,828 published ticks; 2,166 decisions.
- Peak observed margin: 13,761,500 KRW.
- Signals S1-S9: 6 / 1 / 0 / 2,139 / 0 / 19 / 4 / 1 / 2. All 6 S1 observations are NON_EXECUTION.
- Interim account only: cash delta -1,615,437 KRW; realized PnL -812,500 KRW; unrealized PnL -790,000 KRW; net PnL -1,602,500 KRW. Fee total is unavailable and these values are not final.
- S3/S5 zero counts are early-checkpoint observations, not final no-signal findings.

## Checkpoint and process-resume validation

- Full portfolio checkpoint includes account state, VSSF state, Bridge state, positions/lots, pending orders, fills/lifecycle/fees, margin, all nine strategy states, adapters/orchestrator, market state, replay cursor/watermarks, and Track6/S9 durable-store manifest/backups.
- SQLite PRAGMA integrity_check: ok; 9 checkpoint rows; 19 immutable backup files.
- After 250 completed batches, resume cursor was 251. After 500 completed batches, resume cursor was 501. A fresh process then resumed through batch 501 and saved cursor 502.
- A separate forced process termination after batch 3 was followed by a fresh-process resume from the last checkpoint. No second Runtime was merged into the first; each process reconstructed the same logical run and restored its saved Runtime state.
- Latest checkpoint: A23-STAGE13-S1-S9-3M-250M-20261231-R41:B00000502:R0009; payload SHA-256 ea8f06e2b01e3e59d1521e546a9384f04b8467b43aad0bdf971d5f55a2fd43c1.
- Checkpoint database SHA-256: f80426c4819ca958db3379bbafd4068c53b19e89740eeb06b154c90efadcb263.

## Memory and watchdog

- The common timeline is lazy per-source streaming with heapq.merge, retaining one timestamp group at a time. The duplicate-event guard is bounded to the current timestamp and restored from checkpoints.
- Market recent-tick and underlying-history deques are bounded at 50 and 600 items.
- During the 500-batch segment, working set remained approximately 416.5 MiB and private memory approximately 407.6 MiB, below the 4,096 MiB configured limit.
- Watchdog tracks progress, CPU, memory and durable-store changes; it distinguishes active delay from a stall. Supervisor automatically terminates and restarts on memory pressure only when a valid checkpoint exists; otherwise it fails closed.
- A controlled memory-pressure test (192 MiB process / 64 MiB limit) confirmed automatic restart from an existing checkpoint.

## Control Tower

- http://127.0.0.1:8082/: HTTP 200.
- /api/validation/stage13-portfolio: HTTP 200, R41, REPLAY_PAUSED_AT_CHECKPOINT, 501/5,193 batches and nine strategy rows.
- Interim account values are labelled as non-final. Unverified order/fill/PnL counts are null rather than false zeros. Terminal liquidation and cash reconciliation display NOT RUN.
- Browser screenshot verification was not performed; the result is based on the live HTTP/API response.

## Regression

- Focused checkpoint/adapter/read-model pytest: 18 passed in 3.37s.
- Ruff F63/F7/F82, Python compile, Node syntax, PowerShell parser and git diff --check: PASS.
- Full repository pytest: NOT RUN.

## Remaining work

Continue R41 from batch 502 to 5,193, then verify all nine strategy lifecycle totals, fees, account cash/PnL reconciliation, terminal liquidation and residual positions. Only after the full 3-month run is complete should the 10 capital/duration combinations and minimum-capital analysis proceed. Status remains SYNTHETIC / NOT_READY_FOR_LIVE.
