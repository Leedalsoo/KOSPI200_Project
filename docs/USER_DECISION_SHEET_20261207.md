# 사용자 결정 시트 — 2026-12-07

현재 값은 기존 설정/코드에 기록된 값이다. 미결정 항목은 사용자 입력 전까지 변경하지 않는다.

## S1

### S1-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-SHORT-STEP-POINTS
- 무엇: SHORT_STEP_POINTS 설정값
- 현재 기록값: `2.5 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_STEP_POINTS`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-SHORT-OFFSET-POINTS
- 무엇: SHORT_OFFSET_POINTS 설정값
- 현재 기록값: `7.5 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_OFFSET_POINTS`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-MAX-OPEN-SHORT-CONTRACTS
- 무엇: MAX_OPEN_SHORT_CONTRACTS 설정값
- 현재 기록값: `10 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.MAX_OPEN_SHORT_CONTRACTS`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-SHORT-QUANTITY-PER-CROSSING
- 무엇: SHORT_QUANTITY_PER_CROSSING 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.SHORT_QUANTITY_PER_CROSSING`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S1-DTE-CUTOFF
- 무엇: DTE_CUTOFF 설정값
- 현재 기록값: `4.0 거래일`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.TRACK1_TAIL_DEFENSE.parameters.DTE_CUTOFF`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-ENABLED-OPTION-HEDGE-RISK-V1-72
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S1-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S1-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `2 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track1_tail_defense.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S1-PROVISIONAL-BASE-QTY-PER-LEG
- 무엇: provisional_base_qty_per_leg 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_base_qty_per_leg`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S1-PROVISIONAL-SHORT-STEP-PT
- 무엇: provisional_short_step_pt 설정값
- 현재 기록값: `2.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_short_step_pt`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-PROVISIONAL-SHORT-OFFSET-PT
- 무엇: provisional_short_offset_pt 설정값
- 현재 기록값: `7.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_short_offset_pt`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-PROVISIONAL-TOTAL-SHORT-CAP
- 무엇: provisional_total_short_cap 설정값
- 현재 기록값: `10 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.provisional_total_short_cap`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-HEDGE-TRIGGER-DISTANCE-PT
- 무엇: hedge_trigger_distance_pt 설정값
- 현재 기록값: `null 값`
- 출처: `UNKNOWN` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S1.hedge_trigger_distance_pt`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-SHORT-STEP-POINTS-TRACK1-TAIL-DEFENSE-974
- 무엇: SHORT_STEP_POINTS 설정값
- 현재 기록값: `Decimal('2.5') 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track1_tail_defense.py:43 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-SHORT-OFFSET-POINTS-TRACK1-TAIL-DEFENSE-975
- 무엇: SHORT_OFFSET_POINTS 설정값
- 현재 기록값: `Decimal('7.5') 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track1_tail_defense.py:44 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976
- 무엇: MAX_OPEN_SHORT_CONTRACTS 설정값
- 현재 기록값: `10 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track1_tail_defense.py:45 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S1-MAX-HEDGE-ALLOWED
- 무엇: max_hedge_allowed 설정값
- 현재 기록값: `20 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track1_tail_defense.py:56 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

---

## S2

### S2-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-ENTRY-QUANTITY
- 무엇: ENTRY_QUANTITY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.ENTRY_QUANTITY`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-MAX-DAILY-ENTRIES
- 무엇: MAX_DAILY_ENTRIES 설정값
- 현재 기록값: `2 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.MAX_DAILY_ENTRIES`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-COOLDOWN
- 무엇: COOLDOWN 설정값
- 현재 기록값: `PT15M 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.COOLDOWN`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-STOP-LOSS-RATIO
- 무엇: STOP_LOSS_RATIO 설정값
- 현재 기록값: `-0.30 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.STOP_LOSS_RATIO`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-LOW-VOL-THRESHOLD-RATIO
- 무엇: LOW_VOL_THRESHOLD_RATIO 설정값
- 현재 기록값: `0.85 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.LOW_VOL_THRESHOLD_RATIO`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-WIDE-SHORT-OFFSET
- 무엇: WIDE_SHORT_OFFSET 설정값
- 현재 기록값: `10.0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.WIDE_SHORT_OFFSET`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-WIDE-LONG-OFFSET
- 무엇: WIDE_LONG_OFFSET 설정값
- 현재 기록값: `5.0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.WIDE_LONG_OFFSET`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-NARROW-SHORT-OFFSET
- 무엇: NARROW_SHORT_OFFSET 설정값
- 현재 기록값: `7.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.NARROW_SHORT_OFFSET`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-NARROW-LONG-OFFSET
- 무엇: NARROW_LONG_OFFSET 설정값
- 현재 기록값: `2.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.NARROW_LONG_OFFSET`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-TRAILING-TIER-MID
- 무엇: TRAILING_TIER_MID 설정값
- 현재 기록값: `0.50 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_TIER_MID`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-TRAILING-TIER-HIGH
- 무엇: TRAILING_TIER_HIGH 설정값
- 현재 기록값: `1.0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_TIER_HIGH`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-TRAILING-RETAIN-LOW-PNL
- 무엇: TRAILING_RETAIN_LOW_PNL 설정값
- 현재 기록값: `0.85 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_RETAIN_LOW_PNL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-TRAILING-RETAIN-MID-PNL
- 무엇: TRAILING_RETAIN_MID_PNL 설정값
- 현재 기록값: `0.88 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_RETAIN_MID_PNL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-TRAILING-RETAIN-HIGH-PNL
- 무엇: TRAILING_RETAIN_HIGH_PNL 설정값
- 현재 기록값: `0.90 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.TRAILING_RETAIN_HIGH_PNL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-OBI-NEUTRAL-THRESHOLD
- 무엇: OBI_NEUTRAL_THRESHOLD 설정값
- 현재 기록값: `0.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.OBI_NEUTRAL_THRESHOLD`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-BASIS-MIN-THRESHOLD
- 무엇: BASIS_MIN_THRESHOLD 설정값
- 현재 기록값: `0.3 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.BASIS_MIN_THRESHOLD`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-POC-DISTANCE-THRESHOLD
- 무엇: POC_DISTANCE_THRESHOLD 설정값
- 현재 기록값: `1.0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track2_asymmetric_trap.parameters.POC_DISTANCE_THRESHOLD`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-ENABLED-OPTION-HEDGE-RISK-V1-76
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `1 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track2_asymmetric_trap.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-STOP-LOSS-RATIO-TRACK2-U18-EXIT-POLICY-969
- 무엇: 손절 비율
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/risk/track2_u18_exit_policy.py:15 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-TRAILING-PULLBACK-RATIO-TRACK2-U18-EXIT-POLICY-971
- 무엇: trailing_pullback_ratio 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/risk/track2_u18_exit_policy.py:17 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-ENTRY-QUANTITY-TRACK2-ASYMMETRIC-TRAP-978
- 무엇: ENTRY_QUANTITY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:24 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-MAX-DAILY-ENTRIES-TRACK2-ASYMMETRIC-TRAP-979
- 무엇: MAX_DAILY_ENTRIES 설정값
- 현재 기록값: `2 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:25 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-STOP-LOSS-RATIO-TRACK2-ASYMMETRIC-TRAP-980
- 무엇: STOP_LOSS_RATIO 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:27 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S2-LOW-VOL-THRESHOLD-RATIO-TRACK2-ASYMMETRIC-TRAP-981
- 무엇: LOW_VOL_THRESHOLD_RATIO 설정값
- 현재 기록값: `0.85 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:28 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-WIDE-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-982
- 무엇: WIDE_SHORT_OFFSET 설정값
- 현재 기록값: `Decimal('10.0') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:29 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-WIDE-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-983
- 무엇: WIDE_LONG_OFFSET 설정값
- 현재 기록값: `Decimal('5.0') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:30 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-NARROW-SHORT-OFFSET-TRACK2-ASYMMETRIC-TRAP-984
- 무엇: NARROW_SHORT_OFFSET 설정값
- 현재 기록값: `Decimal('7.5') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:31 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-NARROW-LONG-OFFSET-TRACK2-ASYMMETRIC-TRAP-985
- 무엇: NARROW_LONG_OFFSET 설정값
- 현재 기록값: `Decimal('2.5') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:32 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-TRAILING-PULLBACK-RATIO-TRACK2-ASYMMETRIC-TRAP-987
- 무엇: TRAILING_PULLBACK_RATIO 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:34 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-OBI-NEUTRAL-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-988
- 무엇: OBI_NEUTRAL_THRESHOLD 설정값
- 현재 기록값: `Decimal('0.5') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:40 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-BASIS-MIN-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-989
- 무엇: BASIS_MIN_THRESHOLD 설정값
- 현재 기록값: `Decimal('0.3') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:41 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-POC-DISTANCE-THRESHOLD-TRACK2-ASYMMETRIC-TRAP-990
- 무엇: POC_DISTANCE_THRESHOLD 설정값
- 현재 기록값: `Decimal('1.0') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:42 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-RETRY-INTERVAL-SECONDS
- 무엇: retry_interval_seconds 설정값
- 현재 기록값: `None 초`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_u16_repair_lifecycle.py:41 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-VOLUME-ZSCORE-MAX
- 무엇: 거래량 Z 점수 상한
- 현재 기록값: `3.0 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_asymmetric_trap.py:326 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-U16-ADDITIONAL-RETRY-LIMIT
- 무엇: U16 추가 재시도 최대 횟수
- 현재 기록값: `3 회`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_u16_repair_lifecycle.py:116 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S2-U16-REPAIR-DEADLINE
- 무엇: U16 주문 복구 제한 시간
- 현재 기록값: `120 초`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track2_u16_repair_lifecycle.py:161 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S3

