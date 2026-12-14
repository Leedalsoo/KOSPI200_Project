# A22 P2 ? Parameter connectivity disposition (2026-12-13)

No parameter is promoted without a passing direction-of-change sensitivity test. Existing defaults and operating configuration remain unchanged.

## Strategy disposition

| Scope | CONNECTED | FILE_ONLY | BLOCKED | Note |
|---|---:|---:|---:|---|
| S6 | 3 | 2 | 0 | Canonical lowercase S6.insurance_qty is now CONNECTED; uppercase legacy alias remains read-only FILE_ONLY; candidate-only suppression time remains FILE_ONLY. |
| S2 | 1 | 2 | 0 | s2_volume_zscore_max is USER_PARAMETERS-synchronized through the manifest at unchanged 3.0; higher threshold 4.0 in a test reduces admission at Z=3.5. U16 retry count/deadline remain FILE_ONLY because U16RepairInput/virtual bridge has no USER_PARAMETERS injection path. |
| S3 | 2 | 23 | 0 | s3_cooldown_normal_exit and s3_cooldown_stop_exit are CONNECTED through manifest injection and direction tests. The other 23 S3 B values remain FILE_ONLY because they share entry/exit/trailing branches; OM-03 remains OPEN_MISMATCH. |
| S5 | 7 | 4 | 0 | Seven existing-position exit parameters are manifest-injected at unchanged defaults with direction tests; four entry-only values remain FILE_ONLY while CURRENT_EXECUTION_POLICY_APPROVED is false. The entry-contract 2 vs manifest 1 mismatch remains unchanged. |
| S7 | 7 | 0 | 0 | All seven B items are manifest-injected with unchanged defaults and direction tests. The separate trailing-drawdown code default 0.10 vs manifest 0.20 remains OPEN_MISMATCH; a sensitivity test verifies the manifest path without merging values. |
| S8 | 4 | 0 | 0 | Four B parameters (per-leg stop ratio, trailing activation multiple, retry count, retry confirmation timeout) are manifest-injected at unchanged defaults; each has a direction test. Existing S8 lifecycle/partial-fill/retry regressions pass. |
| S4 | 0 | 9 | 0 | Not in the prescribed A22 strategy order; isolated synthetic scope retained. |

## A22 strategy-order disposition

| Strategy/scope | CONNECTED | FILE_ONLY | BLOCKED | Explanation |
|---|---:|---:|---:|---|
| S6 | 3 | 2 | 0 | Two A21 sensitivity-tested values plus canonical S6.insurance_qty are CONNECTED; engine default now references Track6DailyTailInsurance.INSURANCE_QTY; uppercase alias and candidate-only suppression time remain FILE_ONLY. |
| S1 | 0 | 0 | 0 | No A22 B item in the A21 83-item audit. |
| S2 | 1 | 2 | 0 | s2_volume_zscore_max CONNECTED with test_s2_higher_volume_zscore_threshold_reduces_entry_admission; U16 retry count/deadline FILE_ONLY because the USER_PARAMETERS values are not passed into U16RepairInput or the virtual bridge. |
| S3 | 2 | 23 | 0 | Two cooldown values CONNECTED with direction tests; remaining 23 values are FILE_ONLY due shared entry/exit/trailing branches; OM-03 remains OPEN_MISMATCH. |
| S5 | 7 | 4 | 0 | Seven existing-position exit parameters CONNECTED with direction tests; four entry-only values remain FILE_ONLY because evaluate_gap returns before candidate evaluation while CURRENT_EXECUTION_POLICY_APPROVED is false. Contract-count mismatch remains unchanged. |
| S7 | 7 | 0 | 0 | Seven B parameters CONNECTED with direction tests; the separate 0.10 code fallback / 0.20 manifest drawdown mismatch remains open. The two entry-cutoff USER_PARAMETERS keys share one canonical manifest cutoff. |
| S8 | 4 | 0 | 0 | Four B parameters (per-leg stop ratio, trailing activation multiple, retry count, retry confirmation timeout) are manifest-injected at unchanged defaults; each has a direction test. Existing S8 lifecycle/partial-fill/retry regressions pass. |
| S9 | 0 | 0 | 0 | No A22 B item in the A21 83-item audit; the 15:00 user decision remains aligned. |
| Common execution | 0 | 20 | 0 | Session and market-sensor constants are shared across callers; individual injection would split common policy. |
| S4 (outside requested sequence) | 0 | 9 | 0 | Isolated synthetic-only strategy; A22 did not expand its validation scope. |

