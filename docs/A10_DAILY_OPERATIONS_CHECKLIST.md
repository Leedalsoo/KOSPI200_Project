# A10 Stage 4-6 ? current S6?S9 checklist addendum (2026-12-03)

> Supersedes the historical S6-only checklist below for current candidate scope. Design/validation only; no operational activation.

## Before each validation/shadow run
- [ ] Record KST date, branch/commit, run ID, S6 or S9 strategy ID, one-contract scope, mode, input manifest and SHA-256.
- [ ] Confirm the run is sequential S6 ? S9. Do not enable simultaneous S6+S9 operational execution.
- [ ] Confirm 1-C risk values remain null/fail-closed and new entry is blocked outside isolated validation fixtures.
- [ ] Confirm Option Master/Quote identity fields, expiry, strike, PUT/CALL, multiplier provenance, timestamps, quote freshness and crossed/missing quote checks.
- [ ] Treat official contract identity, tradability, multiplier, tick, fees, tax, margin and calendar as UNKNOWN until Stage 6.

## S9-specific checks
- [ ] Confirm independent ATM PUT + ATM CALL BUY/BUY pair policy, same strike, standard expiry and 15:00 KST entry in the validation scenario.
- [ ] Confirm next-session official open and previous official close provenance before evaluating the ?1.00% branch. Missing official inputs ? HALTED/REVIEW_REQUIRED, not an inferred signal.
- [ ] Track each leg's filled and residual quantity separately.
- [ ] Enforce 5-minute timeout ? cancel confirmation ? 5-minute wait ? residual-only retry. Never retry original full quantity.
- [ ] If one leg fills, retain the actual held leg overnight; do not mark pair flat or release reservation while PositionLot remains open.

## During and after run
- [ ] Monitor duplicate callbacks, cumulative fill quantity, overfill, unresolved intent, reservation/fencing state, Bridge projection, PositionLot, FeeLedger and trace.
- [ ] On restart with unresolved S9 reservation/retry, block new entry and automatic retry; restore durable state and set quote freshness false.
- [ ] Require human reconciliation of cancel/terminal evidence against ExecutionReport, PositionLot, FeeLedger and Bridge projection before resuming.
- [ ] Verify final flat state per leg and account projection. Record any remaining lot as OPEN; do not report COMPLETE.
- [ ] Record input/output SHA-256, manifest, synthetic supplementation, evidence and limitations.

## Backup / rollback note
- [ ] D: and E: backup copies are accepted under the user's explicit No.1960 exception. Both are on the same PC; do not describe them as offsite or physically independent.
- [ ] Never copy or restore .env or KIS token caches. Restore only into an isolated path and verify SHA before use.
- [ ] No Live/REAL_VTS/real account/order/provider API, collector restart, new collection, scheduler or operating-setting changes.

# A10 Stage 4-6 — 일일 운영 체크리스트 (문서 전용)

- 기준: A10 / 2026-12-02 사용자 승인 최신 상태 / S6 단일 후보 / VALIDATION_ONLY
- 본 체크리스트는 장래 validation·shadow 작업의 기록 표준이다. Live/REAL_VTS/실계좌/주문 API를 활성화하지 않는다.

## 1. 실행 전

- [ ] 승인된 작업 범위·승인자·단계·목적을 확인한다.
- [ ] Project200 branch/commit SHA, 격리 worktree clean 상태, 원본 Root의 dirty/untracked 보존 상태를 기록한다.
- [ ] run_id, strategy_id(S6 only), mode(VALIDATION_ONLY 또는 SHADOW_REPLAY), timezone(KST)을 기록한다.
- [ ] 보존 입력·manifest·SHA-256·provenance를 확인한다. 원본 데이터는 수정하지 않는다.
- [ ] Option Master↔Quote의 symbol/expiry/strike/PUT-CALL/multiplier/identity source 일치를 확인한다.
- [ ] timestamp 역전·중복·결측, quote freshness, bid/ask 누락·crossed 상태를 확인한다.
- [ ] IV 단위·정규화·만기·pair 동기 조건이 미확정이면 IV 입력을 사용하지 않고 UNKNOWN으로 기록한다.
- [ ] 계좌 위험값 null 상태에서는 신규 진입이 fail-closed인지 확인한다. 합성 입력은 validation-only임을 표시한다.
- [ ] Confirm the A11 cross-process admission lease is acquired and held by the current run; a second process must fail closed.

