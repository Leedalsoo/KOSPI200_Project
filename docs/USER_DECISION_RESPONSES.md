# A22 사용자 결정 응답표 (2026-12-13)

응답은 `추천대로 / 현재값 유지 / 직접 입력: ___` 형식으로 작성한다. 응답이 없는 카드는 적용하지 않는다. 계좌 자본·손실·일/주 위험 금액은 실제 금액을 직접 입력한 경우에만 반영한다.

| 카드 | 항목 | 현재값 | 추천값 | 사용자 응답 |
|---:|---|---|---|---|
| 1 | GLOBAL-01 — 주문 수량 상한 | 현재값: 현재 50계약 | ChatGPT 추천: 1계약 권고: 초기 검증은 최소 주문 단위로 시작해 수량·손실 확대를 제한한다. | Recommended: value 1 selected; not written to USER_PARAMETERS because the hardcoded RiskConfig path has no safe injection mapping; runtime remains 50 (BLOCKED_NO_SAFE_MAPPING). |
| 2 | GLOBAL-02 - Margin utilization cap | Code/S8 0.85; global risk-config 0.50; A17 documentation-only 0.30 | Recommended 0.50 as global risk-config reference; keep other sources separate | Recommended: retain global 0.50 reference; do not merge 0.85 or 0.30. |
| 3 | GLOBAL-03 — 계좌 자본 | 현재값: null; fail-closed | ChatGPT 추천: null 권고: 증권사 계좌에서 확인하기 전에는 사실값을 추정하지 않는다. | Recommended: retain null. |
| 4 | GLOBAL-04 — 최대 손실 한도 | 현재값: null; fail-closed | ChatGPT 추천: null 권고: 계좌 자본과 사용자 손실 허용액이 확인되지 않았다. | Recommended: retain null. |
| 5 | GLOBAL-05 — 일일 위험 한도 | 현재값: null; fail-closed | ChatGPT 추천: null 권고: 계좌·비용·체결 자료 없이 금액을 정하면 안 된다. | Recommended: retain null. |
| 6 | GLOBAL-06 — 주간·동시 위험 한도 | 현재값: null; fail-closed | ChatGPT 추천: null 권고: 실제 계좌 위험 산식과 포지션 상관관계가 확인되지 않았다. | Recommended: retain null. |
| 7 | S1-01 — S1 최대 헤지 허용 수 | 현재값: 현재 20 | ChatGPT 추천: 현재값 유지 권고: 활성 실행 경로에서 실제 헤지 수량을 제어하는지 확인되지 않았다. | Recommended: retain current 20. |
| 8 | S2-01 — S2 손절 비율 | 현재값: null | ChatGPT 추천: null 권고: U18 경로와 합성 프로필 간 값·범위가 달라 먼저 범위를 확정해야 한다. | Recommended: retain null. |
| 9 | S2-02 — S2 이익 되돌림 비율 | 현재값: null | ChatGPT 추천: null 권고: S2 U18 청산 정책의 단일 기준이 아직 확정되지 않았다. | Recommended: retain null. |
| 10 | S2-03 — S2 재시도 간격 | 현재값: null | ChatGPT 추천: null 권고: 주문 생명주기와 브로커 제한에 대한 근거가 없다. | Recommended: retain null. |
| 11 | S2-04 — S2 U18 손절 비율 | 현재값: null | ChatGPT 추천: null 권고: 기존 전략 설정과 합성 시나리오의 범위가 다르다. | Recommended: retain null. |
| 12 | S2-05 — S2 U18 이익 되돌림 비율 | 현재값: null | ChatGPT 추천: null 권고: 전략·시나리오별 값이 일치하지 않아 하나로 합치면 검증 의미가 바뀐다. | Recommended: retain null. |
| 13 | S5-01 — S5 진입 계약 수 | 현재값: 코드 2; manifest 1 | ChatGPT 추천: 1계약 권고: 초기 검증은 최소 정수 단위가 적합하며 두 설정의 불일치를 제거할 수 있다. | Recommended: retain manifest 1 (already aligned); S5 entry remains disabled and retired code fallback 2 is unchanged. |
| 14 | S5-02 — S5 옵션 청산 최소 보유 평가 횟수 | 현재값: 현재 1회 | ChatGPT 추천: 현재값 유지 권고: 더 긴 보유가 낫다는 합성·실측 근거가 없다. | Recommended: retain current 1 evaluation. |
| 15 | S6-01 — 사전 점검 실패 시 대체 처리 | 현재값: 현재 true | ChatGPT 추천: true 유지 권고: 사전 점검 불가 시 안전한 fail-closed 경로를 유지해야 한다. | Recommended: retain true. |
| 16 | S6-02 — 주문 제출 후 시간 초과 대체 처리 | 현재값: 현재 false | ChatGPT 추천: false 유지 권고: 접수 여부가 불명확한 주문의 자동 대체는 중복 포지션을 만들 수 있다. | Recommended: retain false. |
| 17 | S6-03 — S6 주문 시간 제한 | 현재값: 현재 600초 | ChatGPT 추천: 현재값 유지 권고: 실제 KIS 응답 지연 측정 없이 시간을 조정하지 않는다. | Recommended: retain 600 seconds. |
| 18 | S6-04 — S6 시간 초과 분할 정책 | 현재값: null; fail-closed | ChatGPT 추천: null 권고: 구체적인 주문 생명주기 정책이 확정되지 않았다. | Recommended: retain null. |
| 19 | S7-01 — S7 이익 되돌림 허용 폭 | 현재값: 코드 0.10; manifest 0.20 (OPEN_MISMATCH) | ChatGPT 추천: 0.10 권고: 코드 기본값과 일치하며 더 보수적이다. 사용자 선택 전까지 불일치는 수정하지 않는다. | Recommended: manifest 0.20 -> 0.10 applied; matches code fallback 0.10; OM-02 resolved. |
| 20 | S7-02 — S7 주문 시간 제한 | 현재값: null | ChatGPT 추천: null 권고: 실제 주문 응답 지연과 취소 규칙이 확인되지 않았다. | Recommended: retain null. |
| 21 | S8-01 — S8 최소 예산 | 현재값: 코드 null; manifest 200,000원 | ChatGPT 추천: null 권고: 코드에서 retired/호환 범위로 확인되어 현재 실행 기준으로 승격하지 않는다. | Recommended: retain null. |
| 22 | S9-01 - S9 entry evaluation time | Code 15:00 / manifest 15:00 (aligned) | Selected 15:00 KST (user-confirmed; applied) | Applied: user confirmed 15:00 KST; execution policy unchanged. |
| 23 | S9-02 — S9 시초 변동 기준 | 현재값: 현재 0.01 (1%) | ChatGPT 추천: 현재값 유지 권고: 1%는 전략 사양값이며 실제 체결 근거 없이 조정하지 않는다. | Recommended: retain current 0.01. |
| 24 | OM-03 — S3 합성 검증 청산 기준 | 현재값: 코드 0.2; 합성 모델 0.5 (OPEN_MISMATCH) | ChatGPT 추천: 분리 유지 권고: 서로 다른 모델 범위를 같은 파라미터로 취급하면 검증 결과의 의미가 훼손된다. | Recommended: keep executable code 0.2 and synthetic model 0.5 separate (OM-03 provenance mismatch preserved). |
| 25 | OM-04 — Global margin-utilization source mismatch | Current values: `config/risk/option-hedge-risk.v1.json` 0.50 / `core/risk/risk_config.py` 0.85 / A17 delegated policy 0.30. | ChatGPT recommendation: do not merge the three values now; 0.30 is documentation-only delegated policy, not operating approval. | Recommended: keep 0.50 / 0.85 / 0.30 source values separate (OM-04; do not merge). |

