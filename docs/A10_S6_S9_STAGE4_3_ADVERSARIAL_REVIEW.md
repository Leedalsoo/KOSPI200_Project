# A10 Stage 4-3 ? S9 durable projection concurrency review (2026-12-03)

## Verdict

STAGE4_3_PARTIAL / SELF_ADVERSARIAL_REVIEW_COMPLETE / INDEPENDENT_REVIEW_PENDING / VALIDATION_ONLY_PASS(scope=concurrent durable projection idempotency) / NOT_READY_FOR_LIVE

This is a bounded adversarial review of the current S6 ? S9 candidate scope. It does not satisfy the separate-reviewer requirement; Stage 4-3 remains partial.

## Reproduced defect D-035 ? concurrent duplicate durable projection

S9ValidationOnlyDurableStateStore.record_execution_projection() and record_group_projection() performed their duplicate pre-check before entering the SQLite BEGIN IMMEDIATE write transaction. Two threads using the same store could both pass the pre-check, then append the same projection twice. The restart projection reader would return duplicate execution records; the Bridge restore path applies restored execution fills, so duplicate journal rows could corrupt the validation-only restored position/account projection.

- Test-first RED: two parametrized concurrency cases failed before the fix (2 failed); each observed 2 journal rows where exactly 1 was expected.
- Fix: enforce duplicate detection for EXECUTION_PROJECTION_APPLIED and GROUP_PROJECTION_SNAPSHOT inside the serialized _append() transaction. The second writer sees the committed event and returns without appending.
- Scope: same-process concurrent writers using the shared store instance. This does not certify broker/provider idempotency or Live exactly-once semantics.
- Severity: Medium ? duplicate restored execution projections can distort synthetic fills/PositionLot/account reconstruction.

## Verification

- Focused durable-store tests: 11 passed.
- tests/validation_only: 190 passed.
- Full repository pytest: 1,930 passed / 0 failed / 0 skipped (149.47s).
- compileall: PASS.
- Ruff on changed source: PASS. Ruff on changed test: PASS with two pre-existing findings excluded (UP017, BLE001).
- git diff --check: PASS.

## Data provenance and restoration

The first full-suite preflight without data hydration returned 1,847 passed / 51 failed / 28 skipped / 4 errors because the isolated worktree lacked the pinned No.1534/No.1944 registry inputs. It was not counted as regression evidence.

- Registry SHA-256: 5d3ea7b6fa4201495d5a2357b93209087c2e77a0e58eb72309cfe673876a5709; all 99 source entries matched.
- Preserved source worktree: Q25_A10_D024_FULLRUN_20261202_03, commit b6ed75833648acf210c1e81f50d154fdc3ce1d38, clean.
- Restored 97 files / 215,795,740 bytes after per-file SHA verification; 2 pre-existing matching files were not touched.
- After full pytest, all 97 temporary copies were SHA-verified and removed. Source worktree remained clean; original source data was unchanged.

## Git

- Code/test commit: 45da46a20bd34d6cd1644e6162d1c7c4067a8b9c (only the durable store and its regression test).
- Non-force push to origin/Project200 completed; remote HEAD verified equal to the code commit.
- Documentation/SSOT/defect-ledger update is tracked separately in the following docs-only commit.

Notion record: https://app.notion.com/p/42b5f4f6eaa181dcb087d50ad2877e84 (No.1992).\n\n## Independent review and remaining boundaries

A read-only Claude Code review attempt returned 'Credit balance is too low'; the OpenCode Oracle review attempt could not run because its OpenCode API key had expired. No external reviewer response was obtained. No separate reviewer/agent was available in the connected workspace; the Notion agent-search capability is not enabled for this workspace. Therefore this review is not marked independent and Stage 4-3 is not complete. A second reviewer must inspect the SSOT, current diff, tests, strategy acceptance matrix and defect ledger.

Stage 1-C account risk values remain null/fail-closed. No.1885 remains Track7/S7-only and is not S9 evidence. Official KIS/KRX contract identity, multiplier, tick, tradability, calendar, quote/official open-close, account fee/tax/slippage/margin, and provider ACK remain outside this validation-only scope. No Live/REAL_VTS/real account/order/provider API, collector restart, new collection, .env, token cache, scheduler, or operating-setting changes were made.

Current S6?S9 T7 design/checklist/rollback alignment is documented in Notion No.1993: https://app.notion.com/p/42b5f4f6eaa18148b53ef753aa6853dd.
## 사용자 결정 반영 — Stage 4-3 검토 증거 수용 (2026-12-03 KST)

- 사용자는 별도 reviewer 인증을 현재 준비할 수 없음을 확인하고, ChatGPT가 수행한 본 문서의 S6+S9 자체 적대적 검토를 Stage 4-3 검토 증거로 인정했다. Notion 결정 No.1996.
- 상태: STAGE4_3_COMPLETE_FOR_STAGE5 / SELF_ADVERSARIAL_REVIEW_ACCEPTED_BY_USER / INDEPENDENT_REVIEW_NOT_PERFORMED / PRELIVE_REVIEW_REQUIRED.
- 이는 Stage 5 진행을 위한 사용자 승인 예외다. 별도 에이전트의 독립 검토를 받았다고 주장하지 않는다.
- 실거래 전 재검증·재검토는 필수다. 공식 KIS/KRX 기준, 실제 provider ACK/reconciliation, 계약·비용·증거금·계좌 위험값을 field-by-field 대조한다.
- D-035 회귀 및 focused 11, validation_only 190, full pytest 1,930 passed / 0 failed / 0 skipped 증거는 유지하며 동일 테스트를 반복하지 않는다.
- Stage 6은 별도 승인 전 금지. NOT_READY_FOR_LIVE.
