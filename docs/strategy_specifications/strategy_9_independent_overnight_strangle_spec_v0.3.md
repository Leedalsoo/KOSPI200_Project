# Strategy 9 — Independent Overnight Strangle Insurance
## Strategy Specification v0.3 (Draft)

- Status: **DRAFT / USER REVIEW REQUIRED / NOT APPROVED FOR RUNTIME**
- Date: 2026-11-08
- Replaces as a proposed S9 purpose baseline: the conflicting S1-linked OTM PUT insurance scope in v0.5/v0.6.
- Historical source: Notion Q&A No.1094, “Strategy9 독립형 장종료 양매수 보험전략으로 수정” (2026-10-05), reaffirmed by the user's direct instruction on 2026-11-08.
- Current implementation reference: `core/strategy/track9_event_overnight_insurance.py` (legacy v3.0; currently fail-closed in `evaluate()`).
- This draft is a specification proposal only. It does not authorize Runtime activation, live trading, KIS order APIs, or production order submission.

## 1. Purpose and strategy boundary

S9 is an **independent end-of-day long PUT + long CALL overnight insurance strategy**. It buys a standard KOSPI200 option pair before the session closes to insure against a large underlying move at the next trading session's open.

S9 does not depend on S1 positions or any other strategy's inventory.

The following are explicitly not S9 entry conditions or strategy signals:
- FOMC, CPI, BOK, expiry-event or other external event/catalyst presence
- IV spike, IV crush, IV level/change, or volatility-regime indicators
- Event budget, estimated event cost, or portfolio event-cost allocation
- Macro regime or other external directional/regime filters

Common account-level Risk/OMS controls remain separate mandatory execution safety boundaries. Their existence must not be misrepresented as S9-specific event/IV/macro entry filters.

## 2. Confirmed strategy rules from No.1094

| Item | Rule | Status |
|---|---|---|
| Product | Standard KOSPI200 options; Mini options excluded | Historical confirmed project decision; revalidate authoritative KIS identity at runtime |
| Entry time | 15:00 KST, 30 minutes before the 15:30 regular-session close | Confirmed by No.1094 |
| Entry legs | BUY ATM PUT and BUY ATM CALL | Confirmed by No.1094 |
| Default quantity | PUT 1 + CALL 1; configurable quantity | Confirmed by No.1094 |
| Strategy independence | No S1 short-PUT/position/lot linkage | Confirmed by No.1094 and current user |
| Event/IV/Macro dependency | None | Confirmed by No.1094 and current user |
| Next-session shock threshold | Absolute underlying move >= 1.00% | Confirmed by No.1094 |
| Shock outcome | Close both insurance legs; insurance fulfilled | Confirmed by No.1094 |
| No-shock outcome | Close both insurance legs as stop-loss | Confirmed by No.1094 |
| Trailing/re-entry | No 30% trailing or rebuy rule in this strategy baseline | Explicitly excluded from No.1094 baseline |

### 2.1 Opening move definition — provisional expression

The historic code-reference expression is:

`opening_move = (next_session_open_reference - entry_underlying_reference) / entry_underlying_reference`

The 1.00% threshold is applied to `abs(opening_move)`. Equality belongs to the shock branch (>= 1.00%); values below 1.00% belong to the no-shock stop branch.

The exact authoritative opening reference, entry reference timestamp, and opening observation window are **not yet approved**. Do not silently substitute first tick, last tick, prior close, or a delayed quote for the official reference.

## 3. Entry lifecycle

1. Wait for the regular KOSPI200 derivatives session and the 15:00 KST entry boundary.
2. Reject duplicate entry for the same trading date/run while any prior S9 pair order or position is pending/open/unreconciled.
3. Obtain authoritative KIS Option Master records for the standard KOSPI200 ATM PUT and ATM CALL, including exact contract code, expiry, strike, option type, multiplier, and listing status.
4. Confirm both contracts are eligible for the intended overnight holding horizon. Exact expiry selection policy is unresolved; do not infer it.
5. Obtain same-contract, timestamped, fresh-enough quotes for both legs. Freshness limits and acceptable bid/ask spread/depth are unresolved.
6. Run the common account Risk/OMS preflight, including available buying power, premium debit, fees, and account-wide exposure. Numeric S9 premium and overnight-loss limits are unresolved.
7. Build one S9 pair group with distinct PUT and CALL leg identities and submit BUY intents for the configured quantity of each leg.
8. Do not mark the strategy as holding a complete insurance pair until both legs' actual fills and positions reconcile.

No entry is permitted after the approved entry boundary or after the regular session closes. Whether the 15:00 instant is an exact single-time trigger or the start of a bounded entry window must be approved before implementation.

## 4. Next-session opening lifecycle and exit

