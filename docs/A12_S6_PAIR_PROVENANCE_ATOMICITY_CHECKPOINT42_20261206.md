# A12 S6 Pair Provenance Atomicity — Checkpoint 42 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=a single S6 leg's synthetic provenance failure rejects the entire PUT/CALL pair before routing)` / `NOT_READY_FOR_LIVE`.

## Coverage added

- Added `synthetic_pair_one_leg_provenance_corrupt` to the S6→S9 sequential StrategyHub / multi-leg bridge test-driver E2E matrix.
- The PUT leg receives a market snapshot whose provenance content hash is intentionally invalid; CALL receives the valid synthetic snapshot.
- The PUT-side dynamic-risk adapter fails closed with `DYNAMIC_RISK_ADAPTER_FAILED:ValueError`. The multi-leg bridge marks both leg reports `REJECTED`, routes 0 orders, and returns no execution IDs.
- This proves the pair is atomic under one-leg provenance failure: the valid partner leg is not routed alone. S9 remains held.
- No production source file was changed; no production defect was reproduced.

## Validation

- Dynamic-risk / sequential-runtime / persisted-risk regression: **97 passed / 0 failed / 0 skipped** (3.75s).
- Persisted-state + one-leg provenance E2E: **8 passed / 0 failed / 0 skipped** (19.33s).
- Combined focused regression: **105 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,100 passed / 0 failed / 0 skipped** (222.51s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source/test files: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT42_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commit and scope

- Test commit: `03a5e77b4f6f1472b96fa12e5bc1c4dbdf80bb25` (test-only).
- Documentation is committed separately; `AGENTS.md`, `README.md`, and `docs/CURRENT_BASELINE_V2.md` carry this checkpoint.
- Evidence is synthetic validation-only test-driver integration, not actual strategy/provider/broker execution, account reconciliation, profitability, or live readiness.
- S6 remains validation-only; S9 remains unapproved/disabled; actual account admission remains null/fail-closed at 0 pairs. Phase B was not entered. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational setting was accessed or changed.

Overall: `NOT_READY_FOR_LIVE`.