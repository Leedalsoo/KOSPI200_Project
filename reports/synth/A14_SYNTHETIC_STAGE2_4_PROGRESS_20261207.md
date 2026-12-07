SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 S1-S9 합성 Stage 2~4 진행 검증 보고서 (2026-12-07)

## 1. 범위와 판정 원칙

- 본 보고서는 A14 사용자 정정 기준에 따라 실제 데이터 부족을 이유로 Stage 2~4를 차단하지 않고, 기존 합성 시나리오/가상 Runtime 증거와 이번 재검증을 결합해 진행 상태를 판정한다.
- REAL_PRESERVED와 SYNTHETIC은 분리한다. 아래 PnL·체결·계좌 수치는 전부 SYNTHETIC 또는 validation-only 결과이며 실제 시장 성과/브로커 체결 품질이 아니다.
- A13 T1-T8 배관 테스트는 Stage 2~4 성과검증을 대신하지 않는다. 이전 A10/A8/Q25 synthetic E2E 보고서는 SHA와 현재 테스트 결과를 확인한 범위에서만 재사용한다.
- S4 운영 DISABLED, S5 D2-D8 미결정, S2 U17 공식 IV basis 미해결, S9 synthetic multiplier 100,000 유지. 계좌 자본/위험 null/fail-closed, 0 new pairs, operational_config_mutated=false.

## 2. 이번 재검증 결과

전략 manifest의 기존 test_files와 관련 A10 회귀를 My_Caddy_TS1 격리 checkout에서 재실행했다.

| 검증 묶음 | 테스트 파일 | 결과 |
|---|---:|---:|
| S6/S9 + A10 risk/PnL | 38개 | 347 passed |
| S1/S3/S7/S8 | 41개 | 330 passed |
| S2 | manifest 전체 | 437 passed |
| S5 | manifest 전체 | 32 passed |
| S4 | manifest 전체 | 193 passed |
| **합계** | | **1,339 test executions** |

S2/S5 공용 callback test와 S6/S9 공용 test가 묶음 간 중복되므로 unique selected test 수는 1,333개다. 위 실행에서 실패/skip은 보고되지 않았다.

- Full pytest: **2,107 passed / 0 failed / 0 skipped** (249.58s).
- py -3.14 -m compileall -q core application: PASS.
- git diff --check: PASS.
- 이번 재검증에서 새로 재현된 소스 결함 없음. 소스/테스트 코드 변경 없음.

## 3. 전략별 Stage 2~4 증거와 현재 판정

