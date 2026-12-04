# A10 Stage 4-4 ? current S6?S9 scope addendum (2026-12-03)

> This addendum supersedes the historical S6-only scope below for current A10 execution. No.1958 remains valid as historical S6 design evidence; current candidate scope is S6 followed by S9.

## Current candidate and authority

- 1-D current candidates: S6 then S9, sequentially, one strategy / one contract at a time. Simultaneous operational execution is not certified.
- S6 validation-only candidate: first_rank=5, timeout_split=per_order. These are not Live operating approvals.
- Stage 1-C account daily-loss limit, strategy capital allocation/priority and maximum concurrent positions remain null/fail-closed. New entries are blocked.
- This is a DESIGN_ONLY runbook. It does not activate automation, Live, REAL_VTS, a real account, order/provider APIs, collectors, schedulers or operating settings.

## S9 lifecycle operating rules

- Strategy: independent ATM PUT + ATM CALL BUY/BUY overnight pair; 15:00 KST entry; nearest standard expiry and same strike are policy requirements, but official contract identity/tradability remain unverified until Stage 6.
- Next session: compare verified official open against previous verified official close. Absolute move >=1.00% closes both legs under CLOSE_INSURANCE; below 1.00% exits both legs through the specified stop-loss path. If official inputs are missing or provenance is uncertain, do not infer a market decision; halt the validation run and require human review.
- Retry: 5-minute timeout ? cancel request ? confirm cancellation/terminal state ? wait 5 minutes ? retry residual BUY quantity only. Never resend the original full quantity.
- One-leg fill: preserve the actually held leg overnight. Do not project the pair as flat or release the group reservation while an open lot remains.
- Restart: restore S9 durable reservation/retry journal and execution projections. Restored quote freshness is false. If reservation/retry is unresolved, block new S9 entry and automatic retry until a human reconciles cancel/terminal evidence with ExecutionReport, PositionLot, FeeLedger and Bridge projection. Preserve the reservation while any lot remains open.
- D-035 is fixed for same-store concurrent validation-only projection appends. It does not prove cross-process exactly-once, broker ACK, provider idempotency or real execution semantics.

## Daily human workflow

### Before validation/shadow run
1. Record date, KST, branch/commit, run ID, strategy ID, one-contract scope, input manifest and SHA-256.
2. Verify strategy-specific preconditions: S6 lifecycle candidate values; for S9, paired PUT/CALL strike and expiry consistency, source identity, quote freshness and timestamps.
3. If any official identity, multiplier, tick, tradability, fee, margin or calendar field is absent, mark UNKNOWN and remain validation-only. Do not promote synthetic fixture values to operating values.
4. Verify 1-C remains fail-closed; no new-entry path may be considered operationally enabled.

### During run
1. Monitor stale/missing/crossed quotes, identity mismatch, time reversal, duplicate callbacks, partial fills, cumulative quantity, unresolved intent, reservation, risk rejection and ledger/PositionLot divergence.
2. For S9, separately track PUT and CALL fill quantities. A one-leg fill remains a held position; it is not a completed pair.
3. Any restart with unresolved reservation/retry requires human reconciliation; no automatic resubmit or new entry.

### After run
1. Reconcile signal ? risk ? OMS ? virtual execution ? PositionLot/Group ? FeeLedger/PnL ? close ? flat ? trace.
2. Record any open leg, residual quantity, cancellation evidence, retry attempts and human decision.
3. Mark PASS only for the exact validation-only scope tested. Any unresolved state becomes REVIEW_REQUIRED/HALTED.

## Status and approval boundaries

- DISABLED is the default. PRECHECK ? VALIDATION_ONLY or SHADOW_REPLAY requires an explicit human run decision.
- HALTED never auto-transitions to RUNNING. Resume requires a human to inspect evidence and re-run PRECHECK.
- This document does not authorize simultaneous S6+S9 execution, an operational allocator, real orders or Live readiness.
- Stage 4-3 independent review remains pending for the current S6+S9 scope. Stage 4-4 is a design-only scope update, not a substitute for that review.
- Stage 4-5 backup and Stage 4-6 document completion are reused from No.1960. D:/E: are same-PC local copies under the user's explicit exception; they are not physically independent disaster recovery.

# A10 Stage 4-4 — 반자율 운영 설계서 (T7)