## 2. 실행 중

- [ ] stale/missing/mismatched identity, timestamp 역전, quote 품질 이상을 감시한다.
- [ ] signal→risk→virtual order→fill→PositionLot/Group→ledger→close→flat→trace를 추적한다.
- [ ] 누적체결·부분체결 잔량·중복 callback·미해결 outbox intent를 감시한다.
- [ ] unresolved intent, non-flat recovery, identity mismatch, risk gate 위반 시 즉시 HALTED로 분류한다.
- [ ] 자동 재제출·자동 재개를 하지 않는다. 알림 실패도 장애로 기록한다.

## 3. 종료 후

- [ ] 주문/체결 수량, PositionLot/Group, fee/PnL ledger, close/flat 및 trace를 대사한다.
- [ ] 미해결 intent·미청산 leg·비평탄 수량·누락 trace를 확인한다.
- [ ] 신호·승인·거절·Virtual 주문·체결·정지 이벤트를 요약한다.
- [ ] 합성 보완 데이터, 미검증 identity/multiplier/tick/IV/fee/tax/margin을 분리 표기한다.
- [ ] 입력·출력 SHA-256, manifest, report SHA-256을 기록한다.
- [ ] 결함은 번호·영역·원인·수정 커밋·재발 방지 테스트·심각도로 결함 대장에 기록한다.
- [ ] PASS/WARN/BLOCKED_* 판정을 기록하고 WARN/BLOCKED를 PASS로 승격하지 않는다.

## 4. 종료 판정

- `VALIDATION_ONLY_PASS(scope=...)`는 해당 합성/보존 입력 배관 범위만 의미한다.
- synthetic PnL은 수익성·거래 가능성 증거가 아니다.
- 1-C 계좌 위험값은 미확정/null/fail-closed로 유지한다.
- Stage 6의 공식 KIS 필드 대조·실계좌/provider 검증은 별도 서면 승인 전 금지한다.

## A11 addendum — S6→S9 validation-only sequence (2026-12-04)

- [ ] Confirm latest `origin/Project200` SHA and isolated worktree; do not use the dirty Root checkout.
- [ ] Confirm one active strategy only. S6 is first; S9 remains disabled unless a separately recorded synthetic test flag is used. This flag is not user approval.
- [ ] Confirm the cross-process admission lease is held by the current run and no second runtime instance is admitted.
- [ ] Before any S6→S9 handoff, require complete synthetic flatness evidence: zero account positions, open lots, pending order IDs, pending multi-leg work and reservations; complete position snapshot; reconciled orders; no durable retries/recovery debt.
- [ ] If account risk values are null, confirm dynamic risk returns zero contracts and RiskGate DENY. Never substitute the synthetic stress envelope for approved account limits.
- [ ] On X2/manual stop/evidence failure, latch stop and block new entries. Alert events are currently in-memory only; external/mobile delivery is not certified.
- [ ] No auto-cancel, auto-close, Live/REAL_VTS, account/order/provider API or new data collection.

## A11 validation-only daily checks (2026-12-05)

- Before any test or change, verify `origin/Project200` HEAD and read the remote `AGENTS.md`; work only in an isolated clean worktree, never in the dirty Root checkout.
- Capital and account-risk inputs remain `null`: verify new-entry quantity is zero and RiskGate denies entry. S6 is the only current candidate; S9 remains disabled until explicit spec approval.
- Confirm the common admission lock/lease, X2 stop latch, and sequential S6-to-S9 handoff/flatness guards in Virtual validation. No automatic close order is allowed.
- For missing test inputs, use `tests/data_registry.json` and preserved sources; copy only after exact SHA-256 match, record the source, and remove temporary copies after regression. Never modify Raw/Canonical/accepted originals.
- Verify D:/E: backup manifests and token exclusions. These backups are same-PC copies, not offsite recovery.
- Keep Live, REAL_VTS, real-account access, order APIs, credentials, `.env`, scheduler changes, collector restarts, and new collection disabled until separate written Phase B approval.