# A19 — 실계좌 개설 전 최종 준비 보고서 (2026-12-08)

## 1. 종합 판정

**실투자 준비 판정: NOT_READY_FOR_LIVE**

A19 범위에서 수행한 작업은 validation-only다. 실계좌·실주문·KIS 인증/API·REAL_VTS·신규 데이터 수집·운영 자본/위험값 설정은 수행하지 않았다. 독립 검토는 사용자 요청에 따라 보류 중이며 Zone R 진입 전 필수 조건으로 남는다.

고정 문구:

> 합성·가상 결과는 배관 검증일 뿐이며 실제 브로커 동작, 체결 품질, 수익성, 계좌 한도는 입증되지 않았다. 독립 검토는 수행되지 않았다. 실투자 준비 판정: NOT_READY_FOR_LIVE.

## 2. 지금 끝낸 것

| 영역 | 완료 범위 | 판정 / 한계 |
|---|---|---|
| 데이터 이력 | 54-file delta, 2026-10-01 WS sidecar, 10/12·10/13 REST manifest/raw, 200 manifests의 41 discrepancy 재대조 | PARTIAL / OPEN. 과거 path-level baseline 부재로 삭제·손실 단정 불가. 외부 참조 sidecar는 원본 manifest 대체 아님 |
| Stage 2 | 기존 전략별 synthetic signal/replay 증거 재사용, S3 timestamp conflict 및 S2 U17 등 미완료 칸 판정 | PARTIAL / OPEN. 30 completed RT 미달, PnL/수익성 PSB_UNVERIFIED |
| Stage 3 | A18 값 기준 기존 비용·위험 stress 재사용, ±1 step 가능 여부 평가 | PARTIAL. step·자본·실비용 미정 축은 BLOCKED_PARAMETER_STEP_UNDEFINED / MEASURE_LATER |
| Stage 4 | 8개 공유 전략(S4 제외) synthetic account ledger, 42 execution IDs, peak reserve 3,997,766 KRW, assumed budget 5,000,000 KRW, net PnL 314,250 KRW, max DD 303,000 KRW, final flat | VALIDATION_ONLY_PASS(scope=SYNTHETIC_ACCOUNT). 단일 StrategyHub natural-signal full runtime은 PLUMBING_ONLY |
| Synthetic broker | ACK delay, depth shortage, queue priority: 8개 전략 계열 × 3개 시나리오 = 24 tests | VALIDATION_ONLY_PASS(scope=SYNTHETIC_BROKER_MODEL). 실제 브로커 증거 아님 |
| A18 설정 파일 | USER_PARAMETERS.yaml 220 A/B + C 164 reference 유지, 안전 주입 경로 8개 확인 | 7개 신규 schema mapping + S7 기존 canonical mapping. 83 구조 변경 필요, 23 동작 변경 보류 |
| Control Tower UI | 읽기/편집, 즉시 validate, 영향표, sync dry-run preview, 사용자 확인 후 YAML 한 파일 저장 기능 | VALIDATION_ONLY_PASS(scope=Control-Tower-synthetic-parameters-UI). UI sync apply/commit/push 없음. 전략/kill-switch는 표시 전용 |
| 독립 검토 | 패키지와 증거 목록 유지 | DEFERRED_BY_USER / NOT PERFORMED |

### 핵심 수치의 해석

Stage 4의 손익·reserve 수치는 합성 계좌의 내부 일관성 확인 값이다. 실제 시장의 전략 성과, 계좌 가능 수량, 실브로커 체결률로 해석하지 않는다. 모든 전략의 30 completed round trips 기준은 미충족이다.

## 3. 계좌 개설 또는 별도 실데이터 승인 후 가능한 검증