### S3-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-Z-ENTRY-THRESHOLD
- 무엇: 진입 Z 기준
- 현재 기록값: `2 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_entry_threshold`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-RUNTIME-Z-EXIT-THRESHOLD
- 무엇: 평균 회귀 청산 Z 기준
- 현재 기록값: `0.2 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_exit_threshold`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-Z-STOP-LOSS-THRESHOLD
- 무엇: 손절 Z 기준
- 현재 기록값: `3.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.z_stop_loss_threshold`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-MIN-REQUIRED-PROFIT
- 무엇: min_required_profit 설정값
- 현재 기록값: `15000 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.min_required_profit`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-BASE-ROUND-TRIP-COST
- 무엇: base_round_trip_cost 설정값
- 현재 기록값: `10000 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.Strategy_3_StatArb.parameters.base_round_trip_cost`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-ENABLED-OPTION-HEDGE-RISK-V1-80
- 무엇: enabled 설정값
- 현재 기록값: `false 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.Strategy_3_StatArb.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-ENTRY-ABS-Z
- 무엇: 진입 Z 기준
- 현재 기록값: `2.0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.entry_abs_z`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-VALIDATION-CONVERGENCE-EXIT-ABS-Z
- 무엇: 합성 모델의 평균 회귀 청산 기준
- 현재 기록값: `0.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.convergence_exit_abs_z`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-STOP-ABS-Z
- 무엇: 손절 Z 기준
- 현재 기록값: `3.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.stop_abs_z`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-VALIDATION-MAX-HOLD-MINUTES
- 무엇: 최대 보유 시간
- 현재 기록값: `60 분`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S3.max_hold_minutes`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-RUNTIME-ENABLED
- 무엇: S3 런타임 전략 활성화 기본값
- 현재 기록값: `False bool`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:58 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-CAPITAL-GATE-MIN
- 무엇: 최소 계좌 자본 게이트
- 현재 기록값: `None KRW`
- 출처: `UNKNOWN` / 위치: `core/strategy/track3_statistical_arbitrage.py:59 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-RISK-LIMITS-AVAILABLE
- 무엇: 위험 한도 검증 완료 여부
- 현재 기록값: `False bool`
- 출처: `UNKNOWN` / 위치: `core/strategy/track3_statistical_arbitrage.py:60 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-Z-ENTRY-CODE
- 무엇: S3 코드 기본 진입 Z 기준
- 현재 기록값: `2.0 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:61 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-Z-EXIT-CODE
- 무엇: S3 코드 기본 청산 Z 기준
- 현재 기록값: `0.2 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:62 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-Z-STOP-CODE
- 무엇: S3 코드 기본 손절 Z 기준
- 현재 기록값: `3.5 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:63 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-MAX-HOLDING-TICKS-CODE
- 무엇: S3 코드 최대 보유 평가 횟수
- 현재 기록값: `300 평가 횟수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:64 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-MIN-REQUIRED-PROFIT-CODE
- 무엇: S3 최소 요구 순이익
- 현재 기록값: `15000.0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:65 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-HIGH-VOL-ENTRY-Z-FLOOR
- 무엇: 고변동 구간 진입 Z 하한
- 현재 기록값: `2.2 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-HIGH-VOL-ENTRY-Z-MULTIPLIER
- 무엇: 고변동 구간 진입 Z 배수
- 현재 기록값: `1.2 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:239 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-HIGH-VOL-MIN-PROFIT-MULTIPLIER
- 무엇: 고변동 구간 최소 이익 배수
- 현재 기록값: `1.5 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:240 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-EXTREME-MOVE-BLOCK-SENTINEL
- 무엇: 극단 변동 구간 진입 차단 센티널
- 현재 기록값: `999.0 Z-score 센티널`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:243 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-EXTREME-MOVE-MIN-PROFIT-MULTIPLIER
- 무엇: 극단 변동 구간 최소 이익 배수
- 현재 기록값: `3.0 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:244 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-GAP-ENTRY-Z-FLOOR
- 무엇: 갭 구간 진입 Z 하한
- 현재 기록값: `2.0 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-GAP-ENTRY-Z-MULTIPLIER
- 무엇: 갭 구간 진입 Z 배수
- 현재 기록값: `1.1 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:247 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-GAP-MIN-PROFIT-MULTIPLIER
- 무엇: 갭 구간 최소 이익 배수
- 현재 기록값: `1.3 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:248 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-NORMAL-ENTRY-Z-FLOOR
- 무엇: 일반 구간 진입 Z 하한
- 현재 기록값: `1.5 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:251 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-SIZE-UP-QUANTITY
- 무엇: 강한 신호 추가 진입 계약 수
- 현재 기록값: `2 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S3-SIZE-UP-Z-THRESHOLD
- 무엇: 계약 수 확대 Z 기준
- 현재 기록값: `2.5 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:253 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-REENTRY-Z-DISTANCE-BLOCK
- 무엇: 직전 청산 신호와의 최소 Z 거리
- 현재 기록값: `0.8 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:262 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-GROSS-PROFIT-CAPTURE-RATIO
- 무엇: 예상 총이익 계산 반영 비율
- 현재 기록값: `0.8 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:268 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-TRAILING-PROFIT-ACTIVATION-KRW
- 무엇: 이익 보호 시작 고점 금액
- 현재 기록값: `30000.0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:300 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-TRAILING-RATIO-2X-THRESHOLD
- 무엇: 2배 이익 구간 구분 기준
- 현재 기록값: `2.0 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-TRAILING-RATIO-1-3X-THRESHOLD
- 무엇: 1.3배 이익 구간 구분 기준
- 현재 기록값: `1.3 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-TRAILING-RETAIN-2X
- 무엇: 2배 이익 구간 보존 비율
- 현재 기록값: `0.90 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-TRAILING-RETAIN-1-3X
- 무엇: 1.3배 이익 구간 보존 비율
- 현재 기록값: `0.88 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-TRAILING-RETAIN-BASE
- 무엇: 기본 이익 보존 비율
- 현재 기록값: `0.85 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:302 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-COOLDOWN-NORMAL-EXIT
- 무엇: 일반 청산 후 재진입 대기 평가 횟수
- 현재 기록값: `20 틱`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:296 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-COOLDOWN-STOP-EXIT
- 무엇: 손절 후 재진입 대기 평가 횟수
- 현재 기록값: `40 틱`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:310 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-MINIMUM-NET-EXIT-KRW
- 무엇: 청산 허용 최소 순손익
- 현재 기록값: `-5000.0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:320 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-HIGH-VOL-PROFIT-BYPASS-KRW
- 무엇: 고변동 구간 조기 청산 이익 기준
- 현재 기록값: `10000.0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:321 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-GAP-PROFIT-BYPASS-KRW
- 무엇: 갭 구간 조기 청산 이익 기준
- 현재 기록값: `5000.0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track3_statistical_arbitrage.py:323 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S3-MINIMUM-SPREAD-HISTORY-OBSERVATIONS
- 무엇: 스프레드 통계 계산 최소 관측 수
- 현재 기록값: `10 건`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/analytics/track3.py:22 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S4

