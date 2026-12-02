# A10 Stage 2-5 — S6/S9 simultaneous scenarios (2026-12-02 KST)

## 판정

`STAGE2_5_COMPLETE_BOUNDED / VALIDATION_ONLY_PASS(scope=shared-runtime orchestration; 8 scenarios) / STRATEGY_ACCEPTANCE_PARTIAL`.

A10 Stage 2-5의 시나리오 6개 이상 PASS 기준을 8개 통과로 충족했다. 이는 합성 입력 기반 공통 Runtime·계좌·PositionLot/Group 연결 검증이며, 실계좌·실제 거래 가능성·수익성 또는 Live readiness를 뜻하지 않는다.

## 최신 결정 및 기존 근거

- 후보: S6 + S9, 순서 S6 → S9, 1전략/1계약 시작 단위. 각 전략은 별도 검증; 동시 실행 검증은 Stage 2-5에서 공통 파이프라인 경계만 확인.
- No.1932: S1/S8 shared-account margin competition, 85% validation fixture 및 순서별 한 plan만 fill. 재실행하지 않음.
- No.1933: cross-strategy Group ID owner collision guard. 기존 S1/S8 수정 근거 재사용; 이번에는 S6/S9 식별자 조합의 추가 회귀를 새로 수행.
- No.1940 S6 natural-signal E2E와 No.1979 S9 natural-signal E2E는 전략별 독립 근거로 재사용.
- No.1885 durable reservation restore는 OPEN/UNAPPROVED. 1-C 계좌 위험값은 null/fail-closed.

## 보존 데이터 대조

- No.1534 및 보존 작업폴더 `Q25_A8_R10`의 P5 derived scenario를 확인.
- Manifest SHA-256: `47D6746BFD7ABFEA9D52016434CA06F097CA117E6724F96C522B58EB8E5590F5`.
- Manifest에 선언된 63개 output 파일의 개별 SHA-256 전부 일치.
- Option Master anchor `data/historical/krx_raw/20261008_options_daily.json` SHA-256: `E770A22A882E71E500260203276A067FC27940587D1D7EDCBD670548B36E20D9`.
- 63개 output + manifest + anchor를 격리 worktree에 임시 복사하여 검증 후 모두 제거. 보존 원본 및 Root 데이터 변경 없음.
- Manifest는 `DERIVED_SCENARIO`, `validation_only`; `production_runtime_eligible=false`, identity owner unresolved를 유지. Synthetic identity를 KIS 권위 identity로 승격하지 않음.

## 시나리오 결과

| # | 시나리오 | 검증 내용 | 결과 |
|---:|---|---|---|
| 1 | Standard capital simultaneous entry | S6 단일 CALL + S9 ATM PUT/CALL BUY/BUY가 한 계좌에서 별도 group으로 3 fills, 두 전략 lot 공존 | PASS |
| 2 | Limited capital, S6 first | 두 신호 승인 후 S6 plan만 허용, S9 plan은 shared margin 재평가에서 거절, margin ratio ≤ 0.85 | PASS |
| 3 | Limited capital, S9 first | 역순에서도 S9 pair만 허용, S6 plan은 거절, margin ratio ≤ 0.85 | PASS |
| 4 | S6 close first | S6 청산 후 S9의 PUT/CALL lot 유지 | PASS |
| 5 | S9 close first | S9 양 레그 청산 후 S6 lot 유지 | PASS |
| 6 | Simultaneous terminal close | 동일 tick에서 두 전략 청산 요청, 양 group 모두 flat | PASS |
| 7 | S6/S9 Group ID collision | 서로 다른 전략이 같은 group ID를 주장하면 PositionLot projection 전에 fail-closed | PASS |
| 8 | Strategy-specific adapter isolation | S6 execution gate와 S9 validation adapter의 동일 Runtime 결합은 현재 factory guard가 fail-closed로 거부 | PASS (guard behavior) |

## 검증 실행

- Command: `py -m pytest -q tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py -k a10_s25`
- Result: **8 passed / 15 deselected / 0 failed**, 4.59s.
- Ruff `I001/F821/F841`, `py_compile`, `git diff --check`: PASS.
- Test file SHA-256: `BAB5CFC26DB4B39014E3F90A0BAC32CFE41D2643607E183A590534D921B25AF6`.
- Full pytest 및 전체 `validation_only` suite는 이 단계에서 중복 실행하지 않음. Full pytest skip=0 기준은 Stage 4-2.

## 한계 및 OPEN

- 동시 시나리오 signal은 deterministic test driver로 발생시켰다. S6/S9 각각의 natural-signal E2E는 No.1940/1979의 독립 검증을 재사용했으며, 이 결과를 두 전략의 실제 strategy logic 동시 자연 신호 인증으로 해석하지 않는다.
- Factory는 S6 validation execution gate와 S9 strategy-specific validation adapter를 같은 Runtime에 결합하는 것을 명시적으로 금지한다. 이번 테스트는 해당 fail-closed 경계를 확인했을 뿐, adapter composition 기능을 구현하지 않았다.
- No.1932의 85%는 synthetic fixture limit이다. Stage 1-C 사용자 계좌 위험값·전략별 자본 배분·우선순위는 여전히 null/fail-closed. 운영 allocator, fair allocation, pending reservation을 구현·활성화하지 않음.
- No.1885 durable reservation ownership/restore, cross-process exactly-once, provider ACK/terminal close, 공식 KIS identity/multiplier/tick/tradability/fees/margin/calendar는 OPEN.
- Production source defect는 재현되지 않았다. Production source 변경 없음, 신규 결함 대장 항목 없음.

## Git / 보존

- Test-only commit: `7ab3777cc13ace5c98da537585c8a69bf3b85f9c` — `test: cover A10 S6 S9 shared runtime scenarios`.
- Commit은 변경 테스트 파일 1개만 명시 stage; non-force push 완료; push 후 live `origin/Project200` HEAD 일치 확인.
- Root HEAD `d21f6ab3450b58f03627feee05455cef1afd1cf6`; dirty/untracked 204개 유지. Root fast-forward 없음.
- No Live / REAL_VTS / real account / order or provider API / collector restart / new data collection / `.env` / token cache / scheduler / operating-setting changes.

## 다음 단계

Stage 2-6 — S6/S9 종합 판정표 작성 및 SSOT §4 최신화. 이 보고서 저장 후 Stage 2-6은 별도 승인 대기.