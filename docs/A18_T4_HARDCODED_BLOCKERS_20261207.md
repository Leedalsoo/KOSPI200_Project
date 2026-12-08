# A18 T4 — 하드코딩 설정화 판정 (2026-12-07)

- A/B 하드코딩 파라미터 그룹: 131
- 기존 manifest 주입 경로 확인 및 완료 처리: 17
- BLOCKED_BEHAVIOR_CHANGE 개별 기록: 114
- 하드코딩 위치 수: 133

## 완료 처리

아래 항목은 코드의 CONFIGURABLE_PARAMETERS 허용 목록과 core/strategy/standard_registry.py::_instantiate_strategy의 manifest 주입 경로가 확인되었습니다. 코드 기본값은 fallback으로 남지만 런타임에서는 manifest 값이 주입됩니다. 사용자 파일 변경은 manifest 동기화를 통해 적용됩니다.

- S1.MAX_OPEN_SHORT_CONTRACTS — S1-MAX-OPEN-SHORT-CONTRACTS, S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976
- S1.SHORT_OFFSET_POINTS — S1-SHORT-OFFSET-POINTS, S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975
- S1.SHORT_STEP_POINTS — S1-SHORT-STEP-POINTS, S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974
- S2.BASIS_MIN_THRESHOLD — S2-BASIS-MIN-THRESHOLD, S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989
- S2.ENTRY_QUANTITY — S2-ENTRY-QUANTITY, S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978
- S2.LOW_VOL_THRESHOLD_RATIO — S2-LOW-VOL-THRESHOLD-RATIO, S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981
- S2.MAX_DAILY_ENTRIES — S2-MAX-DAILY-ENTRIES, S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979
- S2.NARROW_LONG_OFFSET — S2-NARROW-LONG-OFFSET, S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985
- S2.NARROW_SHORT_OFFSET — S2-NARROW-SHORT-OFFSET, S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984
- S2.OBI_NEUTRAL_THRESHOLD — S2-OBI-NEUTRAL-THRESHOLD, S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988
- S2.POC_DISTANCE_THRESHOLD — S2-POC-DISTANCE-THRESHOLD, S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990
- S2.WIDE_LONG_OFFSET — S2-WIDE-LONG-OFFSET, S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983
- S2.WIDE_SHORT_OFFSET — S2-WIDE-SHORT-OFFSET, S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982
- S5.MINI_FUTURES_QUANTITY — S5-MINI-FUTURES-QUANTITY, S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996
- S7.STRIKE_OFFSET — S7-STRIKE-OFFSET, S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004, S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019
- S8.MACRO_HEDGE_MARGIN_LIMIT — S8-MACRO-HEDGE-MARGIN-LIMIT, S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009
- S8.TAKE_PROFIT_RETAIN_RATIO — S8-TAKE-PROFIT-RETAIN-RATIO, S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008

## BLOCKED_BEHAVIOR_CHANGE 개별 목록

아래 항목은 기존 manifest 주입 경로가 확인되지 않았습니다. 코드 변경으로 사용자 파일을 직접 읽게 하는 방식은 전략별 회귀 산출을 동일하게 보존한다는 근거가 없으므로 미적용했습니다. 이는 변경 후 실패가 관측됐다는 뜻이 아니라, 동작 보존을 입증하지 못해 변경 전에 차단했다는 뜻입니다.