1. Resolve the next valid trading session from the authoritative project calendar.
2. Restore and reconcile the S9 group, both leg orders, actual fills, exact contract identities, remaining quantities, and open positions before evaluating the opening move.
3. Obtain the approved underlying opening reference and timestamp, plus fresh marks for both exact option contracts.
4. Compute the underlying opening move using the approved reference semantics.
5. If `abs(opening_move) >= 0.0100`, issue close intents for **both** PUT and CALL legs. Reason: `OPENING_SHOCK_INSURANCE_FULFILLED`.
6. If `abs(opening_move) < 0.0100`, issue close intents for **both** PUT and CALL legs. Reason: `NO_OPENING_SHOCK_STOP_EXIT`.
7. The shock/no-shock branch changes the exit reason, not the number of legs to close. Both branches target all actual residual S9 lots.
8. Do not use a profit trailing, 30% giveback, re-entry, or S1-linked hedge policy.
9. Do not mark S9 CLOSED until both legs are confirmed flat and execution/position reconciliation is complete.

The exact opening observation cutoff and handling of a delayed/missing official opening reference are unresolved. Until approved, missing or stale data means `UNAVAILABLE / RECONCILIATION_REQUIRED`, not a fabricated shock/no-shock decision.

## 5. Lifecycle state machine

| State | Event / guard | Next state | Required invariant |
|---|---|---|---|
| DISABLED | Explicit enable + valid versioned config | WAITING_FOR_ENTRY | No order while disabled |
| WAITING_FOR_ENTRY | Approved entry boundary reached | CONTRACT_PREFLIGHT | Correct session/date; no duplicate group |
| CONTRACT_PREFLIGHT | Exact PUT/CALL identities and quotes validated | RISK_PREFLIGHT | Both legs same intended expiry policy; no inferred identity |
| RISK_PREFLIGHT | Common account risk and premium checks pass | ENTRY_PLANNED | Both legs pass before submission |
| ENTRY_PLANNED | Durable group/leg intents persisted | ENTRY_WORKING | Idempotent group and client order IDs |
| ENTRY_WORKING | Both legs fully filled and reconciled | OVERNIGHT_HOLD | Actual fills, fees, quantities and positions agree |
| ENTRY_WORKING | Partial/reject/timeout/unknown/cancel race | PARTIAL_EXPOSURE / RECONCILIATION_REQUIRED | Never assume pair complete; no blind retry |
| OVERNIGHT_HOLD | Next valid session begins | OPENING_REFERENCE_PENDING | Restore exact expiry and residual lots |
| OPENING_REFERENCE_PENDING | Approved reference and both marks available | OPENING_DECISION | Source timestamps and freshness validated |
| OPENING_REFERENCE_PENDING | Missing/stale/mismatched data | UNAVAILABLE / RECONCILIATION_REQUIRED | Do not infer threshold result |
| OPENING_DECISION | abs(move) >= 1% | EXIT_PENDING_SHOCK | Close both legs' actual residual quantities |
| OPENING_DECISION | abs(move) < 1% | EXIT_PENDING_NO_SHOCK | Close both legs' actual residual quantities |
| EXIT_PENDING_* | Partial fill / cancel race / rejection | EXIT_PENDING_* / RECONCILIATION_REQUIRED | Continue reconciliation; never assume flat |
| EXIT_PENDING_* | Both legs flat confirmed | FLAT_CONFIRMED | Broker executions and position read model agree |
| FLAT_CONFIRMED | Fees/P&L finalized and group terminal | CLOSED | Preserve complete provenance |
| Any active state | Restart | RECONCILIATION_REQUIRED | Restore orders/fills/positions before new action |

## 6. Per-leg execution, recovery, and safety requirements

- Preserve `strategy_id → group_id → leg_id → client_order_id → execution_id → position lot` provenance.
- PUT and CALL have independent order/fill/remaining-quantity states, but share one insurance group.
- A fill on only one leg is one-sided exposure, not a completed pair.
- Partial fill, rejection, timeout, cancel request, late fill, and unknown broker state require reconciliation against terminal order state, executions, and positions.
- An ACK or cancel request is not proof of terminal cancellation.
- No blind resubmission, duplicate group, or reset is allowed while any leg's state is unknown.
- Exit quantities come from actual open residual lots per leg, not the original requested quantity.
- If one leg cannot be closed, keep the group in an explicit exposed/reconciliation state and apply only an approved recovery procedure. Do not invent a hedge or market order.
- Restart recovery must restore exact contracts/expiry, actual fill prices and quantities, fees, order state, remaining lots, entry reference, and opening-session state.
- Common Risk/OMS controls and broker capability checks remain mandatory. Strategy independence does not bypass account-level risk.

## 7. Data and source contracts

Required authoritative inputs:
- KIS Option Master: standard product class, contract code, expiry, strike, PUT/CALL, multiplier, listing/eligibility status.
- KIS quote data for both exact contracts: bid/ask/mark, source timestamp, receive timestamp, and required liquidity fields.
- Underlying KOSPI200 reference price with authoritative source and timestamp.
- Common MarketCalendar/MarketSession snapshot for current and next valid trading session.
- Actual order, execution, position, fee, and account-risk read models.

No KRX or third-party market data may be substituted for KIS runtime market/contract data under the current project source policy. If KIS cannot provide a required field, mark it `UNAVAILABLE/BLOCKED`; do not infer or silently fallback.

## 8. Configuration and unresolved decisions

The following must remain null/unapproved until supported by evidence and explicit user approval:

