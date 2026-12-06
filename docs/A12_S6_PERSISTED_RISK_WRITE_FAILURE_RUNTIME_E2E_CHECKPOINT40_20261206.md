# A12 S6 Persisted-Risk Write-Failure Runtime E2E — Checkpoint 40 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=S6 persisted-risk peak/latch write failures fail closed through sequential StrategyHub / multi-leg bridge test-driver path)` / `NOT_READY_FOR_LIVE`.

## Coverage added

- Added two S6 sequential runtime E2E cases using a synthetic persisted-state store that returns a valid prior state but rejects writes.
- `persisted_peak_write_conflict`: a synthetic account high-water mark exceeds the persisted peak; the store rejects the peak update. The adapter returns `VALIDATION_ONLY_RISK_STATE_CONFLICT`.
- `persisted_stop_write_conflict`: a synthetic account reaches the 10% drawdown boundary; the store rejects persistence of the stop latch. The adapter returns `VALIDATION_ONLY_RISK_STATE_CONFLICT`.
- In both cases S6 PUT and CALL leg reports are `REJECTED`, computed contracts are 0, routed orders are 0, and execution IDs are empty. S9 remains held.
- Combined persisted-risk runtime E2E coverage now includes stop latch after restart, account snapshot mismatch, missing persisted state, checksum corruption, peak-equity write conflict, and stop-latch write conflict.
- No production source file was changed; no production defect was reproduced.

## Validation

- Persisted-risk E2E scenarios: **6 passed / 0 failed / 0 skipped** (15.17s).
- Dynamic-risk / sequential-runtime / persisted-risk unit regression: **95 passed / 0 failed / 0 skipped** (4.23s).
- Combined focused regression: **101 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,096 passed / 0 failed / 0 skipped** (218.08s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed test file: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT40_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commit and scope

- Test commit: `076f6a52d5845032f4b19a801f593d92a27f7528` (test-only).
- Documentation is committed separately; `AGENTS.md`, `README.md`, and `docs/CURRENT_BASELINE_V2.md` carry this checkpoint.
- Evidence is synthetic test-driver integration, not actual strategy/provider/broker execution, account reconciliation, profitability, or live readiness.
- S6 remains validation-only; S9 remains unapproved/disabled; actual account admission remains null/fail-closed at 0 pairs. Phase B was not entered. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational setting was accessed or changed.

Overall: `NOT_READY_FOR_LIVE`.