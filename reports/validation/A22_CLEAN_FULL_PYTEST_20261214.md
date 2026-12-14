# A22 Clean Full Pytest Evidence — 2026-12-14

## Result

- Base HEAD: 30b64f9a7b634808a7c7f5d827b4502d12258928
- Branch: Project200
- Environment: fresh local clone at the recorded HEAD with 57 SHA-verified working-tree overlay files and 103 SHA-verified preserved fixtures.
- Pytest: **2,199 passed / 0 failed / 5 skipped**
- Duration: 665.48 seconds
- Fixture copy: 103/103; absent: 0; SHA mismatch: 0
- Pytest exit code: 0
- Skip audit: reports/validation/a22_s2_clean_full_pytest/skip_audit.md
- Result JSON: reports/validation/a22_s2_clean_full_pytest/result.json
- JUnit XML: reports/validation/a22_s2_clean_full_pytest/junit.xml

## Environment handling

The C: volume was full and the first D: run still used the default LOCALAPPDATA SQLite location. The passing run used D:\Temp for TEMP/TMP and LOCALAPPDATA, and used a D:-resident Project200 clone as the runner source so the stable skip report was also written on D:. No project data, source datasets, or user untracked files were deleted.

## Preserved skips

1. test_validation_only_s2_source_evidence_providers.py:275 — original read-only KIS source fixture is not mounted.
2. test_validation_only_s2_x2_latch_persistence.py:89 — original KIS source inventory is not mounted.
3. test_validation_only_s2_x2_latch_persistence.py:154 — original KIS source inventory is not mounted.
4. test_validation_only_s2_x2_latch_persistence.py:170 — original KIS source inventory is not mounted.
5. test_validation_only_s2_x2_latch_persistence.py:193 — original KIS source inventory is not mounted.

## Related targeted verification

- S2 parameter/config and Track2 regressions: 31 passed.
- S2 composition/runtime regressions: 101 passed / 2 skipped.
- Control Tower UI and validation-evidence contracts after registry count update: 10 passed.
- Combined post-registry refresh checks (UI contracts, user-parameter schema, parameter register, and S2 sensitivity): 35 passed.
- compileall: PASS.
- Node syntax check: PASS.
- git diff --check: PASS.

This verifies synthetic/virtual plumbing only. It does not establish parameter suitability, profitability, broker behavior, or live readiness. Status remains SYNTHETIC / NOT_READY_FOR_LIVE.
