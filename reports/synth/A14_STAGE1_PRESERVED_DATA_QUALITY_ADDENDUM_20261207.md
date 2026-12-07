SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 Stage 1 — 보존 데이터 품질 보강 및 S6/S9 호가 진단 (2026-12-07)

## 범위 및 안전

- 기준: `origin/Project200` live HEAD `f22d2db1a17c62dafbf84b6a9bb65ed132db279e`.
- 격리 checkout에서 실행. Root `KOSPI200_Project` 및 `Q25_A8_R10`는 read-only 입력으로만 사용.
- KIS/KRX API, 인증·토큰·`.env`, REAL_VTS 주문, 계좌 조회, 신규 수집, collector, scheduler, 운영 설정 변경 없음.
- 원본 Raw/Canonical/Master/manifest의 복사·수정·삭제 없음. `operational_config_mutated=false`, 계좌 자본·위험 `null/fail-closed`, 신규 pair 0.
- 라벨: 원본 파일은 `REAL_PRESERVED`; market environment가 확정되지 않은 KIS VTS 경로는 실제 시장 성과 자료로 승격하지 않음. 합성 체결·가상 PnL은 별도 `SYNTHETIC`으로 유지.

## 1-1. 보존 데이터 인벤토리

| 종류 | 기간·표본 | 정합성·SHA | 등급 / 용도 |
|---|---|---|---|
| WS Raw H0IOCNT0 | 6개 날짜, 235,466 frames / 352,065 parsed records / 129 symbols | 6/6 daily manifest SHA 일치; source-to-receive lag median 582ms, p90 990ms, max 8.439s | PARTIAL — VTS/TR capability conflict, BSOP_HOUR official semantics unverified |
| WS Raw H0IOASP0 | 2026-10-01, 323 frames / 18 symbols | raw SHA `efee6e6e…941ea83`; daily manifest SHA `c378814a…701232d`; 5 bid/ask levels | PARTIAL — raw HHMMSS is candidate only; no certified event time |
| REST Raw | 12 trading dates, 47,174 rows / 52 symbols | daily manifest raw SHA 12/12; source time 46,971 valid, 203 missing/000000; lag median 27.430s, p90 197.322s, max 2,067.471s | PARTIAL — substantial stale/missing source-time tail |
| Option Master | 33 manifest files; 32 verified archive hashes; 31 valid daily snapshots; 42 expiry caches | 1 legacy alias manifest lacks market_date; expiry cache 42/42 bound Master code/side/strike/series-expiry matches | PARTIAL — 2026-10-12/13 identity corroboration uses 2026-10-14 post-date Master, not same-day Master |
| KRX reference | 2026-10-08 monthly KOSPI200 reference: 14,288 rows / 7,144 unique ISU codes | 7,144 derived KIS short-code crosswalk; 129/129 WS symbols crosswalk; 0 identity conflicts in audited scope | PARTIAL — identity corroboration only; no account tradability or live multiplier proof |
| Canonical / Accepted Runtime v2 | 2026-10-12: 686; 2026-10-13: 1,386; total 2,072 rows / 1,596 timestamp groups | source observation ID to accepted source ID 2,072/2,072; derived/synthetic fields remain | PARTIAL — not all fields are original market observations |
| Broker Execution | accepted/Canonical broker order/fill/execution identities: 0 | H0IOCNT0 is public market trade data, not account execution; 18 FRESH52 executions are synthetic linkage fixtures | UNUSABLE for broker-fill proof |
| OrderBook depth | 2026-10-01 raw H0IOASP0 323 five-level snapshots / 18 contracts; canonical quantity 2,072 rows null; accepted quantities synthetic | FRESH56: price equal 671 / different 2,535; quantity equal 2,085 / different 1,145; FRESH57 all-three consensus bid 7/323, ask 1/323 | PARTIAL for raw snapshot observation; UNUSABLE for certified fillability/queue proof |
| Calendar / official close-open | preserved reference fragments; no complete same-date official open/close lineage for S9 | expiry/holiday/tradability mapping incomplete | PARTIAL / PSB_UNVERIFIED |

