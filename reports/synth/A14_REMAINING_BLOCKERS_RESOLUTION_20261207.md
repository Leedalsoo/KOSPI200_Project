SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 Remaining Blockers Resolution — 2026-12-07

## Executive decision

This report resolves the parts that can be established from preserved evidence and current public official references. It does not fabricate missing broker fills, queue position, account-specific fee tier or margin. No Zone C action was taken.

| Item | Resolution | Remaining status |
|---|---|---|
| S2 U17 source-code identity bug | Opposite-leg Option Master identity validation was fixed in No.1926 and is already in Project200 history. Focused A14 source/freshness/identity tests: 22 passed. | Data provenance/contract-chain U17 remains BLOCKED_U17 |
| S4 | Preserve DISABLED. Existing isolated synthetic Greeks/hedge sensitivity passed (193 existing + 3 new tests); it is not owned-lot/live evidence. Earlier No.1784 identified hedge proposal path without owned-option-lot evidence. | DISABLED; no activation |
| S5 D2-D8 | D1 option-only structure is already decided. D2-D8 values are still UNSET/PROVISIONAL; A14 synthetic boundary test is validation-only and is not a user decision. | BLOCKED_USER_DECISION |
| Broker execution identity | Preserved broker order/fill/execution identity count is zero. H0IOCNT0 is market trade tape, not the user's broker execution report. | Cannot prove without broker execution reports / authorized account data |
| OrderBook depth | 323 preserved five-level snapshots / 18 contracts are partial snapshots. Five same-strike CALL/PUT pairs show top-level quantity >=1 for 5/5 snapshots, but FRESH57 three-source depth consensus is only bid 7/323 and ask 1/323. | Snapshot diagnostics usable only; queue/fillability unverified |
| Public fee/tax basis | Current public KIS fee schedule and NTS derivatives tax rules identified below. | Account fee tier / tax status still account-specific |
| Exchange margin basis | KRX rule: option BUY order requires full premium amount in cash; option SELL margin is risk-based. | Broker basic deposit/account margin and futures hedge margin remain account/product-specific |

## 1. S2 U17 — what is and is not fixed

- No.1926 already fixed a real code defect: the VirtualRuntimeDataProvider now checks the opposite CALL/PUT IV leg against authoritative Option Master identity. The A14 22-test focused regression is PASS. Do not re-open this source defect unless a new failing test reproduces it.
- The remaining U17 failure is a preserved-data identity/provenance mismatch, not a proven production code defect:
  - 2026-10-13 REST targets: 26 contracts, 202611 monthly, strikes 1030–1060.
  - H0IOCNT0 WS: 53 symbols / 1,386 records, strikes 910–1020.
  - Exact symbol overlap 0/26; same month/strike/side overlap 0.
  - Recorded A05611 underlying 943.18 vs REST target center 1045.00; gap 101.82 points.
  - Master is post-session (2026-10-14 00:46 KST); 20261013 alias lacks market_date.
  - Only 3 exact same-HHMMSS CALL/PUT pairs among 13/23 candidate pairs; REST source event time absent; IV units/annualization not documented.
  - KIS public sample describes H0IOCNT0/H0IOASP0 option real-time capability as live-account-only / mock unsupported, conflicting with the VTS-labelled preserved path.
- Alternative validation is already completed separately: `SYNTHETIC:DERIVED_SCENARIO` four-leg entry/stop-close, cost envelope and shared-ledger path. It validates the route only. Full replay has 0 completed round trips; separate U18 synthetic stop-close has one scenario, below the A14 30-round-trip sample gate. No actual PnL conclusion.
- To close REAL U17, required evidence remains: same-session Master with market_date/SHA; reconciled underlying anchor source/time/price; supported feed capability for exact same symbols; certified event-time/timezone and CALL/PUT skew; official IV unit/annualization and REST source event-time; manifest collector status reconciled to raw row counts. This needs new source evidence or Zone C, so remains blocked under this instruction.

## 2. S4 — DISABLED retained

