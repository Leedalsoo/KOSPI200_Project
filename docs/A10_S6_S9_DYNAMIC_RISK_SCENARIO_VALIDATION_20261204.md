# A10 S6 ? S9 dynamic-risk pair scenario validation ? 2026-12-04

## Verdict

`VALIDATION_ONLY_PASS_PAIR_UNIT_SCENARIO_CHECK_NOT_RUNTIME_INTEGRATION`

This follow-up applies the No.1999 dynamic-risk calculation separately to the existing S6 and S9 validation-only candidate scenarios. It does not wire the engine into Runtime, combine the adapters, authorize orders, or certify simultaneous operation.

## Unit and inputs

- Risk unit: one strategy pair = PUT 1 + CALL 1. The stress-loss, premium and margin values below are aggregate pair inputs, not per-leg values.
- Synthetic pair input: stress loss KRW 60,000; gross premium KRW 100,000; margin KRW 50,000.
- Synthetic account: equity/peak KRW 10,000,000; available cash/margin KRW 2,000,000; daily loss limit KRW 200,000; base risk fraction 2%; strategy allocation 50%.
- Synthetic market: volatility 20, spread ratio 0.10, depth 4, DTE 8, quote age 1 second.
- Synthetic loss sensitivity for the S9-after-S6 case: KRW 20,000. This is not the observed PnL of the prior S6 replay.
- All scenario snapshots use `SYNTHETIC_SUPPLEMENT`, content-bound SHA-256 provenance and freshness checks. The synthetic policy is not a user-approved account risk setting.

## Results

| Scenario | Verdict | Pair units | Adjusted risk budget |
|---|---:|---:|---:|
| S6 baseline | `VALIDATION_ONLY_ALLOW` | 1 | KRW 100,000 |
| S9 after S6 flat; synthetic KRW 20,000 loss sensitivity | `VALIDATION_ONLY_ALLOW` | 1 | KRW 90,000 |
| S9 while S6 remains open | `VALIDATION_ONLY_SEQUENTIAL_GUARD` | 0 | KRW 0 |
| S6 and S9 under 2? volatility | `VALIDATION_ONLY_NO_CAPACITY` | 0 | KRW 50,000 |
| S6/S9 with approved account policy missing | `VALIDATION_ONLY_POLICY_UNSET` | 0 | KRW 0 |

The 2? volatility case reduces the market multiplier to 0.5; the remaining adjusted budget is below the pair stress-loss input, so quantity is zero. A missing approved account policy is not inferred from synthetic capital and remains fail-closed.

## Reconciliation with existing strategy evidence

- S6 reuses No.1954 evidence already referenced by Stage 4-1: 59,475 events, 4 signals, 4 fills, final flat. The dynamic-risk result is a separate calculation, not a replay rerun.
- S9 reuses the preserved-index anchored Stage 4-1 replay: 23,332 preserved index observations and 46,668 events per branch. Both `CLOSE_INSURANCE` and `STOP_LOSS` branches have 4 fills and final-flat projections. Their synthetic net PnL values are retained in the JSON evidence; they are not treated as approved account loss inputs.
- The S9 synthetic contract profile explicitly states its multiplier is an arbitrary validation scale, not an official KIS/KRX multiplier. Its risk profile is virtual validation-only and not an account approval.

## Tests and quality checks

Command:

```powershell
py -m pytest -q tests/environments/high_speed/test_validation_only_dynamic_risk_engine.py tests/environments/high_speed/test_a10_s6_s9_dynamic_risk_scenario_validation.py tests/application/composition/test_q25_a1_3_strategy6_risk_gate.py tests/application/composition/test_track6_per_leg_close_bridge.py tests/application/composition/test_s9_fee_inclusive_natural_runtime_e2e.py
```

Result: **43 passed / 0 failed**. The new scenario test file contributes 8 passing cases. Ruff check, `compileall` and `git diff --check` all passed.

## Limits and safety

- No Runtime integration, strategy adapter composition, strategy source modification, or order submission path was added.
- S9 spec v0.3 remains `DRAFT / USER REVIEW REQUIRED / NOT APPROVED FOR RUNTIME`.
- Stage 1-C approved account risk values remain null/fail-closed. Official KIS/KRX contract identity, multiplier, tick, tradability, expiry/calendar, actual costs/margin, provider ACK/reconciliation and actual account values remain unresolved.
- No KIS API, REAL_VTS, real account, Live order/provider API, collector restart, new data collection, `.env`, token cache, scheduler or operating setting was used or changed.
- Final readiness remains `NOT_READY_FOR_LIVE`.

## Artifacts

- Test: `tests/environments/high_speed/test_a10_s6_s9_dynamic_risk_scenario_validation.py`
- Runner: `verification/run_a10_s6_s9_dynamic_risk_scenarios_20261204.py`
- Evidence: `reports/synth/A10_S6_S9_DYNAMIC_RISK_SCENARIO_VALIDATION_20261204.json`
