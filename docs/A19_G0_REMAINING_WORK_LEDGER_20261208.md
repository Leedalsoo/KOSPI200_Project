# A19 G0 — 잔여 항목 장부 (2026-12-08)

**기준:** origin/Project200 = local HEAD `4c88345e49bf31dd616e946296ba5619ca51a5c4`.
**판정 원칙:** A12~A18 및 Notion No.2009~2025의 기존 증거 재사용. 통과 항목 재실행 금지. 이 장부 밖의 작업·새 엣지케이스 추가 금지. 전체 상태 `NOT_READY_FOR_LIVE`.

## 1. 기준선 및 보존

- Local HEAD = origin/Project200 HEAD = `4c88345e49bf31dd616e946296ba5619ca51a5c4`; tracked tree clean.
- 기존 미추적 파일·디렉터리 다수 존재. 전부 보존, 정리·삭제·stage 금지.
- Root AGENTS.md와 README.md 상단은 A14/A16 시점 설명(2,093 passed / 19 failed, S4 disabled, S5 pending 등)이 A17/A18 및 No.2015/2016 결정과 충돌한다.
- CURRENT_STATUS_20261207.md의 첫 A16 상태 블록도 A18 HEAD/검증 결과보다 오래됐다. 뒤쪽 A17/A18 추가 기록과 함께 재정렬 필요.
- CURRENT_BASELINE_V2.md는 스스로 이력 문서라고 명시한다. 역사 보존, 최신 SSOT로 승격하지 않는다.
- Notion No.2009~2025 확인: No.2015/2016이 S4/S5 관련 이전 결정을 대체, No.2024 A17, No.2025 A18. No.2022 독립 검토 미수행 및 work branch 보존 기록 유지. No.2026의 P0/P1/P2 현황은 별도 최신 기준으로 함께 참조.

## 2. 데이터 이력 — P1 대상

| ID | 현재 사실 | G0 상태 | P1 처리 범위 |
|---|---|---|---|
| L-01 | No.1534 집계 10,766 files / 20,975,258,623 bytes vs 현재 10,712 / 20,830,286,826; -54 files / -144,971,797 bytes. 과거 path-level 목록 없음 | 단정불가 / OPEN | 과거 경로 수준 기준본이 있는지 읽기 전용 추가 탐색. 없으면 OPEN 유지 |
| M-03 | 2026-10-01 WS Raw 1,550,825 bytes; SHA 계산됨. manifest/.sha256 sidecar 없음 | OPEN | 원본 폴더 외부에 별도 sidecar 보관 가능 여부만 검토. Raw 수정 금지 |
| M-06-10/12 | REST manifest NOT_STARTED인데 raw 4,661 rows | OPEN | raw 행·run ID·status/log 경로 대조, 원인 단정 금지 |
| M-06-10/13 | REST manifest RUNNING / last_result_count=26 / SESSION_END인데 raw 5,894 rows | OPEN | 종료·finalize 흔적 읽기 대조, 원인 단정 금지 |
| Manifest SHA/reference | 200 manifests 중 41 차이: metadata/sidecar 37, derived 1, missing refs 3. 조사 범위 내 Raw JSONL SHA mismatch 미발견 | OPEN | A15 W2의 41건만 대조·상태 갱신. 원본 변경 금지 |

근거: `reports/synth/A15_DATA_LINEAGE_RECONCILIATION_20261207.md`, Notion No.2019 및 No.2026.

## 3. Stage 2~4 합성 잔여 칸 — P2 대상

REAL_PRESERVED의 실시장 충분성 부족은 합성 검증 중단 사유가 아니다. 합성 결과는 실제 성과/브로커 증거와 합산하지 않는다. 모든 전략의 30 completed round trips 기준은 미달이며 PnL 분포는 `PSB_UNVERIFIED`.

| 전략 | Stage 2 합성 | Stage 3 합성 | Stage 4 합성 | G0 잔여 판정 |
|---|---|---|---|---|
| S1 | A8 R2 bounded E2E: 1 signal, 3 entry + 3 close fills | 27 cost combinations 완료 | 공유 ledger 참여 | 자연신호 full replay·성과 표본 30 RT 미달; 공유 natural-runtime 완주 미입증 |
| S2 | 2,072 events, 1 signal/approval, 4 entry fills 후 4 open legs; 별도 U18 stop-close 경로 1 completed synthetic RT | 27 cost combinations 완료 | 공유 ledger 참여 | U17 `BLOCKED_U17`; 완료 RT 1/30, 자연신호/성과 분포 미완료 |
| S3 | 486 basis/cash-proxy sensitivity; full natural-signal replay 없음 | 486 cost/basis cases 완료 | 공유 ledger 참여 | 자연신호 full replay OPEN; 현재 증거는 proxy harness |
| S4 | 격리 Greeks/hedge 계산; natural-signal replay 아님 | 격리 27 cost combinations 완료 | isolated only; shared 제외 | 격리 범위 밖 확장 금지; natural-signal Stage 2는 OPEN |
| S5 | 사용자 승인 D2-D8 boundary/cost harness; natural-signal full replay 아님 | 108 premium/cost cases 완료 | policy scenario로 shared ledger 참여 | natural-signal full runtime OPEN; 사용자 정책은 synthetic-only |
| S6 | 59,475 events / 4 signals / 4 fills | 12 stress cases 및 reserve 검증 완료 | shared ledger 참여 | bounded path 재사용; 30 RT 미달; 8전략 natural-runtime 통합 OPEN |
| S7 | 6 signals / 8 fills | 27 cost combinations 완료 | group lifecycle 및 shared ledger | 30 RT 미달; 통합 natural-runtime 완주 OPEN |
| S8 | NORMAL/HIGH_VOL 각 216 events, 각 2 fills | 27 cost combinations 완료 | group lifecycle 및 shared ledger | 30 RT 미달; 통합 natural-runtime 완주 OPEN |
| S9 | 23,332 index observations + branch별 synthetic overlay 46,668 events / 4 fills | 12 stress cases 및 reserve 검증 완료 | shared ledger 참여 | bounded branch 재사용; 30 RT 미달; 공식 open/close·승수는 실증 아님 |

