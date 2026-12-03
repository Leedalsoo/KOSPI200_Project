# A10 Stage 5 — S6+S9 실투자 준비도 보고서

- 작성일: 2026-12-03 KST
- 저장소: Leedalsoo/KOSPI200_Project / Project200
- 후보: S6 → S9 순차 검증, 1전략 / 1계약
- 판정: **STAGE5_COMPLETE / NOT_READY_FOR_LIVE / VALIDATION_ONLY_SCOPE_PASS**
- Stage 4-3: **SELF_ADVERSARIAL_REVIEW_ACCEPTED_BY_USER / INDEPENDENT_REVIEW_NOT_PERFORMED / PRELIVE_REVIEW_REQUIRED**

> Stage 5 보고서 완료는 실투자 준비 완료나 주문 허용을 뜻하지 않는다. 사용자는 ChatGPT 자체 적대적 검토를 현재 단계의 증거로 인정했으며, 실거래 전 별도 재검증·재검토를 요구했다.

## 1. 후보 전략 및 사용자 결정

| 항목 | 결정 / 상태 | 제한 |
| --- | --- | --- |
| 1-D 후보 | S6 → S9 | 순차 검증, 1전략·1계약. 동시 운영 실행 미인증 |
| S6 lifecycle | first_rank=5, timeout_split=per_order | validation-only 후보값, Live 운영 승인 아님 |
| S9 전략 | 독립 ATM PUT + ATM CALL BUY/BUY overnight, 15:00 KST 진입 | 동일 strike / nearest standard expiry 요구. 공식 identity·거래가능성 미검증 |
| S9 청산 | 다음 거래일 공식 시가와 전일 공식 종가 비교. 절대 변동률 1.00% 이상이면 양 leg CLOSE_INSURANCE, 미만이면 양 leg STOP_LOSS | 공식 입력 누락/출처 불명 시 사람 확인 |
| S9 재시도 | 5분 timeout → 취소 및 terminal 확인 → 5분 대기 → 잔여 BUY 수량만 재시도 | 전체 원수량 재전송 금지 |
| S9 한쪽 체결 | 실제 체결 leg overnight 보유 | pair flat 허위 투영 금지, open lot 중 reservation 해제 금지 |
| S3/S4 | 제외 | S4 DISABLED |
| S1/S2/S5/S7/S8 | 이번 후보에서 제외 | 영구 제외 아님 |
| 1-A / S5 | D2–D8 미결, 신규 진입 fail-closed / close-only | 운영값 임의 확정 금지 |
| 1-B / S2 | 위험한도 12개 및 U17/U18/U19/U21 미결, null/fail-closed | 투입 불가 |
| 1-C 계좌 위험 | 일일 손실한도, 자본배분/우선순위, 동시 보유한도 미확정 | null/fail-closed, 신규 진입/운영 allocator 불가 |
| 1-E 잔여 | S8 수량, Track7 No.1885 정책, K-3 처분 미결 | 삭제 없음. No.1885는 S7 전용이며 S9 증거가 아님 |
| 백업 | D: 1차 + E: 2차 인정 | 사용자 승인으로 외장/오프사이트 요건 면제. 동일 PC 내부이므로 물리적 독립 재해복구 아님 |

## 2. Stage 0~3 판정

