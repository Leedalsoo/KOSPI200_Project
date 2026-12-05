# A12 checkpoint 22 ? S6 restart reconciliation gates force-close

Date: 2026-12-05 KST  
Scope: validation-only; synthetic S6 lifecycle/restart state. No broker or order API.

## Finding

Test-first RED restored a synthetic S6 lifecycle with one filled PUT leg. `restore_snapshot()` correctly changed the state to `RECONCILIATION_REQUIRED`, but calling `force_close_due()` at 15:10 KST returned `FORCE_CLOSE` from the persisted `open_quantity` before authoritative post-restart position reconciliation. A caller could therefore act on stale persisted exposure.

## Source fix

`force_close_due()` now returns `RECONCILE` with the existing reconciliation reason whenever lifecycle status is `RECONCILIATION_REQUIRED`. It does not mutate the snapshot or emit a force-close action in this state. The regression then supplies a matching synthetic authoritative position snapshot, verifies `RECONCILED` / `SINGLE_LEG_HELD`, and confirms that the 15:10 force-close action becomes available only after reconciliation.

## Verification

- RED before fix: 1 failed; expected `RECONCILE`, actual `FORCE_CLOSE`.
- Lifecycle file: **22 passed**.
- Focused S6 lifecycle/trailing/spec/restart-budget/state-store/outbox/close-bridge/entry-cutoff regression: **83 passed / 0 failed / 0 skipped**.
- Isolated U19 startup-adapter test associated with the full-suite setup error: **1 passed**.
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source/test: PASS.
- `git diff --check`: PASS.
- Full repository pytest was attempted three times, single process each. Results: first **2,027 passed / 3 errors**, next **2,029 passed / 1 error**, final **2,029 passed / 1 error**. The errors are setup-time `PermissionError [WinError 32]` in `tests/conftest.py:113` while unlinking the same S9 validation SQLite file `data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/manifest.s9-validation-state.sqlite3`. The affected U19 startup-adapter test passes when run alone. This is recorded as `BLOCKED_FULL_SUITE_VALIDATION`; it is not counted as a full-suite pass and no unrelated fixture/cleanup behavior was changed.

## Git and governance

- Code/test commit: `7696933e96a5e6b1655a1c951a7ab72185a29c63`.
- Non-force push to `work/q25-a12-strategy-validation-20261205` succeeded; remote work HEAD verified at the same SHA.
- `origin/Project200` remains `ce0beb167db3afe1ed46072168bd27e3bf58498a`. Promotion withheld because the full-suite zero-error gate did not pass.
- Validation-only synthetic evidence. Account capital/risk remain null/fail-closed (0 approved pairs); S9 v0.3 remains draft/unapproved/disabled; overall `NOT_READY_FOR_LIVE`.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart/new collection, scheduler, or operations setting was accessed or changed. Existing untracked diagnostics and runtime lock artifacts were preserved.
