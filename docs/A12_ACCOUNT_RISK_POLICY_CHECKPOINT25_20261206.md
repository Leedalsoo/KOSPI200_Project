# A12 Checkpoint 25 — Account Risk Policy (2026-12-06 KST)

Status: `VALIDATION_ONLY_PASS(scope=account-risk persistence/restart gate) / NOT_READY_FOR_LIVE`.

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

- Durable SQLite persistence and restart restoration are implemented and verified in the follow-up below.
- The 10% drawdown stop also writes an append-only persistent latch; process restart restores the latch and blocks S6.
- Real account equity, fees, margin, slippage and authoritative KIS/KRX inputs remain unverified. Real entry remains blocked; `NOT_READY_FOR_LIVE` is unchanged.
- No real account, Live/REAL_VTS, provider/order API, credentials, `.env`, collector, new collection, scheduler or operations setting was accessed or changed.
- Checkpoint 25 was committed and promoted to Project200 at `45c66d2a8e47265096c91d9c62435ea71c5e5c33`. Existing untracked diagnostic artifacts and runtime lock files were preserved.

Checkpoint 25 completion evidence is followed by checkpoint 26 period-rollover and integrity hardening in `docs/A12_RISK_STATE_PERIOD_INTEGRITY_CHECKPOINT26_20261206.md`.


## 2026-12-06 persistence follow-up

- RED reproduced: the validation-only risk-state persistence module did not exist (`ModuleNotFoundError` while collecting the new restart contract tests).
- Added `environments/high_speed/validation_only_dynamic_risk_state_store.py`: SQLite-backed snapshot persistence for daily/weekly realized loss, peak equity, and drawdown stop latch; payload SHA-256 verification; same-period loss counters and peak equity cannot regress; a latched stop cannot be cleared through the store API.
- New persistence tests cover process-reopen restoration and monotonic/append-only safety. Focused dynamic-risk/A11-adapter/A10 S6-S9 regression: **50 passed / 0 failed / 0 skipped**. compileall, scoped Ruff F63/F7/F82, and diff-check PASS.
- Adapter integration: optional persisted-state store is consulted by the A12 validation-only Dynamic Risk Gate adapter on every evaluation. Missing state, a latched drawdown stop, or mismatch between restored account snapshot counters/high-water mark and persisted state returns zero contracts (fail-closed). Reaching the 10% drawdown threshold automatically persists an append-only stop latch. Restart tests confirm the persisted latch blocks S6; missing-state blocking is also tested.
- Focused dynamic-risk/A11 adapter/A10 S6-S9 regression: **53 passed / 0 failed / 0 skipped**.
- Authoritative full-suite run: single guarded foreground pytest process, **2,041 passed / 0 failed / 0 skipped in 197.85s**, exit code 0. No overlapping pytest process was active at launch; wrapper PID and result log/exit code are retained under `reports/synth/A12_CHECKPOINT25_FULL_PYTEST_FINAL2_20261206.*`.
- `compileall`, scoped Ruff F63/F7/F82, and `git diff --check`: PASS.
- No real account/Live/REAL_VTS/provider/order API, credentials, `.env`, collector, new collection, scheduler or operations setting was accessed or changed. Code and documentation were committed after review; non-force fast-forward push and remote HEAD verification are recorded in the commit/push result.


## Checkpoint 26 follow-up

- Period chronology, calendar validity, ISO-week alignment, and safe daily/weekly counter reset rules are enforced. Corrupt previous-state checksums cannot be overwritten; the validation-only adapter returns a zero-contract corruption denial.
- Focused regression 61 passed; full pytest 2,049 passed / 0 failed / 0 skipped (200.37s). See `docs/A12_RISK_STATE_PERIOD_INTEGRITY_CHECKPOINT26_20261206.md`.
