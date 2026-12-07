SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S2 U17 — 보존 IV·Option Master·CALL/PUT 동기화 감사 (2026-12-07)

## 결론

`BLOCKED_U17` 유지. 보존 데이터는 존재하지만, KIS VTS로 표시된 H0IOCNT0와 REST 대상 계약이 서로 다른 계약군이고, Option Master는 세션 후 snapshot이며, CALL/PUT event-time 동기화·IV 단위가 확정되지 않았다. 이는 현재 자료의 출처·계약 정합성 결함이며, 현재 checkout에서 재현된 production source-code defect는 아니다. production code 변경 없음.

## 원본·Master 출처

- 2026-10-12 / 2026-10-13 Raw WS·REST SHA-256은 각각 일별 manifest의 raw 파일 hash와 일치.
- `fo_idx_code_mts` Master archive SHA-256: `f0205b443b0680bcfc93d310a30636d4fa4a08ebc2a63c3742ad59cf38bf557e`; 7,713 raw rows, parser 기준 6,976 option rows (Standard 4,760 / Mini 2,216; Monthly 6,502 / Thursday Weekly 248 / Monday Weekly 226).
- 동일 archive는 2026-10-13/14 manifest에 기록됐지만, fetched_at은 `2026-10-14 00:46:15 KST`. 2026-10-13 alias manifest에는 `market_date`가 없고, 2026-10-14 manifest에만 `market_date=20261014`가 있음. 따라서 2026-10-13 거래 세션 중의 동시점 Master로 인증할 수 없음.
- KIS VTS provenance: run_id `vts-rest-daily-2026-10-12/13`, 파일명 `kis_vts_websocket_raw.jsonl`, REST source `KIS_VTS_REST`. Manifest의 explicit environment field는 없음.

## 계약군 불일치 — 핵심 U17 증거

| 2026-10-13 source | 계약 수 | 월물·side | 행사가 범위 | Master identity |
|---|---:|---|---:|---:|
| REST manifest targets | 26 | 202611 / CALL 13 + PUT 13 | 1030.00–1060.00 | 26/26 code mapped |
| H0IOCNT0 WS | 53 unique symbols / 1,386 records | 202611 Monthly / Standard | 910.00–1020.00 | 1,386/1,386 records mapped |

- REST target symbol ↔ WS symbol overlap: **0/26**.
- Same month + strike + side overlap: **0**.
- Manifest futures-underlying reference: `A05611` Mini F 202611 = 943.18. REST target center = 1045.00; difference = 101.82 points. WS strike range 910–1020 is nearer to 943.18, while REST target range 1030–1060 is disjoint.
- REST target set is labelled `MONTHLY_ATM_PLUS_MINUS_15_POINTS`, but its anchor provenance is not recorded sufficiently to reconcile the 943.18 underlying reference. This is a material target-anchor/chain mismatch; it is not safe to infer which source is correct.

## IV 필드·표본

| Date | H0IOCNT0 records | `hts_ints_vltl` raw range / median | `avrg_vltl` raw range / median | CALL/PUT same-strike IV pairs | exact same HHMMSS |
|---|---:|---:|---:|---:|---:|
| 2026-10-12 | 686 | 33.47–39.16 / 37.62 | 0–9,600 / 704.45 | 13 | 3 |
| 2026-10-13 | 1,386 | 25.60–55.65 / 46.445 | 0–9,033.33 / 62.91 | 23 | 3 |

