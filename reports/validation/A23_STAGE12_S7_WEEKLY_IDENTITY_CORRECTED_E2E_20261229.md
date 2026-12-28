# A23 Stage 12 — S7 weekly identity-corrected common-market E2E

Date: 2026-12-29
Status: `PASS_WITH_FEE_LEDGER_GAP / SYNTHETIC / NOT_READY_FOR_LIVE`
Run ID: `A23-S7-COMMON-MARKET-WEEKLY-IDENTITY-FIX`
Scenario: `A23_S7_WEEKLY_COMMON_MARKET_SEED20261026`

## Correction to the earlier S7 common-market run

The earlier 80-fill / 20-PositionGroup result is superseded and must not be treated as S7 weekly execution evidence. `VirtualMultiLegExecutionBridge.identity_for_leg()` previously selected the first synthetic Option Master identity matching expiry, option type and strike. When a monthly and weekly contract shared those fields, the monthly identity could be selected for a S7 weekly plan. The risk gate then saw the monthly quote and two groups were incorrectly blocked by the validation group premium ceiling.

The corrected implementation, committed in `adcdbb0544ac22a4656ae103e42970d9cd86247b`, now:

- Resolves S7 option legs only against exactly one `STANDARD` identity whose `product_series` is `MONDAY_WEEKLY` or `THURSDAY_WEEKLY`, matching expiry, option type and strike. Missing or ambiguous weekly identity fails closed.
- Preserves the Option Master identity source, while synthetic quote lookup uses the exact synthetic instrument ID.
- Makes `S7ValidationOnlyRuntimeAdapter.freshness_verdict()` read `option_quotes_by_instrument_id` and validate source, instrument ID, option type, strike, expiry, multiplier and exact replay timestamp. It no longer accepts a same-strike monthly quote as evidence for a weekly identity.
- Adds regression tests for monthly/weekly same-strike identity selection, missing/ambiguous weekly identity, exact identity quote freshness, and fail-closed behavior when only a monthly quote exists.

## Targeted diagnostic for the two previously blocked groups

Only the two mapped weekly entry dates were published (168 batches / 2,664 events). Both now resolve the weekly sidecar identity and pass both PUT/CALL risk checks:

| Expiry | Entry date | PUT ask | CALL ask | Group premium | Risk audits |
|---|---|---:|---:|---:|---:|
| 2026-11-12 | 2026-11-05 | 0.57 | 0.87 | 360,000 KRW | 2 ALLOW |
| 2026-12-10 | 2026-12-03 | 0.80 | 0.91 | 427,500 KRW | 2 ALLOW |

All four captured quotes were from the expected `SYNTHETIC_CONTRACT:A23_S7_WEEKLY:...` identities and the exact replay timestamp. The targeted diagnostic intentionally stopped after entry, so its 4 open lots are expected for that entry-only probe; it is not the full lifecycle result.

## Corrected 3-month Standard Virtual Runtime result

| Metric | Observed |
|---|---:|
| Common timeline batches | 5,193 |
| Base + sidecar events | 74,918 |
| Configured weekly expiry groups | 22 / 22 covered |
| PositionGroup IDs in fee ledger | 22 |
| Fill ledger rows | 88 |
| Risk audit records | 44; all 44 `ALLOW` |
| Fill quantity | all 1 contract |
| Final open lots | 0 |
| Final pending legs | 0 |
| Account realized PnL | +1,884,999.99999999994 KRW (approximately +1,885,000 KRW) |
| Fee ledger amount sum | 0 KRW |
| Validation group premium ceiling | 1,312,500 KRW |
| Runtime duration | 299.50s |

All 22 manifest expiry mappings had exactly one audited and filled PositionGroup. Both previously blocked expiries are now included. The prior 20-group result is invalidated; the 22-group result above is the current S7 synthetic Runtime evidence.

Fee ledger amount sum is zero. Risk audit fee reserves are not equivalent to fee debits. Therefore the realized PnL above is not fee-inclusive net PnL and must not be used as profitability or strategy-ranking evidence until a non-zero fee calculator/debit path is connected and reconciled.

## Dataset and reproducibility

- Base dataset: `data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026` — 53,550 rows / 5,193 timestamp batches / 62 market-event trading dates, 2026-10-08 through 2027-01-07. Forward dates in the base manifest are calendar buffers, not market-event coverage.
- S7 sidecar: `data/derived_scenario/a23_s7_weekly_sidecar_3m_trend_up_seed20261026` — 21,368 rows / 44 synthetic identities / 22 expiry groups (12 Monday-series, 10 Thursday-series) / 5,193 shared timestamp anchors.
- Sidecar data SHA-256: `efd39058feb9024229c00179c9a602421f345b1050dd29191dc334fd375cd0ab`.
- Sidecar manifest SHA-256: `3ace10348347c90dc0d5b8ef22451b95c0b21ca0a75db68737ab0bdf54fa829d`.
- Pricing assumptions remain synthetic Black-Scholes, IV 7%, zero rate/dividend, ACT/365, multiplier 250,000, 0.05-point floor and 2% spread. No KRX/KIS authoritative weekly quotes or expiries are implied.
- S7 policy remains unchanged: threshold 1.30x, 15:00 entry cutoff, 15:10 expiry close, one-lot orders, maximum two concurrent expiry groups.
- P5 source `runtime_use=PROHIBITED` was not consumed directly. Derived sidecar remains validation-only, non-runtime-eligible for production, and non-authoritative for contract identity/expiry.

## Tests and checks

- Focused regression suite: 51 passed in 5.92s.
- Corrected 3-month Standard Virtual Runtime E2E: 1 passed in 299.50s.
- Ruff F63/F7/F82: PASS.
- compileall: PASS.
- `git diff --check`: PASS.
- Full repository pytest: NOT RUN.
- Code and regression tests are in Project200 commit `adcdbb0544ac22a4656ae103e42970d9cd86247b`; local HEAD and `origin/Project200` were equal at verification.

## Portfolio boundary and remaining work

This is S7-only validation, not the S1-S9 shared portfolio run. S1 remains signal-only/execution-disabled (No.1920); S2 U18 Runtime exit remains NOT_CERTIFIED (No.1538). The minimum-capital question and 2/3-month × five-capital (250M/200M/150M/100M/50M KRW) sweep remain NOT RUN. Control Tower portfolio status UI work is present in the latest Project200 commit, but browser-level visual verification and all-nine observed runtime metrics are not established by this S7 run.

The latest Stage 12 Notion design still documents the 70% margin ceiling as a separate validation-only policy and operational global cap 50%. A concurrent uncommitted worktree change proposes requiring a 50% validation engine for all-nine portfolio mode; that pending change is not adjudicated by this S7 run and must be reconciled with the latest Notion SSOT before it is committed or treated as accepted policy.

Overall: `S7_WEEKLY_IDENTITY_AND_FULL_LIFECYCLE_PASS / FEE_NET_UNVERIFIED / SYNTHETIC / NOT_READY_FOR_LIVE`.