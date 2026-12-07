# A15 W3 — 가상 운영 시스템 점검 (2026-12-07)

**종합 판정: `PLUMBING_ONLY`** — 기존 가상 배관과 UI는 확인했으나, 8개 공유 전략의 자연 신호 통합 완주 및 시장 하루 soak를 입증하지 못했다. 신규 합성 시나리오·마이크로 하드닝·엣지케이스는 추가하지 않았다.

## 1. 자연 신호 통합 — `PLUMBING_ONLY`

| 확인 항목 | 결과 |
|---|---|
| 대상 공유 전략 | S1, S2, S3, S5, S6, S7, S8, S9 (S4 제외) |
| 기존 공유 포트폴리오 | 8개 전략의 순차 synthetic ledger, 42 execution IDs, 최종 flat. 실제 StrategyHub natural-signal 통합 증거는 아님 |
| 기존 shared-runtime E2E | `tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py`는 `_ScenarioLifecycleStrategy` 테스트 전용 신호 driver를 사용. 실제 전략 자연 신호 8개 동시 경로의 증거로 볼 수 없음 |
| 자연 신호 커버리지 | S1/S2/S6/S7/S8/S9는 전략별 제한된 synthetic natural-signal/runtime 증거가 있음. S3는 basis/cash-proxy 중심으로 자연 신호 historical replay 없음. S5는 D2-D8 경계·비용 검증이며 자연 신호 full runtime 미완료. S4는 격리형 Greeks/hedge만 허용 |
| 단절 지점 | S3 natural signal source/replay, S5 natural gap/option signal to shared runtime, 8개 전략 단일 runtime composition, full run end-to-end evidence |
| 코드 결함 | 재현된 High source defect 없음. 이 항목에서 source code 변경 없음 |

현재 공유 포트폴리오 ledger 결과는 `VALIDATION_ONLY_PASS(scope=S1-S9-sequential-synthetic-shared-portfolio-ledger; S4-isolated-only; S5-user-policy-synthetic)` 범위에 한정한다. 전체 Production Virtual Runtime의 8개 공유 전략 자연 신호 통합 판정은 `PLUMBING_ONLY`로 유지한다.

## 2. 장애·누락·중복·지연 대응 — `PLUMBING_ONLY`

| 유형 | 기존 증거 위치 | 판정 한계 |
|---|---|---|
| 데이터/Quote 누락 | `tests/application/composition/test_s1_s9_freshness_admission_coverage.py`, `tests/application/test_track9_option_contract_source.py` | 개별 freshness/admission 경계 증거. 8개 전략 공통 natural runtime 단일 완주와 동일하지 않음 |
| 중복 이벤트/ID | `tests/application/composition/test_validation_only_syn_evt_scenarios.py`의 `duplicate_event`; `tests/application/composition/test_validation_only_runtime_invariant_checker.py`의 duplicate execution ID 검출 | 카탈로그 검증 및 ledger invariant 검증. 실제 전략 신호 중복을 8개 공통 runtime에서 end-to-end 처리했다는 증거는 아님 |
| 수신 지연/STALE | `tests/application/composition/test_validation_only_syn_evt_scenarios.py`의 `delayed_stale_quote`; `tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py`의 stale quote fault | 제한된 freshness/fail-closed 경계. 8개 자연 신호 경로의 단일 통합 검증은 아님 |

위 테스트는 기존 전체 pytest에 포함되어 있다. 새 테스트 케이스를 추가하거나 닫힌 X1/X2/U16/U19 항목을 재개하지 않았다.

## 3. 장시간 안정성 / soak — `BLOCKED_DATA_INSUFFICIENT`

- 요구 기준: 합성 재생으로 08:45–15:45 KST 시장 하루 이상을 연속 실행하고 메모리 증가, 재시작 후 상태 복원, 로그/DB 크기, 중복 주문 0, 최종 flat을 확인.
- 기존 S8 normal/high-vol dataset은 각 216 events이며 2026-11-02 08:45부터 2026-11-12 15:10까지 여러 날짜에 분산되어 있다. 단일 연속 거래일 데이터가 아니고 15:45까지의 하루 soak를 구성하지 않는다.
- 기존 S9 overnight scenario manifest dataset은 각 4 records이며 시장 하루 연속 재생 자료가 아니다.
- 하루 분량을 인위적으로 반복·생성하면 새 합성 시나리오가 되므로 수행하지 않았다.
- 따라서 soak 실행 및 메모리/재시작/로그 DB 계측은 하지 않았다. `BLOCKED_DATA_INSUFFICIENT`.

## 4. Control Tower UI — 현재 구현 표

| 요구 기능 | 상태 | 근거 |
|---|---|---|
| 전략별 상태·신호 | 구현됨 | Option Program 전략 카드, signals/approved/routed/filled, observation state |
| 시세·호가 표시 구조 | 구현됨 | Virtual Exchange recent ticks, ask/bid depth 및 spread |
| 주문·체결 상태 | 구현됨 | Virtual Broker active orders, recent executions, positions |
| 가상계좌 잔고·손익 | 구현됨 | cash, margin, realized/unrealized PnL, positions |
| 전략별 성과 화면 | 부분 | strategy graph/trade ledger/net PnL 표시 구조는 있으나, 실제 데이터 미가용 구간과 성과분포/30 RT 증거는 미완료; `PSB_UNVERIFIED` |
| 위험·거래 중지 상태 | 부분 | global kill switch/PANIC HALT 및 runtime risk state 존재. 전략별 상세 위험 예산·정지 원인 화면은 제한적 |
| 데이터 연결·오류 상태 | 구현됨 | feed status, latency, connection state, API error message, audit log |

### 이번 UI 변경

- 상단에 고정 `SYNTHETIC / NOT_READY_FOR_LIVE` 표시 추가.
- Paper/Live 탭을 비활성화하고, JS에서 저장된 탭 값이 Paper/Live면 Virtual Exchange로 되돌리며 해당 탭 전환을 차단.
- Control Tower server는 `create_virtual_runtime_bootstrap`만 사용하며, UI에 KIS 인증·외부 API 연결 코드를 추가하지 않았다.
- `node --check interfaces/control_tower/web/app.js` 통과.

## 결론

가상 Control Tower의 표시 기능과 Virtual-only 경계는 보완했다. 다만 8개 공유 전략의 실제 전략 자연 신호가 하나의 runtime에서 Market Input → Signal → Risk → Virtual Order → Fill → Position → Risk State까지 완주한 증거와 시장 하루 soak는 아직 없다. 따라서 W3는 `PLUMBING_ONLY`; 실거래 준비 판정은 `NOT_READY_FOR_LIVE`다.
