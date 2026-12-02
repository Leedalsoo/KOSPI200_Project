# A10 Stage 3-2 - S6/S9 focused X3 gap closure (2026-12-03 KST)

## Verdict

`STAGE3_2_COMPLETE_BOUNDED / VALIDATION_ONLY_PASS(scope=S9 in-process reservation atomicity) / CROSS_PROCESS_OPEN / T4_NOT_CLOSED`

Stage 3-2 addressed the only newly eligible local validation-only sub-boundary identified during the S6/S9 matrix review: S9 concurrent in-process group reservation. The matrix contains no unmapped cells after this update. Existing OPEN cells requiring cross-process durable ownership, provider semantics, official market data, or user operating values remain OPEN and were not fabricated into PASS.

## Evidence reuse and scope

- Candidate order remains S6 - S9, one strategy / one contract.
- S6's three focused areas from No.1942 were reused: identity/quote; lifecycle/cancel/late-fill/terminal; persistence/restart/concurrent-writer. No duplicate tests were rerun.
- S9 existing identity/quote, partial-fill, cancel/retry, late-fill, callback replay, restart-lot reconstruction, and terminal callback retry evidence from No.1663, No.1902-1912, No.1936-1938, No.1978-1980 was reused.
- S9 process-local `_reserved` capacity check-and-set was the only eligible uncovered validation-only sub-boundary. Provider-authoritative cross-process reservation/lease/fencing and durable restore are not eligible without an approved persistence/provider contract; they remain OPEN.

## Defect D-032 - S9 concurrent reservation over-admission

| Field | Result |
|---|---|
| Severity | Medium |
| Area | S9 validation-only runtime adapter; in-process concurrent group admission |
| Cause | Unsynchronized `group_id`/`len(_reserved)` capacity check followed by dictionary insertion allowed two concurrent callers to both observe capacity when the synthetic `max_concurrent_groups=1` fixture was empty |
| RED reproduction | `test_s9_concurrent_group_reservations_respect_single_group_limit` failed: both distinct groups were accepted; expected one acceptance and one `S9_VALIDATION_CONCURRENT_GROUP_LIMIT_EXCEEDED` |
| Source fix | Added a process-local `RLock` around reservation check-and-set, risk audit append, and reservation release/clear operations |
| Regression | Same test passes; exactly one group reserved, the other rejected |
| Code commit | `e9aa133def6e442ed547b2fbbb56c717c1990009` |

The lock is explicitly process-local. It does not provide cross-process serialization, durable reservation recovery, leases/fencing, provider ACK, or exactly-once order effects. The synthetic group limit is not an operational account limit.

## Validation

- Focused S9 + related lifecycle/recovery/contract tests and `tests/validation_only`: **248 passed / 0 failed**.
- Ruff `I001,F821,F841`: PASS; `compileall`: PASS; `git diff --check`: PASS.
- Full repository pytest was not run here; it belongs to Stage 3-3's explicit gate and must not be inferred from the 248-test focused run.
- No preserved source files or Root worktree data were modified. Root HEAD remains `d21f6ab3450b58f03627feee05455cef1afd1cf6`; 204 pre-existing dirty/untracked entries preserved.

## Remaining OPEN / not eligible in this stage

- S9 cross-process writer serialization, durable reservation ownership/restore, retry timer persistence, lease/fencing, and external provider ACK/reconciliation.
- S9 terminal close against actual broker terminal ACK and restart-after-close reconciliation.
- Stage 1-C account daily loss, per-strategy capital/priority, concurrent position limit remain null/fail-closed. Synthetic margin/capital fixtures are not operational settings.
- Official KIS/KRX identity, multiplier, tick, tradability, expiry/calendar, quote timestamp, official close/open, fee/tax/slippage/margin remain unverified until their designated approval gate.
- No.1885 is Track7 reservation restore; S7 is outside current candidate scope. It is not evidence of S9 durable reservation.

## Git and safety

- Code/test commit `e9aa133def6e442ed547b2fbbb56c717c1990009` contains exactly the S9 validation adapter and its regression test; non-force pushed to `origin/Project200`, remote HEAD verified equal.
- This report and A10 baseline/README/AGENTS/matrix updates are a separate docs-only commit.
- No Live, REAL_VTS, real account, order/provider API, collector restart, new data collection, `.env`, token cache, scheduler, or operating-setting change.

## Next gate

Stage 3-3 remains pending. Its three consecutive distinct-area rounds with zero new medium/high defects must be counted after D-032's fix; Stage 3-2 itself found one new Medium defect and cannot be counted as a clean round. Then require full pytest and `tests/validation_only` with skip=0 and classify remaining OPEN items. T4 is not closed; `NOT_READY_FOR_LIVE` remains.

Notion record: https://app.notion.com/p/42a5f4f6eaa18198be88c33714933eb5