### S4-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track4_gamma_scalping.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-EQUITY-THRESHOLD
- 무엇: equity_threshold 설정값
- 현재 기록값: `0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track4_gamma_scalping.parameters.equity_threshold`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-ENABLED-OPTION-HEDGE-RISK-V1-84
- 무엇: enabled 설정값
- 현재 기록값: `false 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S4-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `0 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S4-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track4_gamma_scalping.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S4-EQUITY-THRESHOLD-TRACK4-GAMMA-SCALPING-994
- 무엇: equity_threshold 설정값
- 현재 기록값: `Decimal('0') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:51 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-BASECAMP-LOW-VOL-RATIO
- 무엇: 저변동 베이스캠프 진입 비율
- 현재 기록값: `0.85 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:103 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-BASECAMP-HIGH-VOL-RATIO
- 무엇: 고변동 베이스캠프 진입 비율
- 현재 기록값: `1.30 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:106 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-BASECAMP-STRIKE-OFFSET
- 무엇: 베이스캠프 행사가 간격
- 현재 기록값: `2.5 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:105 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-TRAILING-PROFIT-ACTIVATION-KRW
- 무엇: 이익 보호 시작 고점 금액
- 현재 기록값: `30000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:165 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-TRAILING-RATIO-2X-THRESHOLD
- 무엇: 2배 이익 구간 구분 기준
- 현재 기록값: `2.0 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-TRAILING-RATIO-1-3X-THRESHOLD
- 무엇: 1.3배 이익 구간 구분 기준
- 현재 기록값: `1.3 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-TRAILING-RETAIN-2X
- 무엇: 2배 이익 구간 보존 비율
- 현재 기록값: `0.90 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-TRAILING-RETAIN-1-3X
- 무엇: 1.3배 이익 구간 보존 비율
- 현재 기록값: `0.88 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S4-TRAILING-RETAIN-BASE
- 무엇: 기본 이익 보존 비율
- 현재 기록값: `0.85 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track4_gamma_scalping.py:168 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S5