| Decision | Current state |
|---|---|
| Exact ATM definition and strike tie-break | UNRESOLVED |
| Exact expiry selection for overnight pair | UNRESOLVED |
| Entry trigger semantics at 15:00 (instant vs bounded window) | UNRESOLVED |
| Quote freshness, spread, depth and liquidity thresholds | UNRESOLVED |
| Per-leg limit price, net debit cap, repricing and timeout | UNRESOLVED |
| One-leg/partial-fill deadline and recovery action | UNRESOLVED |
| Maximum pair premium / strategy overnight loss | UNRESOLVED |
| Common account risk values and S9-specific budget values | UNRESOLVED |
| Official opening reference, denominator, and timestamp semantics | UNRESOLVED |
| Opening decision window end and missing/late opening reference policy | UNRESOLVED |
| Shock branch close timing and no-shock stop timing | Both branches close both legs; exact cutoff unresolved |
| Fee/slippage model and net P&L finalization | UNRESOLVED |
| Expiry on entry date / next-session expiry eligibility | UNRESOLVED |
| Restart and missed-session recovery deadline | UNRESOLVED |

No candidate or historical value is promoted to a Runtime parameter merely because it appears in old code or tests.

## 9. Explicit exclusions

The following belong to the rejected S1-linked S9 scope and must not be imported into this strategy:
- S1 short PUT inventory, residual lot, exposure, or `s1_put_link_ratio`
- OTM PUT-only insurance and rank-4/rank-3 candidate ladder
- D-4 S1-before-S9 liquidation priority
- Per-lot 50% stop, 2x trailing activation, 10% high-water drawdown, or 1.30x same-contract rebuy
- S1 hedge quantity or S1 position-dependent entry/exit
- Event/IV/Macro/event-budget entry filters
- 30% profit giveback trailing from the legacy code

Historical documents and the S18 S1-linked policy source files are retained for audit/history but are not normative for this S9 specification.

## 10. Requirements-to-code-to-test traceability plan

| Requirement group | Target implementation boundary | Required tests/evidence | Status |
|---|---|---|---|
| S9-01 Purpose/independence | Track9 strategy contract | No S1/event/IV/macro dependency tests | DRAFT |
| S9-02 15:00 entry/session cutoff | Strategy + MarketSession | 14:59:59 / 15:00 / after-close / holiday boundary | BLOCKED on window decision |
| S9-03 PUT/CALL identity | KIS Option Master adapter + resolver | Exact standard contract, expiry, multiplier, identity mismatch | BLOCKED on selection rules |
| S9-04 Pair quantity and group | Strategy + MultiLegExecutionPlan | PUT 1 + CALL 1 defaults; configured quantity; stable group/leg IDs | DRAFT |
| S9-05 Quote/risk preflight | Runtime input + common Risk | stale/missing quote, spread/depth, premium cap, account risk | BLOCKED |
| S9-06 Independent leg lifecycle | OMS/Broker/Execution/Position | one-leg fill, partial, reject, timeout, cancel race, late fill | BLOCKED |
| S9-07 Overnight persistence | State store + reconciliation | restart, weekend/holiday, missed session, duplicate prevention | BLOCKED |
| S9-08 Opening reference/shock | Runtime input + Strategy | below/equal/above 1%; up/down shock; official open; stale/missing data | BLOCKED on reference/window |
| S9-09 Both-leg exit | Strategy + MultiLegExecutionPlan | both legs close for shock and no-shock; partial close/retry/reconcile | DRAFT |
| S9-10 Flat/P&L terminal | Position/PnL/fee ledger | both flat, fee finalization, provenance, no false terminal | BLOCKED |
| S9-11 Safety boundary | validation-only Runtime | no Live/KIS order/account APIs; runtime_eligible=false | REQUIRED |

## 11. Acceptance gates

A validation-only S9 signal test may proceed only after the strategy rules and required input contract are approved.

A validation-only Runtime E2E requires:
1. Approved S9 specification and config hash.
2. Authoritative or explicitly synthetic validation-only contract/quote/calendar inputs with provenance.
3. Natural S9 signal through the standard StrategyHub path.
4. Both-leg Decision/Risk/OMS/Virtual Execution lifecycle.
5. Actual Virtual fills, per-leg Position lots, fee/P&L provenance and final flat reconciliation.
6. Restart, partial-fill, cancel-race, missing/stale-input and threshold-boundary cases.
7. FAST/DETAILED replay equivalence where the same scenario is replayed.
8. Explicit separation of DERIVED_SCENARIO/SYNTHETIC/VIRTUAL_EXECUTION from REAL_VTS and Live.

No KIS Live, real-account, account/balance/margin, or real order/cancel API is permitted by this specification draft.

## 12. Approval status

This v0.3 document restores the S9 purpose recorded in No.1094 and expresses its known rules without filling unresolved parameters by guesswork.

**Status remains DRAFT / USER REVIEW REQUIRED.** It is not an approved execution specification. No strategy code, Runtime wiring, config, or order path may be changed on the basis of this draft until the user approves the specification and the remaining blocking decisions are resolved.
