# A10 Validation-only 보완 작업 보고서 — 2026-12-02

## 최종 판정

**VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE**

이번 보고서는 사용자 승인으로 진행한 별도 Validation-only 보완 작업(V6-1~V6-10)의 결과다. A10 원문 Stage 6-1~6-10을 재정의하거나 대체하지 않는다. A10 원문 Stage 6의 실계좌·API·실제 provider 연결 및 최종 Go/No-Go 게이트는 계속 NOT STARTED / NOT APPROVED다.

## 승인 범위

- Notion `[No.1964 답변내용요약] A10 Validation-only 보완 작업 승인 및 범위 구분 (2026-12-02)`에 사용자 승인 범위 기록.
- 전략 범위는 A10 Stage 5 및 1-D 결정에 따라 S6 단일 후보만 유지.
- 실계좌, Live/REAL_VTS, 실제 주문 API/provider, 신규 실시간 수집, collector 재시작, `.env`/token cache/운영 설정/scheduler 변경은 금지.
- 기존 완료 검증은 반복하지 않고 기존 증거를 재사용.

## 작업 결과

| 작업 | 판정 | 결과 |
|---|---|---|
| V6-1 전략 범위 확정 | COMPLETE | S6 단일 후보. 다른 전략은 이번 검증 범위 밖 |
| V6-2 진입·청산 조건 | COMPLETE | Stage 2-2 및 Stage 4-1의 기존 E2E 증거 재사용 |
| V6-3 옵션 identity·계약 단위 | PARTIAL | KIS Master archive SHA/row integrity 확인. S6 실제 KIS contract binding 및 account-authoritative multiplier 미확인 |
| V6-4 Virtual 주문·체결 lifecycle | COMPLETE | 기존 Virtual OMS/fill/close/outbox 증거 재사용. 실제 provider semantics 제외 |
| V6-5 가상 위험 한도 | PARTIAL | synthetic-only fail-closed gate 확인. 1-C 운영 위험값은 null/fail-closed |
| V6-6 동시 실행·중복 런 방지 | COMPLETE | M-001 수정 및 multiprocessing 회귀검증, Project200 반영 |
| V6-7 장애·재시작·복구 | COMPLETE | torn-state/crash/restart/reconciliation-required fail-closed 검증 |
| V6-8 비용·세금·슬리피지·증거금 | PARTIAL | authoritative 입력 미확인. 임의 수치 대입 금지 |
| V6-9 결과 비교·결함 수정 | COMPLETE | S6 기존 결과 비교, M-001 수정 반영. 수익성 판정은 하지 않음 |
| V6-10 최종 보고 | COMPLETE | 본 보고서 |

## 기존 검증 증거 재사용

- Stage 2-2 S6 natural-signal E2E: 4,632 events, natural signals 3, Virtual orders/fills 4/4, rejects/runtime failures 0, final flat.
- Stage 4-1 S6 shadow replay: 59,475 events, natural signals 4, Virtual orders/fills 4/4, rejects/runtime failures 0, final flat.
- T4 X3: 12 defect types, 3 distinct rounds, D-001~D-024 regression closure.
- Synthetic premium/IV/contract inputs are validation supplements only. They do not prove profitability, real contract identity, tradability, broker fills, or Live readiness.

## M-001 수정

Stage 4-3 independent review의 M-001(서로 다른 run_id의 동시 runtime 시작에 대한 global lock/lease 미확인)을 수정했다.

- root 단위 OS process lock으로 validation runtime admission을 직렬화.
- 같은 프로세스의 같은 run_id는 ref-counted lease 공유, 서로 다른 run_id는 차단.
- 다른 run_id의 unresolved snapshot이 남아 있으면 신규 runtime 진입 차단.
- 같은 run_id 재시작은 snapshot restore를 허용하되 RECONCILIATION_REQUIRED로 fail-closed.
- 프로세스 crash 후 OS lock 회수 및 명시적 close를 회귀검증.

코드 커밋: `2d23be24201aab740f962a27236775cc0475e169`  
메시지: `fix: serialize S6 validation runtime admission`  
변경 파일 4개:
- `core/strategy/track6_daily_tail_insurance.py`
- `environments/high_speed/track6_validation_state_store.py`
- `tests/environments/high_speed/test_track6_validation_state_store.py`
- `tests/environments/high_speed/test_validation_only_track6_gates.py`

non-force fast-forward push 완료. 원격 `Project200` HEAD = `2d23be24201aab740f962a27236775cc0475e169`.

## 회귀검증

