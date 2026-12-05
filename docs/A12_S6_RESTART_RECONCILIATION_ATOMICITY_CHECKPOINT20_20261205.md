# A12 checkpoint 20 ? S6 restart reconciliation atomicity

Date: 2026-12-05 KST
Scope: validation-only; synthetic authoritative order/position fixtures only.

## Finding

A test-first regression used a restored S6 lifecycle with a pending PUT order `P-1`. A synthetic authoritative order report stated `FILLED` (quantity 1, execution price 1.35), while the authoritative position snapshot stated PUT=0/CALL=0. The method correctly returned `BLOCKED / TRACK6_POSITION_STATE_MISMATCH`, but it had already cleared the pending order ID and mutated filled/open quantity and average fill price. That partial mutation made a failed reconciliation non-atomic and could discard the pending order identity needed for a later retry.

## Fix

`Track6OrderLifecycle.complete_restart_reconciliation` now applies the reconciliation against a deep-copied staged snapshot. It commits the staged state only when the action is `RECONCILED`; on a blocked result, the original snapshot values and object identity are restored. A later synthetic report with matching PUT=1/CALL=0 reconciles successfully using the same `P-1` identity and restores `SINGLE_LEG_HELD` with fill price 1.35.

## Verification

- RED before fix: 1 failed; failure showed `working_client_order_id` became `None` instead of retaining `P-1` after the blocked mismatch.
- Focused Track6/lifecycle/contract/runtime/dynamic-risk tests: 157 passed / 0 failed / 0 skipped.
- Full repository pytest: 2,028 passed / 0 failed / 0 skipped (205.47 seconds, single process).
- `py -m compileall -q core/strategy/track6_order_lifecycle.py tests/core/test_track6_order_lifecycle.py`: PASS.
- Ruff F63/F7/F82 on changed source and test: PASS.
- `git diff --check`: PASS.

## Git and governance

- Code/test commit: `5fda346c1448c32b46009867cbe5e7b2ded9e07b`.
- Documentation commit: recorded separately after this report and baseline update.
- Project200 push: only after full-suite pass and verified non-force fast-forward ancestry.
- Scope remains validation-only. Account capital/risk null and fail-closed (0 approved pairs); S9 v0.3 draft/unapproved/disabled; final readiness `NOT_READY_FOR_LIVE`.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart/new collection, scheduler, or operations setting was accessed or changed.
