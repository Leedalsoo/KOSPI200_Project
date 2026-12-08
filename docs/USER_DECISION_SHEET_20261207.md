# 사용자 결정 시트 A17 (2026-12-07)

위임값 출처는 USER_DELEGATED_QUANT_CONVENTION이며 사용자 직접 결정이 아니다. 사용자는 언제든 덮어쓸 수 있다. 모든 사용자 입력 칸은 공란으로 둔다. C 측정 200개는 MEASURE_LATER로 유지하며 임의 숫자를 확정하지 않았다.

## 사용자가 우선 확인할 30개 항목
| 항목 | ChatGPT 채택/권고값 | 이유 | 값을 높이거나 낮추면 | 사용자 입력(덮어쓰기) |
|---|---|---|---|---|
| 실제 계좌 자본 (GLOBAL-CAPITAL-KRW) | 사용자 사실 필요 | 실제 자본은 사용자만 아는 값이다. | 값이 커지면 비율에서 계산되는 KRW 한도가 커지고, 작아지면 한도가 줄어든다. | ______ |
| 거래 1건 최대 손실 (GLOBAL-PER-TRADE-RISK-RATIO) | 0.5% C | pair 손실은 통상 범위의 보수 하단으로 제한한다. | 높이면 한 건 손실 허용액이 커지고, 낮추면 진입 가능성이 줄어든다. | ______ |
| 동시 보유 전체 위험 (GLOBAL-MAX-CONCURRENT-RISK-RATIO) | 1.0% C | pair 한도의 두 배로 제한한다. | 높이면 동시 손실이 커지고, 낮추면 동시 보유가 더 제한된다. | ______ |
| 하루 손실 중단 (GLOBAL-DAILY-LOSS-LIMIT-RATIO) | 1.5% C | 1~2% 범위 중 보수값을 택한다. | 높이면 하루 손실을 더 허용하고, 낮추면 더 일찍 중단한다. | ______ |
| 일주일 손실 중단 (GLOBAL-WEEKLY-LOSS-LIMIT-RATIO) | 3.0% C | 3~5% 범위 중 보수값을 택한다. | 높이면 주간 손실을 더 허용하고, 낮추면 더 일찍 중단한다. | ______ |
| 최대 누적 손실/낙폭 중단 (GLOBAL-MAX-TOTAL-LOSS-KRW) | 10.0% C | 제시된 약 10% 기준을 사용한다. | 높이면 더 깊은 낙폭을 허용하고, 낮추면 더 빨리 전체 중단한다. | ______ |
| 증거금 사용 상한 (GLOBAL-MAX-MARGIN-UTILIZATION-RATIO) | 30.0% C | 30~50% 중 보수적인 하단이다. | 높이면 담보 여유가 줄고, 낮추면 거래 가능 수량이 줄어든다. | ______ |
| 전체 옵션 프리미엄 예산 (GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW) | 1.0% C | 동시 위험 한도와 같게 제한한다. | 높이면 프리미엄 노출이 커지고, 낮추면 매수 기회가 줄어든다. | ______ |
| 전략별 옵션 프리미엄 예산 (GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69) | 0.5% C / pair | 전략별 예산을 pair 위험 한도와 맞춘다. | 높이면 전략별 프리미엄 노출이 커지고, 낮추면 진입이 제한된다. | ______ |
| 동시 위험 예산 (GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW) | 1.0% C | 동시 위험 한도를 1.0% C로 둔다. | 높이면 동시 손실 가능액이 커지고, 낮추면 동시 보유가 제한된다. | ______ |
| S6 pair 손실 한도 (S6-MAX-LOSS-KRW) | 0.5% C / pair | 공통 pair 위험 기준을 적용한다. | 높이면 S6 손실 예산이 커지고, 낮추면 진입이 제한된다. | ______ |
| S9 pair 손실 한도 (S9-MAX-LOSS-KRW) | 0.5% C / pair | 공통 pair 위험 기준을 적용한다. | 높이면 S9 손실 예산이 커지고, 낮추면 진입이 제한된다. | ______ |
| 주문 1회 최대 계약 수 (GLOBAL-MAX-ORDER-QTY) | 1계약 | 초기 검증은 최소 주문 단위로 고정한다. | 늘리면 한 주문의 노출이 커진다. | ______ |
| S1 최대 매도 계약 수 (S1-MAX-OPEN-SHORT-CONTRACTS) | 1계약 후보 | 초기 검증에서 누적 매도 수량을 1계약으로 제한한다. | 늘리면 숏 꼬리위험이 커지고, 줄이면 실행이 제한된다. | ______ |
| S1 최대 헤지 계약 수 (S1-MAX-HEDGE-ALLOWED) | 1계약 | 초기 검증에서 헤지 수량도 1계약으로 제한한다. | 늘리면 헤지 과다·증거금 사용이 커질 수 있다. | ______ |
| S5 진입 계약 수 (S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995) | 1계약 | 소액 검증의 고정 수량 원칙을 적용한다. | 늘리면 노출이 커진다. | ______ |
| S5 미니선물 수량 (S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996) | 1계약 | 초기 검증은 1계약부터 시작한다. | 늘리면 hedge ratio와 손익 변동이 커진다. | ______ |
| S8 고변동 PUT 수량 (S8-HIGH-VOL-PUT-QTY) | 1계약 | CALL/PUT leg 수량을 1계약으로 맞춘다. | 2계약 이상이면 leg 노출 비대칭이 커진다. | ______ |
| S3 추가 진입 수량 (S3-SIZE-UP-QUANTITY) | 1계약 | 초기 검증에서 size-up을 1계약으로 제한한다. | 늘리면 손실과 체결 영향이 커진다. | ______ |
| S7 이익 되돌림 허용폭 (S7-TRAILING-DRAWDOWN) | 10% | manifest 주입값 20%보다 보수적으로 줄이는 권고다. | 높이면 이익을 더 반환하고, 낮추면 노이즈 청산이 늘 수 있다. | ______ |
| S9 진입 기준 시각 (S9-ENTRY-TIME) | 15:00 KST | 기존 S9 코드와 결정 기록의 유효 시각을 따른다. | 늦추면 마감 전 시간이 짧아지고, 앞당기면 노출 시간이 길어진다. | ______ |
| S3 실시간 청산 Z값 (S3-RUNTIME-Z-EXIT-THRESHOLD) | 0.2 | 현재 runtime 사양과 검증값을 유지한다. | 높이면 더 강한 평균회귀를 기다리고, 낮추면 더 일찍 청산한다. | ______ |
| S3 격리 합성 청산 Z값 (S3-VALIDATION-CONVERGENCE-EXIT-ABS-Z) | 0.5 | 독립 Virtual 검증 모델의 현재 기준을 유지한다. | runtime 0.2와 scope·단위를 합치면 안 된다. | ______ |
| S2 프리미엄 손절 (S2-STOP-LOSS-RATIO) | -30% | 제시된 25~50% 범위 안의 기존값을 유지한다. | 손절폭을 키우면 더 큰 손실을 허용하고, 줄이면 더 일찍 청산한다. | ______ |
| S8 각 leg 손절 (S8-PER-LEG-STOP-RATIO) | 50% | 제시된 범위 상단의 기존 검증값을 유지한다. | 손절폭을 키우면 손실 허용액이 커진다. | ______ |
| S3 실제 왕복 수수료 (S3-BASE-ROUND-TRIP-COST) | 실제값 미확정 | 현재 10,000원은 합성 비용 가정이며 실제 수수료는 확인되지 않았다. | 실제 수수료가 높으면 최소 이익 기준도 높아져야 한다. | ______ |
| S6 증거금 포함 여부 (S6-MARGIN-INCLUDED) | 실제값 미확정 | 실제 계약 증거금 포함 여부를 확인해야 한다. | 증거금을 누락하면 필요한 자본과 위험을 과소평가할 수 있다. | ______ |
| 위험 엔진 증거금 상한 (GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966) | 30% | 현재 85%는 제시 범위를 벗어나므로 30% 후보를 둔다. | 높이면 담보 여유가 줄며 이번 작업에서는 적용하지 않는다. | ______ |
| S6 timeout 분할 방식 (S6-TIMEOUT-SPLIT) | per_order (기존 사용자 결정) | No.1953의 사용자 validation-only 결정을 보존한다. | shared_elapsed로 바꾸면 주문별 대기시간 의미가 달라져 재검증이 필요하다. | ______ |
| S7 실제 주문 timeout (S7-TRACK7-ORDER-TIMEOUT-SECONDS) | 실제값 미확정 | 브로커 ACK·체결 지연이 측정되지 않아 숫자를 정하지 않는다. | 너무 짧으면 정상 체결을 취소하고, 너무 길면 위험 노출이 지속될 수 있다. | ______ |

