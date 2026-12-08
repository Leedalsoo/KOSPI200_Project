# 사용자 결정 레지스터 — 2026-12-07

- 총 항목: **1147** | A 위험·자금: **298** | B 전략 의도: **649** | C 측정 대상: **200**
- 위치 중복 후보 그룹: **163** | 중복 값 충돌: **1** | 알려진 OPEN_MISMATCH: **2**
- 값은 현재 설정/코드에 기록된 값이며 적정성 승인이나 실거래 허가가 아니다. 사용자 입력 칸은 비워 둔다.

## 사용자가 직접 정할 값 (A/B, 결정 필요 Y)

- **S1-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S1-SHORT-STEP-POINTS** — SHORT_STEP_POINTS 설정값: 현재 `2.5` 포인트; 사용자 입력: ______
- **S1-SHORT-OFFSET-POINTS** — SHORT_OFFSET_POINTS 설정값: 현재 `7.5` 포인트; 사용자 입력: ______
- **S1-MAX-OPEN-SHORT-CONTRACTS** — MAX_OPEN_SHORT_CONTRACTS 설정값: 현재 `10` 값; 사용자 입력: ______
- **S1-SHORT-QUANTITY-PER-CROSSING** — SHORT_QUANTITY_PER_CROSSING 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S1-DTE-CUTOFF** — DTE_CUTOFF 설정값: 현재 `4.0` 거래일; 사용자 입력: ______
- **S2-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S2-ENTRY-QUANTITY** — ENTRY_QUANTITY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S2-MAX-DAILY-ENTRIES** — MAX_DAILY_ENTRIES 설정값: 현재 `2` 값; 사용자 입력: ______
- **S2-COOLDOWN** — COOLDOWN 설정값: 현재 `PT15M` 값; 사용자 입력: ______
- **S2-STOP-LOSS-RATIO** — STOP_LOSS_RATIO 설정값: 현재 `-0.30` 비율; 사용자 입력: ______
- **S2-LOW-VOL-THRESHOLD-RATIO** — LOW_VOL_THRESHOLD_RATIO 설정값: 현재 `0.85` 비율; 사용자 입력: ______
- **S2-WIDE-SHORT-OFFSET** — WIDE_SHORT_OFFSET 설정값: 현재 `10.0` 값; 사용자 입력: ______
- **S2-WIDE-LONG-OFFSET** — WIDE_LONG_OFFSET 설정값: 현재 `5.0` 값; 사용자 입력: ______
- **S2-NARROW-SHORT-OFFSET** — NARROW_SHORT_OFFSET 설정값: 현재 `7.5` 값; 사용자 입력: ______
- **S2-NARROW-LONG-OFFSET** — NARROW_LONG_OFFSET 설정값: 현재 `2.5` 값; 사용자 입력: ______
- **S2-TRAILING-TIER-MID** — TRAILING_TIER_MID 설정값: 현재 `0.50` 값; 사용자 입력: ______
- **S2-TRAILING-TIER-HIGH** — TRAILING_TIER_HIGH 설정값: 현재 `1.0` 값; 사용자 입력: ______
- **S2-TRAILING-RETAIN-LOW-PNL** — TRAILING_RETAIN_LOW_PNL 설정값: 현재 `0.85` 값; 사용자 입력: ______
- **S2-TRAILING-RETAIN-MID-PNL** — TRAILING_RETAIN_MID_PNL 설정값: 현재 `0.88` 값; 사용자 입력: ______
- **S2-TRAILING-RETAIN-HIGH-PNL** — TRAILING_RETAIN_HIGH_PNL 설정값: 현재 `0.90` 값; 사용자 입력: ______
- **S2-OBI-NEUTRAL-THRESHOLD** — OBI_NEUTRAL_THRESHOLD 설정값: 현재 `0.5` 값; 사용자 입력: ______
- **S2-BASIS-MIN-THRESHOLD** — BASIS_MIN_THRESHOLD 설정값: 현재 `0.3` 값; 사용자 입력: ______
- **S2-POC-DISTANCE-THRESHOLD** — POC_DISTANCE_THRESHOLD 설정값: 현재 `1.0` 값; 사용자 입력: ______
- **S3-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S3-Z-ENTRY-THRESHOLD** — 진입 Z 기준: 현재 `2` 값; 사용자 입력: ______
- **S3-RUNTIME-Z-EXIT-THRESHOLD** — 평균 회귀 청산 Z 기준: 현재 `0.2` 값; 사용자 입력: ______
- **S3-Z-STOP-LOSS-THRESHOLD** — 손절 Z 기준: 현재 `3.5` 값; 사용자 입력: ______
- **S3-MIN-REQUIRED-PROFIT** — min_required_profit 설정값: 현재 `15000` 값; 사용자 입력: ______
- **S3-BASE-ROUND-TRIP-COST** — base_round_trip_cost 설정값: 현재 `10000` 값; 사용자 입력: ______
- **S4-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S4-EQUITY-THRESHOLD** — equity_threshold 설정값: 현재 `0` 값; 사용자 입력: ______
- **S5-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S5-Z-THRESHOLD** — z_threshold 설정값: 현재 `1.5` 값; 사용자 입력: ______
- **S5-ENTRY-QUANTITY** — ENTRY_QUANTITY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S5-MINI-FUTURES-QUANTITY** — MINI_FUTURES_QUANTITY 설정값: 현재 `5` 계약; 사용자 입력: ______
- **S5-MAX-OPEN-EVALUATIONS** — MAX_OPEN_EVALUATIONS 설정값: 현재 `30` 값; 사용자 입력: ______
- **S6-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S6-INSURANCE-QTY** — 보험 계약 수: 현재 `1` 계약; 사용자 입력: ______
- **S7-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S7-INSURANCE-QTY** — 보험 계약 수: 현재 `1` 계약; 사용자 입력: ______
- **S7-STRIKE-OFFSET** — STRIKE_OFFSET 설정값: 현재 `12.5` 값; 사용자 입력: ______
- **S7-TRAILING-DRAWDOWN** — TRAILING_DRAWDOWN 설정값: 현재 `0.20` 값; 사용자 입력: ______
- **S8-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S8-PROFIT-TARGET** — profit_target 설정값: 현재 `300000` 값; 사용자 입력: ______
- **S8-DTE-ENTRY** — DTE_ENTRY 설정값: 현재 `15` 거래일; 사용자 입력: ______
- **S8-MIN-BUDGET** — MIN_BUDGET 설정값: 현재 `200000` KRW; 사용자 입력: ______
- **S8-BASE-CALL-QTY** — BASE_CALL_QTY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S8-TAKE-PROFIT-RETAIN-RATIO** — TAKE_PROFIT_RETAIN_RATIO 설정값: 현재 `0.85` 비율; 사용자 입력: ______
- **S8-MACRO-HEDGE-MARGIN-LIMIT** — MACRO_HEDGE_MARGIN_LIMIT 설정값: 현재 `0.85` 값; 사용자 입력: ______
- **S8-EXPIRY-HOLD-DTE-CUTOFF** — EXPIRY_HOLD_DTE_CUTOFF 설정값: 현재 `4` 거래일; 사용자 입력: ______
- **S9-ENABLED** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S9-ENTRY-TIME** — 진입을 평가하는 시각: 현재 `15:10` KST; 사용자 입력: ______
- **GLOBAL-CONFIGURED-CAPITAL-KRW** — configured_capital_krw 설정값: 현재 `50000000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `2500000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-TOTAL-LOSS-KRW** — 최대 손실 한도: 현재 `2500000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-MARGIN-UTILIZATION-RATIO** — 증거금 사용 한도: 현재 `0.50` 비율; 사용자 입력: ______
- **GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW** — max_concurrent_risk_budget_krw 설정값: 현재 `2500000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69** — 최대 옵션 매수금액: 현재 `500000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-LOSS-KRW** — 최대 손실: 현재 `500000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `2` 값; 사용자 입력: ______
- **S1-ENABLED-OPTION-HEDGE-RISK-V1-72** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S1-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `500000` KRW; 사용자 입력: ______
- **S1-MAX-LOSS-KRW** — 최대 손실: 현재 `500000` KRW; 사용자 입력: ______
- **S1-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `2` 값; 사용자 입력: ______
- **S2-ENABLED-OPTION-HEDGE-RISK-V1-76** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S2-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `500000` KRW; 사용자 입력: ______
- **S2-MAX-LOSS-KRW** — 최대 손실: 현재 `500000` KRW; 사용자 입력: ______
- **S2-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `1` 값; 사용자 입력: ______
- **S3-ENABLED-OPTION-HEDGE-RISK-V1-80** — enabled 설정값: 현재 `false` 값; 사용자 입력: ______
- **S3-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `0` KRW; 사용자 입력: ______
- **S3-MAX-LOSS-KRW** — 최대 손실: 현재 `0` KRW; 사용자 입력: ______
- **S3-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `0` 값; 사용자 입력: ______
- **S4-ENABLED-OPTION-HEDGE-RISK-V1-84** — enabled 설정값: 현재 `false` 값; 사용자 입력: ______
- **S4-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `0` KRW; 사용자 입력: ______
- **S4-MAX-LOSS-KRW** — 최대 손실: 현재 `0` KRW; 사용자 입력: ______
- **S4-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `0` 값; 사용자 입력: ______
- **S5-ENABLED-OPTION-HEDGE-RISK-V1-88** — enabled 설정값: 현재 `false` 값; 사용자 입력: ______
- **S5-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `0` KRW; 사용자 입력: ______
- **S5-MAX-LOSS-KRW** — 최대 손실: 현재 `0` KRW; 사용자 입력: ______
- **S5-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `0` 값; 사용자 입력: ______
- **S6-ENABLED-OPTION-HEDGE-RISK-V1-92** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `250000` KRW; 사용자 입력: ______
- **S6-MAX-LOSS-KRW** — 최대 손실: 현재 `250000` KRW; 사용자 입력: ______
- **S6-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `1` 값; 사용자 입력: ______
- **S7-ENABLED-OPTION-HEDGE-RISK-V1-96** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `250000` KRW; 사용자 입력: ______
- **S7-MAX-LOSS-KRW** — 최대 손실: 현재 `250000` KRW; 사용자 입력: ______
- **S7-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `1` 값; 사용자 입력: ______
- **S8-ENABLED-OPTION-HEDGE-RISK-V1-100** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `250000` KRW; 사용자 입력: ______
- **S8-MAX-LOSS-KRW** — 최대 손실: 현재 `250000` KRW; 사용자 입력: ______
- **S8-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `1` 값; 사용자 입력: ______
- **S9-ENABLED-OPTION-HEDGE-RISK-V1-104** — enabled 설정값: 현재 `true` 값; 사용자 입력: ______
- **S9-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액: 현재 `250000` KRW; 사용자 입력: ______
- **S9-MAX-LOSS-KRW** — 최대 손실: 현재 `250000` KRW; 사용자 입력: ______
- **S9-MAX-CONCURRENT-POSITIONS** — 동시 보유 수: 현재 `1` 값; 사용자 입력: ______
- **GLOBAL-FAIL-CLOSED-ON-MISSING-IDENTITY-QUOTE-OR-RISK-CALCULATION** — fail_closed_on_missing_identity_quote_or_risk_calculation 설정값: 현재 `true` 값; 사용자 입력: ______
- **GLOBAL-CAPITAL-KRW** — 계좌 자본: 현재 `null` KRW; 사용자 입력: ______
- **GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118** — 최대 손실: 현재 `null` KRW; 사용자 입력: ______
- **GLOBAL-DAILY-RISK-KRW** — 일일 위험 한도: 현재 `null` KRW; 사용자 입력: ______
- **GLOBAL-WEEKLY-RISK-KRW** — 주간 위험 한도: 현재 `null` KRW; 사용자 입력: ______
- **GLOBAL-CONCURRENT-RISK-KRW** — 동시 위험 한도: 현재 `null` KRW; 사용자 입력: ______
- **S6-MARGIN-INCLUDED** — margin_included 설정값: 현재 `false` 값; 사용자 입력: ______
- **S1-PROVISIONAL-BASE-QTY-PER-LEG** — provisional_base_qty_per_leg 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S1-PROVISIONAL-SHORT-STEP-PT** — provisional_short_step_pt 설정값: 현재 `2.5` 값; 사용자 입력: ______
- **S1-PROVISIONAL-SHORT-OFFSET-PT** — provisional_short_offset_pt 설정값: 현재 `7.5` 값; 사용자 입력: ______
- **S1-PROVISIONAL-TOTAL-SHORT-CAP** — provisional_total_short_cap 설정값: 현재 `10` 값; 사용자 입력: ______
- **S1-HEDGE-TRIGGER-DISTANCE-PT** — hedge_trigger_distance_pt 설정값: 현재 `null` 값; 사용자 입력: ______
- **S3-ENTRY-ABS-Z** — 진입 Z 기준: 현재 `2.0` 값; 사용자 입력: ______
- **S3-VALIDATION-CONVERGENCE-EXIT-ABS-Z** — 합성 모델의 평균 회귀 청산 기준: 현재 `0.5` 값; 사용자 입력: ______
- **S3-STOP-ABS-Z** — 손절 Z 기준: 현재 `3.5` 값; 사용자 입력: ______
- **S3-VALIDATION-MAX-HOLD-MINUTES** — 최대 보유 시간: 현재 `60` 분; 사용자 입력: ______
- **S7-QUANTITY-PER-LEG** — quantity_per_leg 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S7-TRAILING-RETAIN-RATIO** — trailing_retain_ratio 설정값: 현재 `0.8` 비율; 사용자 입력: ______
- **S7-SYNTHETIC-BUDGET-KRW** — synthetic_budget_krw 설정값: 현재 `3300000` KRW; 사용자 입력: ______
- **S8-NORMAL-CALL-QTY** — normal_call_qty 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S8-NORMAL-PUT-QTY** — normal_put_qty 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S8-HIGH-VOL-CALL-QTY** — high_vol_call_qty 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S8-HIGH-VOL-PUT-QTY** — high_vol_put_qty 설정값: 현재 `2` 계약; 사용자 입력: ______
- **S8-TRAILING-RETAIN-RATIO** — trailing_retain_ratio 설정값: 현재 `0.85` 비율; 사용자 입력: ______
- **S8-DTE-ENTRY-MINIMUM** — dte_entry_minimum 설정값: 현재 `10` 거래일; 사용자 입력: ______
- **S8-SYNTHETIC-BUDGET-KRW** — synthetic_budget_krw 설정값: 현재 `2300000` KRW; 사용자 입력: ______
- **GLOBAL-MAX-ORDER-QTY** — max_order_qty 설정값: 현재 `50` 계약; 사용자 입력: ______
- **GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966** — 증거금 사용 한도: 현재 `Decimal('0.85')` 비율; 사용자 입력: ______
- **S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969** — 손절 비율: 현재 `None` 비율; 사용자 입력: ______
- **S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971** — trailing_pullback_ratio 설정값: 현재 `None` 비율; 사용자 입력: ______
- **S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974** — SHORT_STEP_POINTS 설정값: 현재 `Decimal('2.5')` 포인트; 사용자 입력: ______
- **S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975** — SHORT_OFFSET_POINTS 설정값: 현재 `Decimal('7.5')` 포인트; 사용자 입력: ______
- **S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976** — MAX_OPEN_SHORT_CONTRACTS 설정값: 현재 `10` 값; 사용자 입력: ______
- **S1-MAX-HEDGE-ALLOWED** — max_hedge_allowed 설정값: 현재 `20` 값; 사용자 입력: ______
- **S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978** — ENTRY_QUANTITY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979** — MAX_DAILY_ENTRIES 설정값: 현재 `2` 값; 사용자 입력: ______
- **S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980** — STOP_LOSS_RATIO 설정값: 현재 `None` 비율; 사용자 입력: ______
- **S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981** — LOW_VOL_THRESHOLD_RATIO 설정값: 현재 `0.85` 비율; 사용자 입력: ______
- **S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982** — WIDE_SHORT_OFFSET 설정값: 현재 `Decimal('10.0')` 값; 사용자 입력: ______
- **S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983** — WIDE_LONG_OFFSET 설정값: 현재 `Decimal('5.0')` 값; 사용자 입력: ______
- **S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984** — NARROW_SHORT_OFFSET 설정값: 현재 `Decimal('7.5')` 값; 사용자 입력: ______
- **S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985** — NARROW_LONG_OFFSET 설정값: 현재 `Decimal('2.5')` 값; 사용자 입력: ______
- **S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987** — TRAILING_PULLBACK_RATIO 설정값: 현재 `None` 비율; 사용자 입력: ______
- **S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988** — OBI_NEUTRAL_THRESHOLD 설정값: 현재 `Decimal('0.5')` 값; 사용자 입력: ______
- **S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989** — BASIS_MIN_THRESHOLD 설정값: 현재 `Decimal('0.3')` 값; 사용자 입력: ______
- **S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990** — POC_DISTANCE_THRESHOLD 설정값: 현재 `Decimal('1.0')` 값; 사용자 입력: ______
- **S2-RETRY-INTERVAL-SECONDS** — retry_interval_seconds 설정값: 현재 `None` 초; 사용자 입력: ______
- **S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994** — equity_threshold 설정값: 현재 `Decimal('0')` 값; 사용자 입력: ______
- **S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995** — ENTRY_QUANTITY 설정값: 현재 `2` 계약; 사용자 입력: ______
- **S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996** — MINI_FUTURES_QUANTITY 설정값: 현재 `5` 계약; 사용자 입력: ______
- **S5-EXIT-PROPOSAL-QUANTITY** — EXIT_PROPOSAL_QUANTITY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998** — z_threshold 설정값: 현재 `Decimal('1.5')` 값; 사용자 입력: ______
- **S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000** — INSURANCE_QTY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S6-ORDER-TIMEOUT-SECONDS** — order_timeout_seconds 설정값: 현재 `600` 초; 사용자 입력: ______
- **S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT** — fallback_on_submitted_order_timeout 설정값: 현재 `False` KST; 사용자 입력: ______
- **S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003** — INSURANCE_QTY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004** — STRIKE_OFFSET 설정값: 현재 `Decimal('12.5')` 값; 사용자 입력: ______
- **S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005** — MIN_BUDGET 설정값: 현재 `None` KRW; 사용자 입력: ______
- **S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008** — TAKE_PROFIT_RETAIN_RATIO 설정값: 현재 `Decimal('0.85')` 비율; 사용자 입력: ______
- **S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009** — MACRO_HEDGE_MARGIN_LIMIT 설정값: 현재 `Decimal('0.85')` 값; 사용자 입력: ______
- **S9-ENTRY-EVALUATION-TIME** — ENTRY_EVALUATION_TIME 설정값: 현재 `time(15, 0)` KST; 사용자 입력: ______
- **S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014** — OPENING_MOVE_THRESHOLD 설정값: 현재 `Decimal('0.01')` 값; 사용자 입력: ______
- **S6-INSURANCE-QTY-S6-ENGINE-1018** — INSURANCE_QTY 설정값: 현재 `1` 계약; 사용자 입력: ______
- **S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019** — STRIKE_OFFSET 설정값: 현재 `Decimal('12.5')` 값; 사용자 입력: ______
- **S7-TRACK7-ORDER-TIMEOUT-SECONDS** — track7_order_timeout_seconds 설정값: 현재 `None` 초; 사용자 입력: ______
- **GLOBAL-PER-TRADE-RISK-RATIO** — per_trade_risk_ratio 설정값: 현재 `None` 비율; 사용자 입력: ______
- **GLOBAL-DAILY-LOSS-LIMIT-RATIO** — daily_loss_limit_ratio 설정값: 현재 `None` 비율; 사용자 입력: ______
- **GLOBAL-WEEKLY-LOSS-LIMIT-RATIO** — weekly_loss_limit_ratio 설정값: 현재 `None` 비율; 사용자 입력: ______
- **GLOBAL-MAX-CONCURRENT-RISK-RATIO** — max_concurrent_risk_ratio 설정값: 현재 `None` 비율; 사용자 입력: ______
- **GLOBAL-MAX-ORDER-QUANTITY** — max_order_quantity 설정값: 현재 `0` 계약; 사용자 입력: ______
- **GLOBAL-MAX-DAILY-LOSS** — max_daily_loss 설정값: 현재 `0.0` 값; 사용자 입력: ______
- **GLOBAL-MAX-POSITION-QUANTITY** — max_position_quantity 설정값: 현재 `0` 계약; 사용자 입력: ______
- **S3-RUNTIME-ENABLED** — S3 런타임 전략 활성화 기본값: 현재 `False` bool; 사용자 입력: ______
- **S3-CAPITAL-GATE-MIN** — 최소 계좌 자본 게이트: 현재 `None` KRW; 사용자 입력: ______
- **S3-RISK-LIMITS-AVAILABLE** — 위험 한도 검증 완료 여부: 현재 `False` bool; 사용자 입력: ______
- **S3-Z-ENTRY-CODE** — S3 코드 기본 진입 Z 기준: 현재 `2.0` Z-score; 사용자 입력: ______
- **S3-Z-EXIT-CODE** — S3 코드 기본 청산 Z 기준: 현재 `0.2` Z-score; 사용자 입력: ______
- **S3-Z-STOP-CODE** — S3 코드 기본 손절 Z 기준: 현재 `3.5` Z-score; 사용자 입력: ______
- **S3-MAX-HOLDING-TICKS-CODE** — S3 코드 최대 보유 평가 횟수: 현재 `300` 평가 횟수; 사용자 입력: ______
- **S3-MIN-REQUIRED-PROFIT-CODE** — S3 최소 요구 순이익: 현재 `15000.0` KRW; 사용자 입력: ______
- **S6-TIMEOUT-SPLIT** — S6 주문 제한시간 계산 방식: 현재 `None` 정책 문자열; 사용자 입력: ______
- **S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE** — S6 사전점검 불가 시 대체 처리 여부: 현재 `True` bool; 사용자 입력: ______
- **S7-TRAILING-DRAWDOWN-CODE** — S7 고점 대비 이익 되돌림 비율: 현재 `Decimal('0.10')` 비율; 사용자 입력: ______
- **S7-PER-LEG-STOP-MULTIPLE** — S7 개별 옵션 손절 가격 배수: 현재 `Decimal('0.50')` 배수; 사용자 입력: ______
- **S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE** — S7 개별 옵션 이익보호 시작 배수: 현재 `Decimal('2.0')` 배수; 사용자 입력: ______
- **S2-VOLUME-ZSCORE-MAX** — 거래량 Z 점수 상한: 현재 `3.0` Z-score; 사용자 입력: ______
- **S2-U16-ADDITIONAL-RETRY-LIMIT** — U16 추가 재시도 최대 횟수: 현재 `3` 회; 사용자 입력: ______
- **S2-U16-REPAIR-DEADLINE** — U16 주문 복구 제한 시간: 현재 `120` 초; 사용자 입력: ______
- **S3-HIGH-VOL-ENTRY-Z-FLOOR** — 고변동 구간 진입 Z 하한: 현재 `2.2` Z-score; 사용자 입력: ______
- **S3-HIGH-VOL-ENTRY-Z-MULTIPLIER** — 고변동 구간 진입 Z 배수: 현재 `1.2` 배수; 사용자 입력: ______
- **S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER** — 고변동 구간 최소 이익 배수: 현재 `1.5` 배수; 사용자 입력: ______
- **S3-EXTREME-MOVE-BLOCK-SENTINEL** — 극단 변동 구간 진입 차단 센티널: 현재 `999.0` Z-score 센티널; 사용자 입력: ______
- **S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER** — 극단 변동 구간 최소 이익 배수: 현재 `3.0` 배수; 사용자 입력: ______
- **S3-GAP-ENTRY-Z-FLOOR** — 갭 구간 진입 Z 하한: 현재 `2.0` Z-score; 사용자 입력: ______
- **S3-GAP-ENTRY-Z-MULTIPLIER** — 갭 구간 진입 Z 배수: 현재 `1.1` 배수; 사용자 입력: ______
- **S3-GAP-MIN-PROFIT-MULTIPLIER** — 갭 구간 최소 이익 배수: 현재 `1.3` 배수; 사용자 입력: ______
- **S3-NORMAL-ENTRY-Z-FLOOR** — 일반 구간 진입 Z 하한: 현재 `1.5` Z-score; 사용자 입력: ______
- **S3-SIZE-UP-QUANTITY** — 강한 신호 추가 진입 계약 수: 현재 `2` 계약; 사용자 입력: ______
- **S3-SIZE-UP-Z-THRESHOLD** — 계약 수 확대 Z 기준: 현재 `2.5` Z-score; 사용자 입력: ______
- **S3-REENTRY-Z-DISTANCE-BLOCK** — 직전 청산 신호와의 최소 Z 거리: 현재 `0.8` Z-score; 사용자 입력: ______
- **S3-GROSS-PROFIT-CAPTURE-RATIO** — 예상 총이익 계산 반영 비율: 현재 `0.8` 비율; 사용자 입력: ______
- **S3-TRAILING-PROFIT-ACTIVATION-KRW** — 이익 보호 시작 고점 금액: 현재 `30000.0` KRW; 사용자 입력: ______
- **S3-TRAILING-RATIO-2X-THRESHOLD** — 2배 이익 구간 구분 기준: 현재 `2.0` 배수; 사용자 입력: ______
- **S3-TRAILING-RATIO-1-3X-THRESHOLD** — 1.3배 이익 구간 구분 기준: 현재 `1.3` 배수; 사용자 입력: ______
- **S3-TRAILING-RETAIN-2X** — 2배 이익 구간 보존 비율: 현재 `0.90` 비율; 사용자 입력: ______
- **S3-TRAILING-RETAIN-1-3X** — 1.3배 이익 구간 보존 비율: 현재 `0.88` 비율; 사용자 입력: ______
- **S3-TRAILING-RETAIN-BASE** — 기본 이익 보존 비율: 현재 `0.85` 비율; 사용자 입력: ______
- **S3-COOLDOWN-NORMAL-EXIT** — 일반 청산 후 재진입 대기 평가 횟수: 현재 `20` 틱; 사용자 입력: ______
- **S3-COOLDOWN-STOP-EXIT** — 손절 후 재진입 대기 평가 횟수: 현재 `40` 틱; 사용자 입력: ______
- **S3-MINIMUM-NET-EXIT-KRW** — 청산 허용 최소 순손익: 현재 `-5000.0` KRW; 사용자 입력: ______
- **S3-HIGH-VOL-PROFIT-BYPASS-KRW** — 고변동 구간 조기 청산 이익 기준: 현재 `10000.0` KRW; 사용자 입력: ______
- **S3-GAP-PROFIT-BYPASS-KRW** — 갭 구간 조기 청산 이익 기준: 현재 `5000.0` KRW; 사용자 입력: ______
- **S4-BASECAMP-LOW-VOL-RATIO** — 저변동 베이스캠프 진입 비율: 현재 `0.85` 배수; 사용자 입력: ______
- **S4-BASECAMP-HIGH-VOL-RATIO** — 고변동 베이스캠프 진입 비율: 현재 `1.30` 배수; 사용자 입력: ______
- **S4-BASECAMP-STRIKE-OFFSET** — 베이스캠프 행사가 간격: 현재 `2.5` 포인트; 사용자 입력: ______
- **S4-TRAILING-PROFIT-ACTIVATION-KRW** — 이익 보호 시작 고점 금액: 현재 `30000` KRW; 사용자 입력: ______
- **S4-TRAILING-RATIO-2X-THRESHOLD** — 2배 이익 구간 구분 기준: 현재 `2.0` 배수; 사용자 입력: ______
- **S4-TRAILING-RATIO-1-3X-THRESHOLD** — 1.3배 이익 구간 구분 기준: 현재 `1.3` 배수; 사용자 입력: ______
- **S4-TRAILING-RETAIN-2X** — 2배 이익 구간 보존 비율: 현재 `0.90` 비율; 사용자 입력: ______
- **S4-TRAILING-RETAIN-1-3X** — 1.3배 이익 구간 보존 비율: 현재 `0.88` 비율; 사용자 입력: ______
- **S4-TRAILING-RETAIN-BASE** — 기본 이익 보존 비율: 현재 `0.85` 비율; 사용자 입력: ______
- **S5-INTRADAY-GAP-WINDOW** — 장중 갭 진입 허용 시간: 현재 `30` 분; 사용자 입력: ______
- **S5-MINIMUM-GAP-POINTS** — 갭 진입 최소 가격 차이: 현재 `1.0` 포인트; 사용자 입력: ______
- **S5-EXPECTED-MOVE-MULTIPLIER** — 예상 변동폭 적용 배수: 현재 `1.1` 배수; 사용자 입력: ______
- **S5-MAXIMUM-ABS-Z-SCORE** — 진입 차단 최대 절대 Z 점수: 현재 `4.0` Z-score; 사용자 입력: ______
- **S5-TRAILING-TARGET-FLOOR** — 추적 목표 최소 폭: 현재 `0.3` 포인트; 사용자 입력: ______
- **S5-TRAILING-REVERSAL-FLOOR** — 추적 반전 최소 폭: 현재 `0.1` 포인트; 사용자 입력: ______
- **S5-PROFIT-RATIO-FULL-SCALE** — 전체 추적 배율 적용 이익 비율: 현재 `1.0` 비율; 사용자 입력: ______
- **S5-PROFIT-RATIO-REDUCED-SCALE** — 축소 추적 배율 적용 이익 비율: 현재 `0.3` 비율; 사용자 입력: ______
- **S5-TRAILING-SCALE-FULL** — 이익 구간 전체 추적 배율: 현재 `0.67` 배수; 사용자 입력: ______
- **S5-TRAILING-SCALE-REDUCED** — 이익 구간 축소 추적 배율: 현재 `0.80` 배수; 사용자 입력: ______
- **S5-OPTION-CLOSE-MIN-OPEN-TICKS** — 옵션 청산 전 최소 보유 평가 횟수: 현재 `1` 틱; 사용자 입력: ______
- **S6-TAKE-PROFIT-ACTIVATION-MULTIPLE** — 보험 옵션 이익 보호 시작 배수: 현재 `Decimal('2.0')` 배수; 사용자 입력: ______
- **S6-TRAILING-RETAIN-RATIO** — 고점 대비 보유 가격 비율: 현재 `Decimal('0.90')` 비율; 사용자 입력: ______
- **S7-CALL-FOLLOWUP-TIMEOUT-MINUTES** — 풋 체결 후 콜 후속 진입 제한 시간: 현재 `10` 분; 사용자 입력: ______
- **S7-ENTRY-CUTOFF-TIME** — 신규 진입 마감 시각: 현재 `15:00:00` KST; 사용자 입력: ______
- **S7-ENTRY-CUTOFF-TIME-SECOND** — 후속 진입 마감 시각: 현재 `15:00:00` KST; 사용자 입력: ______
- **S7-EXPIRY-CLOSE-TIME** — 만기일 그룹 청산 시각: 현재 `1510` HHMM; 사용자 입력: ______
- **S7-VOLATILITY-ENTRY-MULTIPLIER** — 주간 보험 진입 변동성 배수: 현재 `Decimal('1.3')` 배수; 사용자 입력: ______
- **S8-PER-LEG-STOP-RATIO** — 개별 옵션 손절 비율: 현재 `Decimal('0.50')` 비율; 사용자 입력: ______
- **S8-TRAILING-ACTIVATION-MULTIPLE** — 개별 옵션 이익 보호 시작 배수: 현재 `Decimal('2.0')` 배수; 사용자 입력: ______
- **S8-RETRY-LIMIT** — 옵션 레그별 재시도 최대 횟수: 현재 `3` 회; 사용자 입력: ______
- **S8-RETRY-CONFIRMATION-TIMEOUT** — 재시도 전 체결 확인 대기 시간: 현재 `600` 초; 사용자 입력: ______
- **S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS** — 스프레드 통계 계산 최소 관측 수: 현재 `10` 건; 사용자 입력: ______
- **GLOBAL-MARKET-RETURN-WINDOW** — 시장 변동 측정 단기 관측 창: 현재 `60` 관측값; 사용자 입력: ______
- **GLOBAL-MARKET-BASELINE-WINDOW** — 시장 변동 기준 장기 관측 창: 현재 `240` 관측값; 사용자 입력: ______
- **GLOBAL-MARKET-MINIMUM-RETURN-WINDOW** — 시장 변동 계산 최소 관측 창: 현재 `10` 관측값; 사용자 입력: ______
- **GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE** — 시장 급변 차단 가격 변동 비율: 현재 `0.08` 비율; 사용자 입력: ______
- **GLOBAL-MARKET-CRASH-MOVE** — 급락 국면 가격 변동 비율: 현재 `0.02` 비율; 사용자 입력: ______
- **GLOBAL-MARKET-CRASH-VOL-RATIO** — 급락 국면 변동率 배수: 현재 `2.5` 배수; 사용자 입력: ______
- **GLOBAL-MARKET-HIGH-VOL-RATIO** — 고변동 국면 변동성 배수: 현재 `1.4` 배수; 사용자 입력: ______
- **GLOBAL-MARKET-FLASH-MOVE-RATIO** — 급격한 단기 움직임 감지 비율: 현재 `0.005` 비율; 사용자 입력: ______
- **GLOBAL-MARKET-STRESS-VOL-SCALE** — 시장 스트레스 변동성 정규화 배수: 현재 `2.0` 배수; 사용자 입력: ______
- **GLOBAL-MARKET-STRESS-VOL-WEIGHT** — 시장 스트레스 변동성 가중치: 현재 `0.65` 비율; 사용자 입력: ______
- **GLOBAL-MARKET-STRESS-DD-SCALE** — 시장 스트레스 낙폭 정규화 기준: 현재 `0.10` 비율; 사용자 입력: ______
- **GLOBAL-MARKET-STRESS-DD-WEIGHT** — 시장 스트레스 낙폭 가중치: 현재 `0.25` 비율; 사용자 입력: ______
- **GLOBAL-MARKET-STRESS-FLASH-WEIGHT** — 시장 스트레스 급변 가중치: 현재 `0.10` 비율; 사용자 입력: ______
- **GLOBAL-SESSION-OPEN** — 정규장 시작 시각: 현재 `time(9, 0)` KST; 사용자 입력: ______
- **GLOBAL-SESSION-STABILIZATION-END** — 장 초반 안정화 종료 시각: 현재 `time(9, 5)` KST; 사용자 입력: ______
- **GLOBAL-SESSION-ENTRY-WINDOW-END** — 초기 진입 허용 구간 종료 시각: 현재 `time(9, 30)` KST; 사용자 입력: ______
- **GLOBAL-SESSION-LIMIT-CUTOFF** — 신규 진입 제한 시각: 현재 `time(15, 0)` KST; 사용자 입력: ______
- **GLOBAL-SESSION-MARKET-CUTOFF** — 시장 마감 청산 기준 시각: 현재 `time(15, 15)` KST; 사용자 입력: ______
- **GLOBAL-SESSION-PENDING-CANCEL-END** — 미체결 취소 마감 시각: 현재 `time(15, 20)` KST; 사용자 입력: ______
- **GLOBAL-SESSION-CLOSE** — 정규장 종료 시각: 현재 `time(15, 30)` KST; 사용자 입력: ______
- **S6-TAKE-PROFIT-SUPPRESSION-TIME** — S6 익절 억제 시각: 현재 `15:12:00` KST; 사용자 입력: ______

