# A20 U4–U5 — 파라미터 연결 상태 및 핵심 연결 확대 판정 (2026-12-09)

## 연결 상태 기준

- USER_PARAMETERS schema 항목: 220.
- 코드 사용 방향이 추적된 항목: 45. 다만 값 변경으로 전략 산출이 실제 바뀌는 감도 테스트는 없어 `CONNECTED`로 승격하지 않는다.
- 코드 영향 미확인: 175.
- A20 판정: `CONNECTED=0`, `FILE_ONLY=220`, parameter-row 기준 `LOCAL_ONLY=0`. 별도 sync-group 집계는 mapped 58 / blocked 153 / local-only 9이며 parameter-row 숫자와 합산하지 않는다.
- 값 변경 영향 테스트가 없는 항목은 `FILE_ONLY`로 유지한다.

## A18/A19 기준 blocker 분류

| 항목 | 수 | A20 처리 |
|---|---:|---|
| 기존 안전 주입 경로 | 8 | A19에서 이미 확인·반영한 범위 재사용. A20에서 중복 변경하지 않음 |
| 구조 변경 필요 | 83 | `BLOCKED_BEHAVIOR_CHANGE`; 기본값 동일성 및 감도 테스트를 먼저 설계해야 하므로 A20에서 무리한 구조 변경 금지 |
| 동작 변경 사용자 결정 필요 | 23 | 사용자 결정 카드 유지. 값·전략 동작 변경 없음 |
| 총 blocker | 114 | 기존 분류 보존 |

## S6 → S9 우선순위 결과

A19 T4 audit의 8개 안전 주입 목록은 S3/S4/S5/S7에 한정되며 S6/S9 안전 주입 경로는 포함하지 않는다. S6/S9를 우선 연결하려면 구조 변경이 필요하고, 현재 증거만으로는 "기본값 = 현재값" 동등성과 한 단계 변경 감도 테스트를 보장할 수 없다. 따라서 A20에서는 S6 → S9 우선순위를 기록하되 source 변경은 하지 않고 `FILE_ONLY`로 유지한다. 나머지 전략도 같은 기준을 적용한다.

## 값 변경 → 재검증 전파

- Registry는 USER_PARAMETERS YAML 값 snapshot과 schema SHA-256을 보유한다.
- 값 변경 시 read model이 변경 path를 비교해 해당 전략만 `RE-VERIFY_REQUIRED`로 파생 표시한다. GLOBAL 값 또는 schema 변경은 fail-closed로 전체 전략에 전파한다.
- USER PARAMETERS UI는 영향 전략, 무효화된 synthetic Stage 2–4 근거, 재실행 테스트 경로를 표시한다. UI가 테스트를 실행하거나 레지스트리 판정을 직접 수정하지 않는다.
- 재검증 전까지 기존 판정은 최신 증거로 간주하지 않는다.

## 결론

A20에서 새로 `CONNECTED`로 승격한 항목은 0개다. 220개는 `FILE_ONLY`로 정직하게 표시하고, 9개 local-only sync group과 153 blocked sync group을 별도 표시한다. 83개 구조 변경과 23개 동작 변경은 현행 동작을 보존하기 위해 보류한다. `NOT_READY_FOR_LIVE`.
