# A12 Checkpoint 27 — S6 account-equity high-water mark persistence (2026-12-06 KST)

Status: `VALIDATION_ONLY_PASS(scope=S6 persisted peak-equity progression and subsequent drawdown stop)` / `NOT_READY_FOR_LIVE`.

## RED reproduction

- The A12 validation-only Dynamic Risk Gate loaded the persisted `peak_equity_krw` and calculated drawdown from it, but did not advance the persisted high-water mark when the supplied account equity exceeded it.
- Reproduction: persisted peak = 100,000,000 KRW; observed equity = 120,000,000 KRW. The adapter left the stored peak at 100,000,000 KRW. A later 108,000,000 KRW equity therefore could not be measured as a 10% drawdown from the true 120,000,000 KRW high.
- Test-first RED: `test_a12_adapter_persists_new_peak_equity_before_future_drawdown_check` failed because the persisted peak remained 100,000,000 KRW.

## Source fix

- The adapter now persists `max(previous_peak_equity, current_equity)` before evaluating drawdown.
- The high-water mark remains monotonic and is durable across adapter/store reloads.
- A subsequent 10% decline from the new high-water mark persists the drawdown stop latch and returns zero contracts with order submission disabled.
- Scope is limited to the A12 S6 validation-only risk adapter. S9 remains held; no runtime eligibility or live order permission was enabled.

## Verification

- New RED regression after fix + related A11/A12 risk, S6 sequential runtime, admission-lock, X2 and auto-stop suites: **154 passed / 0 failed / 0 skipped**.
- Authoritative single-process full `py -m pytest -q -rs`: **2,059 passed / 0 failed / 0 skipped** in **201.75s**. Output: `reports/synth/A12_CHECKPOINT27_FULL_PYTEST_20261206.out`.
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source/test files: PASS.
- `git diff --check`: PASS.

## Git and Notion

- Code/test commit: `44392e10787d65fb539df439e22cb01d0fd92cf8` (`fix: persist S6 account equity high-water mark`).
- Non-force push to `origin/Project200` and `origin/work/q25-a12-strategy-validation-20261205` completed; post-push remote HEADs both verified at the same SHA.
- Updated `AGENTS.md`, `README.md`, `docs/CURRENT_BASELINE_V2.md`, and this report in a separate documentation commit.

## Remaining limits

- Account capital and actual account risk values remain unresolved; real account admission remains null/fail-closed (0 pairs).
- S6 risk policy numbers remain synthetic validation-only assumptions; no actual account equity, broker balance, margin or fees were read.
- Actual KIS/KRX Option Master, account/provider ACK/reconciliation, fees, margin, slippage, IV units and market-data semantics remain unverified.
- No Live/REAL_VTS, real account, credential, order API, collector restart, scheduler/operations setting, or new data collection was accessed or changed.
- Phase B remains unapproved and was not started. Overall `NOT_READY_FOR_LIVE`.