- 작성일: 2026-12-02 KST
- 기준: A10 (2026-11-30), Notion SSOT No.1957 및 사용자의 ChatGPT Stage 4-3 독립 검토 승인
- 범위: S6 단일 후보의 운영 절차 설계. 코드·실행기·계정·브로커 연결을 변경하지 않는 문서 전용 산출물
- 상태: DESIGN_ONLY. Stage 4-4 설계 완료는 실제 자동운영 허가나 Stage 6 승인과 무관하다.

## 1. 운영 원칙 및 현재 적용 범위

1. 사람은 운영 책임자이며, 자동화는 관측·검증·알림·기록을 보조한다. 신규 진입, 재개, 위험 예외 승인 권한은 자동화에 위임하지 않는다.
2. 기본 모드는 DISABLED. 현재 허용되는 실행은 격리된 VALIDATION_ONLY 및 과거 데이터 SHADOW_REPLAY뿐이다. Live, REAL_VTS, 실계좌, 주문 API는 Stage 6 별도 승인 전까지 사용할 수 없다.
3. 후보 전략은 S6 단독이다. S3/S4 및 기타 전략을 이 설계에 포함하지 않는다.
4. S6의 `first_rank=5`, `timeout_split=per_order`는 검증 후보 선택값이다. 1-C 계좌 위험한도는 미확정/null이므로 신규 진입은 계속 fail-closed다.
5. 합성·파생 입력은 배관 검증 전용이다. 합성 가격·IV·체결·PnL을 실제 시장 적합성이나 수익성 증거로 표시하지 않는다.
6. 미확정 identity, multiplier, tick, IV 단위, 비용, 증거금, 거래가능성은 UNKNOWN으로 유지한다. 임의의 통상값으로 채우지 않는다.

## 2. 역할과 승인 경계

| 역할 | 책임 | 금지 |
| --- | --- | --- |
| 운영 책임자(사람) | 시작/중지/재개 결정, 경보 확인, 장애 승인, 일일 결과 검토 | 미검증 값을 구두 추정으로 운영값 확정 |
| Supervisor/감독기 | 상태·freshness·정합성 감시, 정지 사유 기록, 알림 발행 | 위험 gate 우회, 자동 재개 |
| Strategy/Runtime | 승인된 validation/shadow 작업만 수행 | 미확정 위험값에서 신규 진입 |
| 데이터·증거 저장소 | 원본 보존, SHA/provenance 기록, 결과 재현 | Raw/Canonical/manifest 원본 덮어쓰기 |
| 독립 검토 | 설계·결과의 반증 검토 | 구현자와 다른 승인권한을 가장 |

현재는 실계좌 운영 권한·연결이 존재하지 않는 것으로 취급한다. Stage 6 이전에는 어떤 체크리스트도 주문 활성화 권한을 만들지 않는다.

## 3. 일일 운영 흐름

### 3.1 장 시작 전 점검

- 거래일/휴장일은 보존된 캘린더와 확인된 기준을 사용한다. 확인되지 않은 날짜는 UNKNOWN으로 남긴다.
- 실행 대상, 전략 ID, run ID, 데이터 파일 목록, 원본 SHA-256, manifest, 생성 시각, timezone, provenance를 확인한다.
- Option Master와 Quote의 symbol, expiry, strike, PUT/CALL, multiplier 및 identity source가 서로 일치하는지 확인한다.
- 호가 freshness, bid/ask 양쪽 존재 여부, crossed quote, timestamp 역전·중복, 결측 구간을 점검한다.
- IV는 단위·정규화·만기·pair 동기 조건이 승인되지 않았으면 전략 입력으로 승격하지 않는다.
- 계좌 위험값이 null인 현재 상태에서는 신규 진입 검증을 차단한다. 기존에 승인된 replay/fixture만 VALIDATION_ONLY로 수행한다.
- 모든 점검 결과를 PASS / WARN / BLOCKED_*로 남기고, WARN을 PASS로 자동 승격하지 않는다.

### 3.2 장중 감독

- 시세 수신 지연·stale, identity mismatch, timestamp 역전, 한쪽 호가 누락, 주문/체결 수량 불일치, duplicate callback, 미해결 intent, lifecycle 비평탄 상태를 지속 감시한다.
- 신규 진입 가능 여부와 보유·청산 상태를 분리해 표시한다. 신규 진입이 차단되어도 기존 상태의 관측·대사는 계속한다.
- 모든 판단은 run ID, strategy/group/leg, instrument identity, event/callback ID, source timestamp, receive timestamp, decision trace와 연결한다.
- 자동 재시도는 동일 요청의 안전성이 증명된 범위에서만 허용한다. 체결·취소·재전달의 의미가 불명확하면 재요청하지 않고 사람에게 올린다.
- 알림 미확인, 데이터 공백, 정합성 오류가 발생하면 해당 run을 정지 상태로 전환하고 원본을 보존한다.

