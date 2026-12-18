# A23 staged full pytest — D: only (2026-12-18)

## Execution contract

- Branch: `Project200`; clean checkout base HEAD: `cd6b761f7a59e3fac98298c33e154c6ab779bded`.
- All pytest temporary directories, basetemp, result files, logs, JUnit, caches and evidence were written under `D:\A23`. The original C: workspace and its caches were not modified. C: was used only as a read-only source for preserved fixtures and as the installed Python runtime location.
- Runner: `scripts/run_staged_clean_full_pytest.py`; 252 test-file stages, serial execution, 300-second per-stage timeout, short `D:\A23\Temp\pNNN-*` basetemp paths to avoid Windows MAX_PATH failures.
- Completed stages: 252/252. Timed-out stages: 0. Node-id count mismatch: False.
- Working-tree overlay: 109 files; SHA-256 `e723b8cdd0c1bf3d160c668ddbe5adeb74ce9f0cf6a3f91b077b901ac757df75`. Code overlay: 57 files; SHA-256 `7d5617136491f3bf7fe265d4242061d6acbed3dc05fa4e5c580ce8ec3c4fe00f`.
- Preserved fixtures: 103/103 copied; absent 0; SHA mismatch 0. External sibling fixtures: 7/7 copied and hash-verified.

## Result

**2229 passed / 13 failed / 5 skipped / 2247 total**; pytest exit code 1.

- JUnit SHA-256: `308595666f99bc39e9ef85139a682056209564cee46e9949e0c63c4fdf84d87e`
- result.json SHA-256: `e4586def85e61d798e55faacd39617959e3364c5186a48e18e97bfbcee22c0dc`
- Skip audit SHA-256: `98dc15ef5f0d3a775fe3ff0abba3ae6fae66c139275728c15a16728c0649436f`
- Evidence bundle: `reports/evidence/A23/staged_full_pytest_final_20261218.zip` (contains all 766 raw stage/log/JUnit/result files and SHA256SUMS); unpacked working copy remains at `D:\A23\repo\reports\evidence\A23\staged_full_pytest_final_20261218/`.

## Remaining failing groups

- `tests/application/composition/test_fresh31_bridge_vssf_u19_cross_validation.py` — 2 failed, 0 errors.
- `tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py` — 3 failed, 0 errors.
- `tests/application/composition/test_r4_positive_multileg_runtime_lifecycle.py` — 3 failed, 0 errors.
- `tests/application/composition/test_strategy_spec_alignment_close_lots.py` — 2 failed, 0 errors.
- `tests/config/test_user_parameters.py` — 1 failed, 0 errors.
- `tests/core/test_a21_s6_parameter_sensitivity.py` — 1 failed, 0 errors.
- `tests/validation_only/test_s4_pending_close_quantity_and_flat_confirmation.py` — 1 failed, 0 errors.


The 13 failures remain substantive regression blockers: FRESH31 Bridge partial-fill/cancel-race (2); shared Runtime/margin admission (3); R4 Multi-Leg lifecycle (3); S5 close-plan remaining-lot handling (2); USER_PARAMETERS initial-sync manifest/register consistency (1); S6 insurance quantity sensitivity (1); S4 pending-close reconciliation (1). The short-basetemp rerun removed the earlier Windows path-length-related false failures in U19 and S2 source-provider tests; those tests now pass. Five tests remain skipped because the original read-only KIS source fixture/inventory is not mounted; no replacement or synthetic data was substituted.

## Safety and verdict

- No KIS/KRX API, authentication, token, `.env`, REAL_VTS, live account, live order, scheduler, or new data collection was used.
- `max_order_qty=1` remains a maximum per individual order, not a total-position cap. Do not raise the limit or truncate logical close quantities to force tests green.
- Account capital and loss/day/week amounts remain null/fail-closed. Synthetic/virtual results are plumbing validation only; independent review has not been performed.
- Verdict remains `A23_BLOCKED_SINGLE_LOT_REGRESSION_FAILURES` / `SYNTHETIC` / `NOT_READY_FOR_LIVE`.
## Post-run test-runner hardening

The separate non-staged clean runner was hardened after the full-suite run: clone/temp/output/evidence paths are forced to D:, non-D paths are rejected, and only D: is checked against the 5GiB threshold. `py_compile` passed and `tests/scripts/test_a23_disk_preflight.py` passed 2/2. This follow-up is tooling-only and is not included in the 109-file overlay SHA recorded for the full-suite run.
