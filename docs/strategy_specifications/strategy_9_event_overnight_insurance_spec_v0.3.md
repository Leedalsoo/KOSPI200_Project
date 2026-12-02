# Strategy 9 ? Independent Overnight ATM PUT+CALL Insurance Specification v0.3

- Status: **Current approved decision-aligned specification for validation-only work**.
- Authority: Notion No.1661 (2026-11-20), reaffirmed by A10 Stage 1-D and No.1978/1979.
- Supersedes: `strategy_9_event_overnight_insurance_spec_v0.2.md` as an acceptance specification. v0.2 remains unchanged as historical draft evidence.
- Historical S1-linked OTM PUT specifications v0.5/v0.6 are `SUPERSEDED / OBSOLETE` for current S9 acceptance.
- Scope: independent S9 policy and Virtual validation path only. No Live, REAL_VTS, real-account use, or order API approval.

## 1. Strategy definition

S9 is an independent overnight gap-insurance strategy. It is not linked to S1 short PUT exposure, macro/event calendars, IV spikes/crushes, or regime indicators. It buys a standard KOSPI200 option ATM pair to hold overnight:

- Entry evaluation: exactly **15:00 KST** on a regular trading session; no late catch-up entry.
- Contracts: nearest eligible tradable expiry among **STANDARD** options; same expiry and same ATM strike for PUT and CALL; both legs must have one unambiguous contract identity and the same positive multiplier.
- Initial candidate unit: **1 PUT + 1 CALL**, both BUY. `pair_quantity` remains an explicit quantity input; A10 initial validation is one contract per leg.
- SELL is prohibited for entry and permitted only to close actually held BUY lots.
- No overnight session trading. Retry and entry lifecycle are regular-session only.

## 2. Contract and quote selection

1. Require a positive underlying reference and timezone-aware `as_of` timestamp.
2. Normalize all policy clock/date decisions to `Asia/Seoul` (KST). Naive timestamps fail closed.
3. Exclude non-STANDARD instruments, expired contracts, explicitly non-tradable contracts, incomplete PUT/CALL pairs, duplicate same-side contracts, and contracts without a positive multiplier.
4. Select the nearest eligible expiry first; within that expiry choose the unique complete PUT/CALL strike nearest to the underlying reference.
5. If ATM distance ties, tradeability is unknown, multiplier is missing/invalid/mismatched, or the exact pair is unavailable, do not submit an entry.
6. Both option quotes must match selected instrument, side, expiry and strike; bid/ask/last must be valid and quote age must be within the supplied validation limit.

The current policy kernel implements these fail-closed checks. Synthetic identity/multiplier/tradability values prove only validation plumbing; they do not establish official KIS contract identity or actual tradability.

## 3. Entry and order lifecycle

- Create one pair entry plan with PUT BUY + CALL BUY.
- Each submitted leg has its own client-order attempt identity and fill state.
- On a 5-minute order timeout, request cancellation and confirm `CANCELLED` by order-state query before retrying.
- After cancellation confirmation, wait 5 minutes, then BUY only the residual unfilled quantity. A confirmed `FILLED` result prohibits another retry.
- Unknown cancel/query state becomes `RECONCILIATION_REQUIRED`; block new orders rather than infer cancellation or remaining quantity.
- A late fill from an earlier attempt must not cause total filled quantity to exceed the original leg target. Conflicting or duplicate execution identities must be rejected before PositionLot/FeeLedger mutation.
- If one leg fills and the other is rejected/unfilled, retain the actually filled BUY lot overnight; do not intraday-liquidate it merely to make the pair appear flat. Retry the opposite leg only during the regular session.
- If the opposite leg remains unfilled at the regular-session cutoff, carry the actual held leg to the next session and apply the opening rule to that actual lot only.
- Regular-session retry cutoff: 15:45 KST on an ordinary session; 15:20 KST on the final trading day. No overnight retry.

The 5-minute retry timer is process-local in the historical implementation evidence (No.1451); it is not a durable restart-restored timer. No.1885 durable reservation source/restore, ownership, lease/fencing and broker reconciliation remain OPEN / UNAPPROVED. A restart is not proof that an unfilled order was cancelled or that a retry timer resumed.

## 4. Next-session exit rule

Use the previous session's **official close** and the next trading session's **official open** for the underlying reference:

`move = (next_session_official_open - previous_official_close) / previous_official_close`