## 위험 한도와 합성 자본 참고
| 기준 | 비율 | SYNTHETIC_ACCOUNT 5,000,000원 가정 시 참고액 |
|---|---:|---:|
| pair 손실 | 0.5% | 25,000원 |
| 동시 위험 | 1.0% | 50,000원 |
| 일 손실 | 1.5% | 75,000원 |
| 주 손실 | 3.0% | 150,000원 |
| 최대 낙폭 | 10.0% | 500,000원 |
| 증거금 사용률 | 30.0% | 1,500,000원 |

5,000,000원은 A14 합성 계정 비교용 가정일 뿐 실제 계좌 자본이 아니다. 실제 자본·수수료·증거금은 사용자가 제공하기 전까지 운영값에 입력하지 않는다.

### 필요 자본 환산
필요 자본 = reserve ÷ 적용 위험 비율. 아래 값은 합성 reserve의 참고치다.
| Reserve 대상 | Reserve (원) | 자본 0.5% 기준 | 자본 1.0% 기준 | 자본 1.5% 기준 | 자본 3.0% 기준 | 자본 10.0% 기준 |
|---|---:|---:|---:|---:|---:|---:|
| S6 pair reserve | 607,266 | 121,453,200 | 60,726,600 | 40,484,400 | 20,242,200 | 6,072,660 |
| S9 pair reserve | 1,040,500 | 208,100,000 | 104,050,000 | 69,366,667 | 34,683,334 | 10,405,000 |
| S6+S9 hypothetical concurrent reserve | 1,647,766 | 329,553,200 | 164,776,600 | 109,851,067 | 54,925,534 | 16,477,660 |
| A14 synthetic portfolio peak reserve | 3,997,766 | 799,553,200 | 399,776,600 | 266,517,734 | 133,258,867 | 39,977,660 |

### 동시 운용 제한
- S6→S9는 기존 사용자 결정에 따라 전략별 순차 격리 검증이며 동시 ���행 승인이 아니다.
- S6+S9 가상 reserve 1,647,766원은 5백만원 합성 계정의 동시 위험 예산 50,000원을 32.96배 초과한다.
- A14 합성 포트폴리오 peak reserve 3,997,766원은 같은 예산을 79.96배 초과한다.

## S1~S9 결정 요약
- S1: short/hedge 수량 1계약 후보, step 2.5pt·offset 7.5pt·DTE 4 유지
- S2: -30% 손절, 2회/일·15분 cooldown·기존 trailing tier 유지; bare-class null fail-closed
- S3: runtime Z 2/0.2/3.5, 300 evaluation ticks 유지; Virtual 0.5/60분은 별도 scope
- S4: 기본 런타임 비활성 유지
- S5: 1계약 후보; D2-D8은 기존 validation-only 승인 범위 유지
- S6: 1계약, 0.5% pair 위험, per_order는 No.1953의 사용자 validation-only 결정
- S7: trailing drawdown 10% 권고; manifest 20%와 OPEN_MISMATCH 유지
- S8: CALL/PUT 각 1계약 후보, 50% leg stop, 2x activation, 0.85 retain 유지; margin 30% 후보
- S9: 15:00 KST 권고, ±1.00% opening move spec 유지, 기본 런타임 비활성

