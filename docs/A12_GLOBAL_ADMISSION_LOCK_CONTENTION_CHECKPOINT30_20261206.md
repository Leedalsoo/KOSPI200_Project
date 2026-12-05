# A12 Global Admission Lock Contention — Checkpoint 30 (2026-12-06 KST)

## Decision

VALIDATION_ONLY_PASS(scope=three rounds of eight-process simultaneous S6/S9 admission contention) / NOT_READY_FOR_LIVE.

## Test design and result

- Extended tests/application/test_a11_strategy_runtime_admission_lock.py with a spawn-based 8-process contention test.
- Ran three rounds against one shared validation-only lock file. In each round, all eight contenders were released simultaneously; exactly one acquired the OS-backed global admission lease and seven received GLOBAL_ADMISSION_LOCKED.
- Verified all contenders exited cleanly and a fresh S6 lease could be acquired after each round.
- Existing two-process S6/S9 serialization and owner-process crash-release tests remain in the same focused suite.
- No production source defect was reproduced; test-only change.
- Focused lock/sequential-runtime/risk-state regression: 29 passed / 0 failed / 0 skipped (5.20s).
- Authoritative single-process full pytest: 2,062 passed / 0 failed / 0 skipped (203.85s).
- py -m compileall -q application core environments tests: PASS.
- Changed-file Ruff F63/F7/F82: PASS.
- git diff --check: PASS.

## Scope and limitations

This is a deterministic local 8-process contention test on one Windows host and a local filesystem. It does not establish multi-host/network-filesystem lock safety, long-duration lease behavior, host failure recovery, broker/provider integration, or live readiness. It is not a statistical throughput or load benchmark.

S6 remains validation-only; S9 remains unapproved/disabled; account admission remains null/fail-closed (0 pairs); Phase B remains unapproved. Overall decision remains NOT_READY_FOR_LIVE. No real account, Live/REAL_VTS, API, order, credentials, .env, collector restart, new collection, scheduler, or operations settings were accessed or changed. Original Root checkout and its dirty/untracked files were not modified.

## Evidence

- Test: tests/application/test_a11_strategy_runtime_admission_lock.py
- Full pytest output: reports/synth/A12_CHECKPOINT30_FULL_PYTEST_SINGLE_20261206.out
- Full pytest exit marker: reports/synth/A12_CHECKPOINT30_FULL_PYTEST_SINGLE_20261206.exit (0)