| 전략 | Stage 2 신호·재생 | Stage 3 비용·위험 | Stage 4 가상 통합 | 현재 해석 |
|---|---|---|---|---|
| S1 | VALIDATION_ONLY_PASS: A8 R2, 1 entry signal, 3 entry fills + 3 close fills, final flat | PARTIAL: synthetic fee 1,000원/fill, 총 6,000원 반영. 다단계 슬리피지/비용 민감도는 미완료 | VALIDATION_ONLY_PASS: close 후 open lots 0, account flat, FAST/DETAILED semantic parity | 합성 자연신호 E2E 통과. 성과 표본은 단일 시나리오 |
| S2 | VALIDATION_ONLY_PASS: market-calibrated synthetic 4-leg/runtime 및 U17 freshness 경계 | PARTIAL: synthetic fee/tick/slippage 입력은 있으나 다단계 비용·위험 분포 통합은 미완료 | VALIDATION_ONLY_PASS: quote/restart/U19 회복·4-leg lifecycle 테스트 | U17 공식 IV 단위·연율화·lookback/threshold 미해결 |
| S3 | PARTIAL: synthetic basis/spread model과 callback replay 검증. 자연신호 full replay PnL 표본 미완료 | PENDING: 별도 synthetic fee/borrow/spread/slippage 민감도 결과 미생성 | PARTIAL: callback/state replay 검증, 다전략 가상계좌 결과 미완료 | 합성 모델 테스트는 통과했으나 경제적 손익 결과 미확정 |
| S4 | PARTIAL: DISABLED 격리 harness 및 Greeks/hedge 입력 검증만 수행 | PARTIAL: synthetic Greeks/hedge/PnL attribution 경계 테스트. 완전한 비용 스트레스 미완료 | VALIDATION_ONLY_PASS 범위의 durable checkpoint, restore, group/account risk 테스트 | 운영 DISABLED 유지. 활성 전략 성과로 승격 금지 |
| S5 | PARTIAL: D1=A 기반 seed/ingestion/close plumbing. D2-D8은 미결정 | PENDING: 임시 synthetic fee/슬리피지 민감도 미생성 | PARTIAL: canonical seed/close 경로 검증, 포트폴리오 편입 미완료 | D2-D8 임시값은 테스트 전용이며 사용자 결정 아님 |
| S6 | VALIDATION_ONLY_PASS: A10 Stage 2 bounded natural-signal path, 기존 No.1954 replay 59,475 events / 4 signals / 4 fills / final flat | VALIDATION_ONLY_PASS: 12개 synthetic market-regime stress matrix, pair reserve 607,266원, fee reserve 반영. slippage/margin/tax 일부 미확정 | PARTIAL/PASS 범위: Stage 4-1 shadow, Stage 4-2 재현성, Stage 4-3 self-adversarial review. Stage 4-4는 design-only | 독립 reviewer sign-off 미수행 |
| S7 | VALIDATION_ONLY_PASS: natural signal/U17 및 FAST/DETAILED E2E. 기존 S05-4: 6 signals, 8 fills, 0 rejects/runtime failures | PARTIAL: 기존 결과 fee 0원, fee-inclusive PnL 미검증. fee/slippage stress 필요 | VALIDATION_ONLY_PASS: two-expiry group, PositionGroup/account PnL reconciliation PASS | 기존 net PnL -1,260,000원은 synthetic/fee-exclusive |
| S8 | VALIDATION_ONLY_PASS: NORMAL/HIGH_VOL 및 exit/retry synthetic scenarios | PARTIAL: 기존 profile fee 0원, fee-inclusive result 미검증. policy readiness OPEN | VALIDATION_ONLY_PASS: 216 events/scenario, FAST/DETAILED parity 및 PositionGroup/account PnL reconciliation | 기존 mark-to-market 예시: NORMAL -317,500원, HIGH_VOL -427,500원; synthetic, fee 0 |
| S9 | VALIDATION_ONLY_PASS: A10 Stage 2 bounded natural-signal path; 15:00 branch/stop branch synthetic replay | VALIDATION_ONLY_PASS: 12개 synthetic risk stress matrix, pair reserve 1,040,500원; 100,000원 승수는 S9 fixture only | PARTIAL/PASS 범위: Stage 4-1 shadow replay 및 Stage 4-2 reproducibility; Stage 4-3 independent review pending | +1.20% branch net +290,174.40원, +0.50% branch net +88,093.50원은 synthetic scenario only |

## 4. 재사용한 핵심 정량 증거

### S1
- Gross PnL 13,537,500원, synthetic fee 6,000원, net PnL 13,531,500원.
- Entry 3 fills, close 3 fills, rejected 0, final flat.
- Synthetic identity/multiplier/calendar/fee assumptions; 단일 시나리오이며 전략 성과 표본으로 일반화하지 않는다.

### S6 / S9
- S6 pair max-loss reserve 607,266원; S9 synthetic pair reserve 1,040,500원.
- A10 12-scenario risk matrix는 baseline/volatility/spread/depth/DTE/drawdown/cash/margin/stale-quote 경계를 평가했다.
- S9 Stage 4-1: 두 분기 각각 46,668 events, 2 signals, 4 fills, 0 rejects, fee ledger 500원, final flat. Gross/net은 각 분기별 shadow replay report에 기록.
- S9 fee profile에는 zero-fee assumption과 별도 125원/fill regression fixture가 공존한다. 125원은 보수적 validation sensitivity이며 승인된 실제 수수료가 아니다.

### S7 / S8
- S7 S05-4: 6 signals / 6 approved / 8 routed / 8 filled / 0 rejected / 0 runtime failures; realized/net -1,260,000원, fee 0원, fee-inclusive PnL false.
- S8 NORMAL/HIGH_VOL: 각 216 events, 2 fills, complete 2-leg group, replay-end account PnL -317,500원 / -427,500원; fee 0원. Group/account PnL reconciliation PASS.

## 5. 전체 Stage 2~4 통합 판정

