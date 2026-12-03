# Current-scope supersession notice ? 2026-12-03

This 2026-12-02 Stage 5 report is a historical S6-only report and is NOT the current final Stage 5 report. The user's later 1-D decision expanded the candidate set to S6 ? S9. Stage 4-1/4-2 current evidence is recorded in No.1990/No.1991; current Stage 4-3 has a D-035 fix but independent reviewer sign-off remains pending (No.1992); current S6?S9 T7 design/checklist/rollback alignment is recorded in No.1993. Regenerate the final Stage 5 report only after the current S6+S9 Stage 4 scope and independent review are complete. Current status remains NOT_READY_FOR_LIVE.

# A10 Stage 5 — 실투자 준비도 보고서

- 작성일: 2026-12-02 KST
- 기준 저장소: `Leedalsoo/KOSPI200_Project`, `Project200`
- 근거: 최신 A10 사용자 결정 및 Notion No.1940, 1941, 1950, 1951, 1953~1960; Current Baseline v2; Project200 검증 산출물
- 최종 판정: **NOT_READY_FOR_LIVE / VALIDATION_ONLY_SCOPE_PASS**
- 의미: Stage 0~4의 현재 승인 범위에 대한 검증·문서 작업 결과를 정리한 보고서다. 실투자 준비 완료, Live enablement 또는 주문 허가가 아니다.

## 1. 후보 전략 및 운영값

| 항목 | 현재 판정 | 근거 / 제한 |
| --- | --- | --- |
| 1차 후보 | S6 단일 전략, 순서 1 | 사용자 1-D 결정. Stage 2~5 검증 범위는 S6에 한정 |
| S6 lifecycle 후보값 | `first_rank=5`, `timeout_split=per_order` | 사용자가 검증 후보를 운영 후보로 채택. 적용은 validation-only/synthetic이며 Live 운영값 승인이 아님 |
| S3 / S4 | 이번 후보에서 제외 | S3/S4 포함 승인 없음. S4는 DISABLED 유지 |
| S1 / S2 / S5 / S7 / S8 / S9 | 이번 1차 후보 범위에서 제외 | 영구 제외 또는 운영값 승인으로 해석하지 않음. 재편입 시 별도 Stage 1 결정 및 해당 검증 필요 |
| 계좌 단위 위험(1-C) | 미확정, null/fail-closed | 총자본 일일 손실 한도, 전략별 배분·우선순위, 동시 보유 상한 미확정. S6 신규 진입은 차단 |
| Stage 1 기타 | 미결 | 1-A(S5 D2–D8), 1-B(S2 운영값/U17), 1-E(S8/S9/Track7/K-3 등) 미결. 후보 범위 밖 기능은 미승인 상태 유지 |

**전략 판정:** S6는 합성·보존 입력을 이용한 자연 신호 및 Virtual 배관 검증 범위에서만 통과했다. 실계좌 운영 후보로 인증하지 않는다.

## 2. 자연 신호 E2E 및 T4 X3 종료

### Stage 2 — S6 자연 신호

- No.1940: 실제 S6 전략 평가 경로에서 테스트 전용 signal-driver 없이 StrategyHub → Decision/Risk → OMS → Virtual execution을 통과.
- 입력 4,632 events; 자연 신호 3; 승인 3; 라우팅 주문 4; Virtual fills 4; 거절 0; runtime failure 0.
- PositionGroup complete, PUT/CALL 수량 0, PositionLot open_lots 0, VSSF account positions `{}`; Trace 4,646 rows.
- 판정: `PSB_PASS(validation-only)`. 합성 시나리오이며 실거래 성과·KIS 계약 identity·승수·tick·fee·margin·tradability 증거가 아니다.
- Stage 2-3/2-4는 S5/S9 후보 제외로 N/A; Stage 2-5 다전략 allocator는 S6 단일 후보라 N/A; Stage 2-6 SSOT §4 갱신 완료.

### Stage 3 — T4 X3

