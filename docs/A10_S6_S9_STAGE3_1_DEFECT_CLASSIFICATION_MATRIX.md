# A10 Stage 3-1 — S6/S9 T4 X3 defect-classification matrix (2026-12-03 KST)

## Verdict

`STAGE3_1_COMPLETE / VALIDATION_ONLY_SCOPE / MATRIX_UNMAPPED_CELLS=0 / T4_NOT_CLOSED`

This is a read-only evidence classification for the current Stage 1-D candidate set S6 → S9. Existing evidence is reused; no duplicate test run and no source-code change were required. A cell marked PARTIAL or OPEN is classified, not passed. Zero unmapped cells does not mean every production/provider boundary is verified.

## Candidate scope and controlling decisions

- Candidate order: S6, then S9; initial unit: one strategy / one contract. S3/S4 and S1/S2/S5/S7/S8 remain outside this candidate set (not permanent exclusions).
- S6 evidence: No.1941 matrix, No.1940 natural-signal E2E, No.1944/1947/1949/1951/1956/1957 and related defect records.
- S9 authority: No.1661 and current spec `docs/strategy_specifications/strategy_9_event_overnight_insurance_spec_v0.3.md`; natural-signal evidence No.1978/1979; spec/KST alignment No.1980; lifecycle and callback evidence No.1902–1912, No.1936–1938.
- Shared runtime: No.1932/1933 and bounded S6/S9 scenarios No.1981; composite disposition No.1982.
- Stage 1-C account risk values remain null/fail-closed. Synthetic capital/margin caps are fixtures, not operational limits. No.1885 durable reservation restore/ownership/lease/fencing/outbox/broker ACK remains OPEN/UNAPPROVED.

## Defect classification matrix

| Defect class | S6 evidence / disposition | S9 evidence / disposition | Residual limitation / classification |
|---|---|---|---|
| Stale / missing / mismatched identity | No.1941: stale/wrong ID and source quote rejection; contract source and quote freshness checks. `VALIDATION_ONLY_PASS` | `test_track9_independent_policy.py`: nearest eligible STANDARD expiry, same-strike pair, tie rejection, unverified tradeability/multiplier rejection; `test_track9_validation_only_contract_adapter.py`: duplicate symbol rejection; quote validity checks. `VALIDATION_ONLY_PASS` | Official KIS/KRX contract identity, expiry calendar, multiplier, tick, tradability and provider timestamp semantics remain OPEN / Stage 6 |
| Partial fill | No.1941 lifecycle/callback evidence; No.1940 E2E. `VALIDATION_ONLY_PASS` | `test_entry_partial_put_and_rejected_call_stays_reconciliation_required`, `test_entry_one_leg_filled_other_rejected_is_held_as_partial_overnight_insurance`, partial-lot restore/close tests; No.1663, No.1902–1903. `VALIDATION_ONLY_PASS` | Actual broker partial-fill schema and provider-authoritative reconciliation remain OPEN |
| Cancel race | No.1941 cancel/fill race and bridge cancel reconciliation. `VALIDATION_ONLY_PASS` | `test_s9_cancel_race_filled_order_is_reconciled_without_retry`, cancel-confirm failure and five-minute timeout/cancel-confirm/wait/retry E2E; No.1903. `VALIDATION_ONLY_PASS` | Actual broker cancel/replace race and authoritative cancel ACK remain OPEN |
| Late fill | No.1941 delayed-fill bridge reconciliation. `VALIDATION_ONLY_PASS` | `test_s9_late_fill_from_prior_attempt_cannot_overfill_after_retry_fill`, same-cancelled-attempt incremental fill; No.1903 and No.1910–1912. `VALIDATION_ONLY_PASS` | Cross-process late-fill recovery and broker receipt/ACK remain OPEN; no provider guarantee inferred |
| Duplicate fill / redelivery | No.1915/1917 and No.1947 callback replay evidence. `VALIDATION_ONLY_PASS` | Duplicate execution idempotency/conflict tests, callback fingerprint ordering/attempt/terminal-state tests, mixed broker cumulative + canonical fill dedupe; No.1906–1912 and No.1936–1938. `VALIDATION_ONLY_PASS` | Local/in-process dedupe does not establish provider-side or cross-process exactly-once |
| Restart / restore | No.1941 and No.1956/1957 validate S6 persisted lifecycle/outbox recovery. `VALIDATION_ONLY_PASS` | Fresh strategy restores supplied open virtual lots; one-leg partial overnight restore tests; No.1663. `PARTIAL` | S9 retry schedule is process-local; no durable timer or approved authoritative reservation source. No.1885 remains OPEN/UNAPPROVED |
| Persistence failure | S6 No.1947/1951 hash-chained receipt/outbox and failure gates. `VALIDATION_ONLY_PASS` | Factory callback failure retry, terminal callback failure retaining reservation, reservation-release failure retry tests in `test_s9_partial_reject_runtime_e2e.py`. `PARTIAL` | S9 retry/reservation state is not a durable restart-restored source; durable ownership/fencing/outbox/ACK not proven |
| DB error | No DB backend in the S6 validation path. `N/A` | No DB backend in the S9 validation path; local validation adapter/Runtime evidence only. `N/A` | Do not invent a DB backend. Reclassify only if a DB persistence adapter enters candidate scope |
| Concurrent writer | No.1949 S6 cross-process writer lock, stale snapshot rejection and callback redelivery. `VALIDATION_ONLY_PASS` | D-032: S9 process-local reservation check-and-set is serialized by `RLock`; focused concurrency regression passes. `VALIDATION_ONLY_PASS(in-process only)` | S9 cross-process writer/lease/fencing and durable reservation remain `OPEN`; process-local lock is not cross-process or durable. No.1885 is Track7, not S9 evidence |
| Risk rejection | No.1941 budget-cap pass/reject and fail-closed gates. `VALIDATION_ONLY_PASS` | Missing S9 policy threshold and invalid/non-synthetic/production adapter inputs fail closed; No.1978–1980. `PARTIAL` | Synthetic risk profile only; Stage 1-C account loss/allocation/concurrent-hold values remain null/fail-closed |
| Margin competition | No.1932 common account competition; No.1981 bounded S6/S9 shared-runtime resource scenarios. `PARTIAL` | No.1932 reused; No.1981 both limited-capital orderings passed with synthetic 85% cap. `PARTIAL` | No operational allocator/fair allocation/pending reservation; Stage 1-C null/fail-closed. No fixture value promoted to account policy |
| Terminal close failure | No.1941 force-close/cancel/flat confirmation; No.1947/1951 local callback/outbox gates. `VALIDATION_ONLY_PASS` | Unresolved one-leg close remains exit-pending; duplicate terminal close callback idempotency; terminal callback failure and reservation-release retry tests. `PARTIAL` | Actual broker terminal-close failure, provider ACK, restart-after-close reconciliation remain OPEN / Stage 6 provider-contract |