- S6 관련 테스트 묶음: **99 passed**.
- `tests/core`: **402 passed**.
- `tests/environments/high_speed`: **110 passed**.
- high_speed 검증에는 clean worktree에 없는 S7/S8 derived test fixture 3개 폴더를 Root에서 임시 복사해 사용했고, 검증 후 복사본을 삭제했다. Root 원본은 변경하지 않았다.
- 전체 pytest는 실행 제한으로 완료 판정하지 않았다. 위에 명시한 테스트 묶음만 PASS로 기록한다.

## 미해결 게이트

1. S6 실제 KIS contract identity ↔ master binding, account-authoritative multiplier/tick/tradability.
2. IV 단위·정규화 및 fresh authoritative option quote.
3. 실제 수수료·세금·슬리피지·증거금 입력.
4. 실제 provider ACK/receipt/idempotency, broker reconciliation, late-fill 및 terminal-close.
5. A10 1-C 총자본 일일 손실 한도, 전략별 배분·우선순위, 동시 보유 상한.
6. 실제 계좌·provider 기반 검증 및 법률·세무·계약 확인.

## A10 원문 Stage 6 상태

A10 원문 Stage 6-1~6-10은 이번 Validation-only 보완 작업과 구분한다. 실계좌/API 연결, 실제 provider 연결, 소액 실계좌 파일럿, 운영 모니터링 활성화, 최종 Go/No-Go는 승인되지 않았고 시작하지 않았다. 이번 보고서 완료는 실투자 준비 완료를 뜻하지 않는다.

## Checkout synchronization note — 2026-12-02

- Remote `origin/Project200` and the isolated validation worktree are at `9e8f173ad988d6cbecbcf9af55873f781a41f488`.
- Primary Root checkout `C:\Users\white\Desktop\MovingProject\KOSPI200_Project` remains at `d21f6ab3450b58f03627feee05455cef1afd1cf6`. Its existing uncommitted `tests/environments/high_speed/test_validation_only_track6_gates.py` overlaps an incoming commit path; Root fast-forward was intentionally withheld to preserve the local edit.
- Root's 204 existing dirty/untracked entries were not reset, stashed, deleted, or overwritten. Continue code work from an isolated worktree until the Root overlap is reconciled explicitly.

## A10 Stage 6 Validation-only 승인 및 후속 진행 — No.1966 (2026-12-02)

- User explicitly approved Stage 6-1~6-10 for Validation-only scope. This supersedes the earlier No.1965 statement that all Stage 6 work awaited a separate approval. The approval does not include real account, Live/REAL_VTS, order/provider API, new real-time collection, collector restart, .env/token cache/scheduler/operational configuration changes.
- Previously completed boundaries are reused, not repeated. No.1964 V6 results remain the evidence for Stage 6-1/2/4/6/7/9 and earlier S6 validation-only lifecycle checks.
- Stage 6-3: reproduced stale-expiry contract selection in Track6OptionContractSource when an upstream master double returned an out-of-expiry row. Added exact expiry revalidation in both select() and select_ranked_candidates(). Code commit `cce17baec922504c0f3dc20c56116a2c5b7287cd`, non-force pushed to Project200. Contract-source tests 6 passed; downstream S6 regression 25 passed.
- Defect ledger D-025 records the cause, fix commit and regression tests. Actual KIS contract binding, account-authoritative multiplier/tick/tradability remain OPEN.
- Stage 6-5: reuse prior synthetic hard-cap/provenance/fail-closed evidence. Actual 1-C account risk limits remain null/fail-closed; no synthetic values promoted to operating values.
- Stage 6-8: official KIS branch-account online fee schedule (published as of 2025-10-27) checked against the existing validation-only fee model; fee-model tests 3 passed. Individual account fee tier/discount remains unknown. Income Tax Enforcement Decree Article 167-9, effective 2026-07-01, specifies 10% capital-gains tax rate for covered derivatives; this is not a per-fill commission. Actual execution slippage, account margin and S6 fee-inclusive max-loss integration remain OPEN.
- Sources: KIS fee schedule https://m.koreainvestment.com/main/customer/guide/_static/TF04ae010000.jsp?tab=3 ; Income Tax Enforcement Decree Article 167-9 https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lspttninfSeq=126601 ; NTS derivatives capital-gains guidance https://www.nts.go.kr/tax/sub/1.5.4.%ED%8C%8C%EC%83%9D%EC%83%81%ED%92%88%EC%97%90%20%EB%8C%80%ED%95%9C%20%EC%96%91%EB%8F%84%EC%86%8C%EB%93%9D%EC%84%B8%20%EC%8B%A0%EA%B3%A0%EB%82%A9%EB%B6%80%20%EC%95%88%EB%82%B4.html .
- Current Stage 6 verdict: `VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE`. Overall pytest was not run. No Live/account/order API or new data collection was used.
- Detailed approval/progress and D-025 are recorded in Notion No.1966 and the A10 defect ledger.