- 공통_실행.GLOBAL.max_order_qty | IDs: GLOBAL-MAX-ORDER-QTY | 현재값: 50 | 위치: core/risk/risk_config.py:21 HARDCODED
- 공통_실행.GLOBAL.max_margin_utilization_ratio__code | IDs: GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966 | 현재값: 0.85 | 위치: core/risk/risk_config.py:23 HARDCODED
- 공통_실행.GLOBAL.per_trade_risk_ratio | IDs: GLOBAL-PER-TRADE-RISK-RATIO | 현재값: None | 위치: environments/high_speed/validation_only_dynamic_risk_engine.py:150 HARDCODED
- 공통_실행.GLOBAL.daily_loss_limit_ratio | IDs: GLOBAL-DAILY-LOSS-LIMIT-RATIO | 현재값: None | 위치: environments/high_speed/validation_only_dynamic_risk_engine.py:151 HARDCODED
- 공통_실행.GLOBAL.weekly_loss_limit_ratio | IDs: GLOBAL-WEEKLY-LOSS-LIMIT-RATIO | 현재값: None | 위치: environments/high_speed/validation_only_dynamic_risk_engine.py:152 HARDCODED
- 공통_실행.GLOBAL.max_concurrent_risk_ratio | IDs: GLOBAL-MAX-CONCURRENT-RISK-RATIO | 현재값: None | 위치: environments/high_speed/validation_only_dynamic_risk_engine.py:153 HARDCODED
- 공통_실행.GLOBAL.global_market_return_window | IDs: GLOBAL-MARKET-RETURN-WINDOW | 현재값: 60 | 위치: core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_baseline_window | IDs: GLOBAL-MARKET-BASELINE-WINDOW | 현재값: 240 | 위치: core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_minimum_return_window | IDs: GLOBAL-MARKET-MINIMUM-RETURN-WINDOW | 현재값: 10 | 위치: core/sensor/market_condition_sensor.py:34 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_circuit_breaker_move | IDs: GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE | 현재값: 0.08 | 위치: core/sensor/market_condition_sensor.py:54 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_crash_move | IDs: GLOBAL-MARKET-CRASH-MOVE | 현재값: 0.02 | 위치: core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_crash_vol_ratio | IDs: GLOBAL-MARKET-CRASH-VOL-RATIO | 현재값: 2.5 | 위치: core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_high_vol_ratio | IDs: GLOBAL-MARKET-HIGH-VOL-RATIO | 현재값: 1.4 | 위치: core/sensor/market_condition_sensor.py:58 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_flash_move_ratio | IDs: GLOBAL-MARKET-FLASH-MOVE-RATIO | 현재값: 0.005 | 위치: core/sensor/market_condition_sensor.py:89 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_stress_vol_scale | IDs: GLOBAL-MARKET-STRESS-VOL-SCALE | 현재값: 2 | 위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_stress_vol_weight | IDs: GLOBAL-MARKET-STRESS-VOL-WEIGHT | 현재값: 0.65 | 위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_stress_dd_scale | IDs: GLOBAL-MARKET-STRESS-DD-SCALE | 현재값: 0.1 | 위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_stress_dd_weight | IDs: GLOBAL-MARKET-STRESS-DD-WEIGHT | 현재값: 0.25 | 위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL
- 공통_실행.GLOBAL.global_market_stress_flash_weight | IDs: GLOBAL-MARKET-STRESS-FLASH-WEIGHT | 현재값: 0.1 | 위치: core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL
- 공통_실행.GLOBAL.OPEN | IDs: GLOBAL-SESSION-OPEN | 현재값: '09:00:00' | 위치: core/market/session_policy.py:8 HARDCODED
- 공통_실행.GLOBAL.STABILIZATION_END | IDs: GLOBAL-SESSION-STABILIZATION-END | 현재값: '09:05:00' | 위치: core/market/session_policy.py:9 HARDCODED
- 공통_실행.GLOBAL.ENTRY_WINDOW_END | IDs: GLOBAL-SESSION-ENTRY-WINDOW-END | 현재값: '09:30:00' | 위치: core/market/session_policy.py:10 HARDCODED
- 공통_실행.GLOBAL.LIMIT_CUTOFF | IDs: GLOBAL-SESSION-LIMIT-CUTOFF | 현재값: '15:00:00' | 위치: core/market/session_policy.py:11 HARDCODED
- 공통_실행.GLOBAL.MARKET_CUTOFF | IDs: GLOBAL-SESSION-MARKET-CUTOFF | 현재값: '15:15:00' | 위치: core/market/session_policy.py:12 HARDCODED
- 공통_실행.GLOBAL.PENDING_CANCEL_END | IDs: GLOBAL-SESSION-PENDING-CANCEL-END | 현재값: '15:20:00' | 위치: core/market/session_policy.py:13 HARDCODED
- 공통_실행.GLOBAL.CLOSE | IDs: GLOBAL-SESSION-CLOSE | 현재값: '15:30:00' | 위치: core/market/session_policy.py:14 HARDCODED
- S1.max_hedge_allowed | IDs: S1-MAX-HEDGE-ALLOWED | 현재값: 20 | 위치: core/strategy/track1_tail_defense.py:56 HARDCODED
- S2.STOP_LOSS_RATIO__code | IDs: S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980 | 현재값: None | 위치: core/strategy/track2_asymmetric_trap.py:27 HARDCODED
- S2.TRAILING_PULLBACK_RATIO | IDs: S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987 | 현재값: None | 위치: core/strategy/track2_asymmetric_trap.py:34 HARDCODED
- S2.retry_interval_seconds | IDs: S2-RETRY-INTERVAL-SECONDS | 현재값: None | 위치: core/strategy/track2_u16_repair_lifecycle.py:41 HARDCODED
- S2.s2_u16_additional_retry_limit | IDs: S2-U16-ADDITIONAL-RETRY-LIMIT | 현재값: 3 | 위치: core/strategy/track2_u16_repair_lifecycle.py:116 HARDCODED_LITERAL
- S2.s2_u16_repair_deadline | IDs: S2-U16-REPAIR-DEADLINE | 현재값: 120 | 위치: core/strategy/track2_u16_repair_lifecycle.py:161 HARDCODED_LITERAL
- S2.s2_volume_zscore_max | IDs: S2-VOLUME-ZSCORE-MAX | 현재값: 3 | 위치: core/strategy/track2_asymmetric_trap.py:326 HARDCODED_LITERAL
- S2.stop_loss_ratio | IDs: S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969 | 현재값: None | 위치: core/risk/track2_u18_exit_policy.py:15 HARDCODED
- S2.trailing_pullback_ratio | IDs: S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971 | 현재값: None | 위치: core/risk/track2_u18_exit_policy.py:17 HARDCODED
- S3.max_holding_ticks | IDs: S3-MAX-HOLDING-TICKS-CODE | 현재값: 300 | 위치: core/strategy/track3_statistical_arbitrage.py:64 HARDCODED
- S3.min_required_profit | IDs: S3-MIN-REQUIRED-PROFIT, S3-MIN-REQUIRED-PROFIT-CODE | 현재값: 15000 | 위치: core/strategy/track3_statistical_arbitrage.py:65 HARDCODED
- S3.s3_cooldown_normal_exit | IDs: S3-COOLDOWN-NORMAL-EXIT | 현재값: 20 | 위치: core/strategy/track3_statistical_arbitrage.py:296 HARDCODED_LITERAL
- S3.s3_cooldown_stop_exit | IDs: S3-COOLDOWN-STOP-EXIT | 현재값: 40 | 위치: core/strategy/track3_statistical_arbitrage.py:310 HARDCODED_LITERAL
- S3.s3_extreme_move_block_sentinel | IDs: S3-EXTREME-MOVE-BLOCK-SENTINEL | 현재값: 999 | 위치: core/strategy/track3_statistical_arbitrage.py:243 HARDCODED_LITERAL
- S3.s3_extreme_move_min_profit_multiplier | IDs: S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER | 현재값: 3 | 위치: core/strategy/track3_statistical_arbitrage.py:244 HARDCODED_LITERAL
- S3.s3_gap_entry_z_floor | IDs: S3-GAP-ENTRY-Z-FLOOR | 현재값: 2 | 위치: core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL
- S3.s3_gap_entry_z_multiplier | IDs: S3-GAP-ENTRY-Z-MULTIPLIER | 현재값: 1.1 | 위치: core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL
- S3.s3_gap_min_profit_multiplier | IDs: S3-GAP-MIN-PROFIT-MULTIPLIER | 현재값: 1.3 | 위치: core/strategy/track3_statistical_arbitrage.py:248 HARDCODED_LITERAL
- S3.s3_gap_profit_bypass_krw | IDs: S3-GAP-PROFIT-BYPASS-KRW | 현재값: 5000 | 위치: core/strategy/track3_statistical_arbitrage.py:323 HARDCODED_LITERAL
- S3.s3_gross_profit_capture_ratio | IDs: S3-GROSS-PROFIT-CAPTURE-RATIO | 현재값: 0.8 | 위치: core/strategy/track3_statistical_arbitrage.py:268 HARDCODED_LITERAL
- S3.s3_high_vol_entry_z_floor | IDs: S3-HIGH-VOL-ENTRY-Z-FLOOR | 현재값: 2.2 | 위치: core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL
- S3.s3_high_vol_entry_z_multiplier | IDs: S3-HIGH-VOL-ENTRY-Z-MULTIPLIER | 현재값: 1.2 | 위치: core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL
- S3.s3_high_vol_min_profit_multiplier | IDs: S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER | 현재값: 1.5 | 위치: core/strategy/track3_statistical_arbitrage.py:240 HARDCODED_LITERAL
- S3.s3_high_vol_profit_bypass_krw | IDs: S3-HIGH-VOL-PROFIT-BYPASS-KRW | 현재값: 10000 | 위치: core/strategy/track3_statistical_arbitrage.py:321 HARDCODED_LITERAL
- S3.s3_minimum_net_exit_krw | IDs: S3-MINIMUM-NET-EXIT-KRW | 현재값: -5000 | 위치: core/strategy/track3_statistical_arbitrage.py:320 HARDCODED_LITERAL
- S3.s3_minimum_spread_history_observations | IDs: S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS | 현재값: 10 | 위치: core/analytics/track3.py:22 HARDCODED_LITERAL
- S3.s3_normal_entry_z_floor | IDs: S3-NORMAL-ENTRY-Z-FLOOR | 현재값: 1.5 | 위치: core/strategy/track3_statistical_arbitrage.py:251 HARDCODED_LITERAL
- S3.s3_reentry_z_distance_block | IDs: S3-REENTRY-Z-DISTANCE-BLOCK | 현재값: 0.8 | 위치: core/strategy/track3_statistical_arbitrage.py:262 HARDCODED_LITERAL
- S3.s3_size_up_quantity | IDs: S3-SIZE-UP-QUANTITY | 현재값: 2 | 위치: core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL
- S3.s3_size_up_z_threshold | IDs: S3-SIZE-UP-Z-THRESHOLD | 현재값: 2.5 | 위치: core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL
- S3.s3_trailing_profit_activation_krw | IDs: S3-TRAILING-PROFIT-ACTIVATION-KRW | 현재값: 30000 | 위치: core/strategy/track3_statistical_arbitrage.py:300 HARDCODED_LITERAL
- S3.s3_trailing_ratio_1_3x_threshold | IDs: S3-TRAILING-RATIO-1-3X-THRESHOLD | 현재값: 1.3 | 위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL
- S3.s3_trailing_ratio_2x_threshold | IDs: S3-TRAILING-RATIO-2X-THRESHOLD | 현재값: 2 | 위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL
- S3.s3_trailing_retain_1_3x | IDs: S3-TRAILING-RETAIN-1-3X | 현재값: 0.88 | 위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL
- S3.s3_trailing_retain_2x | IDs: S3-TRAILING-RETAIN-2X | 현재값: 0.9 | 위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL
- S3.s3_trailing_retain_base | IDs: S3-TRAILING-RETAIN-BASE | 현재값: 0.85 | 위치: core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL
- S3.z_entry_threshold | IDs: S3-Z-ENTRY-THRESHOLD, S3-Z-ENTRY-CODE | 현재값: 2 | 위치: core/strategy/track3_statistical_arbitrage.py:61 HARDCODED
- S3.z_exit_threshold | IDs: S3-RUNTIME-Z-EXIT-THRESHOLD, S3-Z-EXIT-CODE | 현재값: 0.2 | 위치: core/strategy/track3_statistical_arbitrage.py:62 HARDCODED
- S3.z_stop_loss_threshold | IDs: S3-Z-STOP-LOSS-THRESHOLD, S3-Z-STOP-CODE | 현재값: 3.5 | 위치: core/strategy/track3_statistical_arbitrage.py:63 HARDCODED
- S4.equity_threshold | IDs: S4-EQUITY-THRESHOLD, S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994 | 현재값: 0 | 위치: core/strategy/track4_gamma_scalping.py:51 HARDCODED
- S4.s4_basecamp_high_vol_ratio | IDs: S4-BASECAMP-HIGH-VOL-RATIO | 현재값: 1.3 | 위치: core/strategy/track4_gamma_scalping.py:106 HARDCODED_LITERAL
- S4.s4_basecamp_low_vol_ratio | IDs: S4-BASECAMP-LOW-VOL-RATIO | 현재값: 0.85 | 위치: core/strategy/track4_gamma_scalping.py:103 HARDCODED_LITERAL
- S4.s4_basecamp_strike_offset | IDs: S4-BASECAMP-STRIKE-OFFSET | 현재값: 2.5 | 위치: core/strategy/track4_gamma_scalping.py:105 HARDCODED_LITERAL
- S4.s4_trailing_profit_activation_krw | IDs: S4-TRAILING-PROFIT-ACTIVATION-KRW | 현재값: 30000 | 위치: core/strategy/track4_gamma_scalping.py:165 HARDCODED_LITERAL
- S4.s4_trailing_ratio_1_3x_threshold | IDs: S4-TRAILING-RATIO-1-3X-THRESHOLD | 현재값: 1.3 | 위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL
- S4.s4_trailing_ratio_2x_threshold | IDs: S4-TRAILING-RATIO-2X-THRESHOLD | 현재값: 2 | 위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL
- S4.s4_trailing_retain_1_3x | IDs: S4-TRAILING-RETAIN-1-3X | 현재값: 0.88 | 위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL
- S4.s4_trailing_retain_2x | IDs: S4-TRAILING-RETAIN-2X | 현재값: 0.9 | 위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL
- S4.s4_trailing_retain_base | IDs: S4-TRAILING-RETAIN-BASE | 현재값: 0.85 | 위치: core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL
- S5.ENTRY_QUANTITY__code | IDs: S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995 | 현재값: 2 | 위치: core/strategy/track5_gap_divergence.py:66 HARDCODED
- S5.EXIT_PROPOSAL_QUANTITY | IDs: S5-EXIT-PROPOSAL-QUANTITY | 현재값: 1 | 위치: core/strategy/track5_gap_divergence.py:70 HARDCODED
- S5.s5_expected_move_multiplier | IDs: S5-EXPECTED-MOVE-MULTIPLIER | 현재값: 1.1 | 위치: core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL
- S5.s5_intraday_gap_window | IDs: S5-INTRADAY-GAP-WINDOW | 현재값: 30 | 위치: core/strategy/track5_gap_divergence.py:144 HARDCODED_LITERAL
- S5.s5_maximum_abs_z_score | IDs: S5-MAXIMUM-ABS-Z-SCORE | 현재값: 4 | 위치: core/strategy/track5_gap_divergence.py:151 HARDCODED_LITERAL
- S5.s5_minimum_gap_points | IDs: S5-MINIMUM-GAP-POINTS | 현재값: 1 | 위치: core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL
- S5.s5_option_close_min_open_ticks | IDs: S5-OPTION-CLOSE-MIN-OPEN-TICKS | 현재값: 1 | 위치: core/strategy/track5_gap_divergence.py:409 HARDCODED_LITERAL
- S5.s5_profit_ratio_full_scale | IDs: S5-PROFIT-RATIO-FULL-SCALE | 현재값: 1 | 위치: core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL
- S5.s5_profit_ratio_reduced_scale | IDs: S5-PROFIT-RATIO-REDUCED-SCALE | 현재값: 0.3 | 위치: core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL
- S5.s5_trailing_reversal_floor | IDs: S5-TRAILING-REVERSAL-FLOOR | 현재값: 0.1 | 위치: core/strategy/track5_gap_divergence.py:393 HARDCODED_LITERAL
- S5.s5_trailing_scale_full | IDs: S5-TRAILING-SCALE-FULL | 현재값: 0.67 | 위치: core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL
- S5.s5_trailing_scale_reduced | IDs: S5-TRAILING-SCALE-REDUCED | 현재값: 0.8 | 위치: core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL
- S5.s5_trailing_target_floor | IDs: S5-TRAILING-TARGET-FLOOR | 현재값: 0.3 | 위치: core/strategy/track5_gap_divergence.py:392 HARDCODED_LITERAL
- S5.z_threshold | IDs: S5-Z-THRESHOLD, S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998 | 현재값: 1.5 | 위치: core/strategy/track5_gap_divergence.py:75 HARDCODED
- S6.INSURANCE_QTY | IDs: S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000, S6-INSURANCE-QTY-S6-ENGINE-1018 | 현재값: 1 | 위치: core/strategy/track6_daily_tail_insurance.py:89 HARDCODED; core/strategy/engine/s6_engine.py:19 HARDCODED
- S6.fallback_on_preflight_unavailable | IDs: S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE | 현재값: True | 위치: core/strategy/track6_order_lifecycle.py:43 HARDCODED
- S6.fallback_on_submitted_order_timeout | IDs: S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT | 현재값: False | 위치: core/strategy/track6_order_lifecycle.py:44 HARDCODED
- S6.order_timeout_seconds | IDs: S6-ORDER-TIMEOUT-SECONDS | 현재값: 600 | 위치: core/strategy/track6_order_lifecycle.py:42 HARDCODED
- S6.s6_take_profit_activation_multiple | IDs: S6-TAKE-PROFIT-ACTIVATION-MULTIPLE | 현재값: 2 | 위치: core/strategy/track6_daily_tail_insurance.py:808 HARDCODED_LITERAL
- S6.s6_trailing_retain_ratio | IDs: S6-TRAILING-RETAIN-RATIO | 현재값: 0.9 | 위치: core/strategy/track6_daily_tail_insurance.py:818 HARDCODED_LITERAL
- S6.take_profit_suppression_time | IDs: S6-TAKE-PROFIT-SUPPRESSION-TIME | 현재값: '15:12:00' | 위치: core/strategy/engine/s6_rules.py:20 HARDCODED_LITERAL
- S6.timeout_split | IDs: S6-TIMEOUT-SPLIT | 현재값: None | 위치: core/strategy/track6_order_lifecycle.py:41 HARDCODED
- S7.INSURANCE_QTY | IDs: S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003 | 현재값: 1 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:64 HARDCODED
- S7.PER_LEG_STOP_MULTIPLE | IDs: S7-PER-LEG-STOP-MULTIPLE | 현재값: 0.5 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:67 HARDCODED
- S7.PER_LEG_TRAILING_ACTIVATION_MULTIPLE | IDs: S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE | 현재값: 2 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:68 HARDCODED
- S7.TRAILING_DRAWDOWN__code | IDs: S7-TRAILING-DRAWDOWN-CODE | 현재값: 0.1 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:66 HARDCODED
- S7.s7_call_followup_timeout_minutes | IDs: S7-CALL-FOLLOWUP-TIMEOUT-MINUTES | 현재값: 10 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:325 HARDCODED_LITERAL
- S7.s7_entry_cutoff_time | IDs: S7-ENTRY-CUTOFF-TIME | 현재값: '15:00:00' | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:321 HARDCODED_LITERAL
- S7.s7_entry_cutoff_time_second | IDs: S7-ENTRY-CUTOFF-TIME-SECOND | 현재값: '15:00:00' | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:351 HARDCODED_LITERAL
- S7.s7_expiry_close_time | IDs: S7-EXPIRY-CLOSE-TIME | 현재값: 1510 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:386 HARDCODED_LITERAL
- S7.s7_volatility_entry_multiplier | IDs: S7-VOLATILITY-ENTRY-MULTIPLIER | 현재값: 1.3 | 위치: core/strategy/track7_volatility_skew_weekly_insurance.py:414 HARDCODED_LITERAL
- S7.track7_order_timeout_seconds | IDs: S7-TRACK7-ORDER-TIMEOUT-SECONDS | 현재값: None | 위치: application/environment_hub/contracts.py:22 HARDCODED
- S8.MIN_BUDGET__code | IDs: S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005 | 현재값: None | 위치: core/strategy/track8_macro_regime_monthly_strangle.py:50 HARDCODED
- S8.s8_per_leg_stop_ratio | IDs: S8-PER-LEG-STOP-RATIO | 현재값: 0.5 | 위치: core/strategy/track8_macro_regime_monthly_strangle.py:205 HARDCODED_LITERAL
- S8.s8_retry_confirmation_timeout | IDs: S8-RETRY-CONFIRMATION-TIMEOUT | 현재값: 600 | 위치: core/strategy/track8_macro_regime_monthly_strangle.py:530 HARDCODED_LITERAL
- S8.s8_retry_limit | IDs: S8-RETRY-LIMIT | 현재값: 3 | 위치: core/strategy/track8_macro_regime_monthly_strangle.py:528 HARDCODED_LITERAL
- S8.s8_trailing_activation_multiple | IDs: S8-TRAILING-ACTIVATION-MULTIPLE | 현재값: 2 | 위치: core/strategy/track8_macro_regime_monthly_strangle.py:207 HARDCODED_LITERAL
- S9.ENTRY_EVALUATION_TIME | IDs: S9-ENTRY-EVALUATION-TIME | 현재값: '15:00:00' | 위치: core/strategy/track9_independent_policy.py:93 HARDCODED
- S9.OPENING_MOVE_THRESHOLD | IDs: S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014 | 현재값: 0.01 | 위치: core/strategy/track9_independent_policy.py:94 HARDCODED

