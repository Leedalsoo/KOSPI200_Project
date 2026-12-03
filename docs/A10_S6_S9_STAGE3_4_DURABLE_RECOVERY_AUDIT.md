# A10 Stage 3-4 ? S9 durable recovery implementation and closure

Date: 2026-12-03 KST
Scope: S9 validation-only / synthetic runtime only
Verdict: STAGE3_4_COMPLETE / VALIDATION_ONLY_RECOVERY_PASS / T4_CLOSED_BOUNDED / NOT_READY_FOR_LIVE

## Authority and boundaries
- Current 1-D candidate set: S6 + S9, order S6 ? S9, one strategy / one contract. S3/S4 excluded; S1/S2/S5/S7/S8 outside this candidate set.
- S9 policy remains No.1661, reaffirmed No.1980: independent ATM PUT+CALL BUY/BUY, 15:00 KST entry, next-session official open vs previous official close absolute move >=1.00% closes both legs; otherwise stop-loss closes both; 5-minute timeout ? cancel confirmation ? 5-minute wait ? residual BUY retry; one filled leg is held overnight.
- No.1885 is Track7/S7 only and is not S9 evidence.
- This result is validation-only plumbing, not broker authority, production execution, profitability, or Live readiness.

## Implemented
1. SQLite WAL append-only S9 reservation/retry journal with canonical JSON, SHA-256 hash chain, chain verification, explicit connection closure, and BEGIN IMMEDIATE serialized writes.
2. Five-second database writer lease with monotonically increasing fencing token. Active competing writer is rejected; stale writer with superseded token is rejected. Lease is released only when all reservations and retries are terminal/idle.
3. Durable reservation and retry intent includes run_id, gross premium, KST due timestamp and attempt number. Ambiguous/mismatched run_id during recovery fails closed.
4. Durable execution projection events persist plan, option identity, broker command (or no-submit marker), and ExecutionReport/fills. Group and PositionGroupSnapshot projections are also persisted.
5. Restart replay restores PositionLotStore, FeeLedger, VSSF virtual account positions/balance/fees, Bridge reports/groups/leg positions/provenance/execution legs/fingerprints/pending orders and group snapshots.
6. Track9 strategy initialization reconstructs OVERNIGHT_INSURANCE_PARTIAL from restored open lots. Restarted group snapshots force quote_freshness_verified=False.
7. Recovery policy: unresolved reservation blocks new S9 entry and automatic retry. Human reconciliation with open lots clears pending retry intent but retains the group reservation; only actual close/flat reconciliation releases it. No automatic re-submit.
8. Separate-process regression verifies active lease rejection, takeover after explicit release, and stale-writer rejection.

## Test-first defects
- D-033 Low: SQLite connection context-manager use left handles open on Windows. Fixed with contextlib.closing; file deletion regression passes.
- D-034 Low: writer lease remained held after all reservations/retries were terminal, blocking a subsequent independent FAST/DETAILED validation run. Fixed by releasing the lease only when the journal is idle; FAST/DETAILED parity regression passes.
- D-032 Medium remains previously fixed; this stage found no new medium/high defect.

## Verification
- S9 focused: 34 passed.
- tests/validation_only: 188 passed / 0 skipped.
- Full repository pytest: 1,928 passed / 0 skipped / 0 failed (146.42s).
- compileall: PASS.
- Ruff I001,F401,F821,F841 on changed source/tests: PASS.
- git diff --check: PASS.
- Restart E2E verifies one-leg PUT fill + rejected CALL, PositionLot/FeeLedger/VSSF account/Bridge projections restored, S9 strategy state restored as OVERNIGHT_INSURANCE_PARTIAL, stale quote freshness rejected, no automatic retry, and open reservation retained after human reconciliation.
- No.1534/No.1944 provenance inputs were SHA-verified from preserved Q25_A8_R10 and Root source baselines, copied temporarily to the isolated worktree for the full suite, then removed. Original data unchanged.

## T4 bounded closure
- Stage 3-1 matrix: No.1983.
- Stage 3-2 focused gap closure and D-032 fix: No.1984.
- Stage 3-3 clean rounds/full regression and OPEN classification: No.1985.
- Stage 3-4 durable recovery implementation: No.1986?No.1989.
- The S9 validation-only durable recovery item is now closed. Remaining Stage 1-C risk values stay null/fail-closed by user decision; provider-authoritative ACK/idempotency, official KIS/KRX identity/multiplier/tick/tradability/expiry/calendar/quote/official close-open, actual costs/margin and real-account reconciliation remain Stage 6 only.
- No.1885 Track7/S7 durable reservation remains OPEN/UNAPPROVED and excluded from S9 evidence.
- T4 is CLOSED_BOUNDED only for the current S6+S9 candidate verification scope. It does not certify external provider semantics or Live readiness.

## Git and safety
- Code commits: e9c53ca20f6594676299beacd51de84b85d54678, 8f0bdba04ec1e039a4a55ba4859d2ce1965105fb, 3ab963e3812b707745a3665c3e3fec7a192eb556.
- All commits were pushed non-force to origin/Project200; latest code HEAD at this report revision: 3ab963e3812b707745a3665c3e3fec7a192eb556.
- No Live/REAL_VTS/real account/order/provider API, collector restart, new collection, .env, token cache, scheduler or operating-setting change.
- Root checkout HEAD unchanged; current porcelain dirty/untracked count 205 (prior snapshot 204). The one-entry delta was left untouched; no Root reset/stash/clean/fast-forward or intentional Root edit.
- Stage 4 has not started. Next stage requires separate approval under A10's one-approval/one-stage rule.
