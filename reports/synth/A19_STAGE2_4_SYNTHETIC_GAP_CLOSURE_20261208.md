# A19 P2 — Stage 2~4 합성 잔여 검증 판정 (2026-12-08)

## 종합 판정

`PARTIAL / OPEN` — 기존 PASS 항목은 재실행하지 않았다. 새 데이터·가정·전략 활성화는 하지 않았다. 현재 증거로 닫을 수 없는 항목은 명시적으로 OPEN/BLOCKED 상태를 유지한다.

## Stage 2 — 미완료 자연신호 칸

| 전략 | 기존 증거 재확인 | 판정 |
|---|---|---|
| S1 | A8 R2 bounded E2E, 1 signal, 3 entry + 3 close fills, flat | 기존 PASS 재사용. 30 RT 미달 |
| S2 | 2,072-event path에서 4 entry fills 뒤 4 open legs; 별도 U18 stop-close synthetic path 1 completed RT | `BLOCKED_U17`; 1/30 RT. 추가 표본 생성 금지 |
| S3 | 49,140-event 3m artifact 결과 0 signal / 11 unavailable. 기존 `1.err`~`9.err`에서 `VMS_UNDERLYING_SAME_TIMESTAMP_MISMATCH` 확인. 별도 A14 basis model/cost sensitivity는 PASS이나 자연신호 replay를 대체하지 않음 | `BLOCKED_DATASET_TIMESTAMP_CONFLICT` |
| S4 | 49,140-event 3m artifact는 1 non-execution signal, 0 approved/routed/filled. A14 isolated Greeks/hedge 검증은 완료 | `PARTIAL / OPEN`; 격리 범위 유지 |
| S5 | 구형 3m artifact는 3 signals / 2 fills지만 현재 D2-D8 정책과 실행정책 digest가 결속된 증거가 아님. 현재 전략 코드는 `UNAPPROVED_REPLACEMENT_REQUIRED` | `BLOCKED_POLICY_RUNTIME_NOT_APPROVED`; D2-D8 synthetic boundary/cost 증거만 재사용 |
| S6 | 59,475 events / 4 signals / 4 fills, flat | 기존 PASS 재사용. 30 RT 미달 |
| S7 | 6 signals / 8 fills | 기존 PASS 재사용. 30 RT 미달 |
| S8 | NORMAL/HIGH_VOL 각 216 events, 각 2 fills | 기존 PASS 재사용. 30 RT 미달 |
| S9 | 23,332 preserved index observations + synthetic overlay branches, 4 fills per branch | 기존 PASS 재사용. 30 RT 미달 |

S3의 구형 3m 로그는 재현 가능한 자연신호 성공 증거가 아니며, 원본/시나리오를 수정해 맞추지 않았다. S4는 shared/default runtime에 넣지 않는다. S5의 과거 3m fills는 현재 D2-D8 정책의 runtime PASS로 승격하지 않는다.

## Stage 3 — A18 USER_PARAMETERS 민감도

### 기준값과 실제 적용 상태

| 항목 | A18 현재값 | 영향 / 상태 |
|---|---:|---|
| 계좌자본 | `null` | fail-closed, 신규 진입 0 pair; KRW reserve/최대낙폭 환산 불가 |
| pair 최대손실률 | 0.5% | delegated reference only, 운영 risk config 미반영 |
| 동시 총 위험률 | 1.0% | delegated reference only |
| 일 손실 한도 | 1.5% | delegated reference only |
| 주 손실 한도 | 3.0% | delegated reference only |
| 최대 낙폭 중단률 | 10.0% | delegated reference only |
| 증거금 사용률 상한 | 30.0% | delegated reference only |
| 전략별/전체 프리미엄 예산 | 0.5% / 1.0% | delegated reference only |
| 운영 capital/max-loss/daily/weekly/concurrent KRW | `null` | 사용자 실값 미입력, 운영 risk fail-closed |
| margin utilization source values | riskcfg 0.50 / code 0.85 | scope mismatch; 30% delegated value와 임의 통합 금지 |
| global/S2 slippage | 1 tick/leg | reference value; tick KRW 환산·실제 tick schedule 미확인 |
| S2 fee | 1,000 KRW/leg | synthetic profile reference |
| S7 fee | 78 / 13 KRW per contract | C-section reference; 계좌 협의 수수료 아님 |
| S8 / S9 fee | 0 / 0 | 해당 synthetic profile assumptions |
| S1/S3/S4/S5/S6 fee | `null` / `MEASURE_LATER` | 값 생성 금지 |

