SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 — 실계좌 개설 전 실제 시장 데이터 기반 검증 결과

작성일: 2026-12-06 KST
기준: origin/Project200 live HEAD at A14 start = aea2cf33e3c2c27094341dd1a8ae0942220923e8
범위: Zone G read-only audit, stages 1-4 adjudication, stage 5 preparation draft, stage 6 pre-live review package.

## 1. 안전·보존 확인

- 신규 WS/REST 수집, KIS/KRX API 호출, 인증/토큰/.env 접근, REAL_VTS, 실계좌, 주문·계좌 API, scheduler 실행 없음.
- Root HEAD d21f6ab3450b58f03627feee05455cef1afd1cf6 유지. Root dirty/untracked 상태 변경 없음.
- Isolated checkout A13 baseline aea2cf33에서 작업. 기존 171 untracked artifacts 보존.
- Raw/Canonical/Master/manifest 원본, operational config 변경 없음. operational_config_mutated=false.
- 계좌 위험/자본 null/fail-closed, 신규 pair 0. S4 DISABLED, S9 default held, S2 U17 unresolved, S5 D2-D8 unset.

## 2. 1단계 — 데이터 인벤토리 및 품질

| 종류 | 인벤토리 | 품질/제한 |
|---|---|---|
| WS Raw | 29 date partitions, 2,957,027,168 bytes; 28 per-file sidecars; 2026-10-01 sidecar missing | PARTIAL |
| REST Raw | 12 date partitions; daily manifest count/SHA matched 12/12 | PARTIAL; source capability and staleness remain |
| Added WS | 2026-10-02: 87,741 rows/28 instruments; 2026-10-14: 150,023 rows/47 instruments | PARTIAL; source provenance/TR capability unresolved |
| Added REST | 2026-10-02: 4,113 rows; 2026-10-14: 6,412 rows | PARTIAL |
| Canonical/accepted | 2026-10-12: 686; 2026-10-13: 1,386; runtime v2 total 2,072 rows/1,596 timestamp groups | PARTIAL; derived/synthetic fields |
| Option Master | 31 valid snapshots 2026-10-14 to 2026-11-13; 42 expiry caches | PARTIAL; 10-14 is post-date corroboration for 10-12/13 |
| Execution | broker_order_id/fill_id/execution_id = 0 in accepted/Canonical | UNUSABLE for broker-fill proof |
| OrderBook depth | canonical quantities null in 2,072 rows; accepted quantities synthetic | UNUSABLE for real depth/fillability |

Current Root data tree: 10,712 files / 20,830,286,826 bytes. No.1534 historical inventory: 10,766 files / 20,975,258,623 bytes. Difference: 54 files / 144,971,797 bytes. No complete path-level historical baseline manifest was available, so no deletion/loss conclusion is made; reconciliation remains OPEN.

### 1-2. Quality crosswalk

- No.1836 Canonical v2: 2026-10-12/13 observations 686/1,386; pinned-code/input replay SHA matched Registry.
- Canonical source IDs vs accepted v1 IDs 2,072/2,072; identity/time mismatch 0; event-time reversal 0; same-timestamp underlying conflicts 0.
- Bid positive 2,072/2,072; source ask positive 2,071/2,072; one ask is synthetic enrichment.
- 2026-10-13 underlying enrichment 62 rows; orderbook quantities 2,072 rows synthetic; Greeks/IV and some multiplier fields derived/synthetic.
- H0IOCNT0 VTS source path conflicts with official TR capability evidence; source environment unresolved. REAL_PRESERVED means original file provenance, not proof of a live market environment.
- 2026-10-02/14 extra partitions are not auto-accepted; provenance, TR capability and contract identity remain unresolved.
- H0IOCNT0 legacy symbol+BSOP_HOUR duplicate keys are not automatically duplicate observations. Current normalizer includes frame_record_index and related regression tests; no reproducible current source defect was found in this audit.
- Market trade tape is not a broker execution. Broker fill identity remains 0.

### 1-3. Official specification

- KRX Standard KOSPI200 option: KRW 250,000 multiplier; tick 0.01 below 10 premium points and 0.05 at/above 10; monthly second-Thursday expiry and weekly Monday/Thursday listing/expiry rules.
- KRX Mini KOSPI200 option: KRW 50,000 multiplier; tick 0.01 below 3, 0.02 from 3 to below 10, 0.05 at/above 10; monthly second-Thursday expiry.
- Actual per-contract family/symbol/expiry/strike/multiplier still requires same-date authoritative Option Master mapping.
- KIS portal lists futures/options quotes, orderbook, option Master/list, execution notices, order/cancel/history, fee and margin APIs. Public endpoint listings do not establish account entitlement, actual fee schedule, VTS support or response-unit semantics.
- Actual account fees/tax/margin, IV unit/annualization, quote scale, Option Master schema and broker ACK/cancel/late-fill semantics remain PSB_UNVERIFIED.

