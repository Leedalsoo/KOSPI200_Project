SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A13 ? S1~S9 Synthetic Validation Matrix (2026-12-06)

## ?? ??

- ??? A13 ??? S1~S9? ?? ??? validation-only ????.
- ??: S6 ? S9 ? S1 ? S3 ? S7 ? S8 ? S2 ? S5 ? S4.
- No.1534 ??? ?????: ?? ?? 99/99 SHA-256 ??, ?? 0, ??? 0. Root Raw/Canonical/accepted source? ???? ???.
- ??? ?? ??? ??? ????. ??? ??? ???, ?? ?? ??, ?? ??? ??? ??.
- T8 ?? ?? ??? ??? ?? ??: 22 passed / 0 failed / 0 skipped. S6 first, S9 default held; S1~S5/S7/S8? ?? allocator? ???? ?? held. S9 opt-in? manifest-bound synthetic adapter?? ????.
- operational_config_mutated=false. ?? ???? null/fail-closed, ?? ?? 0. S4 DISABLED ??.

## ??? ?? ??

| ?? | ?? ??? ?? ? | passed | failed | skipped |
|---|---:|---:|---:|---:|
| S1 | 11 | 81 | 0 | 0 |
| S2 | 34 | 437 | 0 | 0 |
| S3 | 7 | 57 | 0 | 0 |
| S4 | 19 | 193 | 0 | 0 |
| S5 | 5 | 32 | 0 | 0 |
| S6 | 25 | 225 | 0 | 0 |
| S7 | 13 | 99 | 0 | 0 |
| S8 | 10 | 93 | 0 | 0 |
| S9 | 16 | 141 | 0 | 0 |
| T8 ?? ?? | 1 | 22 | 0 | 0 |

? ?? ?? 1,380 (?? ? ?? ?? ??? ?? ??; ?? ??? ?? ???? ??).

## ?? ?

| ?? | ?? ??? | ??? ??(D??/??) | T1~T8 ?? | ?? | ???/?? | ??? ?? ?? |
|---|---|---:|---|---|---|---|
| S1 | ?? | 2 | 8/8 ?? | PLUMBING_ONLY | hedge trigger, cost/risk, expiry/identity, partial/restart | hedge trigger???? |
| S2 | ?? | 2 | 8/8 ?? | PSB_UNVERIFIED | U17 official IV/volatility/tradability, account risk | U17 ??????? |
| S3 | ?? | 2 | 8/8 ?? | PLUMBING_ONLY | approved tradable spread legs, cost/borrow/margin, full Virtual multi-asset path | spread identity?cost policy |
| S4 | ?? | 2 | 8/8 ?? | PSB_UNVERIFIED | full option-lot lifecycle, durable restore, official Greeks/costs | DISABLED ??? ?? ?? |
| S5 | ?? | 10 (D2-D8=7) | 8/8 ?? | PLUMBING_ONLY | D2-D8 unset, no cost profile, restart/risk | D2-D8 ??? ?? |
| S6 | ?? | 2 | 8/8 ?? | VALIDATION_ONLY_PASS(scope=S6-synthetic-validation-matrix) | official identity, account fee/tax/margin/slippage and account risk | ?? ?? ????? ?? |
| S7 | ?? | 2 | 8/8 ?? | PLUMBING_ONLY | authoritative weekly expiry/identity, durable recovery, fees | weekly identity/expiry/cost |
| S8 | ?? | 2 | 8/8 ?? | PLUMBING_ONLY | authoritative monthly expiry/identity, durable recovery, fees | monthly identity/expiry/cost |
| S9 | ?? (validation-only spec) | 2 | 8/8 ?? | VALIDATION_ONLY_PASS(scope=S9-synthetic-validation-matrix) | official close/open, KIS identity/tradability, fees/margin, durable retry timer | official data/costs/account policy |

8/8 ??? T1~T8 ? ?? ??? ?? ??? ????? ???, 8? ?? PASS?? ?? ???. ? ??? ?? T1~T8 ??? ?? manifest JSON? ????.

## T1~T8 ?? ??