- **T4 COMPLETE — 범위: S6 단일 후보의 validation-only X3 결함주입 및 회귀.** 전체 전략 1~9, 실계좌 또는 broker/provider acceptance 완료를 뜻하지 않는다.
- 3-1: 12개 결함 유형 × S6 매트릭스 빈칸 0.
- 3-2: Identity/Quote, Lifecycle/Cancel/Late-fill/Terminal, Persistence/Restart/Concurrent-writer의 서로 다른 3개 영역 집중 라운드 완료; 종료 라운드 신규 상·중급 결함 0.
- 3-3: full pytest 및 `validation_only` skip 0 전수 통과. 최신 full suite는 1,822 passed / 0 skipped / 0 failed.
- 3-4: validation-only durable submit/cancel intent outbox 완료. unresolved intent 및 restart recovery 불확실 상태는 X2 fail-closed; 자동 재제출 없음.
- 결함 대장: D-001~D-024, 총 24개 항목. 영역별 원인·수정 커밋·재발 방지 테스트·심각도 기록. 결함 대장 자체는 전체 전략의 무결점 인증이 아니다.
- 실투자 전 필수 provider 경계는 Stage 6으로 분류. 1-C null/fail-closed는 허용 제한이며 신규 진입을 막는다. S7 No.1885 및 S4 No.1869는 현재 S6 범위 밖.

## 3. Stage 4 검증 및 산출물

| 단계 | 결과 | 증거 / 한계 |
| --- | --- | --- |
| 4-1 T5 Shadow replay | `VALIDATION_ONLY_PASS(scope=synthetic_premium_overlay_full_lifecycle)` | 59,475 events, 자연 신호 4, 승인 4, Virtual orders 4, fills 4, rejects 0, runtime failures 0, 최종 flat. 옵션 premium/IV/경제 입력은 provenance-labelled synthetic supplement |
| 4-2 재현성 | PASS | clean worktree full pytest 연속 2회 각각 1,816 passed / 0 skipped / 0 failed. Registry 99 inputs SHA 검증; 97 임시 복구 후 정리, 2개 기존 일치 유지 |
| 4-3 독립 검토 | `REVIEW_PASS` | 사용자가 ChatGPT의 독립 반증 검토를 승인. 검토 범위 내 미해결 High 0. Medium M-001은 별도 잔여 위험 |
| 4-4 T7 운영 설계 | COMPLETE / DESIGN_ONLY | 장 전·장중·장 후, 정지·재개, 런북, 알림, 사람 개입 문서화. 운영 자동화/실행 허가 아님 |
| 4-5 백업 | COMPLETE (사용자 승인 예외) | D: 1차 + E: 별도 폴더 2차. 각각 32,756 files / 23,632,128,716 bytes. E: 파일 수·용량 일치, 핵심 SHA 16/16, secret 제외 확인. D: 복원 리허설 16/16. 사용자가 외장·오프사이트 요건 면제 |
| 4-6 운영 문서 | COMPLETE | SSOT 최신 요약, 일일 체크리스트, 롤백·복구 절차 작성 및 Project200 반영 |

### 백업 물리적 한계

D:는 동일 PC 내부 HDD, E:는 동일 PC 내부 NVMe다. 사용자는 외장·오프사이트 요건을 명시적으로 제외했다. 따라서 Stage 4-5는 A10의 수정된 사용자 승인 기준으로 완료했지만, 두 사본이 PC 전체 손실에 대비한 독립 재해복구를 제공하지는 않는다.

## 4. 합성·가정에 의존하거나 미검증인 항목

