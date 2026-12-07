SUPERSEDED BY: CURRENT_STATUS_20261207 (일부 서술이 현행과 다름)

# A14 보정 — 2~4단계 합성 검증은 차단하지 않는다 (2026-12-07)

## 사용자 기준 확정

실계좌 개설 전까지 실제 시장 데이터가 부족하다는 이유로 2~4단계 전체를 BLOCKED 처리하지 않는다. 실제 데이터 경로와 합성 검증 경로를 분리하고, 합성 경로는 합성 데이터·수치로 끝까지 검증한다.

- 실제 데이터 경로: REAL_PRESERVED 중 출처·정합성이 검증된 범위만 사용한다. 부족한 부분은 REAL_DATA_UNVERIFIED로 기록한다.
- 합성 경로: 부족한 입력은 ASSUMED_SYNTHETIC / SYNTHETIC 네임스페이스로 보완하고 Stage 2 신호·재생, Stage 3 비용·위험, Stage 4 가상계좌 통합을 수행한다.
- 합성 결과는 실계좌 전 검증 증거로 인정하며 VALIDATION_ONLY_PASS(scope=synthetic-stage-N)로 판정한다. 단, 실제 시장 수익성·실제 체결 품질·Live readiness를 입증했다고 표현하지 않는다.
- 합성 지표와 실제 데이터 지표는 별도 표/별도 provenance로 유지하며 합산하지 않는다.
- 결과 확인 전에 시나리오, seed, 가정값, 비용·슬리피지 범위, 합격 기준을 고정한다. 결과를 본 뒤 유리하게 조정하지 않는다.
- synthetic account는 SYNTHETIC_ACCOUNT로 격리한다. 실제 계좌 자본·위험은 null/fail-closed, operational_config_mutated=false, 0 new pairs 유지.
- S4 DISABLED는 운영 기본값으로 유지하되, 별도 synthetic fixture/runtime harness에서만 전략 로직을 검증할 수 있다. 운영 활성화는 하지 않는다.
- S5 D2-D8은 사용자 결정으로 간주하지 않는다. 단계별 합성 실험용 임시 후보값을 ASSUMED_SYNTHETIC으로 명시해 민감도/경계 검증만 하고, 미결정 상태를 유지한다.
- S2 U17은 synthetic logic test를 수행할 수 있지만 실제 공식 IV/변동성 근거가 해결된 것으로 간주하지 않는다.
- A13 T1-T8 결과는 기존 배관 증거로 재사용한다. A13만으로 Stage 2 손익 재생, Stage 3 비용·위험 민감도, Stage 4 다전략 포트폴리오 결과가 완료됐다고 간주하지 않는다.

## 수정된 A14 2~4단계 상태

| 전략 | 2단계 합성 신호·재생 | 3단계 합성 비용·위험 | 4단계 합성 통합 | 실제 데이터 미검증 항목 |
|---|---|---|---|---|
| S1 | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | 실제 depth/fill/cost |
| S2 | SYNTHETIC_VALIDATION_PENDING (U17 logic-only) | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | official IV/unit/volatility |
| S3 | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | 실제 tradable spread identity/cost |
| S4 | SYNTHETIC_VALIDATION_PENDING (DISABLED harness only) | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING (not enabled) | actual lots/account Greeks |
| S5 | SYNTHETIC_VALIDATION_PENDING (D2-D8 test assumptions only) | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | user decisions remain unset |
| S6 | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | actual contract/fill/account cost |
| S7 | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | actual weekly chain/fills |
| S8 | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | actual monthly chain/fills |
| S9 | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | SYNTHETIC_VALIDATION_PENDING | official open/close, actual multiplier/fills |

SYNTHETIC_VALIDATION_PENDING means the work remains to be executed; it is not a blocker. Do not relabel it PASS until replay, risk, and integration evidence exists. BLOCKED remains reserved for a technical inability to execute even a synthetic test after the prescribed retries, or for a safety boundary that cannot be tested without prohibited access.

## Execution order

1. Freeze synthetic fixtures/seed/assumption manifest and pass criteria before evaluating results.
2. Run S6 and S9 first; then S1, S3, S7, S8; then S2; finally S5 and S4 in isolated validation-only harnesses.
3. Stage 2: reproduce strategy signal and entry/exit replay using synthetic market paths; use conservative executable-side prices, model no-fill when depth is insufficient, record trades/frequency/gross PnL/drawdown/loss streak.
4. Stage 3: apply explicit synthetic fee/tax/margin/slippage assumptions and 3-level adverse sensitivity; report net PnL, percentile distribution, worst regime, max drawdown, reserve breaches. Null operational account limits remain null.
5. Stage 4: sequential portfolio replay with strategy isolation, conflict/overlap, synthetic capital and margin budget, order/fill/cancel/position state, restart/idempotency and risk aggregation. No operational runtime mutation or actual order route.
6. Publish per-strategy manifests, raw synthetic event logs, metrics and test evidence. If a source-code defect is reproduced, fix source, add regression, run focused/full regression, explicit-file commit and non-force push.

## Current truthful status

A14 Stage 1 real-data audit is complete. A13 T1-T8 synthetic plumbing validation is complete. A14 Stage 2-4 synthetic performance/risk/portfolio replay has NOT yet been executed by this correction. Therefore Stage 2-4 are NOT BLOCKED; they are SYNTHETIC_VALIDATION_PENDING. Overall real-investment readiness remains NOT_READY_FOR_LIVE. Stage 5 REAL_VTS and Stage 7 live small-trade remain separate written-approval gates.

---

## 2026-12-07 진행 재검증 갱신

S1~S9 strategy manifest test sets focused revalidation: 1,339 executions; 1,333 unique selected tests after shared-file overlap. Full pytest 2,107 passed / 0 failed / 0 skipped (249.58s), compileall PASS, git diff --check PASS. Stage 2~4의 전략별 기존 synthetic E2E/risk evidence를 재분류한 상세표는 reports/synth/A14_SYNTHETIC_STAGE2_4_PROGRESS_20261207.md에 기록했다.

현재 Stage 2는 S1/S2/S6/S7/S8/S9에서 validation-only natural-signal/runtime evidence가 있고 S3/S4/S5는 partial이다. Stage 3은 S6/S9 risk sensitivity가 상대적으로 완료됐으나 S1/S2/S7/S8의 adverse fee/slippage sensitivity 및 S3/S4/S5 synthetic cost profile은 추가 작업이 남았다. Stage 4는 S6/S9 순차, S7/S8 group lifecycle 등 부분 evidence가 있으나 S1-S9 unified sequential synthetic portfolio는 미완료다. 전체 Stage 2~4 완료로 표시하지 않는다. NOT_READY_FOR_LIVE 유지.