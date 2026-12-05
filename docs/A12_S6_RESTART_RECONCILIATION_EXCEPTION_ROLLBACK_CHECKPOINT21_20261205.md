# A12 checkpoint 21 ? S6 restart reconciliation exception rollback

Date: 2026-12-05 KST  
Scope: validation-only; synthetic malformed authoritative payload only.

## Finding

A RED regression passed a malformed authoritative position quantity (`"not-an-integer"`) while a restored S6 PUT order was pending. `complete_restart_reconciliation()` raised `ValueError` during normalization after switching `self.snapshot` to a staged deep copy. Although the original snapshot object remained intact, the lifecycle instance was left pointing at the staged object. This violated snapshot identity preservation and could make callers holding the original snapshot observe a different object from the lifecycle.

## Fix

The staged reconciliation call is now guarded. If normalization or reconciliation raises, `self.snapshot` is restored to the original snapshot object before the exception is re-raised. Existing behavior remains: successful reconciliation commits staged state; a returned `BLOCKED` action restores the pre-attempt values while preserving object identity.

## Verification

- RED before fix: 1 failed; `restored.snapshot is original_snapshot` was false after the malformed payload raised `ValueError`.
- After fix: lifecycle test file **21 passed**.
- Focused S6 lifecycle/trailing/spec/restart-budget/state-store/outbox regression: **68 passed / 0 failed / 0 skipped**.
- Full repository pytest, single process: **2,029 passed / 0 failed / 0 skipped** in **201.80s**.
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source/test: PASS.
- `git diff --check`: PASS.

## Git and governance

- Code/test commit: `58f98e574dc99c18e67026495a127f8e278878e4`.
- Work branch push: non-force push succeeded; remote work branch HEAD verified at the same SHA.
- Project200 at checkpoint start: `38ba65cefaffb67119e7a1139cd81907c5755c8f`. Project200 promotion follows only after docs update, full-suite evidence, and non-force fast-forward ancestry verification.
- Validation-only synthetic evidence; no actual broker/provider semantics certified. Account capital/risk remain null/fail-closed (0 approved pairs); S9 v0.3 remains draft/unapproved/disabled; overall `NOT_READY_FOR_LIVE`.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart/new collection, scheduler, or operations setting was accessed or changed. Existing untracked diagnostics and runtime lock artifacts were preserved.