| 검증 항목 | 필요한 인증·계정 | 필요한 데이터 | 실행 전 고정할 합격 기준 | 결함 연결 |
|---|---|---|---|---|
| 실제 주문 ACK·거부·취소·부분/지연 체결 | KIS 계정·승인된 API 인증 및 별도 Zone R 서면 승인 | client/order ID, broker order ID, ACK/reject/cancel/fill notices, execution ID, server/receive timestamps | 요청-ACK-취소-체결 lineage 100% 연결, 중복 execution 0, 취소 경합 후 잔량/포지션 정합, 미확정 주문 blind retry 0 | H-01, M-02 |
| 연속 호가 깊이·큐·체결 가능성 | 계좌 권한 및 주문/호가 데이터 이용 승인 | 주문 시점 전후 bid/ask L2, depth, queue/priority 관측, quote timestamps | 사용자 승인 D7 기준(quote age ≤2s, spread/mid ≤10%, top depth ≥ 주문수량) 충족 여부를 전 주문에 기록. 미충족 주문은 진입 차단. 큐/체결률은 별도 측정 결과로 보고 | H-02, H-03, M-02 |
| 계좌별 수수료·세금·증거금 | 계좌 유형과 증권사 약정 조건 확인 | 계좌 수수료표, 거래세·세금, 종목별 증거금/담보율, 실제 체결 명세 | 주문·체결 명세와 비용 원장 차이 0원 단위로 대사. 실제 reserve가 계산값과 일치하고 미확정 담보 조건 0 | M-02 |
| 공식 Option Master·승수·틱 | 공식 KIS/KRX 자료 접근 및 계좌 상품 거래 가능 확인 | 동일 기준일 Option Master, 표준/미니 구분, 만기·행사가·콜풋·승수·틱 | 모든 거래 후보의 계약 정체성 및 승수·틱이 공식 Master와 정확히 일치. 불일치 0 | H-04, M-04 |
| S2 U17 데이터 계보·IV 기준 | 계좌 개설과 별개로 실제 데이터 수집 승인 필요 | 동일 세션 REST/WS chain, underlying anchor, IV unit/timezone/event time, Master identity | 동일 계약·세션·기초자산 anchor가 연결되고 IV 단위/시간대가 명시됨. 미연결/모호 값 0 | H-04, M-01 |
| S3 자연신호 재생 | 계좌 인증 불필요. 보존된 적합 데이터 또는 별도 수집 승인 | 동일 timestamp underlying/option quote, 3m signal input | 동일 시각 underlying 충돌 0, 자연 신호 재생과 입력 provenance 재현 가능 | M-03 |
| S9 공식 시가·종가·진입 시각 | 공식 KRX/KIS 기준 데이터와 사용자 정책 결정 | 공식 일별 open/close, 기준 시각, S9 policy source | 공식 lineage 일치 및 S9 진입 시각 OPEN_MISMATCH 해소. 값은 검증 전 사용자 결정 | H-05, OPEN_MISMATCH |
| 재시작 후 실제 주문·포지션 대사 | 승인된 계좌/API와 장애 복구 테스트 권한 | 재시작 전후 broker open orders, executions, positions, cash/margin | 미대사 주문·체결·포지션 0, 중복 주문 0, 신규 진입은 대사 완료 후에만 허용 | H-01, M-02 |

합격 기준은 실행 전에 문서화하고, 검증 결과를 확인한 뒤 유리하게 완화하지 않는다. 표의 기준을 충족해도 별도 독립 검토와 Zone R 승인을 대체하지 않는다.

## 4. 사용자 입력·결정 대기 (값 공란 유지)

| 항목 | 사용자 입력 / 결정 |
|---|---|
| 계좌 자본(KRW) | ____________________ |
| 운영 위험 한도(KRW 및 비율 적용 범위) | ____________________ |
| 실제 계좌 수수료·세금 | ____________________ |
| 실제 계좌 증거금·담보 조건 | ____________________ |
| 실데이터 수집 승인 여부·범위 | ____________________ |
| 독립 검토자 지정 및 검토 완료 | ____________________ |
| S4를 격리 검증 밖 기본 런타임에 편입할지 여부 | ____________________ |
| S9 진입 시각 15:10 vs 15:00 | ____________________ |
| S7 trailing drawdown manifest 0.20 vs direct default 0.10 | ____________________ |
| S9 공식 multiplier/open-close lineage 확인 | ____________________ |

계좌 자본과 운영 위험값은 null / fail-closed 유지. 사용자가 실제 사실과 결정값을 입력하기 전에는 UI·설정 파일에서 자동 추정하거나 채우지 않는다.

## 5. 운영 절차 및 체크리스트

### 일일 운영 전

- [ ] 공식 거래일·세션·만기·계약 정체성 확인
- [ ] 데이터 feed 연결, 수신 시각, stale/누락 상태 확인
- [ ] Option Master의 표준/미니, 승수, 틱, 만기 확인
- [ ] 계좌 자본·수수료·증거금·위험 한도 사용자 승인값 확인
- [ ] 위험 단조성·신규 진입 허용 상태·전략별 승인 상태 확인
- [ ] 주문/체결/포지션 대사 완료 여부 확인

### 운영 중 / 거래 중지

