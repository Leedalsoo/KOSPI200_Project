# A12 Checkpoint 26 ? Risk-state period rollover and corruption fail-closed (2026-12-06 KST)

Status: `VALIDATION_ONLY_PASS(scope=period chronology, daily/weekly counter rollover, persisted checksum enforcement)` / `NOT_READY_FOR_LIVE`.

## Findings and RED reproduction

- RED reproduced: syntactically shaped but impossible dates (e.g. 2026-02-30) passed validation, and a persisted risk state could be moved backward to an earlier day/week while resetting daily/weekly loss counters.
- RED reproduced: `save()` read the previous payload without checking its stored SHA-256, allowing a new state write to overwrite a corrupted row. The adapter also propagated checksum errors instead of returning a structured zero-contract denial.

## Fixes

- Validate real calendar dates and ISO week numbers; the declared ISO week must match the date.
- Persisted day is monotonic. Same-day daily loss cannot decrease; same-week weekly loss cannot decrease. A daily counter may reset only on a forward day transition; weekly loss may reset only on a forward ISO-week transition.
- Peak equity remains monotonic and the drawdown stop latch remains append-only across day/week boundaries.
- `save()` verifies the previous row's SHA-256 inside the `BEGIN IMMEDIATE` transaction before comparing or replacing it. Corrupt state cannot be overwritten.
- The A12 validation-only adapter catches risk-state integrity errors and returns `VALIDATION_ONLY_RISK_STATE_CORRUPT` with zero contracts and order submission disabled.

## Verification

- RED: 2 expected failures for invalid calendar/period regression; 2 expected failures for corrupt-row overwrite and adapter exception path.
- Focused dynamic-risk store / A12 adapter / A10 S6-S9 regression: **61 passed / 0 failed / 0 skipped**.
- Single guarded full pytest process: **2,049 passed / 0 failed / 0 skipped in 200.37s**, exit code 0. Result: `reports/synth/A12_CHECKPOINT26_FULL_PYTEST_20261206.out`.
- `compileall`, scoped Ruff F63/F7/F82, and `git diff --check`: PASS.

## Scope and remaining limits

- Synthetic validation-only. S6 remains the sole configured candidate; S9 remains unapproved/disabled.
- No real account, Live/REAL_VTS, provider/order API, credentials, `.env`, collector, new data collection, scheduler, or operations setting was accessed or changed.
- Actual account equity, authoritative KIS/KRX contract and market fields, fees, margin, slippage, provider ACK/reconciliation, and independent external review remain unverified. Overall `NOT_READY_FOR_LIVE`.
- Existing untracked diagnostics/runtime lock files and the original Root dirty checkout were preserved.
