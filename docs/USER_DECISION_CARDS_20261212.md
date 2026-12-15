## Response update (2026-12-15)

- USER response: `Recommended` received for all 24 pending cards.
- Current inventory: 25 total; 2 applied (card 22 S9 15:00, card 19 S7 0.10); 0 pending; 1 blocked (card 1 GLOBAL max_order_qty=1, `BLOCKED_NO_SAFE_MAPPING`, runtime remains 50); 2 acknowledged technical mismatches preserved (OM-03/OM-04).
- OM-02 resolved: S7 manifest `TRAILING_DRAWDOWN` 0.20 -> 0.10; code fallback was already 0.10.

# A21 R3 — 사용자 결정 카드 (2026-12-12)

동작 변경 후보 23건과 mismatch 3건을 정리했다. OM-01(S9 진입 평가 시각)은 2026-12-13 사용자 결정으로 15:00 KST 반영 완료했고, OM-02·OM-03·OM-04 세 건은 미해결이다. 고유 카드는 25장이며, 나머지 제안은 사용자 결정 전까지 적용하지 않는다.

| 구분 | 건수 |
|---|---:|
| 동작 변경 후보 | 23 |
| OPEN_MISMATCH (unresolved) | 3 |
| RESOLVED_MISMATCH | 1 |
| 실제 적용 결정 | 1 |
| 고유 결정 카드 | 24 |