### 3.3 장 종료 후 대사

- signal → approval/risk decision → virtual order → fill → PositionLot/Group → fee/PnL → close → flat → trace를 순서대로 대사한다.
- 주문·체결 수량, 누적체결, 부분체결 잔량, 수수료·PnL ledger, reservation 및 lifecycle snapshot의 차이를 확인한다.
- unresolved intent, 미청산 leg, 비평탄 수량, 누락 trace가 있으면 일일 결과를 COMPLETE로 표시하지 않는다.
- Raw/Canonical/manifest/합성 원본은 수정하지 않는다. 결과물은 별도 validation artifact로 생성하고 입력·출력 SHA를 기록한다.
- 당일 요약에는 신호 수, 승인/거절, virtual order/fill, flat 여부, 정지 이벤트, 데이터 결측, synthetic supplement, 미검증 항목을 포함한다.

## 4. 상태 모델과 정지·재개

| 상태 | 의미 | 허용 전이 |
| --- | --- | --- |
| DISABLED | 기본 안전 상태 | 사람의 명시적 시작 결정 후 VALIDATION_ONLY |
| PRECHECK | 사전 데이터·설정 점검 | 모든 필수 gate 통과 시 VALIDATION_ONLY, 아니면 HALTED |
| VALIDATION_ONLY | 격리된 합성/보존 데이터 검증 | 완료 시 REVIEW_REQUIRED, 오류 시 HALTED |
| SHADOW_REPLAY | 보존 데이터 재생 | 종료 후 REVIEW_REQUIRED |
| HALTED | 자동 진행 정지 | 원인·증거 확인 후 사람 승인으로 PRECHECK |
| REVIEW_REQUIRED | 결과/장애 대기 | 사람의 검토 후 DISABLED 또는 별도 승인된 검증 재실행 |

- 자동 HALTED → RUNNING 전이는 금지한다. 이 설계에는 RUNNING/Live 상태가 없다.
- 정지 시 신규 진입·재제출을 차단하고, 현재 상태·미해결 intent·원본 로그를 보존한다.
- 재개 전 사람은 원인 제거, 데이터/identity 재검증, lifecycle flat 또는 미해결 상태의 명확한 분류, 재현 테스트, 승인 기록을 확인한다.
- 재시작 시 이전 run 전체의 outbox/lifecycle recovery gate를 통과하지 못하면 X2로 차단한다. 자동 주문 재제출은 금지한다.
- 서로 다른 run ID를 가진 동시 프로세스 시작 경쟁(M-001)이 해소되기 전 다중 인스턴스 시작은 금지한다. 단일 인스턴스 운용도 현재는 validation-only 범위에 한정한다.

## 5. 정지 조건 및 조치

| 감지 조건 | 판정 | 즉시 조치 |
| --- | --- | --- |
| Option Master/Quote identity 불일치 | BLOCKED_IDENTITY | 해당 run 정지, 원본·SHA 보존 |
| stale/missing/crossed quote 또는 시간 역전 | BLOCKED_DATA_QUALITY | 신규 진입 차단, 데이터 공백 기록 |
| IV 단위/만기/pair 동기 불명 | BLOCKED_IV_INPUT | IV 기반 판단 금지 |
| open quantity 키 누락·비정수·음수 | BLOCKED_RECOVERY_STATE | X2 fail-closed, 자동 복구/재제출 금지 |
| unresolved outbox intent 또는 non-flat restart snapshot | BLOCKED_RECOVERY | 사람 대사 전 재개 금지 |
| 중복·초과체결·누적수량 불일치 | BLOCKED_EXECUTION_INTEGRITY | 추가 실행 차단, 원장·callback 보존 |
| 1-C 위험값 null 또는 위험한도 초과 | BLOCKED_RISK | 신규 진입 차단 |
| trace·ledger·PositionLot 불일치 | BLOCKED_RECONCILIATION | 결과 확정 보류, 재현 자료 보존 |
| M-001 동시 시작/전역 lease 미확보 | BLOCKED_CONCURRENCY | 두 번째 인스턴스 시작 금지 |

## 6. 장애 런북