### 1-4. Assumption audit

| A13 assumption | Actual evidence comparison | Disposition |
|---|---|---|
| 50ms virtual latency | historical WS candidate source-to-receipt lag avg ~0.53-0.60s, max ~8.44s; not broker ACK/fill latency | not a real runtime value |
| one-tick slippage | no broker fill identity | synthetic sensitivity only |
| IV decimal vs percentage points | official unit/schema unresolved | no conversion |
| quote scale | raw layout partly crosswalked; scale/precision unresolved | preserve Decimal raw values |
| orderbook quantity 100 | canonical quantities null; accepted quantities synthetic | not real depth |
| midpoint mark/fill | midpoint is not executable fill evidence | BUY ask / SELL bid conservative replay only |
| fees/tax/margin | S2/S6/S9 fee/reserve values are synthetic fixtures | not operational cost values |
| S9 100,000 multiplier | synthetic fixture only | not a real contract multiplier |
| S9 official open/close | authoritative lineage unresolved | PSB_UNVERIFIED |
| late fill/cancel/retry | no broker order/fill IDs or ACK sequence | synthetic state-machine proof only |

No synthetic assumption was promoted or numerically replaced.

## 3. Strategies — stages 2-4 adjudication

| Strategy | Data sufficiency | Stage 2 | Stage 3 | Stage 4 | Main blocker |
|---|---|---|---|---|---|
| S1 | insufficient | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | verified market source, depth, fills/cost |
| S2 | insufficient | BLOCKED_U17 / PSB_UNVERIFIED | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | U17, IV units/annualization, synchronized event source |
| S3 | insufficient | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | tradable spread identity, basis, cost/margin |
| S4 | insufficient | BLOCKED_DISABLED | BLOCKED_DISABLED | BLOCKED_DISABLED | DISABLED remains; account/position source missing |
| S5 | insufficient | BLOCKED_USER_DECISION | BLOCKED_USER_DECISION | BLOCKED_USER_DECISION | D2-D8 unresolved |
| S6 | insufficient | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | only two accepted dates; synthetic depth; no broker fills |
| S7 | insufficient | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | weekly listed chain, verified fills/cost |
| S8 | insufficient | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | monthly regime coverage, verified fills/cost |
| S9 | insufficient | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | BLOCKED_DATA_INSUFFICIENT | official close/open lineage, fill identity; 100,000 multiplier synthetic only |

No actual-market signal, PnL, drawdown or profitability metrics were produced. A13 synthetic evidence remains plumbing-only and is not mixed into REAL performance metrics. Stage 2-4 are adjudicated as blocked, not passed.

## 4. Stage 5 preparation

Status: DRAFT / NOT AUTHORIZED TO EXECUTE. Preparation covers Option Master/list, option price/orderbook REST, H0IOCNT0 trade, H0IOASP0 orderbook, broker execution notice, order/cancel/history, fee/margin endpoints; raw payload preservation; source/receive timestamps; environment/schema; SHA-256 sidecars and daily manifest; one-contract mock limit; stop conditions for identity, staleness, duplicate/conflicting fill, cancel ambiguity, position reconciliation and hash mismatch. REAL_VTS support and fill fidelity remain unknown. No auth/API/order was used.

## 5. Stage 6 pre-live review

- Continue/reassess after data remediation: S1, S3, S6, S7, S8, S9.
- Hold: S2 until U17 and IV authority are resolved.
- Exclude/keep disabled: S4.
- Hold: S5 until D2-D8 user decision.
- High blockers: no broker fill lineage; source environment/TR conflict; no real depth quantities; official open/close lineage unresolved.
- Medium blockers: IV/quote units, fee/tax/margin/slippage, expiry/calendar/strike mapping, 2026-10-01 sidecar, 54-file inventory delta.
- Independent reviewer required. ChatGPT self-review is not independent; no external review was performed.
- Account capital/risk null/fail-closed. S6 KRW 607,266 and S9 KRW 1,040,500 reserves remain synthetic only.

## 6. Stage 7 gate

No Stage 7 execution or transition until separate written authorization, user-entered account capital/risk, kill-switch rehearsal, legal/tax review and final Go/No-Go. A14 does not authorize account opening, credentials, account query or real orders.