전체 Root data tree는 10,712 files / 20,830,286,826 bytes. 과거 No.1534 inventory 10,766 files / 20,975,258,623 bytes 대비 54 files / 144,971,797 bytes 차이는 path-level baseline이 없어 삭제로 단정하지 않음. Delta reconciliation OPEN.

## 1-2. 정합성·시간·체결 품질

- FRESH52 2026-10-01: 18/18 contract identity, 18/18 quote-to-orderbook lineage. Quote는 같은 H0IOASP0 payload에서 유도된 top-of-book이며 독립 Quote feed가 아님. Quote source time 18/18 누락. 18 execution rows는 synthetic fill fixtures.
- FRESH53: same-symbol nearest-prior REST anchor 323/323 (exact 19, prior 304, future-only 0); REST anchor age median 206s, p90 593s, max 908s. Time fields are candidates, not certified common event time.
- FRESH54: H0IOCNT0 nearest-prior trade anchor 323/323; age median 304s, p90 1,834s, max 7,342s. H0IOCNT0 is market tape, never broker fill.
- FRESH56: 3,230 per-level price comparisons — 671 equal, 2,535 different, 4 both-empty, 20 one-empty; quantities 2,085 equal / 1,145 different. Preserve differences; no arbitrary freshness threshold or forced reconciliation.
- FRESH57: REST/Trade/WS all-three consensus 7/323 bids and 1/323 asks. This shows limited point-in-time agreement, not automatic corruption.
- H0IOCNT0 source path/TR capability conflict remains unresolved. Source environment is not promoted to verified live market.

## 1-2 추가 — S6/S9 관련 CALL/PUT 호가 snapshot

Read-only runner: `verification/run_a14_preserved_orderbook_pair_diagnostic_20261207.py`.

Input: preserved 2026-10-01 H0IOASP0 Raw (SHA-256 `efee6e6e101c6aa2fa63a2c8b4408e56bc824ba1ea7dd271d547bf3dd941ea83`) and FRESH51 contract crosswalk (SHA-256 `4c07a3ce13ccd0b57e5c718bda25f676c7856a6f272a5d710b8493cf7b193ec1`).

- Same month/strike CALL+PUT candidate pairs: 5.
- Pair receive-time gap: 0.000788s to 5.276256s. No freshness cutoff applied.
- Best-level ask/bid quantity was at least one contract per leg in 5/5 pairs.
- Hypothetical long-pair entry at ask1 and immediate liquidation at bid1 produced cross-spread cost 1.55–2.60 option points; median 2.40 points.
- No multiplier, fee, tax, margin, fill, signal, PnL or drawdown was calculated.
- These are `REAL_PRESERVED` observed price/quantity inputs from a KIS VTS path with unverified market-environment provenance. The hypothetical entry/exit is a quote diagnostic, not a broker execution or strategy replay.

Evidence JSON: `reports/synth/A14_S6_S9_PRESERVED_ORDERBOOK_PAIR_DIAGNOSTIC_20261207.json`.

## 1-3. 공개 규격 대조

- KRX Standard KOSPI200 option multiplier 250,000 KRW/point; premium below 10 tick 0.01, at/above 10 tick 0.05.
- KRX Mini KOSPI200 option multiplier 50,000 KRW/point; premium below 3 tick 0.01, 3–below 10 tick 0.02, at/above 10 tick 0.05.
- Monthly expiry second Thursday; weekly listing/expiry calendar requires exact date/product-family row match.
- Contract-level KIS product family, official multiplier, tick, tradability and exact listed identity are not established by the current preserved VTS payload/crosswalk alone. Account fee/tax/margin and KIS IV/quote units remain `PSB_UNVERIFIED`.
- S9 100,000 multiplier remains synthetic fixture only.

## 1-4. A13 assumptions comparison