### S5-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `MEASURED_LATER` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-Z-THRESHOLD
- 무엇: z_threshold 설정값
- 현재 기록값: `1.5 값`
- 출처: `MEASURED_LATER` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.z_threshold`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-ENTRY-QUANTITY
- 무엇: ENTRY_QUANTITY 설정값
- 현재 기록값: `1 계약`
- 출처: `MEASURED_LATER` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.ENTRY_QUANTITY`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-MINI-FUTURES-QUANTITY
- 무엇: MINI_FUTURES_QUANTITY 설정값
- 현재 기록값: `5 계약`
- 출처: `MEASURED_LATER` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.MINI_FUTURES_QUANTITY`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-MAX-OPEN-EVALUATIONS
- 무엇: MAX_OPEN_EVALUATIONS 설정값
- 현재 기록값: `30 값`
- 출처: `MEASURED_LATER` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track5_gap_divergence.parameters.MAX_OPEN_EVALUATIONS`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-ENABLED-OPTION-HEDGE-RISK-V1-88
- 무엇: enabled 설정값
- 현재 기록값: `false 값`
- 출처: `MEASURED_LATER` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `0 KRW`
- 출처: `MEASURED_LATER` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `0 KRW`
- 출처: `MEASURED_LATER` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `0 값`
- 출처: `MEASURED_LATER` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track5_gap_divergence.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995
- 무엇: ENTRY_QUANTITY 설정값
- 현재 기록값: `2 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:66 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996
- 무엇: MINI_FUTURES_QUANTITY 설정값
- 현재 기록값: `5 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:67 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-EXIT-PROPOSAL-QUANTITY
- 무엇: EXIT_PROPOSAL_QUANTITY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:70 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S5-Z-THRESHOLD-TRACK5-GAP-DIVERGENCE-998
- 무엇: z_threshold 설정값
- 현재 기록값: `Decimal('1.5') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:75 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-INTRADAY-GAP-WINDOW
- 무엇: 장중 갭 진입 허용 시간
- 현재 기록값: `30 분`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:144 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-MINIMUM-GAP-POINTS
- 무엇: 갭 진입 최소 가격 차이
- 현재 기록값: `1.0 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-EXPECTED-MOVE-MULTIPLIER
- 무엇: 예상 변동폭 적용 배수
- 현재 기록값: `1.1 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:147 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-MAXIMUM-ABS-Z-SCORE
- 무엇: 진입 차단 최대 절대 Z 점수
- 현재 기록값: `4.0 Z-score`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:151 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-TRAILING-TARGET-FLOOR
- 무엇: 추적 목표 최소 폭
- 현재 기록값: `0.3 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:392 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-TRAILING-REVERSAL-FLOOR
- 무엇: 추적 반전 최소 폭
- 현재 기록값: `0.1 포인트`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:393 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-PROFIT-RATIO-FULL-SCALE
- 무엇: 전체 추적 배율 적용 이익 비율
- 현재 기록값: `1.0 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-PROFIT-RATIO-REDUCED-SCALE
- 무엇: 축소 추적 배율 적용 이익 비율
- 현재 기록값: `0.3 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-TRAILING-SCALE-FULL
- 무엇: 이익 구간 전체 추적 배율
- 현재 기록값: `0.67 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-TRAILING-SCALE-REDUCED
- 무엇: 이익 구간 축소 추적 배율
- 현재 기록값: `0.80 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:395 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S5-OPTION-CLOSE-MIN-OPEN-TICKS
- 무엇: 옵션 청산 전 최소 보유 평가 횟수
- 현재 기록값: `1 틱`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track5_gap_divergence.py:409 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S6

