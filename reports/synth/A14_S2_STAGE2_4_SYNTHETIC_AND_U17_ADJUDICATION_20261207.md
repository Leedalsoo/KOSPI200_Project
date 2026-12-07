SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S2 Stage 2–4 synthetic validation and U17 decision — 2026-12-07

## Final status

- **REAL_PRESERVED:** Stage 2 `BLOCKED_U17`; Stage 3/4 `BLOCKED_DATA_INSUFFICIENT`. No actual market PnL or signal-accuracy claim is made.
- **SYNTHETIC:** bounded Stage 2 entry/stop-close route, Stage 3 cost envelope and Stage 4 shared-ledger validation completed within their stated scopes. This is not a profitability conclusion.
- Overall: `NOT_READY_FOR_LIVE`.

## 1. Stage 2 — bounded synthetic replay

Source label: `SYNTHETIC:DERIVED_SCENARIO`. Base replay dataset is accepted Runtime v2 (2,072 derived rows / 1,596 timestamp groups across 2026-10-12 and 2026-10-13); the four-leg quotes, contract identities, liquidity and fill path are synthetic validation fixtures. The derived runtime contains synthetic enrichments and is not used as REAL_PRESERVED PnL evidence.

| Metric | Full two-day replay |
|---|---:|
| Market events | 2,072 |
| Signals / approvals | 1 / 1 |
| Routed / filled / rejected | 4 / 4 / 0 |
| Completed round trips | 0 |
| Remaining open legs | 4 |
| Realized PnL | 0 KRW |
| Synthetic unrealized/net mark | -787,500 KRW |

The full dataset exhausted after one four-leg entry; it contained no natural exit for this position. Therefore the -787,500 KRW mark is not a realized trade result and cannot support a profitability conclusion.

## 2. U18 stop-close route validation

A deterministic synthetic supplement was generated from the accepted four-leg quote anchor at 2026-10-12 09:26:00 KST and the preserved KIS underlying anchor at 09:26:21 KST (21 seconds later; underlying 1,034.97). The supplemental four-leg quotes use `POSITION_AWARE_MID_STRESS_PRESERVE_SOURCE_SPREAD_AND_DEPTH`; they are explicitly not observed option quotes.

| Metric | Result |
|---|---:|
| Events | 87 (bounded run; intentionally stopped after close) |
| Entry / stop-close signals | 1 / 1 |
| Approved / routed / filled / rejected | 2 / 8 / 8 / 0 |
| Entry / close fills | 4 / 4 |
| Final position | Flat; unrealized PnL 0 KRW |
| Synthetic realized PnL | -3,575,000 KRW |

The test-only U18 stop threshold is -0.40 of initial net premium. The deterministic adverse quote shock caused the executable bid/ask close loss to overshoot that trigger materially. This demonstrates gap/price-shock risk; it is not an approved maximum-loss cap, a real quote, or a real-market result. Do not interpret the result as evidence that a stop order guarantees a bounded loss.

The existing U18 stop-close and trailing-path runtime regressions passed. Production U18 defaults remain unresolved; only the isolated validation fixture injects thresholds.

## 3. Stage 3 — synthetic execution-cost envelope

- 27 fee/slippage/spread combinations per strategy were already generated for S1/S2/S7/S8.
- S2 maximum synthetic round-trip cost envelope: 20,000 KRW (4 legs / 8 fills).
- This is a sensitivity envelope only. It is not combined with the two replay PnL figures above, and it is not an official KIS fee/tax/margin schedule.
- REAL_PRESERVED Stage 3 remains blocked because authoritative account fees, taxes, margin, actual fills and executable depth are not established.

## 4. Stage 4 — synthetic shared-ledger integration

The S1–S9 sequential synthetic portfolio result remains: 8 active strategies, S4 skipped because operationally `DISABLED`, peak reserve 3,997,766 / 5,000,000 KRW synthetic budget, gross PnL 330,000 KRW, synthetic costs 15,750 KRW, net 314,250 KRW, max drawdown 303,000 KRW, 42 execution IDs, zero remaining positions. This is a shared synthetic ledger proof, not S2 standalone PnL and not actual-market portfolio evidence. Full Production Virtual Runtime natural-signal integration remains `PLUMBING_ONLY`.

## 5. U17 actual-data blocker — retained

`BLOCKED_U17` remains because the preserved 2026-10-13 data does not form one synchronized option chain:

- REST targets: 26 contracts, 202611 monthly, 13 CALL + 13 PUT, strikes 1030–1060.
- H0IOCNT0 WS: 53 unique symbols / 1,386 records, strikes 910–1020.
- Exact symbol overlap 0/26; same month/strike/side overlap 0.
- Recorded A05611 Mini F 202611 underlying reference 943.18 vs REST target center 1045.00 (101.82 points discrepancy); ATM±15 anchor provenance unresolved.
- Master snapshot fetched 2026-10-14 00:46 KST; 20261013 alias manifest lacks `market_date`.
- KIS official sample labels H0IOCNT0/H0IOASP0 live-account-only / mock unsupported, conflicting with the VTS-labelled preserved path.
- Only 3 exact HHMMSS CALL/PUT pairs among 13/23 same-strike candidate pairs. `BSOP_HOUR` timezone/event-time semantics are unverified.
- REST `hts_ints_vltl` source event time is absent; zero values are 125/4,661 and 821/5,894. Official IV numeric unit/annualization remains unresolved; `avrg_vltl` is a distinct field and not a substitute.

Required data specification remains in `A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.md`. No new API call, token, credential, collector or data collection was used.

## 6. Sample rule and verdict

The A14 sample gate is 30 completed round trips. This bounded S2 synthetic exercise produced one completed stop-close scenario only; the full two-day replay had zero completed round trips. Therefore `PSB_UNVERIFIED(표본 부족)` and no profitability conclusion. The same sample rule is not relaxed or retroactively reinterpreted.

Focused regression results:
- S2 replay/source/quote/identity subset: 51 passed.
- Group PnL + U18 stop/trailing + fail-closed subset: 36 passed.
- Total across these disjoint focused subsets: 87 passed, 0 failed, 0 skipped.
- No production source defect reproduced; no production source code changed.

## 7. Safety state

`live_api_enabled=false`, `real_vts_api_enabled=false`, `order_submission_enabled=false`, no new API calls or collection, no `.env`/token/credential access, `operational_config_mutated=false`, actual account capital/risk values remain null, new pairs 0, S4 remains `DISABLED`, S5 D2–D8 remains `BLOCKED_USER_DECISION`.

> 실제 체결 품질, 계좌별 한도, 모의투자 동작은 실계좌·인증 없이는 입증되지 않았다. 과거 데이터 재생 결과는 미래 성과를 보장하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.

Evidence JSON: `reports/synth/A14_S2_STAGE2_4_SYNTHETIC_AND_U17_ADJUDICATION_20261207.json`.
