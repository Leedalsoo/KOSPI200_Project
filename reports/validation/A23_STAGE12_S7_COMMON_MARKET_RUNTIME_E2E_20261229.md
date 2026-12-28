# A23 Stage 12 — S7 Common-Market Weekly Sidecar Runtime E2E

Date: 2026-12-29
Scope: `SYNTHETIC_VALIDATION_ONLY`; one S7 strategy in the Standard Virtual Runtime. This is not the S1–S9 shared portfolio run.

## Input and derivation

- Base: `data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026`.
- Base market events: 53,550 rows / 5,193 timestamp batches. Market-event horizon is 2026-10-08 through 2027-01-07; the base manifest also carries synthetic calendar buffer dates beyond the final event date.
- Sidecar: `data/derived_scenario/a23_s7_weekly_sidecar_3m_trend_up_seed20261026`.
- Sidecar: 21,368 rows / 44 synthetic contract identities / 22 weekly expiry groups (12 Monday-series, 10 Thursday-series) / same 5,193 timestamp anchors.
- Both weekly expiry series use their own entry dates, matching the existing S7 manifest contract: Monday series enters on its mapped Monday; Thursday series enters on its mapped Thursday. Both expiry/entry mappings are validation-only and non-authoritative.
- Spot and timestamp path are inherited from the common base. Weekly PUT/CALL quotes use an explicit assumed Black-Scholes model: IV 7%, zero rate, zero dividend, ACT/365, multiplier 250,000, 0.05-point floor, 2% spread assumption. These are synthetic assumptions, not market-calibrated prices or KRX/KIS expiry facts.
- Existing S7 threshold 1.30x, entry cutoff 15:00, expiry close 15:10, one-lot order limit, and maximum two concurrent expiry groups were not changed.
- Base source `runtime_use=PROHIBITED` was not directly consumed or modified. Sidecar manifest keeps `validation_only=true`, `runtime_eligible=false`, `production_runtime_eligible=false`, `expiry_is_authoritative=false`.

## Standard Virtual Runtime replay

A dedicated integration replay used the common timeline publisher and the merged synthetic Option Master:

| Metric | Observed |
|---|---:|
| Common timeline batches | 5,193 |
| Base + sidecar events | 74,918 |
| Fill ledger rows | 80 |
| Completed PositionGroups represented in fill ledger | 20 |
| Risk audit records | 42 |
| Final open lots | 0 |
| Final pending legs | 0 |
| Account realized PnL | +2,139,999.99999999993 KRW (approximately +2,140,000 KRW) |
| Runtime adapter max group gross premium metric | 1,312,500 KRW |

The manifest defines 22 expiry groups, while the observed fill ledger contains 20 completed PositionGroups. Therefore this run does **not** establish full activation/completion of all 22 expiry groups. The two unrepresented groups remain a coverage gap; no missing signal was injected and no S7 threshold was relaxed.

The account PnL above is the Runtime's realized synthetic result. Fee-ledger rows in this run were not reconciled to a non-zero fee debit, so this number must not be called fee-inclusive net PnL or profitability evidence. The generator's risk profile carries synthetic fee-reserve assumptions; that does not itself prove fee debits in the account ledger.

## Regression and static checks

- Focused suite: 26 passed in 3.01s (S7 sidecar schedule, synthetic calendar loader, existing S7 natural Runtime, and portfolio timeline tests).
- Full common-market S7 Runtime E2E: 1 passed in 298.26s.
- Changed-file Ruff F63/F7/F82: PASS.
- Changed-file compileall: PASS.
- `git diff --check`: PASS.
- Full repository pytest was not run.

## Code changes

- Added `environments/high_speed/a23_s7_weekly_sidecar_generator.py` to derive weekly quote sidecar data from the shared base without changing the underlying path.
- Added `tests/environments/high_speed/test_a23_s7_weekly_sidecar_generator.py` for the established Monday/Thursday per-series entry mapping and fail-closed missing 10:00 reference.
- Fixed `load_validation_only_trading_calendar()` to deduplicate the aggregate `strategy7_entry_dates` list when multiple expiry mappings share a date, while retaining the per-expiry map. Added regression coverage in `tests/environments/high_speed/test_validation_only_trading_calendar.py`.

## Remaining work

1. Trace the two weekly expiry groups without completed PositionGroups; distinguish no natural signal, cutoff, risk denial, and close-only/no-fill cases using a durable per-expiry diagnostic.
2. Add explicit non-zero synthetic fee debit/reconciliation to the common S7 run before treating PnL as net.
3. Integrate S7 sidecar into the nine-strategy common Runtime only after the other strategy-specific input and lifecycle contracts are composed.
4. Continue Control Tower in parallel; show only observed run data and mark unrun portfolio values `NOT RUN`/`UNAVAILABLE`.
5. Run the 10 capital/duration combinations only after all nine strategies are genuinely integrated into the same account/timeline. Do not infer minimum capital or strategy ranking from this S7-only run.

Overall: `S7_COMMON_MARKET_RUNTIME_PASS_WITH_2_EXPIRY_GROUP_COVERAGE_GAPS / SYNTHETIC / NOT_READY_FOR_LIVE`.