# A23 Stage 12 — S6 Common-Market Standard Virtual Runtime E2E

Date: 2026-12-29
Verdict: `S6_COMMON_MARKET_STANDARD_RUNTIME_PASS_WITH_ONE_FAIL_CLOSED_GROUP`
Scope: `SYNTHETIC_VALIDATION_ONLY`; standalone S6 Standard Virtual Runtime, not an S1-S9 portfolio run.

## Input and sidecar

- Shared base: 53,550 rows / 5,193 timestamp batches / 62 market-event trading days (2026-10-08 through 2027-01-07).
- S6 sidecar: 51,930 rows / 5,193 timestamps / 62 days / 620 synthetic identities / 10 quote rows per timestamp / 26 synthetic expiry groups.
- The underlying spot/time path is preserved from the shared base. The sidecar uses assumed-synthetic Black-Scholes quotes (IV 7%, zero rates/dividends, ACT/365, multiplier 250,000, 2% spread, 0.05 quote floor); these are not market-calibrated prices or authoritative expiry/identity facts.
- Existing S6 policy is unchanged: validation premium/max-loss cap 622,500 KRW, one concurrent group, one contract per order, first rank 5 and per-order timeout split. The maximum generated rank-5 daily entry premium is 627,500 KRW; 2026-12-28 is the only declared premium-budget breach day.

## Standard Virtual Runtime result

| Metric | Result |
|---|---:|
| Timeline batches | 5,193 |
| Base + S6 sidecar events | 105,480 |
| PositionGroup IDs | 62 |
| Fill ledger rows | 246 |
| Groups with 4 fee/fill records | 61 |
| Group with 2 fee/fill records | 1 |
| Risk audit records | 124 (1 budget-block audit for group `A23-S6-COMMON-MARKET-FEE-E2E-track6-20261228`) |
| Final open lots / pending legs | 0 / 0 |
| Realized PnL before fees | -1,167,500 KRW |
| Fee ledger | 55,158 KRW |
| Fee-inclusive net PnL | -1,222,658 KRW |
| Account cash delta | -1,222,658 KRW |

Cash delta reconciles exactly to realized PnL less the fee ledger. Margin used and unrealized PnL both ended at zero.

The single two-record group is 2026-12-28: one PUT contract filled at 2.18 points; the CALL entry was not submitted after the frozen validation premium budget was exceeded; the PUT was force-closed at 1.10 points. The group ended flat. This is a fail-closed policy block, not a missing-data or residual-position pass. The 622,500 KRW cap was not loosened.

## Implementation correction

The E2E replay exposed a stale lifecycle group-ID use in the execution-result callback: on a new trading date, the lifecycle snapshot could still reference the prior date while the current execution plan had the new date's group ID. Reservation synchronization now uses `plan.group_id`, matching the actual execution result and preserving the one-concurrent-group limit. No risk limit or strategy policy was changed.

## Tests and checks

- S6 common-market Standard Runtime E2E: 1 passed in 597.39s.
- S6/S8 adapter and risk-gate focused regression: 9 passed in 22.33s.
- Ruff F63/F7/F82, compileall and `git diff --check`: PASS.
- Pytest temporary files were directed to `D:\A23\Temp\pytest_a23_s6_common_market_r4`.
- Full repository pytest: NOT RUN.

## Safety and remaining scope

All identities and quotes are synthetic and validation-only. No KIS API, REAL_VTS, Live order, or operational RiskConfig mutation was used. `max_order_qty=1` remains. This standalone S6 result does not establish the S1-S9 shared portfolio, cross-strategy margin contention, the 10 capital/duration runs, minimum capital, strategy ranking, or live readiness. Overall status remains `SYNTHETIC / NOT_READY_FOR_LIVE`.

Evidence JSON: `reports/validation/A23_STAGE12_S6_COMMON_MARKET_RUNTIME_E2E_20261229.json`.
