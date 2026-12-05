# A12 S6 Dynamic-Risk Boundary Validation — Checkpoint 36 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=S6 dynamic-risk ratio boundaries and integer budget rounding)` / `NOT_READY_FOR_LIVE`.

## Coverage added

- Added a synthetic, provenance-bound S6 risk-input fixture using the adopted A12 validation-only policy.
- Exact 0.5% per-trade boundary: KRW 100,000,000 synthetic equity produces KRW 500,000 risk budget; a KRW 500,000 stress-loss contract is allowed as exactly one contract.
- Daily loss boundary: KRW 1,500,000 realized daily loss leaves exactly KRW 500,000 of the 2% daily limit and allows one contract; KRW 1,500,001 leaves KRW 499,999 and denies entry.
- Weekly loss boundary: KRW 4,500,000 realized weekly loss leaves exactly KRW 500,000 of the 5% weekly limit and allows one contract; KRW 4,500,001 denies entry.
- Maximum drawdown boundary: exactly 10% from the persisted equity peak produces zero account risk multiplier and zero new contracts.
- No production source defect was reproduced; no production source file was changed.

## Validation

- Focused dynamic-risk / persisted-risk / sequential-runtime / X2 regression: **74 passed / 0 failed / 0 skipped** (4.32s).
- Authoritative single-process full pytest: **2,083 passed / 0 failed / 0 skipped** (206.00s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on the changed test file: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT36_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commits and baseline

- Test commit: `da531ca8d66cff6d9aaecc16954486b93c7abdc9` (test-only).
- `docs/CURRENT_BASELINE_V2.md` SHA-256: `1EBB18555E27F17A19DA6FE3103D51C1422589037436C10F83DA9A0D3E77C986`.

## Scope and limitations

- All inputs are synthetic and provenance-bound for validation only. The tests do not establish actual account equity, KIS contract identity, account fees, margin, slippage, or profitability.
- S6 remains validation-only; S9 remains unapproved/disabled. Actual account admission remains fail-closed at 0 pairs because authoritative account equity and account limits are not verified. Phase B was not entered. Overall `NOT_READY_FOR_LIVE`.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational environment setting was accessed or changed.

## Changed files

- `tests/application/composition/test_a11_dynamic_risk_gate.py`
- `AGENTS.md`
- `README.md`
- `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