### S6-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-INSURANCE-QTY
- 무엇: 보험 계약 수
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track6_daily_tail_insurance.parameters.insurance_qty`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-ENABLED-OPTION-HEDGE-RISK-V1-92
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `1 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track6_daily_tail_insurance.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-MARGIN-INCLUDED
- 무엇: margin_included 설정값
- 현재 기록값: `false 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:cost_profiles.S6.margin_included`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-INSURANCE-QTY-TRACK6-DAILY-TAIL-INSURANCE-1000
- 무엇: INSURANCE_QTY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track6_daily_tail_insurance.py:89 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-ORDER-TIMEOUT-SECONDS
- 무엇: order_timeout_seconds 설정값
- 현재 기록값: `600 초`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track6_order_lifecycle.py:42 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-FALLBACK-ON-SUBMITTED-ORDER-TIMEOUT
- 무엇: fallback_on_submitted_order_timeout 설정값
- 현재 기록값: `False KST`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track6_order_lifecycle.py:44 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-INSURANCE-QTY-S6-ENGINE-1018
- 무엇: INSURANCE_QTY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/engine/s6_engine.py:19 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S6-TIMEOUT-SPLIT
- 무엇: S6 주문 제한시간 계산 방식
- 현재 기록값: `None 정책 문자열`
- 출처: `UNKNOWN` / 위치: `core/strategy/track6_order_lifecycle.py:41 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-FALLBACK-ON-PREFLIGHT-UNAVAILABLE
- 무엇: S6 사전점검 불가 시 대체 처리 여부
- 현재 기록값: `True bool`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track6_order_lifecycle.py:43 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-TAKE-PROFIT-ACTIVATION-MULTIPLE
- 무엇: 보험 옵션 이익 보호 시작 배수
- 현재 기록값: `Decimal('2.0') 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track6_daily_tail_insurance.py:808 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-TRAILING-RETAIN-RATIO
- 무엇: 고점 대비 보유 가격 비율
- 현재 기록값: `Decimal('0.90') 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track6_daily_tail_insurance.py:818 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S6-TAKE-PROFIT-SUPPRESSION-TIME
- 무엇: S6 익절 억제 시각
- 현재 기록값: `15:12:00 KST`
- 출처: `UNKNOWN` / 위치: `core/strategy/engine/s6_rules.py:20 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S7

