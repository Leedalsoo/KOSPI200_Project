# A22 Clean Full Pytest Evidence ? 2026-12-14

## Result

- Base HEAD: `bdbf6d63dc8a70a38ab6f2b53d80a9038c6c08df` (`Project200`).
- Environment: fresh local clone at recorded HEAD with 58 SHA-verified working-tree overlay files and 103 SHA-verified preserved fixtures.
- Pytest: **2,201 passed / 0 failed / 5 skipped**.
- Duration: 646.60 seconds (10:46).
- Fixture copy: 103/103; absent: 0; SHA mismatch: 0.
- Exit code: 0.
- Working-tree overlay SHA-256: `d740b608a031dd2b6b319f81398379df8c615fff4ee4c96a970f484ef09fb36e`.
- Code overlay SHA-256: `88f9b946e8390fa8c3c1cfc048c55adb16dad5c53d7bfda1f457ac3468554a20`.
- Result JSON: `reports/validation/a22_s3_clean_full_pytest/result.json`.
- JUnit XML: `reports/validation/a22_s3_clean_full_pytest/junit.xml`.
- Skip audit: `reports/validation/A21_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261212.md`.

## Environment handling

The run used `D:\Temp` for TEMP/TMP/LOCALAPPDATA and a D:-resident source clone. Six existing evidence files were copied byte-for-byte from the working tree into the source clone to avoid line-ending normalization changing their SHA-256 values. No project source data, fixtures, or user untracked files were deleted.

## Preserved skips

1. `test_validation_only_s2_source_evidence_providers.py:275` ? original read-only KIS source fixture is not mounted.
2. `test_validation_only_s2_x2_latch_persistence.py:89` ? original KIS source inventory is not mounted.
3. `test_validation_only_s2_x2_latch_persistence.py:154` ? original KIS source inventory is not mounted.
4. `test_validation_only_s2_x2_latch_persistence.py:170` ? original KIS source inventory is not mounted.
5. `test_validation_only_s2_x2_latch_persistence.py:193` ? original KIS source inventory is not mounted.

## S3 and UI/config verification

- S3 strategy regression: 59 passed.
- User-parameter schema/register tests: 24 passed.
- Control Tower UI/registry contract tests: 10 passed.
- S3 direction tests: 2 passed (normal-exit cooldown and stop-exit cooldown each increase post-close cooldown ticks when raised by one test-only tick).
- `scripts/sync_user_parameters.py --dry-run`: `sync diff=0`.
- `compileall`: PASS.
- Node syntax check: PASS.
- `git diff --check`: PASS.

The run verifies synthetic/virtual plumbing only. It does not establish parameter suitability, profitability, broker behavior, or live readiness. Status remains `SYNTHETIC / NOT_READY_FOR_LIVE`.
