# S9 validation-only candidate approval — 2026-12-06 KST

## Decision

The user explicitly approved S9 (Strategy 9, `track9_event_overnight_insurance`) as a **validation-only candidate**. This approval does not approve Phase B, production runtime, real-account connectivity, Live/REAL_VTS, KIS/provider/order APIs, or real orders.

## Runtime scope

- S9 validation is enabled only inside the isolated, manifest-bound synthetic replay path using `Track9ValidationOnlyRuntimeAdapter` and the S9-specific validation-only dataset, contract profile, and risk profile.
- The existing risk profile remains `validation_only=true`, `runtime_eligible=false`, `production_runtime_eligible=false`, `allow_kis_api=false`, `allow_real_vts=false`, `allow_live_orders=false`, `allow_real_account=false`, and `operational_config_mutated=false`. Virtual-broker orders are permitted only inside that manifest-bound replay.
- The S6-only default runtime remains unchanged. `attach_a11_s6_s9_sequential_validation_runtime` keeps `s9_validation_enabled=False` by default and requires an explicit S9 synthetic adapter when the flag is true. Do not globally flip this default or use S9 in ordinary/production runtime.
- S9 v0.3 strategy policy remains the validation candidate: independent ATM PUT+CALL, 15:00 KST entry, one contract per leg in the synthetic profile, ±1.00% opening-move boundary. These are strategy rules, not evidence of actual KIS tradability or contract identity.

## Verification

- Ran `py -3.14 -m pytest -q tests/application/composition/test_s9_fee_inclusive_natural_runtime_e2e.py tests/application/composition/test_s9_partial_reject_runtime_e2e.py tests/application/composition/test_a11_sequential_strategy_runtime.py`.
- Result: **34 passed / 0 failed / 0 skipped** in 5.54s.
- This confirms the isolated S9 synthetic runtime paths and the sequential runtime's default-held / explicit-opt-in guards. It does not certify actual market, broker, account, or order behavior.

## Remaining restrictions

Account capital/risk values remain null and fail-closed; actual account admission remains 0 pairs. S9 validation approval does not alter the S6-first deployment order or authorize real execution. Phase B has not started. Overall status remains `NOT_READY_FOR_LIVE`.