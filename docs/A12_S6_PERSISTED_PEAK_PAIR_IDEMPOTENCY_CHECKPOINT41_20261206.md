# A12 S6 Persisted-Peak Pair Idempotency — Checkpoint 41 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=S6 repeated pair-leg evaluation remains idempotent after persisting a new equity high-water mark)` / `NOT_READY_FOR_LIVE`.

## Defect reproduction and source fix

- RED reproduced in `ValidationOnlyDynamicRiskGateAdapter`: initial persisted peak KRW 100m matched the synthetic account snapshot; account equity was KRW 110m. The first pair-leg evaluation correctly persisted the new KRW 110m high-water mark. The second leg reused the same snapshot (still reporting peak KRW 100m) and was incorrectly denied with `VALIDATION_ONLY_RISK_STATE_MISMATCH`.
- Source fix: daily and weekly realized-loss counters must still exactly match persisted state. A lower account-snapshot peak is accepted only when the persisted peak is at or below that same snapshot's current equity (`0 < supplied_peak < persisted_peak <= equity`). In that case current equity is already at/above the persisted high-water mark, so the stale lower peak cannot understate drawdown. A newer supplied peak, invalid peak, or persisted peak above current equity remains fail-closed.
- Repeated adapter evaluation now allows both legs and preserves persisted peak KRW 110m. The sequential StrategyHub / multi-leg bridge E2E also verifies the pair routes both legs at the synthetic exact-budget boundary after the first leg updates the high-water mark.
- A negative regression confirms a stale lower snapshot peak cannot hide a real drawdown when persisted peak exceeds current equity.

## Validation

- Dynamic-risk / sequential-runtime / persisted-risk regression: **97 passed / 0 failed / 0 skipped** (3.75s).
- Persisted-state sequential StrategyHub / multi-leg bridge E2E: **7 passed / 0 failed / 0 skipped** (17.10s).
- Combined focused regression: **104 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,099 passed / 0 failed / 0 skipped** (220.61s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source/test files: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT41_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commit and scope

- Code/test commit: `f26c24afb8d4937e9cd01f32728d040c41a71bf0`.
- Documentation is committed separately; `AGENTS.md`, `README.md`, and `docs/CURRENT_BASELINE_V2.md` carry this checkpoint.
- Evidence is synthetic validation-only test-driver integration, not actual strategy/provider/broker execution, account reconciliation, profitability, or live readiness.
- S6 remains validation-only; S9 remains unapproved/disabled; actual account admission remains null/fail-closed at 0 pairs. Phase B was not entered. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational setting was accessed or changed.

Overall: `NOT_READY_FOR_LIVE`.