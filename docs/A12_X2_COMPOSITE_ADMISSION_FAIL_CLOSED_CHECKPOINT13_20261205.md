# A12 checkpoint 13 — X2 composite admission fail-closed when both internal latches fail (2026-12-05 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=X2 admission overlay denies orders when both RiskGuard and RiskEngine latch operations fail)` / `NOT_READY_FOR_LIVE`.

## Test-first target and result

- Distinct target: both underlying latch mechanisms fail (`RiskGuard.engage/evaluate` and `RiskEngine.trigger_kill_switch` raise), leaving the stop-switch diagnostic snapshot at `TRIP_LATCH_FAILED` and `order_admission_blocked=False`. Verify the integrated admission overlay still denies new orders based on the non-`ARMED` X2 state.
- Added `test_x2_admission_overlay_blocks_when_both_internal_latches_fail` to `tests/application/composition/test_validation_only_runtime_auto_stop_switch.py`.
- The test confirms underlying latch failure is reported honestly (`TRIP_LATCH_FAILED`, `latch_confirmed=False`), but `ValidationOnlyRuntimeStopAdmissionSource` projects a deny snapshot (`admission_allowed=False`, `kill_switch_engaged=True`, RED health) and the actual `RiskGate.admit_order()` rejects with `RISK_GUARD_BLOCKED:X2_RUNTIME_STOP_LATCHED:...`.
- New test: **1 passed**. Focused X2 auto-stop + X2 Virtual admission + sequential allocator regression: **72 passed / 0 failed / 0 skipped**.
- Full repository pytest after restoring 97 missing synthetic/accepted fixtures from preserved roots: **2,023 passed / 0 failed / 0 skipped** in 194.98 seconds.
- All 97 source files and temporary copies were SHA-256 verified (97/97) before tests. After tests, temporary copies were hash-verified and removed; preserved source hashes remained unchanged (97/97).
- Restore manifest: `reports/synth/A12_CHECKPOINT13_TEMP_DATA_RESTORE_MANIFEST_20261205.csv`; SHA-256 `0BEB0587D1F2F8C30459C8B4A213A365F5E2463941D421A00C2C14DFEDE28CC8`.
- `compileall`, targeted Ruff F63/F7/F82, and `git diff --check`: PASS.

## Source/Git disposition

- No production source defect reproduced. Existing composite admission overlay already denies on any non-`ARMED` stop status even when both internal latches fail. Test-only change; no production source modified.
- Branch: `work/q25-a12-strategy-validation-20261205`. Project200 prior HEAD: `6ade31c915528998f9f02612930eb68d850b0d9e`.
- Full zero-skip suite passed; validation-only change is eligible for non-force fast-forward promotion after remote recheck.
- Existing two untracked one-byte runtime lock files and Root dirty/untracked entries remain untouched. Temporary fixtures removed; preserved originals unchanged.
- Capital/account risk remain null/fail-closed (0 approved pairs); S9 v0.3 remains draft/unapproved/disabled. No real account, Live/REAL_VTS, API, order, credential, `.env`, collector restart, new collection, scheduler, or operations setting was accessed or changed.