## 7. Final

Stage 1 audit completed with PARTIAL data-quality verdicts. Stages 2-4 are adjudicated BLOCKED for all strategies due insufficient verified real-market inputs. Stage 5 is preparation draft only. Stage 6 review package is ready for independent review. No source defect reproduced; no source/test changes. Overall NOT_READY_FOR_LIVE.

> 실제 체결 품질, 계좌별 한도, 모의투자 동작은 실계좌·인증 없이는 입증되지 않았다. 과거 데이터 재생 결과는 미래 성과를 보장하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.
## 8. A14 repository validation and additional hash notes

- Full pytest: 2,107 passed / 0 failed / 0 skipped (246.50s). Run used Python 3.14, bytecode writing disabled, pytest cache provider disabled. No pytest process remains active.
- py -3.14 -m compileall -q core application: PASS (exit 0).
- git diff --check: PASS (exit 0; only existing LF-to-CRLF advisory warnings for AGENTS.md, README.md and CURRENT_BASELINE_V2.md).
- Accepted Runtime v2 SHA-256: 2026-10-12 c360b12e4c55551542490e73693ca59d42c3eb3135496d310cee7ee9fead62b5; 2026-10-13 331c01e819e9ddd4d0c39e98bf0c9d43b9a82e575743c0c34b74e8178f494cf5. Both match accepted manifest.
- Sampled daily manifests: 2026-10-12/13 raw WS and raw REST/observation payload files matched their listed hashes. Some mutable metadata/sidecar manifest files did not match parent manifest hashes; 2026-10-02 derived observations artifact also mismatched while its Raw file matched. These are manifest/derived-artifact reconciliation items, not proof that Raw originals changed.
- Root HEAD remains d21f6ab3450b58f03627feee05455cef1afd1cf6; Root status count observed 321 before/after A14. Prior records state 211; path-level delta not reconciled. Root was not modified.
- Isolated checkout tracked modifications are exactly AGENTS.md, README.md, docs/CURRENT_BASELINE_V2.md; three new A14 documents are untracked pending explicit commit. Existing 171 untracked artifacts remain preserved.
---

## 9. 2026-12-07 사용자 기준 보정

A14의 기존 BLOCKED 판정은 실제 데이터 기반 결과에만 적용한다. 2~4단계 자체를 중단한다는 의미로 사용하지 않는다. 실계좌 전에는 합성 데이터·합성 수치로 Stage 2 신호/재생, Stage 3 비용/위험, Stage 4 가상 통합 검증을 진행한다. 현재 합성 Stage 2~4는 SYNTHETIC_VALIDATION_PENDING이며, A13 T1-T8 배관 검증을 Stage 2~4 성과 검증 완료로 간주하지 않는다. 세부 실행 기준은 reports/synth/A14_SYNTHETIC_STAGE2_4_CORRECTION_20261207.md 참조. 실제 성과와 합성 결과는 분리하며 NOT_READY_FOR_LIVE 유지.
## 10. 2026-12-07 superseding A14 adjudication

The earlier blanket Stage 2–4 `BLOCKED` table in this 2026-12-06 pre-live audit is superseded by the user's 2026-12-07 correction and the strategy-specific A14 reports. `BLOCKED_*` now applies to the REAL_PRESERVED evidence path or explicit S4/S5 decision gates only. Synthetic Stage 2–4 validation continues and is accepted only within the exact `VALIDATION_ONLY_PASS(scope=...)` stated in each report; it is never merged with REAL_PRESERVED PnL or used to claim profitability.

- S6/S9: `reports/synth/A14_S6_S9_STAGE2_4_REAL_SYNTHETIC_ADJUDICATION_20261207.md`.
- S1/S3/S7/S8: `reports/synth/A14_S1_S3_S7_S8_STAGE2_4_REAL_SYNTHETIC_ADJUDICATION_20261207.md`.
- S2 U17 and synthetic Stage 2–4: `reports/synth/A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.md` and `reports/synth/A14_S2_STAGE2_4_SYNTHETIC_AND_U17_ADJUDICATION_20261207.md`.
- Stage 6 final review and independent-review package: `reports/synth/A14_STAGE6_PRELIVE_FINAL_REVIEW_20261207.md`.

S4 remains `DISABLED`; S5 D2-D8 remains user-decision pending. Stage 5 remains `DRAFT / NOT AUTHORIZED TO EXECUTE`; Stage 7 remains a separate written-approval gate. Overall `NOT_READY_FOR_LIVE`.