- 전략별 합성 자연신호/Runtime 증거는 S1, S2, S6, S7, S8, S9에서 확보했다.
- S3, S4, S5는 모델·경계·상태 검증 증거가 있으나 완전한 손익 재생 결과는 부족하다. 이는 BLOCKED가 아니라 추가 합성 검증이 남은 상태다.
- Stage 3은 S6/S9 위험 스트레스 증거가 가장 완성도가 높다. S1/S2/S7/S8은 기존 synthetic fee 입력만으로 다단계 adverse sensitivity를 완료했다고 볼 수 없다. S3/S4/S5는 독립 synthetic cost profiles와 PnL 분포가 더 필요하다.
- Stage 4의 S6→S9 순차 및 S7/S8 group lifecycle 증거는 있으나, S1~S9 전부를 하나의 통합 synthetic portfolio로 순차 실행한 통합 검증은 아직 완료되지 않았다.
- 따라서 Stage 2~4 전체를 PASS로 선언하지 않는다. 현재는 전략별 부분 PASS와 잔여 synthetic work가 공존한다. 합성 Stage 2~4는 계속 진행한다.

## 6. 다음 실행 순서

1. S3 synthetic basis replay + provisional cost/borrow/spread sensitivity.
2. S5 D2-D8을 사용자 결정으로 확정하지 않고 isolated ASSUMED_SYNTHETIC 후보값으로 분리해 경계 테스트와 비용 민감도.
3. S4 DISABLED isolated harness에서 gamma/theta/hedge PnL stress를 확장하고 group/account reconciliation 검증.
4. S1/S2/S7/S8에 0/1/2 synthetic tick adverse slippage 및 0/125/1,000원 per-fill fee sensitivity를 적용. 실제 tick schedule과 혼동하지 않는다.
5. S1~S9 순차 synthetic portfolio integration을 별도 runtime/adapter harness에서 실행. S4는 DISABLED, S5 미결정 상태를 유지하며 운영 runtime에는 편입하지 않는다.

## 7. 안전 경계

- KIS/REAL_VTS/Live, 인증/토큰/.env, 실계좌 조회/주문, provider/order API, collector restart/new collection, scheduler 및 운영 설정 변경 없음.
- account capital/risk null/fail-closed, 0 new pairs, operational_config_mutated=false.
- Overall readiness: NOT_READY_FOR_LIVE.

## A14 2026-12-07 추가 합성 Stage 2~4 검증 결과

### 실행 기준
- 최신 Notion No.2007/A14 및 Current Baseline과 격리 checkout을 먼저 대조했다. 누락/불일치는 즉시 BLOCKED 처리하지 않고 원본 SHA·manifest·Root read-only 경로를 확인한 뒤 대체 검증 경로를 적용했다.
- 실제 시장/브로커 증거와 합성 가정은 별도 provenance로 유지한다. `ASSUMED_SYNTHETIC` 수치는 검증용 임시값이며 사용자 운영 결정이나 실계좌 기준이 아니다.
- S4는 운영 `DISABLED`, S5 D2-D8은 미결정, S2 U17은 공식 IV 기준 미해결, 실계좌 자본/위험값은 null/fail-closed, 0 new pairs, `operational_config_mutated=false`를 유지한다.

### 완료된 순서별 결과
| 작업 | 실행 결과 | 판정 범위 |
|---|---|---|
| S3 합성 손익·비용 민감도 | 486 조합(양/음 basis, 수수료·슬리피지·스프레드·차입·추적오차). 순손익 양수 324 / 음수 162. 기존 57 + 신규 4 테스트 통과 | `VALIDATION_ONLY_PASS(scope=S3-synthetic-basis-PnL-cost-borrow-spread-sensitivity-harness)` |
| S5 D2-D8 임시 가정 경계 | D2 9, D3 4, D4/D7 비용 108, D5 3, D6 7, D7 5, D8 1 케이스. 순손익 양수 54 / 음수 53 / 0 1. 기존 32 + 신규 5 테스트 통과 | `VALIDATION_ONLY_PASS(scope=S5-D2-D8-assumed-synthetic-boundary-and-cost-harness)`; 운영 진입 gate False 유지 |
| S4 DISABLED 격리 Greeks·헤지 손익 | up/down/flat, delta/gamma/theta/vega attribution, Mini hedge MTM, 27 비용 조합. 기존 193 + 신규 3 테스트 통과 | `VALIDATION_ONLY_PASS(scope=S4-disabled-isolated-Greeks-hedge-PnL-sensitivity)`; 운영 비활성 유지 |
| S1/S2/S7/S8 비용·슬리피지 | 전략별 27 조합. S1 6 fills 최대 15,000원, S2 8 fills 최대 20,000원, S7/S8 각 4 fills 최대 10,000원. 기존 회귀 S1 81, S2 437, S7 99, S8 93 통과; 신규 3 테스트 통과 | `VALIDATION_ONLY_PASS(scope=S1-S2-S7-S8-synthetic-execution-cost-envelope)`; gross PnL 성과로 간주하지 않음 |
| S1-S9 순차 합성 포트폴리오 | S4 제외 8개 전략 공유 ledger 진입·청산. peak reserve 3,997,766/5,000,000원, gross 330,000원, 비용 15,750원, net 314,250원, 최대 DD 303,000원, 종료 잔고 100,314,250원, 잔여 포지션 0, execution ID 42개 | `VALIDATION_ONLY_PASS(scope=S1-S9-sequential-synthetic-shared-portfolio-ledger; S4-disabled-skipped)`; full Production Virtual Runtime 자연 신호 통합 증거는 아님 |

