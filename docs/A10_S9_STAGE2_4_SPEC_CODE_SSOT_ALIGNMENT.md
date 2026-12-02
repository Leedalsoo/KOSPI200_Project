# A10 Stage 2-4 ? S9 specification / code / SSOT reconciliation

Date: 2026-12-02 KST  
Scope: S9 candidate only; validation-only. S6 evidence remains as No.1940. S5 is not a candidate, so Stage 2-3 is N/A.

## Result

**`SPEC_CODE_SSOT_ALIGNMENT_COMPLETE` for current S9 P0 validation-only scope.** The accepted authority is Notion No.1661, reaffirmed by A10 1-D and Stage 2-1/2-2. The current specification is `strategy_9_event_overnight_insurance_spec_v0.3.md`. v0.2 remains historical draft only; S1-linked OTM PUT v0.5/v0.6 are marked SUPERSEDED/OBSOLETE.

## Reconciliation matrix

| Requirement | No.1661 authority | Current code / evidence | Result |
|---|---|---|---|
| Strategy independence | Independent overnight insurance; no S1/event/IV linkage | `Track9EventOvernightInsurance` | MATCH |
| Entry | Exactly 15:00 KST | `ENTRY_EVALUATION_TIME`; KST normalization added in D-031 | MATCH after fix |
| Contract | Nearest tradable STANDARD expiry; same ATM strike PUT/CALL; multiplier parity | `select_nearest_expiry_atm_pair()` | MATCH for supplied inputs; official KIS identity remains OPEN |
| Entry side / size | BUY/BUY; initial validation 1 each | `build_execution_plan()`; pair quantity default 1 | MATCH |
| Timeout/retry | 5m timeout ? cancel confirmation ? wait 5m ? residual-only BUY retry | Virtual multi-leg lifecycle; No.1451; No.1903 | MATCH in validation-only path |
| Partial fill | Hold actual leg overnight; retry opposite leg during regular session; next-session exit applies to held lot | Strategy recovery + validation-only adapter; No.1663 | MATCH in synthetic validation scope |
| Exit reference | Previous official close vs next official open | `evaluate_track9_opening_move()` | MATCH for supplied fields; official source provenance remains Stage 6 OPEN |
| Threshold | abs(move) >= 1.00% close insurance; below 1.00% stop-loss | `OPENING_MOVE_THRESHOLD=0.01` | MATCH |
| Trailing | No trailing rule in current P0 | Current exit path has no trailing decision; legacy constructor field does not override P0 | MATCH; legacy config compatibility only |
| Fill identity / quantity | No duplicate or overfill | No.1903, 1907?1910, 1936?1938 | Existing evidence reused; no duplicate execution |
| Fee-inclusive PnL | Execution fees reflected | No.1979 | MATCH for synthetic fee fixture |

## Test-first code defect D-031

The current P0 is explicitly 15:00 **KST**, but the strategy previously compared `payload.as_of`'s raw wall-clock fields after stripping its timezone. That made 06:00 UTC (15:00 KST) miss the entry and 15:00 UTC (00:00 KST next day) incorrectly pass it. The same raw-date comparison could misclassify the KST trading date for next-session exits.

- RED reproduction: 2 new tests failed before source modification.
- Fix: normalize timezone-aware `as_of` values to `ZoneInfo("Asia/Seoul")`; reject naive timestamps; use normalized KST date for contract expiry eligibility, entry date and next-session exit date, and normalized KST time for daily re-entry.
- Regression tests: UTC 06:00 maps to 15:00 KST and permits the expected entry; UTC 15:00 does not; UTC date crossing into the next KST session triggers the held-lot exit path.
- Defect ledger: **D-031 / S9 KST timestamp normalization / severity Medium**.
- Code commit: `98e7e305f1ed1322b6943ae7f97420b34422b612` (`fix: normalize S9 policy timestamps to KST`).

## Validation

- S9 focused policy/core/adapter/Runtime regression: **81 passed**.
- `tests/validation_only`: **179 passed**.
- `compileall`: PASS.
- Ruff `I001,F821,F841` on changed source/tests: PASS.
- `git diff --check`: PASS.
- Existing retry/cancel/late-fill/cumulative-fill/position-lot evidence from No.1451, No.1663, No.1903?1912 and No.1936?1938 was reused; no duplicate rerun of those isolated scenarios.

## Remaining OPEN ? not Stage 2-4 mismatches

- No.1534 source lacks official option execution data for the relevant entry date; source time semantics, official KIS identity/multiplier/tick/tradability, official calendar and official close/open authority remain unproven.
- Account fee/tax/margin and Stage 1-C account risk values remain null/fail-closed.
- No.1885 durable reservation source/restore/ownership/lease/fencing/outbox/broker ACK, restart-restored retry timer and provider-authoritative reconciliation remain OPEN/UNAPPROVED.
- No.1979 fee amount is synthetic KRW 125/fill; no profitability or actual broker PnL claim.

## Git / preservation

- Code/test commit `98e7e305f1ed1322b6943ae7f97420b34422b612` was non-force pushed; live `origin/Project200` HEAD verified at this SHA before docs-only update.
- Root HEAD remains `d21f6ab3450b58f03627feee05455cef1afd1cf6`; 204 dirty/untracked entries preserved. No Root fast-forward/reset/clean/stash.
- No Live, REAL_VTS, real account, order/provider API, collector restart, new collection, `.env`, token cache, scheduler or operating-setting change.

## Next

A10 Stage 2-5: S6/S9 multi-strategy simultaneous scenarios (capital contention, duplicate orders, position isolation, exit conflict). Existing No.1932/1933 evidence must be reused first; allocator/fair allocation/pending reservation changes require Stage 1-C values and remain fail-closed while null.