- If `abs(move) >= 1.00%`, close all actually held S9 BUY lots (`CLOSE_INSURANCE`). Equality at exactly 1.00% belongs to this branch.
- If `abs(move) < 1.00%`, close all actually held S9 BUY lots by the defined stop-loss branch (`STOP_LOSS`).
- For a complete pair, close both legs. For a one-leg partial position, close only the actual remaining leg/quantity.
- Do not substitute entry premium, first tick, last tick, intraday high/low, or a synthetic opening mark for the official close/open rule.
- Missing, invalid, stale or unproven official close/open inputs do not generate a guessed exit decision; keep the state unresolved and require reconciliation/fail-closed handling.
- There is **no trailing-profit exit**, no 30% giveback rule, and no shock-plus-profit conditional branch in current S9 P0.

## 5. Position and completion invariants

- `OVERNIGHT_INSURANCE_PARTIAL` represents a real one-leg or unbalanced open position, not FLAT.
- Restore and exit decisions must use actual open BUY lots, instrument identity, expiry, strike, multiplier and remaining quantity.
- Never mark the group closed or release its reservation until all relevant legs are reconciled and actual positions are flat under the validation contract.
- Execution IDs are the canonical fill identity. Cumulative broker-style reports and canonical fill events must not double count the same execution. Fill quantity conservation and target-quantity overfill checks occur before mutation.
- FAST/DETAILED replay reports must agree on fills, fee rows, gross/net PnL and terminal positions for the same fixture.

## 6. Code and test traceability

| Requirement | Current implementation / evidence |
|---|---|
| 15:00 KST, no late catch-up | `core/strategy/track9_independent_policy.py`; `Track9EventOvernightInsurance._as_kst()` and `_entry_signal()`; Stage 2-4 timezone regressions |
| Nearest STANDARD expiry, unique same-strike PUT/CALL, multiplier parity | `select_nearest_expiry_atm_pair()`; `tests/core/test_track9_independent_policy.py`; No.1661 |
| BUY/BUY pair and SELL-only close | `core/strategy/track9_event_overnight_insurance.py`; `build_execution_plan()`; No.1663 |
| Official close/open ?1.00% decision | `evaluate_track9_opening_move()`; policy tests; No.1661 |
| 5-minute timeout / cancel confirmation / 5-minute wait / residual-only retry | `application/composition/virtual_multi_leg_execution.py`; validation-only runtime adapter; No.1451 |
| One-leg overnight hold / opposite-leg retry / actual-lot next-session close | Track9 strategy + validation-only adapter; No.1663; No.1903?1912 |
| Delayed retry overfill / execution identity / cumulative fill lineage | No.1903, No.1907?1910, No.1936?1938 |
| Fee-inclusive net PnL and FAST/DETAILED parity | No.1979; `tests/application/composition/test_s9_fee_inclusive_natural_runtime_e2e.py` |
| Candidate coverage inventory | No.1978; `docs/A10_S9_STAGE2_1_PATH_COVERAGE.md` |

## 7. Explicitly unresolved boundaries

- Official KIS option identity, multiplier, tick, expiry calendar, actual tradability, quote timestamp semantics and official underlying close/open provenance.
- Actual account fee schedule, tax, margin, capital, loss limits and Stage 1-C account risk values. Null/fail-closed remains in force.
- Durable retry timer and reservation restore, authoritative provider ACK/cancel semantics, broker-side exactly-once and external terminal-close reconciliation (No.1885 / Stage 6).
- Synthetic fee values in No.1979 are plumbing assumptions, not actual KIS costs. Synthetic PnL is not profitability evidence.
- S9 compatibility constructor fields for `ENTRY_TIME` and `TRAILING_PROFIT_GIVEBACK` do not override current P0; entry time is fixed at 15:00 KST and trailing logic is not part of current policy.

## 8. Acceptance status

**Stage 2-4: `SPEC_CODE_SSOT_ALIGNMENT_COMPLETE` for the approved P0 validation-only scope.** The KST timezone defect found during reconciliation was reproduced test-first and fixed in code commit `98e7e305f1ed1322b6943ae7f97420b34422b612`.

This does not change overall `S9_ACCEPTANCE_PARTIAL / NOT_READY_FOR_LIVE`. Stage 2-5 multi-strategy validation is the next A10 step; Stage 2-3 is N/A because S5 is not a candidate. Stage 6 remains a separate approval gate.