공유 Stage 4 ledger는 S4 제외 8개 전략, 42 execution IDs, peak reserve 3,997,766 / 5,000,000 KRW, gross 330,000, costs 15,750, net 314,250, max DD 303,000, final flat인 `SYNTHETIC_ACCOUNT` 결과다. 전체 Production Virtual Runtime의 실제 전략 natural signal 통합은 `PLUMBING_ONLY`. S3 natural replay, S5 natural gap/option signal to shared runtime, 8개 단일 runtime full E2E가 미완료. 08:45–15:45 연속 market-day soak는 입력 데이터 부족으로 `BLOCKED_DATA_INSUFFICIENT`; 데이터를 인위 반복해 만들지 않는다.

## 4. 합성 브로커 고정 매트릭스 — P3 대상

기존 테스트/보고서 검색 결과, 통과한 항목은 재사용한다. 아래는 명시적인 남은 칸만 표시한다.

| 시나리오 | 기존 커버리지 | G0 상태 |
|---|---|---|
| 주문 ACK 지연·거부 | S9 reject/timeout 경로와 order lifecycle 테스트 존재. 명시적 delayed-ACK 시나리오 근거는 확인되지 않음 | 지연 ACK OPEN; reject 경로는 재사용 |
| 부분 체결 후 잔량 재시도 | S8 partial fill, S9 partial/reject/retry, U19 lifecycle 증거 | 해소(기존 증거 재사용) |
| 지연 체결·취소 경합 | FRESH31/T25/S9 late-fill/cancel-race 및 재시작 대사 테스트 | 해소(기존 증거 재사용) |
| 호가 깊이 부족 | available_depth gate 및 S5 D7 top-depth boundary 존재. 실제 virtual broker 잔량 재시도 연결 증거는 제한적 | 부분 / OPEN |
| 큐 경합(우선순위 밀림) | 단순 queue-priority 모델 테스트 근거 확인되지 않음 | OPEN |
| 재시작 후 주문·체결·포지션 정합 | U19/SQLite OMS·Position restore 및 late-fill restart tests 존재 | 해소(기존 배관 증거 재사용); 전략별 통합 범위는 P2 표에 따름 |

모든 신규 P3 산출물에는 `SYNTHETIC_BROKER_MODEL` 및 “브로커 실제 동작 증거 아님” 라벨을 붙인다. 실제 ACK/cancel 의미론은 계속 `PSB_UNVERIFIED`.

## 5. 하드코딩 114건 — P4 대상

A18 문서의 114개 항목을 전수 재분류하고, 실제 standard_registry constructor/manifest 경로와 USER_PARAMETERS baseline이 일치하는 항목만 처리했다.

| 판정 | 수량 | 상태 |
|---|---:|---|
| 안전 주입 가능 | 8 | 기존 S7 canonical mapping 1개 재사용 + S3 5 / S4 1 / S5 1 신규 mapping |
| 구조 변경 필요 | 83 | literal 추출·중복 경로 통합·runtime context wiring 필요 |
| 동작 변경 필요(보류) | 23 | null/fail-closed·운영 위험·retired 값·주문 lifecycle·미승인 S9 정책 |
| **합계** | **114** | |

| 범위 | 안전 주입 | 구조 변경 | 동작 변경 보류 |
|---|---:|---:|---:|
| 공통 실행 / GLOBAL | 0 | 20 | 6 |
| S1 | 0 | 0 | 1 |
| S2 | 0 | 3 | 5 |
| S3 | 5 | 25 | 0 |
| S4 | 1 | 9 | 0 |
| S5 | 1 | 11 | 2 |
| S6 | 0 | 4 | 4 |
| S7 | 1 | 7 | 2 |
| S8 | 0 | 4 | 1 |
| S9 | 0 | 0 | 2 |