## Stage 3-1 disposition

- All 12 defect classes are mapped for both candidates to `VALIDATION_ONLY_PASS`, `PARTIAL`, `OPEN`, or `N/A`; unmapped cells: **0**.
- The S9 matrix is not an operational acceptance. `S9_ACCEPTANCE_PARTIAL`; combined S6/S9 execution remains `PARTIAL / NOT_CERTIFIED`; overall `NOT_READY_FOR_LIVE`.
- Existing No.1932/1933/1941 and No.1902–1912/1936–1938 evidence is referenced, not rerun. No new defect was reproduced; no defect-ledger entry is warranted.
- T4 is **not closed** by Stage 3-1. Stage 3-2 must target only eligible, genuinely unverified validation-only cells; OPEN provider/account requirements remain explicitly classified and must not be simulated into an approval.

## Safety boundary

No Live, REAL_VTS, real account, order/provider API, collector restart, new data collection, `.env`, token cache, scheduler, or operating-setting change. Root worktree and preserved Raw/Canonical/manifest/synthetic data were not modified. Stage 6 remains a separate approval gate.

## Evidence references

- Notion No.1941 (S6 prior matrix), No.1932/1933 (shared margin / Group ID), No.1661/1663 (S9 policy/runtime), No.1902–1912 and No.1936–1938 (S9 lifecycle/fill lineage), No.1978–1980 (S9 Stage 2), No.1981/1982 (S6/S9 composite).
- Current S9 specification: `docs/strategy_specifications/strategy_9_event_overnight_insurance_spec_v0.3.md`.
- Current composite verdict: `docs/A10_S6_S9_STAGE2_6_COMPOSITE_VERDICT.md`.
## Stage 3-3 termination review (2026-12-03)

- All 12 defect classes remain mapped for both candidates; unmapped cells: 0.
- Three distinct post-D-032 rounds (identity/quote, lifecycle, recovery/persistence/concurrent writer) passed with zero new Medium/High defects. S6 prior three-area evidence is reused from No.1942.
- Full repository pytest: 1,919 passed / 0 skipped / 0 failed. `tests/validation_only`: 179 passed / 0 skipped / 0 failed.
- OPEN items are classified in `docs/A10_S6_S9_STAGE3_3_T4_TERMINATION_REPORT.md`. S9 cross-process/durable reservation and Stage 1-C risk values remain pre-live required; official KIS/provider boundaries remain Stage 6; No.1885 is Track7/S7 out of current candidate scope.
- Stage 3-3 is complete, but T4 closure remains pending Stage 3-4. `NOT_READY_FOR_LIVE` remains.

## A11 superseding status (2026-12-05)

M-001 is closed for the A11 validation-only S6→S9 runtime entry path: the common cross-process admission lease is acquired before runtime construction and held for the run; a second process is rejected. This does not certify generic production runtime, broker/provider ownership, ACK, or standalone adapter use. S9 remains disabled by default and unapproved for runtime.
## A11 A-2-3 additional finding D-036 (2026-12-05)

- D-036 Medium — legacy KIS index-option identity resolver assigned the STANDARD 250,000 multiplier to Mini master type codes D/E.
- Reproduction: synthetic KIS master rows for standard 5/6 and Mini D/E; RED showed Mini CALL returned 250,000 instead of 50,000.
- Fix: resolver now maps D/E to MINI, uses kis_option_contract_multiplier(instrument_family), and retains product_series metadata. Standard rows remain 250,000; Mini rows return 50,000.
- Focused KIS/OptionMaster/Track6 regression: 53 passed / 0 failed / 0 skipped. compileall, targeted Ruff F63/F7/F82, diff-check PASS.
- Code commit a28ad5835c20474a72431f27e36d1206f0551de9; work branch only. No Project200 push because full-suite validation remains blocked.
- This legacy resolver is used by the VTS weekday collector; its current target planner selects standard monthly rows only. No collector restart, master download, or new collection was performed.
