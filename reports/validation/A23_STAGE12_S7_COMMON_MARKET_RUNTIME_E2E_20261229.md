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

The manifest defines 22 expiry groups and the risk audit covers all 22. The fill ledger contains 20 completed PositionGroups. A diagnostic rerun classified the two non-completed groups:

- Expiry `20261112`: PUT entry rejected with `S7_VALIDATION_GROUP_PREMIUM_LIMIT_EXCEEDED` (`BLOCKED_VALIDATION_GROUP_PREMIUM_LIMIT`).
- Expiry `20261210`: PUT entry rejected with the same validation-only group premium limit; the CALL leg was not submitted.

Both were natural-signal attempts that reached risk admission. They are deliberate fail-closed risk-policy blocks, not missing market data or missing natural signals. The configured group premium ceiling remains 1,312,500 KRW; no risk cap or S7 threshold was relaxed. Thus 22/22 groups were evaluated, 20 completed, and 2 were rejected by the existing policy. Final residual lots and pending legs remain zero.

The detailed per-expiry result is stored in `reports/validation/A23_STAGE12_S7_COMMON_MARKET_RUNTIME_DIAGNOSTIC_20261229.json` (diagnostic E2E: 1 passed in 299.03s).

The account PnL above is the Runtime's realized synthetic result. The diagnostic rerun confirmed the sum of fee-ledger amounts was 0 KRW, so this number must not be called fee-inclusive net PnL or profitability evidence. The generator's risk profile carries synthetic fee-reserve assumptions; that does not itself prove fee debits in the account ledger.

## Regression and static checks

- Focused suite: 26 passed in 3.23s (S7 sidecar schedule, synthetic calendar loader, existing S7 natural Runtime, and portfolio timeline tests).
- Initial common-market S7 Runtime E2E: 1 passed in 298.26s. Diagnostic rerun with per-expiry risk and execution reports: 1 passed in 299.03s.
- Changed-file Ruff F63/F7/F82: PASS.
- Changed-file compileall: PASS.
- `git diff --check`: PASS.
- Full repository pytest was not run.

## Code changes

- Added `environments/high_speed/a23_s7_weekly_sidecar_generator.py` to derive weekly quote sidecar data from the shared base without changing the underlying path.
- Added `tests/environments/high_speed/test_a23_s7_weekly_sidecar_generator.py` for the established Monday/Thursday per-series entry mapping and fail-closed missing 10:00 reference.
- Fixed `load_validation_only_trading_calendar()` to deduplicate the aggregate `strategy7_entry_dates` list when multiple expiry mappings share a date, while retaining the per-expiry map. Added regression coverage in `tests/environments/high_speed/test_validation_only_trading_calendar.py`.

## Remaining work

1. Preserve the two classified group-premium risk blocks in the Control Tower/read model; do not loosen the S7 validation-only premium ceiling. A separate strategy-policy review is required before changing that ceiling.
2. Add explicit non-zero synthetic fee debit/reconciliation to the common S7 run before treating PnL as net.
3. Integrate S7 sidecar into the nine-strategy common Runtime only after the other strategy-specific input and lifecycle contracts are composed.
4. Continue Control Tower in parallel; show only observed run data and mark unrun portfolio values `NOT RUN`/`UNAVAILABLE`.
5. Run the 10 capital/duration combinations only after all nine strategies are genuinely integrated into the same account/timeline. Do not infer minimum capital or strategy ranking from this S7-only run.

Overall: `S7_COMMON_MARKET_RUNTIME_PASS_WITH_2_POLICY_BLOCKED_GROUPS / SYNTHETIC / NOT_READY_FOR_LIVE`.
## Control Tower portfolio status read model

- Added a read-only `GET /api/portfolio/validation-status` endpoint backed by `reports/validation/A23_PORTFOLIO_VALIDATION_STATUS.json`.
- Added the S1-S9 shared-portfolio status summary, S7 standalone evidence, readiness constraints, and the 10-row capital/duration matrix to the Option Program UI.
- Live local checks: `/` HTTP 200; `/api/portfolio/validation-status` HTTP 200; 0/10 capital runs completed; all ten remain `NOT RUN`. The UI does not provide a run action because the all-nine shared Runtime is not ready.
- Focused Control Tower API/UI + S7 weekly identity/freshness + natural Runtime regression batch: 25 passed in 4.62s. Python compileall, Node `--check`, and `git diff --check` passed. Live local root and API returned HTTP 200. Browser screenshot/visual verification remains NOT VERIFIED; the browser automation connector was unavailable.
## S7 weekly contract identity guard

- `VirtualMultiLegExecutionBridge.identity_for_leg` now resolves exactly one Standard `MONDAY_WEEKLY` or `THURSDAY_WEEKLY` identity for S7 by expiry, option type and strike. A same-strike monthly identity is not an interchangeable contract; zero or ambiguous weekly matches fail closed.
- `S7ValidationOnlyRuntimeAdapter.freshness_verdict` now requires the quote keyed by the resolved `instrument_id` in `option_quotes_by_instrument_id` and validates synthetic source, instrument id, option type, strike, expiry, multiplier and exact replay timestamp. It no longer falls back to an ambiguous tuple-keyed strike quote.
- Regression coverage includes monthly-vs-weekly identity selection, missing/ambiguous weekly identity, exact weekly quote freshness and fail-closed behavior when only a same-strike monthly quote exists.
- The legacy 9-day S7 natural-runtime fixture still passes: 4 completed groups / 16 fills / 0 residual lots / 0 pending legs; peak observed margin 1,210,000 KRW; minimum available cash 248,460,000 KRW; realized PnL -872,500 KRW. This remains separate from the 3-month common-market S7 run above.