## 위험 값(A) 안내

먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.

역산 예시(값 제안 아님): `계약 수 = 허용 최대 ��실액 ÷ (계약당 손절폭 × 계약승수 + 계약당 비용)`; 실제 계산에는 체결 비용·슬리피지·증거금과 상품별 승수를 확인한다.

## A 위험·자금 항목별 안내

- **S1-SHORT-QUANTITY-PER-CROSSING** — SHORT_QUANTITY_PER_CROSSING 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ENTRY-QUANTITY** — ENTRY_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO** — STOP_LOSS_RATIO 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-Z-STOP-LOSS-THRESHOLD** — 손절 Z 기준
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-ENTRY-QUANTITY** — ENTRY_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-MINI-FUTURES-QUANTITY** — MINI_FUTURES_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-INSURANCE-QTY** — 보험 계약 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-INSURANCE-QTY** — 보험 계약 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MIN-BUDGET** — MIN_BUDGET 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-BASE-CALL-QTY** — BASE_CALL_QTY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-HIGH-VOL-PUT-QTY-MULTIPLIER** — HIGH_VOL_PUT_QTY_MULTIPLIER 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-NORMAL-PUT-QTY-MULTIPLIER** — NORMAL_PUT_QTY_MULTIPLIER 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MACRO-HEDGE-MARGIN-LIMIT** — MACRO_HEDGE_MARGIN_LIMIT 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MACRO-HEDGE-SCALE-MULTIPLIER** — MACRO_HEDGE_SCALE_MULTIPLIER 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-PAIR-QUANTITY** — 한 쌍의 계약 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-CONFIGURED-CAPITAL-KRW** — configured_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-TOTAL-LOSS-KRW** — 최대 손실 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-MARGIN-UTILIZATION-RATIO** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW** — max_concurrent_risk_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S1-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S1-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S1-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-GROSS-PREMIUM-OUTLAY-KRW** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-LOSS-KRW** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-CONCURRENT-POSITIONS** — 동시 보유 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-FAIL-CLOSED-ON-MISSING-IDENTITY-QUOTE-OR-RISK-CALCULATION** — fail_closed_on_missing_identity_quote_or_risk_calculation 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-CAPITAL-KRW** — 계좌 자본
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-DAILY-RISK-KRW** — 일일 위험 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-WEEKLY-RISK-KRW** — 주간 위험 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-CONCURRENT-RISK-KRW** — 동시 위험 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MARGIN-INCLUDED** — margin_included 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S1-PROVISIONAL-BASE-QTY-PER-LEG** — provisional_base_qty_per_leg 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-PREMIUM-SPENT-KRW** — premium_spent_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-MAX-HEDGE-QTY** — max_hedge_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-QUANTITY-PER-LEG** — quantity_per_leg 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-PAIR-MAX-LOSS-RESERVE-KRW** — pair_max_loss_reserve_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-QUANTITY-PER-LEG** — quantity_per_leg 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-SYNTHETIC-BUDGET-KRW** — synthetic_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-NORMAL-CALL-QTY** — normal_call_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-NORMAL-PUT-QTY** — normal_put_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-HIGH-VOL-CALL-QTY** — high_vol_call_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-HIGH-VOL-PUT-QTY** — high_vol_put_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-SYNTHETIC-BUDGET-KRW** — synthetic_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-QUANTITY-PER-LEG** — quantity_per_leg 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-LOSS-RESERVE-KRW** — max_loss_reserve_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-HEDGE-QUANTITY** — hedge_quantity 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-STOP-LOSS-FROM-ENTRY-PREMIUM-PCT** — stop_loss_from_entry_premium_pct 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-TAKE-PROFIT-FROM-ENTRY-PREMIUM-PCT** — take_profit_from_entry_premium_pct 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-REQUIRE-TOP-OF-BOOK-QUANTITY-AT-LEAST-ORDER-QUANTITY** — require_top_of_book_quantity_at_least_order_quantity 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-ACCOUNT-CAPITAL-KRW** — account_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-ACCOUNT-RISK-LIMITS-KRW** — account_risk_limits_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-213** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-214** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-222** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-223** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-224** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-226** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-232** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-233** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-234** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-236** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-242** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-243** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-244** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-246** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-252** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-253** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-254** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-256** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-262** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-263** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-264** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-266** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-RISK-LIMITS** — risk_limits 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-RISK-PROFILE-PATH** — risk_profile_path 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-RISK-PROFILE-SHA256** — risk_profile_sha256 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-QUANTITY-PER-CROSSING** — quantity_per_crossing 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-QUANTITY-PROFILE-0** — quantity_profile[0] 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-QUANTITY-PROFILE-1** — quantity_profile[1] 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-QUANTITY-PROFILE-2** — quantity_profile[2] 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-QUANTITY-PROFILE-3** — quantity_profile[3] 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-QUANTITY-PROFILE-4** — quantity_profile[4] 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-ACCOUNT-BALANCE-MARGIN-API-ALLOWED** — account_balance_margin_api_allowed 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-ACCOUNT-RISK-LIMITS** — account_risk_limits 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-QUANTITY-ROUNDING-POLICY** — quantity_rounding_policy 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-INCLUDED-IN-PREMIUM-CAP** — included_in_premium_cap 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROSS-PREMIUM-KRW** — max_concurrent_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-374** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROUP-GROSS-PREMIUM-KRW** — max_group_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-376** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-380** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-381** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-382** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-RISK-CHECKS-ENABLED** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-389** — included_in_premium_cap 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROSS-PREMIUM-KRW-RISK-PROFILE-390** — max_concurrent_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-391** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-392** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROUP-GROSS-PREMIUM-KRW-RISK-PROFILE-393** — max_group_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-394** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-398** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-399** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-400** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-RISK-CHECKS-ENABLED-RISK-PROFILE-402** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-INCLUDED-IN-PREMIUM-CAP** — included_in_premium_cap 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-GROSS-PREMIUM-KRW** — max_concurrent_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-GROUPS** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-410** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-GROUP-GROSS-PREMIUM-KRW** — max_group_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-LOSS-KRW-RISK-PROFILE-412** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-416** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-417** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-418** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-RISK-CHECKS-ENABLED** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-426** — included_in_premium_cap 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-GROSS-PREMIUM-KRW-RISK-PROFILE-427** — max_concurrent_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-GROUPS-RISK-PROFILE-428** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-429** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-GROUP-GROSS-PREMIUM-KRW-RISK-PROFILE-430** — max_group_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-LOSS-KRW-RISK-PROFILE-431** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-435** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-436** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-437** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-RISK-CHECKS-ENABLED-RISK-PROFILE-440** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-449** — included_in_premium_cap 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-458** — included_in_premium_cap 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROSS-PREMIUM-KRW-RISK-PROFILE-463** — max_concurrent_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-464** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-465** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROUP-GROSS-PREMIUM-KRW-RISK-PROFILE-466** — max_group_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-467** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-471** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-472** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-RISK-PROFILE-473** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-RISK-CHECKS-ENABLED-RISK-PROFILE-475** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-PREMIUM-SPENT** — premium_spent 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-MAX-HEDGE-QTY-MINI-FUTURES-PROFILE-V2-564** — max_hedge_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-PREMIUM-SPENT-PROFILE-V1-656** — premium_spent 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S4-MAX-HEDGE-QTY-PROFILE-V1-657** — max_hedge_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-RISK-CHECKS-ENABLED** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-682** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW-RISK-PROFILE-683** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-GROUPS** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-RISK-CHECKS-ENABLED-RISK-PROFILE-689** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-690** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW-RISK-PROFILE-691** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-692** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-RISK-CHECKS-ENABLED-RISK-PROFILE-697** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-698** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW-RISK-PROFILE-699** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-700** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-RISK-CHECKS-ENABLED-RISK-PROFILE-705** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-706** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW-RISK-PROFILE-707** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-708** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-RISK-CHECKS-ENABLED-RISK-PROFILE-713** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-714** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW-RISK-PROFILE-715** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-716** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-RISK-CHECKS-ENABLED-RISK-PROFILE-721** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-722** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-LOSS-KRW-RISK-PROFILE-723** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-724** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-735** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-736** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-737** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-739** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-PROFILE-SHA256** — risk_profile_sha256 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-ENTRY-QUANTITY-PER-LEG** — entry_quantity_per_leg 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-752** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-753** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-RISK-PROFILE-754** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-RISK-CHECKS-ENABLED-RISK-PROFILE-756** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-INITIAL-CAPITAL-KRW** — initial_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-CONCURRENT-GROUPS** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-GROSS-PREMIUM-KRW** — max_gross_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-LOSS-KRW-RISK-PROFILE-763** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-MAX-QUANTITY-PER-LEG** — max_quantity_per_leg 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-RISK-CHECKS-ENABLED** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-CONCURRENT-GROUPS-Q25-STRATEGY7-8-RISK-PROFILES-V1-773** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-774** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-MAX-LOSS-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-775** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-CONCURRENT-GROUPS-Q25-STRATEGY7-8-RISK-PROFILES-V1-778** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-779** — 최대 옵션 매수금액
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MAX-LOSS-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-780** — 최대 손실
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-RISK-CHECKS-ENABLED-Q25-STRATEGY7-8-RISK-PROFILES-V1-782** — risk_checks_enabled 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-CAPITAL-KRW** — account_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-PREMIUM-KRW** — account_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-LOSS-KRW** — account_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-MARGIN-UTILIZATION-RATIO** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-RISK-BUDGET-KRW** — max_concurrent_risk_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-PREMIUM-KRW** — strategy_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-LOSS-KRW** — strategy_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-GROUPS** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-GROUP-MAX-LOSS-KRW** — group_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MARGIN-MODEL-VERSION** — margin_model_version 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-804** — account_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-805** — account_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-806** — account_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-807** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-808** — max_concurrent_risk_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-809** — strategy_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-810** — strategy_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-811** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-812** — group_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-815** — margin_model_version 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-822** — 손절 비율
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-845** — account_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-846** — account_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-847** — account_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-848** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-849** — max_concurrent_risk_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-850** — strategy_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-851** — strategy_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-852** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-853** — group_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-856** — margin_model_version 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-863** — 손절 비율
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-884** — account_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-885** — account_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-886** — account_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-887** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-888** — max_concurrent_risk_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-889** — strategy_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-890** — strategy_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-891** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-892** — group_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-895** — margin_model_version 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-902** — 손절 비율
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-926** — account_capital_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-927** — account_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-928** — account_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-V1-929** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-930** — max_concurrent_risk_budget_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-931** — strategy_max_premium_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-932** — strategy_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-V1-933** — max_concurrent_groups 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-934** — group_max_loss_krw 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-V1-937** — margin_model_version 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-V1-944** — 손절 비율
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-ORDER-QTY** — max_order_qty 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966** — 증거금 사용 한도
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969** — 손절 비율
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S1-MAX-HEDGE-ALLOWED** — max_hedge_allowed 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978** — ENTRY_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980** — STOP_LOSS_RATIO 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995** — ENTRY_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996** — MINI_FUTURES_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S5-EXIT-PROPOSAL-QUANTITY** — EXIT_PROPOSAL_QUANTITY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000** — INSURANCE_QTY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003** — INSURANCE_QTY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005** — MIN_BUDGET 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-HIGH-VOL-PUT-QTY-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1006** — HIGH_VOL_PUT_QTY_MULTIPLIER 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-NORMAL-PUT-QTY-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1007** — NORMAL_PUT_QTY_MULTIPLIER 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009** — MACRO_HEDGE_MARGIN_LIMIT 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S8-MACRO-HEDGE-SCALE-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1010** — MACRO_HEDGE_SCALE_MULTIPLIER 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S9-PAIR-QUANTITY-TRACK9-EVENT-OVERNIGHT-INSURANCE-1011** — 한 쌍의 계약 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S6-INSURANCE-QTY-S6-ENGINE-1018** — INSURANCE_QTY 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-PER-TRADE-RISK-RATIO** — per_trade_risk_ratio 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-DAILY-LOSS-LIMIT-RATIO** — daily_loss_limit_ratio 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-WEEKLY-LOSS-LIMIT-RATIO** — weekly_loss_limit_ratio 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-CONCURRENT-RISK-RATIO** — max_concurrent_risk_ratio 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-ORDER-QUANTITY** — max_order_quantity 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-DAILY-LOSS** — max_daily_loss 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **GLOBAL-MAX-POSITION-QUANTITY** — max_position_quantity 설정값
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-CAPITAL-GATE-MIN** — 최소 계좌 자본 게이트
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-RISK-LIMITS-AVAILABLE** — 위험 한도 검증 완료 여부
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-Z-STOP-CODE** — S3 코드 기본 손절 Z 기준
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- **S3-SIZE-UP-QUANTITY** — 강한 신호 추가 진입 계약 수
  - 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.

## 위치 중복 비교

