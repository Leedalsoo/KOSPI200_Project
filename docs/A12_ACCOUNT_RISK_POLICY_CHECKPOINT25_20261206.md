# A12 Checkpoint 25 — Account Risk Policy (2026-12-06 KST)

Status: `PARTIAL / VALIDATION_ONLY / NOT_READY_FOR_LIVE`.

## Approved policy

- Per-trade/pair maximum stress risk: 0.5% of current net liquidation equity.
- Aggregate concurrent open risk: 1.0% of equity.
- Daily realized-loss stop: 2.0% of equity.
- Weekly realized-loss stop: 5.0% of equity.
- Peak-to-trough drawdown stop: 10.0%; the sizing multiplier reaches zero at the threshold.
- S6 allocation 100%; S9 allocation 0% and remains unapproved/disabled. S6 remains one PUT/CALL pair at a time.
- Ratios are applied to the supplied account snapshot; missing/invalid account inputs must not be replaced by synthetic capital for any real admission decision.

## Implementation

- `DynamicRiskPolicy` now supports per-trade, daily, weekly and concurrent risk ratios. Partial ratio sets and invalid numeric values are rejected.
- `AccountRiskSnapshot` carries weekly realized loss. The engine caps sizing by per-trade, remaining daily, remaining weekly and concurrent risk budgets.
- New A12 adapter configures only S6 with the approved ratios; S9 is not configured. Both adapter and policy remain validation-only, runtime-ineligible, and order-submission-disabled.
- Legacy fail-closed A11 adapter behavior remains intact. Existing zero-weekly-loss snapshot hashes remain backward compatible.

## Verification

- Test-first RED: 4 new ratio-policy tests initially failed because the policy schema did not support the approved ratio fields.
- Focused dynamic-risk / A11 adapter / A10 S6-S9 regression: 47 passed / 0 failed / 0 skipped.
- `compileall`: PASS. Scoped Ruff F63/F7/F82: PASS. `git diff --check`: PASS.
- Full pytest output recorded `2,035 passed in 207.00s`; however, two identical launch processes briefly overlapped at the start and one was stopped. This run is retained as diagnostic evidence only and is **not accepted as the authoritative zero-skip full-suite gate**.

## Open items — checkpoint not complete

- **Restart persistence is not implemented.** The engine consumes `weekly_realized_loss_krw` and peak equity from an input snapshot; it does not durably store or restore daily/weekly loss, equity high-water mark, or stop latch across process restart. A validation-only durable state contract and restart regression are still required.
- The 10% drawdown stop currently reduces the risk multiplier linearly to zero at 10%; a persistent stop latch across restart is not yet proven.
- Real account equity, fees, margin, slippage and authoritative KIS/KRX inputs remain unverified. Real entry remains blocked; `NOT_READY_FOR_LIVE` is unchanged.
- No real account, Live/REAL_VTS, provider/order API, credentials, `.env`, collector, new collection, scheduler or operations setting was accessed or changed.
- No commit or push was made. Existing untracked diagnostic artifacts and runtime lock files were preserved.

Next action is limited to the remaining checkpoint-25 persistence/restart boundary and a clean, single-process full pytest rerun. Stop after reporting that checkpoint; do not begin checkpoint 26.


## 2026-12-06 persistence follow-up

- RED reproduced: the validation-only risk-state persistence module did not exist (`ModuleNotFoundError` while collecting the new restart contract tests).
- Added `environments/high_speed/validation_only_dynamic_risk_state_store.py`: SQLite-backed snapshot persistence for daily/weekly realized loss, peak equity, and drawdown stop latch; payload SHA-256 verification; same-period loss counters and peak equity cannot regress; a latched stop cannot be cleared through the store API.
- New persistence tests cover process-reopen restoration and monotonic/append-only safety. Focused dynamic-risk/A11-adapter/A10 S6-S9 regression: **50 passed / 0 failed / 0 skipped**. compileall, scoped Ruff F63/F7/F82, and diff-check PASS.
- Adapter integration: optional persisted-state store is consulted by the A12 validation-only Dynamic Risk Gate adapter on every evaluation. Missing state, a latched drawdown stop, or mismatch between restored account snapshot counters/high-water mark and persisted state returns zero contracts (fail-closed). Reaching the 10% drawdown threshold automatically persists an append-only stop latch. Restart tests confirm the persisted latch blocks S6; missing-state blocking is also tested.
- Focused dynamic-risk/A11 adapter/A10 S6-S9 regression: **53 passed / 0 failed / 0 skipped**.
- Authoritative full-suite run: single guarded foreground pytest process, **2,041 passed / 0 failed / 0 skipped in 197.85s**, exit code 0. No overlapping pytest process was active at launch; wrapper PID and result log/exit code are retained under `reports/synth/A12_CHECKPOINT25_FULL_PYTEST_FINAL2_20261206.*`.
- `compileall`, scoped Ruff F63/F7/F82, and `git diff --check`: PASS.
- No real account/Live/REAL_VTS/provider/order API, credentials, `.env`, collector, new collection, scheduler or operations setting was accessed or changed. Code and documentation were committed after review; non-force fast-forward push and remote HEAD verification are recorded in the commit/push result.
