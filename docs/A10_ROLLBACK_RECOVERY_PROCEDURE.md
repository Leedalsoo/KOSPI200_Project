# A10 Stage 4-6 ? current S6?S9 recovery addendum (2026-12-03)

> Supersedes historical S6-only recovery examples below for current candidate scope. This is a validation-only procedure, not an operational authorization.

## S9 partial-fill and restart recovery
1. Freeze new S9 entries and automatic retry when a restart finds unresolved reservation/retry state.
2. Restore the durable S9 journal and compare reservation/retry state with execution projections, ExecutionReport fills, PositionLot, FeeLedger and Bridge projection.
3. Set restored quote freshness false. Require fresh validation inputs before any further validation action.
4. If only one leg filled, preserve that exact held leg and its open PositionLot. Do not infer pair-flat, release the reservation or synthesize a missing fill.
5. Require human inspection of cancel request/confirmation and terminal evidence. Only after reconciliation may the validation run be returned to PRECHECK.
6. Retry policy remains: timeout 5 minutes, cancellation confirmation, wait 5 minutes, then residual BUY quantity only. After restart, do not auto-resubmit before human reconciliation.
7. If official next-session open or previous official close is missing/unverified, do not evaluate the ?1.00% exit branch from synthetic substitutes as if official; mark REVIEW_REQUIRED.

## S6/S9 common rollback boundaries
- Candidate order remains S6 ? S9, one strategy/one contract at a time. Simultaneous operational execution is not certified.
- Stage 1-C account risk values remain null/fail-closed; no new operational entry.
- D-035 fix covers same-store concurrent validation-only projection writes. It does not establish cross-process exactly-once or provider/broker ACK.
- No.1885 is Track7/S7-only and is not S9 recovery evidence.
- Restore from approved D:/E: local copies only into an isolated destination, verify manifest and SHA-256, and exclude .env/KIS token caches. D:/E: are same-PC copies under the user's explicit exception, not offsite disaster recovery.
- Any non-flat lot, unresolved intent, uncertain cancellation, identity mismatch or ledger divergence remains HALTED/REVIEW_REQUIRED. Never auto-release or claim flat.
- No Live/REAL_VTS/real account/order/provider API, collector restart, new collection, .env, token cache, scheduler or operating-setting change.

# A10 Stage 4-6 — 롤백 및 복구 절차 (문서 전용)

## 1. 적용 원칙

- 롤백은 코드/문서 변경을 이전 검증된 커밋으로 되돌리는 절차이며, Raw/Canonical/manifest/합성 원본이나 사용자 Root 작업물을 덮어쓰는 절차가 아니다.
- Live/REAL_VTS/실계좌/주문 API/collector/scheduler/운영 설정/.env/token cache에는 이 문서만으로 접근하거나 변경하지 않는다.
- Root의 기존 dirty/untracked 203개와 Graphify 자료는 보존한다. 수정은 격리 worktree에서 수행한다.

## 2. 이상 발생 시 즉시 조치

1. 해당 validation run을 HALTED로 기록하고 신규 진입·자동 재제출·자동 재개를 차단한다.
2. run_id, branch/commit, error code, timestamp, strategy/group/leg, 관련 trace와 로그 위치를 기록한다.
3. Raw/Canonical/manifest 및 기존 결과를 수정·삭제하지 않고 SHA-256을 기록한다.
4. unresolved outbox intent, working order, non-flat lifecycle snapshot이 있으면 자동 복구·재제출하지 않는다. 사람 대사 전 재개하지 않는다.

## 3. 코드 변경 롤백

1. 격리 worktree에서 현재 HEAD, 변경 파일, 테스트 결과, 직전 검증 커밋을 확인한다.
2. 롤백이 필요한 결함을 실패 테스트로 재현한다. 원인과 영향 범위를 특정한다.
3. 승인된 수정 또는 revert를 격리 worktree에서 수행하고 관련 회귀 테스트를 실행한다.
4. 변경 파일만 명시적으로 stage/commit한다. Root의 미커밋 자료를 stage하지 않는다.
5. non-force fast-forward 방식으로 Project200에 반영하고 origin/Project200 HEAD를 재조회한다.
6. Root는 원격 변경을 fast-forward할 때도 기존 dirty/untracked 상태를 사전·사후 비교해 보존한다.

## 4. 데이터·백업 복구

- 복구 입력은 D: `D:\KOSPI200_Project_Backup\KOSPI200_Project_20261202` 또는 E: `E:\KOSPI200_Project_Backup_2nd_20261202\KOSPI200_Project_20261202_2nd`의 보존 사본을 사용한다.
- 복원 전에 manifest 및 핵심 파일 SHA-256을 대조한다. 불일치 시 해당 사본을 사용하지 않고 다른 보존본과 No.1534/최신 Notion 기록을 대조한다.
- 복원 리허설은 별도 격리 경로에만 수행한다. Root나 기존 백업에 직접 덮어쓰지 않는다.
- `.env`, `.kis_token_cache_real.json`, `.kis_token_cache_vts.json`은 복구/복사 대상으로 취급하지 않는다.
- 두 백업은 동일 PC의 내부 디스크다. 사용자 승인으로 외장·오프사이트 요건을 면제했지만, 단일 PC/물리 장애에 대한 독립 재해복구 보장은 제공하지 않는다.

## 5. 재개 승인

- 원인·영향·복구 증거·회귀 테스트·Git SHA·백업 SHA를 기록한다.
- 모든 미해결 HIGH 결함과 recovery gate 상태를 확인한다.
- 사람의 명시적 승인 후 PRECHECK부터 다시 시작한다. 자동 재개는 금지한다.

## A11 addendum — sequential runtime rollback / stop handling (2026-12-04)

1. On X2, allocator evidence failure, non-flat snapshot, stale/uncertain order or lease conflict, latch the validation stop and block new strategy evaluation/entry.
2. Do not auto-cancel or auto-close any leg. Preserve S9 overnight one-leg positions and all pending/retry/reservation state for human reconciliation.
3. Capture run_id, active strategy, allocator SQLite snapshot/checksum, admission lease owner/fencing token, order lineage, PositionLot/fee projections and SHA-256 evidence.
4. Do not release the S6→S9 allocator or lease while pending orders, open lots, retries, unresolved reservations or incomplete position snapshots remain.
5. Revert code only in an isolated worktree using an explicit tested revert commit; never reset/clean/stash, delete branches, overwrite Raw/Canonical/manifest or alter the dirty Root checkout.
6. Restart validation only after an independently complete synthetic flatness/reconciliation record; a synthetic pass does not authorize Live or account access.

## A11 recovery boundaries (2026-12-05)

- On an anomaly, latch X2 and block new entries. Do not send automatic close/cancel orders; recovery is human-controlled and remains Virtual/validation-only.
- Before restarting a strategy/runtime, reconcile durable account snapshot, positions/lots, pending orders, unresolved multi-leg work, reservations, retries, and order lineage. S9 overnight recovery is complete only after `OVERNIGHT_INSURANCE_CLOSED` and zero durable debt.
- Restore only from a SHA-verified D:/E: backup or preserved source. Do not alter the dirty Root checkout or original Raw/Canonical/accepted/manifest data.
- Missing validation inputs may be copied temporarily into an isolated worktree only after registry SHA verification; record provenance and remove the temporary copies after testing.
- D:/E: backups are on the same PC. No offsite copy is claimed. Live/REAL_VTS/account/order API use remains prohibited before separate written Phase B approval.