### 테스트·불일치 처리
- S3/S4/S5 기존 집중 회귀: 57 / 193 / 32 passed. 신규 S3/S4/S5 테스트: 4 / 3 / 5 passed.
- S1/S2/S7/S8 기존 집중 회귀: 81 / 437 / 99 / 93 passed. 신규 비용 민감도: 3 passed.
- S2 배치 중 X2 8-process anchor 동시성 테스트가 1회 일시 실패했으나, 해당 테스트 단독 3회 재실행, 8-process 진단 3회, 해당 배치 전체 재실행 57건이 모두 통과했다. 재현 가능한 소스 결함은 확인되지 않아 소스 코드를 변경하지 않았다.
- S3의 2026-10-08 보존 원본은 격리 checkout에 없었지만 Root checkout의 read-only 원본 2개 SHA-256이 프로필 anchor와 일치했다. 원본 복사/수정 없이 대체 anchor 경로로 검증했다.
- S2 U17 공식 IV basis/identity는 계속 미해결. S5 D2-D8 임시 가정은 승인된 운영 결정으로 승격하지 않는다. S4는 운영 DISABLED 그대로다.

### 산출물
- `verification/run_a14_s3_synthetic_pnl_sensitivity_20261207.py`
- `reports/synth/A14_S3_SYNTHETIC_PNL_COST_SENSITIVITY_20261207.json/.md`
- `verification/run_a14_s5_d2_d8_assumed_boundary_20261207.py`
- `reports/synth/A14_S5_D2_D8_ASSUMED_SYNTHETIC_BOUNDARIES_20261207.json/.md`
- `tests/validation_only/test_a14_s3_synthetic_pnl_cost_sensitivity.py`
- `tests/validation_only/test_a14_s5_d2_d8_assumed_boundaries.py`
- `tests/validation_only/test_a14_s4_greeks_hedge_pnl_sensitivity.py`
- `verification/run_a14_s1_s2_s7_s8_cost_slippage_sensitivity_20261207.py` 및 해당 JSON/MD
- `verification/run_a14_s1_s9_sequential_synthetic_portfolio_20261207.py` 및 해당 JSON/MD
- `tests/validation_only/test_a14_s1_s2_s7_s8_cost_slippage_sensitivity.py`
- `tests/validation_only/test_a14_s1_s9_sequential_synthetic_portfolio.py`

### 최종 경계
- 위 손익/자본/비용/위험 수치는 모두 합성 가정이며 실계좌 성과·브로커 체결·실제 margin/fee/tax 증거가 아니다.
- S1-S9 포트폴리오는 validation-only shared-ledger 통합이며, Production Virtual Runtime의 전체 자연 신호 통합/실계좌 포트폴리오 인증은 아니다.
- KIS/REAL_VTS/Live, 인증/토큰/.env, real account/order/provider API, collector restart/new collection, scheduler 및 운영 설정 변경은 전부 미실행.
- Overall: `NOT_READY_FOR_LIVE`.

- A14 full pytest after adding 19 new regression tests: **2,126 passed / 0 failed / 0 skipped** (251.22s).
- py -3.14 -m compileall -q core application verification: PASS.
- git diff --check: PASS.
