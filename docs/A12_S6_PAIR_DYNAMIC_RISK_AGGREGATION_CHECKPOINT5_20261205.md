# A12 S6 Pair-Level Dynamic-Risk Aggregation Checkpoint 5 ? 2026-12-05

## Verdict

`VALIDATION_ONLY_PASS(scope=S6 sequential Runtime pair-level dynamic stress-budget enforcement)`; overall readiness remains `NOT_READY_FOR_LIVE`.

## Reconciled baseline

- Notion No.2005: A11 closeout remains NOT_READY_FOR_LIVE; independent human/external review is outstanding.
- Notion No.2004: S6-first sequential Runtime, restart recovery and lineage are validation-only evidence.
- Notion No.2002: account capital/risk remain null/fail-closed; S9 v0.3 remains DRAFT / NOT APPROVED FOR RUNTIME.
- A12 checkpoint 3: null-risk S6 sequential E2E denies entry with zero contracts and zero routed orders.
- A12 checkpoint 4: dynamic-risk engine and RiskGate individual-leg tests 48 passed.

## Test-first defect reproduction

A synthetic two-leg S6 pair used an account risk budget of KRW 500,000 and per-leg stress loss of KRW 300,000. Each leg individually received `VALIDATION_ONLY_ALLOW` with one contract, but the prior Runtime evaluated the legs independently and proceeded to virtual submission even though combined stress loss was KRW 600,000, above the KRW 500,000 group budget. The first reproduction left one virtual PUT intent NEW and the CALL leg FILLED in the validation-only outbox; it was not a real broker/account order.

## Source correction

Updated `application/composition/virtual_multi_leg_execution.py`:
- Capture each leg's dynamic-risk result during group preflight.
- Normalize estimated stress loss to the actual approved quantity rather than the adapter's maximum capacity.
- Sum the pair's stress loss and compare it with the most conservative adjusted budget across the legs.
- Reject the entire group before router access if any BUY leg lacks a dynamic result, a result is invalid, the group budget is invalid, or combined stress loss exceeds budget.
- Over-budget rejection reason: `DYNAMIC_RISK_GROUP_STRESS_LOSS_EXCEEDS_BUDGET`.

Added a StrategyHub/Runtime regression proving both legs are rejected before routing when 300,000 + 300,000 exceeds 500,000. The existing null-policy case remains fail-closed. Test outbox/state stores use pytest temporary paths to avoid cross-test contamination.

## Validation results

- Focused dynamic-risk, S6/S9 scenario/stress, pair aggregation E2E, Track6 outbox/cancel/close, and multi-leg identity regression: **71 passed / 0 failed / 0 skipped**.
- Fresh31 Bridge/VSSF/U19 regression: **2 passed** after restoring three Runtime-v2 files from the preserved `Q25_A8_S7_GROUP_BRIDGE_20261127` checkout. All three temporary copies matched `tests/data_registry.json` SHA-256 pins and were removed after the run. Audit: `reports/synth/A12_RUNTIME_V2_TEMP_RESTORE_MANIFEST_20261205.csv`.
- Additional Fresh06 Bridge, pending multi-leg phase separation and multi-leg identity checks: 10 passed; the two Fresh31 cases initially failed only because Runtime-v2 inputs were absent, then passed after the SHA-verified temporary restore.
- `py -m compileall -q application core environments tests`: PASS.
- Targeted Ruff F63/F7/F82 on changed source/test: PASS.
- `git diff --check`: PASS.
- No Live/account/provider/order API, credentials, collector restart, new collection, `.env`, token, scheduler or operating settings touched.

## Persistent validation-only test artifact

The first reproduction used the shared worktree outbox path and left `reports/synth/q25_s6_runtime_outbox/A12-S6-PAIR-RISK-SYNTHETIC_PAIR_OVER_BUDGET.jsonl` (git-ignored) plus a one-byte `.lock` file. It records two synthetic submit intents, a CALL terminal fill, and an unresolved PUT `NEW` report. The default S6 outbox recovery gate correctly trips X2 on this unresolved intent. This artifact and both existing lock files are preserved unchanged; no fabricated terminal result or cleanup was performed. New regressions now isolate outbox/state under pytest temporary paths.

## Git and scope

- Code/test commit: `93fa95482a55ea629a01788179503f45f1aa3206` (`fix: enforce aggregate dynamic risk for option pairs`), pushed and remote HEAD verified on `work/q25-a12-strategy-validation-20261205`.
- Documentation checkpoint follows as a separate commit.
- `origin/Project200` remains `c11e27b895cb4968b40bf5e5189d8abcffe5f65c`. Full-repository zero-skip acceptance was not run, so Project200 push is withheld under the A11 gate.
- A path-targeting mismatch from checkpoint 4 created a duplicate untracked report under the original Root checkout; that Root copy remains untouched and uncommitted.

## Remaining boundaries

Account capital/risk are still null/fail-closed and approved new-entry capacity remains 0 pairs. S6 remains first candidate; S9 remains unapproved and disabled. Pair aggregation is validation-only; official Option Master, broker/account/provider fields, fees, margin, slippage, tradability and independent human/external review remain unresolved. Overall: `NOT_READY_FOR_LIVE`.
