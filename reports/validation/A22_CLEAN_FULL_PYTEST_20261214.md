# A22 Clean Full Pytest Evidence ? 2026-12-14

## Result

- Base HEAD: 80ca4380287b73661d9cb5deb269c66d1f348284 (Project200).
- Environment: fresh local clone at recorded HEAD with 66 SHA-verified working-tree overlay files and 103 SHA-verified preserved fixtures.
- Pytest: 2,220 passed / 0 failed / 5 skipped.
- Duration: 422.81 seconds (7:02); exit code 0.
- Fixture copy: 103/103; absent: 0; SHA mismatch: 0.
- Working-tree overlay SHA-256: 770fe5c4571403335c2a4883144d74db85075deb2918f943e1ffd0e387609038.
- Code overlay SHA-256: ed9ecb501ed11af42ee8e4821cc392886061ba6c97cbe1d40dcaa5449096eb23.
- Result JSON: reports/validation/A22_CLEAN_FULL_PYTEST_20261214.json.
- JUnit XML: reports/validation/A22_CLEAN_FULL_PYTEST_20261214.xml.
- Skip audit: reports/validation/A21_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261212.md.

## Preserved skips

1. test_validation_only_s2_source_evidence_providers.py:275 ? original read-only KIS source fixture is not mounted.
2. test_validation_only_s2_x2_latch_persistence.py:89 ? original KIS source inventory is not mounted.
3. test_validation_only_s2_x2_latch_persistence.py:154 ? original KIS source inventory is not mounted.
4. test_validation_only_s2_x2_latch_persistence.py:170 ? original KIS source inventory is not mounted.
5. test_validation_only_s2_x2_latch_persistence.py:193 ? original KIS source inventory is not mounted.

All five are the existing fixture-availability skips; no new skip reason was introduced.

## A22 verification

- S7 focused strategy regression: 104 passed; S7 direction tests included in the clean full suite.
- S8 focused strategy/config/register regression: 121 passed.
- Control Tower UI/registry contracts: 16 passed.
- USER_PARAMETERS schema/register checks: 24 passed.
- scripts/sync_user_parameters.py --dry-run: sync diff=0.
- compileall, Node syntax checks (app.js, user_parameters.js), and git diff --check: PASS.
- USER_PARAMETERS connectivity: 25 CONNECTED / 195 FILE_ONLY; P2 structural B items: 23 CONNECTED / 58 FILE_ONLY.

## Safety and interpretation

No USER_PARAMETERS operating value was changed. No KIS/KRX API, credentials/tokens, new collection, REAL_VTS, live account, order, scheduler, capital/risk input, source-data mutation, or safety-switch UI action was used.

Connectivity and sensitivity tests establish only that a test-only parameter change moves program behavior in the expected direction. They do not establish parameter suitability or profitability. Synthetic/virtual results are plumbing validation only. Live readiness remains SYNTHETIC / NOT_READY_FOR_LIVE.
