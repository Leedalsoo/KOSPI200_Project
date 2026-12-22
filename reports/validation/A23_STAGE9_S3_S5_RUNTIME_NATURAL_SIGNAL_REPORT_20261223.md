# A23 Stage 9 — S3/S5 시간변화형 자연 신호 Virtual Runtime 검증 (2026-12-23)

## 최종 판정

`STAGE9_SYNTHETIC_RUNTIME_PASS / STRATEGY_SYNTHETIC_COVERAGE_9_OF_9 / SHARED_RUNTIME_8_OF_8 / S4_ISOLATED_ONLY / NOT_READY_FOR_LIVE`

Stage 8에서 Runtime lifecycle이 미완료였던 S3·S5를 2026-12-23 사용자 승인 범위인 합성 검증 전용 Virtual Runtime에서 추가 검증했다. Stage 8의 기존 결과와 제한은 보존한다. S4는 isolated-only이며, 9/9는 각 전략별 synthetic validation 경로의 커버리지이지 Production 또는 Live readiness를 의미하지 않는다.

## 사용자 승인 경계

기준: `config/validation_only/A23_STAGE9_S3_S5_RUNTIME_APPROVAL_20261223.json`

- 승인 범위: `SYNTHETIC_VALIDATION_ONLY` Virtual Runtime.
- S3: `SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET` identity를 `SYNTHETIC:DERIVED_SCENARIO` provenance와 함께 가상 검증 경로에서만 허용.
- S5: Track5 replacement Option-only entry policy를 합성 검증에서만 승인. 옵션 1계약, 최소 gap 1.0 point, synthetic anchor provenance 필수.
- Production/Live/REAL_VTS, KIS 인증/API, 외부 브로커 주문, 실계좌, 신규 데이터 수집은 계속 비활성화.
- `max_order_qty=1`, global margin cap 0.50, account capital/loss limits null/fail-closed, operational new entries 0 유지.

## S3 — 자연 진입·청산 Virtual Runtime E2E

- 시간 변화형 합성 입력에서 09:10 자연 진입 신호를 생성하고 Futures + Synthetic Cash Basket 2-leg 계획으로 전달.
- Cash Basket hedge quantity는 Futures notional ÷ (cash price × beta × unit multiplier)로 산출. 검증 fixture는 Futures multiplier 250,000 KRW/point, cash proxy 50,000 KRW, beta 1.00, unit multiplier 1.
- 진입: 2/2 legs `FILLED`, 각 주문 1계약, group complete, position open.
- 09:25 시간 변화형 수렴 입력에서 자연 `CLOSE_STAT_ARB` 청산 신호 생성.
- 청산 계획은 종목 식별자별 side로 검증한다. 레그 배열 순서는 식별자 정렬로 바뀔 수 있으므로 배열 index에 기대지 않는다. Futures는 `BUY`, Cash Basket은 `SELL`.
- 청산: 2/2 legs `FILLED`, group complete, position flat, open lots 0, VSSF account positions 0, 총 order commands 4.
- Runtime/VSSF cash-basket scope guard는 S3의 합성 identity와 `SYNTHETIC:` provenance를 요구하며, validation entry/close purpose만 허용한다. Live/Production 경로는 활성화하지 않았다.

## S5 — 자연 Option-only 진입·청산 Virtual Runtime E2E

- 승인된 replacement entry policy와 provenance가 검증된 synthetic gap 입력에서 자연 옵션 진입 신호를 생성.
- 옵션 1계약만 validation-only Virtual Runtime으로 전달하고 체결·포지션을 검증.
- 이후 시간 변화형 gap/가격 입력에서 자연 option exit signal을 생성하고 기존 보유 lot 기준으로 청산.
- 진입/청산 Runtime lifecycle 및 최종 flat 상태 검증. Production entry, Live, REAL_VTS, 외부 브로커 주문은 포함하지 않는다.

## 전략별 자연 Runtime 커버리지

- Stage 8 완료 경로: S1, S2, S4(isolated-only), S6, S7, S8, S9.
- Stage 9 추가 경로: S3, S5.
- 결과: 전략별 synthetic validation-only 자연 Runtime lifecycle 9/9. Shared Runtime 대상 8개(S1,S2,S3,S5,S6,S7,S8,S9)는 전략별 Virtual Runtime 검증 경로 8/8이며, S4는 별도 isolated-only.
- 이는 단일 동시 shared-account soak, 시장 적합성, 실제 체결 품질, 수익성, 계좌 리스크 또는 Live 인증이 아니다.

## 테스트 및 전체 회귀 결과

- Stage 9 focused S3/S5 policy/runtime tests: 9 passed.
- Stage 8 temporal market-data + Runtime delivery + Stage 9 + cash identity focused batch: 32 passed.
- Staged clean-checkout full pytest: **2,367 passed / 0 failed / 0 errors / 1 skipped / 2,368 total**; exit 0.
- Node IDs collected/partitioned: 2,368/2,368; 381 serial stages; maximum 10 node IDs/stage; per-stage timeout 180 seconds; timed out stages 0.
- JUnit files: 381; aggregate JUnit totals: 2,368 tests, 0 failures, 0 errors, 1 skipped.
- Preserved fixtures: 103/103 copied; absent 0; SHA mismatch 0. External Q25_A8_R10 fixtures: 7/7 copied with SHA verification.
- Sole skip: `tests/verification/test_a23_synthetic_data_generator.py:158` — Windows directory symlinks unavailable.
- Post-run config/register and registry/read-model verification: 34 passed; staged runner partitioning self-tests: 4 passed. `compileall`: PASS; `git diff --check`: PASS.
- Evidence directory: `reports/evidence/A23/stage9_20261223/full_regression_final_v3_20261223/` (`result.json`, `stage_progress.json`, `stage_results.json`, 381 JUnit files, per-stage logs, skip audit, overlay manifests).
- Full-run base HEAD: `0eb3397f4eb3693360919e75713b1fd138b0d667`; tested working-tree overlay: 97 files; code overlay: 70 files. After the full run, only the validation registry/status renderer and documentation/metadata were updated; strategy and Virtual Runtime source files were unchanged after the run.
- All pytest worktree/temp/cache/basetemp/evidence writes remained on D:. C: was not used as a pytest or temp destination.

## 미해결·안전 제한

- S3 `OM-03` timestamp provenance remains `OPEN_MISMATCH`; this synthetic path does not resolve authoritative source-time ownership.
- S2 U17 official Option Master/IV/time evidence, real broker fills, official fees/taxes/margin, account capital/loss limits, 30 completed real round trips, market-day soak and independent review remain outstanding.
- Synthetic/virtual fill results are plumbing validation only and must not be represented as real execution, profitability, or Production readiness.
- Overall: `SYNTHETIC / NOT_READY_FOR_LIVE`.
