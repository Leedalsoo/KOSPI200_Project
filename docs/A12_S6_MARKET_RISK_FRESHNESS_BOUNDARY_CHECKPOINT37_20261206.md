# A12 S6 Market-Risk and Freshness Boundaries — Checkpoint 37 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=S6 market-risk multipliers and account/quote freshness boundaries)` / `NOT_READY_FOR_LIVE`.

## Coverage added

- Extended the synthetic provenance-bound S6 fixture to vary account age, quote age, volatility, spread, available depth, and days to expiry.
- Each isolated adverse market factor halves the market-risk multiplier: volatility at 2x baseline, spread at 2x configured maximum, depth at 1/2 required depth, and expiry at 1/2 minimum days. Each case yields multiplier `0.5`, adjusted risk budget KRW 250,000, and zero contracts because synthetic per-contract stress loss is KRW 500,000.
- Exact freshness limits are inclusive: account age 10 seconds and quote age 5 seconds allow sizing. Account age 11 seconds and quote age 6 seconds return `VALIDATION_ONLY_INPUT_INCOMPLETE` with the corresponding stale reason and zero contracts.
- No production source defect was reproduced; no production source file was changed.

## Validation

- Focused dynamic-risk / persisted-risk / sequential-runtime / X2 regression: **81 passed / 0 failed / 0 skipped** (4.92s).
- Authoritative single-process full pytest: **2,090 passed / 0 failed / 0 skipped** (211.05s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on the changed test file: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT37_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commits and baseline

- Test commit: `7ce7085ce23ab423506b2f23a986a4a3bc2a469d` (test-only).
- `docs/CURRENT_BASELINE_V2.md` SHA-256: `4B82152A703308D5E45DB23333D1D611154F0C469530E4C69C5BC9CAA3D354D2`.

## Scope and limitations

- All values and data provenance are synthetic. These tests validate the policy math and freshness gates, not actual market microstructure, live quote fields, KIS contract identity, account equity, fees, margin, slippage, or profitability.
- S6 remains validation-only; S9 remains unapproved/disabled. Actual account admission remains fail-closed at 0 pairs because authoritative account equity and account limits are not verified. Phase B was not entered. Overall `NOT_READY_FOR_LIVE`.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational environment setting was accessed or changed.

## Changed files

- `tests/application/composition/test_a11_dynamic_risk_gate.py`
- `AGENTS.md`
- `README.md`
- `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
