# A10 Stage 2-2 — S9 natural-signal fee/PnL validation (2026-12-02)

## Result

**PSB_PASS(validation-only; bounded S9 natural-signal path) / S9_ACCEPTANCE_PARTIAL**

S6 Stage 2-2 remains reused from No.1940. S9 Stage 2-2 closes the fee-inclusive PnL and FAST/DETAILED reporting gap using the existing No.1663 natural-signal scenario. The full candidate strategy set (S6 + S9) now has validation-only natural-signal evidence. This does not establish official KIS identity, execution capability, profitability, or Live readiness.

## Test-first defect and fix

- Defect: `HighSpeedVirtualRuntimeReplayRunner` calculated `net_pnl` as `realized_pnl + unrealized_pnl`, omitting execution-fee debits from the VSSF account balance. A positive-fee S9 natural-signal replay therefore reported gross PnL as net PnL.
- RED reproduction: synthetic fee KRW 125 per execution fill; four fills created KRW 500 FeeLedger total. Before the fix, report `net_pnl=-620000.0` while fee-inclusive expected net PnL was `-620500.0`.
- Fix: compute account equity change as `(account.balance - initial_capital) + realized_pnl + unrealized_pnl`. Apply the same calculation to per-event trace payload, final replay report and S9 runtime snapshot.
- Regression: FAST and DETAILED replay both report gross `-620000.0`, fee total `500.0`, net `-620500.0`; 4 fee rows retain unique execution lineage. Both finish with zero open lots and empty account positions. DETAILED `replay_finished` trace net PnL matches the final report.

## Natural-signal execution evidence

| Metric | FAST | DETAILED |
|---|---:|---:|
| Events | 4 | 4 |
| Natural signals | 2 | 2 |
| Routed / filled / rejected | 4 / 4 / 0 | 4 / 4 / 0 |
| Gross PnL (synthetic KRW) | -620,000 | -620,000 |
| Synthetic fee rows | 4 | 4 |
| Assumed fee per fill | 125 | 125 |
| Fee total | 500 | 500 |
| Fee-inclusive net PnL | -620,500 | -620,500 |
| Final open lots / positions | 0 / 0 | 0 / 0 |

Fee assumption is a fixed synthetic plumbing input, not an official KIS fee schedule or account operating value. Existing No.1663 / No.1903–1912 / No.1936–1938 evidence continues to cover normal/stop-loss/one-leg partial hold/restart/retry/late-fill/callback/pending-query boundaries; those tests were not duplicated here.

## Preserved-source audit before synthetic fallback

No.1534 and the original Root raw files were checked read-only for 2026-11-06 and 2026-11-09:

- 2026-11-06: 223,609 frames (`H0IOASP0` 200,302; `H0UPCNT0` 23,307; no `H0IOCNT0`). 86/86 raw quote symbols mapped to the date's KIS Master; only 12 valid quote rows at 15:00. Underlying observation at 15:00 was 789.74; the nearest 790 strike had no same-strike PUT+CALL quote pair. The only complete sampled pair was 800 strike.
- 2026-11-09: 217,590 frames (`H0IOASP0` 194,119; `H0UPCNT0` 23,471; no `H0IOCNT0`). 46/46 raw quote symbols mapped to that date's KIS Master; a 790 PUT+CALL pair was present at 15:00, but this is not the 2026-11-06 entry date.
- H0IOASP0 source HHMMSS is explicitly unverified; VTS-labelled capture does not establish Live feed capability. Neither raw date contains option execution frames. The parsed Master identity has no contract multiplier, and the expiry cache did not contain the sampled 2026-11-06 800 pair.
- Therefore the original raw data is useful audit/identity corroboration but insufficient as a complete S9 entry/exit execution dataset. The manifest-bound DERIVED_SCENARIO synthetic input was retained for the E2E; raw originals were not modified.

Detailed machine-readable source audit: `reports/synth/A10_S9_STAGE2_2_PRESERVED_SOURCE_AUDIT_20261202.json`.

## Evidence and tests

- Fee/PnL report: `reports/synth/A10_S9_STAGE2_2_FEE_RECONCILIATION_20261202.json`
- Report SHA-256: `13414D776469CE50FEA0B9D34BDC439F071D1188E01D14CAAAFBCBBF27A15577`
- DETAILED trace SHA-256: `f18443aa6cb747fa56a9835b5085d13bdaaa1438eed402656a30898d24bd0df7`
- S9 focused/regression tests: 74 passed
- `tests/validation_only`: 179 passed
- Shared StrategyHub regression: 15 passed after SHA-verified restoration of the No.1534/R10-preserved dataset and its source anchor. 63 output files matched the preserved manifest; temporary copies were removed after testing.
- Ruff, compileall and `git diff --check`: PASS
- Full repository pytest was not run in this Stage 2-2 slice; Stage 4-2 remains the full clean-worktree / skip=0 gate.

## Remaining boundaries

- Official KIS contract identity/multiplier/tick/tradability/quote timestamp/calendar/official close-open remain unverified.
- Account-specific fees, margin and Stage 1-C account risk values remain OPEN/null/fail-closed.
- No.1885 durable reservation restore/ownership/lease/fencing/outbox/broker ACK remains OPEN/UNAPPROVED.
- External broker terminal-close/ACK and cross-process provider exactly-once are not certified by VSSF synthetic execution.
- S9 spec v0.2 remains historical DRAFT/NOT APPROVED; Stage 2-4 owns reconciliation to No.1661.

No Live, REAL_VTS, real account, order/provider API, collector restart, new collection, `.env`, token cache, scheduler or operating-setting changes were made.

## Git integration

- Code/artifact commit: db3006fb83521ec81599203c665c156e2511fb9a (non-force pushed to origin/Project200; remote HEAD verified before the docs-only commit).
- Root HEAD d21f6ab3450b58f03627feee05455cef1afd1cf6, 204 dirty/untracked entries preserved; no Root fast-forward.
