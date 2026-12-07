SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A12 S6 malformed freshness timestamp/hash atomicity ? Checkpoint 47 (2026-12-06 KST)

## Verdict

VALIDATION_ONLY_PASS(scope=S6 pair rejects typed freshness verdicts with malformed timestamp/hash fields) / NOT_READY_FOR_LIVE.

## RED reproduction and source correction

- RED reproduced in the S6 sequential StrategyHub / MultiLegBridge test-driver E2E: a typed FreshnessVerdict with source_instant="not-a-datetime" raised AttributeError at .tzinfo; a bytes evidence_sha256 raised TypeError inside re.fullmatch.
- Source fix in application/composition/virtual_multi_leg_execution.py: the pre-admission shape guard validates optional source_instant and received_at as datetime values when present, and evidence_sha256 as a string when present. Malformed fields return MARKET_DATA_FRESHNESS_VERDICT_INVALID:<field> before admission helpers run.
- Added two one-leg malformed scenarios. Both reject PUT/CALL, route 0 orders, and emit no execution IDs.
- Existing checks for FreshnessVerdict class, status enum, and policy_version string remain in the same guard.

## Verification

- New malformed timestamp/hash focused tests: 2 passed / 0 failed / 0 skipped.
- Complete malformed verdict matrix: 5 passed / 0 failed / 0 skipped.
- Freshness / StrategyHub / OMS / contract focused regression: 74 passed / 0 failed / 0 skipped.
- Authoritative single-process full pytest: 2,107 passed / 0 failed / 0 skipped (253.35s; exit 0).
- compileall: PASS.
- Changed source/test Ruff F63/F7/F82: PASS.
- git diff --check: PASS.

## Git and documentation

- Code/test commit: 35e29b133fae653b17241a716a88ead7c2d1ac04.
- Non-force push to origin/work/q25-a12-strategy-validation-20261205 and origin/Project200 completed; both remote refs verified at the code/test commit before documentation commit.
- This report and current baseline / AGENTS / README updates are committed separately.

## Boundaries

- Synthetic validation-only test-driver evidence; not actual KIS market data, broker/provider, account, order, or execution evidence.
- S6 remains validation-only; S9 remains unapproved/disabled.
- Capital and account risk values remain null/fail-closed; actual account admission remains 0 pairs.
- Phase B not entered. No real account, Live/REAL_VTS, credential, provider/order API, collector restart, new collection, scheduler, or operating-configuration access.
- Overall status remains NOT_READY_FOR_LIVE.
