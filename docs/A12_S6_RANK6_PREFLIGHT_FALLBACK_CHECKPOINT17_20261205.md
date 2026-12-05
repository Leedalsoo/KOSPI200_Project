# A12 checkpoint 17 — S6 rank-6 preflight fallback (2026-12-05 KST)

## Decision

VALIDATION_ONLY_PASS(scope=S6 rank-6 fallback is selected only when rank 5 is unavailable during preflight) / BLOCKED_FULL_SUITE_VALIDATION / NOT_READY_FOR_LIVE.

## Test target and result

- Added test_sequential_s6_entry_falls_back_to_rank6_only_when_rank5_is_unavailable in tests/core/test_track6_per_leg_trailing.py.
- The synthetic strategy context contains only rank-6 as a valid ranked candidate while lifecycle configuration still prefers rank 5.
- Track6DailyTailInsurance.evaluate_buy:
  - Performs the unavailable rank-5 preflight and then selects rank 6.
  - Emits a signal containing RANK:6.
  - Binds rank-6 PUT/CALL strikes and instrument identities.
  - Persists selected_rank=6 before returning the signal.
- Focused S6 strategy/lifecycle/spec suite: 35 passed / 0 failed / 0 skipped.
- compileall: PASS.
- Ruff F63,F7,F82 on changed and related S6 files: PASS.
- git diff --check: PASS.
- No production source defect reproduced; test-only change.

## Git and gate status

- Branch: work/q25-a12-strategy-validation-20261205.
- Test commit: 751bf5cc19025832caacb5b9c9440235bdc98b3f.
- Non-force push to work branch: PASS.
- Full-suite status remains BLOCKED_FULL_SUITE_VALIDATION from checkpoint 16. The 2,028-test collection has not yet produced a complete pytest result.
- Project200 remains at 657866ce5867cf120fa87961460152a024fce805. No Project200 push.

## Unchanged safety state

- Capital/account risk remain null/fail-closed; approved new-entry capacity remains 0 pairs.
- S6 remains first candidate. S9 v0.3 remains draft/unapproved/disabled.
- No actual KIS Option Master/account response, real broker provider, or production order behavior is certified.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, .env, token, collector restart, new collection, scheduler, or operations setting was accessed or changed.
- Overall readiness remains NOT_READY_FOR_LIVE.
