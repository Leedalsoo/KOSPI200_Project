# 파라미터 변경 절차 — 2026-12-07

1. 변경 요청을 받으면 `docs/PARAMETER_REGISTER_20261207.md`에서 ID, 분류, 출처, 위치, 영향 전략과 사용자 결정 필요 여부를 확인한다.
2. A/B 항목은 사용자 결정이 확인된 경우에만 변경한다. `config/parameter_register.v1.yaml`을 먼저 갱신하고, 허용된 검증 설정·코드 상수 노출부를 함께 반영한다. A16 하드 스톱이 유지되는 동안 manifest 및 Raw/Canonical/Master는 수정하지 않는다. manifest 변경이 필요한 경우 별도 사용자 지시로 보호 경계가 해제되기 전까지 OPEN_MISMATCH로 보존한다. C 항목은 임의 결정하지 않고 측정 근거를 확보한다.
3. 변경 전 RED 재현 테스트를 추가한다. 설정·레지스터·코드의 모든 동일 의미 위치를 함께 갱신하고, 불일치 테스트가 통과하도록 한다.
4. 영향받는 전략의 고정 매트릭스 T1~T8만 우선 재실행하고 결과를 기록한 뒤 전체 `py -m pytest -q`를 실행한다. `py -m compileall -q core application verification` 및 `git diff --check`도 실행한다.
5. `docs/PARAMETER_CHANGE_LOG.md`에 `날짜 | ID | 이전값 → 새값 | 사유 | 결정자(USER/CHATGPT) | 재검증 결과` 형식으로 한 줄 추가한다. 이력은 append-only이며 기존 줄을 수정·삭제하지 않는다.
6. 값이 바뀐 전략의 기존 `VALIDATION_ONLY_PASS`는 재검증 전까지 이전 값 기준으로 표시한다.
7. 코드 하드코딩 값은 설정 파일 이동 후보로만 기록한다. 실제 이동은 해당 값을 바꾸겠다는 별도 사용자 요청이 있을 때만 수행한다.
8. 문서 수정 시 관련 `.sha256`을 갱신하고, README/AGENTS/CURRENT_STATUS의 현재 기준 링크·상태를 동기화한다. Git은 `Project200`에서 non-force fast-forward push만 허용한다.

## 안전 경계

계좌 자본·위험 값은 사용자 결정 전까지 `null`/fail-closed, 신규 pair 0을 유지한다. `.env`, 토큰, 계좌, KIS/KRX API, REAL_VTS, Live, 주문, 스케줄러, Raw/Canonical/Master/manifest 원본 데이터는 별도 승인 없이 접근·변경하지 않는다. S4는 isolated synthetic validation에만 한정하고 S9는 기본 runtime 비활성 상태를 유지한다.

## 코드 하드코딩 설정 파일 이동 후보 (목록만; 이동 금지)

중요도 A → B 순. 실제 이동은 해당 값을 바꾸겠다는 별도 사용자 요청 후 수행한다.