- **S1.enabled** — CONSISTENT; 값: `true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.enabled`
- **S1.short_step_points** — CONSISTENT; 값: `2.5, Decimal('2.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_STEP_POINTS`; `core/strategy/track1_tail_defense.py:43 HARDCODED`
- **S1.short_offset_points** — CONSISTENT; 값: `7.5, Decimal('7.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_OFFSET_POINTS`; `core/strategy/track1_tail_defense.py:44 HARDCODED`
- **S1.max_open_short_contracts** — CONSISTENT; 값: `10`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.MAX_OPEN_SHORT_CONTRACTS`; `core/strategy/track1_tail_defense.py:45 HARDCODED`
- **S2.enabled** — CONSISTENT; 값: `true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.enabled`
- **S2.entry_quantity** — CONSISTENT; 값: `1`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.ENTRY_QUANTITY`; `core/strategy/track2_asymmetric_trap.py:24 HARDCODED`
- **S2.max_daily_entries** — CONSISTENT; 값: `2`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.MAX_DAILY_ENTRIES`; `core/strategy/track2_asymmetric_trap.py:25 HARDCODED`
- **S2.stop_loss_ratio** — SCOPE_DIFFERENT; 값: `-0.30, -0.40, -0.50, -0.90, None`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.STOP_LOSS_RATIO`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U18_exit_policy.stop_loss_ratio`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U18_exit_policy.stop_loss_ratio`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U18_exit_policy.stop_loss_ratio`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U18_exit_policy.stop_loss_ratio`; `core/risk/track2_u18_exit_policy.py:15 HARDCODED`; `core/strategy/track2_asymmetric_trap.py:27 HARDCODED`
- **S2.low_vol_threshold_ratio** — CONSISTENT; 값: `0.85`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.LOW_VOL_THRESHOLD_RATIO`; `core/strategy/track2_asymmetric_trap.py:28 HARDCODED`
- **S2.wide_short_offset** — CONSISTENT; 값: `10.0, Decimal('10.0')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.WIDE_SHORT_OFFSET`; `core/strategy/track2_asymmetric_trap.py:29 HARDCODED`
- **S2.wide_long_offset** — CONSISTENT; 값: `5.0, Decimal('5.0')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.WIDE_LONG_OFFSET`; `core/strategy/track2_asymmetric_trap.py:30 HARDCODED`
- **S2.narrow_short_offset** — CONSISTENT; 값: `7.5, Decimal('7.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.NARROW_SHORT_OFFSET`; `core/strategy/track2_asymmetric_trap.py:31 HARDCODED`
- **S2.narrow_long_offset** — CONSISTENT; 값: `2.5, Decimal('2.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.NARROW_LONG_OFFSET`; `core/strategy/track2_asymmetric_trap.py:32 HARDCODED`
- **S2.trailing_activation_ratio** — SCOPE_DIFFERENT; 값: `0.30, 0.40, None`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_ACTIVATION_RATIO`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U18_exit_policy.trailing_activation_ratio`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U18_exit_policy.trailing_activation_ratio`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U18_exit_policy.trailing_activation_ratio`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U18_exit_policy.trailing_activation_ratio`; `core/risk/track2_u18_exit_policy.py:16 HARDCODED`; `core/strategy/track2_asymmetric_trap.py:33 HARDCODED`
- **S2.obi_neutral_threshold** — CONSISTENT; 값: `0.5, Decimal('0.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.OBI_NEUTRAL_THRESHOLD`; `core/strategy/track2_asymmetric_trap.py:40 HARDCODED`
- **S2.basis_min_threshold** — CONSISTENT; 값: `0.3, Decimal('0.3')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.BASIS_MIN_THRESHOLD`; `core/strategy/track2_asymmetric_trap.py:41 HARDCODED`
- **S2.poc_distance_threshold** — CONSISTENT; 값: `1.0, Decimal('1.0')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.POC_DISTANCE_THRESHOLD`; `core/strategy/track2_asymmetric_trap.py:42 HARDCODED`
- **S3.enabled** — SCOPE_DIFFERENT; 값: `False, false, true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.enabled`; `core/strategy/track3_statistical_arbitrage.py:58 HARDCODED`
- **S3.z_entry_threshold** — CONSISTENT; 값: `2, 2.0`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_entry_threshold`; `core/strategy/track3_statistical_arbitrage.py:61 HARDCODED`
- **S3.z_exit_threshold** — CONSISTENT; 값: `0.2`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_exit_threshold`; `core/strategy/track3_statistical_arbitrage.py:62 HARDCODED`
- **S3.z_stop_loss_threshold** — CONSISTENT; 값: `3.5`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_stop_loss_threshold`; `core/strategy/track3_statistical_arbitrage.py:63 HARDCODED`
- **S3.max_holding_ticks** — CONSISTENT; 값: `300`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.max_holding_ticks`; `core/strategy/track3_statistical_arbitrage.py:64 HARDCODED`
- **S3.min_required_profit** — CONSISTENT; 값: `15000, 15000.0`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.min_required_profit`; `core/strategy/track3_statistical_arbitrage.py:65 HARDCODED`
- **S3.base_round_trip_cost** — CONSISTENT; 값: `10000, 10000.0`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.base_round_trip_cost`; `core/strategy/track3_statistical_arbitrage.py:66 HARDCODED`
- **S4.enabled** — SCOPE_DIFFERENT; 값: `false, true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track4_gamma_scalping.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.enabled`; `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.enabled`
- **S4.equity_threshold** — CONSISTENT; 값: `0, Decimal('0')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track4_gamma_scalping.parameters.equity_threshold`; `core/strategy/track4_gamma_scalping.py:51 HARDCODED`
- **S5.enabled** — SCOPE_DIFFERENT; 값: `false, true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.enabled`
- **S5.z_threshold** — CONSISTENT; 값: `1.5, Decimal('1.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.z_threshold`; `core/strategy/track5_gap_divergence.py:75 HARDCODED`
- **S5.entry_quantity** — RETIRED_SCOPE; 값: `1, 2`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.ENTRY_QUANTITY`; `core/strategy/track5_gap_divergence.py:66 HARDCODED`
- **S5.mini_futures_quantity** — RETIRED_SCOPE; 값: `5`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.MINI_FUTURES_QUANTITY`; `core/strategy/track5_gap_divergence.py:67 HARDCODED`
- **S6.enabled** — CONSISTENT; 값: `true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.enabled`
- **S6.vol_trigger_multiplier** — CONSISTENT; 값: `1.3, Decimal('1.3')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.parameters.vol_trigger_multiplier`; `core/strategy/track6_daily_tail_insurance.py:88 HARDCODED`
- **S6.insurance_qty** — CONSISTENT; 값: `1`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.parameters.insurance_qty`; `core/strategy/track6_daily_tail_insurance.py:89 HARDCODED`; `core/strategy/engine/s6_engine.py:19 HARDCODED`
- **S7.enabled** — CONSISTENT; 값: `true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.enabled`
- **S7.insurance_qty** — CONSISTENT; 값: `1`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.insurance_qty`; `core/strategy/track7_volatility_skew_weekly_insurance.py:64 HARDCODED`
- **S7.strike_offset** — CONSISTENT; 값: `12.5, Decimal('12.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.STRIKE_OFFSET`; `core/strategy/track7_volatility_skew_weekly_insurance.py:65 HARDCODED`; `application/composition/track7_option_contract_source.py:29 HARDCODED`
- **S7.trailing_drawdown** — OPEN_MISMATCH; 값: `0.20, Decimal('0.10')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.TRAILING_DRAWDOWN`; `core/strategy/track7_volatility_skew_weekly_insurance.py:66 HARDCODED`
- **S8.enabled** — CONSISTENT; 값: `true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.enabled`
- **S8.min_budget** — RETIRED_SCOPE; 값: `200000, None`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MIN_BUDGET`; `core/strategy/track8_macro_regime_monthly_strangle.py:50 HARDCODED`
- **S8.high_vol_put_qty_multiplier** — CONSISTENT; 값: `2`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.HIGH_VOL_PUT_QTY_MULTIPLIER`; `core/strategy/track8_macro_regime_monthly_strangle.py:53 HARDCODED`
- **S8.normal_put_qty_multiplier** — CONSISTENT; 값: `1.5`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.NORMAL_PUT_QTY_MULTIPLIER`; `core/strategy/track8_macro_regime_monthly_strangle.py:54 HARDCODED`
- **S8.take_profit_retain_ratio** — CONSISTENT; 값: `0.85, Decimal('0.85')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.TAKE_PROFIT_RETAIN_RATIO`; `core/strategy/track8_macro_regime_monthly_strangle.py:55 HARDCODED`
- **S8.macro_hedge_margin_limit** — CONSISTENT; 값: `0.85, Decimal('0.85')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MACRO_HEDGE_MARGIN_LIMIT`; `core/strategy/track8_macro_regime_monthly_strangle.py:56 HARDCODED`
- **S8.macro_hedge_scale_multiplier** — CONSISTENT; 값: `1.5, Decimal('1.5')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MACRO_HEDGE_SCALE_MULTIPLIER`; `core/strategy/track8_macro_regime_monthly_strangle.py:58 HARDCODED`
- **S9.enabled** — CONSISTENT; 값: `true`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.enabled`; `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.enabled`
- **S9.pair_quantity** — CONSISTENT; 값: `1`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.pair_quantity`; `core/strategy/track9_event_overnight_insurance.py:58 HARDCODED`
- **S9.opening_shock_threshold** — CONSISTENT; 값: `0.01, Decimal('0.01')`; 위치: `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.opening_shock_threshold`; `core/strategy/track9_event_overnight_insurance.py:58 HARDCODED`
- **GLOBAL.max_gross_premium_outlay_krw** — SCOPE_DIFFERENT; 값: `2500000, 3300000, 500000`; 위치: `config/risk/option-hedge-risk.v1.json:account.max_gross_premium_outlay_krw`; `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_gross_premium_outlay_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_gross_premium_outlay_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_gross_premium_outlay_krw`
- **GLOBAL.max_margin_utilization_ratio** — SCOPE_DIFFERENT; 값: `0.50, Decimal('0.85')`; 위치: `config/risk/option-hedge-risk.v1.json:account.max_margin_utilization_ratio`; `core/risk/risk_config.py:23 HARDCODED`
- **GLOBAL.max_loss_krw** — SCOPE_DIFFERENT; 값: `3300000, 500000, None`; 위치: `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_loss_krw`; `config/validation_only/a13_assumptions_20261206.yaml:account_risk.max_loss_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_loss_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_loss_krw`
- **S6.max_gross_premium_outlay_krw** — SCOPE_DIFFERENT; 값: `250000, 622500`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw`
- **S6.max_loss_krw** — SCOPE_DIFFERENT; 값: `250000, 622500`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_loss_krw`; `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw`; `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw`
- **S7.max_gross_premium_outlay_krw** — SCOPE_DIFFERENT; 값: `250000, 3300000`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_gross_premium_outlay_krw`; `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_gross_premium_outlay_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_gross_premium_outlay_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw`
- **S7.max_loss_krw** — SCOPE_DIFFERENT; 값: `250000, 3300000`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_loss_krw`; `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_loss_krw`; `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_loss_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_loss_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.max_loss_krw`
- **S8.max_gross_premium_outlay_krw** — SCOPE_DIFFERENT; 값: `2300000, 250000`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_gross_premium_outlay_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw`
- **S8.max_loss_krw** — SCOPE_DIFFERENT; 값: `2300000, 250000`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_loss_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.max_loss_krw`
- **S9.max_loss_krw** — SCOPE_DIFFERENT; 값: `250000, 5000000`; 위치: `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_loss_krw`; `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:limits.max_loss_krw`
- **GLOBAL.allow_live_orders** — SCOPE_DIFFERENT; 값: `false`; 위치: `config/risk/option-hedge-risk.v1.json:execution_constraints.allow_live_orders`; `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:allow_live_orders`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:allow_live_orders`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:allow_live_orders`; `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:allow_live_orders`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:allow_live_orders`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:allow_live_orders`
- **GLOBAL.operational_config_mutated** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:operational_config_mutated`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:operational_config_mutated`
- **S2.fee_krw_per_leg** — PROFILE_VARIANT; 값: `1000`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S2.fee_krw_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:synthetic_cost_models.fee_krw_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:synthetic_cost_models.fee_krw_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:synthetic_cost_models.fee_krw_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:synthetic_cost_models.fee_krw_per_leg`
- **S2.tick_size** — PROFILE_VARIANT; 값: `0.05`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S2.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:synthetic_cost_models.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:synthetic_cost_models.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:synthetic_cost_models.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.tick_size`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:synthetic_cost_models.tick_size`
- **S4.active_vol** — PROFILE_VARIANT; 값: `20`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.active_vol`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.active_vol`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.active_vol`
- **S4.base_vol** — PROFILE_VARIANT; 값: `15`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.base_vol`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.base_vol`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.base_vol`
- **S4.current_delta** — PROFILE_VARIANT; 값: `1000000, 25`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.current_delta`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_delta`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_delta`
- **S4.current_gamma** — PROFILE_VARIANT; 값: `1`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.current_gamma`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_gamma`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_gamma`
- **S4.current_theta** — PROFILE_VARIANT; 값: `-0.5`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.current_theta`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_theta`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_theta`
- **S4.max_hedge_qty** — PROFILE_VARIANT; 값: `2, 5`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.max_hedge_qty`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.max_hedge_qty`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.max_hedge_qty`
- **S9.opening_move_threshold** — CONSISTENT; 값: `0.01, Decimal('0.01')`; 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.opening_move_threshold`; `core/strategy/track9_independent_policy.py:94 HARDCODED`
- **S8.allow_live_orders** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:allow_live_orders`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:allow_live_orders`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:allow_live_orders`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:allow_live_orders`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:allow_live_orders`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:allow_live_orders`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:allow_live_orders`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:allow_live_orders`
- **S8.fee_model_status** — PROFILE_VARIANT; 값: `NOT_DEFINED_BY_S09_DATASET_GENERATION`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:fee_model_status`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:fee_model_status`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:fee_model_status`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:fee_model_status`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:fee_model_status`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:fee_model_status`
- **S8.operational_config_mutated** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:operational_config_mutated`
- **S8.entry_policy** — PROFILE_VARIANT; 값: `No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired., No.1169 DTE >= 10 trading days; No.1397 600-second TIMEOUT_10M plus terminal CANCELLED; max 3 retries per leg; 3-trading-day window with third-day 15:00:00 KST cutoff., Use confirmed No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired. This profile does not change strategy code.`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.entry_policy`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.entry_policy`
- **S8.max_concurrent_groups** — PROFILE_VARIANT; 값: `1`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.max_concurrent_groups`
- **S8.operational_reference_limit_krw** — PROFILE_VARIANT; 값: `250000`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.operational_reference_limit_krw`
- **S8.risk_checks_enabled** — PROFILE_VARIANT; 값: `true`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:risk_checks_enabled`
- **S8.runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:runtime_eligible`; `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:runtime_eligible`; `config/validation_only/q25_s8_v3/normal/risk_profile.json:runtime_eligible`
- **GLOBAL.orders_allowed** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:orders_allowed`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:orders_allowed`; `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:orders_allowed`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:orders_allowed`
- **GLOBAL.production_runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:production_runtime_eligible`; `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:production_runtime_eligible`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:production_runtime_eligible`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:production_runtime_eligible`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:multiplier_profile.production_runtime_eligible`; `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:production_runtime_eligible`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:production_runtime_eligible`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:production_runtime_eligible`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:production_runtime_eligible`
- **GLOBAL.runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:runtime_eligible`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:runtime_eligible`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:runtime_eligible`; `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:runtime_eligible`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:runtime_eligible`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:runtime_eligible`
- **GLOBAL.execution_enabled** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:execution_enabled`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:execution_enabled`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:execution_enabled`; `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:execution_enabled`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:execution_enabled`
- **GLOBAL.expiry_is_authoritative** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:expiry_is_authoritative`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:expiry_is_authoritative`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:expiry_is_authoritative`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:expiry_is_authoritative`
- **GLOBAL.signal_generation_only** — PROFILE_VARIANT; 값: `false, true`; 위치: `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:signal_generation_only`; `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:signal_generation_only`; `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:signal_generation_only`
- **GLOBAL.target_kis_master_sha256** — PROFILE_VARIANT; 값: `96912b73fcf0fa549cb67cd03299b13afcbaaf229d5c03fdafefa1b5646aaf9e`; 위치: `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:target_kis_master_sha256`; `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:target_kis_master_sha256`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:target_kis_master_sha256`
- **GLOBAL.anchor_time** — PROFILE_VARIANT; 값: `2026-11-06T10:00:00+09:00`; 위치: `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:anchor_time`; `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:anchor_time`
- **S9.d4_decision_time** — SCOPE_DIFFERENT; 값: `11:00:00 Asia/Seoul, time(11, 0, 0)`; 위치: `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.d4_decision_time`; `core/strategy/track9_s1_put_insurance_policy.py:24 HARDCODED`
- **S9.kis_api_allowed** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:kis_api_allowed`; `config/validation_only/track9_independent_synthetic_contract_profile.json:kis_api_allowed`
- **S9.orders_allowed** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:orders_allowed`; `config/validation_only/track9_independent_synthetic_contract_profile.json:orders_allowed`
- **S9.production_runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:production_runtime_eligible`; `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:production_runtime_eligible`; `config/validation_only/track9_independent_synthetic_contract_profile.json:production_runtime_eligible`
- **S9.real_vts_allowed** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:real_vts_allowed`; `config/validation_only/track9_independent_synthetic_contract_profile.json:real_vts_allowed`
- **S9.runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:runtime_eligible`; `config/validation_only/track9_independent_synthetic_contract_profile.json:runtime_eligible`
- **S7.allow_live_orders** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:allow_live_orders`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:allow_live_orders`
- **S7.headroom_ratio** — PROFILE_VARIANT; 값: `1.25`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:budget_derivation.headroom_ratio`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:budget_derivation.headroom_ratio`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:budget_derivation.headroom_ratio`
- **S7.expiry_is_authoritative** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:expiry_is_authoritative`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:expiry_is_authoritative`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:expiry_is_authoritative`
- **S7.included_in_premium_cap** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:fees.included_in_premium_cap`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:fees.included_in_premium_cap`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.included_in_premium_cap`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.included_in_premium_cap`
- **S7.max_concurrent_gross_premium_krw** — PROFILE_VARIANT; 값: `2625000`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_concurrent_gross_premium_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_concurrent_gross_premium_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_concurrent_gross_premium_krw`
- **S7.max_concurrent_groups** — PROFILE_VARIANT; 값: `2`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_concurrent_groups`; `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_concurrent_groups`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_concurrent_groups`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.max_concurrent_groups`
- **S7.max_group_gross_premium_krw** — PROFILE_VARIANT; 값: `1312500`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_group_gross_premium_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_group_gross_premium_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_group_gross_premium_krw`
- **S7.operational_config_mutated** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:operational_config_mutated`
- **S7.operational_reference_limit_krw** — PROFILE_VARIANT; 값: `250000`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:operational_reference_limit_krw`; `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:operational_reference_limit_krw`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:operational_reference_limit_krw`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.operational_reference_limit_krw`
- **S7.production_runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:production_runtime_eligible`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:production_runtime_eligible`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:production_runtime_eligible`
- **S7.risk_checks_enabled** — PROFILE_VARIANT; 값: `true`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:risk_checks_enabled`
- **S7.runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:runtime_eligible`; `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:runtime_eligible`
- **GLOBAL.headroom_ratio** — PROFILE_VARIANT; 값: `1.25`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:budget_derivation.headroom_ratio`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:budget_derivation.headroom_ratio`
- **GLOBAL.included_in_premium_cap** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:fees.included_in_premium_cap`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:fees.included_in_premium_cap`
- **GLOBAL.max_concurrent_gross_premium_krw** — PROFILE_VARIANT; 값: `2625000`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_concurrent_gross_premium_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_concurrent_gross_premium_krw`
- **GLOBAL.max_concurrent_groups** — PROFILE_VARIANT; 값: `2`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_concurrent_groups`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_concurrent_groups`
- **GLOBAL.max_group_gross_premium_krw** — PROFILE_VARIANT; 값: `1312500`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_group_gross_premium_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_group_gross_premium_krw`
- **GLOBAL.operational_reference_limit_krw** — PROFILE_VARIANT; 값: `250000`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:operational_reference_limit_krw`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:operational_reference_limit_krw`
- **GLOBAL.race_fill_enabled** — PROFILE_VARIANT; 값: `false, true`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:race_fill_enabled`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:race_fill_enabled`
- **GLOBAL.risk_checks_enabled** — PROFILE_VARIANT; 값: `true`; 위치: `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:risk_checks_enabled`
- **S7.derivatives_transaction_tax_rate** — CONSISTENT; 값: `0`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.derivatives_transaction_tax_rate`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.derivatives_transaction_tax_rate`
- **S7.exchange_rate_middle_price_tier** — CONSISTENT; 값: `0.00012654`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.exchange_rate_middle_price_tier`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.exchange_rate_middle_price_tier`
- **S7.high_price_exchange_fee_krw_per_contract** — CONSISTENT; 값: `78`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.high_price_exchange_fee_krw_per_contract`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.high_price_exchange_fee_krw_per_contract`
- **S7.high_price_threshold_points** — CONSISTENT; 값: `2.47`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.high_price_threshold_points`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.high_price_threshold_points`
- **S7.low_price_exchange_fee_krw_per_contract** — CONSISTENT; 값: `13`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.low_price_exchange_fee_krw_per_contract`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.low_price_exchange_fee_krw_per_contract`
- **S7.low_price_threshold_points** — CONSISTENT; 값: `0.42`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.low_price_threshold_points`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.low_price_threshold_points`
- **S7.middle_price_total_rate_at_least_10m** — CONSISTENT; 값: `0.00295554`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.middle_price_total_rate_at_least_10m`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.middle_price_total_rate_at_least_10m`
- **S7.middle_price_total_rate_below_10m** — CONSISTENT; 값: `0.00395554`; 위치: `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.middle_price_total_rate_below_10m`; `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.middle_price_total_rate_below_10m`
- **S4.production_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:authority.production_eligible`; `config/validation_only/q25_s3_s4/profile.v1.json:authority.production_eligible`
- **S4.live_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:authority.live_eligible`; `config/validation_only/q25_s3_s4/profile.v1.json:authority.live_eligible`
- **S4.contract_multiplier** — CONSISTENT; 값: `50000`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:contract_evidence.contract_multiplier`; `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.contract_multiplier`
- **S3.contract_multiplier** — PROFILE_VARIANT; 값: `250000, 50000`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.contract_multiplier`; `config/validation_only/q25_s3_s4/profile.v1.json:s3.contract_multiplier`
- **S3.spread_std** — PROFILE_VARIANT; 값: `0.5162003002711254, 0.5286631725399453`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.spread_std`; `config/validation_only/q25_s3_s4/profile.v1.json:s3.spread_std`
- **S3.time_str** — PROFILE_VARIANT; 값: `09:00:50`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.time_str`; `config/validation_only/q25_s3_s4/profile.v1.json:s3.time_str`
- **S4.current_price** — PROFILE_VARIANT; 값: `1075.33`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_price`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_price`
- **S4.premium_spent** — PROFILE_VARIANT; 값: `15000`; 위치: `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.premium_spent`; `config/validation_only/q25_s3_s4/profile.v1.json:s4.premium_spent`
- **S6.runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s6_a4_matrix/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:runtime_eligible`; `config/validation_only/q25_s6_v1/risk_profile.json:runtime_eligible`
- **S6.allow_live_orders** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s6_a4_matrix/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:allow_live_orders`; `config/validation_only/q25_s6_v1/risk_profile.json:allow_live_orders`
- **S6.operational_config_mutated** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s6_a4_matrix/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:operational_config_mutated`; `config/validation_only/q25_s6_v1/risk_profile.json:operational_config_mutated`
- **S6.risk_checks_enabled** — PROFILE_VARIANT; 값: `true`; 위치: `config/validation_only/q25_s6_a4_matrix/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:risk_checks_enabled`; `config/validation_only/q25_s6_v1/risk_profile.json:risk_checks_enabled`
- **S6.max_concurrent_groups** — PROFILE_VARIANT; 값: `1`; 위치: `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups`; `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups`
- **S6.operational_reference_limit_krw** — PROFILE_VARIANT; 값: `250000`; 위치: `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw`; `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw`
- **S8.production_runtime_eligible** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:production_runtime_eligible`; `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:production_runtime_eligible`
- **S2.execution_enabled** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/track2/risk_profile.v1.json:execution_enabled`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:execution_enabled`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:execution_enabled`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:execution_enabled`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:execution_enabled`
- **S2.order_submission_enabled** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/track2/risk_profile.v1.json:order_submission_enabled`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:order_submission_enabled`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:order_submission_enabled`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:order_submission_enabled`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:order_submission_enabled`
- **S2.live_api_enabled** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/track2/risk_profile.v1.json:live_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:live_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:live_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:live_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:live_api_enabled`
- **S2.real_vts_api_enabled** — PROFILE_VARIANT; 값: `false`; 위치: `config/validation_only/track2/risk_profile.v1.json:real_vts_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:real_vts_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:real_vts_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:real_vts_api_enabled`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:real_vts_api_enabled`
- **S2.account_capital_krw** — PROFILE_VARIANT; 값: `100000000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.account_capital_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.account_capital_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.account_capital_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.account_capital_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.account_capital_krw`
- **S2.account_max_premium_krw** — PROFILE_VARIANT; 값: `20000000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.account_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.account_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.account_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.account_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.account_max_premium_krw`
- **S2.account_max_loss_krw** — PROFILE_VARIANT; 값: `5000000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.account_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.account_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.account_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.account_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.account_max_loss_krw`
- **S2.max_margin_utilization_ratio** — PROFILE_VARIANT; 값: `0.5, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.max_margin_utilization_ratio`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.max_margin_utilization_ratio`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.max_margin_utilization_ratio`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.max_margin_utilization_ratio`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.max_margin_utilization_ratio`
- **S2.max_concurrent_risk_budget_krw** — PROFILE_VARIANT; 값: `20000000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.max_concurrent_risk_budget_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.max_concurrent_risk_budget_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.max_concurrent_risk_budget_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.max_concurrent_risk_budget_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.max_concurrent_risk_budget_krw`
- **S2.strategy_max_premium_krw** — PROFILE_VARIANT; 값: `10000000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.strategy_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.strategy_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.strategy_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.strategy_max_premium_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.strategy_max_premium_krw`
- **S2.strategy_max_loss_krw** — PROFILE_VARIANT; 값: `2500000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.strategy_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.strategy_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.strategy_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.strategy_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.strategy_max_loss_krw`
- **S2.max_concurrent_groups** — PROFILE_VARIANT; 값: `4, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.max_concurrent_groups`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.max_concurrent_groups`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.max_concurrent_groups`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.max_concurrent_groups`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.max_concurrent_groups`
- **S2.group_max_loss_krw** — PROFILE_VARIANT; 값: `625000, None`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.group_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.group_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.group_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.group_max_loss_krw`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.group_max_loss_krw`
- **S2.fee_model_version** — PROFILE_VARIANT; 값: `None, SYNTHETIC_FLAT_FEE_1000KRW_PER_LEG_v1`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.fee_model_version`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.fee_model_version`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.fee_model_version`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.fee_model_version`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.fee_model_version`
- **S2.slippage_model_version** — PROFILE_VARIANT; 값: `None, SYNTHETIC_ONE_TICK_0.05_v1`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.slippage_model_version`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.slippage_model_version`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.slippage_model_version`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.slippage_model_version`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.slippage_model_version`
- **S2.margin_model_version** — PROFILE_VARIANT; 값: `None, SYNTHETIC_PREMIUM_CAP_ONLY_v1`; 위치: `config/validation_only/track2/risk_profile.v1.json:risk_limits.margin_model_version`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.margin_model_version`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.margin_model_version`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.margin_model_version`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.margin_model_version`
- **S2.max_quote_age_seconds** — SCOPE_DIFFERENT; 값: `5, None`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.max_quote_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.max_quote_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.max_quote_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.max_quote_age_seconds`; `core/strategy/track2_u16_repair_lifecycle.py:35 HARDCODED`
- **S2.max_spread** — SCOPE_DIFFERENT; 값: `0.20, 4.70, None`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.max_spread`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.max_spread`; `core/risk/track2_u21_quote_policy.py:39 HARDCODED`; `core/strategy/track2_u16_repair_lifecycle.py:36 HARDCODED`
- **S2.deadline_seconds** — PROFILE_VARIANT; 값: `120`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.deadline_seconds`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.deadline_seconds`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.deadline_seconds`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.deadline_seconds`
- **S2.trailing_pullback_ratio** — SCOPE_DIFFERENT; 값: `0.25, None`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U18_exit_policy.trailing_pullback_ratio`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U18_exit_policy.trailing_pullback_ratio`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U18_exit_policy.trailing_pullback_ratio`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U18_exit_policy.trailing_pullback_ratio`; `core/risk/track2_u18_exit_policy.py:17 HARDCODED`; `core/strategy/track2_asymmetric_trap.py:34 HARDCODED`
- **S2.resume_requires_time_aligned_complete_matching_snapshots** — PROFILE_VARIANT; 값: `true`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots`
- **S2.approved_for_synthetic_scenarios_only** — PROFILE_VARIANT; 값: `true`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.approved_for_synthetic_scenarios_only`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.approved_for_synthetic_scenarios_only`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.approved_for_synthetic_scenarios_only`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.approved_for_synthetic_scenarios_only`
- **S2.max_age_seconds** — SCOPE_DIFFERENT; 값: `5, None`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.max_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.max_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.max_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.max_age_seconds`; `core/risk/track2_u21_quote_policy.py:38 HARDCODED`
- **S2.slippage_ticks_per_leg** — PROFILE_VARIANT; 값: `1`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:synthetic_cost_models.slippage_ticks_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:synthetic_cost_models.slippage_ticks_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:synthetic_cost_models.slippage_ticks_per_leg`; `config/validation_only/track2/synthetic_scenario_profile.v1.json:synthetic_cost_models.slippage_ticks_per_leg`
- **S2.observed_spread_quantile** — PROFILE_VARIANT; 값: `0.95`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:market_calibration.observed_spread_quantile`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:market_calibration.observed_spread_quantile`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:market_calibration.observed_spread_quantile`
- **S2.validation_max_spread_rule** — PROFILE_VARIANT; 값: `SAME_DATASET_SPREAD_P95_PLUS_ONE_TICK`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:market_calibration.validation_max_spread_rule`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:market_calibration.validation_max_spread_rule`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:market_calibration.validation_max_spread_rule`
- **S2.max_source_anchor_age_seconds** — PROFILE_VARIANT; 값: `900`; 위치: `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:market_calibration.max_source_anchor_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:market_calibration.max_source_anchor_age_seconds`; `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:market_calibration.max_source_anchor_age_seconds`
- **GLOBAL.slippage_multiplier** — CONSISTENT; 값: `1.0`; 위치: `environments/virtual/market/config.py:8 HARDCODED`; `environments/virtual/market/reference_vms_market/config.py:8 HARDCODED`
- **GLOBAL.fee_rate_multiplier** — CONSISTENT; 값: `1.0`; 위치: `environments/virtual/market/config.py:9 HARDCODED`; `environments/virtual/market/reference_vms_market/config.py:9 HARDCODED`
- **GLOBAL.latency_ms** — CONSISTENT; 값: `50`; 위치: `environments/virtual/market/config.py:14 HARDCODED`; `environments/virtual/market/reference_vms_market/config.py:14 HARDCODED`

## 주요 불일치·범위 판정

### S9-ENTRY-TIME — OPEN_MISMATCH
- 값: manifest ENTRY_TIME 15:10 (CHATGPT_DEFAULT; legacy field unused by runtime) vs executable ENTRY_EVALUATION_TIME 15:00:00 KST (USER; No.1661/No.1441)
- 처리: NO_AUTOMATIC_ALIGNMENT — A16 hard stop prohibits manifest modification; retain 15:10 registry value and 15:00 executable policy pending user decision
- 근거: core/strategy/track9_event_overnight_insurance.py:55-70,423; core/strategy/track9_independent_policy.py:93; tests/core/test_track9_independent_policy.py:78-81; Notion No.1661 (2026-11-20)

### S3-EXIT-PROFILE-SCOPE — SCOPE_DIFFERENT
- 값: runtime manifest/code/spec: z_exit=0.2, max_holding_ticks=300 evaluation calls; A13 isolated synthetic model: convergence_exit_abs_z=0.5, max_hold_minutes=60 elapsed minutes
- 처리: SCOPE_DIFFERENT — No.1764 explicitly defines 0.5/60 as validation-only Virtual defaults; runtime spec v0.3 defines 0.2/300 evaluation calls. Keep both unchanged; different model and time unit.
- 근거: core/strategy/track3_statistical_arbitrage.py; config/strategies/strategy-manifest.v1.json; docs/strategy_specifications/strategy_3_statistical_arbitrage_spec_v0.3.md; config/validation_only/a13_assumptions_20261206.yaml; tests/validation_only/test_s3_synthetic_basis_spread_model.py; Notion No.1764

### S7-TRAILING-DRAWDOWN-CODE — OPEN_MISMATCH
- 값: manifest `TRAILING_DRAWDOWN=0.20` (registry-injected runtime instance) vs bare class default `Decimal(0.10)`; `CONFIGURABLE_PARAMETERS` includes TRAILING_DRAWDOWN so standard registry instance reads 0.20, direct construction reads 0.10
- 처리: NO_AUTOMATIC_ALIGNMENT — No.1234 records 20% as a draft/unapproved policy; changing class default would change direct-instantiation behavior. Keep both values and request user decision before alignment.
- 근거: config/strategies/strategy-manifest.v1.json; core/strategy/track7_volatility_skew_weekly_insurance.py:66, CONFIGURABLE_PARAMETERS; core/strategy/standard_registry.py:64-85; tests A16 registry injection check; Notion No.1234 (2026-11-24; draft/unapproved)

### S3-ENABLED-GATE-SCOPE — SCOPE_DIFFERENT
- 값: manifest `enabled=true` is registry metadata; Track3StatisticalArbitrage instance default `enabled=False` is runtime activation gate
- 처리: SCOPE_DIFFERENT — standard registry passes manifest parameters to constructor but does not replace the class enabled gate. Keep runtime class disabled; do not infer manifest enabled as runtime activation.
- 근거: config/strategies/strategy-manifest.v1.json; core/strategy/track3_statistical_arbitrage.py:58; core/strategy/standard_registry.py:64-85; A16 registry injection test

## 전체 인벤토리

| ID | 한국어 설명 | 현재 값 / 단위 | 출처 | 위치 | 분류 | 운영 영향 | 변경 시 재검증 | 사용자 결정 필요 |
|---|---|---:|---|---|:---:|---|---|:---:|
| `S1-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-SHORT-STEP-POINTS` | SHORT_STEP_POINTS 설정값 | `2.5` 포인트 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_STEP_POINTS` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-SHORT-OFFSET-POINTS` | SHORT_OFFSET_POINTS 설정값 | `7.5` 포인트 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_OFFSET_POINTS` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-MAX-OPEN-SHORT-CONTRACTS` | MAX_OPEN_SHORT_CONTRACTS 설정값 | `10` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.MAX_OPEN_SHORT_CONTRACTS` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-SHORT-QUANTITY-PER-CROSSING` | SHORT_QUANTITY_PER_CROSSING 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_QUANTITY_PER_CROSSING` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-DTE-CUTOFF` | DTE_CUTOFF 설정값 | `4.0` 거래일 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.DTE_CUTOFF` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S2-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-ENTRY-QUANTITY` | ENTRY_QUANTITY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.ENTRY_QUANTITY` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-DAILY-ENTRIES` | MAX_DAILY_ENTRIES 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.MAX_DAILY_ENTRIES` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-COOLDOWN` | COOLDOWN 설정값 | `PT15M` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.COOLDOWN` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-STOP-LOSS-RATIO` | STOP_LOSS_RATIO 설정값 | `-0.30` 비율 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.STOP_LOSS_RATIO` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-LOW-VOL-THRESHOLD-RATIO` | LOW_VOL_THRESHOLD_RATIO 설정값 | `0.85` 비율 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.LOW_VOL_THRESHOLD_RATIO` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-WIDE-SHORT-OFFSET` | WIDE_SHORT_OFFSET 설정값 | `10.0` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.WIDE_SHORT_OFFSET` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-WIDE-LONG-OFFSET` | WIDE_LONG_OFFSET 설정값 | `5.0` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.WIDE_LONG_OFFSET` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-NARROW-SHORT-OFFSET` | NARROW_SHORT_OFFSET 설정값 | `7.5` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.NARROW_SHORT_OFFSET` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-NARROW-LONG-OFFSET` | NARROW_LONG_OFFSET 설정값 | `2.5` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.NARROW_LONG_OFFSET` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-ACTIVATION-RATIO` | TRAILING_ACTIVATION_RATIO 설정값 | `0.30` 비율 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_ACTIVATION_RATIO` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-TIER-MID` | TRAILING_TIER_MID 설정값 | `0.50` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_TIER_MID` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-TIER-HIGH` | TRAILING_TIER_HIGH 설정값 | `1.0` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_TIER_HIGH` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-RETAIN-LOW-PNL` | TRAILING_RETAIN_LOW_PNL 설정값 | `0.85` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_RETAIN_LOW_PNL` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-RETAIN-MID-PNL` | TRAILING_RETAIN_MID_PNL 설정값 | `0.88` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_RETAIN_MID_PNL` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-RETAIN-HIGH-PNL` | TRAILING_RETAIN_HIGH_PNL 설정값 | `0.90` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_RETAIN_HIGH_PNL` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-OBI-NEUTRAL-THRESHOLD` | OBI_NEUTRAL_THRESHOLD 설정값 | `0.5` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.OBI_NEUTRAL_THRESHOLD` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-BASIS-MIN-THRESHOLD` | BASIS_MIN_THRESHOLD 설정값 | `0.3` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.BASIS_MIN_THRESHOLD` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-POC-DISTANCE-THRESHOLD` | POC_DISTANCE_THRESHOLD 설정값 | `1.0` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.POC_DISTANCE_THRESHOLD` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S3-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-Z-ENTRY-THRESHOLD` | 진입 Z 기준 | `2` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_entry_threshold` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-RUNTIME-Z-EXIT-THRESHOLD` | 평균 회귀 청산 Z 기준 | `0.2` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_exit_threshold` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-Z-STOP-LOSS-THRESHOLD` | 손절 Z 기준 | `3.5` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_stop_loss_threshold` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-RUNTIME-MAX-HOLDING-TICKS` | 최대 보유 평가 횟수 | `300` 틱 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.max_holding_ticks` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-MIN-REQUIRED-PROFIT` | min_required_profit 설정값 | `15000` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.min_required_profit` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-BASE-ROUND-TRIP-COST` | base_round_trip_cost 설정값 | `10000` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.base_round_trip_cost` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-COOLDOWN-TICKS` | cooldown_ticks 설정값 | `0` 틱 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.cooldown_ticks` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S4-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track4_gamma_scalping.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-EQUITY-THRESHOLD` | equity_threshold 설정값 | `0` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track4_gamma_scalping.parameters.equity_threshold` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S5-ENABLED` | enabled 설정값 | `true` 값 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-Z-THRESHOLD` | z_threshold 설정값 | `1.5` 값 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.z_threshold` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-ENTRY-QUANTITY` | ENTRY_QUANTITY 설정값 | `1` 계약 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.ENTRY_QUANTITY` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MINI-FUTURES-QUANTITY` | MINI_FUTURES_QUANTITY 설정값 | `5` 계약 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.MINI_FUTURES_QUANTITY` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MAX-OPEN-EVALUATIONS` | MAX_OPEN_EVALUATIONS 설정값 | `30` 값 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.MAX_OPEN_EVALUATIONS` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S6-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-VOL-TRIGGER-MULTIPLIER` | 변동성 진입 배수 | `1.3` 승수 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.parameters.vol_trigger_multiplier` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-INSURANCE-QTY` | 보험 계약 수 | `1` 계약 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.parameters.insurance_qty` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-INSURANCE-QTY` | 보험 계약 수 | `1` 계약 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.insurance_qty` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-STRIKE-OFFSET` | STRIKE_OFFSET 설정값 | `12.5` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.STRIKE_OFFSET` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-TRAILING-DRAWDOWN` | TRAILING_DRAWDOWN 설정값 | `0.20` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.TRAILING_DRAWDOWN` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S8-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-PROFIT-TARGET` | profit_target 설정값 | `300000` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.profit_target` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-DTE-ENTRY` | DTE_ENTRY 설정값 | `15` 거래일 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.DTE_ENTRY` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MIN-BUDGET` | MIN_BUDGET 설정값 | `200000` KRW | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MIN_BUDGET` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-BASE-CALL-QTY` | BASE_CALL_QTY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.BASE_CALL_QTY` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-HIGH-VOL-PUT-QTY-MULTIPLIER` | HIGH_VOL_PUT_QTY_MULTIPLIER 설정값 | `2` 계약 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.HIGH_VOL_PUT_QTY_MULTIPLIER` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-NORMAL-PUT-QTY-MULTIPLIER` | NORMAL_PUT_QTY_MULTIPLIER 설정값 | `1.5` 계약 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.NORMAL_PUT_QTY_MULTIPLIER` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-TAKE-PROFIT-RETAIN-RATIO` | TAKE_PROFIT_RETAIN_RATIO 설정값 | `0.85` 비율 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.TAKE_PROFIT_RETAIN_RATIO` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MACRO-HEDGE-MARGIN-LIMIT` | MACRO_HEDGE_MARGIN_LIMIT 설정값 | `0.85` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MACRO_HEDGE_MARGIN_LIMIT` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-EXPIRY-HOLD-DTE-CUTOFF` | EXPIRY_HOLD_DTE_CUTOFF 설정값 | `4` 거래일 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.EXPIRY_HOLD_DTE_CUTOFF` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MACRO-HEDGE-SCALE-MULTIPLIER` | MACRO_HEDGE_SCALE_MULTIPLIER 설정값 | `1.5` 승수 | MEASURED_LATER | `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MACRO_HEDGE_SCALE_MULTIPLIER` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S9-ENABLED` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.enabled` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-PAIR-QUANTITY` | 한 쌍의 계약 수 | `1` 계약 | USER | `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.pair_quantity` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-OPENING-SHOCK-THRESHOLD` | 다음 날 시초가 변동 기준 | `0.01` 값 | USER | `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.opening_shock_threshold` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ENTRY-TIME` | 진입을 평가하는 시각 | `15:10` KST | CHATGPT_DEFAULT | `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.ENTRY_TIME` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-TRAILING-PROFIT-GIVEBACK` | TRAILING_PROFIT_GIVEBACK 설정값 | `0.30` 값 | UNKNOWN | `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.TRAILING_PROFIT_GIVEBACK` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `GLOBAL-CONFIGURED-CAPITAL-KRW` | configured_capital_krw 설정값 | `50000000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:account.configured_capital_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `2500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:account.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-TOTAL-LOSS-KRW` | 최대 손실 한도 | `2500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:account.max_total_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-MARGIN-UTILIZATION-RATIO` | 증거금 사용 한도 | `0.50` 비율 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:account.max_margin_utilization_ratio` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW` | max_concurrent_risk_budget_krw 설정값 | `2500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:account.max_concurrent_risk_budget_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69` | 최대 옵션 매수금액 | `500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-LOSS-KRW` | 최대 손실 | `500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `2` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `S1-ENABLED-OPTION-HEDGE-RISK-V1-72` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-MAX-LOSS-KRW` | 최대 손실 | `500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `2` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S2-ENABLED-OPTION-HEDGE-RISK-V1-76` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-LOSS-KRW` | 최대 손실 | `500000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `1` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S3-ENABLED-OPTION-HEDGE-RISK-V1-80` | enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `0` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-MAX-LOSS-KRW` | 최대 손실 | `0` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `0` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S4-ENABLED-OPTION-HEDGE-RISK-V1-84` | enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `0` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-MAX-LOSS-KRW` | 최대 손실 | `0` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `0` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S5-ENABLED-OPTION-HEDGE-RISK-V1-88` | enabled 설정값 | `false` 값 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `0` KRW | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MAX-LOSS-KRW` | 최대 손실 | `0` KRW | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `0` 값 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S6-ENABLED-OPTION-HEDGE-RISK-V1-92` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-MAX-LOSS-KRW` | 최대 손실 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `1` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-ENABLED-OPTION-HEDGE-RISK-V1-96` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-MAX-LOSS-KRW` | 최대 손실 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `1` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S8-ENABLED-OPTION-HEDGE-RISK-V1-100` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MAX-LOSS-KRW` | 최대 손실 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S8 고정 매트릭스 및 S8 관련 회�� + 전체 pytest | Y |
| `S8-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `1` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S9-ENABLED-OPTION-HEDGE-RISK-V1-104` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.enabled` | B | 운영 설정 파일(activation_mode 확인 필요) | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-MAX-GROSS-PREMIUM-OUTLAY-KRW` | 최대 옵션 매수금액 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_gross_premium_outlay_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-MAX-LOSS-KRW` | 최대 손실 | `250000` KRW | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_loss_krw` | A | 운영 설정 파일(activation_mode 확인 필요) | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-MAX-CONCURRENT-POSITIONS` | 동시 보유 수 | `1` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_concurrent_positions` | A | 운영 설정 파일(activation_mode 확인 필요) | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `GLOBAL-REQUIRE-AUTHORITATIVE-OPTION-MASTER` | require_authoritative_option_master 설정값 | `true` 값 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.require_authoritative_option_master` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-REQUIRE-FRESH-AUTHORITATIVE-QUOTE` | require_fresh_authoritative_quote 설정값 | `true` 값 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.require_fresh_authoritative_quote` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-REQUIRE-CONTRACT-MULTIPLIER-MATCH` | require_contract_multiplier_match 설정값 | `true` 승수 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.require_contract_multiplier_match` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-BID-ASK-SPREAD-RATIO` | max_bid_ask_spread_ratio 설정값 | `0.20` 비율 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.max_bid_ask_spread_ratio` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-QUOTE-AGE-SECONDS` | 허용 호가 지연 | `5` 초 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.max_quote_age_seconds` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ESTIMATED-SLIPPAGE-TICKS-PER-LEG` | estimated_slippage_ticks_per_leg 설정값 | `1` 틱 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.estimated_slippage_ticks_per_leg` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-FAIL-CLOSED-ON-MISSING-IDENTITY-QUOTE-OR-RISK-CALCULATION` | fail_closed_on_missing_identity_quote_or_risk_calculation 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/risk/option-hedge-risk.v1.json:execution_constraints.fail_closed_on_missing_identity_quote_or_risk_calculation` | A | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-ALLOW-LIVE-ORDERS` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/risk/option-hedge-risk.v1.json:execution_constraints.allow_live_orders` | C | 운영 설정 파일(activation_mode 확인 필요) | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPERATIONAL-CONFIG-MUTATED` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:operational_config_mutated` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-CAPITAL-KRW` | 계좌 자본 | `null` KRW | UNKNOWN | `config/validation_only/a13_assumptions_20261206.yaml:account_risk.capital_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118` | 최대 손실 | `null` KRW | UNKNOWN | `config/validation_only/a13_assumptions_20261206.yaml:account_risk.max_loss_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-DAILY-RISK-KRW` | 일일 위험 한도 | `null` KRW | UNKNOWN | `config/validation_only/a13_assumptions_20261206.yaml:account_risk.daily_risk_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-WEEKLY-RISK-KRW` | 주간 위험 한도 | `null` KRW | UNKNOWN | `config/validation_only/a13_assumptions_20261206.yaml:account_risk.weekly_risk_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-CONCURRENT-RISK-KRW` | 동시 위험 한도 | `null` KRW | UNKNOWN | `config/validation_only/a13_assumptions_20261206.yaml:account_risk.concurrent_risk_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `S1-FEE-KRW` | 수수료 | `null` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S1.fee_krw` | C | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | N |
| `S2-FEE-KRW-PER-LEG` | 레그당 수수료 | `1000` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S2.fee_krw_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S2.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-TICKS` | slippage_ticks 설정값 | `1` 틱 | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S2.slippage_ticks` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S3-FEE-KRW` | 수수료 | `null` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S3.fee_krw` | C | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S4-FEE-KRW` | 수수료 | `null` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S4.fee_krw` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S5-FEE-KRW` | 수수료 | `null` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S5.fee_krw` | C | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S6-SLIPPAGE-INCLUDED` | slippage_included 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S6.slippage_included` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MARGIN-INCLUDED` | margin_included 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S6.margin_included` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-FEE-KRW` | 수수료 | `null` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S7.fee_krw` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S8-FEE-KRW` | 수수료 | `null` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S8.fee_krw` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S9-FEE-KRW-PER-CONTRACT` | fee_krw_per_contract 설정값 | `0` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S9.fee_krw_per_contract` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ALTERNATE-TEST-FIXTURE-FEE-KRW-PER-CONTRACT` | alternate_test_fixture_fee_krw_per_contract 설정값 | `125` KRW | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S9.alternate_test_fixture_fee_krw_per_contract` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S1-PROVISIONAL-BASE-QTY-PER-LEG` | provisional_base_qty_per_leg 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_base_qty_per_leg` | A | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-PROVISIONAL-SHORT-STEP-PT` | provisional_short_step_pt 설정값 | `2.5` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_short_step_pt` | B | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-PROVISIONAL-SHORT-OFFSET-PT` | provisional_short_offset_pt 설정값 | `7.5` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_short_offset_pt` | B | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-PROVISIONAL-TOTAL-SHORT-CAP` | provisional_total_short_cap 설정값 | `10` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_total_short_cap` | B | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-HEDGE-TRIGGER-DISTANCE-PT` | hedge_trigger_distance_pt 설정값 | `null` 값 | UNKNOWN | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.hedge_trigger_distance_pt` | B | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S3-ENTRY-ABS-Z` | 진입 Z 기준 | `2.0` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.entry_abs_z` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-VALIDATION-CONVERGENCE-EXIT-ABS-Z` | 합성 모델의 평균 회귀 청산 기준 | `0.5` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.convergence_exit_abs_z` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-STOP-ABS-Z` | 손절 Z 기준 | `3.5` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.stop_abs_z` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-VALIDATION-MAX-HOLD-MINUTES` | 최대 보유 시간 | `60` 분 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.max_hold_minutes` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S4-ACTIVE-VOL` | active_vol 설정값 | `20` 값 | MEASURED_LATER | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.active_vol` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-BASE-VOL` | base_vol 설정값 | `15` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.base_vol` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-DELTA` | current_delta 설정값 | `1000000` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.current_delta` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-GAMMA` | current_gamma 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.current_gamma` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-THETA` | current_theta 설정값 | `-0.5` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.current_theta` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PREMIUM-SPENT-KRW` | premium_spent_krw 설정값 | `15000` KRW | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.premium_spent_krw` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-MAX-HEDGE-QTY` | max_hedge_qty 설정값 | `2` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S4.max_hedge_qty` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S6-FIRST-RANK` | first_rank 설정값 | `5` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S6.first_rank` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-QUANTITY-PER-LEG` | quantity_per_leg 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S6.quantity_per_leg` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-PAIR-MAX-LOSS-RESERVE-KRW` | pair_max_loss_reserve_krw 설정값 | `607266` KRW | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S6.pair_max_loss_reserve_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S7-QUANTITY-PER-LEG` | quantity_per_leg 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S7.quantity_per_leg` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-TRAILING-RETAIN-RATIO` | trailing_retain_ratio 설정값 | `0.8` 비율 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S7.trailing_retain_ratio` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-SYNTHETIC-BUDGET-KRW` | synthetic_budget_krw 설정값 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S7.synthetic_budget_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S8-NORMAL-CALL-QTY` | normal_call_qty 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.normal_call_qty` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-NORMAL-PUT-QTY` | normal_put_qty 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.normal_put_qty` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-HIGH-VOL-CALL-QTY` | high_vol_call_qty 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.high_vol_call_qty` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-HIGH-VOL-PUT-QTY` | high_vol_put_qty 설정값 | `2` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.high_vol_put_qty` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-TRAILING-RETAIN-RATIO` | trailing_retain_ratio 설정값 | `0.85` 비율 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.trailing_retain_ratio` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-DTE-ENTRY-MINIMUM` | dte_entry_minimum 설정값 | `10` 거래일 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.dte_entry_minimum` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-SYNTHETIC-BUDGET-KRW` | synthetic_budget_krw 설정값 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.synthetic_budget_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S9-ENTRY-TIME-KST` | 진입 평가 시각 | `15:00:00` KST | USER | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.entry_time_kst` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-OPENING-MOVE-THRESHOLD` | opening_move_threshold 설정값 | `0.01` 값 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.opening_move_threshold` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-TIMEOUT-MINUTES` | timeout_minutes 설정값 | `5` 분 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.timeout_minutes` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-POST-CANCEL-WAIT-MINUTES` | post_cancel_wait_minutes 설정값 | `5` 분 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.post_cancel_wait_minutes` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-QUANTITY-PER-LEG` | quantity_per_leg 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.quantity_per_leg` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MAX-LOSS-RESERVE-KRW` | max_loss_reserve_krw 설정값 | `1040500` KRW | CHATGPT_DEFAULT | `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S9.max_loss_reserve_krw` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S4-ENABLED-A14-S4-S5-QUANT-POLICY-BASELINE-20261207-170` | enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.enabled` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-SHARED-RUNTIME-ENABLED` | shared_runtime_enabled 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.shared_runtime_enabled` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRODUCTION-RUNTIME-ENABLED` | production_runtime_enabled 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.production_runtime_enabled` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-REAL-VTS-ENABLED` | real_vts_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.real_vts_enabled` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-LIVE-ENABLED` | live_enabled 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.live_enabled` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-ORDERS-ENABLED` | orders_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.orders_enabled` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-MAX-HEDGE-LOTS` | max_hedge_lots 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.max_hedge_lots` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-REQUIRES-AUTHORITATIVE-GREEKS-AND-CONTRACT-IDENTITY-FOR-NON-SYNTHETIC-US` | requires_authoritative_greeks_and_contract_identity_for_non_synthetic_use 설정값 | `true` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s4.requires_authoritative_greeks_and_contract_identity_for_non_synthetic_use` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S5-PRODUCTION-ENTRY-APPROVED` | production_entry_approved 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.production_entry_approved` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-MIN-GAP-POINTS` | min_gap_points 설정값 | `1.0` 포인트 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D2.min_gap_points` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-GAP-BOUNDARY-INCLUSIVE` | gap_boundary_inclusive 설정값 | `true` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D2.gap_boundary_inclusive` | C | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-ADVERSE-REVERSAL-POINTS` | adverse_reversal_points 설정값 | `0.5` 포인트 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D3.adverse_reversal_points` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-CONSECUTIVE-CONFIRMATIONS` | consecutive_confirmations 설정값 | `2` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D3.consecutive_confirmations` | C | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-ADVANCE-POINTS` | advance_points 설정값 | `1.0` 포인트 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D3.advance_points` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-HEDGE-ONLY-BEFORE-ADVANCE` | hedge_only_before_advance 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D3.hedge_only_before_advance` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-HEDGE-QUANTITY` | hedge_quantity 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D3.hedge_quantity` | A | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-STOP-LOSS-FROM-ENTRY-PREMIUM-PCT` | stop_loss_from_entry_premium_pct 설정값 | `25` % | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D4.stop_loss_from_entry_premium_pct` | A | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-TAKE-PROFIT-FROM-ENTRY-PREMIUM-PCT` | take_profit_from_entry_premium_pct 설정값 | `50` % | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D4.take_profit_from_entry_premium_pct` | A | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-TRAILING-ACTIVATION-PROFIT-PCT` | trailing_activation_profit_pct 설정값 | `30` % | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D4.trailing_activation_profit_pct` | C | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-DAILY-WHIPSAW-LIMIT` | daily_whipsaw_limit 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D5.daily_whipsaw_limit` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-SAME-GAP-EPISODE-REENTRY` | same_gap_episode_reentry 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D5.same_gap_episode_reentry` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-OPENING-OBSERVATION-WINDOW-MINUTES` | opening_observation_window_minutes 설정값 | `30` 분 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D6.opening_observation_window_minutes` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-INTRADAY-OBSERVATION-WINDOW-MINUTES` | intraday_observation_window_minutes 설정값 | `30` 분 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D6.intraday_observation_window_minutes` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-OVERNIGHT-CARRY` | overnight_carry 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D6.overnight_carry` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-QUOTE-MAX-AGE-SECONDS` | 최대 호가 경과 시간 | `2` 초 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D7.quote_max_age_seconds` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-MAX-SPREAD-TO-MID-PCT` | 중간값 대비 최대 스프레드 | `10` % | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D7.max_spread_to_mid_pct` | C | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-REQUIRE-TOP-OF-BOOK-QUANTITY-AT-LEAST-ORDER-QUANTITY` | require_top_of_book_quantity_at_least_order_quantity 설정값 | `true` 계약 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D7.require_top_of_book_quantity_at_least_order_quantity` | A | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-BUY-PRICE-BASIS` | buy_price_basis 설정값 | `ASK` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D7.buy_price_basis` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-SELL-PRICE-BASIS` | sell_price_basis 설정값 | `BID` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D7.sell_price_basis` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-MIDPOINT-FILL-ALLOWED` | midpoint_fill_allowed 설정값 | `false` 포인트 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D7.midpoint_fill_allowed` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-BLIND-RETRY` | blind_retry 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D8.blind_retry` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-NEW-ENTRY-BEFORE-RECONCILIATION` | new_entry_before_reconciliation 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D8.new_entry_before_reconciliation` | B | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S5-RESUME-ONLY-AFTER-AUTHORITATIVE-FLAT-OR-RECONCILED-POSITIONS` | resume_only_after_authoritative_flat_or_reconciled_positions 설정값 | `true` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:s5.D8.resume_only_after_authoritative_flat_or_reconciled_positions` | C | 검증 전용 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S4-ACCOUNT-CAPITAL-KRW` | account_capital_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:global_risk_overlay.account_capital_krw` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-ACCOUNT-RISK-LIMITS-KRW` | account_risk_limits_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:global_risk_overlay.account_risk_limits_krw` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-OPERATIONAL-CONFIG-MUTATED` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:global_risk_overlay.operational_config_mutated` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-LIVE-ACCOUNT` | live_account 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:authorization_boundary.live_account` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-LIVE-ORDERS` | live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json:authorization_boundary.live_orders` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-MODEL-STATUS` | fee_model_status 설정값 | `NOT_DEFINED_BY_S09_DATASET_GENERATION` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:fee_model_status` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-213` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-214` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/expiry/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-218` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-MODEL-STATUS-RISK-PROFILE-219` | fee_model_status 설정값 | `NOT_DEFINED_BY_S09_DATASET_GENERATION` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:fee_model_status` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-220` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-221` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-222` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-223` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-224` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-225` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-226` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-227` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/stop/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-228` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-MODEL-STATUS-RISK-PROFILE-229` | fee_model_status 설정값 | `NOT_DEFINED_BY_S09_DATASET_GENERATION` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:fee_model_status` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-230` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-231` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-232` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-233` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-234` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-235` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-236` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-237` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s09_s8_exit_scenarios/trailing/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-238` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-MODEL-STATUS-RISK-PROFILE-239` | fee_model_status 설정값 | `NOT_DEFINED_BY_S09_DATASET_GENERATION` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:fee_model_status` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-240` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-241` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; No.1397 600-second TIMEOUT_10M plus terminal CANCELLED; max 3 retries per leg; 3-trading-day window with third-day 15:00:00 KST cutoff.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-242` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-243` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-244` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-245` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-246` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-247` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_exhausted/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-248` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-MODEL-STATUS-RISK-PROFILE-249` | fee_model_status 설정값 | `NOT_DEFINED_BY_S09_DATASET_GENERATION` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:fee_model_status` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-250` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-251` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; No.1397 600-second TIMEOUT_10M plus terminal CANCELLED; max 3 retries per leg; 3-trading-day window with third-day 15:00:00 KST cutoff.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-252` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-253` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-254` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-255` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-256` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-257` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/retry_success/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-258` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-MODEL-STATUS-RISK-PROFILE-259` | fee_model_status 설정값 | `NOT_DEFINED_BY_S09_DATASET_GENERATION` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:fee_model_status` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-260` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-261` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; No.1397 600-second TIMEOUT_10M plus terminal CANCELLED; max 3 retries per leg; 3-trading-day window with third-day 15:00:00 KST cutoff.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-262` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-263` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-264` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-265` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | ��증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-266` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-267` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s11b_s8_retry/third_day_cutoff/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `GLOBAL-KIS-API-ALLOWED` | kis_api_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:kis_api_allowed` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIVE-OR-REAL-ACCOUNT-ALLOWED` | live_or_real_account_allowed 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:live_or_real_account_allowed` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ORDERS-ALLOWED` | orders_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:orders_allowed` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RISK-LIMITS` | risk_limits 설정값 | `null` 값 | UNKNOWN | `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:risk_limits` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-MANIFEST-274` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXECUTION-ENABLED` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:execution_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXPIRY-IS-AUTHORITATIVE` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:expiry_is_authoritative` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-MANIFEST-277` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RISK-PROFILE-PATH` | risk_profile_path 설정값 | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:risk_profile_path` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RISK-PROFILE-SHA256` | risk_profile_sha256 설정값 | `f73caf9b1a0c8b476d906fcb3d2307502bec408568d1c15da8ce936fd17e248d` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:risk_profile_sha256` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-MANIFEST-280` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SIGNAL-GENERATION-ONLY` | signal_generation_only 설정값 | `true` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json:signal_generation_only` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-RISK-PROFILE-282` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXECUTION-ENABLED-RISK-PROFILE-283` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:execution_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXPIRY-IS-AUTHORITATIVE-RISK-PROFILE-284` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:expiry_is_authoritative` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-DTE-GATE-TEST-VALUE` | dte_gate_test_value 설정값 | `10.0` 거래일 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:limits.dte_gate_test_value` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-QUANTITY-PER-CROSSING` | quantity_per_crossing 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:limits.quantity_per_crossing` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-287` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:operational_config_mutated` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-RISK-PROFILE-288` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-RISK-PROFILE-289` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SIGNAL-GENERATION-ONLY-RISK-PROFILE-290` | signal_generation_only 설정값 | `true` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json:signal_generation_only` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SIGNAL-GENERATION-ONLY-MANIFEST-291` | signal_generation_only 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:signal_generation_only` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-MANIFEST-292` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-MANIFEST-293` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXECUTION-ENABLED-MANIFEST-294` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:execution_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ORDERS-ALLOWED-MANIFEST-295` | orders_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:orders_allowed` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-MANIFEST-296` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-TARGET-KIS-MASTER-SHA256` | target_kis_master_sha256 설정값 | `96912b73fcf0fa549cb67cd03299b13afcbaaf229d5c03fdafefa1b5646aaf9e` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:target_kis_master_sha256` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S1-STRIKE` | strike 설정값 | `887.50` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:scenario_contract_mapping.S1_SHORT_CALL_887_5.strike` | B | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | N |
| `GLOBAL-OBSERVED-OPEN-RECEIVED-AT` | observed_open_received_at 설정값 | `2026-10-21T00:00:30.582860+00:00` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:underlying_reference.observed_open_received_at` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-UNDERLYING-PRICE` | underlying_price 설정값 | `876.54` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:signal_observation.underlying_price` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RECEIVED-AT` | received_at 설정값 | `2026-10-21T00:01:14.429652+00:00` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:signal_observation.received_at` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SIGNAL-TO-ORDERBOOK-RECEIVED-LAG-MS` | signal_to_orderbook_received_lag_ms 설정값 | `1676` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:signal_observation.signal_to_orderbook_received_lag_ms` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-AGE-SECONDS` | max_age_seconds 설정값 | `600` 초 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:freshness_policy.max_age_seconds` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-FRESHNESS-ELIGIBLE` | production_freshness_eligible 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:freshness_policy.production_freshness_eligible` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ACTUAL-TRADE-PRICE-AVAILABLE` | actual_trade_price_available 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:synthetic_mark_profile.actual_trade_price_available` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VALIDATION-ONLY-NON-AUTHORITATIVE-RUNTIME-PROFILE` | validation_only_non_authoritative_runtime_profile 설정값 | `true` KST | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:multiplier_profile.validation_only_non_authoritative_runtime_profile` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-MANIFEST-307` | production_runtime_eligible 설정값 | `false` KST | MEASURED_LATER | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:multiplier_profile.production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-0` | limitations[0] 설정값 | `The underlying reference point 880.0 is derived from the observed 878.83 open using the KIS probe's nearest-listed-strike selection rule.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:limitations[0]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-1` | limitations[1] 설정값 | `The 876.54 index event and 887.5 CALL order book are preserved KIS VTS observations from 2026-10-21; this is historical offline replay only.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:limitations[1]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-2` | limitations[2] 설정값 | `H0IOASP0 observed_hour is retained as an unverified candidate; validation freshness uses collector received_at only.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:limitations[2]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-3` | limitations[3] 설정값 | `No option trade price was present in the H0IOASP0 record; the mark price is a synthetic midpoint, not an observed trade or fill.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:limitations[3]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-4` | limitations[4] 설정값 | `Only the S1 short CALL 887.5 proposal is covered. Base strangle legs and other contracts remain outside this scenario.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:limitations[4]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-5` | limitations[5] 설정값 | `S1 2.5-point step and 7.5-point offset are exercised as validation inputs; this does not approve production strategy policy.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_observed_s1_call_alignment/manifest.json:limitations[5]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-MANIFEST-314` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ANCHOR-TIME` | anchor_time 설정값 | `2026-11-06T10:00:00+09:00` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:anchor_time` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXECUTION-ENABLED-MANIFEST-316` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:execution_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-2-MANIFEST-317` | limitations[2] 설정값 | `The 0.01 ladder spacing is a test-only structural assumption and is not an authoritative exchange tick-size claim.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:limitations[2]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-3-MANIFEST-318` | limitations[3] 설정값 | `Only B01611885 and B01611887 have preserved last-price anchors; the three no-anchor contracts remain UNAVAILABLE.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:limitations[3]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ORDERS-ALLOWED-MANIFEST-319` | orders_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:orders_allowed` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-MANIFEST-320` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-QUANTITY-PROFILE-0` | quantity_profile[0] 설정값 | `3` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:quantity_profile[0]` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-QUANTITY-PROFILE-1` | quantity_profile[1] 설정값 | `5` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:quantity_profile[1]` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-QUANTITY-PROFILE-2` | quantity_profile[2] 설정값 | `2` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:quantity_profile[2]` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-QUANTITY-PROFILE-3` | quantity_profile[3] 설정값 | `4` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:quantity_profile[3]` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-QUANTITY-PROFILE-4` | quantity_profile[4] 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:quantity_profile[4]` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-MANIFEST-326` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-TARGET-KIS-MASTER-SHA256-MANIFEST-327` | target_kis_master_sha256 설정값 | `96912b73fcf0fa549cb67cd03299b13afcbaaf229d5c03fdafefa1b5646aaf9e` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:target_kis_master_sha256` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-TEST-ONLY-PRICE-STEP` | test_only_price_step 설정값 | `0.01` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_orderbook_supplement/manifest.json:test_only_price_step` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-MANIFEST-329` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ANCHOR-TIME-MANIFEST-330` | anchor_time 설정값 | `2026-11-06T10:00:00+09:00` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:anchor_time` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXECUTION-ENABLED-MANIFEST-331` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:execution_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-FRESHNESS-MAX-AGE-SECONDS` | freshness_max_age_seconds 설정값 | `600` 초 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:freshness_max_age_seconds` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LIMITATIONS-4-MANIFEST-333` | limitations[4] 설정값 | `The S15a strike-scale mismatch is not corrected by this dataset.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:limitations[4]` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ORDERS-ALLOWED-MANIFEST-334` | orders_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:orders_allowed` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-MANIFEST-335` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-MANIFEST-336` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SYNTHETIC-SPREAD-HALF-BPS` | synthetic_spread_half_bps 설정값 | `50` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:synthetic_spread_half_bps` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-TARGET-KIS-MASTER-SHA256-MANIFEST-338` | target_kis_master_sha256 설정값 | `96912b73fcf0fa549cb67cd03299b13afcbaaf229d5c03fdafefa1b5646aaf9e` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s15b_option_quote_supplement/manifest.json:target_kis_master_sha256` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S9-ACCOUNT-BALANCE-MARGIN-API-ALLOWED` | account_balance_margin_api_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:account_balance_margin_api_allowed` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ACCOUNT-RISK-LIMITS` | account_risk_limits 설정값 | `null` 값 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:account_risk_limits` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-D4-DECISION-TIME` | d4_decision_time 설정값 | `11:00:00 Asia/Seoul` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.d4_decision_time` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ENTRY-ROLE` | entry_role 설정값 | `S1_SHORT_PUT_LINKED_OTM_LONG_PUT_ONLY` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.entry_role` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-FALLBACK-RANK` | fallback_rank 설정값 | `3` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.fallback_rank` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-PER-LOT-STOP-RATIO` | per_lot_stop_ratio 설정값 | `0.5` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.per_lot_stop_ratio` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-PRIMARY-RANK` | primary_rank 설정값 | `4` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.primary_rank` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RANK4-CANCEL-REQUEST-TIMEOUT-MINUTES` | rank4_cancel_request_timeout_minutes 설정값 | `30` 분 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.rank4_cancel_request_timeout_minutes` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-SAME-EXPIRY-EXIT-PRIORITY-0` | same_expiry_exit_priority[0] 설정값 | `S1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.same_expiry_exit_priority[0]` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-SAME-EXPIRY-EXIT-PRIORITY-1` | same_expiry_exit_priority[1] 설정값 | `S9` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.same_expiry_exit_priority[1]` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-SAME-INSTRUMENT-REBUY-MAX-RATIO` | same_instrument_rebuy_max_ratio 설정값 | `1.3` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:approved_policy_scope.same_instrument_rebuy_max_ratio` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-KIS-API-ALLOWED` | kis_api_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:kis_api_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-INITIAL-PRICE` | initial_price 설정값 | `null` 값 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:limit_order_policy.initial_price` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-REPRICE-INTERVAL` | reprice_interval 설정값 | `null` 값 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:limit_order_policy.reprice_interval` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-LIVE-OR-REAL-ACCOUNT-ALLOWED` | live_or_real_account_allowed 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:live_or_real_account_allowed` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MIN-VOLUME-RUNTIME` | min_volume_runtime 설정값 | `null` KST | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:min_volume_runtime` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ORDERS-ALLOWED` | orders_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:orders_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-PRODUCTION-RUNTIME-ELIGIBLE` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-QUANTITY-ROUNDING-POLICY` | quantity_rounding_policy 설정값 | `null` 계약 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:quantity_rounding_policy` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RETRY-COUNT` | retry_count 설정값 | `null` 값 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:rank3_retry.retry_count` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RETRY-INTERVAL-SECONDS` | retry_interval_seconds 설정값 | `null` 초 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:rank3_retry.retry_interval_seconds` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-REAL-VTS-ALLOWED` | real_vts_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:real_vts_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-CUMULATIVE-TOP5-DEPTH-MIN-EACH-SIDE` | cumulative_top5_depth_min_each_side 설정값 | `4` 값 | MEASURED_LATER | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:research_only_candidates.cumulative_top5_depth_min_each_side` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MIN-VOLUME-CONTRACTS-PER-DAY` | min_volume_contracts_per_day 설정값 | `10` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:research_only_candidates.min_volume_contracts_per_day` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RANK3-RELATIVE-SPREAD-MAX-PCT` | rank3_relative_spread_max_pct 설정값 | `15` % | MEASURED_LATER | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:research_only_candidates.rank3_relative_spread_max_pct` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RANK4-RELATIVE-SPREAD-MAX-PCT` | rank4_relative_spread_max_pct 설정값 | `10` % | MEASURED_LATER | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:research_only_candidates.rank4_relative_spread_max_pct` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RUNTIME-ELIGIBLE` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:runtime_eligible` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S1-S1-PUT-LINK-RATIO` | s1_put_link_ratio 설정값 | `null` 비율 | UNKNOWN | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:s1_put_link_ratio` | B | 검증 전용 | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | N |
| `S9-DTE7-ROLLOVER-AS-ACTIVE-EXIT` | dte7_rollover_as_active_exit 설정값 | `false` 거래일 | MEASURED_LATER | `config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json:superseded_policy.dte7_rollover_as_active_exit` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S7-ALLOW-LIVE-ORDERS` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:allow_live_orders` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HEADROOM-RATIO` | headroom_ratio 설정값 | `1.25` 비율 | MEASURED_LATER | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:budget_derivation.headroom_ratio` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-EXPIRY-IS-AUTHORITATIVE` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:expiry_is_authoritative` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-INCLUDED-IN-PREMIUM-CAP` | included_in_premium_cap 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:fees.included_in_premium_cap` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROSS-PREMIUM-KRW` | max_concurrent_gross_premium_krw 설정값 | `2625000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_concurrent_gross_premium_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-374` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROUP-GROSS-PREMIUM-KRW` | max_group_gross_premium_krw 설정값 | `1312500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_group_gross_premium_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-376` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-CONFIG-MUTATED` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-PRODUCTION-RUNTIME-ELIGIBLE` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-380` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-381` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-382` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-383` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RISK-CHECKS-ENABLED` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RUNTIME-ELIGIBLE` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s05_1_s7_v2/risk_profile.json:runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-ALLOW-LIVE-ORDERS-RISK-PROFILE-386` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:allow_live_orders` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HEADROOM-RATIO-RISK-PROFILE-387` | headroom_ratio 설정값 | `1.25` 비율 | MEASURED_LATER | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:budget_derivation.headroom_ratio` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-EXPIRY-IS-AUTHORITATIVE-RISK-PROFILE-388` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:expiry_is_authoritative` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-389` | included_in_premium_cap 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:fees.included_in_premium_cap` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROSS-PREMIUM-KRW-RISK-PROFILE-390` | max_concurrent_gross_premium_krw 설정값 | `2625000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_concurrent_gross_premium_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-391` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-392` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROUP-GROSS-PREMIUM-KRW-RISK-PROFILE-393` | max_group_gross_premium_krw 설정값 | `1312500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_group_gross_premium_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-394` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-395` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-396` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-PRODUCTION-RUNTIME-ELIGIBLE-RISK-PROFILE-397` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-398` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-399` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-400` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-401` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RISK-CHECKS-ENABLED-RISK-PROFILE-402` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RUNTIME-ELIGIBLE-RISK-PROFILE-403` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json:runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-RISK-PROFILE-404` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-HEADROOM-RATIO` | headroom_ratio 설정값 | `1.25` 비율 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:budget_derivation.headroom_ratio` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXPIRY-IS-AUTHORITATIVE-RISK-PROFILE-406` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:expiry_is_authoritative` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-INCLUDED-IN-PREMIUM-CAP` | included_in_premium_cap 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:fees.included_in_premium_cap` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-CONCURRENT-GROSS-PREMIUM-KRW` | max_concurrent_gross_premium_krw 설정값 | `2625000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_concurrent_gross_premium_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-CONCURRENT-GROUPS` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_concurrent_groups` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-410` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_gross_premium_outlay_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-GROUP-GROSS-PREMIUM-KRW` | max_group_gross_premium_krw 설정값 | `1312500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_group_gross_premium_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-LOSS-KRW-RISK-PROFILE-412` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:max_loss_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-413` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:operational_config_mutated` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPERATIONAL-REFERENCE-LIMIT-KRW` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:operational_reference_limit_krw` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-RISK-PROFILE-415` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-416` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-417` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-418` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-419` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `GLOBAL-RACE-FILL-ENABLED` | race_fill_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:race_fill_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RISK-CHECKS-ENABLED` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-RISK-PROFILE-422` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/cancel_at_1500/risk_profile.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ALLOW-LIVE-ORDERS-RISK-PROFILE-423` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:allow_live_orders` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-HEADROOM-RATIO-RISK-PROFILE-424` | headroom_ratio 설정값 | `1.25` 비율 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:budget_derivation.headroom_ratio` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-EXPIRY-IS-AUTHORITATIVE-RISK-PROFILE-425` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:expiry_is_authoritative` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-426` | included_in_premium_cap 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:fees.included_in_premium_cap` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-CONCURRENT-GROSS-PREMIUM-KRW-RISK-PROFILE-427` | max_concurrent_gross_premium_krw 설정값 | `2625000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_concurrent_gross_premium_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-CONCURRENT-GROUPS-RISK-PROFILE-428` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_concurrent_groups` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-429` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_gross_premium_outlay_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-GROUP-GROSS-PREMIUM-KRW-RISK-PROFILE-430` | max_group_gross_premium_krw 설정값 | `1312500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_group_gross_premium_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-LOSS-KRW-RISK-PROFILE-431` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:max_loss_krw` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-432` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:operational_config_mutated` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-433` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:operational_reference_limit_krw` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-PRODUCTION-RUNTIME-ELIGIBLE-RISK-PROFILE-434` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-435` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-436` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-437` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-438` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `GLOBAL-RACE-FILL-ENABLED-RISK-PROFILE-439` | race_fill_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:race_fill_enabled` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RISK-CHECKS-ENABLED-RISK-PROFILE-440` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-RUNTIME-ELIGIBLE-RISK-PROFILE-441` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s06_3_u17_natural_signal/fill_before_1500_cancel/risk_profile.json:runtime_eligible` | B | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S7-ALLOW-LIVE-ORDERS-RISK-PROFILE-442` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:allow_live_orders` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HEADROOM-RATIO-RISK-PROFILE-443` | headroom_ratio 설정값 | `1.25` 비율 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:budget_derivation.headroom_ratio` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-EXPIRY-IS-AUTHORITATIVE-RISK-PROFILE-444` | expiry_is_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:expiry_is_authoritative` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-DERIVATIVES-TRANSACTION-TAX-RATE` | derivatives_transaction_tax_rate 설정값 | `0` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.derivatives_transaction_tax_rate` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-EXCHANGE-RATE-MIDDLE-PRICE-TIER` | exchange_rate_middle_price_tier 설정값 | `0.00012654` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.exchange_rate_middle_price_tier` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HIGH-PRICE-EXCHANGE-FEE-KRW-PER-CONTRACT` | high_price_exchange_fee_krw_per_contract 설정값 | `78` KRW | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.high_price_exchange_fee_krw_per_contract` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HIGH-PRICE-THRESHOLD-POINTS` | high_price_threshold_points 설정값 | `2.47` 포인트 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.high_price_threshold_points` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-449` | included_in_premium_cap 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.included_in_premium_cap` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-LOW-PRICE-EXCHANGE-FEE-KRW-PER-CONTRACT` | low_price_exchange_fee_krw_per_contract 설정값 | `13` KRW | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.low_price_exchange_fee_krw_per_contract` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-LOW-PRICE-THRESHOLD-POINTS` | low_price_threshold_points 설정값 | `0.42` 포인트 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.low_price_threshold_points` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MIDDLE-PRICE-TOTAL-RATE-AT-LEAST-10M` | middle_price_total_rate_at_least_10m 설정값 | `0.00295554` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.middle_price_total_rate_at_least_10m` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MIDDLE-PRICE-TOTAL-RATE-BELOW-10M` | middle_price_total_rate_below_10m 설정값 | `0.00395554` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fee_model.middle_price_total_rate_below_10m` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-DERIVATIVES-TRANSACTION-TAX-RATE-RISK-PROFILE-454` | derivatives_transaction_tax_rate 설정값 | `0` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.derivatives_transaction_tax_rate` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-EXCHANGE-RATE-MIDDLE-PRICE-TIER-RISK-PROFILE-455` | exchange_rate_middle_price_tier 설정값 | `0.00012654` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.exchange_rate_middle_price_tier` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HIGH-PRICE-EXCHANGE-FEE-KRW-PER-CONTRACT-RISK-PROFILE-456` | high_price_exchange_fee_krw_per_contract 설정값 | `78` KRW | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.high_price_exchange_fee_krw_per_contract` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-HIGH-PRICE-THRESHOLD-POINTS-RISK-PROFILE-457` | high_price_threshold_points 설정값 | `2.47` 포인트 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.high_price_threshold_points` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-INCLUDED-IN-PREMIUM-CAP-RISK-PROFILE-458` | included_in_premium_cap 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.included_in_premium_cap` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-LOW-PRICE-EXCHANGE-FEE-KRW-PER-CONTRACT-RISK-PROFILE-459` | low_price_exchange_fee_krw_per_contract 설정값 | `13` KRW | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.low_price_exchange_fee_krw_per_contract` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-LOW-PRICE-THRESHOLD-POINTS-RISK-PROFILE-460` | low_price_threshold_points 설정값 | `0.42` 포인트 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.low_price_threshold_points` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MIDDLE-PRICE-TOTAL-RATE-AT-LEAST-10M-RISK-PROFILE-461` | middle_price_total_rate_at_least_10m 설정값 | `0.00295554` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.middle_price_total_rate_at_least_10m` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MIDDLE-PRICE-TOTAL-RATE-BELOW-10M-RISK-PROFILE-462` | middle_price_total_rate_below_10m 설정값 | `0.00395554` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:fees.middle_price_total_rate_below_10m` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROSS-PREMIUM-KRW-RISK-PROFILE-463` | max_concurrent_gross_premium_krw 설정값 | `2625000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_concurrent_gross_premium_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-464` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-465` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROUP-GROSS-PREMIUM-KRW-RISK-PROFILE-466` | max_group_gross_premium_krw 설정값 | `1312500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_group_gross_premium_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-467` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-468` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-469` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-PRODUCTION-RUNTIME-ELIGIBLE-RISK-PROFILE-470` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-RISK-PROFILE-471` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-472` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-RISK-PROFILE-473` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-474` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:profiles.track7_weekly_insurance.operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RISK-CHECKS-ENABLED-RISK-PROFILE-475` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RUNTIME-ELIGIBLE-RISK-PROFILE-476` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-AUTHORITATIVE-WITHIN-SCENARIO` | authoritative_within_scenario 설정값 | `true` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:scenario_expiry_authority.authoritative_within_scenario` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-PRODUCTION-EXCHANGE-EXPIRY-AUTHORITATIVE` | production_exchange_expiry_authoritative 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s08_s7_fee_authority/risk_profile.json:scenario_expiry_authority.production_exchange_expiry_authoritative` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S4-PRODUCTION-ELIGIBLE` | production_eligible 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:authority.production_eligible` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-LIVE-ELIGIBLE` | live_eligible 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:authority.live_eligible` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CONTRACT-MULTIPLIER` | contract_multiplier 설정값 | `50000` 승수 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:contract_evidence.contract_multiplier` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-MULTIPLIER-SOURCE` | multiplier_source 설정값 | `KRX official Mini KOSPI200 Futures contract specification, recorded in No.638` 승수 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:contract_evidence.multiplier_source` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CONTRACT-MULTIPLIER-MINI-FUTURES-PROFILE-V2-483` | contract_multiplier 설정값 | `50000` 승수 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.contract_multiplier` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-UNIQUE-FUTURES-EVENT-TIMES` | unique_futures_event_times 설정값 | `13163` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.unique_futures_event_times` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-UNIQUE-INDEX-EVENT-TIMES` | unique_index_event_times 설정값 | `23480` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.unique_index_event_times` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-EXACT-EVENT-TIME-MATCHES` | exact_event_time_matches 설정값 | `12619` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.exact_event_time_matches` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-SOURCE-EVENT-TIME` | source_event_time 설정값 | `2026-10-08T09:00:49+09:00` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.quote_proxy.source_event_time` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-SOURCE-LAST-PRICE` | source_last_price 설정값 | `1074.16` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.quote_proxy.source_last_price` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-GENERATED-QUOTE-TIME` | generated_quote_time 설정값 | `2026-10-08T09:00:49+09:00` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.quote_proxy.generated_quote_time` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-SPREAD-WIDTH-POINTS` | spread_width_points 설정값 | `0.1` 포인트 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.quote_proxy.spread_width_points` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-GENERATION-RULE` | generation_rule 설정값 | `bid=observed_last_price-0.05; ask=observed_last_price+0.05; bid/ask depth proxy=5 each; fixture only, not an observed order book or official tick-size assertion` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.quote_proxy.generation_rule` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-OFFICIAL-TICK-SIZE-CLAIMED` | official_tick_size_claimed 설정값 | `false` 틱 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:futures_market.quote_proxy.official_tick_size_claimed` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S3-CONTRACT-MULTIPLIER` | contract_multiplier 설정값 | `50000` 승수 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.contract_multiplier` | C | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-SPREAD-STD` | spread_std 설정값 | `0.5162003002711254` 값 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.spread_std` | C | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-STR` | time_str 설정값 | `09:00:50` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.time_str` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME` | time 설정값 | `090030` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[0].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE` | futures_price 설정값 | `1074.32` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[0].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE` | index_price 설정값 | `1074.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[0].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-499` | time 설정값 | `090031` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[1].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-500` | futures_price 설정값 | `1073.86` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[1].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-501` | index_price 설정값 | `1075.04` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[1].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-502` | time 설정값 | `090032` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[2].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-503` | futures_price 설정값 | `1073.62` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[2].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-504` | index_price 설정값 | `1074.78` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[2].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-505` | time 설정값 | `090033` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[3].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-506` | futures_price 설정값 | `1073.9` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[3].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-507` | index_price 설정값 | `1074.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[3].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-508` | time 설정값 | `090034` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[4].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-509` | futures_price 설정값 | `1073.92` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[4].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-510` | index_price 설정값 | `1074.15` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[4].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-511` | time 설정값 | `090035` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[5].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-512` | futures_price 설정값 | `1073.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[5].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-513` | index_price 설정값 | `1073.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[5].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-514` | time 설정값 | `090036` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[6].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-515` | futures_price 설정값 | `1073.88` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[6].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-516` | index_price 설정값 | `1073.77` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[6].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-517` | time 설정값 | `090037` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[7].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-518` | futures_price 설정값 | `1073.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[7].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-519` | index_price 설정값 | `1074.46` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[7].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-520` | time 설정값 | `090038` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[8].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-521` | futures_price 설정값 | `1073.82` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[8].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-522` | index_price 설정값 | `1074.23` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[8].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-523` | time 설정값 | `090039` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[9].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-524` | futures_price 설정값 | `1074.42` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[9].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-525` | index_price 설정값 | `1075.44` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[9].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-526` | time 설정값 | `090040` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[10].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-527` | futures_price 설정값 | `1073.8` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[10].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-528` | index_price 설정값 | `1075.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[10].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-529` | time 설정값 | `090041` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[11].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-530` | futures_price 설정값 | `1073.72` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[11].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-531` | index_price 설정값 | `1075.65` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[11].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-532` | time 설정값 | `090042` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[12].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-533` | futures_price 설정값 | `1073.76` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[12].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-534` | index_price 설정값 | `1074.41` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[12].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-535` | time 설정값 | `090043` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[13].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-536` | futures_price 설정값 | `1074.32` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[13].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-537` | index_price 설정값 | `1075.32` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[13].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-538` | time 설정값 | `090044` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[14].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-539` | futures_price 설정값 | `1074.16` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[14].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-540` | index_price 설정값 | `1075.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[14].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-541` | time 설정값 | `090045` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[15].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-542` | futures_price 설정값 | `1074.48` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[15].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-543` | index_price 설정값 | `1075.63` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[15].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-544` | time 설정값 | `090046` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[16].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-545` | futures_price 설정값 | `1074.58` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[16].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-546` | index_price 설정값 | `1076.28` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[16].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-547` | time 설정값 | `090047` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[17].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-548` | futures_price 설정값 | `1074.4` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[17].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-549` | index_price 설정값 | `1075.18` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[17].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-550` | time 설정값 | `090048` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[18].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-551` | futures_price 설정값 | `1074.18` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[18].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-552` | index_price 설정값 | `1075.2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[18].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-MINI-FUTURES-PROFILE-V2-553` | time 설정값 | `090049` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[19].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-MINI-FUTURES-PROFILE-V2-554` | futures_price 설정값 | `1074.16` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[19].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-MINI-FUTURES-PROFILE-V2-555` | index_price 설정값 | `1075.33` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s3.observations[19].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-PRICE` | current_price 설정값 | `1075.33` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_price` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-FUTURES-PRICE-ANCHOR` | futures_price_anchor 설정값 | `1074.16` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.futures_price_anchor` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-ACTIVE-VOL-MINI-FUTURES-PROFILE-V2-558` | active_vol 설정값 | `20` 값 | MEASURED_LATER | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.active_vol` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-BASE-VOL-MINI-FUTURES-PROFILE-V2-559` | base_vol 설정값 | `15` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.base_vol` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-DELTA-MINI-FUTURES-PROFILE-V2-560` | current_delta 설정값 | `25` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_delta` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-GAMMA-MINI-FUTURES-PROFILE-V2-561` | current_gamma 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_gamma` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-THETA-MINI-FUTURES-PROFILE-V2-562` | current_theta 설정값 | `-0.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.current_theta` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PREMIUM-SPENT` | premium_spent 설정값 | `15000` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.premium_spent` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-MAX-HEDGE-QTY-MINI-FUTURES-PROFILE-V2-564` | max_hedge_qty 설정값 | `5` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.max_hedge_qty` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-0` | price_history[0] 설정값 | `1074.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[0]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-1` | price_history[1] 설정값 | `1075.04` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[1]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-2` | price_history[2] 설정값 | `1074.78` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[2]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-3` | price_history[3] 설정값 | `1074.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[3]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-4` | price_history[4] 설정값 | `1074.15` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[4]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-5` | price_history[5] 설정값 | `1073.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[5]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-6` | price_history[6] 설정값 | `1073.77` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[6]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-7` | price_history[7] 설정값 | `1074.46` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[7]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-8` | price_history[8] 설정값 | `1074.23` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[8]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-9` | price_history[9] 설정값 | `1075.44` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[9]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-10` | price_history[10] 설정값 | `1075.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[10]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-11` | price_history[11] 설정값 | `1075.65` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[11]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-12` | price_history[12] 설정값 | `1074.41` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[12]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-13` | price_history[13] 설정값 | `1075.32` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[13]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-14` | price_history[14] 설정값 | `1075.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[14]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-15` | price_history[15] 설정값 | `1075.63` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[15]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-16` | price_history[16] 설정값 | `1076.28` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[16]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-17` | price_history[17] 설정값 | `1075.18` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[17]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-18` | price_history[18] 설정값 | `1075.2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[18]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-19` | price_history[19] 설정값 | `1075.33` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/mini_futures_profile.v2.json:s4.price_history[19]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRODUCTION-ELIGIBLE-PROFILE-V1-585` | production_eligible 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:authority.production_eligible` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-LIVE-ELIGIBLE-PROFILE-V1-586` | live_eligible 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s3_s4/profile.v1.json:authority.live_eligible` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S3-CONTRACT-MULTIPLIER-PROFILE-V1-587` | contract_multiplier 설정값 | `250000` 승수 | MEASURED_LATER | `config/validation_only/q25_s3_s4/profile.v1.json:s3.contract_multiplier` | C | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-SPREAD-STD-PROFILE-V1-588` | spread_std 설정값 | `0.5286631725399453` 값 | MEASURED_LATER | `config/validation_only/q25_s3_s4/profile.v1.json:s3.spread_std` | C | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-STR-PROFILE-V1-589` | time_str 설정값 | `09:00:50` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.time_str` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-590` | time 설정값 | `090030` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[0].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-591` | futures_price 설정값 | `1079.55` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[0].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-592` | index_price 설정값 | `1074.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[0].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-593` | time 설정값 | `090031` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[1].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-594` | futures_price 설정값 | `1079.25` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[1].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-595` | index_price 설정값 | `1075.04` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[1].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-596` | time 설정값 | `090032` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[2].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-597` | futures_price 설정값 | `1078.95` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[2].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-598` | index_price 설정값 | `1074.78` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[2].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-599` | time 설정값 | `090033` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[3].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-600` | futures_price 설정값 | `1079.35` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[3].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-601` | index_price 설정값 | `1074.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[3].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-602` | time 설정값 | `090034` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[4].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-603` | futures_price 설정값 | `1079.0` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[4].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-604` | index_price 설정값 | `1074.15` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[4].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-605` | time 설정값 | `090035` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[5].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-606` | futures_price 설정값 | `1079.45` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[5].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-607` | index_price 설정값 | `1073.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[5].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-608` | time 설정값 | `090036` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[6].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-609` | futures_price 설정값 | `1079.0` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[6].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-610` | index_price 설정값 | `1073.77` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[6].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-611` | time 설정값 | `090037` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[7].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-612` | futures_price 설정값 | `1078.9` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[7].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-613` | index_price 설정값 | `1074.46` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[7].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-614` | time 설정값 | `090038` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[8].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-615` | futures_price 설정값 | `1079.45` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[8].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-616` | index_price 설정값 | `1074.23` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[8].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-617` | time 설정값 | `090039` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[9].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-618` | futures_price 설정값 | `1079.65` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[9].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-619` | index_price 설정값 | `1075.44` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[9].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-620` | time 설정값 | `090040` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[10].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-621` | futures_price 설정값 | `1079.45` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[10].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-622` | index_price 설정값 | `1075.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[10].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-623` | time 설정값 | `090041` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[11].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-624` | futures_price 설정값 | `1079.0` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[11].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-625` | index_price 설정값 | `1075.65` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[11].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-626` | time 설정값 | `090042` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[12].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-627` | futures_price 설정값 | `1079.2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[12].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-628` | index_price 설정값 | `1074.41` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[12].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-629` | time 설정값 | `090043` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[13].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-630` | futures_price 설정값 | `1079.6` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[13].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-631` | index_price 설정값 | `1075.32` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[13].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-632` | time 설정값 | `090044` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[14].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-633` | futures_price 설정값 | `1079.75` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[14].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-634` | index_price 설정값 | `1075.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[14].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-635` | time 설정값 | `090045` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[15].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-636` | futures_price 설정값 | `1079.7` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[15].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-637` | index_price 설정값 | `1075.63` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[15].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-638` | time 설정값 | `090046` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[16].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-639` | futures_price 설정값 | `1079.85` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[16].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-640` | index_price 설정값 | `1076.28` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[16].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-641` | time 설정값 | `090047` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[17].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-642` | futures_price 설정값 | `1079.85` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[17].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-643` | index_price 설정값 | `1075.18` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[17].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-644` | time 설정값 | `090048` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[18].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-645` | futures_price 설정값 | `1079.65` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[18].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-646` | index_price 설정값 | `1075.2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[18].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-TIME-PROFILE-V1-647` | time 설정값 | `090049` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[19].time` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-FUTURES-PRICE-PROFILE-V1-648` | futures_price 설정값 | `1079.3` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[19].futures_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S3-INDEX-PRICE-PROFILE-V1-649` | index_price 설정값 | `1075.33` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s3.observations[19].index_price` | B | 검증 전용 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-PRICE-PROFILE-V1-650` | current_price 설정값 | `1075.33` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_price` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-ACTIVE-VOL-PROFILE-V1-651` | active_vol 설정값 | `20` 값 | MEASURED_LATER | `config/validation_only/q25_s3_s4/profile.v1.json:s4.active_vol` | C | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-BASE-VOL-PROFILE-V1-652` | base_vol 설정값 | `15` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.base_vol` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-DELTA-PROFILE-V1-653` | current_delta 설정값 | `1000000` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_delta` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-CURRENT-GAMMA-PROFILE-V1-654` | current_gamma 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_gamma` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전�� pytest | N |
| `S4-CURRENT-THETA-PROFILE-V1-655` | current_theta 설정값 | `-0.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.current_theta` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PREMIUM-SPENT-PROFILE-V1-656` | premium_spent 설정값 | `15000` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.premium_spent` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-MAX-HEDGE-QTY-PROFILE-V1-657` | max_hedge_qty 설정값 | `2` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.max_hedge_qty` | A | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-0-PROFILE-V1-658` | price_history[0] 설정값 | `1074.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[0]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-1-PROFILE-V1-659` | price_history[1] 설정값 | `1075.04` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[1]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-2-PROFILE-V1-660` | price_history[2] 설정값 | `1074.78` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[2]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-3-PROFILE-V1-661` | price_history[3] 설정값 | `1074.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[3]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-4-PROFILE-V1-662` | price_history[4] 설정값 | `1074.15` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[4]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-5-PROFILE-V1-663` | price_history[5] 설정값 | `1073.98` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[5]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-6-PROFILE-V1-664` | price_history[6] 설정값 | `1073.77` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[6]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-7-PROFILE-V1-665` | price_history[7] 설정값 | `1074.46` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[7]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-8-PROFILE-V1-666` | price_history[8] 설정값 | `1074.23` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[8]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-9-PROFILE-V1-667` | price_history[9] 설정값 | `1075.44` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[9]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-10-PROFILE-V1-668` | price_history[10] 설정값 | `1075.5` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[10]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-11-PROFILE-V1-669` | price_history[11] 설정값 | `1075.65` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[11]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-12-PROFILE-V1-670` | price_history[12] 설정값 | `1074.41` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[12]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-13-PROFILE-V1-671` | price_history[13] 설정값 | `1075.32` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[13]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-14-PROFILE-V1-672` | price_history[14] 설정값 | `1075.74` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[14]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-15-PROFILE-V1-673` | price_history[15] 설정값 | `1075.63` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[15]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-16-PROFILE-V1-674` | price_history[16] 설정값 | `1076.28` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[16]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-17-PROFILE-V1-675` | price_history[17] 설정값 | `1075.18` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[17]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-18-PROFILE-V1-676` | price_history[18] 설정값 | `1075.2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[18]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S4-PRICE-HISTORY-19-PROFILE-V1-677` | price_history[19] 설정값 | `1075.33` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s3_s4/profile.v1.json:s4.price_history[19]` | B | 검증 전용 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | N |
| `S6-RUNTIME-ELIGIBLE` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:runtime_eligible` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-ALLOW-LIVE-ORDERS` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:allow_live_orders` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-CONFIG-MUTATED` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RISK-CHECKS-ENABLED` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-682` | 최대 옵션 매수금액 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-LOSS-KRW-RISK-PROFILE-683` | 최대 손실 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-CONCURRENT-GROUPS` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-REFERENCE-LIMIT-KRW` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RUNTIME-ELIGIBLE-RISK-PROFILE-686` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:runtime_eligible` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-ALLOW-LIVE-ORDERS-RISK-PROFILE-687` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:allow_live_orders` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-688` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RISK-CHECKS-ENABLED-RISK-PROFILE-689` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-690` | 최대 옵션 매수금액 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-LOSS-KRW-RISK-PROFILE-691` | 최대 손실 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-692` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-693` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v2/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RUNTIME-ELIGIBLE-RISK-PROFILE-694` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:runtime_eligible` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-ALLOW-LIVE-ORDERS-RISK-PROFILE-695` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:allow_live_orders` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-696` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RISK-CHECKS-ENABLED-RISK-PROFILE-697` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-698` | 최대 옵션 매수금액 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-LOSS-KRW-RISK-PROFILE-699` | 최대 손실 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-700` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-701` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_matrix_v3/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RUNTIME-ELIGIBLE-RISK-PROFILE-702` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:runtime_eligible` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-ALLOW-LIVE-ORDERS-RISK-PROFILE-703` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:allow_live_orders` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-704` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RISK-CHECKS-ENABLED-RISK-PROFILE-705` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-706` | 최대 옵션 매수금액 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-LOSS-KRW-RISK-PROFILE-707` | 최대 손실 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-708` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-709` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RUNTIME-ELIGIBLE-RISK-PROFILE-710` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:runtime_eligible` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-ALLOW-LIVE-ORDERS-RISK-PROFILE-711` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:allow_live_orders` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-712` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RISK-CHECKS-ENABLED-RISK-PROFILE-713` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-714` | 최대 옵션 매수금액 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-LOSS-KRW-RISK-PROFILE-715` | 최대 손실 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-716` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-717` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_a4_rank6_v2/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RUNTIME-ELIGIBLE-RISK-PROFILE-718` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:runtime_eligible` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-ALLOW-LIVE-ORDERS-RISK-PROFILE-719` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s6_v1/risk_profile.json:allow_live_orders` | C | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-720` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-RISK-CHECKS-ENABLED-RISK-PROFILE-721` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-722` | 최대 옵션 매수금액 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-LOSS-KRW-RISK-PROFILE-723` | 최대 손실 | `622500` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.max_loss_krw` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-MAX-CONCURRENT-GROUPS-RISK-PROFILE-724` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.max_concurrent_groups` | A | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-725` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s6_v1/risk_profile.json:profiles.track6_daily_tail_insurance.operational_reference_limit_krw` | B | 검증 전용 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-EXPIRY-SETTLEMENT-PROFILE-V1-726` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-PRODUCTION-RUNTIME-ELIGIBLE` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:production_runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-EXPIRY-SETTLEMENT-PROFILE-V1-728` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-CONTRACT-MULTIPLIER` | contract_multiplier 설정값 | `250000` 승수 | MEASURED_LATER | `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:contract_multiplier` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-CONTRACT-MULTIPLIER-BASIS` | contract_multiplier_basis 설정값 | `Project standard KOSPI200 option benchmark; core/option/option_master.py and SyntheticOptionContractMaster. Not a KIS master field assertion.` 승수 | MEASURED_LATER | `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:contract_multiplier_basis` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-Q25-S8-MONTHLY-V3-HIGH-VOL` | Q25_S8_MONTHLY_V3_HIGH_VOL 설정값 | `480` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/expiry_settlement_profile_v1.json:settlement_price_by_scenario.Q25_S8_MONTHLY_V3_HIGH_VOL` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-732` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-733` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-734` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-735` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-736` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-737` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-738` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-739` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-740` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/high_vol/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-PARTIAL-FILL-PROFILE-741` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-PRODUCTION-RUNTIME-ELIGIBLE-PARTIAL-FILL-PROFILE-742` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:production_runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-PARTIAL-FILL-PROFILE-743` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-PROFILE-SHA256` | risk_profile_sha256 설정값 | `ef9f0d3ca2129ce0f2dcfdcabddbc30f4f77e27ff6f2dba58f1e7753ae758177` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:risk_profile_sha256` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-QUANTITY-PER-LEG` | entry_quantity_per_leg 설정값 | `3` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:entry_quantity_per_leg` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FILL-PRICE-OFFSETS-0` | fill_price_offsets[0] 설정값 | `0` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:fill_price_offsets[0]` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FILL-PRICE-OFFSETS-1` | fill_price_offsets[1] 설정값 | `0` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:fill_price_offsets[1]` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-FEE-PER-FILL-KRW` | fee_per_fill_krw 설정값 | `0` KRW | MEASURED_LATER | `config/validation_only/q25_s8_v3/normal/partial_fill_profile.json:fee_per_fill_krw` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ALLOW-LIVE-ORDERS-RISK-PROFILE-749` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s8_v3/normal/risk_profile.json:allow_live_orders` | C | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-CONFIG-MUTATED-RISK-PROFILE-750` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-RISK-PROFILE-751` | entry_policy 설정값 | `No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-RISK-PROFILE-752` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-RISK-PROFILE-753` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-RISK-PROFILE-754` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-RISK-PROFILE-755` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RISK-CHECKS-ENABLED-RISK-PROFILE-756` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-RUNTIME-ELIGIBLE-RISK-PROFILE-757` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s8_v3/normal/risk_profile.json:runtime_eligible` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S9-ALLOW-LIVE-ORDERS` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:allow_live_orders` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-FEE-PER-CONTRACT-KRW` | fee_per_contract_krw 설정값 | `0` KRW | MEASURED_LATER | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:fee_assumption.fee_per_contract_krw` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-INITIAL-CAPITAL-KRW` | initial_capital_krw 설정값 | `10000000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:initial_capital_krw` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MAX-CONCURRENT-GROUPS` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:limits.max_concurrent_groups` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MAX-GROSS-PREMIUM-KRW` | max_gross_premium_krw 설정값 | `5000000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:limits.max_gross_premium_krw` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MAX-LOSS-KRW-RISK-PROFILE-763` | 최대 손실 | `5000000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:limits.max_loss_krw` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MAX-QUANTITY-PER-LEG` | max_quantity_per_leg 설정값 | `1` 계약 | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:limits.max_quantity_per_leg` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-MAX-QUOTE-AGE-SECONDS` | 허용 호가 지연 | `5` 초 | MEASURED_LATER | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:limits.max_quote_age_seconds` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-OPERATIONAL-CONFIG-MUTATED` | operational_config_mutated 설정�� | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:operational_config_mutated` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-PRODUCTION-RUNTIME-ELIGIBLE-RISK-PROFILE-767` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:production_runtime_eligible` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RISK-CHECKS-ENABLED` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:risk_checks_enabled` | A | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-RUNTIME-ELIGIBLE-RISK-PROFILE-769` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:runtime_eligible` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-VIRTUAL-BROKER-ORDERS-ALLOWED` | virtual_broker_orders_allowed 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json:virtual_broker_orders_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S7-ALLOW-LIVE-ORDERS-Q25-STRATEGY7-8-RISK-PROFILES-V1-771` | allow_live_orders 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:allow_live_orders` | C | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-CONFIG-MUTATED-Q25-STRATEGY7-8-RISK-PROFILES-V1-772` | operational_config_mutated 설정값 | `false` 비율 | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:operational_config_mutated` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-CONCURRENT-GROUPS-Q25-STRATEGY7-8-RISK-PROFILES-V1-773` | max_concurrent_groups 설정값 | `2` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.max_concurrent_groups` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-GROSS-PREMIUM-OUTLAY-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-774` | 최대 옵션 매수금액 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.max_gross_premium_outlay_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-MAX-LOSS-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-775` | 최대 손실 | `3300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.max_loss_krw` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-OPERATIONAL-REFERENCE-LIMIT-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-776` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track7_weekly_insurance.operational_reference_limit_krw` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S8-ENTRY-POLICY-Q25-STRATEGY7-8-RISK-PROFILES-V1-777` | entry_policy 설정값 | `Use confirmed No.1169 DTE >= 10 trading days; 200,000 KRW minimum-budget gate retired. This profile does not change strategy code.` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.entry_policy` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-CONCURRENT-GROUPS-Q25-STRATEGY7-8-RISK-PROFILES-V1-778` | max_concurrent_groups 설정값 | `1` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.max_concurrent_groups` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-GROSS-PREMIUM-OUTLAY-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-779` | 최대 옵션 매수금액 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.max_gross_premium_outlay_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-MAX-LOSS-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-780` | 최대 손실 | `2300000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.max_loss_krw` | A | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-OPERATIONAL-REFERENCE-LIMIT-KRW-Q25-STRATEGY7-8-RISK-PROFILES-V1-781` | operational_reference_limit_krw 설정값 | `250000` KRW | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:profiles.track8_monthly_strangle.operational_reference_limit_krw` | B | 검증 전용 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S7-RISK-CHECKS-ENABLED-Q25-STRATEGY7-8-RISK-PROFILES-V1-782` | risk_checks_enabled 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:risk_checks_enabled` | A | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S7-RUNTIME-ELIGIBLE-Q25-STRATEGY7-8-RISK-PROFILES-V1-783` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/q25_strategy7_8_risk_profiles.v1.json:runtime_eligible` | B | 검증 전용 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | N |
| `S2-EXECUTION-ENABLED` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/risk_profile.v1.json:execution_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ORDER-SUBMISSION-ENABLED` | order_submission_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/risk_profile.v1.json:order_submission_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIVE-API-ENABLED` | live_api_enabled 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/track2/risk_profile.v1.json:live_api_enabled` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-REAL-VTS-API-ENABLED` | real_vts_api_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/risk_profile.v1.json:real_vts_api_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-CAPITAL-KRW` | account_capital_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.account_capital_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-PREMIUM-KRW` | account_max_premium_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.account_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-LOSS-KRW` | account_max_loss_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.account_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-MARGIN-UTILIZATION-RATIO` | 증거금 사용 한도 | `null` 비율 | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.max_margin_utilization_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-RISK-BUDGET-KRW` | max_concurrent_risk_budget_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.max_concurrent_risk_budget_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-PREMIUM-KRW` | strategy_max_premium_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.strategy_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-LOSS-KRW` | strategy_max_loss_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.strategy_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-GROUPS` | max_concurrent_groups 설정값 | `null` 값 | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.max_concurrent_groups` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-GROUP-MAX-LOSS-KRW` | group_max_loss_krw 설정값 | `null` KRW | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.group_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-MODEL-VERSION` | fee_model_version 설정값 | `null` 값 | MEASURED_LATER | `config/validation_only/track2/risk_profile.v1.json:risk_limits.fee_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-MODEL-VERSION` | slippage_model_version 설정값 | `null` 값 | MEASURED_LATER | `config/validation_only/track2/risk_profile.v1.json:risk_limits.slippage_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MARGIN-MODEL-VERSION` | margin_model_version 설정값 | `null` 값 | UNKNOWN | `config/validation_only/track2/risk_profile.v1.json:risk_limits.margin_model_version` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-EXECUTION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-800` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:execution_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ORDER-SUBMISSION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-801` | order_submission_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:order_submission_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIVE-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-802` | live_api_enabled 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:live_api_enabled` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-REAL-VTS-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-803` | real_vts_api_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:real_vts_api_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-804` | account_capital_krw 설정값 | `100000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.account_capital_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-805` | account_max_premium_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.account_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-806` | account_max_loss_krw 설정값 | `5000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.account_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-807` | 증거금 사용 한도 | `0.5` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.max_margin_utilization_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-808` | max_concurrent_risk_budget_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.max_concurrent_risk_budget_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-809` | strategy_max_premium_krw 설정값 | `10000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.strategy_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-810` | strategy_max_loss_krw 설정값 | `2500000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.strategy_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-811` | max_concurrent_groups 설정값 | `4` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.max_concurrent_groups` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-812` | group_max_loss_krw 설정값 | `625000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.group_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-813` | fee_model_version 설정값 | `SYNTHETIC_FLAT_FEE_1000KRW_PER_LEG_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.fee_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-814` | slippage_model_version 설정값 | `SYNTHETIC_ONE_TICK_0.05_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.slippage_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-815` | margin_model_version 설정값 | `SYNTHETIC_PREMIUM_CAP_ONLY_v1` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:risk_limits.margin_model_version` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-QUOTE-AGE-SECONDS` | 허용 호가 지연 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.max_quote_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD` | max_spread 설정값 | `4.70` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-0` | retry_schedule_seconds_after_t0[0] 설정값 | `30` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.retry_schedule_seconds_after_t0[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-1` | retry_schedule_seconds_after_t0[1] 설정값 | `60` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.retry_schedule_seconds_after_t0[1]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-2` | retry_schedule_seconds_after_t0[2] 설정값 | `90` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.retry_schedule_seconds_after_t0[2]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-DEADLINE-SECONDS` | deadline_seconds 설정값 | `120` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U16_quote_policy.deadline_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-822` | 손절 비율 | `-0.40` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U18_exit_policy.stop_loss_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-ACTIVATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-823` | 이익 보호 시작 비율 | `0.40` 비율 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U18_exit_policy.trailing_activation_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-PULLBACK-RATIO` | trailing_pullback_ratio 설정값 | `0.25` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U18_exit_policy.trailing_pullback_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RESUME-REQUIRES-TIME-ALIGNED-COMPLETE-MATCHING-SNAPSHOTS` | resume_requires_time_aligned_complete_matching_snapshots 설정값 | `true` KST | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-APPROVED-FOR-SYNTHETIC-SCENARIOS-ONLY` | approved_for_synthetic_scenarios_only 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.approved_for_synthetic_scenarios_only` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-AGE-SECONDS` | max_age_seconds 설정값 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.max_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-828` | max_spread 설정값 | `4.70` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-829` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:U21_quote_policy.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-KRW-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-830` | 레그당 수수료 | `1000` KRW | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:synthetic_cost_models.fee_krw_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-TICKS-PER-LEG` | slippage_ticks_per_leg 설정값 | `1` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:synthetic_cost_models.slippage_ticks_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-EXIT-PATH-TEST-V3-832` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:synthetic_cost_models.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-0` | limitations[0] 설정값 | `Every numeric risk cap and U16/U18/U21 threshold is an illustrative test fixture, not an approved user risk appetite or market rule.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:limitations[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-3` | limitations[3] 설정값 | `This profile must never be loaded by the production Track2 validation profile loader or used to authorize orders.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:limitations[3]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-5` | limitations[5] 설정값 | `U16/U21 spread 4.70 is derived from accepted market-data spread p95 plus one tick for validation-only scenarios; it is not approved production policy.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:limitations[5]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-6` | limitations[6] 설정값 | `U18 stop_loss_ratio -0.40 is a deliberately triggerable test threshold used only to exercise the Runtime close path; it is not an approved strategy or production threshold.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:limitations[6]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-OBSERVED-SPREAD-QUANTILE` | observed_spread_quantile 설정값 | `0.95` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:market_calibration.observed_spread_quantile` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-VALIDATION-MAX-SPREAD-RULE` | validation_max_spread_rule 설정값 | `SAME_DATASET_SPREAD_P95_PLUS_ONE_TICK` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:market_calibration.validation_max_spread_rule` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SOURCE-ANCHOR-AGE-SECONDS` | max_source_anchor_age_seconds 설정값 | `900` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:market_calibration.max_source_anchor_age_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRIGGER-RATIO` | trigger_ratio 설정값 | `-0.40` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.exit_path_test.v3.json:exit_path_test.trigger_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-EXECUTION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-841` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:execution_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ORDER-SUBMISSION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-842` | order_submission_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:order_submission_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIVE-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-843` | live_api_enabled 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:live_api_enabled` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-REAL-VTS-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-844` | real_vts_api_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:real_vts_api_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-845` | account_capital_krw 설정값 | `100000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.account_capital_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-846` | account_max_premium_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.account_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-847` | account_max_loss_krw 설정값 | `5000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.account_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-848` | 증거금 사용 한도 | `0.5` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.max_margin_utilization_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-849` | max_concurrent_risk_budget_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.max_concurrent_risk_budget_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-850` | strategy_max_premium_krw 설정값 | `10000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.strategy_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-851` | strategy_max_loss_krw 설정값 | `2500000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.strategy_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-852` | max_concurrent_groups 설정값 | `4` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.max_concurrent_groups` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-853` | group_max_loss_krw 설정값 | `625000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.group_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-854` | fee_model_version 설정값 | `SYNTHETIC_FLAT_FEE_1000KRW_PER_LEG_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.fee_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-855` | slippage_model_version 설정값 | `SYNTHETIC_ONE_TICK_0.05_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.slippage_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-856` | margin_model_version 설정값 | `SYNTHETIC_PREMIUM_CAP_ONLY_v1` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:risk_limits.margin_model_version` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-QUOTE-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-857` | 허용 호가 지연 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.max_quote_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-858` | max_spread 설정값 | `4.70` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-0-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-859` | retry_schedule_seconds_after_t0[0] 설정값 | `30` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.retry_schedule_seconds_after_t0[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-1-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-860` | retry_schedule_seconds_after_t0[1] 설정값 | `60` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.retry_schedule_seconds_after_t0[1]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-2-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-861` | retry_schedule_seconds_after_t0[2] 설정값 | `90` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.retry_schedule_seconds_after_t0[2]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-DEADLINE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-862` | deadline_seconds 설정값 | `120` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U16_quote_policy.deadline_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-863` | 손절 비율 | `-0.50` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U18_exit_policy.stop_loss_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-ACTIVATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-864` | 이익 보호 시작 비율 | `0.40` 비율 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U18_exit_policy.trailing_activation_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-PULLBACK-RATIO-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-865` | trailing_pullback_ratio 설정값 | `0.25` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U18_exit_policy.trailing_pullback_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RESUME-REQUIRES-TIME-ALIGNED-COMPLETE-MATCHING-SNAPSHOTS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-866` | resume_requires_time_aligned_complete_matching_snapshots 설정값 | `true` KST | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-APPROVED-FOR-SYNTHETIC-SCENARIOS-ONLY-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-867` | approved_for_synthetic_scenarios_only 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.approved_for_synthetic_scenarios_only` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-868` | max_age_seconds 설정값 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.max_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-869` | max_spread 설정값 | `4.70` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-870` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:U21_quote_policy.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-KRW-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-871` | 레그당 수수료 | `1000` KRW | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:synthetic_cost_models.fee_krw_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-TICKS-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-872` | slippage_ticks_per_leg 설정값 | `1` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:synthetic_cost_models.slippage_ticks_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-873` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:synthetic_cost_models.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-0-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-874` | limitations[0] 설정값 | `Every numeric risk cap and U16/U18/U21 threshold is an illustrative test fixture, not an approved user risk appetite or market rule.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:limitations[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-3-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-875` | limitations[3] 설정값 | `This profile must never be loaded by the production Track2 validation profile loader or used to authorize orders.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:limitations[3]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-5-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-876` | limitations[5] 설정값 | `U16/U21 spread 4.70 is derived from accepted market-data spread p95 plus one tick for validation-only scenarios; it is not approved production policy.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:limitations[5]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-OBSERVED-SPREAD-QUANTILE-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-877` | observed_spread_quantile 설정값 | `0.95` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:market_calibration.observed_spread_quantile` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-VALIDATION-MAX-SPREAD-RULE-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-878` | validation_max_spread_rule 설정값 | `SAME_DATASET_SPREAD_P95_PLUS_ONE_TICK` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:market_calibration.validation_max_spread_rule` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SOURCE-ANCHOR-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-MARKET-CALIBRATED-V2-879` | max_source_anchor_age_seconds 설정값 | `900` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json:market_calibration.max_source_anchor_age_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-EXECUTION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-880` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:execution_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ORDER-SUBMISSION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-881` | order_submission_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:order_submission_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIVE-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-882` | live_api_enabled 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:live_api_enabled` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-REAL-VTS-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-883` | real_vts_api_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:real_vts_api_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-884` | account_capital_krw 설정값 | `100000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.account_capital_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-885` | account_max_premium_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.account_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-886` | account_max_loss_krw 설정값 | `5000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.account_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-887` | 증거금 사용 한도 | `0.5` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.max_margin_utilization_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-888` | max_concurrent_risk_budget_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.max_concurrent_risk_budget_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-889` | strategy_max_premium_krw 설정값 | `10000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.strategy_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-890` | strategy_max_loss_krw 설정값 | `2500000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.strategy_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-891` | max_concurrent_groups 설정값 | `4` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.max_concurrent_groups` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-892` | group_max_loss_krw 설정값 | `625000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.group_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-893` | fee_model_version 설정값 | `SYNTHETIC_FLAT_FEE_1000KRW_PER_LEG_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.fee_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-894` | slippage_model_version 설정값 | `SYNTHETIC_ONE_TICK_0.05_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.slippage_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-895` | margin_model_version 설정값 | `SYNTHETIC_PREMIUM_CAP_ONLY_v1` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:risk_limits.margin_model_version` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-QUOTE-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-896` | 허용 호가 지연 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.max_quote_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-897` | max_spread 설정값 | `4.70` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-0-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-898` | retry_schedule_seconds_after_t0[0] 설정값 | `30` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.retry_schedule_seconds_after_t0[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-1-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-899` | retry_schedule_seconds_after_t0[1] 설정값 | `60` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.retry_schedule_seconds_after_t0[1]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-2-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-900` | retry_schedule_seconds_after_t0[2] 설정값 | `90` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.retry_schedule_seconds_after_t0[2]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-DEADLINE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-901` | deadline_seconds 설정값 | `120` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U16_quote_policy.deadline_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-902` | 손절 비율 | `-0.90` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U18_exit_policy.stop_loss_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-ACTIVATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-903` | 이익 보호 시작 비율 | `0.40` 비율 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U18_exit_policy.trailing_activation_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-PULLBACK-RATIO-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-904` | trailing_pullback_ratio 설정값 | `0.25` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U18_exit_policy.trailing_pullback_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RESUME-REQUIRES-TIME-ALIGNED-COMPLETE-MATCHING-SNAPSHOTS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-905` | resume_requires_time_aligned_complete_matching_snapshots 설정값 | `true` KST | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-APPROVED-FOR-SYNTHETIC-SCENARIOS-ONLY-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-906` | approved_for_synthetic_scenarios_only 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.approved_for_synthetic_scenarios_only` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-907` | max_age_seconds 설정값 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.max_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-908` | max_spread 설정값 | `4.70` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-909` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:U21_quote_policy.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-KRW-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-910` | 레그당 수수료 | `1000` KRW | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:synthetic_cost_models.fee_krw_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-TICKS-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-911` | slippage_ticks_per_leg 설정값 | `1` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:synthetic_cost_models.slippage_ticks_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-912` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:synthetic_cost_models.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-0-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-913` | limitations[0] 설정값 | `Every numeric risk cap and U16/U18/U21 threshold is an illustrative test fixture, not an approved user risk appetite or market rule.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:limitations[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-3-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-914` | limitations[3] 설정값 | `This profile must never be loaded by the production Track2 validation profile loader or used to authorize orders.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:limitations[3]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-5-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-915` | limitations[5] 설정값 | `U16/U21 spread 4.70 is derived from accepted market-data spread p95 plus one tick for validation-only scenarios; it is not approved production policy.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:limitations[5]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-6-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-916` | limitations[6] 설정값 | `U18 stop_loss_ratio -0.90 and trailing path scenario are test-only values for exercising the trailing close route; not approved production policy.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:limitations[6]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-OBSERVED-SPREAD-QUANTILE-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-917` | observed_spread_quantile 설정값 | `0.95` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:market_calibration.observed_spread_quantile` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-VALIDATION-MAX-SPREAD-RULE-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-918` | validation_max_spread_rule 설정값 | `SAME_DATASET_SPREAD_P95_PLUS_ONE_TICK` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:market_calibration.validation_max_spread_rule` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SOURCE-ANCHOR-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-TRAILING-PATH-TEST-V4-919` | max_source_anchor_age_seconds 설정값 | `900` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:market_calibration.max_source_anchor_age_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACTIVATION-RATIO` | activation_ratio 설정값 | `0.40` 비율 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:trailing_path_test.activation_ratio` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-PULLBACK-RATIO` | pullback_ratio 설정값 | `0.25` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.trailing_path_test.v4.json:trailing_path_test.pullback_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-EXECUTION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-V1-922` | execution_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:execution_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ORDER-SUBMISSION-ENABLED-SYNTHETIC-SCENARIO-PROFILE-V1-923` | order_submission_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:order_submission_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIVE-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-V1-924` | live_api_enabled 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:live_api_enabled` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-REAL-VTS-API-ENABLED-SYNTHETIC-SCENARIO-PROFILE-V1-925` | real_vts_api_enabled 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:real_vts_api_enabled` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-CAPITAL-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-926` | account_capital_krw 설정값 | `100000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.account_capital_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-927` | account_max_premium_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.account_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-ACCOUNT-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-928` | account_max_loss_krw 설정값 | `5000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.account_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-MARGIN-UTILIZATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-V1-929` | 증거금 사용 한도 | `0.5` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.max_margin_utilization_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-RISK-BUDGET-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-930` | max_concurrent_risk_budget_krw 설정값 | `20000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.max_concurrent_risk_budget_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-PREMIUM-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-931` | strategy_max_premium_krw 설정값 | `10000000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.strategy_max_premium_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STRATEGY-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-932` | strategy_max_loss_krw 설정값 | `2500000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.strategy_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-CONCURRENT-GROUPS-SYNTHETIC-SCENARIO-PROFILE-V1-933` | max_concurrent_groups 설정값 | `4` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.max_concurrent_groups` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-GROUP-MAX-LOSS-KRW-SYNTHETIC-SCENARIO-PROFILE-V1-934` | group_max_loss_krw 설정값 | `625000` KRW | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.group_max_loss_krw` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-V1-935` | fee_model_version 설정값 | `SYNTHETIC_FLAT_FEE_1000KRW_PER_LEG_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.fee_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-V1-936` | slippage_model_version 설정값 | `SYNTHETIC_ONE_TICK_0.05_v1` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.slippage_model_version` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MARGIN-MODEL-VERSION-SYNTHETIC-SCENARIO-PROFILE-V1-937` | margin_model_version 설정값 | `SYNTHETIC_PREMIUM_CAP_ONLY_v1` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:risk_limits.margin_model_version` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-QUOTE-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-V1-938` | 허용 호가 지연 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.max_quote_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-V1-939` | max_spread 설정값 | `0.20` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-0-SYNTHETIC-SCENARIO-PROFILE-V1-940` | retry_schedule_seconds_after_t0[0] 설정값 | `30` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.retry_schedule_seconds_after_t0[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-1-SYNTHETIC-SCENARIO-PROFILE-V1-941` | retry_schedule_seconds_after_t0[1] 설정값 | `60` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.retry_schedule_seconds_after_t0[1]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-SCHEDULE-SECONDS-AFTER-T0-2-SYNTHETIC-SCENARIO-PROFILE-V1-942` | retry_schedule_seconds_after_t0[2] 설정값 | `90` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.retry_schedule_seconds_after_t0[2]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-DEADLINE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-V1-943` | deadline_seconds 설정값 | `120` 초 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U16_quote_policy.deadline_seconds` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-STOP-LOSS-RATIO-SYNTHETIC-SCENARIO-PROFILE-V1-944` | 손절 비율 | `-0.50` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U18_exit_policy.stop_loss_ratio` | A | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-ACTIVATION-RATIO-SYNTHETIC-SCENARIO-PROFILE-V1-945` | 이익 보호 시작 비율 | `0.40` 비율 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U18_exit_policy.trailing_activation_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-PULLBACK-RATIO-SYNTHETIC-SCENARIO-PROFILE-V1-946` | trailing_pullback_ratio 설정값 | `0.25` 비율 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U18_exit_policy.trailing_pullback_ratio` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RESUME-REQUIRES-TIME-ALIGNED-COMPLETE-MATCHING-SNAPSHOTS-SYNTHETIC-SCENARIO-PROFILE-V1-947` | resume_requires_time_aligned_complete_matching_snapshots 설정값 | `true` KST | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U19_recovery_policy.resume_requires_time_aligned_complete_matching_snapshots` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-APPROVED-FOR-SYNTHETIC-SCENARIOS-ONLY-SYNTHETIC-SCENARIO-PROFILE-V1-948` | approved_for_synthetic_scenarios_only 설정값 | `true` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.approved_for_synthetic_scenarios_only` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-AGE-SECONDS-SYNTHETIC-SCENARIO-PROFILE-V1-949` | max_age_seconds 설정값 | `5` 초 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.max_age_seconds` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-SYNTHETIC-SCENARIO-PROFILE-V1-950` | max_spread 설정값 | `0.20` 값 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.max_spread` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-V1-951` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:U21_quote_policy.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-FEE-KRW-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-V1-952` | 레그당 수수료 | `1000` KRW | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:synthetic_cost_models.fee_krw_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-SLIPPAGE-TICKS-PER-LEG-SYNTHETIC-SCENARIO-PROFILE-V1-953` | slippage_ticks_per_leg 설정값 | `1` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:synthetic_cost_models.slippage_ticks_per_leg` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TICK-SIZE-SYNTHETIC-SCENARIO-PROFILE-V1-954` | 호가 단위 | `0.05` 틱 | MEASURED_LATER | `config/validation_only/track2/synthetic_scenario_profile.v1.json:synthetic_cost_models.tick_size` | C | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-0-SYNTHETIC-SCENARIO-PROFILE-V1-955` | limitations[0] 설정값 | `Every numeric risk cap and U16/U18/U21 threshold is an illustrative test fixture, not an approved user risk appetite or market rule.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:limitations[0]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-LIMITATIONS-3-SYNTHETIC-SCENARIO-PROFILE-V1-956` | limitations[3] 설정값 | `This profile must never be loaded by the production Track2 validation profile loader or used to authorize orders.` 값 | CHATGPT_DEFAULT | `config/validation_only/track2/synthetic_scenario_profile.v1.json:limitations[3]` | B | 검증 전용 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S9-RUNTIME-ELIGIBLE-TRACK9-INDEPENDENT-SYNTHETIC-CONTRACT-PROFILE-957` | runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/track9_independent_synthetic_contract_profile.json:runtime_eligible` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-PRODUCTION-RUNTIME-ELIGIBLE-TRACK9-INDEPENDENT-SYNTHETIC-CONTRACT-PROFILE-958` | production_runtime_eligible 설정값 | `false` KST | CHATGPT_DEFAULT | `config/validation_only/track9_independent_synthetic_contract_profile.json:production_runtime_eligible` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-KIS-API-ALLOWED-TRACK9-INDEPENDENT-SYNTHETIC-CONTRACT-PROFILE-959` | kis_api_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track9_independent_synthetic_contract_profile.json:kis_api_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-REAL-VTS-ALLOWED-TRACK9-INDEPENDENT-SYNTHETIC-CONTRACT-PROFILE-960` | real_vts_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track9_independent_synthetic_contract_profile.json:real_vts_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-LIVE-API-ALLOWED` | live_api_allowed 설정값 | `false` 값 | MEASURED_LATER | `config/validation_only/track9_independent_synthetic_contract_profile.json:live_api_allowed` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ACCOUNT-API-ALLOWED` | account_api_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track9_independent_synthetic_contract_profile.json:account_api_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ORDERS-ALLOWED-TRACK9-INDEPENDENT-SYNTHETIC-CONTRACT-PROFILE-963` | orders_allowed 설정값 | `false` 값 | CHATGPT_DEFAULT | `config/validation_only/track9_independent_synthetic_contract_profile.json:orders_allowed` | B | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-CONTRACT-MULTIPLIER` | contract_multiplier 설정값 | `100000` 승수 | MEASURED_LATER | `config/validation_only/track9_independent_synthetic_contract_profile.json:contract_multiplier` | C | 검증 전용 | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `GLOBAL-MAX-ORDER-QTY` | max_order_qty 설정값 | `50` 계약 | CHATGPT_DEFAULT | `core/risk/risk_config.py:21 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966` | 증거금 사용 한도 | `Decimal('0.85')` 비율 | CHATGPT_DEFAULT | `core/risk/risk_config.py:23 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-VOL-SPIKE-THRESHOLD-MULTIPLIER` | vol_spike_threshold_multiplier 설정값 | `Decimal('1.30')` 승수 | MEASURED_LATER | `core/risk/risk_config.py:25 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ACCOUNT-MARGIN-RATIO` | account_margin_ratio 설정값 | `Decimal('0')` 비율 | MEASURED_LATER | `core/risk/risk_sensor.py:33 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969` | 손절 비율 | `None` 비율 | CHATGPT_DEFAULT | `core/risk/track2_u18_exit_policy.py:15 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-ACTIVATION-RATIO-TRACK2-U18-EXIT-POLICY-970` | 이익 보호 시작 비율 | `None` 비율 | MEASURED_LATER | `core/risk/track2_u18_exit_policy.py:16 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971` | trailing_pullback_ratio 설정값 | `None` 비율 | CHATGPT_DEFAULT | `core/risk/track2_u18_exit_policy.py:17 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-AGE-SECONDS-TRACK2-U21-QUOTE-POLICY-972` | max_age_seconds 설정값 | `None` 초 | MEASURED_LATER | `core/risk/track2_u21_quote_policy.py:38 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-TRACK2-U21-QUOTE-POLICY-973` | max_spread 설정값 | `None` 값 | MEASURED_LATER | `core/risk/track2_u21_quote_policy.py:39 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974` | SHORT_STEP_POINTS 설정값 | `Decimal('2.5')` 포인트 | CHATGPT_DEFAULT | `core/strategy/track1_tail_defense.py:43 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975` | SHORT_OFFSET_POINTS 설정값 | `Decimal('7.5')` 포인트 | CHATGPT_DEFAULT | `core/strategy/track1_tail_defense.py:44 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976` | MAX_OPEN_SHORT_CONTRACTS 설정값 | `10` 값 | CHATGPT_DEFAULT | `core/strategy/track1_tail_defense.py:45 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S1-MAX-HEDGE-ALLOWED` | max_hedge_allowed 설정값 | `20` 값 | CHATGPT_DEFAULT | `core/strategy/track1_tail_defense.py:56 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S1 고정 매트릭스 및 S1 관련 회귀 + 전체 pytest | Y |
| `S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978` | ENTRY_QUANTITY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:24 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979` | MAX_DAILY_ENTRIES 설정값 | `2` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:25 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980` | STOP_LOSS_RATIO 설정값 | `None` 비율 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:27 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981` | LOW_VOL_THRESHOLD_RATIO 설정값 | `0.85` 비율 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:28 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982` | WIDE_SHORT_OFFSET 설정값 | `Decimal('10.0')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:29 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983` | WIDE_LONG_OFFSET 설정값 | `Decimal('5.0')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:30 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984` | NARROW_SHORT_OFFSET 설정값 | `Decimal('7.5')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:31 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985` | NARROW_LONG_OFFSET 설정값 | `Decimal('2.5')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:32 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-TRAILING-ACTIVATION-RATIO-TRACK2-ASYMMETRIC-TRAP-986` | TRAILING_ACTIVATION_RATIO 설정값 | `None` 비율 | MEASURED_LATER | `core/strategy/track2_asymmetric_trap.py:33 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987` | TRAILING_PULLBACK_RATIO 설정값 | `None` 비율 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:34 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988` | OBI_NEUTRAL_THRESHOLD 설정값 | `Decimal('0.5')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:40 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989` | BASIS_MIN_THRESHOLD 설정값 | `Decimal('0.3')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:41 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990` | POC_DISTANCE_THRESHOLD 설정값 | `Decimal('1.0')` 값 | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:42 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-MAX-QUOTE-AGE-SECONDS-TRACK2-U16-REPAIR-LIFECYCLE-991` | 허용 호가 지연 | `None` 초 | MEASURED_LATER | `core/strategy/track2_u16_repair_lifecycle.py:35 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-MAX-SPREAD-TRACK2-U16-REPAIR-LIFECYCLE-992` | max_spread 설정값 | `None` 값 | MEASURED_LATER | `core/strategy/track2_u16_repair_lifecycle.py:36 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | N |
| `S2-RETRY-INTERVAL-SECONDS` | retry_interval_seconds 설정값 | `None` 초 | CHATGPT_DEFAULT | `core/strategy/track2_u16_repair_lifecycle.py:41 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994` | equity_threshold 설정값 | `Decimal('0')` 값 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:51 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995` | ENTRY_QUANTITY 설정값 | `2` 계약 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:66 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996` | MINI_FUTURES_QUANTITY 설정값 | `5` 계약 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:67 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-EXIT-PROPOSAL-QUANTITY` | EXIT_PROPOSAL_QUANTITY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:70 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998` | z_threshold 설정값 | `Decimal('1.5')` 값 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:75 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S6-VOL-TRIGGER-MULTIPLIER-TRACK6-DAILY-TAIL-INSURANCE-999` | VOL_TRIGGER_MULTIPLIER 설정값 | `Decimal('1.3')` 승수 | MEASURED_LATER | `core/strategy/track6_daily_tail_insurance.py:88 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | N |
| `S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000` | INSURANCE_QTY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `core/strategy/track6_daily_tail_insurance.py:89 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-ORDER-TIMEOUT-SECONDS` | order_timeout_seconds 설정값 | `600` 초 | CHATGPT_DEFAULT | `core/strategy/track6_order_lifecycle.py:42 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT` | fallback_on_submitted_order_timeout 설정값 | `False` KST | CHATGPT_DEFAULT | `core/strategy/track6_order_lifecycle.py:44 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003` | INSURANCE_QTY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:64 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004` | STRIKE_OFFSET 설정값 | `Decimal('12.5')` 값 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:65 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005` | MIN_BUDGET 설정값 | `None` KRW | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:50 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-HIGH-VOL-PUT-QTY-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1006` | HIGH_VOL_PUT_QTY_MULTIPLIER 설정값 | `2` 계약 | MEASURED_LATER | `core/strategy/track8_macro_regime_monthly_strangle.py:53 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 ���트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-NORMAL-PUT-QTY-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1007` | NORMAL_PUT_QTY_MULTIPLIER 설정값 | `1.5` 계약 | MEASURED_LATER | `core/strategy/track8_macro_regime_monthly_strangle.py:54 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008` | TAKE_PROFIT_RETAIN_RATIO 설정값 | `Decimal('0.85')` 비율 | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:55 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009` | MACRO_HEDGE_MARGIN_LIMIT 설정값 | `Decimal('0.85')` 값 | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:56 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-MACRO-HEDGE-SCALE-MULTIPLIER-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1010` | MACRO_HEDGE_SCALE_MULTIPLIER 설정값 | `Decimal('1.5')` 승수 | MEASURED_LATER | `core/strategy/track8_macro_regime_monthly_strangle.py:58 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | N |
| `S9-PAIR-QUANTITY-TRACK9-EVENT-OVERNIGHT-INSURANCE-1011` | 한 쌍의 계약 수 | `1` 계약 | USER | `core/strategy/track9_event_overnight_insurance.py:58 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-OPENING-SHOCK-THRESHOLD-TRACK9-EVENT-OVERNIGHT-INSURANCE-1012` | 다음 날 시초가 변동 기준 | `Decimal('0.01')` 값 | USER | `core/strategy/track9_event_overnight_insurance.py:58 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-ENTRY-EVALUATION-TIME` | ENTRY_EVALUATION_TIME 설정값 | `time(15, 0)` KST | CHATGPT_DEFAULT | `core/strategy/track9_independent_policy.py:93 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014` | OPENING_MOVE_THRESHOLD 설정값 | `Decimal('0.01')` 값 | CHATGPT_DEFAULT | `core/strategy/track9_independent_policy.py:94 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | Y |
| `S9-STOP-RATIO` | STOP_RATIO 설정값 | `Decimal('0.50')` 비율 | UNKNOWN | `core/strategy/track9_s1_put_insurance_policy.py:19 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-REBUY-MAX-RATIO` | REBUY_MAX_RATIO 설정값 | `Decimal('1.30')` 비율 | UNKNOWN | `core/strategy/track9_s1_put_insurance_policy.py:22 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S9-D4-DECISION-TIME-TRACK9-S1-PUT-INSURANCE-POLICY-1017` | D4_DECISION_TIME 설정값 | `time(11, 0, 0)` KST | UNKNOWN | `core/strategy/track9_s1_put_insurance_policy.py:24 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S9 고정 매트릭스 및 S9 관련 회귀 + 전체 pytest | N |
| `S6-INSURANCE-QTY-S6-ENGINE-1018` | INSURANCE_QTY 설정값 | `1` 계약 | CHATGPT_DEFAULT | `core/strategy/engine/s6_engine.py:19 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019` | STRIKE_OFFSET 설정값 | `Decimal('12.5')` 값 | CHATGPT_DEFAULT | `application/composition/track7_option_contract_source.py:29 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-TRACK7-ORDER-TIMEOUT-SECONDS` | track7_order_timeout_seconds 설정값 | `None` 초 | CHATGPT_DEFAULT | `application/environment_hub/contracts.py:22 HARDCODED` | B | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `GLOBAL-PER-TRADE-RISK-RATIO` | per_trade_risk_ratio 설정값 | `None` 비율 | CHATGPT_DEFAULT | `environments/high_speed/validation_only_dynamic_risk_engine.py:150 HARDCODED` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-DAILY-LOSS-LIMIT-RATIO` | daily_loss_limit_ratio 설정값 | `None` 비율 | CHATGPT_DEFAULT | `environments/high_speed/validation_only_dynamic_risk_engine.py:151 HARDCODED` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-WEEKLY-LOSS-LIMIT-RATIO` | weekly_loss_limit_ratio 설정값 | `None` 비율 | CHATGPT_DEFAULT | `environments/high_speed/validation_only_dynamic_risk_engine.py:152 HARDCODED` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-CONCURRENT-RISK-RATIO` | max_concurrent_risk_ratio 설정값 | `None` 비율 | CHATGPT_DEFAULT | `environments/high_speed/validation_only_dynamic_risk_engine.py:153 HARDCODED` | A | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-EXCHANGE-RATE` | EXCHANGE_RATE 설정값 | `Decimal('0.00012654')` 값 | MEASURED_LATER | `environments/high_speed/validation_only_option_fee_model.py:16 HARDCODED` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LOW-PRICE-THRESHOLD` | LOW_PRICE_THRESHOLD 설정값 | `Decimal('0.42')` 값 | MEASURED_LATER | `environments/high_speed/validation_only_option_fee_model.py:17 HARDCODED` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-HIGH-PRICE-THRESHOLD` | HIGH_PRICE_THRESHOLD 설정값 | `Decimal('2.47')` 값 | MEASURED_LATER | `environments/high_speed/validation_only_option_fee_model.py:18 HARDCODED` | C | 검증 전용 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-MAX-ORDER-QUANTITY` | max_order_quantity 설정값 | `0` 계약 | CHATGPT_DEFAULT | `environments/live/contracts.py:13 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-DAILY-LOSS` | max_daily_loss 설정값 | `0.0` 값 | CHATGPT_DEFAULT | `environments/live/contracts.py:14 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-POSITION-QUANTITY` | max_position_quantity 설정값 | `0` 계약 | CHATGPT_DEFAULT | `environments/live/contracts.py:15 HARDCODED` | A | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MAX-ACCOUNT-STALENESS-SECONDS` | max_account_staleness_seconds 설정값 | `5.0` 초 | MEASURED_LATER | `environments/live/contracts.py:16 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-ACCOUNT-AGE-SECONDS` | account_age_seconds 설정값 | `None` 초 | MEASURED_LATER | `environments/live/safety_gate.py:74 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SLIPPAGE-MULTIPLIER` | slippage_multiplier 설정값 | `1.0` 승수 | MEASURED_LATER | `environments/virtual/market/config.py:8 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-FEE-RATE-MULTIPLIER` | fee_rate_multiplier 설정값 | `1.0` 승수 | MEASURED_LATER | `environments/virtual/market/config.py:9 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LATENCY-MS` | 가상 처리 지연 | `50` 값 | MEASURED_LATER | `environments/virtual/market/config.py:14 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-FUTURES-BASIS-POINTS` | futures_basis_points 설정값 | `0.0` 포인트 | MEASURED_LATER | `environments/virtual/market/config.py:15 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-OPTION-QUOTE-QTY` | option_quote_qty 설정값 | `100` 계약 | MEASURED_LATER | `environments/virtual/market/config.py:16 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-SLIPPAGE-MULTIPLIER-CONFIG-1045` | slippage_multiplier 설정값 | `1.0` 승수 | MEASURED_LATER | `environments/virtual/market/reference_vms_market/config.py:8 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-FEE-RATE-MULTIPLIER-CONFIG-1046` | fee_rate_multiplier 설정값 | `1.0` 승수 | MEASURED_LATER | `environments/virtual/market/reference_vms_market/config.py:9 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-LATENCY-MS-CONFIG-1047` | 가상 처리 지연 | `50` 값 | MEASURED_LATER | `environments/virtual/market/reference_vms_market/config.py:14 HARDCODED` | C | 전략 런타임 기본값/manifest; 운영 활성화는 별도 gate | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `S3-RUNTIME-ENABLED` | S3 런타임 전략 활성화 기본값 | `False` bool | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:58 HARDCODED` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-CAPITAL-GATE-MIN` | 최소 계좌 자본 게이트 | `None` KRW | UNKNOWN | `core/strategy/track3_statistical_arbitrage.py:59 HARDCODED` | A | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-RISK-LIMITS-AVAILABLE` | 위험 한도 검증 완료 여부 | `False` bool | UNKNOWN | `core/strategy/track3_statistical_arbitrage.py:60 HARDCODED` | A | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-Z-ENTRY-CODE` | S3 코드 기본 진입 Z 기준 | `2.0` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:61 HARDCODED` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-Z-EXIT-CODE` | S3 코드 기본 청산 Z 기준 | `0.2` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:62 HARDCODED` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-Z-STOP-CODE` | S3 코드 기본 손절 Z 기준 | `3.5` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:63 HARDCODED` | A | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-MAX-HOLDING-TICKS-CODE` | S3 코드 최대 보유 평가 횟수 | `300` 평가 횟수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:64 HARDCODED` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-MIN-REQUIRED-PROFIT-CODE` | S3 최소 요구 순이익 | `15000.0` KRW | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:65 HARDCODED` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-BASE-ROUND-TRIP-COST-CODE` | S3 왕복 비용 기본 가정 | `10000.0` KRW | MEASURED_LATER | `core/strategy/track3_statistical_arbitrage.py:66 HARDCODED` | C | 합성 소스/측정 가정 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | N |
| `S5-CURRENT-EXECUTION-POLICY-APPROVED` | S5 신규 실행 정책 승인 게이트 | `False` bool | UNKNOWN | `core/strategy/track5_gap_divergence.py:64 HARDCODED` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | N |
| `S6-TIMEOUT-SPLIT` | S6 주문 제한시간 계산 방식 | `None` 정책 문자열 | UNKNOWN | `core/strategy/track6_order_lifecycle.py:41 HARDCODED` | B | 전략 런타임 기본값/게이트 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE` | S6 사전점검 불가 시 대체 처리 여부 | `True` bool | CHATGPT_DEFAULT | `core/strategy/track6_order_lifecycle.py:43 HARDCODED` | B | 전략 런타임 기본값/게이트 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-TRAILING-DRAWDOWN-CODE` | S7 고점 대비 이익 되돌림 비율 | `Decimal('0.10')` 비율 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:66 HARDCODED` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-PER-LEG-STOP-MULTIPLE` | S7 개별 옵션 손절 가격 배수 | `Decimal('0.50')` 배수 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:67 HARDCODED` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE` | S7 개별 옵션 이익보호 시작 배수 | `Decimal('2.0')` 배수 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:68 HARDCODED` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S2-VOLUME-ZSCORE-MAX` | 거래량 Z 점수 상한 | `3.0` Z-score | CHATGPT_DEFAULT | `core/strategy/track2_asymmetric_trap.py:326 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-U16-ADDITIONAL-RETRY-LIMIT` | U16 추가 재시도 최대 횟수 | `3` 회 | CHATGPT_DEFAULT | `core/strategy/track2_u16_repair_lifecycle.py:116 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S2-U16-REPAIR-DEADLINE` | U16 주문 복구 제한 시간 | `120` 초 | CHATGPT_DEFAULT | `core/strategy/track2_u16_repair_lifecycle.py:161 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S2 고정 매트릭스 및 S2 관련 회귀 + 전체 pytest | Y |
| `S3-HIGH-VOL-ENTRY-Z-FLOOR` | 고변동 구간 진입 Z 하한 | `2.2` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-HIGH-VOL-ENTRY-Z-MULTIPLIER` | 고변동 구간 진입 Z 배수 | `1.2` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER` | 고변동 구간 최소 이익 배수 | `1.5` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:240 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-EXTREME-MOVE-BLOCK-SENTINEL` | 극단 변동 구간 진입 차단 센티널 | `999.0` Z-score 센티널 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:243 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER` | 극단 변동 구간 최소 이익 배수 | `3.0` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:244 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-GAP-ENTRY-Z-FLOOR` | 갭 구간 진입 Z 하한 | `2.0` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-GAP-ENTRY-Z-MULTIPLIER` | 갭 구간 진입 Z 배수 | `1.1` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-GAP-MIN-PROFIT-MULTIPLIER` | 갭 구간 최소 이익 배수 | `1.3` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:248 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-NORMAL-ENTRY-Z-FLOOR` | 일반 구간 진입 Z 하한 | `1.5` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:251 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-SIZE-UP-QUANTITY` | 강한 신호 추가 진입 계약 수 | `2` 계약 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL` | A | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-SIZE-UP-Z-THRESHOLD` | 계약 수 확대 Z 기준 | `2.5` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-REENTRY-Z-DISTANCE-BLOCK` | 직전 청산 신호와의 최소 Z 거리 | `0.8` Z-score | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:262 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-GROSS-PROFIT-CAPTURE-RATIO` | 예상 총이익 계산 반영 비율 | `0.8` 비율 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:268 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-TRAILING-PROFIT-ACTIVATION-KRW` | 이익 보호 시작 고점 금액 | `30000.0` KRW | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:300 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-TRAILING-RATIO-2X-THRESHOLD` | 2배 이익 구간 구분 기준 | `2.0` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-TRAILING-RATIO-1-3X-THRESHOLD` | 1.3배 이익 구간 구분 기준 | `1.3` 배수 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-TRAILING-RETAIN-2X` | 2배 이익 구간 보존 비율 | `0.90` 비율 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-TRAILING-RETAIN-1-3X` | 1.3배 이익 구간 보존 비율 | `0.88` 비율 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-TRAILING-RETAIN-BASE` | 기본 이익 보존 비율 | `0.85` 비율 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-COOLDOWN-NORMAL-EXIT` | 일반 청산 후 재진입 대기 평가 횟수 | `20` 틱 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:296 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-COOLDOWN-STOP-EXIT` | 손절 후 재진입 대기 평가 횟수 | `40` 틱 | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:310 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-MINIMUM-NET-EXIT-KRW` | 청산 허용 최소 순손익 | `-5000.0` KRW | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:320 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-HIGH-VOL-PROFIT-BYPASS-KRW` | 고변동 구간 조기 청산 이익 기준 | `10000.0` KRW | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:321 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S3-GAP-PROFIT-BYPASS-KRW` | 갭 구간 조기 청산 이익 기준 | `5000.0` KRW | CHATGPT_DEFAULT | `core/strategy/track3_statistical_arbitrage.py:323 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `S4-BASECAMP-LOW-VOL-RATIO` | 저변동 베이스캠프 진입 비율 | `0.85` 배수 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:103 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-BASECAMP-HIGH-VOL-RATIO` | 고변동 베이스캠프 진입 비율 | `1.30` 배수 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:106 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-BASECAMP-STRIKE-OFFSET` | 베이스캠프 행사가 간격 | `2.5` 포인트 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:105 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-TRAILING-PROFIT-ACTIVATION-KRW` | 이익 보호 시작 고점 금액 | `30000` KRW | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:165 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-TRAILING-RATIO-2X-THRESHOLD` | 2배 이익 구간 구분 기준 | `2.0` 배수 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-TRAILING-RATIO-1-3X-THRESHOLD` | 1.3배 이익 구간 구분 기준 | `1.3` 배수 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-TRAILING-RETAIN-2X` | 2배 이익 구간 보존 비율 | `0.90` 비율 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-TRAILING-RETAIN-1-3X` | 1.3배 이익 구간 보존 비율 | `0.88` 비율 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S4-TRAILING-RETAIN-BASE` | 기본 이익 보존 비율 | `0.85` 비율 | CHATGPT_DEFAULT | `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S4 고정 매트릭스 및 S4 관련 회귀 + 전체 pytest | Y |
| `S5-INTRADAY-GAP-WINDOW` | 장중 갭 진입 허용 시간 | `30` 분 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:144 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MINIMUM-GAP-POINTS` | 갭 진입 최소 가격 차이 | `1.0` 포인트 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-EXPECTED-MOVE-MULTIPLIER` | 예상 변동폭 적용 배수 | `1.1` 배수 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-MAXIMUM-ABS-Z-SCORE` | 진입 차단 최대 절대 Z 점수 | `4.0` Z-score | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:151 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-TRAILING-TARGET-FLOOR` | 추적 목표 최소 폭 | `0.3` 포인트 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:392 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-TRAILING-REVERSAL-FLOOR` | 추적 반전 최소 폭 | `0.1` 포인트 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:393 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-PROFIT-RATIO-FULL-SCALE` | 전체 추적 배율 적용 이익 비율 | `1.0` 비율 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-PROFIT-RATIO-REDUCED-SCALE` | 축소 추적 배율 적용 이익 비율 | `0.3` 비율 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-TRAILING-SCALE-FULL` | 이익 구간 전체 추적 배율 | `0.67` 배수 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-TRAILING-SCALE-REDUCED` | 이익 구간 축소 추적 배율 | `0.80` 배수 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S5-OPTION-CLOSE-MIN-OPEN-TICKS` | 옵션 청산 전 최소 보유 평가 횟수 | `1` 틱 | CHATGPT_DEFAULT | `core/strategy/track5_gap_divergence.py:409 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S5 고정 매트릭스 및 S5 관련 회귀 + 전체 pytest | Y |
| `S6-TAKE-PROFIT-ACTIVATION-MULTIPLE` | 보험 옵션 이익 보호 시작 배수 | `Decimal('2.0')` 배수 | CHATGPT_DEFAULT | `core/strategy/track6_daily_tail_insurance.py:808 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S6-TRAILING-RETAIN-RATIO` | 고점 대비 보유 가격 비율 | `Decimal('0.90')` 비율 | CHATGPT_DEFAULT | `core/strategy/track6_daily_tail_insurance.py:818 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `S7-CALL-FOLLOWUP-TIMEOUT-MINUTES` | 풋 체결 후 콜 후속 진입 제한 시간 | `10` 분 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:325 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-ENTRY-CUTOFF-TIME` | 신규 진입 마감 시각 | `15:00:00` KST | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:321 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-ENTRY-CUTOFF-TIME-SECOND` | 후속 진입 마감 시각 | `15:00:00` KST | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:351 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-EXPIRY-CLOSE-TIME` | 만기일 그룹 청산 시각 | `1510` HHMM | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:386 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S7-VOLATILITY-ENTRY-MULTIPLIER` | 주간 보험 진입 변동성 배수 | `Decimal('1.3')` 배수 | CHATGPT_DEFAULT | `core/strategy/track7_volatility_skew_weekly_insurance.py:414 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S7 고정 매트릭스 및 S7 관련 회귀 + 전체 pytest | Y |
| `S8-PER-LEG-STOP-RATIO` | 개별 옵션 손절 비율 | `Decimal('0.50')` 비율 | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:205 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-TRAILING-ACTIVATION-MULTIPLE` | 개별 옵션 이익 보호 시작 배수 | `Decimal('2.0')` 배수 | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:207 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-RETRY-LIMIT` | 옵션 레그별 재시도 최대 횟수 | `3` 회 | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:528 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S8-RETRY-CONFIRMATION-TIMEOUT` | 재시도 전 체결 확인 대기 시간 | `600` 초 | CHATGPT_DEFAULT | `core/strategy/track8_macro_regime_monthly_strangle.py:530 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S8 고정 매트릭스 및 S8 관련 회귀 + 전체 pytest | Y |
| `S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS` | 스프레드 통계 계산 최소 관측 수 | `10` 건 | CHATGPT_DEFAULT | `core/analytics/track3.py:22 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S3 고정 매트릭스 및 S3 관련 회귀 + 전체 pytest | Y |
| `GLOBAL-MARKET-RETURN-WINDOW` | 시장 변동 측정 단기 관측 창 | `60` 관측값 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-BASELINE-WINDOW` | 시장 변동 기준 장기 관측 창 | `240` 관측값 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-MINIMUM-RETURN-WINDOW` | 시장 변동 계산 최소 관측 창 | `10` 관측값 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:34 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE` | 시장 급변 차단 가격 변동 비율 | `0.08` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:54 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설�� 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-CRASH-MOVE` | 급락 국면 가격 변동 비율 | `0.02` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-CRASH-VOL-RATIO` | 급락 국면 변동率 배수 | `2.5` 배수 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-HIGH-VOL-RATIO` | 고변동 국면 변동성 배수 | `1.4` 배수 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:58 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-FLASH-MOVE-RATIO` | 급격한 단기 움직임 감지 비율 | `0.005` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:89 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-STRESS-VOL-SCALE` | 시장 스트레스 변동성 정규화 배수 | `2.0` 배수 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-STRESS-VOL-WEIGHT` | 시장 스트레스 변동성 가중치 | `0.65` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-STRESS-DD-SCALE` | 시장 스트레스 낙폭 정규화 기준 | `0.10` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-STRESS-DD-WEIGHT` | 시장 스트레스 낙폭 가중치 | `0.25` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-MARKET-STRESS-FLASH-WEIGHT` | 시장 스트레스 급변 가중치 | `0.10` 비율 | CHATGPT_DEFAULT | `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-OPEN` | 정규장 시작 시각 | `time(9, 0)` KST | UNKNOWN | `core/market/session_policy.py:8 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-STABILIZATION-END` | 장 초반 안정화 종료 시각 | `time(9, 5)` KST | UNKNOWN | `core/market/session_policy.py:9 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-ENTRY-WINDOW-END` | 초기 진입 허용 구간 종료 시각 | `time(9, 30)` KST | UNKNOWN | `core/market/session_policy.py:10 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-LIMIT-CUTOFF` | 신규 진입 제한 시각 | `time(15, 0)` KST | UNKNOWN | `core/market/session_policy.py:11 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-MARKET-CUTOFF` | 시장 마감 청산 기준 시각 | `time(15, 15)` KST | UNKNOWN | `core/market/session_policy.py:12 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-PENDING-CANCEL-END` | 미체결 취소 마감 시각 | `time(15, 20)` KST | UNKNOWN | `core/market/session_policy.py:13 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `GLOBAL-SESSION-CLOSE` | 정규장 종료 시각 | `time(15, 30)` KST | UNKNOWN | `core/market/session_policy.py:14 HARDCODED` | B | 전략 런타임 기본값/게이트 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | Y |
| `S6-TAKE-PROFIT-SUPPRESSION-TIME` | S6 익절 억제 시각 | `15:12:00` KST | UNKNOWN | `core/strategy/engine/s6_rules.py:20 HARDCODED_LITERAL` | B | 전략 런타임 기본값/게이트 | S6 고정 매트릭스 및 S6 관련 회귀 + 전체 pytest | Y |
| `GLOBAL-VIRTUAL-VOLATILITY-SCALE` | 가상 시장 변동성 배율 | `1.0` 배수 | CHATGPT_DEFAULT | `environments/virtual/market/config.py:10 HARDCODED` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-GAP-PCT` | 가상 시장 갭 비율 | `0.0` 비율 | CHATGPT_DEFAULT | `environments/virtual/market/config.py:12 HARDCODED` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-BASE-SPREAD` | 가상 시장 기본 스프레드 | `0.05` 포인트 | MEASURED_LATER | `environments/virtual/market/config.py:13 HARDCODED` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-INITIAL-SPOT-PRICE` | 가상 시뮬레이터 초기 기준 가격 | `350.0` 포인트 | CHATGPT_DEFAULT | `environments/virtual/market/simulator_runtime.py:35 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-OPTION-PRICE-FLOOR` | 가상 옵션 이론가 최소 가격 | `0.01` 포인트 | MEASURED_LATER | `environments/virtual/market/simulator_runtime.py:103 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-EXPIRY-YEAR-FRACTION-FLOOR` | 가상 옵션 잔존만기 최소 연환산 비율 | `1.0 / 365.0` 연 비율 | CHATGPT_DEFAULT | `environments/virtual/market/simulator_runtime.py:129 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-SECONDS-PER-YEAR` | 가상 옵션 연간 초 환산 상수 | `31536000.0` 초 | QUANT_CONVENTION | `environments/virtual/market/simulator_runtime.py:129 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-IV-FLOOR` | 가상 옵션 최소 IV 가정 | `0.05` IV 비율 | MEASURED_LATER | `environments/virtual/market/simulator_runtime.py:130 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-IV-BASE` | 가상 옵션 기본 IV 가정 | `0.20` IV 비율 | MEASURED_LATER | `environments/virtual/market/simulator_runtime.py:130 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-STRIKE-GRID` | 가상 옵션 행사가 격자 간격 | `2.5` 포인트 | CHATGPT_DEFAULT | `environments/virtual/market/simulator_runtime.py:131 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-STRIKE-OFFSETS` | 가상 옵션 기준 행사가 주변 선택 간격 | `(-15.0, 0.0, 15.0)` 포인트 | CHATGPT_DEFAULT | `environments/virtual/market/simulator_runtime.py:137 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |
| `GLOBAL-VIRTUAL-QUOTE-HALF-SPREAD` | 가상 옵션 매수·매도 호가 반 스프레드 | `0.05` 포인트 | MEASURED_LATER | `environments/virtual/market/simulator_runtime.py:144 HARDCODED_LITERAL` | C | 합성 소스/측정 가정 | 공통 설정 영향 분석 후 관련 T1~T8 + 전체 pytest | N |

## 제외 기준

포함: manifest parameters/enabled, option-hedge risk values, validation_only config numeric/boolean/time/parameter-like values, 전략·risk·session·virtual broker decision-bearing class/module constants. 제외: tests fixture 수치, 로그/표시 형식, 인덱스/카운터/상태 저장 필드, 단순 데이터 필드 및 Raw/Canonical/Master/manifest 원본 데이터. 코드 검색은 이름 패턴 + 클래스/모듈 기본값/함수 기본 인수로 제한. Numeric literal AST screen: 1,062 comparison expressions across 141 files; selected only direct strategy/risk/synthetic-market policy constants after tracing their use. Excluded structural validation, positivity guards, identity/leg counts, indices, test fixtures, state counters, logging and replay-speed controls.

## A17 위임 결정 기록 (2026-12-07)

- 위임값 출처: USER_DELEGATED_QUANT_CONVENTION; 결정자: CHATGPT_DELEGATED
- 분류 결과: DECIDE_NOW 40개, KEEP_CURRENT 131개, MEASURE_LATER 0개, NO_CONVENTION_KEEP_SPEC 85개, NEEDS_USER_FACT 6개
- 값 변경 후보 41개; 사용자 입력 칸 262개 모두 공란.
- 실제 계좌 자본·실제 수수료·실제 증거금은 위임 범위 밖이다. 운영 KRW 설정은 null/fail-closed로 유지한다.
- 운영 설정·strategy-manifest·risk config·Raw/Canonical/Master·기존 validation-only 설정 변경: 0건.
- 공식 계약 승수 250,000/50,000, 틱 및 만기 규칙은 공식 기준을 유지했으며 위임 변경 대상이 아니다.

### 위험 한도 체계
| 항목 | 채택 기준값(DELEGATED) | 근거 | 한계 |
|---|---:|---|---|
| pair 최대 손실 | 0.5% C | 제시 범위의 보수 하단 | 실제 손실분포 미검증 |
| 동시 보유 총 위험 | 1.0% C | pair 한도의 두 배 | 동시 손실 상관 미검증 |
| 일 손실 중단 | 1.5% C | 1~2% 범위의 보수값 | 갭·체결 미끄러짐으로 초과 가능 |
| 주 손실 중단 | 3.0% C | 3~5% 범위의 보수값 | 주간 회복 보장 아님 |
| 최대 낙폭 중단 | 10.0% C | 제시된 약 10% 기준 | 안전 보증 아님 |
| 증거금 사용률 상한 | 30.0% C | 30~50% 범위의 보수 하단 | 실제 증거금 산식 미확인 |
| 전략별 옵션 프리미엄 | 0.5% C | pair 위험과 동일 | 숏옵션 꼬리위험 별도 |
| 전체 동시 옵션 프리미엄 | 1.0% C | 동시 위험 한도와 동일 | 실제 체결·담보 미확인 |

단조성 검증: 0.5% ≤ 1.0% ≤ 1.5% ≤ 3.0% ≤ 10.0% — PASS.

### 필요 자본 환산표
공식: 필요 자본 = reserve ÷ 적용 위험 비율. 아래는 합성 reserve의 참고 환산이며 실제 자본 추정이 아니다.
| Reserve 대상 | Reserve (원) | 자본 0.5% 기준 | 자본 1.0% 기준 | 자본 1.5% 기준 | 자본 3.0% 기준 | 자본 10.0% 기준 |
|---|---:|---:|---:|---:|---:|---:|
| S6 pair reserve | 607,266 | 121,453,200 | 60,726,600 | 40,484,400 | 20,242,200 | 6,072,660 |
| S9 pair reserve | 1,040,500 | 208,100,000 | 104,050,000 | 69,366,667 | 34,683,334 | 10,405,000 |
| S6+S9 hypothetical concurrent reserve | 1,647,766 | 329,553,200 | 164,776,600 | 109,851,067 | 54,925,534 | 16,477,660 |
| A14 synthetic portfolio peak reserve | 3,997,766 | 799,553,200 | 399,776,600 | 266,517,734 | 133,258,867 | 39,977,660 |

### 동시 운용 reserve 비교
| 대상 | Reserve | 5백만원 SYNTHETIC_ACCOUNT 기준 예산 | 초과 배수 | 판정 |
|---|---:|---:|---:|---|
| S6 단독 pair | 607,266원 | pair 25,000원 | 24.29배 | 초과 |
| S9 단독 pair | 1,040,500원 | pair 25,000원 | 41.62배 | 초과 |
| S6+S9 가상 동시 | 1,647,766원 | 동시 50,000원 | 32.96배 | 초과·동시 운용 미승인 |
| A14 합성 포트폴리오 peak | 3,997,766원 | 동시 50,000원 | 79.96배 | 초과·합성 결과만 |

S6→S9는 기존 사용자 결정에 따라 전략별 순차 격리 검증이며 동시 실행 승인이 아니다. S6+S9 합계는 자본 환산용 가상 비교다.

### S1~S9 전략별 결정 요약
| 전략 | 채택/유지 핵심 | 근거·한계 |
|---|---|---|
| S1 | short/hedge 수량 1계약 후보; step 2.5pt·offset 7.5pt·DTE 4 유지 | 최소 수량 우선; 수량 후보는 미적용 |
| S2 | stop loss -30%, 2회/일, cooldown 15분 및 trailing tier 유지; bare-class null 유지 | 손절은 25~50% 범위; registry 주입과 bare default scope 분리 |
| S3 | runtime Z 2/0.2/3.5, max 300 evaluation ticks 유지; size-up 1계약 후보 | Virtual Z 0.5/60분과 scope·단위가 달라 통합하지 않음; spread 정의는 현행 spec 유지 |
| S4 | 기본 런타임 비활성·0 위험 한도 유지 | manifest enabled는 metadata이며 활성화 승인이 아님 |
| S5 | entry 1계약·mini futures 1계약 후보; D2-D8 기존 validation-only 승인 범위 유지 | 실전 진입·운영 승인 아님 |
| S6 | 1계약, pair 위험 0.5% C, 2x take-profit·0.90 trailing retain 유지 | per_order는 No.1953의 기존 사용자 validation-only 결정 |
| S7 | trailing drawdown 0.10 권고; stop 50%, activation 2x, cutoff 15:00 유지 | manifest 0.20과 OPEN_MISMATCH 유지, 미적용 |
| S8 | CALL/PUT 1계약, high-vol PUT 1 후보, stop 50%, activation 2x, retain 0.85 유지 | margin cap 30% 후보; 실제 증거금 미확인 |
| S9 | effective entry 15:00 KST 권고, opening move ±1.00% spec 유지 | manifest legacy 15:10 OPEN_MISMATCH; 기본 런타임 비활성 |

### manifest 변경 후보 — 이번 작업 미반영
| ID | 현재값 | 권고값 |
|---|---:|---:|
| S1-MAX-OPEN-SHORT-CONTRACTS | 10 | 1 |
| S5-MINI-FUTURES-QUANTITY | 5 | 1 |
| S7-TRAILING-DRAWDOWN | 0.20 | 0.1 |
| S8-MACRO-HEDGE-MARGIN-LIMIT | 0.85 | 0.3 |
| S9-ENTRY-TIME | 15:10 | 15:00 KST |

### 262개 항목별 결정
| ID | 전략 | A/B | 현재값 | 분류 | 채택 기준값 | 출처 라벨 | 근거 | 한계 |
|---|---|---|---:|---|---:|---|---|---|
| S1-ENABLED | S1 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S1-SHORT-STEP-POINTS | S1 | B | 2.5 | KEEP_CURRENT | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S1-SHORT-OFFSET-POINTS | S1 | B | 7.5 | NO_CONVENTION_KEEP_SPEC | 7.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S1-MAX-OPEN-SHORT-CONTRACTS | S1 | B | 10 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S1-SHORT-QUANTITY-PER-CROSSING | S1 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S1-DTE-CUTOFF | S1 | B | 4.0 | KEEP_CURRENT | 4.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-ENABLED | S2 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S2-ENTRY-QUANTITY | S2 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최�� 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S2-MAX-DAILY-ENTRIES | S2 | B | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S2-COOLDOWN | S2 | B | PT15M | KEEP_CURRENT | PT15M | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-STOP-LOSS-RATIO | S2 | A | -0.30 | KEEP_CURRENT | -0.30 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S2-LOW-VOL-THRESHOLD-RATIO | S2 | B | 0.85 | KEEP_CURRENT | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-WIDE-SHORT-OFFSET | S2 | B | 10.0 | NO_CONVENTION_KEEP_SPEC | 10.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-WIDE-LONG-OFFSET | S2 | B | 5.0 | NO_CONVENTION_KEEP_SPEC | 5.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-NARROW-SHORT-OFFSET | S2 | B | 7.5 | NO_CONVENTION_KEEP_SPEC | 7.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-NARROW-LONG-OFFSET | S2 | B | 2.5 | NO_CONVENTION_KEEP_SPEC | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-TRAILING-TIER-MID | S2 | B | 0.50 | NO_CONVENTION_KEEP_SPEC | 0.50 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-TRAILING-TIER-HIGH | S2 | B | 1.0 | NO_CONVENTION_KEEP_SPEC | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-TRAILING-RETAIN-LOW-PNL | S2 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-TRAILING-RETAIN-MID-PNL | S2 | B | 0.88 | NO_CONVENTION_KEEP_SPEC | 0.88 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-TRAILING-RETAIN-HIGH-PNL | S2 | B | 0.90 | NO_CONVENTION_KEEP_SPEC | 0.90 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-OBI-NEUTRAL-THRESHOLD | S2 | B | 0.5 | KEEP_CURRENT | 0.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-BASIS-MIN-THRESHOLD | S2 | B | 0.3 | KEEP_CURRENT | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-POC-DISTANCE-THRESHOLD | S2 | B | 1.0 | KEEP_CURRENT | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-ENABLED | S3 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S3-Z-ENTRY-THRESHOLD | S3 | B | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 현재 진입 Z 기준은 통상 약 2 부근이며 기존 전략 검증값을 유지한다. | 분포 변화·표본 부족에 따라 신호 품질은 달라진다. |
| S3-RUNTIME-Z-EXIT-THRESHOLD | S3 | B | 0.2 | KEEP_CURRENT | 0.2 | USER_DELEGATED_QUANT_CONVENTION | 실행 코드의 청산 Z=0.2는 기존 런타임 기준으로 유지한다. | 별도 합성 Virtual 모델의 0.5는 단위·범위가 달라 자동 통합하지 않는다. |
| S3-Z-STOP-LOSS-THRESHOLD | S3 | A | 3.5 | KEEP_CURRENT | 3.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S3-MIN-REQUIRED-PROFIT | S3 | B | 15000 | NO_CONVENTION_KEEP_SPEC | 15000 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-BASE-ROUND-TRIP-COST | S3 | B | 10000 | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 현재 10,000원은 합성 왕복비용 가정이며 실제 거래소·브로커 수수료표가 확인되지 않았다. | 실제 수수료 입력 전 손익·최소 이익 기준을 실거래 비용으로 해석하지 않는다. |
| S4-ENABLED | S4 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S4-EQUITY-THRESHOLD | S4 | B | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S5-ENABLED | S5 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S5-Z-THRESHOLD | S5 | B | 1.5 | KEEP_CURRENT | 1.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S5-ENTRY-QUANTITY | S5 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S5-MINI-FUTURES-QUANTITY | S5 | A | 5 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S5-MAX-OPEN-EVALUATIONS | S5 | B | 30 | KEEP_CURRENT | 30 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S6-ENABLED | S6 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S6-INSURANCE-QTY | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S7-ENABLED | S7 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S7-INSURANCE-QTY | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S7-STRIKE-OFFSET | S7 | B | 12.5 | NO_CONVENTION_KEEP_SPEC | 12.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S7-TRAILING-DRAWDOWN | S7 | B | 0.20 | DECIDE_NOW | 0.1 | USER_DELEGATED_QUANT_CONVENTION | 이익 활성화 후 되돌림 허용폭은 manifest 주입값 20%보다 작은 10%를 권고해 이익 반환을 줄인다. | 10%는 조기 청산·노이즈 청산을 늘릴 수 있으며 manifest 20%와 불일치는 그대로 남긴다. |
| S8-ENABLED | S8 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S8-PROFIT-TARGET | S8 | B | 300000 | NO_CONVENTION_KEEP_SPEC | 300000 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-DTE-ENTRY | S8 | B | 15 | KEEP_CURRENT | 15 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S8-MIN-BUDGET | S8 | A | 200000 | KEEP_CURRENT | 200000 | USER_DELEGATED_QUANT_CONVENTION | S8 최소 예산은 전략 사양/합성 검증 기준값으로 현행을 유지한다. | 실제 계좌 자본·옵션 프리미엄·증거금이 아니며 운영 예산 승인으로 해석하지 않는다. |
| S8-BASE-CALL-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S8-TAKE-PROFIT-RETAIN-RATIO | S8 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-MACRO-HEDGE-MARGIN-LIMIT | S8 | A | 0.85 | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | S8 증거금 상한 85%는 보수 범위를 벗어나므로 30% 후보로 낮춘다. | 실제 담보 확인 전 운영 적용하지 않는다. |
| S8-EXPIRY-HOLD-DTE-CUTOFF | S8 | B | 4 | KEEP_CURRENT | 4 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S9-ENABLED | S9 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S9-ENTRY-TIME | S9 | B | 15:10 | NO_CONVENTION_KEEP_SPEC | 15:00 KST | USER_DELEGATED_QUANT_CONVENTION | S9 독립 정책, 실행 코드 및 기존 결정 No.1661이 15:00을 사용하므로 유효 실행 기준을 유지한다. | manifest legacy 15:10은 OPEN_MISMATCH로 남기며 이번 작업에서 manifest를 수정하지 않는다. |
| GLOBAL-CONFIGURED-CAPITAL-KRW | GLOBAL | A | 50000000 | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계좌 자본은 사용자만 아는 사실이므로 위임으로 추정하거나 5천만원 기본값을 실자본으로 사용하지 않는다. | 사용자 자본 확인 전 운영 capital 및 금액 한도는 null/fail-closed로 유지한다. |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW | GLOBAL | A | 2500000 | DECIDE_NOW | 1.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 전체 옵션 프리미엄 예산은 동시 위험 한도와 같은 1.0% C로 제한한다. | 실제 C 입력 전 KRW 금액은 산출하거나 운영값으로 쓰지 않는다. |
| GLOBAL-MAX-TOTAL-LOSS-KRW | GLOBAL | A | 2500000 | DECIDE_NOW | 10.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 최대 낙폭 중단은 제시된 약 10% 기준을 채택한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO | GLOBAL | A | 0.50 | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 증거금 사용률은 30~50% 범위의 보수 하단 30% C로 정한다. | 실제 계약별 증거금 산식은 확인되지 않았다. |
| GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW | GLOBAL | A | 2500000 | DECIDE_NOW | 1.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 동시 위험 예산은 1.0% C로 제한한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69 | GLOBAL | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | 전략별 프리미엄 예산은 pair 위험 한도와 같은 0.5% C로 둔다. | 숏옵션 꼬리위험은 프리미엄 예산만으로 제한되지 않는다. |
| GLOBAL-MAX-LOSS-KRW | GLOBAL | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | pair당 최대 손실 예산은 보수적인 0.5% C로 둔다. | 실제 손실 분포·갭·체결 비용은 검증되지 않았다. |
| GLOBAL-MAX-CONCURRENT-POSITIONS | GLOBAL | A | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S1-ENABLED-OPTION-HEDGE-RISK-V1-72 | S1 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S1-MAX-GROSS-PREMIUM-OUTLAY-KRW | S1 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S1 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S1-MAX-LOSS-KRW | S1 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S1 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S1-MAX-CONCURRENT-POSITIONS | S1 | A | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S2-ENABLED-OPTION-HEDGE-RISK-V1-76 | S2 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S2-MAX-GROSS-PREMIUM-OUTLAY-KRW | S2 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S2 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S2-MAX-LOSS-KRW | S2 | A | 500000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S2 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S2-MAX-CONCURRENT-POSITIONS | S2 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S3-ENABLED-OPTION-HEDGE-RISK-V1-80 | S3 | B | false | KEEP_CURRENT | false | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S3-MAX-GROSS-PREMIUM-OUTLAY-KRW | S3 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S3는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S3-MAX-LOSS-KRW | S3 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S3는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S3-MAX-CONCURRENT-POSITIONS | S3 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S3는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S4-ENABLED-OPTION-HEDGE-RISK-V1-84 | S4 | B | false | KEEP_CURRENT | false | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S4-MAX-GROSS-PREMIUM-OUTLAY-KRW | S4 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S4는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S4-MAX-LOSS-KRW | S4 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S4는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S4-MAX-CONCURRENT-POSITIONS | S4 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S4는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S5-ENABLED-OPTION-HEDGE-RISK-V1-88 | S5 | B | false | KEEP_CURRENT | false | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S5-MAX-GROSS-PREMIUM-OUTLAY-KRW | S5 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S5는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S5-MAX-LOSS-KRW | S5 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S5는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S5-MAX-CONCURRENT-POSITIONS | S5 | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | S5는 현재 기본 진입 차단/비활성 범위이므로 0 한도를 유지한다. | 0은 전략 활성화 승인이나 손실 위험이 0이라는 의미가 아니다. |
| S6-ENABLED-OPTION-HEDGE-RISK-V1-92 | S6 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S6-MAX-GROSS-PREMIUM-OUTLAY-KRW | S6 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S6 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S6-MAX-LOSS-KRW | S6 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S6 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S6-MAX-CONCURRENT-POSITIONS | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S7-ENABLED-OPTION-HEDGE-RISK-V1-96 | S7 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S7-MAX-GROSS-PREMIUM-OUTLAY-KRW | S7 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S7 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S7-MAX-LOSS-KRW | S7 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S7 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S7-MAX-CONCURRENT-POSITIONS | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S8-ENABLED-OPTION-HEDGE-RISK-V1-100 | S8 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S8-MAX-GROSS-PREMIUM-OUTLAY-KRW | S8 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S8 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S8-MAX-LOSS-KRW | S8 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S8 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S8-MAX-CONCURRENT-POSITIONS | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S9-ENABLED-OPTION-HEDGE-RISK-V1-104 | S9 | B | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S9-MAX-GROSS-PREMIUM-OUTLAY-KRW | S9 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S9 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S9-MAX-LOSS-KRW | S9 | A | 250000 | DECIDE_NOW | 0.5% × 실제 계좌 자본 C / pair | USER_DELEGATED_QUANT_CONVENTION | S9 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | 현재 KRW 값은 기존 validation-only 가정이며 실제 자본 입력 전 운영 금액으로 사용하지 않는다. |
| S9-MAX-CONCURRENT-POSITIONS | S9 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| GLOBAL-FAIL-CLOSED-ON-MISSING-IDENTITY-QUOTE-OR-RISK-CALCULATION | GLOBAL | A | true | KEEP_CURRENT | true | USER_DELEGATED_QUANT_CONVENTION | 필수 식별·호가·위험 계산 누락 시 차단하는 안전 동작을 유지한다. | 정상 데이터에서의 주문 품질은 별도 검증이 필요하다. |
| GLOBAL-CAPITAL-KRW | GLOBAL | A | null | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계좌 자본은 사용자만 아는 사실이므로 위임으로 추정하거나 5천만원 기본값을 실자본으로 사용하지 않는다. | 사용자 자본 확인 전 운영 capital 및 금액 한도는 null/fail-closed로 유지한다. |
| GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118 | GLOBAL | A | null | DECIDE_NOW | 10.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | A13 최대 손실 가정은 최대 낙폭 중단 10% C로 표현한다. | 운영 설정의 KRW 값은 null/fail-closed로 유지한다. |
| GLOBAL-DAILY-RISK-KRW | GLOBAL | A | null | DECIDE_NOW | 1.5% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 일 위험 한도는 1.5% C로 통일한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. |
| GLOBAL-WEEKLY-RISK-KRW | GLOBAL | A | null | DECIDE_NOW | 3.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 주 위험 한도는 3.0% C로 통일한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. |
| GLOBAL-CONCURRENT-RISK-KRW | GLOBAL | A | null | DECIDE_NOW | 1.0% × 실제 계좌 자본 C | USER_DELEGATED_QUANT_CONVENTION | 동시 위험 한도는 1.0% C로 통일한다. | 실제 C 입력 전 KRW 운영값은 null/fail-closed다. |
| S6-MARGIN-INCLUDED | S6 | A | false | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계약별 증거금·담보 포함 여부는 계좌와 상품 조건 확인이 필요하다. | 합성 margin 가정은 실계좌 증거금으로 승격하지 않는다. |
| S1-PROVISIONAL-BASE-QTY-PER-LEG | S1 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S1-PROVISIONAL-SHORT-STEP-PT | S1 | B | 2.5 | KEEP_CURRENT | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S1-PROVISIONAL-SHORT-OFFSET-PT | S1 | B | 7.5 | NO_CONVENTION_KEEP_SPEC | 7.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S1-PROVISIONAL-TOTAL-SHORT-CAP | S1 | B | 10 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S1-HEDGE-TRIGGER-DISTANCE-PT | S1 | B | null | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. |
| S3-ENTRY-ABS-Z | S3 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 진입 Z 기준은 통상 약 2 부근이며 기존 전략 검증값을 유지한다. | 분포 변화·표본 부족에 따라 신호 품질은 달라진다. |
| S3-VALIDATION-CONVERGENCE-EXIT-ABS-Z | S3 | B | 0.5 | NO_CONVENTION_KEEP_SPEC | 0.5 | USER_DELEGATED_QUANT_CONVENTION | 격리 합성 Virtual 검증의 청산 Z=0.5는 해당 모델 사양으로 보존한다. | 실행 런타임의 Z=0.2와 다른 scope이며 동일 설정으로 취급하지 않는다. |
| S3-STOP-ABS-Z | S3 | B | 3.5 | KEEP_CURRENT | 3.5 | USER_DELEGATED_QUANT_CONVENTION | 현재 손절 Z 기준은 통상 3~3.5 부근의 보수 경계로 유지한다. | 분포·공적분 관계 변화에 대한 별도 안정성 검증이 필요하다. |
| S3-VALIDATION-MAX-HOLD-MINUTES | S3 | B | 60 | KEEP_CURRENT | 60 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S7-QUANTITY-PER-LEG | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S7-TRAILING-RETAIN-RATIO | S7 | B | 0.8 | NO_CONVENTION_KEEP_SPEC | 0.8 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S7-SYNTHETIC-BUDGET-KRW | S7 | A | 3300000 | KEEP_CURRENT | 3300000 | USER_DELEGATED_QUANT_CONVENTION | 합성 검증 예산은 기존 시나리오 재현성을 위해 그대로 둔다. | 합성 예산은 실제 계좌 자본·손실 한도가 아니다. |
| S8-NORMAL-CALL-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S8-NORMAL-PUT-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S8-HIGH-VOL-CALL-QTY | S8 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S8-HIGH-VOL-PUT-QTY | S8 | A | 2 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S8-TRAILING-RETAIN-RATIO | S8 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-DTE-ENTRY-MINIMUM | S8 | B | 10 | KEEP_CURRENT | 10 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S8-SYNTHETIC-BUDGET-KRW | S8 | A | 2300000 | KEEP_CURRENT | 2300000 | USER_DELEGATED_QUANT_CONVENTION | 합성 검증 예산은 기존 시나리오 재현성을 위해 그대로 둔다. | 합성 예산은 실제 계좌 자본·손실 한도가 아니다. |
| GLOBAL-MAX-ORDER-QTY | GLOBAL | A | 50 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966 | GLOBAL | A | Decimal('0.85') | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 현재 85%는 제시 범위를 벗어나므로 30% 후보를 둔다. | 코드 기본값은 변경하지 않고 후보로만 기록한다. |
| S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969 | S2 | A | None | KEEP_CURRENT | null | USER_DELEGATED_QUANT_CONVENTION | bare class 기본값 None은 fail-closed로 유지하고 표준 registry 인스턴스에는 manifest -0.30이 주입된다. | bare class와 registry 인스턴스의 범위 차이를 자동 정렬하지 않으며 기본 활성화 승인이 아니다. |
| S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971 | S2 | B | None | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. |
| S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974 | S1 | B | Decimal('2.5') | KEEP_CURRENT | Decimal('2.5') | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975 | S1 | B | Decimal('7.5') | NO_CONVENTION_KEEP_SPEC | Decimal('7.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976 | S1 | B | 10 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S1-MAX-HEDGE-ALLOWED | S1 | A | 20 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978 | S2 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979 | S2 | B | 2 | KEEP_CURRENT | 2 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980 | S2 | A | None | KEEP_CURRENT | null | USER_DELEGATED_QUANT_CONVENTION | bare class 기본값 None은 fail-closed로 유지하고 표준 registry 인스턴스에는 manifest -0.30이 주입된다. | bare class와 registry 인스턴스의 범위 차이를 자동 정렬하지 않으며 기본 활성화 승인이 아니다. |
| S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981 | S2 | B | 0.85 | KEEP_CURRENT | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982 | S2 | B | Decimal('10.0') | NO_CONVENTION_KEEP_SPEC | Decimal('10.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983 | S2 | B | Decimal('5.0') | NO_CONVENTION_KEEP_SPEC | Decimal('5.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984 | S2 | B | Decimal('7.5') | NO_CONVENTION_KEEP_SPEC | Decimal('7.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985 | S2 | B | Decimal('2.5') | NO_CONVENTION_KEEP_SPEC | Decimal('2.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987 | S2 | B | None | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. |
| S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988 | S2 | B | Decimal('0.5') | KEEP_CURRENT | Decimal('0.5') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989 | S2 | B | Decimal('0.3') | KEEP_CURRENT | Decimal('0.3') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990 | S2 | B | Decimal('1.0') | KEEP_CURRENT | Decimal('1.0') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-RETRY-INTERVAL-SECONDS | S2 | B | None | NO_CONVENTION_KEEP_SPEC | UNDECIDED | UNDECIDED_NO_CONVENTION | 전략 고유 규칙이며 통상 기준이나 승인된 현재 숫자 근거가 없어 임의 값을 정하지 않는다. | 근거가 확보될 때까지 null/fail-closed 또는 현행 사양을 유지하며 숫자를 추정하지 않는다. |
| S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994 | S4 | B | Decimal('0') | KEEP_CURRENT | Decimal('0') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995 | S5 | A | 2 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996 | S5 | A | 5 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S5-EXIT-PROPOSAL-QUANTITY | S5 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998 | S5 | B | Decimal('1.5') | KEEP_CURRENT | Decimal('1.5') | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000 | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S6-ORDER-TIMEOUT-SECONDS | S6 | B | 600 | KEEP_CURRENT | 600 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT | S6 | B | False | KEEP_CURRENT | False | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003 | S7 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004 | S7 | B | Decimal('12.5') | NO_CONVENTION_KEEP_SPEC | Decimal('12.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005 | S8 | A | None | KEEP_CURRENT | None | USER_DELEGATED_QUANT_CONVENTION | S8 최소 예산은 전략 사양/합성 검증 기준값으로 현행을 유지한다. | 실제 계좌 자본·옵션 프리미엄·증거금이 아니며 운영 예산 승인으로 해석하지 않는다. |
| S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008 | S8 | B | Decimal('0.85') | NO_CONVENTION_KEEP_SPEC | Decimal('0.85') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009 | S8 | A | Decimal('0.85') | DECIDE_NOW | 0.3 | USER_DELEGATED_QUANT_CONVENTION | S8 코드 기본값도 30% 후보로 정렬한다. | manifest·코드 기본값은 이번 작업에서 수정하지 않는다. |
| S9-ENTRY-EVALUATION-TIME | S9 | B | time(15, 0) | KEEP_CURRENT | time(15, 0) | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014 | S9 | B | Decimal('0.01') | NO_CONVENTION_KEEP_SPEC | Decimal('0.01') | USER_DELEGATED_QUANT_CONVENTION | S9 오프닝 쇼크 경계 ±1.00%는 전략 고유 사양을 유지한다. | 일반 퀀트 경험칙만으로 최적 경계를 도출할 수 없다. |
| S6-INSURANCE-QTY-S6-ENGINE-1018 | S6 | A | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019 | S7 | B | Decimal('12.5') | NO_CONVENTION_KEEP_SPEC | Decimal('12.5') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S7-TRACK7-ORDER-TIMEOUT-SECONDS | S7 | B | None | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 브로커 ACK·체결 지연 특성이 측정되지 않아 timeout 값을 통상값만으로 확정하지 않는다. | 실제 실행 품질 측정 전 null/fail-closed를 유지한다. |
| GLOBAL-PER-TRADE-RISK-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.005 | USER_DELEGATED_QUANT_CONVENTION | pair당 손실 한도는 통상 범위의 보수 하단 0.5% C로 정한다. | 수익성·실제 손실분포를 보증하지 않는다. |
| GLOBAL-DAILY-LOSS-LIMIT-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.015 | USER_DELEGATED_QUANT_CONVENTION | 일 손실 한도는 1~2% 범위의 보수값 1.5% C로 정한다. | 갭·체결 미끄러짐으로 중단선을 넘을 수 있다. |
| GLOBAL-WEEKLY-LOSS-LIMIT-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.03 | USER_DELEGATED_QUANT_CONVENTION | 주 손실 한도는 3~5% 범위의 보수값 3.0% C로 정한다. | 주간 손실 회복을 보장하지 않는다. |
| GLOBAL-MAX-CONCURRENT-RISK-RATIO | GLOBAL | A | None | DECIDE_NOW | 0.01 | USER_DELEGATED_QUANT_CONVENTION | 동시 위험은 pair 한도의 두 배인 1.0% C로 제한한다. | 포지션 간 손실 상관은 실측되지 않았다. |
| GLOBAL-MAX-ORDER-QUANTITY | GLOBAL | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| GLOBAL-MAX-DAILY-LOSS | GLOBAL | A | 0.0 | KEEP_CURRENT | 0.0 | USER_DELEGATED_QUANT_CONVENTION | 0/false는 현재 비활성·fail-closed 경계를 보존한다. | 활성화나 한도 해제의 근거로 해석하지 않는다. |
| GLOBAL-MAX-POSITION-QUANTITY | GLOBAL | A | 0 | KEEP_CURRENT | 0 | USER_DELEGATED_QUANT_CONVENTION | 기존 1계약 설정은 최소 정수 단위 원칙과 일치해 유지한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니다. |
| S3-RUNTIME-ENABLED | S3 | B | False | KEEP_CURRENT | False | USER_DELEGATED_QUANT_CONVENTION | enabled 메타데이터와 런타임 fail-closed gate를 구분하고 현재 상태를 보존한다. | manifest의 true는 기본 런타임 활성화 허가가 아니며 S4/S9 활성화 금지 유지. |
| S3-CAPITAL-GATE-MIN | S3 | A | None | NEEDS_USER_FACT | null | NEEDS_USER_FACT | 실제 계좌 자본은 사용자만 아는 사실이므로 위임으로 추정하거나 5천만원 기본값을 실자본으로 사용하지 않는다. | 사용자 자본 확인 전 운영 capital 및 금액 한도는 null/fail-closed로 유지한다. |
| S3-RISK-LIMITS-AVAILABLE | S3 | A | False | KEEP_CURRENT | False | USER_DELEGATED_QUANT_CONVENTION | 0/false는 현재 비활성·fail-closed 경계를 보존한다. | 활성화나 한도 해제의 근거로 해석하지 않는다. |
| S3-Z-ENTRY-CODE | S3 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 진입 Z 기준은 통상 약 2 부근이며 기존 전략 검증값을 유지한다. | 분포 변화·표본 부족에 따라 신호 품질은 달라진다. |
| S3-Z-EXIT-CODE | S3 | B | 0.2 | KEEP_CURRENT | 0.2 | USER_DELEGATED_QUANT_CONVENTION | 실행 코드의 청산 Z=0.2는 기존 런타임 기준으로 유지한다. | 별도 합성 Virtual 모델의 0.5는 단위·범위가 달라 자동 통합하지 않는다. |
| S3-Z-STOP-CODE | S3 | A | 3.5 | KEEP_CURRENT | 3.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 검증/설정의 현재 경계를 바꾸지 않고 보존한다. | 운영 적용 적합성이나 계좌별 적절성이 입증된 것은 아니다. |
| S3-MAX-HOLDING-TICKS-CODE | S3 | B | 300 | KEEP_CURRENT | 300 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-MIN-REQUIRED-PROFIT-CODE | S3 | B | 15000.0 | NO_CONVENTION_KEEP_SPEC | 15000.0 | USER_DELEGATED_QUANT_CONVENTION | 전�� 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S6-TIMEOUT-SPLIT | S6 | B | None | KEEP_CURRENT | per_order | USER_DIRECT_DECISION | 사용자가 No.1953에서 S6 validation-only 후보로 timeout_split=per_order를 직접 채택했다. | 이전 사용자 결정은 S6 validation-only/synthetic 범위에만 적용되며 Live 운영 승인이 아니다. |
| S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE | S6 | B | True | KEEP_CURRENT | True | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S7-TRAILING-DRAWDOWN-CODE | S7 | B | Decimal('0.10') | KEEP_CURRENT | 0.10 | USER_DELEGATED_QUANT_CONVENTION | 코드 기본 0.10은 보수적 되돌림 제한으로 유지한다. | manifest 주입값 0.20과의 불일치는 해결된 것이 아니다. |
| S7-PER-LEG-STOP-MULTIPLE | S7 | B | Decimal('0.50') | KEEP_CURRENT | Decimal('0.50') | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE | S7 | B | Decimal('2.0') | NO_CONVENTION_KEEP_SPEC | Decimal('2.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-VOLUME-ZSCORE-MAX | S2 | B | 3.0 | NO_CONVENTION_KEEP_SPEC | 3.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S2-U16-ADDITIONAL-RETRY-LIMIT | S2 | B | 3 | KEEP_CURRENT | 3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S2-U16-REPAIR-DEADLINE | S2 | B | 120 | KEEP_CURRENT | 120 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S3-HIGH-VOL-ENTRY-Z-FLOOR | S3 | B | 2.2 | NO_CONVENTION_KEEP_SPEC | 2.2 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-HIGH-VOL-ENTRY-Z-MULTIPLIER | S3 | B | 1.2 | NO_CONVENTION_KEEP_SPEC | 1.2 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER | S3 | B | 1.5 | NO_CONVENTION_KEEP_SPEC | 1.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-EXTREME-MOVE-BLOCK-SENTINEL | S3 | B | 999.0 | NO_CONVENTION_KEEP_SPEC | 999.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER | S3 | B | 3.0 | NO_CONVENTION_KEEP_SPEC | 3.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-GAP-ENTRY-Z-FLOOR | S3 | B | 2.0 | NO_CONVENTION_KEEP_SPEC | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-GAP-ENTRY-Z-MULTIPLIER | S3 | B | 1.1 | NO_CONVENTION_KEEP_SPEC | 1.1 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-GAP-MIN-PROFIT-MULTIPLIER | S3 | B | 1.3 | NO_CONVENTION_KEEP_SPEC | 1.3 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-NORMAL-ENTRY-Z-FLOOR | S3 | B | 1.5 | NO_CONVENTION_KEEP_SPEC | 1.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-SIZE-UP-QUANTITY | S3 | A | 2 | DECIDE_NOW | 1 | USER_DELEGATED_QUANT_CONVENTION | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | 1계약도 손실·증거금 부담이 작다는 뜻은 아니며 실제 자본 확인 전 운영 적용하지 않는다. |
| S3-SIZE-UP-Z-THRESHOLD | S3 | B | 2.5 | KEEP_CURRENT | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-REENTRY-Z-DISTANCE-BLOCK | S3 | B | 0.8 | KEEP_CURRENT | 0.8 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S3-GROSS-PROFIT-CAPTURE-RATIO | S3 | B | 0.8 | NO_CONVENTION_KEEP_SPEC | 0.8 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-TRAILING-PROFIT-ACTIVATION-KRW | S3 | B | 30000.0 | NO_CONVENTION_KEEP_SPEC | 30000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-TRAILING-RATIO-2X-THRESHOLD | S3 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-TRAILING-RATIO-1-3X-THRESHOLD | S3 | B | 1.3 | KEEP_CURRENT | 1.3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-TRAILING-RETAIN-2X | S3 | B | 0.90 | NO_CONVENTION_KEEP_SPEC | 0.90 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-TRAILING-RETAIN-1-3X | S3 | B | 0.88 | NO_CONVENTION_KEEP_SPEC | 0.88 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-TRAILING-RETAIN-BASE | S3 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-COOLDOWN-NORMAL-EXIT | S3 | B | 20 | KEEP_CURRENT | 20 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-COOLDOWN-STOP-EXIT | S3 | B | 40 | KEEP_CURRENT | 40 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-MINIMUM-NET-EXIT-KRW | S3 | B | -5000.0 | KEEP_CURRENT | -5000.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S3-HIGH-VOL-PROFIT-BYPASS-KRW | S3 | B | 10000.0 | NO_CONVENTION_KEEP_SPEC | 10000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S3-GAP-PROFIT-BYPASS-KRW | S3 | B | 5000.0 | NO_CONVENTION_KEEP_SPEC | 5000.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-BASECAMP-LOW-VOL-RATIO | S4 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-BASECAMP-HIGH-VOL-RATIO | S4 | B | 1.30 | NO_CONVENTION_KEEP_SPEC | 1.30 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-BASECAMP-STRIKE-OFFSET | S4 | B | 2.5 | NO_CONVENTION_KEEP_SPEC | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-TRAILING-PROFIT-ACTIVATION-KRW | S4 | B | 30000 | NO_CONVENTION_KEEP_SPEC | 30000 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-TRAILING-RATIO-2X-THRESHOLD | S4 | B | 2.0 | KEEP_CURRENT | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S4-TRAILING-RATIO-1-3X-THRESHOLD | S4 | B | 1.3 | KEEP_CURRENT | 1.3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S4-TRAILING-RETAIN-2X | S4 | B | 0.90 | NO_CONVENTION_KEEP_SPEC | 0.90 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-TRAILING-RETAIN-1-3X | S4 | B | 0.88 | NO_CONVENTION_KEEP_SPEC | 0.88 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S4-TRAILING-RETAIN-BASE | S4 | B | 0.85 | NO_CONVENTION_KEEP_SPEC | 0.85 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-INTRADAY-GAP-WINDOW | S5 | B | 30 | NO_CONVENTION_KEEP_SPEC | 30 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-MINIMUM-GAP-POINTS | S5 | B | 1.0 | NO_CONVENTION_KEEP_SPEC | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-EXPECTED-MOVE-MULTIPLIER | S5 | B | 1.1 | NO_CONVENTION_KEEP_SPEC | 1.1 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-MAXIMUM-ABS-Z-SCORE | S5 | B | 4.0 | KEEP_CURRENT | 4.0 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S5-TRAILING-TARGET-FLOOR | S5 | B | 0.3 | NO_CONVENTION_KEEP_SPEC | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-TRAILING-REVERSAL-FLOOR | S5 | B | 0.1 | NO_CONVENTION_KEEP_SPEC | 0.1 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-PROFIT-RATIO-FULL-SCALE | S5 | B | 1.0 | NO_CONVENTION_KEEP_SPEC | 1.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-PROFIT-RATIO-REDUCED-SCALE | S5 | B | 0.3 | NO_CONVENTION_KEEP_SPEC | 0.3 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-TRAILING-SCALE-FULL | S5 | B | 0.67 | NO_CONVENTION_KEEP_SPEC | 0.67 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-TRAILING-SCALE-REDUCED | S5 | B | 0.80 | NO_CONVENTION_KEEP_SPEC | 0.80 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S5-OPTION-CLOSE-MIN-OPEN-TICKS | S5 | B | 1 | KEEP_CURRENT | 1 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 ���거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S6-TAKE-PROFIT-ACTIVATION-MULTIPLE | S6 | B | Decimal('2.0') | NO_CONVENTION_KEEP_SPEC | Decimal('2.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S6-TRAILING-RETAIN-RATIO | S6 | B | Decimal('0.90') | NO_CONVENTION_KEEP_SPEC | Decimal('0.90') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S7-CALL-FOLLOWUP-TIMEOUT-MINUTES | S7 | B | 10 | KEEP_CURRENT | 10 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S7-ENTRY-CUTOFF-TIME | S7 | B | 15:00:00 | KEEP_CURRENT | 15:00:00 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S7-ENTRY-CUTOFF-TIME-SECOND | S7 | B | 15:00:00 | KEEP_CURRENT | 15:00:00 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S7-EXPIRY-CLOSE-TIME | S7 | B | 1510 | KEEP_CURRENT | 1510 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S7-VOLATILITY-ENTRY-MULTIPLIER | S7 | B | Decimal('1.3') | NO_CONVENTION_KEEP_SPEC | Decimal('1.3') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-PER-LEG-STOP-RATIO | S8 | B | Decimal('0.50') | KEEP_CURRENT | Decimal('0.50') | USER_DELEGATED_QUANT_CONVENTION | 현재 프리미엄 손절폭은 통상 25~50% 범위 안이므로 그대로 둔다. | 시장 갭·유동성으로 실제 손실이 설정 비율을 초과할 수 있다. |
| S8-TRAILING-ACTIVATION-MULTIPLE | S8 | B | Decimal('2.0') | NO_CONVENTION_KEEP_SPEC | Decimal('2.0') | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| S8-RETRY-LIMIT | S8 | B | 3 | KEEP_CURRENT | 3 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S8-RETRY-CONFIRMATION-TIMEOUT | S8 | B | 600 | KEEP_CURRENT | 600 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS | S3 | B | 10 | NO_CONVENTION_KEEP_SPEC | 10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-RETURN-WINDOW | GLOBAL | B | 60 | NO_CONVENTION_KEEP_SPEC | 60 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-BASELINE-WINDOW | GLOBAL | B | 240 | NO_CONVENTION_KEEP_SPEC | 240 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-MINIMUM-RETURN-WINDOW | GLOBAL | B | 10 | NO_CONVENTION_KEEP_SPEC | 10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE | GLOBAL | B | 0.08 | NO_CONVENTION_KEEP_SPEC | 0.08 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-CRASH-MOVE | GLOBAL | B | 0.02 | NO_CONVENTION_KEEP_SPEC | 0.02 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-CRASH-VOL-RATIO | GLOBAL | B | 2.5 | NO_CONVENTION_KEEP_SPEC | 2.5 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-HIGH-VOL-RATIO | GLOBAL | B | 1.4 | NO_CONVENTION_KEEP_SPEC | 1.4 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-FLASH-MOVE-RATIO | GLOBAL | B | 0.005 | KEEP_CURRENT | 0.005 | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| GLOBAL-MARKET-STRESS-VOL-SCALE | GLOBAL | B | 2.0 | NO_CONVENTION_KEEP_SPEC | 2.0 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-STRESS-VOL-WEIGHT | GLOBAL | B | 0.65 | NO_CONVENTION_KEEP_SPEC | 0.65 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-STRESS-DD-SCALE | GLOBAL | B | 0.10 | NO_CONVENTION_KEEP_SPEC | 0.10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-STRESS-DD-WEIGHT | GLOBAL | B | 0.25 | NO_CONVENTION_KEEP_SPEC | 0.25 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-MARKET-STRESS-FLASH-WEIGHT | GLOBAL | B | 0.10 | NO_CONVENTION_KEEP_SPEC | 0.10 | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-SESSION-OPEN | GLOBAL | B | time(9, 0) | KEEP_CURRENT | time(9, 0) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| GLOBAL-SESSION-STABILIZATION-END | GLOBAL | B | time(9, 5) | KEEP_CURRENT | time(9, 5) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| GLOBAL-SESSION-ENTRY-WINDOW-END | GLOBAL | B | time(9, 30) | NO_CONVENTION_KEEP_SPEC | time(9, 30) | USER_DELEGATED_QUANT_CONVENTION | 전략 고유 신호·필터·청산 구조는 현재 사양값을 보존한다. | 통상 범위만으로 최적값을 정할 수 없어 성과·체결 데이터가 필요하다. |
| GLOBAL-SESSION-LIMIT-CUTOFF | GLOBAL | B | time(15, 0) | KEEP_CURRENT | time(15, 0) | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| GLOBAL-SESSION-MARKET-CUTOFF | GLOBAL | B | time(15, 15) | KEEP_CURRENT | time(15, 15) | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |
| GLOBAL-SESSION-PENDING-CANCEL-END | GLOBAL | B | time(15, 20) | KEEP_CURRENT | time(15, 20) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| GLOBAL-SESSION-CLOSE | GLOBAL | B | time(15, 30) | KEEP_CURRENT | time(15, 30) | USER_DELEGATED_QUANT_CONVENTION | 현재 값은 별도 통상 기준으로 더 보수적인 대안을 입증할 근거가 없어 유지한다. | 유지 결정은 수익성·안전성 검증을 의미하지 않는다. |
| S6-TAKE-PROFIT-SUPPRESSION-TIME | S6 | B | 15:12:00 | KEEP_CURRENT | 15:12:00 | USER_DELEGATED_QUANT_CONVENTION | 기존 세션·보유·재시도 제한을 유지해 변경에 따른 동작 변화를 피한다. | 전략별 장 운영·체결 특성에 대한 실측 근거는 제한적이다. |

## A19 mapping status update — 2026-12-08

- A18 hardcoded blocker 114개를 A19에서 재분류: 안전 주입 경로 8개(기존 S7 canonical mapping 포함), 구조 변경 필요 83개, 동작 변경 보류 23개.
- T4 counters: complete 25 / blocked 106 / total 131. 값·전략 source·manifest parameter values 변경 없음.
- S4는 isolated synthetic only, S5 D2-D8은 synthetic only, S7 legacy uppercase alias는 read-only. 운영 위험·자본·안전 스위치 값은 변경 금지.
- 상세: reports/synth/A19_HARDCODED_PARAMETER_INJECTION_AUDIT_20261208.md 및 docs/A19_PRELIVE_FINAL_PREPARATION_REPORT_20261208.md.