## 1. GLOBAL-01 — 주문 수량 상한
- 결정 내용: 한 번의 주문에 허용하는 계약 수의 최대치
- 선택에 따른 변화: 현재 50계약 유지 / 1계약으로 제한하면 초기 검증 주문 규모가 작아진다.
- ChatGPT 추천: 1계약 권고: 초기 검증은 최소 주문 단위로 시작해 수량·손실 확대를 제한한다.
- 현재값: 현재 50계약
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 2. GLOBAL-02 — 증거금 사용 한도
- 결정 내용: 전체 증거금 중 사용할 수 있는 비율
- 선택에 따른 변화: 현재 0.85 유지 / 0.50으로 낮추면 증거금 여유가 커지고 동시 진입이 줄 수 있다.
- ChatGPT 추천: 0.50 권고: 초기 단계에서 증거금 사용률을 낮게 제한하는 보수적 기준이다.
- Current values: code/S8 path 0.85; code default and global risk-config baseline 0.50; A17 delegated margin_utilization_cap_ratio decision 0.30.
- The 0.50 recommendation is based on the code default/global risk-config baseline as a conservative validation reference. A17's 0.30 is a separate delegated documentation decision, not an applied operating value; do not merge the three values.
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 3. GLOBAL-03 — 계좌 자본
- 결정 내용: 위험 한도를 계산할 실제 계좌 자본
- 선택에 따른 변화: 실제 확인 금액 입력 / 모르면 null 유지. 임의 입력 시 위험 한도가 왜곡된다.
- ChatGPT 추천: null 권고: 증권사 계좌에서 확인하기 전에는 사실값을 추정하지 않는다.
- 현재값: null; fail-closed
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 4. GLOBAL-04 — 최대 손실 한도
- 결정 내용: 계좌에서 허용할 총 손실 금액
- 선택에 따른 변화: 실제 승인 금액 입력 / null 유지. 숫자를 입력하면 손실 차단 기준이 생긴다.
- ChatGPT 추천: null 권고: 계좌 자본과 사용자 손실 허용액이 확인되지 않았다.
- 현재값: null; fail-closed
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 5. GLOBAL-05 — 일일 위험 한도
- 결정 내용: 하루 동안 허용할 손실 위험
- 선택에 따른 변화: 실제 승인 금액 입력 / null 유지. 값이 작을수록 일중 거래가 더 일찍 차단된다.
- ChatGPT 추천: null 권고: 계좌·비용·체결 자료 없이 금액을 정하면 안 된다.
- 현재값: null; fail-closed
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 6. GLOBAL-06 — 주간·동시 위험 한도
- 결정 내용: 일주일 및 여러 포지션의 위험 합계 한도
- 선택에 따른 변화: 실제 승인 금액 입력 / null 유지. 한도를 낮추면 동시 보유가 줄 수 있다.
- ChatGPT 추천: null 권고: 실제 계좌 위험 산식과 포지션 상관관계가 확인되지 않았다.
- 현재값: null; fail-closed
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 7. S1-01 — S1 최대 헤지 허용 수
- 결정 내용: S1 호환 설정에 있는 최대 헤지 수
- 선택에 따른 변화: 현재 20 유지 / 낮추면 해당 호환 경로의 헤지 허용 수가 줄 수 있다.
- ChatGPT 추천: 현재값 유지 권고: 활성 실행 경로에서 실제 헤지 수량을 제어하는지 확인되지 않았다.
- 현재값: 현재 20
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 8. S2-01 — S2 손절 비율
- 결정 내용: S2 손실이 어느 수준에 도달하면 손절할지
- 선택에 따른 변화: null 유지 / 비율 입력. 숫자를 넣으면 손절 경계와 종료 시점이 달라진다.
- ChatGPT 추천: null 권고: U18 경로와 합성 프로필 간 값·범위가 달라 먼저 범위를 확정해야 한다.
- 현재값: null
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 9. S2-02 — S2 이익 되돌림 비율
- 결정 내용: 이익이 고점에서 얼마나 줄면 추적 청산할지
- 선택에 따른 변화: null 유지 / 비율 입력. 허용 폭을 줄이면 더 빨리 청산될 수 있다.
- ChatGPT 추천: null 권고: S2 U18 청산 정책의 단일 기준이 아직 확정되지 않았다.
- 현재값: null
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 10. S2-03 — S2 재시도 간격
- 결정 내용: 주문 복구를 다시 시도하기 전 기다릴 시간
- 선택에 따른 변화: null 유지 / 초 단위 입력. 짧게 하면 재시도가 빨라지고 중복 요청 위험이 커질 수 있다.
- ChatGPT 추천: null 권고: 주문 생명주기와 브로커 제한에 대한 근거가 없다.
- 현재값: null
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 11. S2-04 — S2 U18 손절 비율
- 결정 내용: U18 청산 정책에서 사용할 손절 비율
- 선택에 따른 변화: null 유지 / 값 입력. 적용하면 손절 시점이 달라진다.
- ChatGPT 추천: null 권고: 기존 전략 설정과 합성 시나리오의 범위가 다르다.
- 현재값: null
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 12. S2-05 — S2 U18 이익 되돌림 비율
- 결정 내용: U18 청산 정책의 trailing 되돌림 폭
- 선택에 따른 변화: null 유지 / 값 입력. 허용 폭이 작을수록 더 일찍 청산될 수 있다.
- ChatGPT 추천: null 권고: 전략·시나리오별 값이 일치하지 않아 하나로 합치면 검증 의미가 바뀐다.
- 현재값: null
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 13. S5-01 — S5 진입 계약 수
- 결정 내용: S5에서 새 포지션을 열 때 사용할 계약 수
- 선택에 따른 변화: 실행 기본 2계약 / manifest 1계약. 1로 맞추면 진입 수량이 절반으로 줄어든다.
- ChatGPT 추천: 1계약 권고: 초기 검증은 최소 정수 단위가 적합하며 두 설정의 불일치를 제거할 수 있다.
- 현재값: 코드 2; manifest 1
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 14. S5-02 — S5 옵션 청산 최소 보유 평가 횟수
- 결정 내용: 옵션을 청산하기 전에 필요한 최소 평가 횟수
- 선택에 따른 변화: 현재 1회 유지 / 늘리면 청산이 늦어질 수 있다.
- ChatGPT 추천: 현재값 유지 권고: 더 긴 보유가 낫다는 합성·실측 근거가 없다.
- 현재값: 현재 1회
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 15. S6-01 — 사전 점검 실패 시 대체 처리
- 결정 내용: 사전 점검을 할 수 없을 때 대체 경로를 허용할지
- 선택에 따른 변화: true 유지 / false로 바꾸면 대체 경로가 차단될 수 있다.
- ChatGPT 추천: true 유지 권고: 사전 점검 불가 시 안전한 fail-closed 경로를 유지해야 한다.
- 현재값: 현재 true
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 16. S6-02 — 주문 제출 후 시간 초과 대체 처리
- 결정 내용: 주문이 접수됐을 가능성이 있는 상태에서 대체 주문을 낼지
- 선택에 따른 변화: false 유지 / true로 바꾸면 중복 주문 위험을 감수하고 대체 경로를 시도할 수 있다.
- ChatGPT 추천: false 유지 권고: 접수 여부가 불명확한 주문의 자동 대체는 중복 포지션을 만들 수 있다.
- 현재값: 현재 false
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 17. S6-03 — S6 주문 시간 제한
- 결정 내용: 주문 응답을 기다리는 최대 시간
- 선택에 따른 변화: 현재 600초 유지 / 줄이면 더 빨리 시간 초과 처리, 늘리면 대기 시간이 길어진다.
- ChatGPT 추천: 현재값 유지 권고: 실제 KIS 응답 지연 측정 없이 시간을 조정하지 않는다.
- 현재값: 현재 600초
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 18. S6-04 — S6 시간 초과 분할 정책
- 결정 내용: 주문 시간 제한을 어떤 방식으로 계산할지
- 선택에 따른 변화: null 유지 / 정책 입력. 정책에 따라 주문 취소·대체 시점이 달라진다.
- ChatGPT 추천: null 권고: 구체적인 주문 생명주기 정책이 확정되지 않았다.
- 현재값: null; fail-closed
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 19. S7-01 — S7 이익 되돌림 허용 폭
- 결정 내용: 고점 이익에서 어느 정도 하락하면 청산할지
- 선택에 따른 변화: 코드 0.10 / manifest 0.20. 0.10은 더 빨리 이익을 보호하고 0.20은 더 큰 되돌림을 허용한다.
- ChatGPT 추천: 0.10 권고: 코드 기본값과 일치하며 더 보수적이다. 사용자 선택 전까지 불일치는 수정하지 않는다.
- 현재값: 코드 0.10; manifest 0.20 (OPEN_MISMATCH)
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 20. S7-02 — S7 주문 시간 제한
- 결정 내용: S7 주문 응답을 기다리는 최대 시간
- 선택에 따른 변화: null 유지 / 초 단위 입력. 값에 따라 미체결·응답 지연 처리 시점이 달라진다.
- ChatGPT 추천: null 권고: 실제 주문 응답 지연과 취소 규칙이 확인되지 않았다.
- 현재값: null
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 21. S8-01 — S8 최소 예산
- 결정 내용: S8 실행에 필요한 최소 예산 기준
- 선택에 따른 변화: null 유지 / manifest의 200,000원 사용. 적용하면 예산 부족 시 진입 허용 여부가 달라진다.
- ChatGPT 추천: null 권고: 코드에서 retired/호환 범위로 확인되어 현재 실행 기준으로 승격하지 않는다.
- 현재값: 코드 null; manifest 200,000원
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 22. S9-01 — S9 entry evaluation time
- Decision: time when S9 evaluates a new entry.
- Selected value: **15:00 KST confirmed**; manifest aligned with the existing executable policy.
- Rationale: explicit user decision on 2026-12-13; retain the existing 15:00 execution rule.
- Current value: code 15:00 / manifest 15:00 (mismatch resolved).
- User input: `confirmed 15:00` — applied (time alignment only; no operational activation).

