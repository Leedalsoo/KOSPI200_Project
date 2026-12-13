# A21 R2 — S6 / S9 파라미터 연결·감도 테스트 (2026-12-12)

## S6 결과
- 변경 전 S6 관련 회귀: **48 passed / 0 failed**.
- 변경 후 S6 관련 회귀: **59 passed / 0 failed**.
- 기본값 유지: `s6_take_profit_activation_multiple=2.0`, `s6_trailing_retain_ratio=0.90`.
- `S6.s6_take_profit_activation_multiple`: **CONNECTED**. USER_PARAMETERS → strategy manifest → standard registry → `Track6DailyTailInsurance` 생성자 경로 확인.
- `S6.s6_trailing_retain_ratio`: **CONNECTED**. 동일 설정 경로 확인.
- 감도 테스트 1: `test_s6_higher_take_profit_activation_multiple_delays_trailing_activation` — 2.0에서 2.5로 높이면 trailing 활성화가 늦어지는지 확인, PASS.
- 감도 테스트 2: `test_s6_higher_trailing_retain_ratio_triggers_close_at_a_smaller_pullback` — 0.90에서 0.95로 높이면 더 작은 되돌림에서 청산되는지 확인, PASS.
- `S6.INSURANCE_QTY`: FILE_ONLY. 전략 모듈과 `core/strategy/engine/s6_engine.py`에 기본값이 중복되어 한쪽만 연결하면 수량 산정이 달라질 수 있다.
- `S6.take_profit_suppression_time`: FILE_ONLY. `S6Rules/S6CandidatePlugin` 전용이며 active standard registry 경로가 아니다.

## S9 결과
- A21 R1의 83개 구조 변경 목록 중 S9 연결 대상은 **0건**.
- S9 관련 회귀: **100 passed / 0 failed**.
- 진입 평가 시각은 런타임 15:00과 legacy manifest 15:10이 다르다. A21에서는 값을 바꾸지 않고 OPEN_MISMATCH로 남겼다.

## U5 집계
| 항목 | 결과 |
|---|---:|
| USER_PARAMETERS | 220 |
| CONNECTED | 2 |
| FILE_ONLY | 218 |
| LOCAL_ONLY | 0 |
| 감도 테스트 연결 값 | 2 |
| 구조 변경 83건 | A 2 / B 81 / C 0 |
| 별도 동작 변경 결정 후보 | 23 |
| OPEN_MISMATCH (remaining) | 2 |
| 고유 결정 카드 | 24 |
| RESOLVED_MISMATCH | 1 |
| 실제 적용 | 1 |

A20의 sync group 집계(mapped 58 / blocked 153 / local-only 9)는 USER_PARAMETERS 연결 상태와 다른 집계 단위이므로 별도 표시한다.

## 안전 경계
- 사용자 결정 카드 값 적용: 0건.
- 운영 자본·위험값 변경: 0건.
- 운영 설정 변경: 0건.
- KIS/KRX API, 인증·토큰, REAL_VTS, 실계좌, 주문, 스케줄러 접근: 0건.
- 실투자 준비 상태: **NOT_READY_FOR_LIVE**.

연결과 감도 테스트는 값 변경에 따라 코드 동작이 예상 방향으로 변하는지만 확인한다. 값의 적절성·수익성·실거래 성과를 보증하지 않는다. 합성·가상 결과는 배관 검증일 뿐.


## USER DECISION ADDENDUM ? 2026-12-13

The user explicitly confirmed S9 entry evaluation time as 15:00 KST. USER_PARAMETERS, its schema baseline, the strategy manifest, and parameter register now agree at 15:00; the executable policy was already 15:00 and was not changed. OM-01 is resolved by user decision. Remaining open mismatches: 2. Applied decisions: 1. This does not authorize operational activation or live trading.