- **Stage 0 기준선:** No.1546 진행표를 최신 A10 기록으로 보완했다. 결함 대장에는 T4 실제 결함 및 재발 방지 근거를 기록했고 D-035까지 반영했다. K-3 재조회 결과 원격 work/* 12개 중 Project200 ancestry 포함 4개, 미포함 8개이며 보호 브랜치 3개(master, Project200_First, archive)는 보존한다. 삭제·강제 동기화·Root 정리는 하지 않았다. K-3 처분은 사용자 결정 대기.
- **Stage 1 사용자 결정:** S6+S9, 순서 S6→S9, 1전략·1계약 확정. 미결 운영값은 null/fail-closed 또는 후보 제외로 유지.
- **Stage 2 자연 신호 E2E:** S6 No.1940: 4,632 events / 3 natural signals / 4 fills / 최종 account·PositionLot flat. S9 No.1978~1980: coverage, fee-inclusive FAST/DETAILED natural-signal E2E, spec v0.3 및 KST D-031 수정. 두 전략 각각 PSB_PASS(validation-only; bounded individual natural-signal path). No.1981의 공유 Runtime 8개 시나리오 PASS이나 deterministic test-driver orchestration이며 실제 통합 adapter/동시 운영 실행 인증은 아니다. 종합 STRATEGY_ACCEPTANCE_PARTIAL / NOT_CERTIFIED_FOR_OPERATION.
- **Stage 3 T4:** S6/S9 12개 결함 유형 매트릭스 빈칸 0, 서로 다른 영역의 집중 라운드와 full pytest/validation_only 전수 결과는 No.1985~1989. D-032~D-035는 재현 후 수정·회귀검증 완료. D-035는 SQLite 동일 store 동시 projection 중복 append 결함이며 duplicate check를 BEGIN IMMEDIATE transaction 내부로 이동했다. D-035 검증: durable-store 11 passed, validation_only 190 passed, full pytest 1,930 passed / 0 failed / 0 skipped. T4는 현재 후보의 validation-only 범위에서 CLOSED_BOUNDED이며 Live/provider exactly-once 인증이 아니다.

## 3. Stage 4 검증·운영 문서

| 단계 | 결과 | 근거 / 한계 |
| --- | --- | --- |
| 4-1 T5 shadow replay | VALIDATION_ONLY_PASS | S6: 59,475 events / 4 signals / 4 fills / final flat. S9: 보존 지수 23,332 observations; 각 분기 46,668 events; +1.20% CLOSE_INSURANCE 및 +0.50% STOP_LOSS; FAST/DETAILED parity; 각 4 fills / final flat |
| 4-2 재현성 | COMPLETE | clean worktree full pytest 2회 연속 각 1,928 passed / 0 failed / 0 skipped. registry 99/99 SHA 확인 후 97 임시 파일 복원·테스트 후 제거, 원본 변경 없음 |
| 4-3 검토 | 사용자 수용으로 Stage 5 진행 허용 | ChatGPT 자체 적대적 검토를 사용자가 인정(No.1996). 별도 reviewer 검토는 수행되지 않음. 실거래 전 별도 재검토 필수 |
| 4-4 T7 | COMPLETE / DESIGN_ONLY | S6→S9 사전·장중·사후 점검, 정지/재개, 장애 복구 및 사람 개입 문서. 자동 운영 활성화 아님 |
| 4-5 백업 | COMPLETE (사용자 승인 예외) | D:/E: 각 32,756 files / 23,632,128,716 bytes; 핵심 SHA 16/16; D: 복원 리허설 16/16. E:는 동일 PC 내부 NVMe, offsite 아님 |
| 4-6 운영 문서 | COMPLETE | SSOT 요약, 일일 체크리스트, 롤백/복구 절차 최신화 |

### Shadow replay의 한계

S9 보존 Raw SHA e1267bfe1e6d0638044f395f43a6ada525423c1c18920369f3ee0707ba2d8a40, manifest SHA 572245f40603b001b4791f8b8283966a4de79e0ae6188b09a4ba61ecbbd53cc2, KIS Index Master SHA eb78597df59de187cb198b2c65ea50bd5e4892ac92d1e2cc4577c98598b9e3c7. H0IOCNT0 option execution records는 0건이다. 옵션 bid/ask/mid/IV/Greeks, option prices, expiry/calendar, multiplier 100,000, fee KRW 125/fill 및 risk inputs는 합성/미검증이다. 이전 공식 종가가 아닌 proxy와 다음 세션 open overlay를 사용했다. Synthetic PnL은 수익성·실제 체결 가능성 증거가 아니다.

## 4. 합성·가정 의존 및 미검증 항목

1. KIS 공식 Option Master의 symbol/expiry/strike/PUT-CALL mapping 및 실제 거래 가능 계약.
2. 공식 multiplier, tick size/grid, strike grid, 가격·호가 단위.
3. 공식 quote/execution schema, timestamp/freshness, official close/open, 휴장일·만기 달력.
4. 실제 IV 단위·정규화·Greeks 및 CALL/PUT pair 허용치.
5. 계좌별 fee/tax, slippage, margin, 실제 자금 경합·자본배분.
6. 1-C 계좌 일일손실한도, 전략별 배분/우선순위, 동시 보유한도(null/fail-closed).
7. 실제 주문/정정/취소/체결 ACK, provider idempotency, broker reconciliation watermark, 실제 late-fill 및 terminal-close.
8. 실제 통합 S6/S9 adapter 및 운영 allocator.
9. D:/E:는 동일 PC 내부이며 PC 전체 손실에 대한 offsite 복구를 보장하지 않는다.

## 5. Stage 6 체크리스트

| 항목 | 상태 | 실거래 전 필요 조치 |
| --- | --- | --- |
| 6-1 실계좌/API 연결 | NOT STARTED / 금지 | 별도 서면 승인, 자격증명 보안 설계 |
| 6-2 공식 기준 field-by-field 대조 | NOT STARTED | KIS/KRX identity·multiplier·tick·tradability·schema·calendar·비용·증거금 대조 |
| 6-3 실제 provider 연결 | NOT STARTED | U19 broker position, U21 quote, 계좌 snapshot 및 reconciliation |
| 6-4 실제 비용·증거금 모델 | OPEN | 계좌별 fee/tax/slippage/margin 관측 |
| 6-5 운영 위험값 | BLOCKED_BY_USER_DECISION | 1-C 수치·단위 확정 또는 전략 제외 |
| 6-6 소액 파일럿 | NOT STARTED | 자본 상한, 전략/계약 수, 손실·중단·확대 기준 |
| 6-7 모니터링·킬스위치 | DESIGN_ONLY | 구현, 알림 전달 및 수동 정지 실증 |
| 6-8 법·세무·계약 | USER_CHECK_REQUIRED | 파생상품 거래 요건·교육·예탁금·세무 확인 |
| 6-9 다중 증권사 | OUT_OF_SCOPE | 단일 provider 파일럿 후 재검토 |
| 6-10 최종 Go/No-Go | NOT APPROVED | 모든 게이트 후 사용자 서면 승인 전 주문 경로 비활성 |

## 6. 실거래 전 필수 재검증·재검토

No.1996 사용자 결정에 따라 현재 ChatGPT 검토 수용은 Stage 5 진행에만 적용한다. 실거래 전에는 별도 시점의 재검증·재검토를 반드시 수행한다.

- 최신 Project200 HEAD와 SSOT를 기준으로 반증 중심 검토를 다시 수행한다.
- KIS/KRX 공식 계약 identity·승수·tick·거래가능성·만기·캘린더 및 quote/execution 필드를 대조한다.
- 실제 provider ACK, 취소/정정/부분체결/late-fill/terminal-close 및 계좌 Position 대사를 검증한다.
- 실제 fee/tax/slippage/margin을 관측하고 1-C 운영 위험값을 확정하거나 해당 전략을 제외한다.
- 전체 회귀, 데이터 provenance, backup/restore, kill switch 및 사람 개입 런북을 재검증한다.
- 통과하더라도 Stage 6-10 사용자의 별도 서면 Go/No-Go 승인 전 실주문 경로를 활성화하지 않는다.

## 7. 최종 판정

**Stage 5 보고서 작성 완료. 실투자 준비 상태는 NOT_READY_FOR_LIVE.**

통과한 것은 현재 S6+S9 후보의 제한된 validation-only 자연 신호 경로, shadow replay, T4 범위 내 회귀 및 문서·백업 검증이다. 계좌 위험값, 공식 계약·시장 기준, 실제 provider·비용·증거금 및 운영 kill-switch는 미확정/미검증이다. Stage 4-3은 ChatGPT 자체 검토를 사용자가 인정해 Stage 5 진행을 허용한 것이며, 별도 독립 reviewer sign-off를 뜻하지 않는다. Stage 6 및 실거래는 별도 승인 전 금지.

## 8. 근거 Notion

- No.1982 Stage 2-6 S6/S9 종합 판정
- No.1990 Stage 4-1 shadow replay
- No.1991 Stage 4-2 reproducibility
- No.1992 Stage 4-3 D-035 review
- No.1993 Stage 4-4/4-5/4-6 alignment
- No.1996 사용자 Stage 4-3 검토 수용 결정