## 안전 범위

- S4/S9 활성화 플래그, live/REAL_VTS/API/주문 안전 스위치는 설정화 대상에서 제외했습니다.
- config/risk/의 운영 위험·자본 값은 sync 허용 대상이 아닙니다.
- 모든 차단 항목의 기존 코드값·운영 설정은 수정하지 않았습니다.

## A19 P4 재평가 — 2026-12-08

A18의 114개 항목을 실제 `standard_registry` 생성 경로, constructor 인자, manifest baseline 및 `USER_PARAMETERS.yaml` 매핑과 다시 대조했다.

| 판정 | 수량 | 처리 |
|---|---:|---|
| 안전 주입 가능 | 8 | 신규 schema 연결 7개 + 기존 S7 canonical lowercase mapping 1개 재사용 |
| 구조 변경 필요 | 83 | 메서드 내부 literal, 중복 엔진 상수, runtime context 등 별도 wiring/refactor 필요 |
| 동작 변경 필요(보류) | 23 | null/MEASURE_LATER, 운영 위험값, retired compatibility, 주문 lifecycle 의미, 미승인 S9 정책 등 |
| **합계** | **114** | |

### 안전 주입 8개

- S3: `max_holding_ticks=300`, `min_required_profit=15000`, `z_entry_threshold=2`, `z_exit_threshold=0.2`, `z_stop_loss_threshold=3.5`
- S4: `equity_threshold=0` (격리 합성 전용)
- S5: `z_threshold=1.5` (D2-D8 synthetic-only, runtime activation 아님)
- S7: `insurance_qty=1`