- [ ] 미확정 주문, stale quote, 계약 불일치, 위험 한도 초과 시 신규 진입 차단
- [ ] 킬스위치 발동 기준과 담당자·연락 경로를 별도 운영 문서에 사전 고정
- [ ] PANIC HALT/킬스위치 동작은 실계좌 승인 후 별도 검증. A19 UI에서는 조작 불가
- [ ] 수동 blind retry 금지. 주문·체결·포지션 대사 전 신규 진입 금지

### 장애·재시작·복구

- [ ] 프로세스 종료 전 미체결·부분 체결·취소 요청 상태 보존
- [ ] 재시작 후 broker open orders/executions/positions와 내부 원장 대사
- [ ] late fill 가능성이 해소되기 전 동일 주문 재전송 금지
- [ ] 대사 불일치가 남으면 fail-closed 및 운영 담당자 승인 전 거래 재개 금지

### 백업

- [ ] D:/E: 백업의 파일 수·크기·SHA 검증
- [ ] D:/E:는 동일 PC 내 백업이며 off-site 백업이 아님을 인지
- [ ] off-site 백업은 사용자 면제 결정 상태를 유지하며 A19에서 새로 구성하지 않음
- [ ] 복구 테스트는 원본 보존본을 덮어쓰지 않는 별도 복제본에서 수행

## 6. 최신 미해결 결함 원장

| 등급 | ID | 내용 | 상태 |
|---|---|---|---|
| High | H-01 | 실제 broker order/fill/execution identity 증거 0 | OPEN |
| High | H-02 | 실제 연속 depth·queue·fillability 미확인 | OPEN |
| High | H-03 | H0IOCNT0/H0IOASP0 mock 지원 불가 및 VTS feed capability 미확인 | OPEN |
| High | H-04 | S2 REST/WS option chain 분리, same-session Master/underlying/IV 연결 미완료 | OPEN / BLOCKED_U17 |
| High | H-05 | S9 공식 일별 시가·종가 lineage 미확인 | OPEN |
| Medium | M-01 | IV 단위·timezone·event-time·CALL/PUT skew 미확인 | OPEN |
| Medium | M-02 | 계좌별 수수료·세금·증거금, slippage-to-fill, queue, ACK/fill latency 미확인 | OPEN |
| Medium | M-03 | 2026-10-01 WS sidecar는 외부 참조만 존재; 원본 sidecar provenance 결손 | PARTIAL / OPEN |
| Medium | M-04 | S4 Greeks/hedge identity·multiplier·lot은 fixture assumption, 격리 전용 | OPEN |
| Medium | M-06 | 2026-10-12/13 REST manifest와 raw row 수 불일치 | OPEN |
| Medium | M-07 | S2 U18 synthetic stress loss가 test-only trigger 초과; production defect 판정 아님 | OPEN / SYNTHETIC OBSERVATION |
| Low | L-01 | No.1534 대비 54 files / 144,971,797 bytes 차이; path-level 과거 기준본 없음 | 단정불가 / OPEN |
| Open mismatch | OM-01 | S9 entry time 15:10 vs 15:00 | OPEN_MISMATCH |
| Open mismatch | OM-02 | S7 trailing drawdown manifest 0.20 vs direct default 0.10 | OPEN_MISMATCH |

독립 검토 패키지: reports/synth/A15_W5_INDEPENDENT_REVIEW_AND_BRANCH_DISPOSITION_20261207.md 및 reports/synth/A15_DATA_LINEAGE_RECONCILIATION_20261207.md. **독립 검토 수행 상태: NOT PERFORMED / DEFERRED_BY_USER.** Zone R 진입 전 필수 조건이다.

## 7. 사용자 입력 양식 (값 미기입)

| 설정 항목 | 값 | 단위 | 출처/증거 | 승인자·일자 |
|---|---|---|---|---|
| 계좌 자본 |  | KRW | 사용자 계좌 사실 |  |
| 거래 1건 위험 한도 |  | KRW / % | 사용자 승인 |  |
| 일 손실 한도 |  | KRW / % | 사용자 승인 |  |
| 주 손실 한도 |  | KRW / % | 사용자 승인 |  |
| 동시 위험 한도 |  | KRW / % | 사용자 승인 |  |
| 최대 낙폭 중단 한도 |  | KRW / % | 사용자 승인 |  |
| 수수료·세금 |  | KRW / 계약 | 증권사 계좌 조건 |  |
| 증거금·담보 |  | KRW / % | 증권사 계좌 조건 |  |

