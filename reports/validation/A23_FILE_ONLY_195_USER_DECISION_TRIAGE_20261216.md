# A23 — FILE_ONLY 195 사용자 결정 필요 항목 분류 (2026-12-16)

- 기준: `user_parameters.schema.yaml`의 editable 220개에서 CONNECTED 25개를 제외한 정확한 FILE_ONLY 195개.
- 195개 중 새 사용자 입력이 필요한 항목은 **2개**다. A22 응답 카드로 이미 보존 결정된 값은 재질문하지 않는다.
- S3 우선 점검: FILE_ONLY 36개 중 사용자 사실이 필요한 항목은 `S3.base_round_trip_cost` 1개뿐이다. 나머지 35개는 구조/런타임 연결 작업 또는 기존 위임·보존값이다.

## 새 사용자 사실이 필요한 항목

| Parameter | 현재 기준값 | 필요한 사실 | 처리 |
|---|---:|---|---|
| `S3.base_round_trip_cost` | 10,000 | 실제 왕복 수수료·슬리피지 등 비용 근거 | 측정/증빙 전까지 기존값 유지, 런타임 연결 금지 |
| `S6.margin_included` | false | 실제 계좌/증거금 산정에 margin 포함 여부 | 확인 전 기존 false 유지, 추정 변경 금지 |

## 이미 응답된 사실/결정

- `GLOBAL.capital_krw`: GLOBAL-03 응답 기록. 계좌 자본은 null/fail-closed 유지.
- `S7.track7_order_timeout_seconds`: S7-02 응답 기록. 실제 응답시간 측정 전 null 유지.
- `S6.timeout_split`: S6-04 응답 기록. 현재 설정 유지.
- `GLOBAL.max_order_qty`: GLOBAL-01 선택 1을 A23에서 실제 적용.
- `GLOBAL.max_margin_utilization_ratio__riskcfg` / `__code`: GLOBAL-02 선택 0.50을 A23에서 런타임 단일값으로 적용. A17 0.30은 문서 전용으로 보존.

## 집계

| Triage | Count |
|---|---:|
| `A17_DOCUMENTATION_ONLY` | 8 |
| `CHATGPT_DELEGATED_DECISION` | 36 |
| `DELEGATED_KEEP_CURRENT` | 81 |
| `DELEGATED_KEEP_SPEC` | 60 |
| `DUPLICATE_USER_FACT_REFERENCE` | 1 |
| `NO_CONVENTION_KEEP_SPEC` | 4 |
| `USER_FACT_PENDING` | 2 |
| `USER_RESPONSE_RECORDED_KEEP_CURRENT` | 1 |
| `USER_RESPONSE_RECORDED_KEEP_NULL` | 2 |

전체 FILE_ONLY 195개 항목의 ID별 분류와 근거는 JSON 증거에 보존했다. 이번 분류에서 사용자 결정 카드 추가 생성이나 기존 값 변경은 하지 않았다.
