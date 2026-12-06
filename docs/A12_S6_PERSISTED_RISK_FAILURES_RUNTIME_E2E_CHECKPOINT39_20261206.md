# A12 S6 Persisted-Risk Failure Runtime E2E — Checkpoint 39 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=S6 missing/corrupt persisted account-risk state fail-closed through sequential StrategyHub / multi-leg bridge test-driver path)` / `NOT_READY_FOR_LIVE`.

## Coverage added

- Extended the S6→S9 sequential runtime E2E risk-mode matrix with missing and checksum-corrupt SQLite account-risk states.
- `persisted_state_missing`: an initialized but empty synthetic SQLite store returns `VALIDATION_ONLY_RISK_STATE_UNAVAILABLE`.
- `persisted_state_corrupt`: a previously valid persisted payload is retained while its digest is altered; adapter reload detects the checksum mismatch and returns `VALIDATION_ONLY_RISK_STATE_CORRUPT`.
- In both scenarios the S6 PUT and CALL leg reports are `REJECTED`, computed contracts are 0, routed orders are 0, and execution IDs are empty. S9 remains held.
- Checkpoint 38 continues to cover a reopened stop latch and persisted/account snapshot mismatch. The four persisted-state failure modes now have end-to-end test-driver coverage.
- No production source file was changed; no production defect was reproduced.

## Validation

- S6 sequential StrategyHub / multi-leg bridge E2E file: **33 passed / 0 failed / 0 skipped** (27.41s).
- Dynamic-risk / sequential-runtime / persisted-risk unit regression: **95 passed / 0 failed / 0 skipped** (3.86s).
- Combined focused regression: **128 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,094 passed / 0 failed / 0 skipped** (212.55s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed test file: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT39_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commit and scope

- Test commit: `1ae2c7a6b552a912e60a463edf2007f2e16c4483` (test-only).
- Documentation is committed separately; `AGENTS.md`, `README.md`, and `docs/CURRENT_BASELINE_V2.md` carry this checkpoint.
- Evidence is synthetic test-driver integration, not actual strategy/provider/broker execution, account reconciliation, profitability, or live readiness.
- S6 remains validation-only; S9 remains unapproved/disabled; actual account admission remains null/fail-closed at 0 pairs. Phase B was not entered. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational setting was accessed or changed.

Overall: `NOT_READY_FOR_LIVE`.