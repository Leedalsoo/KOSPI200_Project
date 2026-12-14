# A22 Clean Full Pytest Evidence ? 2026-12-14

## Result

- Base HEAD: `c1ee20c150a9fd12df1c970274dbdf2669f25224` (`Project200`).
- Environment: fresh local clone at recorded HEAD with 60 SHA-verified working-tree overlay files and 103 SHA-verified preserved fixtures.
- Pytest: **2,208 passed / 0 failed / 5 skipped**.
- Duration: 656.93 seconds (10:56).
- Fixture copy: 103/103; absent: 0; SHA mismatch: 0.
- Exit code: 0.
- Working-tree overlay SHA-256: `031027833c4eb2c6d8194e47f6b0c706816484b85d05d3fcab0a3c1729c37bc5`.
- Code overlay SHA-256: `e8fe7a4bcc4ae7c9e912ec49d966fec7269db1a91615e4a550fe52aebeb91009`.
- Result JSON: `reports/validation/a22_s5_clean_full_pytest/result.json`.
- JUnit XML: `reports/validation/a22_s5_clean_full_pytest/junit.xml`.
- Skip audit: `reports/validation/A21_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261212.md`.

## Environment handling

The run used `D:\Temp` for TEMP/TMP/LOCALAPPDATA and a D:-resident source clone. Six existing evidence files were copied byte-for-byte from the working tree into the source clone to avoid line-ending normalization changing their SHA-256 values. No project source data, fixtures, or user untracked files were deleted.

## Preserved skips

1. `test_validation_only_s2_source_evidence_providers.py:275` ? original read-only KIS source fixture is not mounted.
2. `test_validation_only_s2_x2_latch_persistence.py:89` ? original KIS source inventory is not mounted.
3. `test_validation_only_s2_x2_latch_persistence.py:154` ? original KIS source inventory is not mounted.
4. `test_validation_only_s2_x2_latch_persistence.py:170` ? original KIS source inventory is not mounted.
5. `test_validation_only_s2_x2_latch_persistence.py:193` ? original KIS source inventory is not mounted.

## S3 and S5 verification

- S3 strategy regression: 59 passed; S3 direction tests: 2 passed.
- S5 strategy regression/config/register/sensitivity: 45 passed; S5 direction tests: 7 passed.
- Control Tower UI/registry contract tests: 10 passed.
- User-parameter schema/register tests: 24 passed.
- `scripts/sync_user_parameters.py --dry-run`: `sync diff=0`.
- `compileall`: PASS.
- Node syntax check: PASS.
- `git diff --check`: PASS.

Seven S5 existing-position exit parameters are manifest-injected at unchanged defaults. Four S5 entry-only values remain FILE_ONLY because the current strategy entry policy is fail-closed (`CURRENT_EXECUTION_POLICY_APPROVED=False`). The entry-contract quantity conflict (code 2 vs manifest 1) remains unchanged and open for user decision.

The run verifies synthetic/virtual plumbing only. It does not establish parameter suitability, profitability, broker behavior, or live readiness. Status remains `SYNTHETIC / NOT_READY_FOR_LIVE`.
