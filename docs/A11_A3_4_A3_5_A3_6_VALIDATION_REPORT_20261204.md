# A11 A-3-4 to A-3-6 Validation Report — 2026-12-04


## A11 Phase A update — A-3-4 / A-3-5 / A-3-6 (2026-12-04)

- A-3-4: Added a validation-only S6→S9 sequential allocator/runtime adapter and wired it into the actual AutomatedVirtualTradingLoop/StrategyHub/Risk/OMS path. It owns the common cross-process admission lease and checksummed SQLite allocator state. S6 is first; S9 is held by default and can only be enabled as a synthetic test scenario, not by user approval.
- Handoff requires complete synthetic flatness evidence: zero account positions/open lots/pending orders/unresolved multi-leg work/reservations/retries, complete snapshot and reconciled orders. S9 can complete only after `OVERNIGHT_INSURANCE_CLOSED` and zero durable debt. Evidence read failure trips X2 and fails closed.
- Null account policy E2E: one S6 natural signal reached the Runtime/Risk/OMS bridge; dynamic risk returned `VALIDATION_ONLY_POLICY_UNSET`, computed quantity 0, RiskGate DENY, routed orders 0, and S9 did not run.
- A-3-5: Reused and regression-tested S9 partial one-leg overnight retention, durable restart recovery, retry/cancel/late-fill reconciliation and next-day close paths. This is synthetic Virtual evidence only; broker-side ACK/late-fill/terminal-close/provider reconciliation remains unverified.
- A-3-6: Generated a 20-order synthetic S6 lineage audit (10 groups; 20 execution, fee and position projections). Pending orders 0, lineage mismatches 0, secret-field scan PASS, live/broker data false, orders submitted false.
- Focused S6/S9/allocator/restart/X2/lineage regressions: 145 passed; post-S9-flatness helper focused regressions: 33 passed. Final full pytest: **2014 passed / 0 failed / 1 skipped** (188.80s). The sole skip is the external real-KIS evidence test; synthetic data was not used to impersonate real evidence. `compileall`, Ruff selected rules and `git diff --check`: PASS.
- `tests/data_registry.json`: 99/99 SHA-256 entries matched. No.1534 registry: 99/99 entries SHA-matched across this worktree and preserved Q25_A8_R10 / Q25_A10_D024 / Root / D:/E: sources; 18 are source-only in this worktree. Ten required inputs were copied temporarily after exact SHA verification for the final full regression, then removed. Preserved sources were unchanged.
- A-4-1: Created a new clean detached baseline checkout at `Q25_A11_OPERATING_BASELINE_20261204`, initially matching `origin/Project200` HEAD `6915ddf40f2a50bb7d284f40d83213e7696b5806`. It will be advanced to the final pushed HEAD. Root remains at `d21f6ab3450b58f03627feee05455cef1afd1cf6` with its dirty/untracked files preserved.
- A-4-3: Updated `A10_DAILY_OPERATIONS_CHECKLIST.md` and `A10_ROLLBACK_RECOVERY_PROCEDURE.md` with A11 sequential-lock, flatness, X2 and no-auto-close boundaries. A-4-2 D:/E: additive backup remains pending.
- M-001: common cross-process lease is now wired into the S6→S9 validation-only runtime path. This does not certify generic production runtime/provider operation.
- Account capital/risk values remain null/fail-closed; S9 spec remains unapproved; `NOT_READY_FOR_LIVE`.

## A11 A-2-1 / A-2-2 official product-spec comparison (2026-12-05)

- KRX public product specifications confirm standard KOSPI200 monthly/weekly option multiplier KRW 250,000 and Mini KOSPI200 option multiplier KRW 50,000. Standard/weekly tick: 0.01 point below 10 premium, 0.05 at/above 10; mini tick: 0.01 below 3, 0.02 from 3 to below 10, 0.05 at/above 10.
- S9 shadow replay's KRW 100,000 multiplier is confined to its explicit `SYNTHETIC` validation-only contract profile. It is not an official standard or mini multiplier and is not production eligible. S6/standard identity gates continue to require KRW 250,000. No production multiplier code was changed.
- KRX regular session: 08:45–15:45 (last trading day 15:20); night session 18:00–06:00. Monthly expiry is the second Thursday (holiday-adjusted); weekly Monday/Thursday expiry rules and T+1 night-session trade-date/holiday-open rules are recorded in `docs/A11_A2_2_KRX_PUBLIC_SPEC_COMPARISON_20261205.md`.
- KIS public examples identify option quote/execution and fill-notice field names, but actual Option Master identity, response scales, IV units, account tradability, fees, margin, slippage, and open/close authority remain API/account evidence items. No API call or account access was made.
- A-2-1: `VALIDATION_ONLY_PASS(multiplier_scope)`; A-2-2: `PARTIAL_PUBLIC_SPEC_REVIEWED`; A-2-3: `NO_CONFIRMED_PRODUCTION_DEFECT`; A-2-4: 2,014 passed / 0 failed / 1 skipped (external real-KIS evidence only). `NOT_READY_FOR_LIVE` remains.
- Evidence: `reports/synth/A11_A2_2_KRX_PUBLIC_SPEC_COMPARISON_20261205.json`.
- A-3-4/A-3-5/A-3-6 validation-only code commit 4dc8f7336590743ae930ee39e34bdcdb911756ef was non-force pushed to origin/Project200; remote HEAD was verified at the same SHA.

- Historical multiplier reconciliation: KRX used KRW 100,000 as the old standard option multiplier before 2012; it phased to KRW 500,000 from 2012-03-09 and fully applied 500,000 by 2012-06-15. On 2017-03-27 KRX reduced standard KOSPI200 options 500,000 → 250,000 and Mini options 100,000 → 50,000. The current KRX rule is 250,000 / 50,000. The KIS English page still showing 100,000 is stale; the S9 100,000 fixture remains synthetic-only. Direct fixture origin is unproven.
