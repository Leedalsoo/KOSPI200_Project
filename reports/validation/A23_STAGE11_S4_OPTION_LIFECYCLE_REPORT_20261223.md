# A23 Stage 11 — S4 Synthetic Shared-Runtime Option Lifecycle

Date: 2026-12-23
Branch: Project200
Scope: validation-only synthetic shared Runtime; no Production or Live enablement.

## User decision

The user's explicit approval supersedes the earlier S4 NON_EXECUTION / no-option-route and isolated-only shared-Runtime boundary only for the narrowly defined Stage 11 synthetic validation path. Historical A14 and Stage 9/10 records remain historical evidence and do not govern the current S4 scope.

## Approved synthetic lifecycle

- Entry: BUY 1 ATM CALL and BUY 1 ATM PUT.
- Both option legs must resolve from the authoritative synthetic Option Master and match exact expiry, strike, and contract multiplier. No short/naked option leg.
- Natural entry signal: mean IV of the exact synthetic CALL/PUT pair divided by deterministic synthetic base-vol reference 0.30 must be <= 0.85; entry cutoff 15:00:00 KST.
- Pair Greeks: aggregate CALL+PUT delta and gamma only for exact matching contract identity and scenario/group; quote age <= 5s; pair timestamp skew <= 1s. Missing, stale, or mismatched pair data fails closed.
- MINI-futures delta hedge/deadband remains in the same Standard Runtime and S4 execution group.
- Existing MINI hedge trailing-stop behavior is retained; it does not replace the scheduled all-owned-lot terminal exit.
- At 15:10:00 KST, close all S4-owned option lots and remaining MINI hedge lots in the same group. No overnight position.
- Maximum order quantity remains one per order.

## Unchanged fail-closed boundaries

- Partial-fill compensation remains unapproved. An incomplete CALL/PUT pair requires reconciliation; no blind retry.
- S4 attempt_id remains unset; no retry identity/issuer policy change.
- Fill-event ownership, ACK/replay and callback ownership contracts remain unresolved and unchanged.
- No account capital/loss limit is inferred; account risk remains null/fail-closed.
- Production Runtime, REAL_VTS, Live, real accounts, KIS/API calls and real broker order submission remain disabled.
- Overall project status remains SYNTHETIC / NOT_READY_FOR_LIVE.

## Implementation

- Added a hash-bound Stage 11 approval document and factory/strategy gates for the exact validation-only policy.
- Added synthetic CALL/PUT pair quote/IV/Greeks sourcing with freshness and pair-skew checks.
- Connected option entry and terminal all-owned-lot close to the shared Standard Runtime, preserving the existing MINI hedge path.
- Updated S4 runtime position projection, strategy spec, validation registry, Current Baseline, README and AGENTS.md.
- Reconciled historical A14/No.2015/2016 isolated-only statements in AGENTS.md as historical and explicitly superseded for this narrow Stage 11 synthetic scope.

## Focused verification

After the regression fixes:
- Parameter register consistency + Stage 8 S4 natural runtime + Stage 11 lifecycle suites: 26 passed.
- git diff --check: PASS.

A prior clean-checkout full run completed 2,385 passed / 2 failed / 1 skipped. Both failures were traced to (1) stale S4 parameter-register AST line references and (2) the validation-only option branch suppressing the existing MINI hedge trailing-stop behavior. Both were corrected and the affected focused tests passed.

## Full regression

Status: PASS — final clean-checkout rerun after both corrections
Compact evidence: reports/evidence/A23/stage11_20261223/full_regression_verified_final_20261223/
Runner: scripts/run_staged_clean_full_pytest.py; D: drive only; serial stages; maximum 10 node IDs/stage; 180-second timeout.
Final result: 2387 passed / 0 failed-or-error / 1 skipped / 2388 total; 385 serial stages; 0 stage timeouts; 10 node IDs maximum per stage; node IDs collected/partitioned 2388/2388; exit code 0.
Fixtures: 103/103 copied; absent 0; SHA mismatch 0.
Only skip: tests/verification/test_a23_synthetic_data_generator.py:158 — Windows directory symlinks are unavailable in this environment.
- result.json SHA-256: 27652faf10c3a6ff5f294f095f459e2b6488c4a51665235a15f5d22d0e107be4
- aggregate junit.xml SHA-256: 1ace943c8605b0877727a7c510475cfbdc5749bc4cf9904c2bd415251e3e398f
- skip_audit.md SHA-256: 379446b81979706086b5eca896c1d8ab06c427e45293ed432c63dfb22df763bd
- stage_results.json SHA-256: e491e3f89ebfbc2e4b4401d0048c06f52a0dc3fa917fc02fcaf07c3c206f1d3c
- working-tree overlay: 95 files; SHA-256 dc06079bf79d213f45d5c53d0bfe8189f68218e6c65c0ed735b134b7c71edb1c
- code overlay: 66 files; SHA-256 c8a3ae5e330556f430ceafc82ed4c406e8728a7439ad2316e1d7ff90b6370d53

## Safety verdict

SYNTHETIC_VALIDATION_ONLY / NOT_READY_FOR_LIVE. This stage validates strategy/runtime plumbing and synthetic lifecycle behavior only; it is not profitability evidence, independent review, account-capital approval, Production readiness or Live authorization.

Additional static checks: Ruff F401/F821/F841 PASS; compileall PASS; git diff --check PASS.

Post-run reconciliation: validation registry, generated Current Status, and Stage 11 baseline metadata were synchronized after the full regression; registry + parameter-register verification: 13 passed; renderer executed successfully; Ruff F401/F821/F841 PASS; compileall PASS; git diff --check PASS.

Git: branch Project200; pushed commit e14ced8530cd3b7f445a2630a16825017aa34941.
