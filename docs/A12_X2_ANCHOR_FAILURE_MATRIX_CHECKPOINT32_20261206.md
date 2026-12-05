# A12 X2 Anchor Failure Matrix ? Checkpoint 32 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=X2 anchor/SQLite dual-record failure ordering, interrupted persistence, and eight-process concurrent trip writes)` / `NOT_READY_FOR_LIVE`.

## Changes and failure matrix

- Anchor writes now flush and `fsync` the temporary file before atomic replacement.
- If the independent anchor write fails, the SQLite trip transaction still commits the append-only stop latch; the call reports `X2_PERSISTED_STOP_ANCHOR_WRITE_FAILED`. On restart, the DB latch is loaded and the missing anchor is reconstructed from validated metadata.
- If the anchor advances but the SQLite metadata commit fails, the transaction rolls back while the anchor remains tripped. Restart detects the anchor/DB mismatch and fails closed instead of re-arming.
- Eight spawned processes simultaneously trip one shared validation-only store. All eight unique reasons are retained, every process exits successfully, and the anchor remains monotonic at `has_ever_tripped=1`.

## Validation

- Failure-ordering and concurrent-process tests: **3 passed**.
- Focused X2 / runtime auto-stop / virtual admission / dynamic risk / global admission-lock regression: **83 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,068 passed / 0 failed / 0 skipped** in **206.91s**.
- `py -m compileall -q application core environments tests`: PASS.
- Changed-file Ruff F63/F7/F82: PASS.
- `git diff --check`: PASS.
- Full pytest output: `reports/synth/A12_CHECKPOINT32_FULL_PYTEST_SINGLE_20261206.out`; exit marker `reports/synth/A12_CHECKPOINT32_FULL_PYTEST_SINGLE_20261206.exit` = `0`.

## Scope and limitations

- Synthetic validation-only tests on one Windows host and local filesystem. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new data collection, scheduler, or operating setting was accessed or changed.
- The eight-process test validates same-host SQLite serialization, not multi-host, network filesystem, power-loss, or hardware-failure behavior.
- `fsync` is applied to the anchor file before replacement; directory-entry durability and physical storage guarantees were not independently tested.
- The anchor path in tests is separate from the SQLite DB path but not a physically independent disk. The default anchor is adjacent to the DB; an external protected path and backup/restore policy remain deployment tasks.
- Loss of DB, initialization marker, and anchor together remains undetectable without an external backup. SHA-256 is an integrity digest, not an authenticated signature.
- S6 remains validation-only; S9 remains unapproved/disabled; account admission remains null/fail-closed (0 pairs); Phase B was not entered. Overall `NOT_READY_FOR_LIVE`.

## Changed files

- `application/composition/validation_only_runtime_auto_stop_switch.py`
- `tests/application/composition/test_validation_only_s2_x2_latch_persistence.py`
- `AGENTS.md`, `README.md`, `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
