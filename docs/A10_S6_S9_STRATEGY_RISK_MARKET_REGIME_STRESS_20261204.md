# A10 S6 -> S9 strategy-specific market-regime risk stress - 2026-12-04

## Verdict

`VALIDATION_ONLY_MARKET_REGIME_STRESS_MATRIX_PASS`

This step extends No.2001's strategy-specific pair risk calibration with a twelve-case market/account sensitivity matrix. It uses the existing dynamic-risk engine without Runtime integration or order submission.

## Controlling decisions and boundaries

- No.1998 confirms Stage 0-5 and Stage 6-1 through 6-10 Validation-only evidence is complete and should be reused, not repeated. This does not approve actual Stage 6 or live trading.
- No.2001 supplies strategy-calibrated pair risk inputs: S6 KRW 607,266 stress/funding reserve; S9 KRW 1,040,500. These replace No.2000's generic smoke values for strategy-specific sizing.
- Candidate order remains S6 then S9, sequentially, one PUT + one CALL pair, one contract per leg.
- The capacity envelope below is a separate synthetic sensitivity, not a user-approved account risk policy. It is deliberately large enough to expose how market/account multipliers change capacity. No.2001's inherited-policy zero-capacity finding remains unchanged.

## Synthetic capacity envelope

- Equity / peak equity: KRW 10,000,000.
- Daily loss cap: KRW 4,000,000; base risk fraction: 50%; strategy allocation: 50%; resulting strategy budget: KRW 2,000,000.
- Available cash: KRW 2,000,000; available margin proxy: KRW 3,000,000; max margin utilization: 75%.
- Baseline market: volatility 20; spread ratio 0.10; depth 4 contracts; DTE 8 days.
- All values are synthetic. The margin input is the No.2001 full-premium-plus-fee funding proxy, not broker margin. The policy values are neither a recommendation nor an approved account limit.

## Twelve-case results

| Scenario | S6 pairs | S9 pairs | Key result |
|---|---:|---:|---|
| Baseline | 1 | 1 | Both fit this synthetic capacity envelope |
| Volatility x2 | 1 | 0 | Market multiplier 0.5 |
| Spread x2 | 1 | 0 | Market multiplier 0.5 |
| Depth 1/2 | 1 | 0 | Market multiplier 0.5; depth also caps quantity |
| DTE 2/4 | 1 | 0 | Market multiplier 0.5 |
| Account drawdown 10% | 1 | 0 | Account multiplier 0.5 |
| Combined market shock | 0 | 0 | Volatility x2, spread x2, half depth and half DTE compound to 0.0625 |
| Account drawdown 20% | 0 | 0 | Account multiplier reaches 0 |
| Cash one KRW below premium | 0 | 0 | `PREMIUM_CAPACITY` |
| Funding proxy one KRW below | 0 | 0 | `MARGIN_CAPACITY` |
| Zero orderbook depth | 0 | 0 | `LIQUIDITY_CAPACITY` and `MARKET_RISK_LIMIT` |
| Quote age 6s vs 5s limit | 0 | 0 | `VALIDATION_ONLY_INPUT_INCOMPLETE / MARKET_QUOTE_STALE` |

The single-factor 0.5 shocks leave S6's KRW 607,266 reserve within the adjusted KRW 1,000,000 risk budget. S9's KRW 1,040,500 reserve exceeds it, so S9 capacity falls to zero. Combined market shock leaves only KRW 125,000 adjusted risk budget. The stale quote is not silently treated as current and no fallback is invented.

## Test-first and quality checks

- Initial six tests were created before the runner and produced the expected RED import failure.
- First runner execution exposed a validation-harness input typing issue: market Decimal fields were passed as strings. The runner now normalizes volatility/spread inputs to `Decimal`; this was not a production engine defect.
- Final focused regression: **103 passed / 0 failed** across the new 12-case matrix, No.2001 strategy calibration, dynamic-risk engine, S6 fee/risk/reserve/execution, S6 risk gate/close bridge, and S9 fee/reject/multiplier/durable-state tests.
- Ruff, compileall, all 13 source SHA-256 checks, evidence JSON/sidecar SHA-256 and `git diff --check`: PASS.
- No production dynamic-risk engine, strategy Runtime, runtime adapter, or order path was modified.

## Evidence and artifacts

- Runner: `verification/run_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py`
- Tests: `tests/environments/high_speed/test_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py`
- Evidence: `reports/synth/A10_S6_S9_STRATEGY_RISK_MARKET_REGIME_STRESS_20261204.json`
- SHA-256 sidecar: `reports/synth/A10_S6_S9_STRATEGY_RISK_MARKET_REGIME_STRESS_20261204.json.sha256`
- Evidence SHA-256: `e0013044eb4d87303cef9ba30d2f93cdbfc8c3abaf0a59528987803e3fd575d4`.
- The evidence manifest binds 13 source files, including the prior strategy profiles, fee/reconciliation inputs, scenario data, prior calibration runner/test and this runner/test.

## Open items and safety

- Stage 1-C approved account risk values remain null/fail-closed. The permissive synthetic envelope does not fill or infer those values.
- S9 spec v0.3 remains `DRAFT / USER REVIEW REQUIRED / NOT APPROVED FOR RUNTIME`.
- Official KIS/KRX identity, multiplier, tick, tradability, expiry/calendar, official quotes/execution, account fee/tax/slippage/margin, provider ACK/reconciliation and independent reviewer sign-off remain unresolved.
- No Live, REAL_VTS, real account, KIS API, order/provider API, new collection, collector restart, `.env`, token cache, scheduler or operating-setting change was performed.
- Final readiness remains `NOT_READY_FOR_LIVE`.