### S7-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-INSURANCE-QTY
- 무엇: 보험 계약 수
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.insurance_qty`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-STRIKE-OFFSET
- 무엇: STRIKE_OFFSET 설정값
- 현재 기록값: `12.5 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.STRIKE_OFFSET`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-TRAILING-DRAWDOWN
- 무엇: TRAILING_DRAWDOWN 설정값
- 현재 기록값: `0.20 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track7_volatility_skew_weekly_insurance.parameters.TRAILING_DRAWDOWN`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-ENABLED-OPTION-HEDGE-RISK-V1-96
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `1 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track7_weekly_insurance.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-QUANTITY-PER-LEG
- 무엇: quantity_per_leg 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S7.quantity_per_leg`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-TRAILING-RETAIN-RATIO
- 무엇: trailing_retain_ratio 설정값
- 현재 기록값: `0.8 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S7.trailing_retain_ratio`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-SYNTHETIC-BUDGET-KRW
- 무엇: synthetic_budget_krw 설정값
- 현재 기록값: `3300000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S7.synthetic_budget_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-INSURANCE-QTY-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1003
- 무엇: INSURANCE_QTY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:64 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S7-STRIKE-OFFSET-TRACK7-VOLATILITY-SKEW-WEEKLY-INSURANCE-1004
- 무엇: STRIKE_OFFSET 설정값
- 현재 기록값: `Decimal('12.5') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:65 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-STRIKE-OFFSET-TRACK7-OPTION-CONTRACT-SOURCE-1019
- 무엇: STRIKE_OFFSET 설정값
- 현재 기록값: `Decimal('12.5') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `application/composition/track7_option_contract_source.py:29 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-TRACK7-ORDER-TIMEOUT-SECONDS
- 무엇: track7_order_timeout_seconds 설정값
- 현재 기록값: `None 초`
- 출처: `CHATGPT_DEFAULT` / 위치: `application/environment_hub/contracts.py:22 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-TRAILING-DRAWDOWN-CODE
- 무엇: S7 고점 대비 이익 되돌림 비율
- 현재 기록값: `Decimal('0.10') 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:66 HARDCODED`
- 참고: standard registry는 manifest 0.20을 주입하지만 직접 생성은 코드 기본값 0.10을 사용한다. 어느 쪽도 자동 변경하지 않는다.
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-PER-LEG-STOP-MULTIPLE
- 무엇: S7 개별 옵션 손절 가격 배수
- 현재 기록값: `Decimal('0.50') 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:67 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-PER-LEG-TRAILING-ACTIVATION-MULTIPLE
- 무엇: S7 개별 옵션 이익보호 시작 배수
- 현재 기록값: `Decimal('2.0') 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:68 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-CALL-FOLLOWUP-TIMEOUT-MINUTES
- 무엇: 풋 체결 후 콜 후속 진입 제한 시간
- 현재 기록값: `10 분`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:325 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-ENTRY-CUTOFF-TIME
- 무엇: 신규 진입 마감 시각
- 현재 기록값: `15:00:00 KST`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:321 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-ENTRY-CUTOFF-TIME-SECOND
- 무엇: 후속 진입 마감 시각
- 현재 기록값: `15:00:00 KST`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:351 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-EXPIRY-CLOSE-TIME
- 무엇: 만기일 그룹 청산 시각
- 현재 기록값: `1510 HHMM`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:386 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S7-VOLATILITY-ENTRY-MULTIPLIER
- 무엇: 주간 보험 진입 변동성 배수
- 현재 기록값: `Decimal('1.3') 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track7_volatility_skew_weekly_insurance.py:414 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S8

### S8-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-PROFIT-TARGET
- 무엇: profit_target 설정값
- 현재 기록값: `300000 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.profit_target`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-DTE-ENTRY
- 무엇: DTE_ENTRY 설정값
- 현재 기록값: `15 거래일`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.DTE_ENTRY`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-MIN-BUDGET
- 무엇: MIN_BUDGET 설정값
- 현재 기록값: `200000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MIN_BUDGET`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-BASE-CALL-QTY
- 무엇: BASE_CALL_QTY 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.BASE_CALL_QTY`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-TAKE-PROFIT-RETAIN-RATIO
- 무엇: TAKE_PROFIT_RETAIN_RATIO 설정값
- 현재 기록값: `0.85 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.TAKE_PROFIT_RETAIN_RATIO`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-MACRO-HEDGE-MARGIN-LIMIT
- 무엇: MACRO_HEDGE_MARGIN_LIMIT 설정값
- 현재 기록값: `0.85 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.MACRO_HEDGE_MARGIN_LIMIT`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-EXPIRY-HOLD-DTE-CUTOFF
- 무엇: EXPIRY_HOLD_DTE_CUTOFF 설정값
- 현재 기록값: `4 거래일`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track8_macro_regime_monthly_strangle.parameters.EXPIRY_HOLD_DTE_CUTOFF`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-ENABLED-OPTION-HEDGE-RISK-V1-100
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `1 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track8_macro_hedge.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-NORMAL-CALL-QTY
- 무엇: normal_call_qty 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.normal_call_qty`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-NORMAL-PUT-QTY
- 무엇: normal_put_qty 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.normal_put_qty`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-HIGH-VOL-CALL-QTY
- 무엇: high_vol_call_qty 설정값
- 현재 기록값: `1 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.high_vol_call_qty`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-HIGH-VOL-PUT-QTY
- 무엇: high_vol_put_qty 설정값
- 현재 기록값: `2 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.high_vol_put_qty`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-TRAILING-RETAIN-RATIO
- 무엇: trailing_retain_ratio 설정값
- 현재 기록값: `0.85 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.trailing_retain_ratio`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-DTE-ENTRY-MINIMUM
- 무엇: dte_entry_minimum 설정값
- 현재 기록값: `10 거래일`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.dte_entry_minimum`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-SYNTHETIC-BUDGET-KRW
- 무엇: synthetic_budget_krw 설정값
- 현재 기록값: `2300000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:strategy_specific.S8.synthetic_budget_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-MIN-BUDGET-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1005
- 무엇: MIN_BUDGET 설정값
- 현재 기록값: `None KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:50 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-TAKE-PROFIT-RETAIN-RATIO-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1008
- 무엇: TAKE_PROFIT_RETAIN_RATIO 설정값
- 현재 기록값: `Decimal('0.85') 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:55 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009
- 무엇: MACRO_HEDGE_MARGIN_LIMIT 설정값
- 현재 기록값: `Decimal('0.85') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:56 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S8-PER-LEG-STOP-RATIO
- 무엇: 개별 옵션 손절 비율
- 현재 기록값: `Decimal('0.50') 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:205 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-TRAILING-ACTIVATION-MULTIPLE
- 무엇: 개별 옵션 이익 보호 시작 배수
- 현재 기록값: `Decimal('2.0') 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:207 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-RETRY-LIMIT
- 무엇: 옵션 레그별 재시도 최대 횟수
- 현재 기록값: `3 회`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:528 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S8-RETRY-CONFIRMATION-TIMEOUT
- 무엇: 재시도 전 체결 확인 대기 시간
- 현재 기록값: `600 초`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track8_macro_regime_monthly_strangle.py:530 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## S9

