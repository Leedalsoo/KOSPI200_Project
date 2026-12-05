# A12 S6 Cross-Process Risk-State Monotonicity — Checkpoint 29 (2026-12-06 KST)

## Decision

VALIDATION_ONLY_PASS(scope=separate-process stale peak write is rejected; newer persisted high-water mark remains intact) / NOT_READY_FOR_LIVE.

## Test and result

- Added a real spawned-process regression using the existing SQLite validation-only risk-state store.
- Child process loads a KRW 100,000,000 peak. Parent process persists KRW 130,000,000. Child then attempts a stale KRW 120,000,000 write from its independent process/store instance.
- Expected A12_RISK_STATE_PEAK_EQUITY_REGRESSION is returned; persisted peak remains KRW 130,000,000.
- No production source defect was reproduced; this checkpoint adds a process-boundary regression test only.
- Focused risk/lock/sequential runtime regression: 28 passed / 0 failed / 0 skipped. New risk progression test file: 3 passed.
- An earlier full-suite attempt overlapped another pytest process and hit two setup-time S9 SQLite unlink PermissionError [WinError 32] errors in tests/conftest.py:113; that run is excluded as invalid concurrency-contaminated evidence.
- After confirming no other pytest process remained, authoritative single-process full pytest: 2,061 passed / 0 failed / 0 skipped in 197.09s.
- py -m compileall -q application core environments tests: PASS.
- Changed-file Ruff F63,F7,F82: PASS. git diff --check: PASS.

## Scope and limitations

This is a deterministic two-process local SQLite regression, not a high-contention stress campaign, multi-host/distributed lease proof, KIS/provider integration, or broker evidence. The A11 global S6/S9 admission-lock tests were also included in the focused regression. All inputs are synthetic; S6 remains validation-only, S9 remains unapproved/disabled, account admission remains null/fail-closed (0 pairs), and NOT_READY_FOR_LIVE remains the overall decision.

No account, Live/REAL_VTS, order/API, credentials, .env, collector restart, new data collection, scheduler, or operations settings were accessed or changed. Existing untracked diagnostics, runtime lock files, and the original Root checkout were preserved.

## Evidence paths

- Focused test: tests/application/composition/test_a12_risk_peak_equity_progression.py
- Authoritative full-suite output: reports/synth/A12_CHECKPOINT29_FULL_PYTEST_SINGLE_20261206.out
- Full-suite exit code: reports/synth/A12_CHECKPOINT29_FULL_PYTEST_SINGLE_20261206.exit (0)