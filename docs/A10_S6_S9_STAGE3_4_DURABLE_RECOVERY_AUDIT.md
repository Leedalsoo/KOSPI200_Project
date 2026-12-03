# A10 Stage 3-4 - S9 durable reservation and retry recovery audit

Date: 2026-12-03 KST
Scope: S9 validation-only / synthetic runtime only
Verdict: `STAGE3_4_PARTIAL / VALIDATION_ONLY_AUDIT_COMPLETE / DURABLE_RECOVERY_OPEN / T4_NOT_CLOSED / NOT_READY_FOR_LIVE`

## Current authority and scope
- Latest 1-D decision: S6 + S9, order S6 ? S9, one strategy / one contract; S3/S4 excluded and S1/S2/S5/S7/S8 outside this candidate set. This supersedes the earlier S6-only Stage 3-4 scope in No.1945/1950.
- S9 policy remains No.1661, reaffirmed in No.1980: independent ATM PUT+CALL BUY/BUY, 15:00 KST entry, next-session official open vs previous official close absolute move >=1.00% closes both legs; otherwise stop-loss closes both; 5-minute timeout ? cancel confirmation ? 5-minute wait ? residual BUY retry; one filled leg is held overnight.
- 1-E card does not define a separate S9 durable-restart ownership/restore policy. Its No.1885 item is explicitly Track7/S7 and must not be used as S9 evidence.
- Existing S6 Stage 3-4 evidence (No.1945-1951) is not evidence for S9.

## Source audit
1. `application/composition/track9_validation_only_runtime_adapter.py`: `_reserved` is instance-local; `_reservation_lock` is a process-local `RLock`; no cross-process lock, durable journal, owner lease/fencing token, or restart restore is wired. Release methods only mutate memory.
2. `application/composition/virtual_multi_leg_execution.py`: `_s9_retry_schedule` and `_s9_retry_attempts` are instance-local dictionaries. The five-minute retry timestamp and attempt counter are not persisted; Bridge reconstruction loses the scheduled retry state.
3. Existing `Track6ValidationStateStore` / `Track6ValidationOutboxStore` are S6-specific and are not S9 proof.
4. Factory wiring passes only the S6 outbox store. No S9 durable reservation/retry store is injected.

## Stage 3-4 outcome
- D-032 remains valid within its in-process atomicity scope; it does not solve cross-process or durable state.
- No new production source defect was reproduced in this read-only boundary audit. Remaining items are missing S9 durable-recovery capability/policy, not a newly reproduced defect. No code/test change and no new defect-ledger entry.
- Reused evidence: No.1984 S9 focused + validation_only 248 passed; No.1985 full pytest 1,919 passed / 0 skipped and validation_only 179 passed / 0 skipped. No duplicate tests rerun.

## Required design before implementation
The conservative validation-only design should use an append-only, hash-chained S9 reservation/retry journal with cross-process serialized writes and monotonically increasing sequence/fencing generation. On restart, unresolved reservation/retry intent must be restored as unresolved and block new S9 entry; no automatic re-submit until persisted cancel/terminal evidence and current Virtual lots are reconciled. Retry may resume only from recorded KST due time, with remaining quantity recalculated from reconciled execution fills and a fresh attempt identity.

This is a proposed validation-only recovery contract, not yet implemented or approved as a Production/broker contract. It must not claim provider ACK, broker idempotency, or real account reservation authority.

## Remaining OPEN
- S9 durable reservation source, cross-process writer serialization, owner/fencing generation, restore across runtime reconstruction.
- S9 retry schedule/attempt persistence and restart reconciliation before retry.
- Restored execution report / PositionLot / FeeLedger / Bridge projection parity needed before residual retry.
- Stage 1-C account daily loss, allocation/priority, concurrent position limits remain null/fail-closed.
- Provider-authoritative ACK/idempotency/reconciliation and actual broker late-fill/terminal close remain Stage 6 only.
- Official KIS/KRX identity, multiplier, tick, tradability, expiry/calendar, quote and official close/open, actual costs/margin remain Stage 6 only.

## Safety and repository
- No Live/REAL_VTS/real account/order/provider API, collector restart, new collection, .env/token cache/scheduler/operating-setting changes.
- Root HEAD and 204 dirty/untracked entries remain preserved; no Root fast-forward/reset/stash/clean.
- Audited at live `origin/Project200` HEAD `e073424ee70a3bddca07ec4e51b4e74c5498adf6`.
- No source files changed. Documentation/evidence only.
- Next: continue Stage 3-4 by implementing and testing the validation-only S9 durable journal + restart-safe retry/reconciliation boundary. T4 remains open until these required local boundaries pass.


## Implementation update ? 2026-12-03

### Implemented (validation-only)
- New application/composition/s9_validation_only_durable_state_store.py: append-only SQLite WAL journal; canonical JSON event payloads; SHA-256 hash chain; chain verification on open; explicit connection closure.
- Reservation acquired/released events persist gross premium and restore unresolved reservations on adapter reconstruction.
- Retry scheduled/completed events persist KST retry due timestamp and attempt number. The Bridge receives the same store from the factory.
- BEGIN IMMEDIATE serializes journal writes and enforces the synthetic max_concurrent_groups limit inside the database write transaction.
- If the process restarts with unresolved reservations/retries, S9 entry is fail-closed and the retry worker returns without resubmitting. Human reconciliation requires a non-empty evidence reference and clears only the named group.
- No.1885 was not reused; this is a separate S9 validation-only store.

### Test-first defects and evidence
- D-033 (Low): the first store implementation used SQLite connection context managers as if they closed connections; on Windows the journal file remained locked during cleanup. Fixed all store connection scopes with contextlib.closing; added a file-handle release regression test.
- S9 focused tests: 32 passed.
- tests/validation_only: 186 passed.
- Full repository pytest: 1,925 passed / 0 skipped / 0 failed (146.44s); tests/validation_only: 185 passed / 0 skipped / 0 failed (5.72s); S9 focused: 30 passed.

### Remaining OPEN ? T4 is not closed
- Added a database-backed writer lease with a five-second expiry and monotonically increasing fencing token on takeover. A stale writer whose token was superseded is rejected. A separate-process regression proves active-lease rejection, takeover after explicit release, and stale-writer rejection. The adapter releases the lease only after all reservations and retries are terminal.
- The journal persists reservation/retry intent, but does not yet restore execution reports, PositionLot, FeeLedger, and all Bridge projections after restart. No automatic retry is permitted until this boundary is closed or an explicitly accepted operating restriction is recorded.
- Stage 1-C account daily-loss/allocation/concurrent-position values remain null/fail-closed.
- Provider ACK/idempotency, official KIS/KRX identity/contract fields, actual costs/margin, and real account reconciliation remain Stage 6 only.
- Verdict remains STAGE3_4_PARTIAL / VALIDATION_ONLY_RECOVERY_GATE_PASS / T4_NOT_CLOSED / NOT_READY_FOR_LIVE.
- Follow-up code commit 8f0bdba04ec1e039a4a55ba4859d2ce1965105fb adds the five-second writer lease, monotonically increasing fencing token, stale-writer rejection, and idle lease release; non-force pushed.