- [A] `GLOBAL-DAILY-LOSS-LIMIT-RATIO` — `None`; `environments/high_speed/validation_only_dynamic_risk_engine.py:151 HARDCODED`
- [A] `GLOBAL-MAX-CONCURRENT-RISK-RATIO` — `None`; `environments/high_speed/validation_only_dynamic_risk_engine.py:153 HARDCODED`
- [A] `GLOBAL-MAX-DAILY-LOSS` — `0.0`; `environments/live/contracts.py:14 HARDCODED`
- [A] `GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966` — `Decimal('0.85')`; `core/risk/risk_config.py:23 HARDCODED`
- [A] `GLOBAL-MAX-ORDER-QTY` — `50`; `core/risk/risk_config.py:21 HARDCODED`
- [A] `GLOBAL-MAX-ORDER-QUANTITY` — `0`; `environments/live/contracts.py:13 HARDCODED`
- [A] `GLOBAL-MAX-POSITION-QUANTITY` — `0`; `environments/live/contracts.py:15 HARDCODED`
- [A] `GLOBAL-PER-TRADE-RISK-RATIO` — `None`; `environments/high_speed/validation_only_dynamic_risk_engine.py:150 HARDCODED`
- [A] `GLOBAL-WEEKLY-LOSS-LIMIT-RATIO` — `None`; `environments/high_speed/validation_only_dynamic_risk_engine.py:152 HARDCODED`
- [A] `S1-MAX-HEDGE-ALLOWED` — `20`; `core/strategy/track1_tail_defense.py:56 HARDCODED`
- [A] `S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978` — `1`; `core/strategy/track2_asymmetric_trap.py:24 HARDCODED`
- [A] `S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980` — `None`; `core/strategy/track2_asymmetric_trap.py:27 HARDCODED`
- [A] `S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969` — `None`; `core/risk/track2_u18_exit_policy.py:15 HARDCODED`
- [A] `S3-CAPITAL-GATE-MIN` — `None`; `core/strategy/track3_statistical_arbitrage.py:59 HARDCODED`
- [A] `S3-RISK-LIMITS-AVAILABLE` — `False`; `core/strategy/track3_statistical_arbitrage.py:60 HARDCODED`
- [A] `S3-SIZE-UP-QUANTITY` — `2`; `core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL`
- [A] `S3-Z-STOP-CODE` — `3.5`; `core/strategy/track3_statistical_arbitrage.py:63 HARDCODED`
- [A] `S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995` — `2`; `core/strategy/track5_gap_divergence.py:66 HARDCODED`
- [A] `S5-EXIT-PROPOSAL-QUANTITY` — `1`; `core/strategy/track5_gap_divergence.py:70 HARDCODED`
- [A] `S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996` — `5`; `core/strategy/track5_gap_divergence.py:67 HARDCODED`
- [A] `S6-INSURANCE-QTY-S6-ENGINE-1018` — `1`; `core/strategy/engine/s6_engine.py:19 HARDCODED`
- [A] `S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000` — `1`; `core/strategy/track6_daily_tail_insurance.py:89 HARDCODED`
- [A] `S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003` — `1`; `core/strategy/track7_volatility_skew_weekly_insurance.py:64 HARDCODED`
- [A] `S8-HIGH-VOL-PUT-QTY-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1006` — `2`; `core/strategy/track8_macro_regime_monthly_strangle.py:53 HARDCODED`
- [A] `S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009` — `Decimal('0.85')`; `core/strategy/track8_macro_regime_monthly_strangle.py:56 HARDCODED`
- [A] `S8-MACRO-HEDGE-SCALE-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1010` — `Decimal('1.5')`; `core/strategy/track8_macro_regime_monthly_strangle.py:58 HARDCODED`
- [A] `S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005` — `None`; `core/strategy/track8_macro_regime_monthly_strangle.py:50 HARDCODED`
- [A] `S8-NORMAL-PUT-QTY-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1007` — `1.5`; `core/strategy/track8_macro_regime_monthly_strangle.py:54 HARDCODED`
- [A] `S9-PAIR-QUANTITY-TRACK9-EVENT-OVERNIGHT-INSURANCE-1011` — `1`; `core/strategy/track9_event_overnight_insurance.py:58 HARDCODED`
- [B] `GLOBAL-MARKET-BASELINE-WINDOW` — `240`; `core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE` — `0.08`; `core/sensor/market_condition_sensor.py:54 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-CRASH-MOVE` — `0.02`; `core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-CRASH-VOL-RATIO` — `2.5`; `core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-FLASH-MOVE-RATIO` — `0.005`; `core/sensor/market_condition_sensor.py:89 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-HIGH-VOL-RATIO` — `1.4`; `core/sensor/market_condition_sensor.py:58 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-MINIMUM-RETURN-WINDOW` — `10`; `core/sensor/market_condition_sensor.py:34 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-RETURN-WINDOW` — `60`; `core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-STRESS-DD-SCALE` — `0.10`; `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-STRESS-DD-WEIGHT` — `0.25`; `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-STRESS-FLASH-WEIGHT` — `0.10`; `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-STRESS-VOL-SCALE` — `2.0`; `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- [B] `GLOBAL-MARKET-STRESS-VOL-WEIGHT` — `0.65`; `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- [B] `GLOBAL-SESSION-CLOSE` — `time(15, 30)`; `core/market/session_policy.py:14 HARDCODED`
- [B] `GLOBAL-SESSION-ENTRY-WINDOW-END` — `time(9, 30)`; `core/market/session_policy.py:10 HARDCODED`
- [B] `GLOBAL-SESSION-LIMIT-CUTOFF` — `time(15, 0)`; `core/market/session_policy.py:11 HARDCODED`
- [B] `GLOBAL-SESSION-MARKET-CUTOFF` — `time(15, 15)`; `core/market/session_policy.py:12 HARDCODED`
- [B] `GLOBAL-SESSION-OPEN` — `time(9, 0)`; `core/market/session_policy.py:8 HARDCODED`
- [B] `GLOBAL-SESSION-PENDING-CANCEL-END` — `time(15, 20)`; `core/market/session_policy.py:13 HARDCODED`
- [B] `GLOBAL-SESSION-STABILIZATION-END` — `time(9, 5)`; `core/market/session_policy.py:9 HARDCODED`
- [B] `GLOBAL-VOL-SPIKE-THRESHOLD-MULTIPLIER` — `Decimal('1.30')`; `core/risk/risk_config.py:25 HARDCODED`
- [B] `S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976` — `10`; `core/strategy/track1_tail_defense.py:45 HARDCODED`
- [B] `S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975` — `Decimal('7.5')`; `core/strategy/track1_tail_defense.py:44 HARDCODED`
- [B] `S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974` — `Decimal('2.5')`; `core/strategy/track1_tail_defense.py:43 HARDCODED`
- [B] `S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989` — `Decimal('0.3')`; `core/strategy/track2_asymmetric_trap.py:41 HARDCODED`
- [B] `S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981` — `0.85`; `core/strategy/track2_asymmetric_trap.py:28 HARDCODED`
- [B] `S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979` — `2`; `core/strategy/track2_asymmetric_trap.py:25 HARDCODED`
- [B] `S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985` — `Decimal('2.5')`; `core/strategy/track2_asymmetric_trap.py:32 HARDCODED`
- [B] `S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984` — `Decimal('7.5')`; `core/strategy/track2_asymmetric_trap.py:31 HARDCODED`
- [B] `S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988` — `Decimal('0.5')`; `core/strategy/track2_asymmetric_trap.py:40 HARDCODED`
- [B] `S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990` — `Decimal('1.0')`; `core/strategy/track2_asymmetric_trap.py:42 HARDCODED`
- [B] `S2-RETRY-INTERVAL-SECONDS` — `None`; `core/strategy/track2_u16_repair_lifecycle.py:41 HARDCODED`
- [B] `S2-TRAILING-ACTIVATION-RATIO-TRACK2-ASYMMETRIC-TRAP-986` — `None`; `core/strategy/track2_asymmetric_trap.py:33 HARDCODED`
- [B] `S2-TRAILING-ACTIVATION-RATIO-TRACK2-U18-EXIT-POLICY-970` — `None`; `core/risk/track2_u18_exit_policy.py:16 HARDCODED`
- [B] `S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987` — `None`; `core/strategy/track2_asymmetric_trap.py:34 HARDCODED`
- [B] `S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971` — `None`; `core/risk/track2_u18_exit_policy.py:17 HARDCODED`
- [B] `S2-U16-ADDITIONAL-RETRY-LIMIT` — `3`; `core/strategy/track2_u16_repair_lifecycle.py:116 HARDCODED_LITERAL`
- [B] `S2-U16-REPAIR-DEADLINE` — `120`; `core/strategy/track2_u16_repair_lifecycle.py:161 HARDCODED_LITERAL`
- [B] `S2-VOLUME-ZSCORE-MAX` — `3.0`; `core/strategy/track2_asymmetric_trap.py:326 HARDCODED_LITERAL`
- [B] `S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983` — `Decimal('5.0')`; `core/strategy/track2_asymmetric_trap.py:30 HARDCODED`
- [B] `S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982` — `Decimal('10.0')`; `core/strategy/track2_asymmetric_trap.py:29 HARDCODED`
- [B] `S3-COOLDOWN-NORMAL-EXIT` — `20`; `core/strategy/track3_statistical_arbitrage.py:296 HARDCODED_LITERAL`
- [B] `S3-COOLDOWN-STOP-EXIT` — `40`; `core/strategy/track3_statistical_arbitrage.py:310 HARDCODED_LITERAL`
- [B] `S3-EXTREME-MOVE-BLOCK-SENTINEL` — `999.0`; `core/strategy/track3_statistical_arbitrage.py:243 HARDCODED_LITERAL`
- [B] `S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER` — `3.0`; `core/strategy/track3_statistical_arbitrage.py:244 HARDCODED_LITERAL`
- [B] `S3-GAP-ENTRY-Z-FLOOR` — `2.0`; `core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL`
- [B] `S3-GAP-ENTRY-Z-MULTIPLIER` — `1.1`; `core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL`
- [B] `S3-GAP-MIN-PROFIT-MULTIPLIER` — `1.3`; `core/strategy/track3_statistical_arbitrage.py:248 HARDCODED_LITERAL`
- [B] `S3-GAP-PROFIT-BYPASS-KRW` — `5000.0`; `core/strategy/track3_statistical_arbitrage.py:323 HARDCODED_LITERAL`
- [B] `S3-GROSS-PROFIT-CAPTURE-RATIO` — `0.8`; `core/strategy/track3_statistical_arbitrage.py:268 HARDCODED_LITERAL`
- [B] `S3-HIGH-VOL-ENTRY-Z-FLOOR` — `2.2`; `core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL`
- [B] `S3-HIGH-VOL-ENTRY-Z-MULTIPLIER` — `1.2`; `core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL`
- [B] `S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER` — `1.5`; `core/strategy/track3_statistical_arbitrage.py:240 HARDCODED_LITERAL`
- [B] `S3-HIGH-VOL-PROFIT-BYPASS-KRW` — `10000.0`; `core/strategy/track3_statistical_arbitrage.py:321 HARDCODED_LITERAL`
- [B] `S3-MAX-HOLDING-TICKS-CODE` — `300`; `core/strategy/track3_statistical_arbitrage.py:64 HARDCODED`
- [B] `S3-MIN-REQUIRED-PROFIT-CODE` — `15000.0`; `core/strategy/track3_statistical_arbitrage.py:65 HARDCODED`
- [B] `S3-MINIMUM-NET-EXIT-KRW` — `-5000.0`; `core/strategy/track3_statistical_arbitrage.py:320 HARDCODED_LITERAL`
- [B] `S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS` — `10`; `core/analytics/track3.py:22 HARDCODED_LITERAL`
- [B] `S3-NORMAL-ENTRY-Z-FLOOR` — `1.5`; `core/strategy/track3_statistical_arbitrage.py:251 HARDCODED_LITERAL`
- [B] `S3-REENTRY-Z-DISTANCE-BLOCK` — `0.8`; `core/strategy/track3_statistical_arbitrage.py:262 HARDCODED_LITERAL`
- [B] `S3-RUNTIME-ENABLED` — `False`; `core/strategy/track3_statistical_arbitrage.py:58 HARDCODED`
- [B] `S3-SIZE-UP-Z-THRESHOLD` — `2.5`; `core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL`
- [B] `S3-TRAILING-PROFIT-ACTIVATION-KRW` — `30000.0`; `core/strategy/track3_statistical_arbitrage.py:300 HARDCODED_LITERAL`
- [B] `S3-TRAILING-RATIO-1-3X-THRESHOLD` — `1.3`; `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- [B] `S3-TRAILING-RATIO-2X-THRESHOLD` — `2.0`; `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- [B] `S3-TRAILING-RETAIN-1-3X` — `0.88`; `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- [B] `S3-TRAILING-RETAIN-2X` — `0.90`; `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- [B] `S3-TRAILING-RETAIN-BASE` — `0.85`; `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- [B] `S3-Z-ENTRY-CODE` — `2.0`; `core/strategy/track3_statistical_arbitrage.py:61 HARDCODED`
- [B] `S3-Z-EXIT-CODE` — `0.2`; `core/strategy/track3_statistical_arbitrage.py:62 HARDCODED`
- [B] `S4-BASECAMP-HIGH-VOL-RATIO` — `1.30`; `core/strategy/track4_gamma_scalping.py:106 HARDCODED_LITERAL`
- [B] `S4-BASECAMP-LOW-VOL-RATIO` — `0.85`; `core/strategy/track4_gamma_scalping.py:103 HARDCODED_LITERAL`
- [B] `S4-BASECAMP-STRIKE-OFFSET` — `2.5`; `core/strategy/track4_gamma_scalping.py:105 HARDCODED_LITERAL`
- [B] `S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994` — `Decimal('0')`; `core/strategy/track4_gamma_scalping.py:51 HARDCODED`
- [B] `S4-TRAILING-PROFIT-ACTIVATION-KRW` — `30000`; `core/strategy/track4_gamma_scalping.py:165 HARDCODED_LITERAL`
- [B] `S4-TRAILING-RATIO-1-3X-THRESHOLD` — `1.3`; `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- [B] `S4-TRAILING-RATIO-2X-THRESHOLD` — `2.0`; `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- [B] `S4-TRAILING-RETAIN-1-3X` — `0.88`; `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- [B] `S4-TRAILING-RETAIN-2X` — `0.90`; `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- [B] `S4-TRAILING-RETAIN-BASE` — `0.85`; `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- [B] `S5-CURRENT-EXECUTION-POLICY-APPROVED` — `False`; `core/strategy/track5_gap_divergence.py:64 HARDCODED`
- [B] `S5-EXPECTED-MOVE-MULTIPLIER` — `1.1`; `core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL`
- [B] `S5-INTRADAY-GAP-WINDOW` — `30`; `core/strategy/track5_gap_divergence.py:144 HARDCODED_LITERAL`
- [B] `S5-MAXIMUM-ABS-Z-SCORE` — `4.0`; `core/strategy/track5_gap_divergence.py:151 HARDCODED_LITERAL`
- [B] `S5-MINIMUM-GAP-POINTS` — `1.0`; `core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL`
- [B] `S5-OPTION-CLOSE-MIN-OPEN-TICKS` — `1`; `core/strategy/track5_gap_divergence.py:409 HARDCODED_LITERAL`
- [B] `S5-PROFIT-RATIO-FULL-SCALE` — `1.0`; `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- [B] `S5-PROFIT-RATIO-REDUCED-SCALE` — `0.3`; `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- [B] `S5-TRAILING-REVERSAL-FLOOR` — `0.1`; `core/strategy/track5_gap_divergence.py:393 HARDCODED_LITERAL`
- [B] `S5-TRAILING-SCALE-FULL` — `0.67`; `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- [B] `S5-TRAILING-SCALE-REDUCED` — `0.80`; `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- [B] `S5-TRAILING-TARGET-FLOOR` — `0.3`; `core/strategy/track5_gap_divergence.py:392 HARDCODED_LITERAL`
- [B] `S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998` — `Decimal('1.5')`; `core/strategy/track5_gap_divergence.py:75 HARDCODED`
- [B] `S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE` — `True`; `core/strategy/track6_order_lifecycle.py:43 HARDCODED`
- [B] `S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT` — `False`; `core/strategy/track6_order_lifecycle.py:44 HARDCODED`
- [B] `S6-ORDER-TIMEOUT-SECONDS` — `600`; `core/strategy/track6_order_lifecycle.py:42 HARDCODED`
- [B] `S6-TAKE-PROFIT-ACTIVATION-MULTIPLE` — `Decimal('2.0')`; `core/strategy/track6_daily_tail_insurance.py:808 HARDCODED_LITERAL`
- [B] `S6-TAKE-PROFIT-SUPPRESSION-TIME` — `15:12:00`; `core/strategy/engine/s6_rules.py:20 HARDCODED_LITERAL`
- [B] `S6-TIMEOUT-SPLIT` — `None`; `core/strategy/track6_order_lifecycle.py:41 HARDCODED`
- [B] `S6-TRAILING-RETAIN-RATIO` — `Decimal('0.90')`; `core/strategy/track6_daily_tail_insurance.py:818 HARDCODED_LITERAL`
- [B] `S6-VOL-TRIGGER-MULTIPLIER-TRACK6-DAILY-TAIL-INSURANCE-999` — `Decimal('1.3')`; `core/strategy/track6_daily_tail_insurance.py:88 HARDCODED`
- [B] `S7-CALL-FOLLOWUP-TIMEOUT-MINUTES` — `10`; `core/strategy/track7_volatility_skew_weekly_insurance.py:325 HARDCODED_LITERAL`
- [B] `S7-ENTRY-CUTOFF-TIME` — `15:00:00`; `core/strategy/track7_volatility_skew_weekly_insurance.py:321 HARDCODED_LITERAL`
- [B] `S7-ENTRY-CUTOFF-TIME-SECOND` — `15:00:00`; `core/strategy/track7_volatility_skew_weekly_insurance.py:351 HARDCODED_LITERAL`
- [B] `S7-EXPIRY-CLOSE-TIME` — `1510`; `core/strategy/track7_volatility_skew_weekly_insurance.py:386 HARDCODED_LITERAL`
- [B] `S7-PER-LEG-STOP-MULTIPLE` — `Decimal('0.50')`; `core/strategy/track7_volatility_skew_weekly_insurance.py:67 HARDCODED`
- [B] `S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE` — `Decimal('2.0')`; `core/strategy/track7_volatility_skew_weekly_insurance.py:68 HARDCODED`
- [B] `S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019` — `Decimal('12.5')`; `application/composition/track7_option_contract_source.py:29 HARDCODED`
- [B] `S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004` — `Decimal('12.5')`; `core/strategy/track7_volatility_skew_weekly_insurance.py:65 HARDCODED`
- [B] `S7-TRACK7-ORDER-TIMEOUT-SECONDS` — `None`; `application/environment_hub/contracts.py:22 HARDCODED`
- [B] `S7-TRAILING-DRAWDOWN-CODE` — `Decimal('0.10')`; `core/strategy/track7_volatility_skew_weekly_insurance.py:66 HARDCODED`
- [B] `S7-VOLATILITY-ENTRY-MULTIPLIER` — `Decimal('1.3')`; `core/strategy/track7_volatility_skew_weekly_insurance.py:414 HARDCODED_LITERAL`
- [B] `S8-PER-LEG-STOP-RATIO` — `Decimal('0.50')`; `core/strategy/track8_macro_regime_monthly_strangle.py:205 HARDCODED_LITERAL`
- [B] `S8-RETRY-CONFIRMATION-TIMEOUT` — `600`; `core/strategy/track8_macro_regime_monthly_strangle.py:530 HARDCODED_LITERAL`
- [B] `S8-RETRY-LIMIT` — `3`; `core/strategy/track8_macro_regime_monthly_strangle.py:528 HARDCODED_LITERAL`
- [B] `S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008` — `Decimal('0.85')`; `core/strategy/track8_macro_regime_monthly_strangle.py:55 HARDCODED`
- [B] `S8-TRAILING-ACTIVATION-MULTIPLE` — `Decimal('2.0')`; `core/strategy/track8_macro_regime_monthly_strangle.py:207 HARDCODED_LITERAL`
- [B] `S9-D4-DECISION-TIME-TRACK9-S1-PUT-INSURANCE-POLICY-1017` — `time(11, 0, 0)`; `core/strategy/track9_s1_put_insurance_policy.py:24 HARDCODED`
- [B] `S9-ENTRY-EVALUATION-TIME` — `time(15, 0)`; `core/strategy/track9_independent_policy.py:93 HARDCODED`
- [B] `S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014` — `Decimal('0.01')`; `core/strategy/track9_independent_policy.py:94 HARDCODED`
- [B] `S9-OPENING-SHOCK-THRESHOLD-TRACK9-EVENT-OVERNIGHT-INSURANCE-1012` — `Decimal('0.01')`; `core/strategy/track9_event_overnight_insurance.py:58 HARDCODED`
- [B] `S9-REBUY-MAX-RATIO` — `Decimal('1.30')`; `core/strategy/track9_s1_put_insurance_policy.py:22 HARDCODED`
- [B] `S9-STOP-RATIO` — `Decimal('0.50')`; `core/strategy/track9_s1_put_insurance_policy.py:19 HARDCODED`

## A19 Control Tower 설정 UI 절차 — 2026-12-08

1. Control Tower의 USER PARAMETERS 화면은 config/USER_PARAMETERS.yaml 단일 원본을 읽는다. 220 A/B 항목을 표시하고 C 164 항목은 read-only다.
2. 편집은 A/B 중 검증된 mapped/local-only 항목만 가능하다. 안전 스위치, 전략 활성화, 인증, scheduler, 주문, 운영 자본·위험값은 UI에서 변경할 수 없다.
3. 값 변경 시 즉시 validate → 영향 보고 → sync dry-run preview를 확인한다. UI의 사용자 확인은 USER_PARAMETERS.yaml 한 파일 기록에만 적용된다.
4. UI는 sync apply, manifest write, git commit/push를 수행하지 않는다. 저장 이후 A16/A18 표준 절차에 따라 ChatGPT가 별도 검증·동기화를 수행한다.
5. 계좌자본 null이면 신규 진입 0건이며, 상단 SYNTHETIC / NOT_READY_FOR_LIVE 표시를 유지한다.