## 262개 위임 결정 전체
| ID | 전략 | A/B | 현재값 | 분류 | 채택값 | 출처 | 근거 | 한계 | 사용자 입력 |
|---|---|---|---:|---|---:|---|---|---|---|
| S1-ENABLED | S1 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S1-SHORT-STEP-POINTS | S1 | B | 2.5 | KEEP_CURRENT | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S1-SHORT-OFFSET-POINTS | S1 | B | 7.5 | NO_CONVENTION_KEEP_SPEC | 7.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S1-MAX-OPEN-SHORT-CONTRACTS | S1 | B | 10 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S1-SHORT-QUANTITY-PER-CROSSING | S1 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S1-DTE-CUTOFF | S1 | B | 4.0 | KEEP_CURRENT | 4.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-ENABLED | S2 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S2-ENTRY-QUANTITY | S2 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S2-MAX-DAILY-ENTRIES | S2 | B | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S2-COOLDOWN | S2 | B | PT15M | KEEP_CURRENT | PT15M | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-STOP-LOSS-RATIO | S2 | A | -0.30 | KEEP_CURRENT | -0.30 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S2-LOW-VOL-THRESHOLD-RATIO | S2 | B | 0.85 | KEEP_CURRENT | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-WIDE-SHORT-OFFSET | S2 | B | 10.0 | NO_CONVENTION_KEEP_SPEC | 10.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-WIDE-LONG-OFFSET | S2 | B | 5.0 | NO_CONVENTION_KEEP_SPEC | 5.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-NARROW-SHORT-OFFSET | S2 | B | 7.5 | NO_CONVENTION_KEEP_SPEC | 7.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-NARROW-LONG-OFFSET | S2 | B | 2.5 | NO_CONVENTION_KEEP_SPEC | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-TRAILING-TIER-MID | S2 | B | 0.50 | NO_CONVENTION_KEEP_SPEC | 0.50 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-TRAILING-TIER-HIGH | S2 | B | 1.0 | NO_CONVENTION_KEEP_SPEC | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-TRAILING-RETAIN-LOW-PNL | S2 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-TRAILING-RETAIN-MID-PNL | S2 | B | 0.88 | NO_CONVENTION_KEEP_SPEC | 0.88 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-TRAILING-RETAIN-HIGH-PNL | S2 | B | 0.90 | NO_CONVENTION_KEEP_SPEC | 0.90 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-OBI-NEUTRAL-THRESHOLD | S2 | B | 0.5 | KEEP_CURRENT | 0.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-BASIS-MIN-THRESHOLD | S2 | B | 0.3 | KEEP_CURRENT | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-POC-DISTANCE-THRESHOLD | S2 | B | 1.0 | KEEP_CURRENT | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-ENABLED | S3 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S3-Z-ENTRY-THRESHOLD | S3 | B | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 현재 진입 Z 기준은 통상 약 2 부근이며 기존 전략 검증값을 유지한다. | 분포 변화·표본 부족에 따라 신호 품질은 달라진다. | ______ |
| S3-RUNTIME-Z-EXIT-THRESHOLD | S3 | B | 0.2 | KEEP_CURRENT | 0.2 | USER_DELEGATED_QUANT_CONVENTION | 실행 코드의 청산 Z=0.2는 기존 런타임 기준으로 유지한다. | 별도 합성 Virtual 모델의 0.5는 단위·범위가 달라 자동 통합하지 않는다. | ______ |
| S3-Z-STOP-LOSS-THRESHOLD | S3 | A | 3.5 | KEEP_CURRENT | 3.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S3-MIN-REQUIRED-PROFIT | S3 | B | 15000 | NO_CONVENTION_KEEP_SPEC | 15000 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-BASE-ROUND-TRIP-COST | S3 | B | 10000 | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 현재 10,000원은 합성 왕복비용 가정이며 실제 거래소·브로커 수수료표가 확인되지 않았다. | 실제 수수료 입력 전 손익·최소 이익 기준을 실거래 비용으로 해석하지 않는다. | ______ |
| S4-ENABLED | S4 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S4-EQUITY-THRESHOLD | S4 | B | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S5-ENABLED | S5 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S5-Z-THRESHOLD | S5 | B | 1.5 | KEEP_CURRENT | 1.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S5-ENTRY-QUANTITY | S5 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S5-MINI-FUTURES-QUANTITY | S5 | A | 5 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S5-MAX-OPEN-EVALUATIONS | S5 | B | 30 | KEEP_CURRENT | 30 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S6-ENABLED | S6 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S6-INSURANCE-QTY | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S7-ENABLED | S7 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S7-INSURANCE-QTY | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S7-STRIKE-OFFSET | S7 | B | 12.5 | NO_CONVENTION_KEEP_SPEC | 12.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S7-TRAILING-DRAWDOWN | S7 | B | 0.20 | DECIDE_NOW | 0.1 | USER_DELEGATED_QUANT_CONVENTION | 이익 활성화 후 되돌림 허용폭은 manifest 주입값 20%보다 작은 10%를 권고해 이익 반환을 줄인다. | 10%는 조기 청산·노이즈 청산을 늘릴 수 있으며 manifest 20%와 불일치는 그대로 남긴다. | ______ |
| S8-ENABLED | S8 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S8-PROFIT-TARGET | S8 | B | 300000 | NO_CONVENTION_KEEP_SPEC | 300000 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-DTE-ENTRY | S8 | B | 15 | KEEP_CURRENT | 15 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S8-MIN-BUDGET | S8 | A | 200000 | KEEP_CURRENT | 200000 | USER_DELEGATED_QUANT_CONVENTION | S8 최소 예산은 전략 사양/합성 검증 기준값으로 현행을 유지한다. | 실제 계좌 자본·옵션 프리미엄·증거금이 아니며 운영 예산 승인으로 해석하지 않는다. | ______ |
| S8-BASE-CALL-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S8-TAKE-PROFIT-RETAIN-RATIO | S8 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-MACRO-HEDGE-MARGIN-LIMIT | S8 | A | 0.85 | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | S8 증거금 상한 85%는 보수 범위를 벗어나므로 30% 후보로 낮춘다. | 실제 담보 확인 전 운영 적용하지 않는다. | ______ |
| S8-EXPIRY-HOLD-DTE-CUTOFF | S8 | B | 4 | KEEP_CURRENT | 4 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S9-ENABLED | S9 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S9-ENTRY-TIME | S9 | B | 15:10 | NO_CONVENTION_KEEP_SPEC | 15:00 KST | USER_DELEGATED_QUANT_CONVENTION | S9 독립 정책, 실행 코드 및 기존 결정 No.1661이 15:00을 사용하므로 유효 실행 기준을 유지한다. | manifest legacy 15:10은 OPEN_MISMATCH로 남기며 이번 작업에서 manifest를 수정하지 않는다. | ______ |
| GLOBAL-CONFIGURED-CAPITAL-KRW | GLOBAL | A | 50000000 | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계좌 자본은 사용자만 아는 사실이므로 위임으로 추정하거나 5천만원 기본값을 실자본으로 사용하지 않는다. | 사용자 자본 확인 전 운영 capital 및 금액 한도는 null/fail-closed로 유지한다. | ______ |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW | GLOBAL | A | 2500000 | DECIDE_NOW | 1.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 전체 옵션 프리미엄 예산은 동시 위험 한도와 같은 1.0% C로 제한한다. | 실제 C 입력 전 KRW 금액은 산출하거나 운영값으로 쓰지 않는다. | ______ |
| GLOBAL-MAX-TOTAL-LOSS-KRW | GLOBAL | A | 2500000 | DECIDE_NOW | 10.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 최대 낙폭 중단은 제시된 약 10% 기준을 채택한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. | ______ |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO | GLOBAL | A | 0.50 | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 증거금 사용률은 30~50% 범위의 보수 하단 30% C로 정한다. | 실제 계약별 증거금 산식은 확인되지 않았다. | ______ |
| GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW | GLOBAL | A | 2500000 | DECIDE_NOW | 1.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 동시 위험 예산은 1.0% C로 제한한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. | ______ |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69 | GLOBAL | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | 전략별 프리미엄 예산은 pair 위험 한도와 같은 0.5% C로 둔다. | 숏옵션 꼬리위험은 프리미엄 예산만으로 제한되지 않는다. | ______ |
| GLOBAL-MAX-LOSS-KRW | GLOBAL | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | pair당 최대 손실 예산은 보수적인 0.5% C로 둔다. | 실제 손실 분포·갭·체결 비용은 검증되지 않았다. | ______ |
| GLOBAL-MAX-CONCURRENT-POSITIONS | GLOBAL | A | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S1-ENABLED-OPTION-HEDGE-RISK-V1-72 | S1 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S1-MAX-GROSS-PREMIUM-OUTLAY-KRW | S1 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S1 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S1-MAX-LOSS-KRW | S1 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S1 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S1-MAX-CONCURRENT-POSITIONS | S1 | A | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S2-ENABLED-OPTION-HEDGE-RISK-V1-76 | S2 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S2-MAX-GROSS-PREMIUM-OUTLAY-KRW | S2 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S2 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S2-MAX-LOSS-KRW | S2 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S2 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S2-MAX-CONCURRENT-POSITIONS | S2 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S3-ENABLED-OPTION-HEDGE-RISK-V1-80 | S3 | B | false | KEEP_CURRENT | false | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S3-MAX-GROSS-PREMIUM-OUTLAY-KRW | S3 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S3는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S3-MAX-LOSS-KRW | S3 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S3는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S3-MAX-CONCURRENT-POSITIONS | S3 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S3는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S4-ENABLED-OPTION-HEDGE-RISK-V1-84 | S4 | B | false | KEEP_CURRENT | false | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S4-MAX-GROSS-PREMIUM-OUTLAY-KRW | S4 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S4는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S4-MAX-LOSS-KRW | S4 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S4는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S4-MAX-CONCURRENT-POSITIONS | S4 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S4는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S5-ENABLED-OPTION-HEDGE-RISK-V1-88 | S5 | B | false | KEEP_CURRENT | false | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S5-MAX-GROSS-PREMIUM-OUTLAY-KRW | S5 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S5는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S5-MAX-LOSS-KRW | S5 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S5는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S5-MAX-CONCURRENT-POSITIONS | S5 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S5는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. | ______ |
| S6-ENABLED-OPTION-HEDGE-RISK-V1-92 | S6 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S6-MAX-GROSS-PREMIUM-OUTLAY-KRW | S6 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S6 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S6-MAX-LOSS-KRW | S6 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S6 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S6-MAX-CONCURRENT-POSITIONS | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S7-ENABLED-OPTION-HEDGE-RISK-V1-96 | S7 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S7-MAX-GROSS-PREMIUM-OUTLAY-KRW | S7 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S7 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S7-MAX-LOSS-KRW | S7 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S7 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S7-MAX-CONCURRENT-POSITIONS | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S8-ENABLED-OPTION-HEDGE-RISK-V1-100 | S8 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S8-MAX-GROSS-PREMIUM-OUTLAY-KRW | S8 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S8 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S8-MAX-LOSS-KRW | S8 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S8 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S8-MAX-CONCURRENT-POSITIONS | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S9-ENABLED-OPTION-HEDGE-RISK-V1-104 | S9 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S9-MAX-GROSS-PREMIUM-OUTLAY-KRW | S9 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S9 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S9-MAX-LOSS-KRW | S9 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S9 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. | ______ |
| S9-MAX-CONCURRENT-POSITIONS | S9 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| GLOBAL-FAIL-CLOSED-ON-MISSING-IDENTITY-QUOTE-OR-RISK-CALCULATION | GLOBAL | A | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | 필수 식별·호가·위험 계산 누락 시 차단하는 안전 동작을 유지한다. | 정상 데이터에서의 주문 품질은 별도 검증이 필요하다. | ______ |
| GLOBAL-CAPITAL-KRW | GLOBAL | A | null | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계좌 자본은 사용자만 아는 사실이므로 위임으로 추정하거나 5천만원 기본값을 실자본으로 사용하지 않는다. | 사용자 자본 확인 전 운영 capital 및 금액 한도는 null/fail-closed로 유지한다. | ______ |
| GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118 | GLOBAL | A | null | DECIDE_NOW | 10.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | A13 최대 손실 가정은 최대 낙폭 중단 10% C로 표현한다. | 운영 설정의 KRW 값은 null/fail-closed로 유지한다. | ______ |
| GLOBAL-DAILY-RISK-KRW | GLOBAL | A | null | DECIDE_NOW | 1.5% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 일 위험 한도는 1.5% C로 통일한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. | ______ |
| GLOBAL-WEEKLY-RISK-KRW | GLOBAL | A | null | DECIDE_NOW | 3.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 주 위험 한도는 3.0% C로 통일한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. | ______ |
| GLOBAL-CONCURRENT-RISK-KRW | GLOBAL | A | null | DECIDE_NOW | 1.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 동시 위험 한도는 1.0% C로 통일한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. | ______ |
| S6-MARGIN-INCLUDED | S6 | A | false | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계약별 증거금·담보 포함 여부는 계좌와 상품 조건 확인이 필요하다. | 합성 margin 가정은 실계좌 증거금으로 승격하지 않는다. | ______ |
| S1-PROVISIONAL-BASE-QTY-PER-LEG | S1 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S1-PROVISIONAL-SHORT-STEP-PT | S1 | B | 2.5 | KEEP_CURRENT | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S1-PROVISIONAL-SHORT-OFFSET-PT | S1 | B | 7.5 | NO_CONVENTION_KEEP_SPEC | 7.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S1-PROVISIONAL-TOTAL-SHORT-CAP | S1 | B | 10 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S1-HEDGE-TRIGGER-DISTANCE-PT | S1 | B | null | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. | ______ |
| S3-ENTRY-ABS-Z | S3 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 진입 Z 기준은 통상 약 2 부근이며 기존 전략 검증값을 유지한다. | 분포 변화·표본 부족에 따라 신호 품질은 달라진다. | ______ |
| S3-VALIDATION-CONVERGENCE-EXIT-ABS-Z | S3 | B | 0.5 | NO_CONVENTION_KEEP_SPEC | 0.5 | USER_DELEGATED_QUANT_CONVENTION | 격리 합성 Virtual 검증의 청산 Z=0.5는 해당 모델 사양으로 보존한다. | 실행 런타임의 Z=0.2와 다른 scope이며 동일 설정으로 취급하지 않는다. | ______ |
| S3-STOP-ABS-Z | S3 | B | 3.5 | KEEP_CURRENT | 3.5 | USER_DELEGATED_QUANT_CONVENTION | 현재 손절 Z 기준은 통상 3~3.5 부근의 보수 경계로 유지한다. | 분포·공적분 관계 변화에 대한 별도 안정성 검증이 필요하다. | ______ |
| S3-VALIDATION-MAX-HOLD-MINUTES | S3 | B | 60 | KEEP_CURRENT | 60 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S7-QUANTITY-PER-LEG | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S7-TRAILING-RETAIN-RATIO | S7 | B | 0.8 | NO_CONVENTION_KEEP_SPEC | 0.8 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S7-SYNTHETIC-BUDGET-KRW | S7 | A | 3300000 | KEEP_CURRENT | 3300000 | USER_DELEGATED_QUANT_CONVENTION | 합성 검증 예산은 기존 시나리오 재현성을 위해 그대로 둔다. | 합성 예산은 실제 계좌 자본·손실 한도가 아니다. | ______ |
| S8-NORMAL-CALL-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S8-NORMAL-PUT-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S8-HIGH-VOL-CALL-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S8-HIGH-VOL-PUT-QTY | S8 | A | 2 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S8-TRAILING-RETAIN-RATIO | S8 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-DTE-ENTRY-MINIMUM | S8 | B | 10 | KEEP_CURRENT | 10 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S8-SYNTHETIC-BUDGET-KRW | S8 | A | 2300000 | KEEP_CURRENT | 2300000 | USER_DELEGATED_QUANT_CONVENTION | 합성 검증 예산은 기존 시나리오 재현성을 위해 그대로 둔다. | 합성 예산은 실제 계좌 자본·손실 한도가 아니다. | ______ |
| GLOBAL-MAX-ORDER-QTY | GLOBAL | A | 50 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966 | GLOBAL | A | Decimal('0.85') | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 현재 85%는 제시 범위를 벗어나므로 30% 후보를 둔다. | 코드 기본값은 변경하지 않고 후보로만 기록한다. | ______ |
| S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969 | S2 | A | None | KEEP_CURRENT | null | USER_DELEGATED_QUANT_CONVENTION | bare class 기본값 None은 fail-closed로 유지하고 표준 registry 인스턴스에는 manifest -0.30이 주입된다. | bare class와 registry 인스턴스의 범위 차이를 자동 정렬하지 않으며 기본 활성화 승인이 아니다. | ______ |
| S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971 | S2 | B | None | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. | ______ |
| S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974 | S1 | B | Decimal('2.5') | KEEP_CURRENT | Decimal('2.5') | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975 | S1 | B | Decimal('7.5') | NO_CONVENTION_KEEP_SPEC | Decimal('7.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976 | S1 | B | 10 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S1-MAX-HEDGE-ALLOWED | S1 | A | 20 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978 | S2 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979 | S2 | B | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980 | S2 | A | None | KEEP_CURRENT | null | USER_DELEGATED_QUANT_CONVENTION | bare class 기본값 None은 fail-closed로 유지하고 표준 registry 인스턴스에는 manifest -0.30이 주입된다. | bare class와 registry 인스턴스의 범위 차이를 자동 정렬하지 않으며 기본 활성화 승인이 아니다. | ______ |
| S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981 | S2 | B | 0.85 | KEEP_CURRENT | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982 | S2 | B | Decimal('10.0') | NO_CONVENTION_KEEP_SPEC | Decimal('10.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983 | S2 | B | Decimal('5.0') | NO_CONVENTION_KEEP_SPEC | Decimal('5.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984 | S2 | B | Decimal('7.5') | NO_CONVENTION_KEEP_SPEC | Decimal('7.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985 | S2 | B | Decimal('2.5') | NO_CONVENTION_KEEP_SPEC | Decimal('2.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987 | S2 | B | None | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. | ______ |
| S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988 | S2 | B | Decimal('0.5') | KEEP_CURRENT | Decimal('0.5') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989 | S2 | B | Decimal('0.3') | KEEP_CURRENT | Decimal('0.3') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990 | S2 | B | Decimal('1.0') | KEEP_CURRENT | Decimal('1.0') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-RETRY-INTERVAL-SECONDS | S2 | B | None | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. | ______ |
| S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994 | S4 | B | Decimal('0') | KEEP_CURRENT | Decimal('0') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995 | S5 | A | 2 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996 | S5 | A | 5 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S5-EXIT-PROPOSAL-QUANTITY | S5 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998 | S5 | B | Decimal('1.5') | KEEP_CURRENT | Decimal('1.5') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000 | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S6-ORDER-TIMEOUT-SECONDS | S6 | B | 600 | KEEP_CURRENT | 600 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT | S6 | B | False | KEEP_CURRENT | False | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003 | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004 | S7 | B | Decimal('12.5') | NO_CONVENTION_KEEP_SPEC | Decimal('12.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005 | S8 | A | None | KEEP_CURRENT | None | USER_DELEGATED_QUANT_CONVENTION | S8 최소 예산은 전략 사양/합성 검증 기준값으로 현행을 유지한다. | 실제 계좌 자본·옵션 프리미엄·증거금이 아니며 운영 예산 승인으로 해석하지 않는다. | ______ |
| S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008 | S8 | B | Decimal('0.85') | NO_CONVENTION_KEEP_SPEC | Decimal('0.85') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009 | S8 | A | Decimal('0.85') | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | S8 코드 기본값도 30% 후보로 정렬한다. | manifest·코드 기본값은 이번 작업에서 수정하지 않는다. | ______ |
| S9-ENTRY-EVALUATION-TIME | S9 | B | time(15, 0) | KEEP_CURRENT | time(15, 0) | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014 | S9 | B | Decimal('0.01') | NO_CONVENTION_KEEP_SPEC | Decimal('0.01') | USER_DELEGATED_QUANT_CONVENTION | S9 오프닝 쇼크 경계 ±1.00%는 전략 고유 사양을 유지한다. | 일반 퀀트 경험칙만으로 최적 경계를 도출할 수 없다. | ______ |
| S6-INSURANCE-QTY-S6-ENGINE-1018 | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019 | S7 | B | Decimal('12.5') | NO_CONVENTION_KEEP_SPEC | Decimal('12.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S7-TRACK7-ORDER-TIMEOUT-SECONDS | S7 | B | None | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 브로커 ACK·체결 지연 특성이 측정되지 않아 timeout 값을 통상값만으로 확정하지 않는다. | 실제 실행 품질 측정 전 null/fail-closed를 유지한다. | ______ |
| GLOBAL-PER-TRADE-RISK-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.005 | USER_DELEGATED_QUANT_CONVENTION | pair당 손실 한도는 통상 범위의 보수 하단 0.5% C로 정한다. | 수익성·실제 손실분포를 보증하지 않는다. | ______ |
| GLOBAL-DAILY-LOSS-LIMIT-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.015 | USER_DELEGATED_QUANT_CONVENTION | 일 손실 한도는 1~2% 범위의 보수값 1.5% C로 정한다. | 갭·체결 미끄러짐으로 중단선을 넘을 수 있다. | ______ |
| GLOBAL-WEEKLY-LOSS-LIMIT-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.03 | USER_DELEGATED_QUANT_CONVENTION | 주 손실 한도는 3~5% 범위의 보수값 3.0% C로 정한다. | 주간 손실 회복을 보장하지 않는다. | ______ |
| GLOBAL-MAX-CONCURRENT-RISK-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.01 | USER_DELEGATED_QUANT_CONVENTION | 동시 위험은 pair 한도의 두 배인 1.0% C로 제한한다. | 포지션 간 손실 상관은 실측되지 않았다. | ______ |
| GLOBAL-MAX-ORDER-QUANTITY | GLOBAL | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| GLOBAL-MAX-DAILY-LOSS | GLOBAL | A | 0.0 | KEEP_CURRENT | 0.0 | USER_DELEGATED_QUANT_CONVENTION | 0/false는 현재 비활성·fail-closed 경계를 보존한다. | 활성화나 한도 해제의 근거로 해석하지 않는다. | ______ |
| GLOBAL-MAX-POSITION-QUANTITY | GLOBAL | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. | ______ |
| S3-RUNTIME-ENABLED | S3 | B | False | KEEP_CURRENT | False | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. | ______ |
| S3-CAPITAL-GATE-MIN | S3 | A | None | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계좌 자본은 사용자만 아는 사실이므로 위임으로 추정하거나 5천만원 기본값을 실자본으로 사용하지 않는다. | 사용자 자본 확인 전 운영 capital 및 금액 한도는 null/fail-closed로 유지한다. | ______ |
| S3-RISK-LIMITS-AVAILABLE | S3 | A | False | KEEP_CURRENT | False | USER_DELEGATED_QUANT_CONVENTION | 0/false는 현재 비활성·fail-closed 경계를 보존한다. | 활성화나 한도 해제의 근거로 해석하지 않는다. | ______ |
| S3-Z-ENTRY-CODE | S3 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 진입 Z 기준은 통상 약 2 부근이며 기존 전략 검증값을 유지한다. | 분포 변화·표본 부족에 따라 신호 품질은 달라진다. | ______ |
| S3-Z-EXIT-CODE | S3 | B | 0.2 | KEEP_CURRENT | 0.2 | USER_DELEGATED_QUANT_CONVENTION | 실행 코드의 청산 Z=0.2는 기존 런타임 기준으로 유지한다. | 별도 합성 Virtual 모델의 0.5는 단위·범위가 달라 자동 통합하지 않는다. | ______ |
| S3-Z-STOP-CODE | S3 | A | 3.5 | KEEP_CURRENT | 3.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. | ______ |
| S3-MAX-HOLDING-TICKS-CODE | S3 | B | 300 | KEEP_CURRENT | 300 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-MIN-REQUIRED-PROFIT-CODE | S3 | B | 15000.0 | NO_CONVENTION_KEEP_SPEC | 15000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S6-TIMEOUT-SPLIT | S6 | B | None | KEEP_CURRENT | per_order | USER_DIRECT_DECISION | 사용자가 No.1953에서 S6 validation-only 후보로 timeout_split=per_order를 직접 채택했다. | 이전 사용자 결정은 S6 validation-only/synthetic 범위에만 적용되며 Live 운영 승인이 아니다. | ______ |
| S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE | S6 | B | True | KEEP_CURRENT | True | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S7-TRAILING-DRAWDOWN-CODE | S7 | B | Decimal('0.10') | KEEP_CURRENT | 0.10 | USER_DELEGATED_QUANT_CONVENTION | 코드 기본 0.10은 보수적 되돌림 제한으로 유지한다. | manifest 주입값 0.20과의 불일치는 해결된 것이 아니다. | ______ |
| S7-PER-LEG-STOP-MULTIPLE | S7 | B | Decimal('0.50') | KEEP_CURRENT | Decimal('0.50') | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE | S7 | B | Decimal('2.0') | NO_CONVENTION_KEEP_SPEC | Decimal('2.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-VOLUME-ZSCORE-MAX | S2 | B | 3.0 | NO_CONVENTION_KEEP_SPEC | 3.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S2-U16-ADDITIONAL-RETRY-LIMIT | S2 | B | 3 | KEEP_CURRENT | 3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S2-U16-REPAIR-DEADLINE | S2 | B | 120 | KEEP_CURRENT | 120 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S3-HIGH-VOL-ENTRY-Z-FLOOR | S3 | B | 2.2 | NO_CONVENTION_KEEP_SPEC | 2.2 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-HIGH-VOL-ENTRY-Z-MULTIPLIER | S3 | B | 1.2 | NO_CONVENTION_KEEP_SPEC | 1.2 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER | S3 | B | 1.5 | NO_CONVENTION_KEEP_SPEC | 1.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-EXTREME-MOVE-BLOCK-SENTINEL | S3 | B | 999.0 | NO_CONVENTION_KEEP_SPEC | 999.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER | S3 | B | 3.0 | NO_CONVENTION_KEEP_SPEC | 3.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-GAP-ENTRY-Z-FLOOR | S3 | B | 2.0 | NO_CONVENTION_KEEP_SPEC | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-GAP-ENTRY-Z-MULTIPLIER | S3 | B | 1.1 | NO_CONVENTION_KEEP_SPEC | 1.1 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-GAP-MIN-PROFIT-MULTIPLIER | S3 | B | 1.3 | NO_CONVENTION_KEEP_SPEC | 1.3 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-NORMAL-ENTRY-Z-FLOOR | S3 | B | 1.5 | NO_CONVENTION_KEEP_SPEC | 1.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-SIZE-UP-QUANTITY | S3 | A | 2 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. | ______ |
| S3-SIZE-UP-Z-THRESHOLD | S3 | B | 2.5 | KEEP_CURRENT | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-REENTRY-Z-DISTANCE-BLOCK | S3 | B | 0.8 | KEEP_CURRENT | 0.8 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S3-GROSS-PROFIT-CAPTURE-RATIO | S3 | B | 0.8 | NO_CONVENTION_KEEP_SPEC | 0.8 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-TRAILING-PROFIT-ACTIVATION-KRW | S3 | B | 30000.0 | NO_CONVENTION_KEEP_SPEC | 30000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-TRAILING-RATIO-2X-THRESHOLD | S3 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-TRAILING-RATIO-1-3X-THRESHOLD | S3 | B | 1.3 | KEEP_CURRENT | 1.3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-TRAILING-RETAIN-2X | S3 | B | 0.90 | NO_CONVENTION_KEEP_SPEC | 0.90 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-TRAILING-RETAIN-1-3X | S3 | B | 0.88 | NO_CONVENTION_KEEP_SPEC | 0.88 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-TRAILING-RETAIN-BASE | S3 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-COOLDOWN-NORMAL-EXIT | S3 | B | 20 | KEEP_CURRENT | 20 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-COOLDOWN-STOP-EXIT | S3 | B | 40 | KEEP_CURRENT | 40 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-MINIMUM-NET-EXIT-KRW | S3 | B | -5000.0 | KEEP_CURRENT | -5000.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S3-HIGH-VOL-PROFIT-BYPASS-KRW | S3 | B | 10000.0 | NO_CONVENTION_KEEP_SPEC | 10000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S3-GAP-PROFIT-BYPASS-KRW | S3 | B | 5000.0 | NO_CONVENTION_KEEP_SPEC | 5000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-BASECAMP-LOW-VOL-RATIO | S4 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-BASECAMP-HIGH-VOL-RATIO | S4 | B | 1.30 | NO_CONVENTION_KEEP_SPEC | 1.30 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-BASECAMP-STRIKE-OFFSET | S4 | B | 2.5 | NO_CONVENTION_KEEP_SPEC | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-TRAILING-PROFIT-ACTIVATION-KRW | S4 | B | 30000 | NO_CONVENTION_KEEP_SPEC | 30000 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-TRAILING-RATIO-2X-THRESHOLD | S4 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S4-TRAILING-RATIO-1-3X-THRESHOLD | S4 | B | 1.3 | KEEP_CURRENT | 1.3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S4-TRAILING-RETAIN-2X | S4 | B | 0.90 | NO_CONVENTION_KEEP_SPEC | 0.90 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-TRAILING-RETAIN-1-3X | S4 | B | 0.88 | NO_CONVENTION_KEEP_SPEC | 0.88 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S4-TRAILING-RETAIN-BASE | S4 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-INTRADAY-GAP-WINDOW | S5 | B | 30 | NO_CONVENTION_KEEP_SPEC | 30 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-MINIMUM-GAP-POINTS | S5 | B | 1.0 | NO_CONVENTION_KEEP_SPEC | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-EXPECTED-MOVE-MULTIPLIER | S5 | B | 1.1 | NO_CONVENTION_KEEP_SPEC | 1.1 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-MAXIMUM-ABS-Z-SCORE | S5 | B | 4.0 | KEEP_CURRENT | 4.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S5-TRAILING-TARGET-FLOOR | S5 | B | 0.3 | NO_CONVENTION_KEEP_SPEC | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-TRAILING-REVERSAL-FLOOR | S5 | B | 0.1 | NO_CONVENTION_KEEP_SPEC | 0.1 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-PROFIT-RATIO-FULL-SCALE | S5 | B | 1.0 | NO_CONVENTION_KEEP_SPEC | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-PROFIT-RATIO-REDUCED-SCALE | S5 | B | 0.3 | NO_CONVENTION_KEEP_SPEC | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-TRAILING-SCALE-FULL | S5 | B | 0.67 | NO_CONVENTION_KEEP_SPEC | 0.67 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-TRAILING-SCALE-REDUCED | S5 | B | 0.80 | NO_CONVENTION_KEEP_SPEC | 0.80 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S5-OPTION-CLOSE-MIN-OPEN-TICKS | S5 | B | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S6-TAKE-PROFIT-ACTIVATION-MULTIPLE | S6 | B | Decimal('2.0') | NO_CONVENTION_KEEP_SPEC | Decimal('2.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S6-TRAILING-RETAIN-RATIO | S6 | B | Decimal('0.90') | NO_CONVENTION_KEEP_SPEC | Decimal('0.90') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S7-CALL-FOLLOWUP-TIMEOUT-MINUTES | S7 | B | 10 | KEEP_CURRENT | 10 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S7-ENTRY-CUTOFF-TIME | S7 | B | 15:00:00 | KEEP_CURRENT | 15:00:00 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S7-ENTRY-CUTOFF-TIME-SECOND | S7 | B | 15:00:00 | KEEP_CURRENT | 15:00:00 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S7-EXPIRY-CLOSE-TIME | S7 | B | 1510 | KEEP_CURRENT | 1510 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S7-VOLATILITY-ENTRY-MULTIPLIER | S7 | B | Decimal('1.3') | NO_CONVENTION_KEEP_SPEC | Decimal('1.3') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-PER-LEG-STOP-RATIO | S8 | B | Decimal('0.50') | KEEP_CURRENT | Decimal('0.50') | USER_DELEGATED_QUANT_CONVENTION | 현재 프리미엄 손절폭은 통상 25~50% 범위 안이므로 그대로 둔다. | 시장 갭·유동성으로 실제 손실이 설정 비율을 초과할 수 있다. | ______ |
| S8-TRAILING-ACTIVATION-MULTIPLE | S8 | B | Decimal('2.0') | NO_CONVENTION_KEEP_SPEC | Decimal('2.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| S8-RETRY-LIMIT | S8 | B | 3 | KEEP_CURRENT | 3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S8-RETRY-CONFIRMATION-TIMEOUT | S8 | B | 600 | KEEP_CURRENT | 600 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS | S3 | B | 10 | NO_CONVENTION_KEEP_SPEC | 10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-RETURN-WINDOW | GLOBAL | B | 60 | NO_CONVENTION_KEEP_SPEC | 60 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-BASELINE-WINDOW | GLOBAL | B | 240 | NO_CONVENTION_KEEP_SPEC | 240 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-MINIMUM-RETURN-WINDOW | GLOBAL | B | 10 | NO_CONVENTION_KEEP_SPEC | 10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE | GLOBAL | B | 0.08 | NO_CONVENTION_KEEP_SPEC | 0.08 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-CRASH-MOVE | GLOBAL | B | 0.02 | NO_CONVENTION_KEEP_SPEC | 0.02 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-CRASH-VOL-RATIO | GLOBAL | B | 2.5 | NO_CONVENTION_KEEP_SPEC | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-HIGH-VOL-RATIO | GLOBAL | B | 1.4 | NO_CONVENTION_KEEP_SPEC | 1.4 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-FLASH-MOVE-RATIO | GLOBAL | B | 0.005 | KEEP_CURRENT | 0.005 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| GLOBAL-MARKET-STRESS-VOL-SCALE | GLOBAL | B | 2.0 | NO_CONVENTION_KEEP_SPEC | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-STRESS-VOL-WEIGHT | GLOBAL | B | 0.65 | NO_CONVENTION_KEEP_SPEC | 0.65 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-STRESS-DD-SCALE | GLOBAL | B | 0.10 | NO_CONVENTION_KEEP_SPEC | 0.10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-STRESS-DD-WEIGHT | GLOBAL | B | 0.25 | NO_CONVENTION_KEEP_SPEC | 0.25 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-MARKET-STRESS-FLASH-WEIGHT | GLOBAL | B | 0.10 | NO_CONVENTION_KEEP_SPEC | 0.10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-SESSION-OPEN | GLOBAL | B | time(9, 0) | KEEP_CURRENT | time(9, 0) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| GLOBAL-SESSION-STABILIZATION-END | GLOBAL | B | time(9, 5) | KEEP_CURRENT | time(9, 5) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| GLOBAL-SESSION-ENTRY-WINDOW-END | GLOBAL | B | time(9, 30) | NO_CONVENTION_KEEP_SPEC | time(9, 30) | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. | ______ |
| GLOBAL-SESSION-LIMIT-CUTOFF | GLOBAL | B | time(15, 0) | KEEP_CURRENT | time(15, 0) | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| GLOBAL-SESSION-MARKET-CUTOFF | GLOBAL | B | time(15, 15) | KEEP_CURRENT | time(15, 15) | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |
| GLOBAL-SESSION-PENDING-CANCEL-END | GLOBAL | B | time(15, 20) | KEEP_CURRENT | time(15, 20) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| GLOBAL-SESSION-CLOSE | GLOBAL | B | time(15, 30) | KEEP_CURRENT | time(15, 30) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. | ______ |
| S6-TAKE-PROFIT-SUPPRESSION-TIME | S6 | B | 15:12:00 | KEEP_CURRENT | 15:12:00 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. | ______ |

## 위임 범위 밖 — 사용자 사실 확인 필요
- 실제 계좌 자본, 실제 수수료표, 실제 증거금·담보 조건, 실제 브로커 ACK/체결 지연은 ChatGPT가 추정하지 않는다.
- 확인 전까지 계좌 자본·위험 한도 KRW 운영 설정은 null/fail-closed로 유지한다.
- 위임값은 경험칙에 따른 제안이며 수익성·안전 보증이 아니다.

## A19 — 사용자 결정 대기 항목 (2026-12-08)

- 이번 A19에서는 계좌 자본, 운영 위험 한도, 계좌별 수수료·세금·증거금 값을 채우지 않았다. 모두 사용자 실제 사실 확인 전 공란/null 유지.
- 실데이터 수집 승인, 독립 검토자, S4 기본 런타임 편입 여부, S9 진입 시각(15:10 vs 15:00), S7 trailing drawdown(0.20 vs direct default 0.10)은 미결정으로 유지.
- 독립 검토는 DEFERRED_BY_USER이며 Zone R 진입 전 필수 조건. A19는 실계좌·Stage 5·Stage 7을 승인하지 않는다.
- 상세: docs/A19_PRELIVE_FINAL_PREPARATION_REPORT_20261208.md.