The 81 B items comprise S6 2 + S2 3 + S3 25 + S5 11 + S7 7 + S8 4 + common execution 20 + S4 9. S1/S9 have no B item. Twenty-three of the 81 B items are now CONNECTED after unchanged-default equivalence and passing direction tests: S2 1, S3 2, S5 7, S7 7, and S8 4. The remaining 58 B items are FILE_ONLY with item-specific reasons. The two pre-existing CONNECTED S6 parameters and the canonical lowercase S6.insurance_qty connection are additional to these 81. The A21 audit item S6.INSURANCE_QTY is the uppercase legacy alias and remains FILE_ONLY/read-only; its duplicate engine default now references the canonical strategy constant. The separate candidate-only suppression time remains FILE_ONLY because it is not used by the active standard registry.

## S2 volume Z-score connection evidence

- Source: config/USER_PARAMETERS.yaml:S2.s2_volume_zscore_max = 3.
- Sync target: config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.s2_volume_zscore_max = 3.0; scripts/sync_user_parameters.py --dry-run reports 73 targets aligned and diff=0.
- Runtime: Track2AsymmetricTrap.s2_volume_zscore_max is injected by standard_registry._instantiate_strategy through CONFIGURABLE_PARAMETERS.
- Baseline equivalence: default remains 3.0 and the original admission condition remains strict Z > threshold.
- Sensitivity: tests/core/test_a22_s2_parameter_sensitivity.py::test_s2_higher_volume_zscore_threshold_reduces_entry_admission; test-only 3.0 to 4.0 causes Z=3.5 to change from admitted to rejected.
- Focused S2 validation: 31 passed in parameter/config tests; 101 passed / 2 skipped in S2 composition and runtime regressions.

## S3 cooldown connection evidence

- Source values remain S3.s3_cooldown_normal_exit = 20 and S3.s3_cooldown_stop_exit = 40.
- Sync targets: Strategy_3_StatArb manifest parameters with the same values; standard_registry._instantiate_strategy passes them into the Track3StatisticalArbitrage dataclass constructor.
- Runtime branches: normal exits (market close, trailing profit lock, timeout, convergence close) call _normal_exit_cooldown(); stop-loss calls _stop_exit_cooldown().
- Baseline equivalence: default values remain 20 and 40; exit reason and all other strategy outputs are unchanged.
- Sensitivity: tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_normal_exit_cooldown_increases_post_close_cooldown_ticks and test_s3_higher_stop_exit_cooldown_increases_post_close_cooldown_ticks. Test-only 20?21 and 40?41 increase post-close cooldown_ticks by one.
- Focused S3 verification: 59 passed in S3 runtime/synthetic regressions; combined S3 + parameter-register/config tests: 83 passed; sync dry-run diff=0, 75 targets aligned.

## Individual dispositions for all 81 B items

Each row preserves the concrete reason and code location from the A21 structural audit. The two existing A21 S6 CONNECTED parameters and canonical lowercase S6.insurance_qty remain CONNECTED. Of the 81 structural B audit items, S2.s2_volume_zscore_max, the two S3 cooldown values, seven S5 exit parameters, seven S7 parameters, and four S8 stop/trailing/retry parameters are CONNECTED; the remaining 58 have item-specific FILE_ONLY reasons (including the uppercase S6 legacy alias).

