SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S4 / S5 Stage 2-4 User-Policy Validation (2026-12-07)

## Authority and scope

- Controlling decision: Notion No.2015 (2026-12-07), superseding earlier A14 statements that S4 remained disabled and S5 D2-D8 awaited a decision.
- S4 is enabled only for `ISOLATED_SYNTHETIC_VALIDATION`. An isolated `Track4GammaScalping(enabled=True)` instance is allowed, while `capital_gate_min=None` and `risk_limits_available=False` preserve the fail-closed account gate. No shared/default runtime or order route is enabled.
- S5 D2-D8 are user-approved for synthetic validation only. The validation runner now loads `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json` directly rather than the superseded temporary assumptions.
- No REAL_PRESERVED performance metrics were mixed with SYNTHETIC evidence. No Zone C activity occurred.

## Applied S5 policy

| Rule | Validation baseline |
|---|---|
| D2 | Absolute official open vs previous official close gap >= 1.0pt, inclusive; unverified anchor blocks |
| D3 | Adverse reversal >= 0.5pt for 2 consecutive observations before 1.0pt advance; hedge one opposite option; missing/stale blocks |
| D4 | Option premium stop -25%, target +50%, trailing activates at +30% profit and exits at 20% retracement from peak |
| D5 | Two unique whipsaws/day; deduplicate event IDs; no same-gap-episode re-entry; stop new entries for rest of session |
| D6 | 30-minute observation windows; close all at official KRX KST session end; no overnight |
| D7 | Quote age <=2s; spread/mid <=10%; top depth >= order quantity; BUY ask / SELL bid; no midpoint fill |
| D8 | Reconcile order/fill/position after restart; no blind retry or new entry before reconciliation |

## Stage 2-4 synthetic validation

- S5 D2-D8 runner: 9 D2 gap cases, 4 D3 hedge cases, 108 D4/cost sensitivity cases, 3 D5 idempotency events, 7 D6 session-boundary cases, 5 D7 quote cases, and 1 D8 restart-reconciliation case.
- Policy-bound S5 JSON: `reports/synth/A14_S5_D2_D8_POLICY_BASELINE_20261207.json` (separate from the historical temporary-assumption artifact).
- S5 outcome: `VALIDATION_ONLY_PASS(scope=S5-D2-D8-user-approved-synthetic-policy-boundary-and-cost-harness)`. Cost matrix contained 54 positive and 53 negative net-PnL cases; this is sensitivity evidence only, not a profitability conclusion.
- S4 isolated focused tests: 128 passed / 0 failed / 0 skipped. Existing S4 manifest regression: 193 passed (prior run); existing isolated Greeks/hedge PnL sensitivity and decomposition are synthetic fixture calculations.
- Full repository regression first exposed one stale assertion expecting the superseded `TEMPORARY_EXPERIMENTAL_ONLY_NOT_USER_DECISIONS` label. The evidence label was correctly updated to `USER_APPROVED_SYNTHETIC_VALIDATION_ONLY`; the targeted test then passed 9/9.
- Final full pytest: **2,134 passed / 0 failed / 0 errors / 0 skipped** (240.66s).
- `py -3.14 -m compileall -q core application verification`: PASS. `git diff --check`: PASS.

## Code changes

- `verification/run_a14_s5_d2_d8_assumed_boundary_20261207.py`: read the authoritative policy JSON; use premium percentage D4 limits and D7 spread-to-mid percentage / ask-bid / no-midpoint policy; label results as user-approved synthetic validation.
- `tests/validation_only/test_a14_s4_s5_quant_policy_baseline.py`: verify runner-policy alignment and isolated S4 activation with account gates closed.
- `tests/validation_only/test_a14_s5_d2_d8_assumed_boundaries.py`: update stale status assertion to the latest user decision.
- No production strategy/runtime or operational configuration was enabled or modified. No actual account capital/risk values were populated.

## Limits and verdict

- S4's isolated strategy object is enabled, but account capital/margin gates remain null/closed; this does not authorize entries or shared portfolio composition. Natural-signal live-data replay, owned option lots, authoritative Greeks units, hedge fills/depth and broker execution identity remain unproven.
- S5 is validated at the synthetic policy-boundary/cost harness level. It is not a REAL_PRESERVED natural-signal performance result or production strategy approval.
- S2 U17 remains `BLOCKED_U17`. Actual broker fills, continuous depth, account-specific fees and margin remain unverified.
- Account capital/risk remain null/fail-closed; `new_pairs_allowed=0`; `operational_config_mutated=false`.
- No KIS/KRX API calls, new collection, credentials/tokens/.env, REAL_VTS, live account, order, scheduler or operational setting was used.

Final status: `VALIDATION_ONLY_PASS(scope=S4-isolated-calculation-and-S5-policy-boundary-harness)`; overall `NOT_READY_FOR_LIVE`.


## Stage 4 shared synthetic portfolio follow-up

- Sequential S1-S9 synthetic ledger rerun using the new S5 policy-bound output as its provenance anchor. S4 is intentionally excluded from shared/default runtime while remaining enabled in its isolated synthetic harness.
- Result: `VALIDATION_ONLY_PASS(scope=S1-S9-sequential-synthetic-shared-portfolio-ledger; S4-isolated-only; S5-user-policy-synthetic)`.
- 8 active shared strategies; peak reserve 3,997,766 / 5,000,000 KRW; gross 330,000; costs 15,750; net 314,250; max drawdown 303,000; 42 unique execution IDs; 0 open positions.
- This is a deterministic `SYNTHETIC_ACCOUNT` shared-ledger scenario, not actual strategy PnL or real fill proof.
