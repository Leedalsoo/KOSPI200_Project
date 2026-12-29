# A23 Stage 12 — S9 Common-Market Standard Virtual Runtime E2E (2026-12-29)

## Verdict

`S9_COMMON_MARKET_STANDARD_RUNTIME_E2E_PASS_SYNTHETIC_ONLY / NOT_READY_FOR_LIVE`

S9's existing ATM PUT+ATM CALL overnight-insurance policy was run against the shared 3-month synthetic market timeline through the Standard Virtual Runtime. No strategy threshold, entry time, contract policy, or per-group risk limit was relaxed.

## Runtime evidence

- Shared base: `data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026`; 53,106 market events / 5,193 timestamp batches / 62 market-event trading dates.
- Natural entry sessions: 60; natural strategy signals: 120 (60 entries + 60 exits).
- Multi-leg decisions: 120; routed orders: 240; fills: 240; rejected orders: 0.
- Risk audit: 120 records, all `ALLOW_VIRTUAL_ONLY`.
- Terminal strategy state: `OVERNIGHT_INSURANCE_CLOSED`; exit reason: `OPENING_MOVE_BELOW_1PCT_STOP_LOSS`.
- Final open lots: 0; account positions: empty; active reservations: 0; pending retries: 0; recovery required: false.

## Opening-move policy coverage

- All 60 observed synthetic opening moves were below the 1.00% absolute threshold: `STOP_LOSS=60`, `CLOSE_INSURANCE=0`.
- The greater-than-or-equal 1.00% positive branch was not naturally encountered in this common-market sample. Existing policy unit tests separately cover both +1.00% and -1.00% close-insurance boundaries, plus values immediately below the threshold. No synthetic opening gap was injected to force a positive result.

## Financial and risk observations

- Synthetic initial capital: 10,000,000 KRW.
- Realized PnL: -4,953,000 KRW; unrealized PnL: 0 KRW; runtime net PnL: -4,953,000 KRW under the configured zero-fee assumption.
- Fee ledger: 240 records, total 0 KRW because `fee_per_contract_krw=0` is explicitly `SYNTHETIC_ZERO_FEE_ASSUMPTION`; this is not an authoritative fee schedule and does not establish fee-inclusive economics.
- Maximum observed single-group gross premium: 2,117,000 KRW; configured validation per-group max gross premium / max loss: 5,000,000 KRW.
- The run accumulated 4,953,000 KRW realized loss across repeated daily cycles. The current per-group ceiling is not a cumulative drawdown guard; no cumulative loss stop was configured or evidenced. This is a material risk-policy gap to resolve before interpreting repeat-cycle acceptance or profitability. No new cumulative limit was invented or applied.
- Runtime account-balance field remained at the initial 10,000,000 KRW; it did not reconcile to realized PnL. Therefore cash/PnL reconciliation is not certified by this run.

## Tests and integrity

- Existing S9 strategy/runtime regression: 104 passed.
- Common-market adapter/sidecar/calendar regression: 32 passed (one E2E deselected in that batch).
- Standard Runtime natural-signal E2E: 1 passed in 238.07s.
- Python compile checks, Ruff F63/F7/F82 and `git diff --check`: recorded separately after final source changes.
- Source base manifest SHA-256: `0872a5ac5c783230ca61fcb146faee4d3ad8c90a3d52d94c82d3ee7c393f2919`.
- Sidecar manifest SHA-256: `6d20adaa86e4414564fe1fb33ad1e88aac0512da742027e762544b3f6ddec5c9`.
- Sidecar dataset aggregate SHA-256: `9ae447d2f119c533ba4dc0e8d8fb45157985dd734b0fa0af8f041960831f08a6`.

## Boundaries and next gate

- This is S9 standalone synthetic Runtime evidence, not the S1-S9 shared portfolio result. Cross-strategy margin contention, 10 capital/duration runs, minimum capital and strategy ranking remain NOT RUN.
- Synthetic identities, expiry, opening/closing lineage, prices and zero fees are not authoritative KRX/KIS facts. `production_runtime_eligible=false`; no KIS API, REAL_VTS, Live, real account or broker order was used.
- Before broader portfolio acceptance, explicitly resolve cumulative-loss/drawdown protection and fee/cash/PnL reconciliation; preserve the existing S9 policy unless a new user decision approves a change.
- Overall status remains `SYNTHETIC / NOT_READY_FOR_LIVE`.