### ±1단계 민감도 판정

A18 schema에 수치형 `step` 정의가 없다. 따라서 임의의 1bp/1%/KRW step을 만들지 않았다.

| 입력 | -1단계 | 기준 | +1단계 | 진입·reserve·최대낙폭 영향 |
|---|---|---|---|---|
| slippage ticks | 0 tick | 1 tick | 2 ticks | 단위 단계는 기존 1 tick 기준으로만 표시. tick 가치/승수/실계약 비용이 미확정이라 KRW 영향 `MEASURE_LATER`; capital null로 진입은 모든 경우 0 |
| fee | 미정 | S2 1,000/leg, S7 78/13, S8/S9 0, 일부 전략 null | 미정 | A14의 0/125/1,000 synthetic tiers는 기존 stress 범위이지 A18 schema의 단계 정의가 아님. ±1 step 계산 금지 |
| margin cap | 미정 | delegated 30%; riskcfg 50%; code 85% | 미정 | 서로 다른 scope 값이며 step 정의 없음. margin reserve 민감도는 `BLOCKED_PARAMETER_STEP_UNDEFINED` |
| loss limits | 미정 | delegated 0.5/1/1.5/3/10% | 미정 | step 정의 없음. 절대 KRW 손실·최대 DD는 capital null로 계산 불가. `BLOCKED_PARAMETER_STEP_UNDEFINED` |

손실 예산은 형식상 (C\times ratio)이나 (C=null)이므로 절대 금액을 계산하지 않는다. YAML의 delegated ratios는 운영 설정에 적용되지 않았고, 이 값을 바꿔도 운영 gate는 열리지 않는다. A14의 기존 cost/stress 매트릭스(S1/S2/S7/S8 27, S3 486, S4 27, S5 108, S6/S9 12 cases)는 재실행하지 않았다. `MEASURE_LATER`는 유지한다.

**Stage 3 판정: `PARTIAL`** — 기존 합성 민감도는 재사용 가능하나 A18 기준 ±1 step 중 step 정의·자본·실비용이 없는 축은 계산 불가.

## Stage 4 — SYNTHETIC_ACCOUNT / virtual broker

- 기존 sequential synthetic portfolio: 공유 전략 8개(S4 제외), 42 execution IDs, peak reserve 3,997,766 / assumed 5,000,000 KRW, net 314,250 KRW, max DD 303,000 KRW, 종료 flat.
- 이는 `SYNTHETIC_ACCOUNT` ledger 증거다. full StrategyHub natural-signal → risk → virtual order → fill → position 단일 runtime E2E 증거는 아니다(`PLUMBING_ONLY`).
- 기존 U19/OMS restart, late-fill, partial-fill 및 A19 P3 synthetic model evidence를 재사용한다. 닫힌 테스트를 반복하지 않았다.
- S3/S5 자연신호와 단일 runtime 통합 공백은 Stage 2 입력/정책 차단 때문에 남는다. 08:45–15:45 market-day soak는 `BLOCKED_DATA_INSUFFICIENT`.

## 최종 P2 상태

- Stage 2: `PARTIAL / OPEN` (S3 dataset conflict, S4 isolated-only, S5 policy-runtime not approved, S2 U17; 30 RT unmet).
- Stage 3: `PARTIAL` (existing sensitivities reused; A18 ±1 step unavailable where step/capital/cost not defined).
- Stage 4: `VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT)` for existing shared ledger; full natural runtime remains `PLUMBING_ONLY`.
- No source strategy/runtime/operational config/data changed; no new market data collected.
- Account capital null / operational risk fail-closed / new entries 0.
- `NOT_READY_FOR_LIVE`.
