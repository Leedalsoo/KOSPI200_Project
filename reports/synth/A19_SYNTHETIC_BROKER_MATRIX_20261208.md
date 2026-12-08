# A19 P3 — 합성 브로커 고정 매트릭스 보완 (2026-12-08)

## 판정

`VALIDATION_ONLY_PASS(scope=SYNTHETIC_BROKER_MODEL)`

**모든 결과는 `SYNTHETIC_BROKER_MODEL`이며 브로커 실제 동작 증거가 아니다.** 새 모델은 테스트 전용이며 authority=NONE, production_runtime_eligible=false다. VirtualBroker/Production Runtime에 연결하지 않았다.

## 전략 계열별 신규 보완

대상은 공유 전략 8개(S4 격리 제외). 각 미커버 시나리오를 전략별 1건씩 수행했다.

| 시나리오 | S1 | S2 | S3 | S5 | S6 | S7 | S8 | S9 | 합계 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ACK 지연 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 8 |
| 호가 깊이 부족 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 8 |
| 큐 우선순위 밀림 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 8 |
| **신규 테스트** | | | | | | | | | **24** |

- ACK 지연: 대기 상태를 ACK/체결로 오인하지 않으며 지연 완료 전 filled=0.
- 깊이 부족: 주문 수량 2, 가용 깊이 1이면 부분 체결 1 + 잔량 1 유지. 깊이 0에서 잔량은 소진되지 않음.
- 큐 경합: 앞선 대기수량 1이 먼저 소비되기 전에는 체결 0, 이후 체결 가능.
- 기존 ACK 거부, 부분 체결 후 잔량 재시도, late fill/cancel race, restart reconciliation은 기존 A12/U19 증거를 재사용해 반복하지 않았다.

## 검증 결과

- `tests/validation_only/test_a19_synthetic_broker_matrix.py`: **24 passed / 0 failed** (1.01s).
- 구현은 테스트 전용 deterministic model. Production broker adapter, OMS, StrategyHub, VirtualBroker source 변경 없음.
- 실제 ACK 순서/지연 분포, 취소 확정 시점, 호가 우선순위, 체결 가능성은 여전히 `PSB_UNVERIFIED`.
- 합성 브로커 결과를 손익·성과·실제 체결 증거와 합산하지 않는다.

## 안전 경계

- KIS/API/auth/REAL_VTS/실계좌/실주문/신규 수집/스케줄러 변경 없음.
- `NOT_READY_FOR_LIVE` 유지.
