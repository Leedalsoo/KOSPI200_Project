# A10 S6 -> S9 strategy-specific dynamic-risk calibration - 2026-12-04

## Verdict

`VALIDATION_ONLY_STRATEGY_PROFILE_CALIBRATION_PASS_NO_PAIR_CAPACITY_UNDER_SYNTHETIC_POLICY`

This step replaces the generic pair-risk smoke inputs used in No.2000 with strategy-specific inputs derived from preserved S6/S9 validation profiles, synthetic scenarios and fee evidence. It does not wire the engine into Runtime or approve a strategy for execution.

## Controlling scope

- No.1998 confirms Stage 0-5 and the Stage 6-1 through 6-10 validation-only report are complete. Completed scopes are reused, not repeated.
- No.2000 generic pair values (KRW 60,000 stress loss / KRW 100,000 premium / KRW 50,000 margin) remain valid only as a generic engine smoke fixture. Its one-pair ALLOW result is not a strategy-specific admission result.
- Candidate order remains S6 then S9, sequentially. Risk unit is one PUT + one CALL pair, one contract per leg.
- All derived pair values below are synthetic validation supplements, not official KIS/KRX values.

## Reconciled strategy inputs

| Input | S6 | S9 |
|---|---:|---:|
| Gross pair premium | KRW 602,500 | KRW 1,040,000 |
| Entry fee reserve | KRW 2,383 | KRW 250 |
| Conservative exit fee reserve | KRW 2,383 | KRW 250 |
| Pair max-loss reserve | KRW 607,266 | KRW 1,040,500 |
| Validation max-loss cap | KRW 622,500 | KRW 5,000,000 |

### S6 derivation

- Preserved S6 fee-reserve case: PUT 1.15P + CALL 1.26P, synthetic multiplier KRW 250,000 per point/leg.
- Gross premium: KRW 602,500.
- Public-branch reference entry fee reserve: KRW 2,383; conservative exit fee reserve: KRW 2,383.
- Pair max-loss reserve: 602,500 + 2,383 + 2,383 = KRW 607,266. It is within the S6 validation cap KRW 622,500.
- The dynamic engine's funding field uses the full premium-plus-fee funding floor as a conservative cash proxy. It is not a broker margin quote.

### S9 derivation and profile reconciliation

- Preserved S9 derived scenario entry asks: PUT 5.0 + CALL 5.4 points; profile multiplier is 100,000 synthetic currency units per index point.
- Gross pair premium: (5.0 + 5.4) * 100,000 = KRW 1,040,000.
- The S9 risk profile contains a separate synthetic zero-fee assumption. The independent S9 fee-reconciliation fixture injects KRW 125 per execution fill. For this sensitivity only, two entry fills reserve KRW 250 and two exit fills reserve KRW 250.
- Pair max-loss/funding reserve sensitivity: KRW 1,040,000 + 250 + 250 = KRW 1,040,500. It is within the S9 synthetic validation cap KRW 5,000,000.
- The zero-fee risk profile is not edited or overwritten. The KRW 125/fill fixture is not an official KIS fee or user account fee tier.
- The full premium-plus-fee amount is used as a conservative funding proxy in the engine's margin-capacity field. It is not actual broker initial/maintenance margin.

## Dynamic-risk results under the inherited synthetic policy

Illustrative policy reused from No.2000: equity KRW 10,000,000; daily loss cap KRW 200,000; base risk fraction 2%; strategy allocation 50%; available cash and margin KRW 2,000,000; max margin utilization 50%; max pair units 1. This is not a user-approved account policy.

| Scenario | S6 | S9 |
|---|---|---|
| Strategy risk budget | KRW 100,000 | KRW 100,000 |
| Pair max-loss reserve | KRW 607,266 | KRW 1,040,500 |
| Baseline capacity | 0 pairs | 0 pairs |
| Baseline verdict | `VALIDATION_ONLY_NO_CAPACITY` | `VALIDATION_ONLY_NO_CAPACITY` |
| Main limiting reasons | `RISK_BUDGET_CAPACITY` | `RISK_BUDGET_CAPACITY`, `MARGIN_CAPACITY` |

The S9 funding proxy KRW 1,040,500 is above the illustrative 50% utilization of KRW 2,000,000 available margin (KRW 1,000,000). This is a synthetic capacity sensitivity only, not a claim about broker margin. Both strategies' pair loss reserves exceed the illustrative KRW 100,000 strategy risk budget.

Additional checks:

- S9 while S6 remains open: `VALIDATION_ONLY_SEQUENTIAL_GUARD`, 0 pairs.
- S9 after S6 is flat with KRW 20,000 synthetic realized-loss sensitivity: `VALIDATION_ONLY_NO_CAPACITY`, 0 pairs.
- Missing approved account policy: `VALIDATION_ONLY_POLICY_UNSET`, 0 pairs for both strategies.
- Twofold volatility: 0 pairs for both strategies.
- Arithmetic base daily risk-budget break-even at 50% strategy allocation: S6 KRW 1,214,532; S9 KRW 2,081,000. These are mathematical sensitivities only, not recommended or approved account risk settings.

## Test-first correction and verification

- Initial calibration tests exposed a validation-runner source defect: a decimal funding-floor string such as `607266.00` was parsed with `int()` directly. Five tests failed on the same defect.
- Fixed the runner source to parse the funding floor through `Decimal` and to serialize Decimal values in canonical provenance JSON. The production dynamic-risk engine was not defective and was not changed.
- Final focused regression: **97 passed / 0 failed** across dynamic-risk engine, S6/S9 scenario calibration, S6 fee model/reserve/execution, S6 risk gate/close bridge, S9 fee-inclusive runtime, partial reject, multiplier and durable-state tests.
- Ruff check, compileall and `git diff --check`: PASS.

## Provenance and limitations

- Evidence JSON records SHA-256 for nine preserved inputs plus the calibration runner and test file. The JSON has a separate SHA-256 sidecar.
- S6 values depend on a synthetic option premium and public-branch fee schedule reference, not the user's negotiated fee tier.
- S9 option prices and multiplier are synthetic; its fee is a separate synthetic plumbing fixture. Official contract identity and tradability remain unverified.
- Funding proxies are not broker margin. Actual slippage, margin, account fee tier, tax treatment and provider ACK/reconciliation remain unresolved.
- Stage 1-C approved account risk values remain null/fail-closed. S9 spec v0.3 remains `DRAFT / USER REVIEW REQUIRED / NOT APPROVED FOR RUNTIME`.
- No production Runtime integration, KIS API, REAL_VTS, real account or order/provider API was invoked. No collector, new collection, `.env`, token cache, scheduler or operating settings were changed.
- Final readiness remains `NOT_READY_FOR_LIVE`.

## Artifacts

- Runner: `verification/run_a10_s6_s9_strategy_risk_profile_calibration_20261204.py`
- Tests: `tests/environments/high_speed/test_a10_s6_s9_strategy_risk_profile_calibration.py`
- Evidence: `reports/synth/A10_S6_S9_STRATEGY_RISK_PROFILE_CALIBRATION_20261204.json`
- SHA-256 sidecar: `reports/synth/A10_S6_S9_STRATEGY_RISK_PROFILE_CALIBRATION_20261204.json.sha256`