| Assumption | Preserved evidence | Disposition |
|---|---|---|
| 50ms latency | H0IOCNT0 receive lag median ~582ms, p90 ~990ms, max ~8.44s; REST lag median ~27.43s | not a live runtime latency value; broker ACK/fill latency unknown |
| 1-tick slippage | snapshot pair spread 1.55–2.60 points; no broker fills | do not promote 1 tick; use separate adverse sensitivity only |
| IV decimal vs percentage points | official KIS schema/unit unresolved | no conversion |
| Quote scale | raw values preserved; official scale/precision not independently confirmed | keep raw Decimal |
| OrderBook qty 100 | actual raw top five quantities exist only in limited VTS snapshot; canonical quantities null and accepted qty synthetic | no blanket depth=100 assumption |
| Midpoint fill | no broker fill evidence; observed top-of-book is limited | no midpoint fill; hypothetical buys at ask / sells at bid only |
| Fees/tax/margin | actual account schedule unavailable | synthetic sensitivity only; not operational costs |
| Late-fill/cancel/retry | broker order/fill identity and ACK sequence absent | synthetic state-machine evidence only |

No A13 assumption was promoted to an operational value.

## Strategy data sufficiency

| Strategy | Required actual inputs | Preserved actual sufficiency | Actual Stage 2–4 status | Synthetic validation status |
|---|---|---|---|---|
| S1 | option quote/depth, underlying, IV/Greeks, hedge/fill lineage | 부족 | BLOCKED_DATA_INSUFFICIENT | A14 synthetic replay/cost/portfolio evidence; validation-only |
| S2 | synchronized CALL/PUT IV, exact Master identity, official IV basis | 부족 | BLOCKED_U17 / PSB_UNVERIFIED | synthetic logic/runtime tests; U17 official basis unresolved |
| S3 | spread legs, underlying/futures basis, depth, margin/cost | 부족 | BLOCKED_DATA_INSUFFICIENT | A14 synthetic basis PnL/cost sensitivity; validation-only |
| S4 | Greeks, hedge leg, account position/lot lifecycle | 부족 | BLOCKED_DISABLED | isolated Greeks/hedge harness only; operational DISABLED |
| S5 | official previous close/open, gap inputs, option quotes | 부족 | BLOCKED_USER_DECISION | D2-D8 assumed-synthetic boundaries only; no user decision inferred |
| S6 | exact option pair, quote/depth, underlying/regime, fees/fills | 부족 | BLOCKED_DATA_INSUFFICIENT | A10 natural-signal synthetic path + A14 risk/cost/shared-ledger evidence; validation-only |
| S7 | weekly expiry chain, quote/depth, underlying/IV, costs | 부족 | BLOCKED_DATA_INSUFFICIENT | A14 synthetic cost and portfolio evidence; validation-only |
| S8 | monthly chain, regime data, quote/depth, costs | 부족 | BLOCKED_DATA_INSUFFICIENT | A14 synthetic cost and portfolio evidence; validation-only |
| S9 | official previous close/next open, paired options, exact Master, fill/cost | 부족 | BLOCKED_DATA_INSUFFICIENT | A10 branch replay + A14 synthetic risk/shared-ledger evidence; validation-only |

`BLOCKED_DATA_INSUFFICIENT` above applies only to REAL_PRESERVED Stage 2–4. It does not stop synthetic validation. Synthetic results are never combined with REAL_PRESERVED metrics.

## Next-stage pre-registered acceptance criteria

These criteria are fixed before the next formal Stage 2–4 run; exploratory snapshot diagnostic above is not a pass/fail performance test.

1. Stage 2 actual replay: only `USABLE` REAL_PRESERVED inputs; exact contract/expiry/side/strike identity; KST-aware monotonic event sequence; conservative ask/bid execution; insufficient depth means unfilled. Require at least 30 completed round trips per strategy before publishing a PnL distribution; below 30, `PSB_UNVERIFIED(표본 부족)`. Synthetic-only runs use `SYNTHETIC:` and cannot support actual performance conclusions.
2. Stage 3: official account fee/tax/margin only when sourced; otherwise keep them `PSB_UNVERIFIED` and run separately labelled 0/1/2-tick adverse slippage plus low/base/high fee sensitivity. Report quantiles, worst segment, max drawdown and reserve breaches; no mean-only verdict.
3. Stage 4: `SYNTHETIC_ACCOUNT` only; default held; require zero duplicate execution IDs, deterministic FAST/DETAILED parity, no orphan orders/positions, final flat or explicitly reconciled state, restart/idempotency pass, no operational setting mutation.
4. No parameter retuning on evaluation period. If historical tuning boundaries cannot be separated, mark `PSB_UNVERIFIED(과최적화 미배제)`.

## Stage 1 conclusion

