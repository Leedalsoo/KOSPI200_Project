# A12 S6 malformed freshness verdict pair-atomicity ? Checkpoint 45 (2026-12-06 KST)

## Verdict

VALIDATION_ONLY_PASS(scope=S6 pair rejects malformed freshness-provider results atomically) / NOT_READY_FOR_LIVE.

## RED reproduction and source correction

- RED reproduced in the S6 sequential StrategyHub / MultiLegBridge test-driver E2E: when the PUT freshness provider returned a dictionary rather than FreshnessVerdict, admits_freshness_verdict_for_identity() dereferenced admits_risk_increase and raised AttributeError outside the provider exception handler.
- A second malformed shape was identified: a FreshnessVerdict instance carrying a non-FreshnessStatus status value could reach rejection formatting and raise on .value.
- Source fix in application/composition/virtual_multi_leg_execution.py: validate provider output type and enum status before calling freshness admission helpers; malformed values become MARKET_DATA_FRESHNESS_VERDICT_INVALID:<shape> and the pair is rejected. The loop still evaluates the other leg, preserving pair-level aggregation.
- New E2E scenarios cover a dict result and a FreshnessVerdict with malformed status. In both, PUT/CALL are REJECTED, routed orders are 0, execution IDs are empty.
- This was a real source defect; production source was modified after RED reproduction.

## Verification

- New malformed-verdict focused tests: 2 passed / 0 failed / 0 skipped.
- Freshness / StrategyHub / OMS / contract focused regression: 71 passed / 0 failed / 0 skipped.
- Authoritative single-process full pytest: 2,104 passed / 0 failed / 0 skipped (258.74s; exit 0).
- compileall: PASS.
- Changed source/test Ruff F63/F7/F82: PASS.
- git diff --check: PASS.

## Git and documentation

- Code/test commit: 75da70404129ecb7a5e826ddeae4771c4b362f21.
- Non-force push to origin/work/q25-a12-strategy-validation-20261205 and origin/Project200 completed; both remote refs verified at the code/test commit before documentation commit.
- This report and the current baseline / AGENTS / README updates are committed separately.

## Boundaries

- Synthetic validation-only test-driver evidence; not actual KIS market data, broker/provider, account, order, or execution evidence.
- S6 remains validation-only; S9 remains unapproved/disabled.
- Capital and account risk values remain null/fail-closed; actual account admission remains 0 pairs.
- Phase B not entered. No real account, Live/REAL_VTS, credential, provider/order API, collector restart, new collection, scheduler, or operating-configuration access.
- Overall status remains NOT_READY_FOR_LIVE.
