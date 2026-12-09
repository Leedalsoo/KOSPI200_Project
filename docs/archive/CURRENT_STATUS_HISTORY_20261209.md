> HISTORICAL — 현행 아님. 원문 보존용이며 최신 상태는 docs/CURRENT_STATUS.md를 참조.

# Project200 현행 상태 — A19 (2026-12-08)

## A19 실계좌 개설 전 잔여 작업

- 전체 판정: NOT_READY_FOR_LIVE. validation-only scope.
- G0: VALIDATION_ONLY_PASS — 잔여 작업 장부 작성 및 P1~P6 매핑.
- P1: PARTIAL / OPEN — L-01 54-file delta path-level 기준본 부재로 단정불가; M-03 original sidecar 결손; M-06 10/12·10/13 REST manifest/raw mismatch; 41 manifest discrepancies OPEN. 원본 Raw/Canonical/Master/manifest 수정 없음.
- P2: PARTIAL / OPEN — S2 U17 1/30, S3 timestamp conflict, S4 isolated only, S5 policy runtime unapproved, 30 RT 미달. Stage 3 ±1 step/capital/real cost 미정. Stage 4 synthetic account 8 shared strategies, 42 execution IDs, peak reserve 3,997,766 KRW, assumed budget 5,000,000 KRW, net PnL 314,250 KRW, max DD 303,000 KRW, final flat; full StrategyHub natural runtime PLUMBING_ONLY.
- P3: VALIDATION_ONLY_PASS(scope=SYNTHETIC_BROKER_MODEL) — ACK delay/depth shortage/queue priority 24 tests PASS; actual broker semantics PSB_UNVERIFIED.
- P4: VALIDATION_ONLY_PASS(scope=A19-hardcoded-injection-audit) — 114 blockers: safe path 8 (7 new mappings + S7 canonical mapping), structural 83, behavior-change hold 23. T4 counts complete 25 / blocked 106 / total 131.
- P5: VALIDATION_ONLY_PASS(scope=Control-Tower-synthetic-parameters-UI) — 220 schema parameters, C 164 read-only; validate/impact/dry-run preview/file-only save. Strategy and kill-switch controls read-only.
- P6: docs/A19_PRELIVE_FINAL_PREPARATION_REPORT_20261208.md completed; user input values remain blank.
- A19 full isolated-checkout pytest: 2,183 passed / 0 failed / 5 skipped. Unchanged HEAD baseline with identical fixtures: 2,152 passed / 0 failed / 5 skipped. A19 adds 31 passing tests; 0 new failures and 0 new skips. Focused A19 suite 54 passed; compileall, diff-check, Node syntax, validate, sync dry-run diff=0 passed.
- Git final state: branch Project200; local HEAD = origin/Project200; A19 changes committed and pushed by non-force fast-forward. Existing untracked artifacts preserved; work/* branches unchanged.
- Account capital null, operational risk fail-closed, new entries 0. Independent review DEFERRED_BY_USER and mandatory before Zone R. No live account/API/auth/token/REAL_VTS/orders/scheduler/new collection or source-data mutation.

## A19 source documents
- docs/A19_G0_REMAINING_WORK_LEDGER_20261208.md
- docs/A19_PRELIVE_FINAL_PREPARATION_REPORT_20261208.md
- reports/synth/A19_STAGE2_4_SYNTHETIC_GAP_CLOSURE_20261208.md
- reports/synth/A19_SYNTHETIC_BROKER_MATRIX_20261208.md
- reports/synth/A19_HARDCODED_PARAMETER_INJECTION_AUDIT_20261208.md

---

# Historical record: Project200 status — 2026-12-07


## A16 사용자 결정 레지스터 (2026-12-07)

- A16 산출물: 1,147 items (A/B/C 298/649/200); A/B user decisions 262; numeric literal screen 1,062 expressions / 141 files, 93 policy-bearing literal items added.
- 위치 중복: 163 groups (CONSISTENT=51, PROFILE_VARIANT=87, SCOPE_DIFFERENT=21, RETIRED_SCOPE=3, OPEN_MISMATCH=1); known OPEN_MISMATCH=2 (S9 ENTRY_TIME, S7 TRAILING_DRAWDOWN). S3 exit profile and enabled gates are SCOPE_DIFFERENT.
- A16 검증: consistency 6 passed, S2~S9 + registry focused regressions 704 passed; `py -m compileall -q core application verification` PASS; `git diff --check` PASS.
- 전체 pytest 단일 실행: 2,093 passed / 19 failed / 28 skipped / 0 errors (263.31s). root 작업폴더에 `data/accepted_market_data/runtime_v2/manifest.json` 및 FRESH61 JSONL 2개가 없어 관련 replay 실패, `S2_PRICE_PATH_HASH_MISMATCH`도 발생. 판정: `BLOCKED_ROOT_DATASET_ABSENT` / `BLOCKED_PRICE_PATH_HASH_MISMATCH`. A15 2,134 passed는 isolated worktree 기준선이며 root와 데이터 조건이 다름.
- 전체 pytest 미통과로 commit/push 보류. local HEAD = origin/Project200 HEAD = `a8e9831aca572dac469a97469270cdcbc5e3a9cf`. manifest·Raw/Canonical/Master 변경 없음; 계좌 자본·위험 null/fail-closed; `operational_config_mutated=false`.

## 기준선과 Git 동기화

- A15 시작 시 `origin/Project200` tracking HEAD: `efb633c82f7f9fe34ef1578e57a2c1854bc84ab3`.
- A15 작업 폴더: `C:\Users\white\Desktop\MovingProject\Q25_A12_STRATEGY_VALIDATION_20261205`; local worktree branch `work/q25-a12-strategy-validation-20261205` tracks `origin/Project200`. A15 시작 시 HEAD와 origin tracking ref가 일치했고 tracked tree는 clean, 기존 untracked 221개는 보존했다.
- 기존 루트 `KOSPI200_Project`의 local `Project200`은 origin보다 184 commits 뒤이며 tracked 변경 8개 중 5개가 incoming 변경과 겹친다. 덮어쓰기/충돌 위험 때문에 루트 checkout은 Fast-forward하지 않았고 수정·미추적 파일을 건드리지 않았다. **현재 A15 작업은 origin HEAD와 일치하는 격리 worktree에서만 진행한다.**
- 격리 worktree의 보존 데이터 폴더는 113 files만 포함한다. 전체 보존 데이터 이력 조사는 루트 `KOSPI200_Project\data`를 읽기 전용으로 수행했다.

## 최신 검증 결과

- A15 baseline (isolated worktree): **2,134 passed / 0 failed / 0 errors / 0 skipped** (2026-12-07, 251.23s).
- A16 root working folder: **2,093 passed / 19 failed / 28 skipped / 0 errors** (263.31s); blocked by missing accepted-market-data/FRESH61 files and `S2_PRICE_PATH_HASH_MISMATCH`.
- A16 focused strategy regressions: **704 passed**; new parameter consistency tests: **6 passed**.
- `py -m compileall -q core application verification`: PASS.
- `git diff --check`: PASS.
- `node --check interfaces/control_tower/web/app.js`: PASS (A15 baseline).

## 전략별 현행 판정

| 전략 | SYNTHETIC Stage 2–4 | REAL_PRESERVED 경로 | 사용자 결정 상태 / 제한 |
|---|---|---|---|
| S1 | `VALIDATION_ONLY_PASS(scope=bounded lifecycle + cost + shared synthetic ledger)` | `BLOCKED_DATA_INSUFFICIENT` | synthetic only; 30 actual RT 미달, `PSB_UNVERIFIED` |
| S2 | `VALIDATION_ONLY_PASS(scope=2,072 events + U18 stop-close scenario + cost + shared ledger)` | `BLOCKED_U17` | REST/WS chain 불일치, same-session Master·underlying anchor·IV unit/time 미입증; `PSB_UNVERIFIED` |
| S3 | `VALIDATION_ONLY_PASS(scope=486 basis/cash-proxy + cost + shared ledger)` | `BLOCKED_DATA_INSUFFICIENT` | natural historical signal replay 없음; `PSB_UNVERIFIED` |
| S4 | `VALIDATION_ONLY_PASS(scope=isolated Greeks/hedge validation)` | `BLOCKED_DATA_INSUFFICIENT` | 사용자 결정: `ISOLATED_SYNTHETIC_VALIDATION`만 허용; shared/default/Production Runtime 제외; `PSB_UNVERIFIED` |
| S5 | `VALIDATION_ONLY_PASS(scope=user-approved D2-D8 synthetic boundaries + 108 cost cases + shared ledger)` | `BLOCKED_DATA_INSUFFICIENT` | D2-D8는 synthetic validation 전용 사용자 승인; production calibration/authorization 아님; `PSB_UNVERIFIED` |
| S6 | `VALIDATION_ONLY_PASS(scope=59,475 events + 4 signals/4 fills + 12 stress cases + shared ledger)` | `BLOCKED_DATA_INSUFFICIENT` | actual depth/fill/margin 미입증; `PSB_UNVERIFIED` |
| S7 | `VALIDATION_ONLY_PASS(scope=6 signals/8 fills + cost + shared ledger)` | `BLOCKED_DATA_INSUFFICIENT` | actual weekly chain/depth/fill 미입증; `PSB_UNVERIFIED` |
| S8 | `VALIDATION_ONLY_PASS(scope=NORMAL/HIGH_VOL 216 events each + cost + shared ledger)` | `BLOCKED_DATA_INSUFFICIENT` | actual monthly chain/regime/depth/fill 미입증; `PSB_UNVERIFIED` |
| S9 | `VALIDATION_ONLY_PASS(scope=23,332 index observations + synthetic overlays + 12 stress cases + shared ledger)` | `BLOCKED_DATA_INSUFFICIENT` | validation-only; default `s9_validation_enabled=false`; official close/open lineage·multiplier 미입증; `PSB_UNVERIFIED` |

전략별 30 completed actual round trips는 어느 전략도 충족하지 않았다. Synthetic scenario/fill 수는 실제 시장 표본이나 수익성 근거로 합산하지 않는다.

## 결함 요약

### High — 실제 데이터 경로 차단

- **H-01:** 실제 broker order/fill/execution identity 0.
- **H-02:** 실제 연속 OrderBook depth/queue position 미입증; preserved depth 수량 2,072 rows null.
- **H-03:** `H0IOCNT0` / `H0IOASP0` 공개 KIS sample은 live-account-only / mock unsupported로 표기. 현재 VTS 지원 여부는 KIS 확인 전 미확인.
- **H-04:** S2 REST/WS option chain disjoint (exact overlap 0/26); same-session Master 미입증; underlying anchor 943.18 vs target center 1045.00 — `BLOCKED_U17`.
- **H-05:** S9 공식 전일 종가·익일 시가 lineage 미확인.

### Medium — 제한 및 부분 증거

- **M-01:** IV 단위/연환산, `BSOP_HOUR` timezone/event-time, CALL/PUT skew 미확인.
- **M-02:** 계좌별 fee/tax/margin, slippage-to-fill, queue, broker ACK/fill latency 미확인.
- **M-03:** same-session expiry/strike/calendar/Master identity incomplete; 2026-10-01 WS raw sidecar 누락 (`PARTIAL`).
- **M-04:** S4 실제 Greeks·hedge identity/multiplier/lot은 fixture assumption. S4 isolated synthetic만 허용.
- **M-05:** D2-D8 사용자 결정은 No.2015에서 synthetic validation 전용으로 확정됨. **synthetic 범위에서는 해소**, production/live 정책으로 승격되지 않음.
- **M-06:** 2026-10-12 REST manifest `NOT_STARTED` vs 4,661 raw rows; 2026-10-13 `RUNNING at SESSION_END` vs 5,894 raw rows. 원인 미확정.
- **M-07:** S2 U18 synthetic stress close 손실 -3,575,000 KRW가 test-only -0.40 trigger를 초과한 gap-risk 관측. Synthetic scenario 관측이며 production defect 판정 아님.

### Low

- **L-01:** No.1534 대비 54 files / 144,971,797 bytes 차이. 과거 path-level baseline 부재로 삭제·손실 여부 단정 불가 (`OPEN`).

## A15 W2–W5 상태

- W2 데이터 이력: `reports/synth/A15_DATA_LINEAGE_RECONCILIATION_20261207.md`; L-01/M-03/M-06 및 manifest SHA 차이는 `OPEN/PARTIAL`로 보존.
- W3 가상 운영/UI: `reports/synth/A15_VIRTUAL_OPERATIONS_COMPLETION_20261207.md`; 자연 신호 8전략 통합과 하루 soak는 `PLUMBING_ONLY / BLOCKED_DATA_INSUFFICIENT`.
- W4 실데이터 수집 사양: `docs/A15_REAL_DATA_COLLECTION_SPEC_DRAFT_20261207.md`; `DRAFT / NOT AUTHORIZED TO EXECUTE`.
- W5 독립 검토·브랜치 처분: `reports/synth/A15_W5_INDEPENDENT_REVIEW_AND_BRANCH_DISPOSITION_20261207.md`; 외부 검토자 및 브랜치 처분 사용자 결정 대기.

## 게이트와 안전 플래그

- Stage 5 REAL_VTS: `DRAFT / NOT AUTHORIZED TO EXECUTE`.
- Stage 7 실거래: 별도 서면 승인 게이트.
- `live_api_enabled=false`; `real_vts_api_enabled=false`; `order_submission_enabled=false`; `new_api_calls=false`; `new_collection=false`; `credentials_or_env_accessed=false`; `scheduler_executed=false`; `operational_config_mutated=false`.
- Account capital/risk `null` / fail-closed; `new_pairs_allowed=0`.
- S4 isolated synthetic only; shared/default/Production Runtime·REAL_VTS·Live 비활성.
- S9 default validation flag `false`; 기본 Runtime에서 S4/S9 활성화 금지.
- Raw/Canonical/Option Master/manifest 원본 불변. 실계좌·API·주문·투자금 작업 없음.

## 현행 기준 유지 규칙

이후 상태 변경은 이 문서만 갱신한다. 체크포인트 문서는 현행 상태를 별도로 선언하지 않는다. 과거 보고서 본문은 보존하며, 일부 서술이 현행과 다른 경우 상단 `SUPERSEDED BY` 표기를 따른다.

**실투자 준비 판정: `NOT_READY_FOR_LIVE`.** 합성·가상 결과는 배관 검증일 뿐이며 실제 체결 품질, 수익성, 계좌 한도는 입증되지 않았다.

## A16 격리 전체 pytest 재비교 (A17 작업 0, 2026-12-07)

- 기준 HEAD: `a8e9831aca572dac469a97469270cdcbc5e3a9cf`; baseline / A16-applied clean worktree는 동일한 데이터 fixture와 validation-only fixture를 사용했다.
- 적용 전 HEAD: **2,055 passed / 50 failed / 29 skipped / 0 errors**.
- A16 적용본: **2,061 passed / 50 failed / 29 skipped / 0 errors**.
- 실패 테스트 이름 비교: **동일 50건 / 신규 0건 / 해소 0건**. skipped 증가 0건. A16 일치성 테스트 6건은 적용본에서 통과했다.
- 기존 실패 원인 집계: `SYNTHETIC_REPLAY_MANIFEST_REQUIRED` 23건, S8 monthly manifest 누락 12건, S7 concurrent manifest 누락 8건, `S2_PRICE_PATH_HASH_MISMATCH` 3건, S7 weekly v2 manifest 누락 2건, S7 weekly manifest 누락 1건, S8 monthly manifest 누락 1건.
- 판정: `BLOCKED_EXISTING_DATASET_ABSENT` / A16 변경 신규 실패 0건. A17 §2 기준에 따라 A16 반영 가능. 전체 pytest는 PASS가 아니며 기존 50건 실패를 결함으로 보존한다.
- A16 consistency test: **6 passed**. `py -m compileall -q core application verification`: PASS. `git diff --check`: PASS.
- 원본 A14 보고서는 변경되지 않았다. 운영 설정·manifest·Raw/Canonical/Master 변경 0건. account capital/risk null/fail-closed 유지.

## A16 반영 완료 / A17 위임 결정 현황 (2026-12-07)

- A16 단일 커밋: `78d4aa3021a9ad0ea87913e171f7653a19572ebd` (`docs: add parameter decision register and consistency checks`); non-force fast-forward push 완료. local HEAD = origin/Project200 HEAD.
- A17 위임 결정 분류: A/B 결정 필요 262개 중 `DECIDE_NOW=9`, `KEEP_CURRENT=129`, `NO_CONVENTION_KEEP_SPEC=80`, `NEEDS_USER_FACT=44`. C 측정 항목 200개는 별도 `MEASURE_LATER`로 표시.
- A17 현재값과 다른 권고 후보 9개를 별도 문서에 기록. validation-only/운영 설정 실제 변경 0건; 영향 전략 T1~T8 재검증은 후보 반영 전 수행하지 않음.
- 위험 비율 제안(문서 전용): pair 0.5%, 동시 1.0%, 일 2.0%, 주 5.0%, 최대 낙폭 10.0%, 증거금 사용률 30.0%. 옵션 프리미엄 예산은 전략별 0.5%, 전체 1.0% 이하. 일일 신규 진입 2회, 재진입 대기 15분, 3연속 손실 시 당일 중단. 호가 목표 1초/중간가 대비 스프레드 10%/최우선 잔량 2배. 실제 비용·호가·지연은 측정 전까지 `MEASURE_LATER`.
- 자본 환산: S6 607,266원 → pair 0.5% 기준 121,453,200원; S9 1,040,500원 → 208,100,000원; S6+S9 합계 1,647,766원 → 동시 1% 기준 164,776,600원; peak reserve 3,997,766원 → 399,776,600원. 실제 자본·위험 운영값 null/fail-closed.
- A17 OPEN_MISMATCH 권고: S9 진입 15:00 KST (manifest 15:10 유지), S7 trailing drawdown 0.10 (manifest 주입 0.20 유지). S3 runtime exit Z=0.2와 isolated Virtual exit Z=0.5/60분은 scope 분리 유지.
- A17 consistency test: 6 passed; compileall PASS; `git diff --check` PASS. A17 위임 결정은 사용자 직접 결정이 아니며, 실제 운영 설정·manifest 변경은 0건.
- 실투자 준비 판정은 계속 `NOT_READY_FOR_LIVE`.

- A17 최종 decision-register clean worktree 전체 pytest 재실행은 43% 진행 후 프로세스가 종료되어 summary/exit code를 남기지 못함: `BLOCKED_TEST_RUNNER_INTERRUPTED`. A17 변경은 register/docs only이며, A17 적용 전 A16 clean full suite는 2,061 passed / 50 failed / 29 skipped. A17 변경본의 focused consistency 6 passed, compileall/diff-check PASS. A17 full-suite PASS로 간주하지 않음.

## A17 최종 감사 결과 (2026-12-07)

- A16 반영: commit 78d4aa3021a9ad0ea87913e171f7653a19572ebd가 Project200에 non-force fast-forward push 완료. A17 작�� 시작/종료 시 local HEAD = origin/Project200 HEAD.
- A17 결정 대상 262개 분류: DECIDE_NOW 40, KEEP_CURRENT 131, MEASURE_LATER 0, NO_CONVENTION_KEEP_SPEC 85, NEEDS_USER_FACT 6. C 분류 200개는 262개 바깥의 측정 집합으로 MEASURE_LATER 유지.
- 출처: USER_DELEGATED_QUANT_CONVENTION 251개, 기존 사용자 결정(S6 timeout_split=per_order) 1개, NEEDS_USER_FACT 6개, 근거가 부족한 UNDECIDED 4개. 사용자 입력 칸 262개는 모두 공란.
- 위험 기준: pair 0.5%, 동시 1.0%, 일 1.5%, 주 3.0%, 최대 낙폭 중단 10.0%, 증거금 사용률 30.0%; pair ≤ concurrent ≤ daily ≤ weekly ≤ drawdown 단조성 테스트 PASS. 전략별 옵션 프리미엄 예산 0.5%, 합산 1.0%.
- 필요 자본 환산: S6 reserve 607,266원은 pair 0.5% 기준 121,453,200원, S9 reserve 1,040,500원은 208,100,000원. S6+S9 reserve 1,647,766원은 동시 1% 기준 164,776,600원, A14 peak reserve 3,997,766원은 399,776,600원. 5,000,000원은 SYNTHETIC_ACCOUNT 참고 자본일 뿐 실제 자본이 아니다.
- 동시 운용: S6+S9와 A14 portfolio peak는 합성 참고 자본의 1% 동시 예산을 초과하므로 동시 승인 불가. 실제 자본/계좌 위험값은 null/fail-closed 유지.
- A17 변경 후보 41개, manifest 변경 후보 5개. 후보 전부 미적용이며 T1-T8 재검증은 미실행. S9 15:10 vs runtime 15:00, S7 trailing drawdown 0.20 vs 0.10은 OPEN_MISMATCH 권고안만 기록. S3 runtime와 Virtual 모델은 SCOPE_DIFFERENT 유지.
- A17 최종 격리 checkout 전체 pytest: **2,142 passed / 0 failed / 1 skipped** (260.09초, exit 0). 남은 1 skip은 clean checkout에 실제 KIS 외부 증거가 없다는 명시적 조건이다. A17 일치성 테스트 9 passed.
- py -m compileall -q core application verification: PASS. git diff --check: PASS. YAML/Markdown SHA256 sidecar: PASS.
- 전체 테스트는 보존된 검증 fixture가 복구된 _A17_FINAL_20261207 격리 checkout에서 실행했다. Raw/Canonical/Master 원본은 수정·복사하지 않았으며, 테스트가 변경한 A14 보고서는 별도 보존본을 남기고 HEAD 원본으로 복원했다.
- 운영 설정·strategy-manifest·risk config·기존 validation-only 설정 변경 0건. .env, 인증/토큰, KIS/KRX API, REST/WS 신규 수집, REAL_VTS, 계좌/주문, 스케줄러 작업 0건. work/* 변경 0건.
- A17 산출물 10개 파일은 commit a1724eb0850dad94bbc6fd9a0841165a68c117e6로 Project200에 non-force fast-forward push 완료. push 후 root local HEAD = origin/Project200 HEAD = a1724eb0850dad94bbc6fd9a0841165a68c117e6.
- 실투자 준비 판정: NOT_READY_FOR_LIVE.

> 위임 결정값은 통상 퀀트 경험칙에 따른 제안이며 사용자 직접 결정이 아니다. 전략의 수익성과 값의 적절성은 입증되지 않았다. 계좌 자본·위험 값은 null/fail-closed로 유지된다. 실투자 준비 판정: NOT_READY_FOR_LIVE.

## A18 — 사용자 수치 단일 파일 (2026-12-07)

- 기준 HEAD: 95a82a9825738bc3a2ae1a8455d45d9e9e89e609; branch Project200; T0 로컬/원격 일치 확인.
- config/USER_PARAMETERS.yaml: A/B 236개, C 읽기 전용 참고 164개. 안전·활성화 스위치·계좌 운영 자본 등 A/B 26개와 C fixture·안전 스위치 36개 제외.
- schema 사용자 파라미터 220개. 의미·상향·하향·단위/범위·출처·연결 주석 완료. 코드 영향 미확인 175개, 코드 사용 확인 기반 영향 방향 45개.
- sync 정책: mapped 58그룹/69개 대상 값, local-only 9그룹, blocked 153그룹. config/risk 운영 설정 35개 차단.
- 계좌자본 null 유지. A17 위험 비율은 USER_DELEGATED_QUANT_CONVENTION 문서 기준값이며 local-only; 운영 risk config에 미적용.
- validate PASS; sync dry-run diff=0; sync --apply diff=0; 기존 manifest/validation_only 69개 대상 원본 변경 없음.
- A18 신규 테스트 14 passed; compileall PASS; git diff --check PASS.
- 하드코딩 A/B 131개 그룹 중 기존 manifest 주입 경로 17개 확인, 114개 BLOCKED_BEHAVIOR_CHANGE로 개별 기록(133 위치). 차단 항목은 코드 변경 없이 현행 값 유지.
- 깨끗한 Project200 체크아웃(A17 검증 fixture 및 No.1534 anchor 보존) 전체 pytest: 2,156 passed / 0 failed / 1 skipped (259.91s). A17 기준선 2,142/0/1 대비 A18 신규 14개 통과; 기존 KIS 외부 증거 부재 skip 1건.
- 실거래·REAL_VTS·API·주문·운영 자본/위험 설정 변경 0. 실투자 준비 판정: NOT_READY_FOR_LIVE.
- A18 데이터 커밋 daa534c6d0e6ff1519ba9c53f38d3df7843ef133 non-force push 완료. 최종 status 문서 반영 후 local HEAD = origin/Project200 HEAD 일치 확인.