위 8개는 기존 manifest 값과 USER_PARAMETERS 기준값이 일치하며 registry 인스턴스 값도 일치함을 확인했다. S3 5개, S4 1개, S5 1개는 schema에 신규 mapping을 연결했고, S7 `insurance_qty`는 기존 canonical lowercase mapping을 재사용했다. S7의 legacy uppercase `INSURANCE_QTY` 별칭은 중복 편집 방지를 위해 계속 읽기 전용이다. USER_PARAMETERS 값은 바꾸지 않았고 S3 `max_holding_ticks` 연결 주석만 보강했다. manifest 값 변경 없음.

### 보류 및 구조 변경 판단

- S6 `INSURANCE_QTY`는 Track6 strategy 외에 `core/strategy/engine/s6_engine.py`에도 별도 기본값이 있어 한쪽만 연결하면 불일치한다. 계속 구조 변경 필요/OPEN.
- S1 `max_hedge_allowed`는 legacy constructor compatibility 인자로 실제 hedge 동작에 연결되지 않아 안전한 사용자 조정값으로 노출하지 않는다.
- S2 code fallback `STOP_LOSS_RATIO=None`, S5 retired `ENTRY_QUANTITY`, S7 direct default 0.10 vs manifest 0.20, S8 retired `MIN_BUDGET`는 기존 fail-closed/compatibility 의미를 보존한다.
- GLOBAL 운영 `max_order_qty` 및 margin limit, capital/risk null 값은 이 작업에서 설정화·수정하지 않는다.
- S6 fallback/timeout, S7 order timeout, S9 entry time/opening threshold는 주문 lifecycle 또는 미승인 정책에 영향을 주므로 보류한다.

### 검증 및 현재 수량

- schema counters: complete **25** (기존 17 + A19에서 확인한 안전 경로 8), blocked **106** (기존 114 - 8), total hardcoded groups **131**. 신규 schema mapping은 7개이며 S7 lowercase mapping 1개는 기존 경로 재사용.
- `py scripts/validate_user_parameters.py`: PASS.
- `py scripts/sync_user_parameters.py --dry-run`: diff **0**, target values **70**, 파일 변경 없음.
- 전략 회귀 baseline: **46 passed / 0 failed**.
- 연결 후 회귀: **70 passed / 0 failed** (설정·registry 및 S3/S4/S5/S6/S7 관련 테스트 포함).
- 전략 source 및 manifest parameter values 변경 없음. S4/S5/S7 activation/runtime flags 변경 없음.
- 83 structure-change 항목과 23 hold 항목은 별도 승인 없이 값/동작을 변경하지 않는다.