| ?? | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|---|---|---|---|---|---|---|---|---|
| S1 | PSB_UNVERIFIED | VALIDATION_ONLY_PASS(scope=R2-manifest) | VALIDATION_ONLY_PASS(scope=historical-3-leg-synthetic-e2e) | PLUMBING_ONLY | PSB_UNVERIFIED | PSB_UNVERIFIED | BLOCKED_ACCOUNT_RISK_NULL | VALIDATION_ONLY_PASS(scope=not-selected-held) |
| S2 | VALIDATION_ONLY_PASS(scope=v0.5-spec-crosswalk) | VALIDATION_ONLY_PASS(scope=SYNTHETIC_CONTRACT) | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=U17-IV-event-time-logic-only) | VALIDATION_ONLY_PASS(scope=U16-repair-and-partial) | VALIDATION_ONLY_PASS(scope=U19-synthetic-restart) | BLOCKED_ACCOUNT_RISK_NULL | VALIDATION_ONLY_PASS(scope=not-selected-held) |
| S3 | PSB_UNVERIFIED | VALIDATION_ONLY_PASS(scope=SYNTHETIC:DERIVED_SCENARIO-profile) | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=z-score-entry-exit-stop-boundaries) | VALIDATION_ONLY_PASS(scope=asymmetric-partial-fill) | VALIDATION_ONLY_PASS(scope=restart-observation-only) | BLOCKED_NO_COST_PROFILE | VALIDATION_ONLY_PASS(scope=not-selected-held) |
| S4 | PSB_UNVERIFIED | VALIDATION_ONLY_PASS(scope=SYNTHETIC:DERIVED_SCENARIO-profile) | BLOCKED_DISABLED | PLUMBING_ONLY | PSB_UNVERIFIED | PSB_UNVERIFIED | BLOCKED_ACCOUNT_RISK_NULL | VALIDATION_ONLY_PASS(scope=DISABLED-not-selected) |
| S5 | PSB_UNVERIFIED | VALIDATION_ONLY_PASS(scope=SYNTHETIC-daily-boundary) | BLOCKED_NO_COST_PROFILE | PLUMBING_ONLY | PLUMBING_ONLY | PSB_UNVERIFIED | BLOCKED_ACCOUNT_RISK_NULL | VALIDATION_ONLY_PASS(scope=not-selected-held) |
| S6 | VALIDATION_ONLY_PASS(scope=A12-S6-defaults) | VALIDATION_ONLY_PASS(scope=manifest-and-source-hashes) | VALIDATION_ONLY_PASS(scope=synthetic-pair-entry-close-flat) | VALIDATION_ONLY_PASS(scope=1.3x-and-trailing-boundaries) | VALIDATION_ONLY_PASS(scope=partial-reject-timeout) | VALIDATION_ONLY_PASS(scope=synthetic-restart-flatness) | VALIDATION_ONLY_PASS(scope=reserve-607266-and-null-account-risk) | VALIDATION_ONLY_PASS(scope=S6-first-S9-held-default) |
| S7 | PSB_UNVERIFIED | VALIDATION_ONLY_PASS(scope=weekly-synthetic-manifest) | VALIDATION_ONLY_PASS(scope=weekly-pair-virtual-lifecycle) | VALIDATION_ONLY_PASS(scope=80pct-trailing-and-expiry) | PLUMBING_ONLY | PSB_UNVERIFIED | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=not-selected-held) |
| S8 | PSB_UNVERIFIED | VALIDATION_ONLY_PASS(scope=monthly-normal-highvol-manifests) | VALIDATION_ONLY_PASS(scope=multi-contract-partial-fill-virtual-e2e) | VALIDATION_ONLY_PASS(scope=85pct-trailing-and-DTE-boundary) | VALIDATION_ONLY_PASS(scope=multi-fill-partial-and-close) | PSB_UNVERIFIED | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=not-selected-held) |
| S9 | VALIDATION_ONLY_PASS(scope=v0.3-validation-spec) | VALIDATION_ONLY_PASS(scope=manifest-bound-synthetic-contract) | VALIDATION_ONLY_PASS(scope=ATM-PUT-CALL-overnight-close) | VALIDATION_ONLY_PASS(scope=exact-1.00pct-boundary) | VALIDATION_ONLY_PASS(scope=5min-timeout-cancel-5min-wait-residual-retry) | PLUMBING_ONLY | VALIDATION_ONLY_PASS(scope=reserve-1040500-and-null-account-risk) | VALIDATION_ONLY_PASS(scope=default-held-explicit-synthetic-opt-in) |

## Assumptions and sensitivity

- Assumptions are centralized in config/validation_only/a13_assumptions_20261206.yaml.
- Standard option multiplier 250,000? and Mini option multiplier 50,000? remain the public-rule crosswalk values. S9 100,000? is a synthetic fixture only.
- S2 reuses the existing Track2 synthetic cost profile (1,000?/leg, 0.05 tick, one tick slippage). S6 reuses its existing validation-only fee reserve profile. S9 uses its existing zero-fee synthetic profile plus the separate 125? fee-ledger regression fixture.
- S3/S5 cost profile is missing; net-PnL T3 is BLOCKED_NO_COST_PROFILE. Other missing fees remain null rather than invented.
- S5 D1=A only; D2-D8 are null, ASSUMED_SYNTHETIC, and require user decision.
- Sensitivity: one-step changes can change the corresponding strategy trigger/exit branch; see one-line per-strategy record in a13_assumptions_20261206.yaml. No further sensitivity expansion performed.

## Defect / code-change record

- No new strategy source-code defect was reproduced in these focused runs.
- No source/test code file was modified. No common X1/X2/U16/U19/admission/risk-state hardening was reopened.
- No new data collection, KIS/REAL_VTS/Live API, account API, real order, scheduler, .env, credential, or token action occurred.
- S4 remains DISABLED; S9 default s9_validation_enabled=False; S1/S2/S3/S5/S7/S8 remain outside current operating candidate scope.

## ?? ??

> ? ??? ?? ??????? ?? ?? ????, ?? ?? ??? ?? ????????? ??? ??? ?????. ??? ?? ??: NOT_READY_FOR_LIVE.

??: ??, ??? ?? ??. ?? ?? ?????? ??? ???.


## Final repository validation (2026-12-06)

- Full repository suite: **2,107 passed / 0 failed / 0 skipped** (244.90s; exit 0).
- py -3.14 -m compileall -q core application: PASS (exit 0).
- git diff --check: PASS (exit 0; only existing line-ending warnings on AGENTS.md, README.md and CURRENT_BASELINE_V2.md).
- No active pytest process; temporary No.1534 registry inputs cleaned; S9 journal cleanup targets 0.
- Root checkout remains at d21f6ab3450b58f03627feee05455cef1afd1cf6 with its pre-existing 211 status entries unchanged.
