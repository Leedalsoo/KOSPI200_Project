# A11 A-3-1 — S6/S9 공통 전역 Runtime Admission Lock (2026-12-04)

## 판정

`VALIDATION_ONLY_GLOBAL_ADMISSION_LOCK_PASS_NOT_RUNTIME_INTEGRATED`

## 기존 상태 대조

- S6 `Track6ValidationStateStore`에는 `root`별 `.track6-runtime-admission.lock` 및 multiprocessing spawn/owner crash 회귀가 이미 존재한다.
- S9 `S9ValidationOnlyDurableStateStore`에는 SQLite writer lease(TTL 5초), fencing token, multiprocessing takeover/stale writer 회귀가 이미 존재한다.
- 두 lock은 서로 다른 저장소 경로와 lifecycle을 사용하므로 S6/S9 공통 Runtime entrypoint가 같은 global admission path를 공유한다는 근거는 없었다. 따라서 M-001을 완전 해결로 간주하지 않았다.

## 구현

- 신규 `application/composition/strategy_runtime_admission_lock.py`에 OS-backed shared lock을 구현했다.
- Windows는 `msvcrt.locking`, POSIX는 `fcntl.flock(LOCK_EX|LOCK_NB)`를 사용한다. 두 번째 process는 기다리지 않고 `GLOBAL_ADMISSION_LOCKED`로 fail-closed된다.
- lock path는 호출자가 공통으로 전달해야 하며 S6/S9별로 다른 path를 주면 cross-strategy exclusion이 성립하지 않는다.
- lock file은 persistent diagnostic metadata를 보관하며 삭제하지 않는다. 파일 metadata는 참고값이고 kernel lock ownership이 권위 기준이다. owner process 종료 시 OS가 lock을 해제한다.
- 계좌/Live/REAL_VTS/order API와 연결하지 않았다. Runtime integration은 A3-2에서 validation-only composition에 연결한다.

## 검증

- RED: 신규 모듈 부재로 test collection `ModuleNotFoundError` 재현.
- GREEN: S6 owner가 lock을 보유한 동안 S9 second process 거부, 정상 release 후 순차 S9 획득, S9 owner process 종료 후 S6 재획득, identity 누락 fail-closed: 3 passed.
- 기존 S6 global lock + S9 SQLite lease 회귀 포함 집중: 35 passed.
- Ruff/compileall/diff-check: PASS.
- 전체 pytest: **1,980 passed / 0 failed / 0 skipped** (144.15초).

## 제한

이 단계는 공통 lock primitive와 process-level contract를 구현한 것이다. 현재 `AutomatedVirtualTradingLoop`/StrategyHub가 이 lock을 실제로 획득하는 통합은 아직 아니다. A3-2에서 shared runtime composition root에 연결하고 S6/S9 순차 실행을 검증하기 전까지 실제 runtime start가 차단된다고 주장하지 않는다.

Evidence JSON SHA-256: `b2e0286c8cf57e6dcb8d1f546f642b3fea59573957aea68679aa3ee1c9d59f52`.

`NOT_READY_FOR_LIVE` 유지.

## A11 superseding status (2026-12-05)

M-001 is closed for the A11 validation-only S6→S9 runtime entry path: the common cross-process admission lease is acquired before runtime construction and held for the run; a second process is rejected. This does not certify generic production runtime, broker/provider ownership, ACK, or standalone adapter use. S9 remains disabled by default and unapproved for runtime.