| Strategy | Parameter | Current value | Code location | Specific reason |
|---|---|---:|---|---|
| 공통_실행 | `GLOBAL.global_market_return_window` | 현재값: 60 | `위치: core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL` | 시장 수익률 관측 구간다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_baseline_window` | 현재값: 240 | `위치: core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL` | 시장 기준값 비교 구간다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_minimum_return_window` | 현재값: 10 | `위치: core/sensor/market_condition_sensor.py:34 HARDCODED_LITERAL` | 시장 수익률 판정 최소 관측 구간다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_circuit_breaker_move` | 현재값: 0.08 | `위치: core/sensor/market_condition_sensor.py:54 HARDCODED_LITERAL` | 시장 급변 차단 변동 폭다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_crash_move` | 현재값: 0.02 | `위치: core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL` | 급락 국면 판정 가격 변동 폭다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_crash_vol_ratio` | 현재값: 2.5 | `위치: core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL` | 급락 판정 거래량 배수다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_high_vol_ratio` | 현재값: 1.4 | `위치: core/sensor/market_condition_sensor.py:58 HARDCODED_LITERAL` | 고변동 국면 판정 거래량 배수다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_flash_move_ratio` | 현재값: 0.005 | `위치: core/sensor/market_condition_sensor.py:89 HARDCODED_LITERAL` | 단기 급변 감지 비율다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_stress_vol_scale` | 현재값: 2 | `위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | 스트레스 점수 변동성 배율다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_stress_vol_weight` | 현재값: 0.65 | `위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | 스트레스 점수 변동성 가중치다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_stress_dd_scale` | 현재값: 0.1 | `위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | 스트레스 점수 낙폭 환산 기준다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_stress_dd_weight` | 현재값: 0.25 | `위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | 스트레스 점수 낙폭 가중치다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.global_market_stress_flash_weight` | 현재값: 0.1 | `위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | 스트레스 점수 급변 신호 가중치다. 같은 센서의 급락·고변동·스트레스 판정에서 다른 창 길이·임계값·가중치와 함께 쓰인다. 한 값만 분리 주입하면 판정 기준이 섞이므로 센서 설정 묶음과 시장상태 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.OPEN` | 현재값: '09:00:00' | `위치: core/market/session_policy.py:8 HARDCODED` | 정규장 시작 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.STABILIZATION_END` | 현재값: '09:05:00' | `위치: core/market/session_policy.py:9 HARDCODED` | 시초 안정화 종료 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.ENTRY_WINDOW_END` | 현재값: '09:30:00' | `위치: core/market/session_policy.py:10 HARDCODED` | 일반 신규 진입 종료 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.LIMIT_CUTOFF` | 현재값: '15:00:00' | `위치: core/market/session_policy.py:11 HARDCODED` | 지정가 주문 제한 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.MARKET_CUTOFF` | 현재값: '15:15:00' | `위치: core/market/session_policy.py:12 HARDCODED` | 시장가 주문 제한 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.PENDING_CANCEL_END` | 현재값: '15:20:00' | `위치: core/market/session_policy.py:13 HARDCODED` | 미체결 주문 취소 종료 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| 공통_실행 | `GLOBAL.CLOSE` | 현재값: '15:30:00' | `위치: core/market/session_policy.py:14 HARDCODED` | 정규장 종료 시각다. 공통 세션 상수이며 진입·주문 제한·취소·마감 처리의 여러 호출부가 공유한다. 단일 값만 설정화하면 호출부 간 시각이 어긋날 수 있어 공통 SessionPolicy 주입과 세션/주문 생명주기 회귀가 필요하다. |
| S2 | `s2_u16_additional_retry_limit` | 현재값: 3 | `위치: core/strategy/track2_u16_repair_lifecycle.py:116 HARDCODED_LITERAL` | U16 추가 재시도 최대 횟수다. U16 주문 복구 상태 전이와 재시도/만료 계산에 직접 연결된다. 설정 주입 시 재시도 소진·복구 종료 시점이 달라질 수 있어 lifecycle 설정과 fake-clock 회귀가 필요하다. |
| S2 | `s2_u16_repair_deadline` | 현재값: 120 | `위치: core/strategy/track2_u16_repair_lifecycle.py:161 HARDCODED_LITERAL` | U16 주문 복구 제한 시간(초)다. U16 주문 복구 상태 전이와 재시도/만료 계산에 직접 연결된다. 설정 주입 시 재시도 소진·복구 종료 시점이 달라질 수 있어 lifecycle 설정과 fake-clock 회귀가 필요하다. |
| S2 | `s2_volume_zscore_max` | Current value: 3 | core/strategy/track2_asymmetric_trap.py:43, 51, 79-80, 331; standard_registry._instantiate_strategy | CONNECTED. USER_PARAMETERS to manifest injection; baseline 3.0 unchanged. Higher threshold 4.0 rejects Z=3.5 in tests/core/test_a22_s2_parameter_sensitivity.py::test_s2_higher_volume_zscore_threshold_reduces_entry_admission. |
| S3 | `s3_cooldown_normal_exit` | Current value: 20 | config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.s3_cooldown_normal_exit | CONNECTED. Manifest-injected dataclass field; higher test-only value 21 increases post-close cooldown_ticks. Test: tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_normal_exit_cooldown_increases_post_close_cooldown_ticks. |
| S3 | `s3_cooldown_stop_exit` | Current value: 40 | config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.s3_cooldown_stop_exit | CONNECTED. Manifest-injected dataclass field; higher test-only value 41 increases post-close cooldown_ticks. Test: tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_stop_exit_cooldown_increases_post_close_cooldown_ticks. |
| S3 | `s3_extreme_move_block_sentinel` | 현재값: 999 | `위치: core/strategy/track3_statistical_arbitrage.py:243 HARDCODED_LITERAL` | 극단 변동 진입 차단 센티널다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_extreme_move_min_profit_multiplier` | 현재값: 3 | `위치: core/strategy/track3_statistical_arbitrage.py:244 HARDCODED_LITERAL` | 극단 변동 구간 최소 이익 배수다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_gap_entry_z_floor` | 현재값: 2 | `위치: core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL` | 갭 구간 진입 Z-score 하한다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_gap_entry_z_multiplier` | 현재값: 1.1 | `위치: core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL` | 갭 구간 진입 Z-score 배수다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_gap_min_profit_multiplier` | 현재값: 1.3 | `위치: core/strategy/track3_statistical_arbitrage.py:248 HARDCODED_LITERAL` | 갭 구간 최소 이익 배수다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_gap_profit_bypass_krw` | 현재값: 5000 | `위치: core/strategy/track3_statistical_arbitrage.py:323 HARDCODED_LITERAL` | 갭 구간 조기 청산 허용 이익 금액다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_gross_profit_capture_ratio` | 현재값: 0.8 | `위치: core/strategy/track3_statistical_arbitrage.py:268 HARDCODED_LITERAL` | 예상 총이익 중 실현 가능 이익 반영 비율다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_high_vol_entry_z_floor` | 현재값: 2.2 | `위치: core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL` | 고변동 구간 진입 Z-score 하한다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_high_vol_entry_z_multiplier` | 현재값: 1.2 | `위치: core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL` | 고변동 구간 진입 Z-score 배수다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_high_vol_min_profit_multiplier` | 현재값: 1.5 | `위치: core/strategy/track3_statistical_arbitrage.py:240 HARDCODED_LITERAL` | 고변동 구간 최소 이익 배수다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_high_vol_profit_bypass_krw` | 현재값: 10000 | `위치: core/strategy/track3_statistical_arbitrage.py:321 HARDCODED_LITERAL` | 고변동 구간 조기 청산 허용 이익 금액다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_minimum_net_exit_krw` | 현재값: -5000 | `위치: core/strategy/track3_statistical_arbitrage.py:320 HARDCODED_LITERAL` | 청산 허용 최소 순손익다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_minimum_spread_history_observations` | 현재값: 10 | `위치: core/analytics/track3.py:22 HARDCODED_LITERAL` | S3 분석 모듈의 최소 표본 수다. 전략 클래스가 아닌 공통 분석 모듈의 기본값이므로 분석기 생성 경로까지 설정을 전달해야 한다. 표본 부족 구간 회귀 없이 연결하면 통계 결과와 진입 판정이 달라질 수 있다. |
| S3 | `s3_normal_entry_z_floor` | 현재값: 1.5 | `위치: core/strategy/track3_statistical_arbitrage.py:251 HARDCODED_LITERAL` | 일반 구간 진입 Z-score 하한다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_reentry_z_distance_block` | 현재값: 0.8 | `위치: core/strategy/track3_statistical_arbitrage.py:262 HARDCODED_LITERAL` | 재진입 신호 최소 Z-score 거리다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_size_up_quantity` | 현재값: 2 | `위치: core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL` | 강한 신호에서 추가하는 계약 수다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_size_up_z_threshold` | 현재값: 2.5 | `위치: core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL` | 추가 계약 수 허용 Z-score 기준다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_trailing_profit_activation_krw` | 현재값: 30000 | `위치: core/strategy/track3_statistical_arbitrage.py:300 HARDCODED_LITERAL` | 이익 추적 시작 금액다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_trailing_ratio_1_3x_threshold` | 현재값: 1.3 | `위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | 1.3배 이익 구간 경계다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_trailing_ratio_2x_threshold` | 현재값: 2 | `위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | 2배 이익 구간 경계다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_trailing_retain_1_3x` | 현재값: 0.88 | `위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | 1.3배 구간 이익 보존 비율다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_trailing_retain_2x` | 현재값: 0.9 | `위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | 2배 구간 이익 보존 비율다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S3 | `s3_trailing_retain_base` | 현재값: 0.85 | `위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | 기본 구간 이익 보존 비율다. S3 진입·청산·재진입 분기 안에서 다른 Z-score 경계와 이익/손절 계산이 함께 작동한다. 생성자/manifest 주입 후 해당 분기별 회귀가 없으면 진입 횟수와 청산 시점에 연쇄 영향이 생길 수 있어 S3 설정 묶음으로 정리해야 한다. |
| S4 | `s4_basecamp_high_vol_ratio` | 현재값: 1.3 | `위치: core/strategy/track4_gamma_scalping.py:106 HARDCODED_LITERAL` | 고변동 베이스캠프 선택 비율다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_basecamp_low_vol_ratio` | 현재값: 0.85 | `위치: core/strategy/track4_gamma_scalping.py:103 HARDCODED_LITERAL` | 저변동 베이스캠프 선택 비율다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_basecamp_strike_offset` | 현재값: 2.5 | `위치: core/strategy/track4_gamma_scalping.py:105 HARDCODED_LITERAL` | 베이스캠프 옵션 행사가 간격다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_trailing_profit_activation_krw` | 현재값: 30000 | `위치: core/strategy/track4_gamma_scalping.py:165 HARDCODED_LITERAL` | 이익 추적 시작 금액다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_trailing_ratio_1_3x_threshold` | 현재값: 1.3 | `위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | 1.3배 이익 구간 경계다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_trailing_ratio_2x_threshold` | 현재값: 2 | `위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | 2배 이익 구간 경계다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_trailing_retain_1_3x` | 현재값: 0.88 | `위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | 1.3배 구간 이익 보존 비율다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_trailing_retain_2x` | 현재값: 0.9 | `위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | 2배 구간 이익 보존 비율다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S4 | `s4_trailing_retain_base` | 현재값: 0.85 | `위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | 기본 구간 이익 보존 비율다. S4 gamma-scalping 내부 literal이며 베이스캠프 선택과 trailing 청산 조건이 연동된다. S4는 격리 합성 검증 범위만 허용되므로 shared/default runtime과 분리된 profile 주입 및 S4 합성 회귀가 필요하다. |
| S5 | `s5_expected_move_multiplier` | 현재값: 1.1 | `location: core/strategy/track5_gap_divergence.py:182 HARDCODED_LITERAL` | FILE_ONLY: entry candidate is unreachable while CURRENT_EXECUTION_POLICY_APPROVED is false. |
| S5 | `s5_intraday_gap_window` | 현재값: 30 | `location: core/strategy/track5_gap_divergence.py:179 HARDCODED_LITERAL` | FILE_ONLY: evaluate_gap exits before the entry-window candidate while CURRENT_EXECUTION_POLICY_APPROVED is false. |
| S5 | `s5_maximum_abs_z_score` | 현재값: 4 | `location: core/strategy/track5_gap_divergence.py:186 HARDCODED_LITERAL` | FILE_ONLY: entry admission bound is unreachable while CURRENT_EXECUTION_POLICY_APPROVED is false. |
| S5 | `s5_minimum_gap_points` | 현재값: 1 | `location: core/strategy/track5_gap_divergence.py:182 HARDCODED_LITERAL` | FILE_ONLY: minimum-gap entry filter is unreachable while CURRENT_EXECUTION_POLICY_APPROVED is false. |
| S5 | `s5_option_close_min_open_ticks` | 현재값: 1 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_option_close_min_open_ticks` | CONNECTED: manifest-injected; higher minimum open ticks delays the second-leg option close. |
| S5 | `s5_profit_ratio_full_scale` | 현재값: 1 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_profit_ratio_full_scale` | CONNECTED: manifest-injected; higher profit ratio delays full-scale trailing activation. |
| S5 | `s5_profit_ratio_reduced_scale` | 현재값: 0.3 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_profit_ratio_reduced_scale` | CONNECTED: manifest-injected; higher profit ratio delays reduced-scale trailing activation. |
| S5 | `s5_trailing_reversal_floor` | 현재값: 0.1 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_trailing_reversal_floor` | CONNECTED: manifest-injected; higher reversal floor increases required pullback and delays trailing exit. |
| S5 | `s5_trailing_scale_full` | 현재값: 0.67 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_trailing_scale_full` | CONNECTED: manifest-injected; higher full trailing scale increases required reversal. |
| S5 | `s5_trailing_scale_reduced` | 현재값: 0.8 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_trailing_scale_reduced` | CONNECTED: manifest-injected; higher reduced trailing scale increases required reversal. |
| S5 | `s5_trailing_target_floor` | 현재값: 0.3 | `location: config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.s5_trailing_target_floor` | CONNECTED: manifest-injected; higher target floor raises trailing activation threshold and delays activation. |
| S6 | `INSURANCE_QTY` | 현재값: 1 | `위치: core/strategy/track6_daily_tail_insurance.py:89 HARDCODED; core/strategy/engine/s6_engine.py:19 HARDCODED` | S6 보험 계약 수다. 전략 모듈과 core/strategy/engine/s6_engine.py에 기본값이 중복되어 한쪽만 연결하면 수량 산정이 달라질 수 있다. 두 경로를 canonical 설정으로 통합하고 수량 산출 회귀가 필요하다. |
| S6 | `take_profit_suppression_time` | 현재값: '15:12:00' | `위치: core/strategy/engine/s6_rules.py:20 HARDCODED_LITERAL` | S6 이익보호 억제 시각이다. S6Rules/S6CandidatePlugin 경로에서만 쓰이고 active standard registry에는 연결되지 않는다. 후보 플러그인 적용 범위와 시각 경계 회귀를 확인하기 전에는 FILE_ONLY로 둔다. |
| S7 | `PER_LEG_STOP_MULTIPLE` | 현재값: 0.5 | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.PER_LEG_STOP_MULTIPLE` | CONNECTED: manifest-injected; higher stop multiple raises the stop trigger price and causes an earlier stop. |
| S7 | `PER_LEG_TRAILING_ACTIVATION_MULTIPLE` | 현재값: 2 | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.PER_LEG_TRAILING_ACTIVATION_MULTIPLE` | CONNECTED: manifest-injected; higher activation multiple delays trailing arm. |
| S7 | `s7_call_followup_timeout_minutes` | 현재값: 10 | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.s7_call_followup_timeout_minutes` | CONNECTED: manifest-injected; higher timeout delays CALL follow-up timeout. |
| S7 | `s7_entry_cutoff_time` | 현재값: '15:00:00' | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.s7_entry_cutoff_time` | CONNECTED: manifest-injected canonical cutoff; later cutoff delays lifecycle cutoff. |
| S7 | `s7_entry_cutoff_time_second` | 현재값: '15:00:00' | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.s7_entry_cutoff_time` | CONNECTED: alias to the same canonical manifest cutoff; later cutoff delays sequential CALL follow-up entry. |
| S7 | `s7_expiry_close_time` | 현재값: 1510 | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.s7_expiry_close_time` | CONNECTED: manifest-injected; later HHMM value delays expiry close. |
| S7 | `s7_volatility_entry_multiplier` | 현재값: 1.3 | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.s7_volatility_entry_multiplier` | CONNECTED: manifest-injected; higher multiplier reduces entry admission. |
| S8 | `s8_per_leg_stop_ratio` | 현재값: 0.5 | location: config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.s8_per_leg_stop_ratio | CONNECTED: manifest-injected at unchanged 0.50; higher test-only ratio raises the stop trigger mark and causes an earlier stop. Test: tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_per_leg_stop_ratio_triggers_stop_at_higher_mark. |
| S8 | `s8_retry_confirmation_timeout` | 현재값: 600 | location: config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.s8_retry_confirmation_timeout | CONNECTED: manifest-injected at unchanged 600 seconds; higher test-only timeout delays retry eligibility. Test: tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_retry_confirmation_timeout_delays_retry_eligibility. |
| S8 | `s8_retry_limit` | 현재값: 3 | location: config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.s8_retry_limit | CONNECTED: manifest-injected at unchanged 3 retries; higher test-only limit permits one additional retry before blocking. Test: tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_retry_limit_allows_one_more_retry. |
| S8 | `s8_trailing_activation_multiple` | 현재값: 2 | location: config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.s8_trailing_activation_multiple | CONNECTED: manifest-injected at unchanged 2.0; higher test-only multiple delays trailing activation. Test: tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_trailing_activation_multiple_delays_trailing_arm. |

## Summary

- S6: 3 CONNECTED (including canonical S6.insurance_qty) / 2 FILE_ONLY (uppercase legacy alias and candidate-only suppression time).
- S1: 0 items in the A21 B audit. S9: 0 items in the A21 B audit.
- S2: 3 FILE_ONLY; S3: 25 FILE_ONLY; S5: 11 FILE_ONLY; S7: 7 FILE_ONLY; S8: 4 FILE_ONLY.
- S4: 9 FILE_ONLY; common execution: 20 FILE_ONLY (outside the ordered strategy pass / shared-caller integration required).
- New sensitivity tests: 1. New CONNECTED promotions: 1 (canonical S6.insurance_qty; the uppercase legacy alias remains read-only). Operating values changed: 0.
- USER_PARAMETERS remains 220 total; CONNECTED 3 / FILE_ONLY 217 / LOCAL_ONLY 0.
- The canonical S6 insurance quantity path is now connected and sensitivity-tested; all remaining B audit rows are conservatively FILE_ONLY with item-specific reasons. `NOT_READY_FOR_LIVE` remains.
## S5 verified existing-position exit sensitivity

All seven parameters below use the unchanged USER_PARAMETERS baseline and a test-only one-step increase. The tests verify the specified output direction; the production defaults remain unchanged.

- `s5_trailing_target_floor`: `test_s5_higher_trailing_target_floor_delays_trailing_activation` ? activation threshold increases.
- `s5_trailing_reversal_floor`: `test_s5_higher_trailing_reversal_floor_delays_trailing_exit` ? required pullback increases.
- `s5_profit_ratio_full_scale`: `test_s5_higher_full_scale_profit_ratio_threshold_delays_full_scale_trailing` ? full-scale activation is delayed.
- `s5_profit_ratio_reduced_scale`: `test_s5_higher_reduced_scale_profit_ratio_threshold_delays_reduced_scale_trailing` ? reduced-scale activation is delayed.
- `s5_trailing_scale_full`: `test_s5_higher_full_trailing_scale_increases_required_reversal` ? required reversal increases.
- `s5_trailing_scale_reduced`: `test_s5_higher_reduced_trailing_scale_increases_required_reversal` ? required reversal increases.
- `s5_option_close_min_open_ticks`: `test_s5_higher_option_close_min_open_ticks_delays_option_close` ? second-leg option close is delayed.

The four entry-only parameters remain `FILE_ONLY`: `s5_intraday_gap_window`, `s5_minimum_gap_points`, `s5_expected_move_multiplier`, and `s5_maximum_abs_z_score`. The active `evaluate_gap` path returns `TRACK5_CURRENT_EXECUTION_POLICY_UNAPPROVED` before candidate evaluation while `CURRENT_EXECUTION_POLICY_APPROVED` is false.

| S7 | `TRAILING_DRAWDOWN__manifest` | current: 0.20 | `location: config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.TRAILING_DRAWDOWN` | CONNECTED: higher manifest drawdown delays per-leg trailing exit. The separate code fallback 0.10 remains unchanged; OPEN_MISMATCH is retained. |

## S7 direction tests

- `test_s7_higher_per_leg_stop_multiple_triggers_stop_at_higher_mark` ? higher stop multiple triggers at a higher mark.
- `test_s7_higher_trailing_activation_multiple_delays_trailing_arm` ? higher activation multiple delays trailing arm.
- `test_s7_higher_call_followup_timeout_minutes_delays_timeout` ? higher timeout delays timeout.
- `test_s7_higher_entry_cutoff_time_delays_lifecycle_cutoff` ? later cutoff delays lifecycle cutoff.
- `test_s7_higher_entry_cutoff_time_second_alias_delays_followup_entry` ? the second USER_PARAMETERS key uses the same canonical cutoff and delays follow-up entry.
- `test_s7_higher_expiry_close_time_delays_expiry_close` ? later HHMM value delays expiry close.
- `test_s7_higher_volatility_entry_multiplier_reduces_entry_admission` ? higher multiplier reduces admission.
- `test_s7_higher_manifest_trailing_drawdown_delays_trailing_exit` ? higher manifest drawdown delays exit; code fallback 0.10 is not merged with manifest 0.20.

## S8 direction tests

- `test_s8_higher_per_leg_stop_ratio_triggers_stop_at_higher_mark` ? higher stop ratio raises the stop trigger mark and causes earlier stop.
- `test_s8_higher_trailing_activation_multiple_delays_trailing_arm` ? higher activation multiple delays trailing arm.
- `test_s8_higher_retry_limit_allows_one_more_retry` ? higher retry limit permits one additional retry before blocking.
- `test_s8_higher_retry_confirmation_timeout_delays_retry_eligibility` ? higher confirmation timeout delays retry eligibility.