## 23. S9-02 — S9 시초 변동 기준
- 결정 내용: 시초 가격 움직임이 어느 수준일 때 진입을 허용할지
- 선택에 따른 변화: 현재 0.01(1%) 유지 / 높이면 진입이 줄고 낮추면 더 자주 진입할 수 있다.
- ChatGPT 추천: 현재값 유지 권고: 1%는 전략 사양값이며 실제 체결 근거 없이 조정하지 않는다.
- 현재값: 현재 0.01 (1%)
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 24. OM-03 — S3 합성 검증 청산 기준
- 결정 내용: 실행 전략과 별도 합성 검증 모델의 청산 기준을 같은 값으로 볼지
- 선택에 따른 변화: 실행 코드 0.2 / 합성 모델 0.5. 합치면 검증 모델의 청산 횟수와 결과가 달라진다.
- ChatGPT 추천: 분리 유지 권고: 서로 다른 모델 범위를 같은 파라미터로 취급하면 검증 결과의 의미가 훼손된다.
- 현재값: 코드 0.2; 합성 모델 0.5 (OPEN_MISMATCH)
- 사용자 입력: `추천대로 / 현재값 유지 / 직접 입력`

## 일괄 적용 순서 (사용자가 모든 카드에 “추천대로”를 선택한 경우에만)
1. GLOBAL 위험·자본 관련 사실을 먼저 확정한다. 실제 계좌 사실이 없는 항목은 null을 유지한다.
2. S1 → S2 → S5 → S6 → S7 → S8 → S9 순서로 변경 후보를 적용한다.
3. OPEN_MISMATCH는 각 전략의 기준값을 먼저 확정한 뒤 관련 설정을 동기화한다.
4. 레지스트리 갱신 → 영향 전략 회귀 → 전체 검증 → 변경 이력 기록 → Project200 non-force fast-forward push 순서로 처리한다.

**이번 A21 결정 적용 건수: 1건 (S9 진입 평가 시각 15:00 KST).** 나머지 추천은 승인이나 운영 설정 변경이 아니다.
## 25. OM-04 — Global margin-utilization source mismatch
- Decision: the global config file is 0.50, the code default is 0.85, and A17 records 0.30 as a delegated policy value.
- Effect: leaving paths separate preserves different admission caps; unifying them could change entry allow/deny outcomes.
- ChatGPT recommendation: do not merge the three values now; 0.30 is documentation-only delegated policy, not operating approval.
- Current values: `config/risk/option-hedge-risk.v1.json` 0.50 / `core/risk/risk_config.py` 0.85 / A17 delegated policy 0.30.
- User response: recommended / keep current / enter directly: ___
## A22 ADDENDUM — 2026-12-13

- OM-04 added: global margin utilization appears as 0.50 in risk config, 0.85 in the code/S8 path, and 0.30 in the separate A17 delegated documentation policy. These values are not merged.
- Historical initial inventory: 25 total; 1 applied (card 22), 21 awaiting response, 3 unresolved mismatches (OM-02/03/04). Current state is in the response update at the top of this document.