`VALIDATION_ONLY_PASS(scope=A14-preserved-data-inventory-and-read-only-orderbook-snapshot-audit)`. This is a data inventory/quality result only, not `REAL_DATA_PASS`, not a strategy profitability conclusion and not proof of actual execution quality. Actual strategy data sufficiency remains 부족 for S1–S9. Continue synthetic validation under separate provenance. Overall `NOT_READY_FOR_LIVE`.

> 실제 체결 품질, 계좌별 한도, 모의투자 동작은 실계좌·인증 없이는 입증되지 않았다. 과거 데이터 재생 결과는 미래 성과를 보장하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.

## Final regression and validation-runner source fix (2026-12-07)

- Full pytest: **2,130 passed / 0 failed / 0 errors / 0 skipped** (241.37s), executed once after stopping overlapping pytest processes.
- Initial parallel pytest attempt produced SQLite file-lock setup errors and one non-reproducible S9 concurrency failure. After terminating the overlapping pytest processes, the S9 concurrency test passed alone (1/1), U19 reconciler tests passed (62/62), and X2 admission tests passed (3/3).
- The full suite also exposed literal trailing `\\n` syntax defects in the existing A14 S3 and S5 validation runners. Reproduced by pytest import/compile, fixed both runner source files, and reran their existing tests: **9 passed**. This was a validation-runner syntax defect, not a strategy/runtime source defect.
- `py -3.14 -m compileall -q core application verification`: PASS.
- `git diff --check`: PASS.
- No production strategy/runtime source changed. Root checkout remains at `d21f6ab3450b58f03627feee05455cef1afd1cf6`, status count 211; preserved without modification.

## S2 U17 preserved IV/identity/synchronization audit — 2026-12-07

- Detailed report: `reports/synth/A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.md`; evidence JSON: `reports/synth/A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.json`.
- 2026-10-13 REST target set: 26 contracts, 13 CALL + 13 PUT, 202611 monthly, strikes 1030–1060. H0IOCNT0 WS: 53 symbols / 1,386 records, strikes 910–1020. Both map to the preserved post-session Master, but exact symbol overlap = 0 and month/strike/side overlap = 0.
- Recorded Mini F 202611 underlying reference A05611 = 943.18; REST target center = 1045.00, gap 101.82 points. The target set is labelled ATM±15 points, but the anchor provenance is not reconciled.
- The 20261013/14 KIS master archive is identical SHA but fetched 2026-10-14 00:46 KST; 20261013 alias manifest has no market_date. It is not a same-session Master proof.
- H0IOCNT0 has 13/23 same-strike CALL/PUT IV pairs; only 3 pairs per date share exact HHMMSS. Receive-gap threshold counts are diagnostic only; no production skew tolerance changed. REST IV has 125/4,661 and 821/5,894 zero values, with no source event timestamp. 20261012 REST manifest says NOT_STARTED despite raw rows; 20261013 says RUNNING at SESSION_END.
- Official KIS sample marks H0IOCNT0 and H0IOASP0 as live-account-only / mock unsupported and lists `hts_ints_vltl` and `avrg_vltl` separately. Preserved stream is VTS-labelled; numeric IV unit remains unverified. Do not substitute `avrg_vltl` or scale values by inference.
- `BLOCKED_U17` retained. Missing data spec: same-session authoritative Master; reconciled underlying anchor/target chain; supported Live or documented VTS feed for same symbols; certified BSOP_HOUR timezone/event-time semantics and approved CALL/PUT skew; official numeric unit/annualization for both IV fields; REST source event time and manifest reconciliation.
- S2 focused source/freshness/identity tests: 22 passed / 0 failed. No production code defect reproduced; no production source changed. Synthetic S2 cost/portfolio evidence remains separate. Overall `NOT_READY_FOR_LIVE`.

## A14 S2 Stage 2–4 synthetic execution update — 2026-12-07