- A14 isolated synthetic Greeks/hedge attribution: 193 existing tests + 3 new tests passed; zero attribution residual for defined fixtures; 27 fee/slippage/spread combinations.
- The tests use fixture Greeks, option marks, Mini multiplier and quantities. They do not establish actual S4-owned option lots, official Greek units, executable depth, broker fills, or hedge quantity correctness.
- No.1784 characterized that Track4 could emit a futures hedge proposal without owned-option-lot evidence. No.1879 and related F21/F25 changes improve virtual ledger projection/close integrity, but do not establish authoritative broker/account ownership or full Production S4 admission.
- Decision: retain `enabled=False`, do not route S4 in shared/default runtime. No activation condition is met. This is not a code defect that can safely be “fixed” by turning on S4.

## 3. S5 D2-D8 — decision card, not adopted policy

D1 option-only structure remains: gap-up CALL BUY 1 / gap-down PUT BUY 1; opposite option BUY 1 only after a confirmed adverse reversal before advance; after advance, manage/close the original option rather than automatically adding the opposite leg. No Mini Futures substitution.

The A14 108-case D4/D7 and other assumed-boundary tests are temporary synthetic sensitivity only. They must not be promoted into production settings or used as a Stage 2 decision while D2-D8 remain undecided.

| Decision | Still required | Safe default until decided |
|---|---|---|
| D2 gap filter / advance threshold | min_gap_pt, advance_pt, official opening anchor | UNSET; no entry |
| D3 pre-advance hedge | adverse move magnitude + persistence/confirmation | UNSET; no hedge trigger |
| D4 stop / profit / trailing | stop-loss and exit formula | UNSET; no production exit policy |
| D5 whipsaw | event counting, limit, same-day re-entry | existing fail-closed; no new entry after uncertain state |
| D6 session boundary | authoritative session clock and forced-flat action | UNSET; do not infer from last observed tick |
| D7 quote quality | max age, max spread, fallback and tick rounding | invalid/stale quote blocks order |
| D8 restart | broker/account/execution reconciliation and resume/stop rule | mismatch => RECONCILIATION_REQUIRED, no new order |

No policy is adopted by this report. S5 remains production entry gate false.

## 4. Execution identity and order-book depth

- `Broker Execution` proof: 0 authoritative broker order/fill/execution identities. Public market trade ticks do not identify the user's submitted order, broker ACK, partial fill, cancel race or account position.
- Preserved H0IOASP0: 323 five-level snapshots / 18 contracts; useful for historical price/quantity observations only. Five same-strike CALL/PUT pairs show top-level quantity sufficient for one contract in 5/5 snapshots. This is not queue priority or fill proof.
- Three-source triangulation: FRESH56 quantity equality 2,085 and differences 1,145; FRESH57 all-three-source consensus only bid 7/323, ask 1/323. Do not overwrite discrepant snapshots or infer fillability.
- Conservative replay rule: BUY fills may only consume observed ask depth; SELL fills may only consume observed bid depth; if observed depth is insufficient, mark remainder unfilled; never use midpoint; never invent queue position. This rule is a validation convention, not broker fill evidence.

## 5. Public KIS fee schedule — usable as reference scenarios

KIS online fee page is dated 2025-10-27 and distinguishes Branch and BanKIS. The account type and negotiated rate are not known, so both schedules remain separate scenarios. Rates below are for daytime KOSPI200 / weekly options; night fees differ.

| Premium band | Branch account | BanKIS online |
|---|---:|---:|
| <0.42P | 13 KRW + 0.382900% | 13 KRW + 0.077346% |
| 0.42P–<2.47P | 0.395554% | 0.090000% |
| >=2.47P | 78 KRW + 0.382900% | 78 KRW + 0.077346% |

Fee base is per instrument/side execution amount (premium points × multiplier × quantity); actual rounding and negotiated account schedule must be confirmed from the user's account before operational use.

