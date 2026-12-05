# A12 checkpoint 19 ? S6 rank-6 restart reconciliation mismatch guard (2026-12-05 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=S6 restored rank-6 lifecycle remains blocked when authoritative order identity reconciliation fails)` / `NOT_READY_FOR_LIVE`.

## Test target and result

- Extended `tests/core/test_track6_per_leg_trailing.py::test_sequential_s6_entry_falls_back_to_rank6_only_when_rank5_is_unavailable`.
- After rank 6 is selected and persisted, a fresh strategy instance restores selected rank, PUT/CALL identities and trading date, and enters `RECONCILIATION_REQUIRED`.
- Before reconciliation, `evaluate_buy()` returns no signal.
- Synthetic authoritative reconciliation deliberately supplies `order_ids_match=False` with an otherwise complete zero-position snapshot. Result is `BLOCKED` with `TRACK6_ORDER_ID_RECONCILIATION_FAILED`.
- The lifecycle remains `RECONCILIATION_REQUIRED`; `selected_rank=6` remains persisted; a subsequent `evaluate_buy()` still returns no signal.
- Focused Track6 strategy/lifecycle/contract tests: **39 passed / 0 failed / 0 skipped**.
- Full repository pytest, single-process authoritative run: **2,028 passed / 0 failed / 0 skipped** in **195.43s**.

## Concurrent-run diagnostics

Two overlapping pytest runs were already present during the initial full-suite attempt. The test fixture in `tests/conftest.py` cleans shared S9 validation SQLite journals; concurrent execution caused Windows `PermissionError` during journal unlink and `sqlite3.OperationalError: no such table: events`. These runs ended with 2,025 passed/3 errors and 2,026 passed/1 failed/1 error. They are treated as invalid concurrency-contaminated diagnostics, not product-code defects or accepted regression results. After all overlapping processes exited, the single-process full-suite run completed with 2,028 passed and no failures/errors/skips.

## Quality gates

- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed/related Track6 files: PASS.
- `git diff --check`: PASS.
- No production source defect reproduced; test-only change.

## Git

- Test commit: `3e9f820bb648ca01556b68924320895724b84aa8`.
- Work branch: `work/q25-a12-strategy-validation-20261205`.
- Project200 promotion requires a fresh remote ancestry check and non-force fast-forward after documentation commit.

## Safety and remaining limits

- Account capital/risk remain null and fail-closed; approved new-entry capacity remains 0 pairs.
- S6 remains the first candidate. S9 v0.3 remains draft, unapproved and disabled.
- Synthetic reconciliation verifies fail-closed lifecycle behavior only; it does not certify an actual KIS broker response or account position.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, .env, collector restart, new collection, scheduler or operations setting was accessed or changed.
- Overall readiness remains `NOT_READY_FOR_LIVE`.
