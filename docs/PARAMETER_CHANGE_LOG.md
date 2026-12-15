# 파라미터 변경 이력 (append-only)

날짜 | ID | 이전값 → 새값 | 사유 | 결정자(USER/CHATGPT) | 재검증 결과
--- | --- | --- | --- | --- | ---

## 2026-12-15 - USER decision response: recommended

- Decision maker: USER. `Recommended` selected for all pending cards.
- `S7.TRAILING_DRAWDOWN__manifest`: 0.20 -> 0.10. Applied through USER_PARAMETERS -> manifest sync; matches code fallback 0.10. OM-02 resolved. S7 focused strategy regression: 104 passed; clean-checkout full T1-T8 pytest: 2,220 passed / 0 failed / 5 skipped in 658.00s; fixtures 103/103.
- `GLOBAL.max_order_qty`: user selected 1 instead of current 50; it was not written to USER_PARAMETERS. `RiskConfig.max_order_qty` is hardcoded in `core/risk/risk_config.py`; no allowed manifest/USER_PARAMETERS injection path exists. Three dry-run attempts confirmed `BLOCKED_NO_SAFE_MAPPING`; runtime and USER_PARAMETERS remain 50.
- `S5.ENTRY_QUANTITY`: recommended value 1 is already present in the manifest. `CURRENT_EXECUTION_POLICY_APPROVED=False`; entry path is disabled and code constant 2 is a retired compatibility fallback, so it remains unchanged.
- GLOBAL-02 keeps 0.50 as the global risk-config reference without merging code/S8 0.85 or A17 documentation policy 0.30. Account capital/loss/daily/weekly risk amounts remain null/fail-closed. OM-03/OM-04 source values remain separate by accepted recommendation.
- Revalidation: S7 T1-T8-related regression 104 passed; `validate_user_parameters.py` PASS. The selected GLOBAL max_order_qty was deliberately not staged after three `BLOCKED_NO_SAFE_MAPPING` dry-run attempts; final `validate_user_parameters.py` PASS and `sync_user_parameters.py --dry-run` diff=0 (93 targets aligned). Full pytest PASS; `compileall`, Node syntax checks, and `git diff --check` PASS. Non-force commit/push pending.

## 2026-12-07 — A17 delegated candidates (NOT APPLIED)
- 결정자: CHATGPT_DELEGATED; 출처 라벨: USER_DELEGATED_QUANT_CONVENTION.
- 변경 후보 41개. 이전값→제안값이며 운영 설정에 적용하지 않았다.
- 재검증: NOT_RUN_CANDIDATE_ONLY. 후보를 실제 반영하지 않았으므로 T1~T8 재검증은 미실행.
- 운영 변경: 0건. strategy-manifest/risk config/Raw/Canonical/Master/기존 validation-only 설정 수정 0건.