## 응답 상태

- Total cards: 25.
- User response: `Recommended` received for all 24 previously pending cards; pending 0.
- Applied: 2 (card 22 S9 15:00; card 19 S7 manifest 0.10).
- Runtime application blocked: 1 (card 1 GLOBAL-01 max_order_qty=1 selected; `RiskConfig.max_order_qty` is hardcoded and has no safe USER_PARAMETERS injection path, so runtime default 50 remains).
- Other recommendations accepted without value changes: null/current values retained; S5 manifest 1 retained and retired legacy code fallback 2 left unchanged because the entry policy is disabled.
- Technical mismatches: OM-03/OM-04 source values remain separate by accepted recommendation. OM-02 (S7 trailing drawdown) resolved by aligning manifest to 0.10.
- Account capital/loss/daily/weekly risk amounts remain null/fail-closed; no account amounts were entered.
- Revalidation: S7 focused regression 104 passed; clean-checkout full pytest 2,220 passed / 0 failed / 5 skipped; fixtures 103/103; compileall, Node syntax, and diff check passed.

## 일괄 적용 순서

위험·자본(실제 사실이 없으면 null 유지) ? S1 ? S2 ? S5 ? S6 ? S7 ? S8 ? S9. 응답이 있는 카드만 적용하고, 레지스트 갱신 ? 영향 전략 T1~T8 재검증 ? USER/날짜/이전값?새 값 변경 이력 ? 전체 pytest ? non-force fast-forward push 순으로 처리한다.