### S9-ENABLED
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S9-ENTRY-TIME
- 무엇: 진입을 평가하는 시각
- 현재 기록값: `15:10 KST`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/strategies/strategy-manifest.v1.json:strategies.track9_event_overnight_insurance.parameters.ENTRY_TIME`
- 참고: 실제 실행 코드와 사용자 결정은 15:00이며, manifest 15:10은 runtime에서 읽지 않는 legacy 값이다. manifest 수정은 하드 스톱으로 보류 중.
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S9-ENABLED-OPTION-HEDGE-RISK-V1-104
- 무엇: enabled 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.enabled`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S9-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S9-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `250000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S9-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `1 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategies.track9_overnight_insurance.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### S9-ENTRY-EVALUATION-TIME
- 무엇: ENTRY_EVALUATION_TIME 설정값
- 현재 기록값: `time(15, 0) KST`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track9_independent_policy.py:93 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### S9-OPENING-MOVE-THRESHOLD-TRACK9-INDEPENDENT-POLICY-1014
- 무엇: OPENING_MOVE_THRESHOLD 설정값
- 현재 기록값: `Decimal('0.01') 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/strategy/track9_independent_policy.py:94 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## GLOBAL

### GLOBAL-CONFIGURED-CAPITAL-KRW
- 무엇: configured_capital_krw 설정값
- 현재 기록값: `50000000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:account.configured_capital_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `2500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:account.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-TOTAL-LOSS-KRW
- 무엇: 최대 손실 한도
- 현재 기록값: `2500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:account.max_total_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-MARGIN-UTILIZATION-RATIO
- 무엇: 증거금 사용 한도
- 현재 기록값: `0.50 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:account.max_margin_utilization_ratio`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW
- 무엇: max_concurrent_risk_budget_krw 설정값
- 현재 기록값: `2500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:account.max_concurrent_risk_budget_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69
- 무엇: 최대 옵션 매수금액
- 현재 기록값: `500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_gross_premium_outlay_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-LOSS-KRW
- 무엇: 최대 손실
- 현재 기록값: `500000 KRW`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-CONCURRENT-POSITIONS
- 무엇: 동시 보유 수
- 현재 기록값: `2 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:strategy_defaults.max_concurrent_positions`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-FAIL-CLOSED-ON-MISSING-IDENTITY-QUOTE-OR-RISK-CALCULATION
- 무엇: fail_closed_on_missing_identity_quote_or_risk_calculation 설정값
- 현재 기록값: `true 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `config/risk/option-hedge-risk.v1.json:execution_constraints.fail_closed_on_missing_identity_quote_or_risk_calculation`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-CAPITAL-KRW
- 무엇: 계좌 자본
- 현재 기록값: `null KRW`
- 출처: `UNKNOWN` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:account_risk.capital_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118
- 무엇: 최대 손실
- 현재 기록값: `null KRW`
- 출처: `UNKNOWN` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:account_risk.max_loss_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-DAILY-RISK-KRW
- 무엇: 일일 위험 한도
- 현재 기록값: `null KRW`
- 출처: `UNKNOWN` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:account_risk.daily_risk_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-WEEKLY-RISK-KRW
- 무엇: 주간 위험 한도
- 현재 기록값: `null KRW`
- 출처: `UNKNOWN` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:account_risk.weekly_risk_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-CONCURRENT-RISK-KRW
- 무엇: 동시 위험 한도
- 현재 기록값: `null KRW`
- 출처: `UNKNOWN` / 위치: `config/validation_only/a13_assumptions_20261206.yaml:account_risk.concurrent_risk_krw`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-ORDER-QTY
- 무엇: max_order_qty 설정값
- 현재 기록값: `50 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/risk/risk_config.py:21 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966
- 무엇: 증거금 사용 한도
- 현재 기록값: `Decimal('0.85') 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/risk/risk_config.py:23 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-PER-TRADE-RISK-RATIO
- 무엇: per_trade_risk_ratio 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/high_speed/validation_only_dynamic_risk_engine.py:150 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-DAILY-LOSS-LIMIT-RATIO
- 무엇: daily_loss_limit_ratio 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/high_speed/validation_only_dynamic_risk_engine.py:151 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-WEEKLY-LOSS-LIMIT-RATIO
- 무엇: weekly_loss_limit_ratio 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/high_speed/validation_only_dynamic_risk_engine.py:152 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-CONCURRENT-RISK-RATIO
- 무엇: max_concurrent_risk_ratio 설정값
- 현재 기록값: `None 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/high_speed/validation_only_dynamic_risk_engine.py:153 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-ORDER-QUANTITY
- 무엇: max_order_quantity 설정값
- 현재 기록값: `0 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/live/contracts.py:13 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-DAILY-LOSS
- 무엇: max_daily_loss 설정값
- 현재 기록값: `0.0 값`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/live/contracts.py:14 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MAX-POSITION-QUANTITY
- 무엇: max_position_quantity 설정값
- 현재 기록값: `0 계약`
- 출처: `CHATGPT_DEFAULT` / 위치: `environments/live/contracts.py:15 HARDCODED`
- 안내: 먼저 '한 번에 최대 얼마까지 잃어도 되는가(원)'를 정하면 손절 폭과 수량은 그 값에서 역산할 수 있다.
- 변경 영향: 늘리면 계약 수와 손익 변동이 커지고, 줄이면 노출이 작아진다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-RETURN-WINDOW
- 무엇: 시장 변동 측정 단기 관측 창
- 현재 기록값: `60 관측값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-BASELINE-WINDOW
- 무엇: 시장 변동 기준 장기 관측 창
- 현재 기록값: `240 관측값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:33 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-MINIMUM-RETURN-WINDOW
- 무엇: 시장 변동 계산 최소 관측 창
- 현재 기록값: `10 관측값`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:34 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-CIRCUIT-BREAKER-MOVE
- 무엇: 시장 급변 차단 가격 변동 비율
- 현재 기록값: `0.08 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:54 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-CRASH-MOVE
- 무엇: 급락 국면 가격 변동 비율
- 현재 기록값: `0.02 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-CRASH-VOL-RATIO
- 무엇: 급락 국면 변동率 배수
- 현재 기록값: `2.5 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:56 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-HIGH-VOL-RATIO
- 무엇: 고변동 국면 변동성 배수
- 현재 기록값: `1.4 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:58 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-FLASH-MOVE-RATIO
- 무엇: 급격한 단기 움직임 감지 비율
- 현재 기록값: `0.005 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:89 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-STRESS-VOL-SCALE
- 무엇: 시장 스트레스 변동성 정규화 배수
- 현재 기록값: `2.0 배수`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-STRESS-VOL-WEIGHT
- 무엇: 시장 스트레스 변동성 가중치
- 현재 기록값: `0.65 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-STRESS-DD-SCALE
- 무엇: 시장 스트레스 낙폭 정규화 기준
- 현재 기록값: `0.10 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-STRESS-DD-WEIGHT
- 무엇: 시장 스트레스 낙폭 가중치
- 현재 기록값: `0.25 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-MARKET-STRESS-FLASH-WEIGHT
- 무엇: 시장 스트레스 급변 가중치
- 현재 기록값: `0.10 비율`
- 출처: `CHATGPT_DEFAULT` / 위치: `core/sensor/market_condition_sensor.py:93 HARDCODED_LITERAL`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-OPEN
- 무엇: 정규장 시작 시각
- 현재 기록값: `time(9, 0) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:8 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-STABILIZATION-END
- 무엇: 장 초반 안정화 종료 시각
- 현재 기록값: `time(9, 5) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:9 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-ENTRY-WINDOW-END
- 무엇: 초기 진입 허용 구간 종료 시각
- 현재 기록값: `time(9, 30) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:10 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-LIMIT-CUTOFF
- 무엇: 신규 진입 제한 시각
- 현재 기록값: `time(15, 0) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:11 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-MARKET-CUTOFF
- 무엇: 시장 마감 청산 기준 시각
- 현재 기록값: `time(15, 15) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:12 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-PENDING-CANCEL-END
- 무엇: 미체결 취소 마감 시각
- 현재 기록값: `time(15, 20) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:13 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

### GLOBAL-SESSION-CLOSE
- 무엇: 정규장 종료 시각
- 현재 기록값: `time(15, 30) KST`
- 출처: `UNKNOWN` / 위치: `core/market/session_policy.py:14 HARDCODED`
- 변경 영향: 값을 키우면 진입·청산 시점이나 빈도가 달라질 수 있고, 줄이면 반대로 작동할 수 있다.
- 사용자 입력: ____________________

---

## C — 실데이터로 측정할 값

200개 항목은 수수료·슬리피지·지연·스프레드·틱·승수·IV·호가 품질 등 측정 대상이다. 지금 결정하지 않고 실데이터와 공식 규칙으로 확인한다.