| Parameter ID | 이전값 | 제안값 | 사유 | 결정자 | 재검증 결과 |
|---|---:|---:|---|---|---|
| S1-MAX-OPEN-SHORT-CONTRACTS | 10 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S5-MINI-FUTURES-QUANTITY | 5 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S7-TRAILING-DRAWDOWN | 0.20 | 0.1 | 이익 활성화 후 되돌림 허용폭은 manifest 주입값 20%보다 작은 10%를 권고해 이익 반환을 줄인다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S8-MACRO-HEDGE-MARGIN-LIMIT | 0.85 | 0.3 | S8 증거금 상한 85%는 보수 범위를 벗어나므로 30% 후보로 낮춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S9-ENTRY-TIME | 15:10 | 15:00 KST | S9 독립 정책, 실행 코드 및 기존 결정 No.1661이 15:00을 사용하므로 유효 실행 기준을 유지한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW | 2500000 | 1.0% × 실제 계좌 자본 C | 전체 옵션 프리미엄 예산은 동시 위험 한도와 같은 1.0% C로 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-TOTAL-LOSS-KRW | 2500000 | 10.0% × 실제 계좌 자본 C | 최대 낙폭 중단은 제시된 약 10% 기준을 채택한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO | 0.50 | 0.3 | 증거금 사용률은 30~50% 범위의 보수 하단 30% C로 정한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-CONCURRENT-RISK-BUDGET-KRW | 2500000 | 1.0% × 실제 계좌 자본 C | 동시 위험 예산은 1.0% C로 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-GROSS-PREMIUM-OUTLAY-KRW-OPTION-HEDGE-RISK-V1-69 | 500000 | 0.5% × 실제 계좌 자본 C / pair | 전략별 프리미엄 예산은 pair 위험 한도와 같은 0.5% C로 둔다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-LOSS-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | pair당 최대 손실 예산은 보수적인 0.5% C로 둔다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-GROSS-PREMIUM-OUTLAY-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S1 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-LOSS-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S1 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S2-MAX-GROSS-PREMIUM-OUTLAY-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S2 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S2-MAX-LOSS-KRW | 500000 | 0.5% × 실제 계좌 자본 C / pair | S2 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S6-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S6 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S6-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S6 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S7-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S7 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S7-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S7 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S8-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S8 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S8-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S8 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S9-MAX-GROSS-PREMIUM-OUTLAY-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S9 전략별 프리미엄 예산은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S9-MAX-LOSS-KRW | 250000 | 0.5% × 실제 계좌 자본 C / pair | S9 pair 최대 손실은 공통 pair 한도 0.5% C에 맞춘다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-LOSS-KRW-A13-ASSUMPTIONS-20261206-118 | null | 10.0% × 실제 계좌 자본 C | A13 최대 손실 가정은 최대 낙폭 중단 10% C로 표현한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-DAILY-RISK-KRW | null | 1.5% × 실제 계좌 자본 C | 일 위험 한도는 1.5% C로 통일한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-WEEKLY-RISK-KRW | null | 3.0% × 실제 계좌 자본 C | 주 위험 한도는 3.0% C로 통일한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-CONCURRENT-RISK-KRW | null | 1.0% × 실제 계좌 자본 C | 동시 위험 한도는 1.0% C로 통일한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S1-PROVISIONAL-TOTAL-SHORT-CAP | 10 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S8-HIGH-VOL-PUT-QTY | 2 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-ORDER-QTY | 50 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-MARGIN-UTILIZATION-RATIO-RISK-CONFIG-966 | Decimal('0.85') | 0.3 | 현재 85%는 제시 범위를 벗어나므로 30% 후보를 둔다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-OPEN-SHORT-CONTRACTS-TRACK1-TAIL-DEFENSE-976 | 10 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S1-MAX-HEDGE-ALLOWED | 20 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995 | 2 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S5-MINI-FUTURES-QUANTITY-TRACK5-GAP-DIVERGENCE-996 | 5 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S8-MACRO-HEDGE-MARGIN-LIMIT-TRACK8-MACRO-REGIME-MONTHLY-STRANGLE-1009 | Decimal('0.85') | 0.3 | S8 코드 기본값도 30% 후보로 정렬한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-PER-TRADE-RISK-RATIO | None | 0.005 | pair당 손실 한도는 통상 범위의 보수 하단 0.5% C로 정한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-DAILY-LOSS-LIMIT-RATIO | None | 0.015 | 일 손실 한도는 1~2% 범위의 보수값 1.5% C로 정한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-WEEKLY-LOSS-LIMIT-RATIO | None | 0.03 | 주 손실 한도는 3~5% 범위의 보수값 3.0% C로 정한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| GLOBAL-MAX-CONCURRENT-RISK-RATIO | None | 0.01 | 동시 위험은 pair 한도의 두 배인 1.0% C로 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |
| S3-SIZE-UP-QUANTITY | 2 | 1 | 초기 검증은 최소 주문 단위인 1계약으로 고정해 수량 증가에 따른 위험 확대를 제한한다. | CHATGPT_DELEGATED | NOT_RUN_CANDIDATE_ONLY |

## A18 초기 기준선 — 2026-12-07

- USER_PARAMETERS.yaml: A/B 236개 사용자 조율 항목, C 164개 읽기 전용 참고, schema parameter 220개.
- 최초값은 A17 미적용 후보가 아닌 현재 소스값. A17 위험 비율은 USER_DELEGATED_QUANT_CONVENTION 문서 기준값이며 local-only; 계좌자본 null 유지.
- sync 정책: mapped 58그룹/69개 대상 값, local-only 9그룹, blocked 153그룹. config/risk 운영 설정 35개 차단.
- validate PASS; sync dry-run diff=0; sync --apply diff=0; 기존 manifest/validation_only 69개 대상 원본값 불변.
- 하드코딩 131개 그룹 중 기존 manifest injection 17개, 114개 BLOCKED_BEHAVIOR_CHANGE 개별 기록(133 위치). 코드/운영 risk config 변경 없음.
- 신규 테스트 14 passed; 깨끗한 Project200 체크아웃 전체 pytest 2,156 passed / 0 failed / 1 skipped (259.91s). A17 기준선 2,142/0/1 대비 신규 14개 통과.
- A18 데이터 커밋 daa534c6d0e6ff1519ba9c53f38d3df7843ef133 (feat: add A18 user parameter control file) non-force push 완료; origin/Project200 반영 확인.
