# A12 Checkpoint 28 — S6 concurrent risk-state write conflict (2026-12-06 KST)

Status: `VALIDATION_ONLY_PASS(scope=S6 risk-state concurrent high-water-mark write conflict fails closed)` / `NOT_READY_FOR_LIVE`.

## RED reproduction

- The adapter loaded a persisted peak equity of KRW 100,000,000 and observed current equity of KRW 120,000,000.
- A competing writer advanced the persisted peak to KRW 130,000,000 before the first adapter attempted to save KRW 120,000,000.
- The SQLite store correctly rejected the stale write with `A12_RISK_STATE_PEAK_EQUITY_REGRESSION`, but the adapter allowed the exception to escape the RiskGate evaluation path instead of returning a structured zero-contract denial.
- The new test failed RED with the uncaught `ValueError`; no real concurrent process or account was used.

## Source fix

- Both high-water-mark writes and drawdown-stop-latch writes now catch persistence conflict/integrity/SQLite errors (`RuntimeError`, `ValueError`, `sqlite3.Error`).
- The adapter returns `VALIDATION_ONLY_RISK_STATE_CONFLICT` with zero contracts and `order_submission_enabled=False` rather than evaluating risk against stale state.
- The competing writer's higher KRW 130,000,000 peak remains intact; stale KRW 120,000,000 cannot overwrite it.
- The same fail-closed handling is applied to a rejected drawdown-latch write.

## Verification

- Focused S6 risk, dynamic-risk engine, sequential StrategyHub Runtime, admission-lock and X2 regression: **113 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,060 passed / 0 failed / 0 skipped** in **201.02s**. Output: `reports/synth/A12_CHECKPOINT28_FULL_PYTEST_20261206.out`; exit code 0.
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source/test files: PASS.
- `git diff --check`: PASS.

## Git and documentation

- Code/test commit: `6106077c7440d3a73b567e69881f967f5450efba` (`fix: fail closed on concurrent S6 risk-state writes`).
- Non-force push to `origin/Project200` and `origin/work/q25-a12-strategy-validation-20261205` completed; both remote HEADs verified at the code commit before the separate docs update.
- Documentation update is recorded in `AGENTS.md`, `README.md`, `docs/CURRENT_BASELINE_V2.md`, and this report.

## Remaining limits

- This is a deterministic synthetic race reproduction, not a multi-host/process stress campaign or broker-authoritative risk-state proof.
- Actual account equity/capital, KIS/KRX Option Master, provider ACK/reconciliation, fees, margin, slippage, IV units and market-data semantics remain unverified.
- S6 remains validation-only. S9 remains unapproved/disabled. Account capital/risk remains unresolved and actual entry stays fail-closed (0 pairs).
- Phase B remains unapproved and was not started. No Live/REAL_VTS, account, credentials, order API, collector restart, scheduler/operations setting or new data collection was accessed or changed.
- Overall: `NOT_READY_FOR_LIVE`.