- Detailed report: `reports/synth/A14_S2_STAGE2_4_SYNTHETIC_AND_U17_ADJUDICATION_20261207.md` (JSON + SHA-256 sidecars).
- REAL_PRESERVED: S2 Stage 2 `BLOCKED_U17`; Stage 3/4 `BLOCKED_DATA_INSUFFICIENT`. No real market PnL or signal accuracy is claimed.
- Synthetic full replay: 2,072 events, 1 signal, 4/4 entry fills, 0 rejects, no natural exit, 4 open legs at exhaustion; synthetic unrealized/net mark -787,500 KRW. This is not a completed trade or realized PnL.
- Isolated U18 stop-close path: 87 events, 1 entry + 1 stop-close signal, 8/8 fills, 0 rejects, final flat; synthetic realized PnL -3,575,000 KRW. Deterministic position-aware stress quote is not an observed market quote; adverse discrete price shock caused loss overshoot beyond the test-only -0.40 stop trigger. No loss-cap guarantee.
- Stage 3 S2 cost envelope: 27 combinations; max synthetic round-trip cost 20,000 KRW. Stage 4 S1-S9 shared ledger remains 8 active strategies (S4 skipped), peak reserve 3,997,766/5,000,000 KRW, gross 330,000, cost 15,750, net 314,250, max DD 303,000, 42 execution IDs, flat end. Synthetic only.
- A14 sample gate: 30 completed round trips. S2 has one synthetic stop-close scenario; full replay has zero completed round trips. `PSB_UNVERIFIED(표본 부족)`, no profitability conclusion.
- Focused S2 tests: 51 + 36 = 87 passed, 0 failed, 0 skipped. No production source defect reproduced; no production source change.
- U17 blockers and required data specification remain in `A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.md`.
- Safety unchanged: no API/auth/collection/REAL_VTS/live orders; `operational_config_mutated=false`; actual account capital/risk null; 0 new pairs; S4 `DISABLED`; S5 D2-D8 user decision pending; overall `NOT_READY_FOR_LIVE`.

## A14 Stage 6 pre-live final review — 2026-12-07

- Final review: `reports/synth/A14_STAGE6_PRELIVE_FINAL_REVIEW_20261207.md` and JSON/SHA-256.
- Strategy matrix adjudicates REAL_PRESERVED and SYNTHETIC separately for S1-S9. REAL actual-data paths remain BLOCKED/PSB_UNVERIFIED where evidence is insufficient; bounded synthetic Stage 2–4 scopes are VALIDATION_ONLY_PASS only within each report.
- S2 U17 remains BLOCKED_U17; S4 stays DISABLED; S5 D2-D8 remains user-decision pending. S4/S5 decision cards are in the Stage 6 report.
- High/Medium/Low defect register, unresolved assumptions, independent-review package and reproduction commands are recorded. ChatGPT self-review is not independent; no external review has been performed.
- Stage 5 remains `DRAFT / NOT AUTHORIZED TO EXECUTE`; Stage 7 remains a separate written-approval gate and was not executed.
- Safety unchanged: no API/auth/new collection/REAL_VTS/live orders/scheduler; `operational_config_mutated=false`; account capital/risk null; 0 new pairs; overall `NOT_READY_FOR_LIVE`.
- Earlier blanket Stage 2–4 BLOCKED statements in the 2026-12-06 audit are superseded for synthetic validation by the 2026-12-07 strategy-specific reports; real-data blockers remain in force.

- Final A14 validation: pytest 2,130 passed / 0 failed / 0 errors / 0 skipped (249.28s); compileall PASS; git diff --check PASS. Stage 6 review package: reports/synth/A14_STAGE6_PRELIVE_FINAL_REVIEW_20261207.md.


## Governing correction ? latest No.2015/2016 (2026-12-07)

- The historical matrix above predates the user's No.2015 decision. S4 is now enabled only in `ISOLATED_SYNTHETIC_VALIDATION`; account/capital gates remain null/closed and shared/default runtime remains excluded. S5 D2-D8 are now user-approved for SYNTHETIC validation only under `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json`.
- These decisions supersede earlier S4 `DISABLED` and S5 `BLOCKED_USER_DECISION` text in this report. They do not resolve REAL_PRESERVED data sufficiency, actual fills, queue depth, account costs/margin, or Stage 5/7 approvals.
- See `reports/synth/A14_FINAL_REMAINING_LIMITATIONS_AND_STAGE5_DRAFT_20261207.md` for the authoritative current S1-S9 matrix and Stage 5 DRAFT.