T4 schema count는 complete 25(기존 17 + 8), blocked 106, total hardcoded groups 131이다. S7 legacy uppercase INSURANCE_QTY는 기존 canonical lowercase insurance_qty mapping으로 해결하되 중복 편집을 막기 위해 uppercase 별칭은 read-only로 유지한다. 안전 스위치·계좌 자본·운영 위험값·전략 활성화 gate는 설정화 대상이 아니다. 보고서: reports/synth/A19_HARDCODED_PARAMETER_INJECTION_AUDIT_20261208.md.

## 6. Control Tower UI — P5 대상

A15 W3와 현재 `interfaces/control_tower` 구현을 대조했다.

| 기능 | 현재 상태 | A19 잔여 |
|---|---|---|
| 전략 상태·신호 | 구현됨 | 합성 소스 범위 확인 외 추가 작업 없음 |
| 시세·호가 | 구현됨 | 합성 데이터 경계 유지 |
| 주문·체결 | 구현됨 | 합성 데이터 경계 유지 |
| 가상계좌 잔고·손익 | 구현됨 | 성과분포/30 RT 미확정 표기 유지 |
| 전략별 성과 화면 | 구현됨(표시 보완) | 합성 거래 P/L min/median/max, closed row 수, 30 RT 미검증 표기 |
| 위험·거래중지 상태 | 구현됨(표시 보완) | 전략별 risk budget/state/stop reason 제공값 표시; 미제공은 NOT_PROVIDED |
| 데이터 연결·오류 | 구현됨 | 합성 데이터 경계 유지 |
| A18 USER_PARAMETERS 읽기 전용/편집 화면 | 구현됨 | 220 A/B 파라미터, C 164 read-only, 단위·범위·주석·검증·null 자본 0 진입·HEAD 대비 영향 표시 |
| USER_PARAMETERS 편집/검증 미리보기 | 구현됨 | validate→영향보고→sync dry-run→사용자 확인→USER_PARAMETERS.yaml 단일 파일 기록. sync apply/git 금지 |

상단 SYNTHETIC / NOT_READY_FOR_LIVE 고정 표시. 전략 USE/ENTRY/EXIT와 PANIC HALT는 표시 전용이며 조작 이벤트를 제거/비활성화했다. Live/Paper/API/인증/스케줄러/주문/전략 활성화 안전 스위치 조작 UI는 없다. 설정 편집은 USER_PARAMETERS.yaml만 기록하고 sync apply/commit/push는 수행하지 않는다.

## 7. 문서 동기화 잔여

| 파일 | G0 상태 | 후속 |
|---|---|---|
| AGENTS.md | A19 현행 기준 상단 반영 | 완료 |
| README.md | A19 현행 기준 상단 반영 | 완료 |
| docs/CURRENT_STATUS_20261207.md | A19 최신 현황 상단 반영 | 완료; baseline 비교 2,152/0/5와 A19 2,183/0/5 반영 |
| docs/CURRENT_BASELINE_V2.md | 이력 문서 | 역사 보존, 최신 기준 문서로 승격하지 않음 |
| A17/A18 레지스터·결정 시트·변경 절차·USER_PARAMETERS_GUIDE | A19 mapping/사용자 결정/UI 절차 링크 및 실행 방법 추가 | 완료 |

## 8. G0 판정 및 작업 게이트

- G0: `VALIDATION_ONLY_PASS(scope=A19-residual-work-ledger)` — A12~A18/Notion No.2009~2025 대조 완료, 남은 항목을 기존 체크포인트에 매핑했다.
- P1: PARTIAL / OPEN. L-01 단정불가, M-03 external sidecar 참조 생성(원본-sidecar 결손 OPEN), M-06 10/12·10/13 manifest/raw 불일치 OPEN, 41 manifest discrepancies OPEN. Raw/Canonical/Master/manifest 변경 없음.
- P2: PARTIAL / OPEN. S3 timestamp conflict, S2 U17/1 RT, S4 isolated-only, S5 policy runtime not approved, all 30 RT criteria unmet; Stage 3 ±1 step undefined/capital null; Stage 4 shared ledger PASS but full StrategyHub natural runtime PLUMBING_ONLY.
- P3: VALIDATION_ONLY_PASS(scope=SYNTHETIC_BROKER_MODEL). 신규 24 tests PASS (ACK delay/depth/queue, 8 strategy families); existing partial/late-fill/restart evidence reused. Not broker evidence.
- P4: VALIDATION_ONLY_PASS(scope=A19-hardcoded-injection-audit). 8 safe coverage, 83 structure required, 23 behavior-change hold; 7 new schema mappings plus S7 existing canonical mapping.
- P5: VALIDATION_ONLY_PASS(scope=Control-Tower-synthetic-parameters-UI). UI tests PASS; settings writes only USER_PARAMETERS.yaml; strategy/kill-switch controls read-only.
- 독립 검토: `DEFERRED_BY_USER`; Zone R 진입 전 필수 조건으로 유지.
- 계좌자본 null / 운영 risk fail-closed / 신규 진입 0 / 안전 플래그 변경 0.
- API·인증·REAL_VTS·실계좌·주문·신규 수집·스케줄러·원본 데이터 변경·파괴적 Git 작업 없음.

**실투자 준비 판정: `NOT_READY_FOR_LIVE`.**