- KIS 공식 Option Master 및 실제 계약 identity: symbol/expiry/strike/PUT-CALL mapping, 계약별 거래 가능성.
- 공식 multiplier, tick size/grid, 가격 단위 및 옵션 호가·체결 스키마.
- 실제 IV 단위·정규화·만기·CALL/PUT pair 동기 허용치. 2026-11-13 보존 Raw에는 H0IOCNT0 trade/IV frames가 없어 IV/premium overlay는 synthetic.
- 실제 broker 주문·정정·취소·체결 응답, provider idempotency, authoritative ACK/receipt, broker reconciliation watermark, 외부 side-effect exactly-once.
- 실제 late-fill, terminal-close, broker position/잔고 대사 의미.
- 수수료·세금·슬리피지·증거금 및 실제 계좌 위험 한도.
- 거래일/휴장일 달력의 공식 authority와 실제 운영 시각/세션 규칙.
- M-001: 서로 다른 run_id 프로세스가 동시에 시작할 때 전역 시작 잠금/lease 보장 미확인. 다중 인스턴스 실행 금지.

Synthetic PnL은 검증 fixture 산출값이며 수익성·시장 적합성·거래 가능성 증거로 사용하지 않는다. 공식 기준은 Stage 6에서 실제 KIS와 field-by-field 대조하기 전까지 UNKNOWN/OPEN으로 유지한다.

## 5. Stage 6 체크리스트 현황

| Stage 6 항목 | 현황 | 준비도 메모 |
| --- | --- | --- |
| 6-1 실계좌·API 연결 | NOT STARTED / 금지 | 계좌·권한·키·토큰·네트워크 확인 전. 현재 지시서상 실행 금지 |
| 6-2 공식 기준 필드별 대조 | NOT STARTED | identity/multiplier/tick/tradability/order/fill/fee/tax/margin 등 실제 기준 미대조 |
| 6-3 실제 provider 연결 | NOT STARTED | U19 broker position, U21 quote, 계좌 snapshot 실조회 미수행 |
| 6-4 비용·증거금 실측 | NOT STARTED | 실제 fee/tax/slippage/margin 관측 없음 |
| 6-5 운영 위험값 확정 | BLOCKED_BY_USER_DECISION | 1-C 및 미확정 값 null/fail-closed |
| 6-6 소액 파일럿 설계 | NOT STARTED | 자본 상한·일일 손실·중단/확대 기준 미확정 |
| 6-7 모니터링·킬스위치 | DESIGN_ONLY | T7 설계만 존재. 실제 알림/킬스위치 구현·검증 없음 |
| 6-8 법·세무·계약 | USER_CHECK_REQUIRED | 파생상품 거래 요건·세금 등 사용자 확인 필요 |
| 6-9 다중 증권사 | OUT_OF_SCOPE | 단일 provider 이후 단계 |
| 6-10 최종 Go/No-Go | NOT APPROVED | 사용자 서면 승인 없음. 실주문 경로 비활성 유지 |

## 6. 최종 판정 및 다음 게이트

- Stage 0~4: 현재 A10의 승인 범위에서 완료.
- Stage 5: 본 준비도 보고서 작성 완료.
- 전체 투자 준비도: **NOT_READY_FOR_LIVE**. S6 validation-only/shadow 증거만 통과.
- 1-C 계좌 위험값 null/fail-closed로 S6 신규 진입은 차단된 상태를 유지한다.
- Stage 6은 본 보고서로 자동 개시하지 않는다. 별도 서면 승인 전 실계좌·Live·REAL_VTS·주문 API·실제 provider 연결·신규 데이터 수집은 금지한다.
- 다음 가능한 작업은 Stage 6 승인 준비를 위한 비실행형 결정 정리뿐이다. 실주문 경로 활성화는 6-10 사용자 서면 Go 승인 전까지 금지한다.

## 7. 기준 자료

- Notion No.1940: S6 자연 신호 validation-only E2E.
- Notion No.1941 / No.1953: T4 매트릭스 및 종료 판정.
- Notion A10 결함 대장: D-001~D-024.
- Notion No.1954 / No.1955: Shadow replay 및 재현성.
- Notion No.1957~1958: D-024 및 Stage 4-3/4-4 결정·운영 설계.
- Notion No.1959~1960: D:/E: 백업, 사용자 승인 예외, Stage 4-6 문서.