Illustration only: Standard KOSPI200 pair with premiums 1.15P and 1.26P, one contract each, multiplier 250,000 KRW, both legs in the middle band:
- Gross premium = (1.15 + 1.26) × 250,000 = 602,500 KRW.
- BanKIS: one-way two-leg fee estimate 542.25 KRW; entry+exit estimate 1,084.50 KRW.
- Branch: one-way two-leg fee estimate 2,383.21 KRW; entry+exit estimate 4,766.43 KRW.
- Prior A10 S6 2,383 KRW per-side reserve is consistent with the Branch schedule at this example size, not a universal account fee.

KIS public tax table lists no transaction tax for futures/options. Separately, NTS says domestic index derivatives are subject to annual transfer-income tax at the 10% temporary rate; domestic/foreign derivative gains are aggregated, with 2.5m KRW annual basic deduction for resident individuals. This is annual tax accounting, not a per-fill execution fee, and is not deducted as a per-trade cost in replay.

## 6. Official margin basis

- KRX: an option BUY order requires the full entrusted amount in cash. For a long-option-only position, exchange-level initial funding baseline is premium × multiplier × quantity, plus transaction fees.
- KRX: option SELL margin is the largest of prescribed risk-based calculations / minimum amount; the market uses portfolio risk (COMS). Short-option margin cannot be approximated as premium alone.
- Futures hedge margin and broker's derivatives basic deposit are separate. KRX states a member may set staged basic deposits for first derivatives orders; broker/account-specific figures are not available here.
- Therefore, for a long-only option pair the official exchange rule resolves the generic margin formula, but the actual account deposit and any broker-specific add-on remain null. For S4 futures hedge, official current futures risk parameters and account margin are still required.

## 7. References (public official sources)

- KRX KOSPI200 option specification: https://www.krx.co.kr/contents/OPN/01/01040202/OPN01040202.jsp
- KRX Mini KOSPI200 option specification: https://www.krx.co.kr/contents/OPN/01/01040205/OPN01040205.jsp
- KRX entrusted margin, option BUY full cash / option SELL risk-based: https://regulation.krx.co.kr/contents/RGL/03/03050500/RGL03050500T2.jsp
- KRX COMS portfolio risk margin: https://regulation.krx.co.kr/contents/RGL/06/06020400/RGL06020400.jsp
- KIS online fees (2025-10-27; Branch and BanKIS): https://m.koreainvestment.com/main/customer/guide/_static/TF04ae010000.jsp?tab=3
- KIS tax table (futures/options transaction tax shown as none): https://securities.koreainvestment.com/main/customer/guide/_static/TF04ae050000.shtm
- NTS derivatives capital-gains tax guide: https://www.nts.go.kr/tax/sub/1.5.4.%ED%8C%8C%EC%83%9D%EC%83%81%ED%92%88%EC%97%90%20%EB%8C%80%ED%95%9C%20%EC%96%91%EB%8F%84%EC%86%8C%EB%93%9D%EC%84%B8%20%EC%8B%A0%EA%B3%A0%EB%82%A9%EB%B6%80%20%EC%95%88%EB%82%B4.html
- Income Tax Enforcement Decree Article 167-9 (10% rate, effective 2026-10-01): https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lspttninfSeq=126601

## 8. Final status

Resolved from public/preserved evidence: S2 opposite-leg code identity defect already fixed; public KIS fee schedule scenarios; KRX long-option premium-as-cash margin rule; KIS options transaction-tax table; NTS annual derivatives tax rule; bounded order-book snapshot quality and conservative replay convention.

Not resolvable inside Zone G: real broker execution identity, reliable queue/depth/fillability, U17 same-session supported synchronized chain and official IV units, user-specific negotiated fee/basic deposit/account margin, S4 owned-lot/Greeks authority, and S5 D2-D8 policy choices. These are not replaced with synthetic values.

Safety: no API/auth/token/.env/account/REAL_VTS/live order/new collection/scheduler; `operational_config_mutated=false`; actual account capital/risk remain null; S4 disabled; S5 entry gate false; `NOT_READY_FOR_LIVE`.
