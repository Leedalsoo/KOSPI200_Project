# A17 위임 결정 변경 후보 (2026-12-07)

- 출처 라벨: USER_DELEGATED_QUANT_CONVENTION; 결정자: CHATGPT_DELEGATED
- 상태: 후보만 기록. 운영 설정·strategy-manifest·risk config·기존 validation-only 파일은 수정하지 않았다.
- A16 C 측정 200개는 MEASURE_LATER로 유지했으며 실제 지연·슬리피지·호가 잔량·체결비용은 확정하지 않았다.
- 공식 계약 승수 250,000/50,000, 틱 및 만기 규칙은 공식 기준 유지이며 변경 후보에서 제외했다.
- 변경 후보 41개; 재검증은 후보를 실제 적용하지 않았으므로 수행하지 않았다.

## 위험 비율 채택
| 항목 | 채택 기준 |
|---|---:|
| pair 최대 손실 | 0.5% C |
| 동시 위험 | 1.0% C |
| 일 손실 | 1.5% C |
| 주 손실 | 3.0% C |
| 최대 낙폭 | 10.0% C |
| 증거금 사용률 | 30.0% C |
| 전략별 옵션 프리미엄 | 0.5% C |
| 전체 동시 옵션 프리미엄 | 1.0% C |

## 변경 후보 전체
| ID | 현재 | 제안 | 사유 | 영향 범위 | 재검증 |
|---|---:|---:|---|---|---|
| S1-MAX-OPEN-SHORT-CONTRACTS | 10 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S1 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S5-MINI-FUTURES-QUANTITY | 5 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S5 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S7-TRAILING-DRAWDOWN | 0.20 | 0.1 | 이익 활성화 후 되돌림 허용폭은 manifest 주입값 20%보다 작은 10%를 권고해 이익 반환을 줄인다. | S7 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S8-MACRO-HEDGE-MARGIN-LIMIT | 0.85 | 0.3 | S8 증거금 상한 85%는 보수 범위를 벗어나므로 30% 후보로 낮춘다. | S8 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S9-ENTRY-TIME | 15:10 | 15:00 KST | S9 독립 정책, 실행 코드 및 기존 결정 No.1661이 15:00을 사용하므로 유효 실행 기준을 유지한다. | S9 focused regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW | 2500000 | 1.0% × 실제 계좌 자본 C | 전체 옵션 프리미엄 예산은 동시 위험 한도와 같은 1.0% C로 제한한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-TOTAL-LOSS-KRW | 2500000 | 10.0% × 실제 계좌 자본 C | 최대 낙폭 중단은 제시된 약 10% 기준을 채택한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO | 0.50 | 0.3 | 증거금 사용률은 30~50% 범위의 보수 하단 30% C로 정한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW | 2500000 | 1.0% × 실제 계좌 자본 C | 동시 위험 예산은 1.0% C로 제한한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69 | 500000 | 0.5% × 실제 계좌 자본 C / pair | 전략별 프리미엄 예산은 pair 위험 한도와 같은 0.5% C로 둔다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-LOSS-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | pair당 최대 손실 예산은 보수적인 0.5% C로 둔다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-GROSS-PREMIUM-OUTLAY-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S1 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | S1 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-LOSS-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S1 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | S1 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S2-MAX-GROSS-PREMIUM-OUTLAY-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S2 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | S2 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S2-MAX-LOSS-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S2 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | S2 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S6-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S6 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | S6 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S6-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S6 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | S6 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S7-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S7 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | S7 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S7-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S7 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | S7 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S8-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S8 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | S8 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S8-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S8 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | S8 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S9-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S9 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | S9 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S9-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S9 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | S9 focused regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118 | null | 10.0% × 실제 계좌 자본 C | A13 최대 손실 가정은 최대 낙폭 중단 10% C로 표현한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-DAILY-RISK-KRW | null | 1.5% × 실제 계좌 자본 C | 일 위험 한도는 1.5% C로 통일한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-WEEKLY-RISK-KRW | null | 3.0% × 실제 계좌 자본 C | 주 위험 한도는 3.0% C로 통일한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-CONCURRENT-RISK-KRW | null | 1.0% × 실제 계좌 자본 C | 동시 위험 한도는 1.0% C로 통일한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| S1-PROVISIONAL-TOTAL-SHORT-CAP | 10 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S1 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S8-HIGH-VOL-PUT-QTY | 2 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S8 focused regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-ORDER-QTY | 50 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966 | Decimal('0.85') | 0.3 | 현재 85%는 제시 범위를 벗어나므로 30% 후보를 둔다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976 | 10 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S1 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-HEDGE-ALLOWED | 20 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S1 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995 | 2 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S5 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996 | 5 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S5 focused regression | NOT_RUN_CANDIDATE_ONLY |
| S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009 | Decimal('0.85') | 0.3 | S8 코드 기본값도 30% 후보로 정렬한다. | S8 focused regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-PER-TRADE-RISK-RATIO | None | 0.005 | pair당 손실 한도는 통상 범위의 보수 하단 0.5% C로 정한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-DAILY-LOSS-LIMIT-RATIO | None | 0.015 | 일 손실 한도는 1~2% 범위의 보수값 1.5% C로 정한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-WEEKLY-LOSS-LIMIT-RATIO | None | 0.03 | 주 손실 한도는 3~5% 범위의 보수값 3.0% C로 정한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-CONCURRENT-RISK-RATIO | None | 0.01 | 동시 위험은 pair 한도의 두 배인 1.0% C로 제한한다. | T1-T8 shared-risk regression | NOT_RUN_CANDIDATE_ONLY |
| S3-SIZE-UP-QUANTITY | 2 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | S3 focused regression | NOT_RUN_CANDIDATE_ONLY |

## manifest 변경 후보 (이번 작업 미반영)
| ID | 현재 | 권고 |
|---|---:|---:|
| S1-MAX-OPEN-SHORT-CONTRACTS | 10 | 1 |
| S5-MINI-FUTURES-QUANTITY | 5 | 1 |
| S7-TRAILING-DRAWDOWN | 0.20 | 0.1 |
| S8-MACRO-HEDGE-MARGIN-LIMIT | 0.85 | 0.3 |
| S9-ENTRY-TIME | 15:10 | 15:00 KST |

## A16 OPEN_MISMATCH / SCOPE_DIFFERENT
- S9 ENTRY_TIME: manifest 15:10, 실행 코드와 No.1661 기준 15:00. 권고 15:00 KST; manifest 미수정.
- S7 TRAILING_DRAWDOWN: manifest 주입 0.20, bare-class default 0.10. 권고 0.10; manifest 미수정.
- S3 runtime exit Z=0.2 / 300 evaluation ticks와 isolated Virtual exit Z=0.5 / 60분은 scope·단위가 달라 통합하지 않는다.

## 재검증·운영 제한
- 후보를 실제 적용하지 않았으므로 T1~T8 재검증은 미실행(NOT_RUN_CANDIDATE_ONLY).
- 사용자 확인과 A16 P5 절차 완료 전 후보를 validation-only 실행 설정에 반영하지 않는다.
- 운영 자본·위험 KRW 값은 null/fail-closed. 실제 계좌 자본 50,000,000원을 가정하지 않는다.
- 실투자 준비 판정: NOT_READY_FOR_LIVE.