값은 공란이다. 운영 위험값을 이 문서에서 설정하지 않는다.

## 8. 관련 산출물

- G0 잔여 항목 장부: docs/A19_G0_REMAINING_WORK_LEDGER_20261208.md
- P1 데이터 이력: reports/synth/A15_DATA_LINEAGE_RECONCILIATION_20261207.md
- P2 Stage 2~4: reports/synth/A19_STAGE2_4_SYNTHETIC_GAP_CLOSURE_20261208.md
- P3 합성 브로커: reports/synth/A19_SYNTHETIC_BROKER_MATRIX_20261208.md
- P4 하드코딩 분석: reports/synth/A19_HARDCODED_PARAMETER_INJECTION_AUDIT_20261208.md
- P5 UI: tests/interfaces/control_tower/test_user_parameters_ui.py, interfaces/control_tower/
- A18 설정 가이드: docs/USER_PARAMETERS_GUIDE.md

## 9. 종료 검증

- Fresh isolated checkout at baseline HEAD 4c88345e49bf31dd616e946296ba5619ca51a5c4 with preserved A17/No.1534/FRESH61 fixture set and A19 overlay: full pytest **2,183 passed / 0 failed / 5 skipped** (263.83s).
- Focused A19 settings/UI/synthetic broker/config suite: **54 passed**.
- compileall(core/application/verification/interfaces): PASS.
- git diff --check: PASS.
- USER_PARAMETERS validate: PASS (220 schema parameters, C 164 read-only, capital null/fail-closed).
- sync --dry-run: diff 0; 70 mapped target values unchanged.
- app.js and user_parameters.js node --check: PASS.
- A19 implementation and final-status documentation commits were pushed to origin/Project200 by non-force fast-forward; local HEAD = origin/Project200.
- Baseline comparison against unchanged HEAD 4c88345e49bf31dd616e946296ba5619ca51a5c4 with the same fixture set: **2,152 passed / 0 failed / 5 skipped** (267.65s). A19 adds 31 passing tests; skips remain 5; new failures 0 and new skips 0.

## 10. 최종 결과 표

| 작업 | 결과 판정 | 산출 | 남은 OPEN | 사용자 결정 필요 |
|---|---|---|---|---|
| G0 장부 | VALIDATION_ONLY_PASS | A19 G0 ledger | 없음(잔여 항목별 판정 완료) | 없음 |
| P1 데이터 이력 | PARTIAL / OPEN | A15 W2 report + external sidecar | L-01, M-03, M-06, 41 manifest discrepancies | 별도 실데이터 승인 또는 기존 이력 증거 |
| P2 Stage 2~4 | PARTIAL / OPEN | Stage 2–4 synthetic gap closure | S2 U17, S3 timestamp, 30 RT, Stage 3 step, StrategyHub PLUMBING_ONLY | 실제 데이터/정책·실계좌 후 검증 |
| P3 합성 브로커 | VALIDATION_ONLY_PASS(scope=SYNTHETIC_BROKER_MODEL) | 24 tests, fixed matrix | 실제 ACK/fill/cancel/depth/queue PSB_UNVERIFIED | Zone R approval |
| P4 하드코딩 114건 | VALIDATION_ONLY_PASS(scope=A19-hardcoded-injection-audit) | 8 safe / 83 structural / 23 hold | 83 구조 변경, 23 동작 변경 보류 | 보류값·구조변경 정책 결정 |
| P5 설정 화면 | VALIDATION_ONLY_PASS(scope=Control-Tower-synthetic-parameters-UI) | Control Tower settings UI + 54 focused tests | risk fields without source show NOT_PROVIDED | 사용자 YAML 값 입력·확인 |
| P6 최종 준비 보고서 | VALIDATION_ONLY_PASS(scope=pre-live-preparation-package) | 본 보고서 및 H/M/L 결함 원장 | NOT_READY_FOR_LIVE; independent review not performed | 자본·위험·실데이터 승인·독립 검토자·Zone R 서면 승인 |

## 11. 최종 결론

A19 범위의 실계좌 개설 전 잔여 작업은 검증 전용으로 정리했다. P1/P2의 OPEN은 실제 증거·데이터 또는 사용자 결정이 필요한 항목이므로 닫지 않는다. 독립 검토와 Zone R 진입은 별도 조건으로 남는다.

**A19 완료. 실계좌 개설 전 잔여 작업 종료. 다음은 사용자 결정(실데이터 수집 승인, 자본·위험값, 독립 검토자)과 Zone R 서면 승인 대기.**