- Local Track4 adapter maps H0IOCNT0 field index 33 to `hts_ints_vltl`; field index 52 is `avrg_vltl`. The two raw distributions are materially different; do not substitute one for the other.
- Official KIS sample lists both fields separately but the public sample does not specify a numeric unit/annualization for `hts_ints_vltl`. No scaling or percentage/decimal conversion is inferred.
- KIS official sample marks H0IOCNT0 index-option realtime conclusion as **live-account-only; mock unsupported**. H0IOASP0 option realtime quote is also marked live-account-only. Preserved data is VTS-labelled, so its feed capability is in conflict with the official sample. See [KIS official WebSocket sample](https://github.com/koreainvestment/open-trading-api/blob/main/examples_user/domestic_futureoption/domestic_futureoption_functions_ws.py).

## REST IV quality and manifest lineage

| Date | REST rows | `hts_ints_vltl` zero values | missing values | source event-time fields |
|---|---:|---:|---:|---:|
| 2026-10-12 | 4,661 | 125 | 0 | 0 |
| 2026-10-13 | 5,894 | 821 | 0 | 0 |

- REST raw `hts_ints_vltl` medians: 36.9368 (2026-10-12), 46.1149 (2026-10-13). These are raw values only; no scale interpretation.
- REST normalizer marks source time as receipt-time-only / source instant unresolved. `aspr_acpt_hour` source-time field is absent/zero in all audited REST rows.
- 2026-10-12 manifest says REST collector `NOT_STARTED` although REST raw contains 4,661 rows. 2026-10-13 says `RUNNING` at `SESSION_END` with `last_result_count=26` while raw contains 5,894 rows. Collector status and raw-row lineage are not reconciled.

## CALL/PUT time skew sensitivity (diagnostic only)

Current `KISTrack9ATMIVSource` requires exact `call.observed_at == put.observed_at`. The source normalizer marks `BSOP_HOUR` as candidate/unverified; its timezone/event-time semantics are not certified.

| Date | Candidate same-strike pairs | exact HHMMSS | receive gap ≤1s | ≤5s | ≤10s | ≤30s | ≤60s | ≤300s | ≤600s | median / max receive gap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-10-12 | 13 | 3 | 4 | 6 | 7 | 9 | 9 | 12 | 12 | 8.46s / 2,335.07s |
| 2026-10-13 | 23 | 3 | 4 | 8 | 10 | 10 | 13 | 19 | 21 | 41.29s / 3,071.94s |

Receive-gap thresholds are sensitivity counts only, not approved production skew tolerances. Exact HHMMSS matches are not necessarily the target ATM pair, and source timestamp semantics remain unverified. Do not change the production exact-match gate without official timing semantics and a separately approved threshold.

## Root cause classification and required data specification

`BLOCKED_U17` because:

1. VTS-labelled H0IOCNT0 feed conflicts with official KIS live-only capability documentation.
2. REST target contracts and WS stream contracts are disjoint (0 symbol overlap, 0 month/strike/side overlap); target center 1045.00 is 101.82 points from the recorded 943.18 futures-underlying reference.
3. Master snapshot is post-session and 20261013 alias manifest lacks market_date.
4. Exact CALL/PUT event-time matches are sparse (3 of 13 / 3 of 23); source event time and timezone are unverified.
5. REST IV source event time is absent; 125/4,661 and 821/5,894 IV values are zero.
6. Official numeric unit/annualization for `hts_ints_vltl` is not established; `avrg_vltl` is a distinct field and not a substitute.

Required data specification (no collection performed):

- Same-session authoritative Option Master snapshot with explicit `market_date`, SHA and identity rows tied to both REST target symbols and WS subscription symbols.
- Underlying anchor provenance (source code, timestamp, price) used for the 2026-10-13 ATM±15-point target selection; reconcile 943.18 vs 1045.00.
- Officially supported Live H0IOCNT0 source or documented VTS-equivalent capability for the exact same option symbols.
- Certified `BSOP_HOUR` timezone/event-time semantics and an approved CALL/PUT maximum skew.
- Official field definition, numeric unit and annualization for `hts_ints_vltl` and `avrg_vltl`; REST source event timestamp; reconciled collector manifest status/raw row count.

No new API, token, credential, collector, or data collection was used. S2 focused source/freshness/identity regression: **22 passed / 0 failed**. Synthetic Stage 2–4 logic/cost/portfolio validation remains separate; actual U17 remains blocked. Overall `NOT_READY_FOR_LIVE`.

Evidence JSON: `reports/synth/A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.json`.

> 실제 체결 품질, 계좌별 한도, 모의투자 동작은 실계좌·인증 없이는 입증되지 않았다. 과거 데이터 재생 결과는 미래 성과를 보장하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.


## Governing correction ? latest No.2015/2016 (2026-12-07)

- The historical matrix above predates the user's No.2015 decision. S4 is now enabled only in `ISOLATED_SYNTHETIC_VALIDATION`; account/capital gates remain null/closed and shared/default runtime remains excluded. S5 D2-D8 are now user-approved for SYNTHETIC validation only under `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json`.
- These decisions supersede earlier S4 `DISABLED` and S5 `BLOCKED_USER_DECISION` text in this report. They do not resolve REAL_PRESERVED data sufficiency, actual fills, queue depth, account costs/margin, or Stage 5/7 approvals.
- See `reports/synth/A14_FINAL_REMAINING_LIMITATIONS_AND_STAGE5_DRAFT_20261207.md` for the authoritative current S1-S9 matrix and Stage 5 DRAFT.
