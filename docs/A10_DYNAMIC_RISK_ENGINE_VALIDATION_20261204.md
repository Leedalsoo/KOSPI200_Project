# A10 Dynamic Risk Engine — Validation-only Report (2026-12-04)

## Verdict

`VALIDATION_ONLY_PASS_NOT_READY_FOR_LIVE`

This is a supplemental synthetic validation exercise for the S6 → S9 candidate sequence. It does not reopen or repeat the completed Stage 6-1~6-10 validation report, and it is not approval for actual Stage 6, Live, REAL_VTS, real-account or provider/order API use.

## Scope and guardrails

- S6 runs before S9; one active strategy and one contract per order.
- Maximum contracts per order is hard-limited to one.
- Runtime integration is false; no production order call site was added.
- Approved account daily-loss limit, base risk fraction and strategy allocation weights remain unset/null. Synthetic test parameters are fixtures, not user-approved settings.
- Stage 1-C remains null/fail-closed; overall state remains `NOT_READY_FOR_LIVE`.

## Dynamic calculation

1. Base daily budget: `min(approved daily-loss cap, account equity × approved base-risk fraction)`.
2. Remaining account budget subtracts realized daily loss and existing open risk.
3. Strategy budget applies its allocation weight and subtracts allocated realized loss and strategy-specific open risk.
4. Market multiplier reduces risk for elevated volatility, widened spread, thin depth and proximity to expiry.
5. Account multiplier reduces risk as drawdown approaches the configured synthetic stress threshold.
6. Contract quantity is bounded by stress-loss capacity, premium cash, margin utilization, displayed depth and the one-contract cap.
7. Missing approved risk policy returns `VALIDATION_ONLY_POLICY_UNSET`; missing/stale data without an acceptable synthetic fallback returns `VALIDATION_ONLY_INPUT_INCOMPLETE`.

## Defects reproduced and fixed (test-first)

- `DYN-RISK-001`: a well-formed but unrelated SHA-256 digest was accepted. A failing regression reproduced this. The engine now hashes the canonical snapshot type and contents and compares the declared digest.
- `DYN-RISK-002`: stale synthetic fallback account/market data could pass. Two failing regressions reproduced this. Fallbacks now have to satisfy the same age thresholds as primary inputs; otherwise the result is input-incomplete.

## Synthetic-data acceptance rules

- Distinguish `PRESERVED_SOURCE`, `DERIVED_VALIDATION` and `SYNTHETIC_SUPPLEMENT` provenance.
- Only `SYNTHETIC_SUPPLEMENT` may replace missing/stale inputs for validation-only calculations.
- Validate actual snapshot content SHA-256, not just digest syntax.
- Validate fallback freshness using the same configured limits as primary account/market inputs.
- Preserve original WS/REST source files; do not relabel synthetic values as official KIS/KRX or real-account evidence.
- Record when a fallback was used. Such results never authorize runtime orders.

## Verification

- Dedicated dynamic-risk tests: 25 passed after the two defects were fixed.
- Targeted S7/S8 runtime, trading-calendar and synthetic-asset regression: 35 passed.
- Full repository regression: 1,955 passed / 0 failed / 0 skipped (145.88 seconds).
- `ruff check` on changed Python files, `compileall` on changed Python files, and `git diff --check`: PASS.
- 85 temporary test-fixture files were copied from preserved worktrees only after SHA-256 matching, then removed after the full regression; original source files were not modified.
- Detailed scenario outputs and source hashes are recorded in `reports/synth/A10_DYNAMIC_RISK_ENGINE_VALIDATION_20261204.json`.

## Open gates

- User-approved absolute daily-loss cap, risk fraction and strategy allocation.
- Official KIS/KRX contract identity, multiplier, tick, expiry, tradability, official quotes/executions, fees and margin.
- Actual account/API and account-specific cash/margin/fee/slippage data.
- Independent pre-live review and separate explicit written approval for actual Stage 6.

**Conclusion:** the synthetic dynamic-risk model passes its bounded validation. This is not a profitability, tradability, account-risk approval or Live certification.