1. **감지:** 이벤트 시각, run ID, strategy/group/leg, error code, source/receive timestamp를 기록한다.
2. **격리:** 신규 진입·자동 재제출·자동 재개를 차단한다. 운영 설정이나 token cache를 임의 변경하지 않는다.
3. **보존:** 원본 Raw/Canonical/manifest 및 기존 dirty/untracked 파일을 수정·삭제하지 않는다. 필요한 자료는 SHA 검증 후 별도 격리 worktree에 복사한다.
4. **분류:** 데이터 부족, identity 불일치, 코드 결함, 환경/권한 문제, 외부 provider 계약 미확정으로 구분한다. 데이터 부족이면 No.1534 및 최신 Notion 결정을 대조하고 보존 원본 재사용 후 validation-only 합성 보완을 적용한다.
5. **재현:** 코드 결함은 실패 테스트로 재현하고 소스 수정, 회귀검증, 명시적 파일 커밋, non-force Project200 push 및 원격 HEAD 확인까지 수행한다. 문서 기록이나 테스트만 추가하고 종료하지 않는다.
6. **검토:** 결함 대장에 번호·영역·원인·수정 커밋·재발 방지 테스트·심각도를 기록한다. 상급 결함 미해결이면 정지 유지한다.
7. **재개:** 사람의 명시적 승인 후 PRECHECK부터 다시 수행한다. 승인 전 자동 재개하지 않는다.

## 7. 경보 등급과 사람 개입

- **CRITICAL:** identity 손상, 미해결 주문 의도, 비평탄 복구 상태, 중복/초과체결 의심. 즉시 정지·즉시 사람 확인.
- **HIGH:** quote/IV freshness·시간 정합성 실패, ledger/PositionLot 불일치, 반복되는 runtime 오류. 해당 run 정지 후 원인 확인.
- **MEDIUM:** 일부 데이터 결측, 비필수 관측 누락, provenance 보완 필요. 영향 범위를 제한하고 PASS 승격 금지.
- **INFO:** 정상 완료, 일일 요약, 백업·검증 결과.

알림 전달 실패 자체도 장애로 기록한다. 알림 미수신을 정상 상태로 간주하지 않는다. 현재 단계에서 실제 알림 채널 연결·스케줄러 변경은 수행하지 않는다.

## 8. 일일 기록 템플릿

- 거래일 / run ID / branch / commit SHA
- mode / strategy / 승인자 / 시작·종료 시각
- 데이터 출처 / manifest / 입력 SHA / synthetic supplement 여부
- 사전 점검: PASS·WARN·BLOCKED 항목
- 신호·승인·거절·Virtual 주문·체결·청산·최종 flat
- 수량·identity·quote/IV freshness·ledger 대사
- 정지·재시작·재시도·사람 개입 및 승인 근거
- 미검증·미해결·다음 작업 / 결과 artifact SHA

## 9. 현재 미해결 사항 및 Stage 6 경계

- 1-C 계좌 단위 일일 손실·전략별 배분·동시 보유 한도는 null/fail-closed. S6 신규 진입은 차단 상태다.
- M-001 전역 단일 인스턴스/lease 경쟁은 Medium 후속 관찰로 남아 있으며 다중 인스턴스 운용 전 해결해야 한다.
- 공식 KIS 계약 필드, 실제 identity/multiplier/tick/tradability, IV 단위, fee/tax/margin, provider idempotency/ACK/reconciliation은 Stage 6에서만 대조한다.
- Track7 No.1885 및 S4 No.1869는 S6-only 범위 외다.
- 이 설계서는 실투자 준비 완료 선언, Live enablement, 주문 API 연결, 신규 수집, 운영 scheduler 변경을 승인하지 않는다.

## 10. Stage 4-4 완료 기준

- 장 전·장중·장 후 절차가 분리되어 있다.
- 정지·재개 상태 모델과 사람 승인 경계가 명시되어 있다.
- 장애 런북, 알림 등급, 사람 개입 지점, 일일 기록 항목이 정의되어 있다.
- S6-only 범위, fail-closed, M-001, Stage 6 금지 경계가 명시되어 있다.
- 문서 diff 검토와 `git diff --check`를 통과하고 Notion No.1546/SSOT/질문과답변에 동일 기준이 기록된다.

## A11 superseding status (2026-12-05)

M-001 is closed for the A11 validation-only S6→S9 runtime entry path: the common cross-process admission lease is acquired before runtime construction and held for the run; a second process is rejected. This does not certify generic production runtime, broker/provider ownership, ACK, or standalone adapter use. S9 remains disabled by default and unapproved for runtime.