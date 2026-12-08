# A19 P4 — 하드코딩 114건 주입 가능성 분석 및 안전 연결 (2026-12-08)

## 판정

`VALIDATION_ONLY_PASS(scope=A18-hardcoded-injection-audit)`

A18의 114개 항목을 전수 재분류했다. 기존 값을 바꾸지 않고, 실제 registry constructor/manifest 주입 경로와 USER_PARAMETERS baseline이 일치하는 항목만 연결했다.

| 판정 | 건수 | 처리 |
|---|---:|---|
| 안전 주입 가능 | 8 | 동일 기본값의 manifest 연결 완료 |
| 구조 변경 필요 | 83 | literal 추출, 중복 경로 통합, runtime context wiring 필요. 이번 작업에서 보류 |
| 동작 변경 필요(보류) | 23 | fail-closed, 운영 위험, retired 값, order lifecycle, 미승인 정책. 사용자 결정 카드로 유지 |
| **합계** | **114** | |

### 전략별 분류

| 범위 | 안전 주입 | 구조 변경 | 동작 변경 보류 |
|---|---:|---:|---:|
| 공통 GLOBAL | 0 | 20 | 6 |
| S1 | 0 | 0 | 1 |
| S2 | 0 | 3 | 5 |
| S3 | 5 | 25 | 0 |
| S4 | 1 | 9 | 0 |
| S5 | 1 | 11 | 2 |
| S6 | 0 | 4 | 4 |
| S7 | 1 | 7 | 2 |
| S8 | 0 | 4 | 1 |
| S9 | 0 | 0 | 2 |
| **합계** | **8** | **83** | **23** |

## 안전 주입 8개 — 완료

| 항목 | 기존값 | 런타임 주입 확인 | 처리 |
|---|---:|---|---|
| S3.max_holding_ticks | 300 | Strategy_3_StatArb constructor | manifest target 추가 |
| S3.min_required_profit | 15,000 | manifest/constructor | mapped 활성화 |
| S3.z_entry_threshold | 2.0 | manifest/constructor | mapped 활성화 |
| S3.z_exit_threshold | 0.2 | manifest/constructor | mapped 활성화 |
| S3.z_stop_loss_threshold | 3.5 | manifest/constructor | mapped 활성화 |
| S4.equity_threshold | 0 | isolated S4 constructor | mapped 활성화, 격리 유지 |
| S5.z_threshold | 1.5 | S5 constructor | mapped 활성화, D2-D8 synthetic-only |
| S7.insurance_qty | 1 | S7 constructor | mapped 활성화 |

- `config/user_parameters.schema.yaml`: S3 5개, S4 1개, S5 1개 등 7개 신규 mapping 활성화. S7 `insurance_qty`의 기존 canonical lowercase mapping 1개를 재사용; legacy uppercase `INSURANCE_QTY`는 중복 편집 방지를 위해 read-only 유지. S3 max_holding_ticks manifest target 추가.
- `config/USER_PARAMETERS.yaml`: 기존 값 유지, S3 max_holding_ticks 연결 주석만 보강.
- strategy-manifest values, strategy source, activation flags, runtime safety flags 변경 없음.
- S4는 isolated-only, S5는 `CURRENT_EXECUTION_POLICY_APPROVED=False`, S7은 `runtime_config_verified=False` 유지.
- S6 INSURANCE_QTY는 별도 `core/strategy/engine/s6_engine.py` 기본값이 있어 한쪽만 연결하면 불일치하므로 보류.

## 23개 동작 변경 필요 — 사용자 결정 카드

아래 값은 이번 작업에서 변경하지 않는다.

1. GLOBAL.max_order_qty (50) — 운영 주문 수량 한도.
2. GLOBAL.max_margin_utilization_ratio__code (0.85) — 운영 증거금 위험값.
3. GLOBAL.per_trade_risk_ratio (null) — fail-closed 유지.
4. GLOBAL.daily_loss_limit_ratio (null) — fail-closed 유지.
5. GLOBAL.weekly_loss_limit_ratio (null) — fail-closed 유지.
6. GLOBAL.max_concurrent_risk_ratio (null) — fail-closed 유지.
7. S1.max_hedge_allowed — legacy constructor compatibility 인자, 실제 hedge 동작에 연결되지 않음.
8. S2.STOP_LOSS_RATIO__code (null) — direct default fail-closed; 별도 manifest parameter는 유지.
9. S2.TRAILING_PULLBACK_RATIO (null) — 미결정.
10. S2.retry_interval_seconds (null) — 미측정.
11. S2.stop_loss_ratio (null) — 미결정.
12. S2.trailing_pullback_ratio (null) — 미결정.
13. S5.ENTRY_QUANTITY__code (2) — retired compatibility; manifest 값과 동기화 금지.
14. S5.EXIT_PROPOSAL_QUANTITY (1) — exit proposal marker이며 close quantity가 아님.
15. S6.fallback_on_preflight_unavailable — 주문 lifecycle 의미.
16. S6.fallback_on_submitted_order_timeout — 주문 lifecycle 의미.
17. S6.order_timeout_seconds — 주문 timeout 의미.
18. S6.timeout_split (null) — 미결정.
19. S7.TRAILING_DRAWDOWN__code (0.10) — direct default; manifest runtime 값 0.20과 구별 유지.
20. S7.track7_order_timeout_seconds (null) — 미측정.
21. S8.MIN_BUDGET__code (null) — retired budget gate.
22. S9.ENTRY_EVALUATION_TIME — S9 runtime policy 미승인.
23. S9.OPENING_MOVE_THRESHOLD — S9 runtime policy 미승인.

## 83개 구조 변경 필요

- 공통 GLOBAL market sensor thresholds 및 session policy times: 20.
- S2: 3; S3: 25; S4: 9; S5: 11; S6: 4; S7: 7; S8: 4.
- 메서드 내부 literal 추출, 중복 엔진/strategy source 통합, runtime context wiring이 필요하다. 이번 작업에서는 source 변경을 하지 않았다.
- S6 INSURANCE_QTY 중복 엔진 상수는 이 범주에 포함한다.

## 회귀 및 동작 보존

- 변경 전 전략 회귀: **46 passed / 0 failed**.
- 변경 후 설정/registry + 동일 전략 회귀 묶음: **70 passed / 0 failed**.
- `py scripts/validate_user_parameters.py`: PASS.
- `py scripts/sync_user_parameters.py --dry-run`: **diff=0**, 70 target values; manifest 변경 없음.
- schema T4 count: complete **25** (17 + 8), blocked **106**, total **131**.
- 8개 항목의 실제 registry instance values와 manifest/YAML baseline이 일치함을 테스트로 고정했다.
- P4 전후 전략 source/manifest value가 바뀌지 않아 전략 출력 변경 없음.

`NOT_READY_FOR_LIVE` 유지.