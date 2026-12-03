# A10 Stage 4-2 ? reproducibility verification (2026-12-03)

## Verdict

**STAGE4_2_COMPLETE / FULL_PYTEST_REPRODUCIBLE_PASS(scope=clean Git worktree + temporary SHA-pinned test-data hydration) / NOT_READY_FOR_LIVE**

Two consecutive full-suite runs on the isolated current S6 ? S9 candidate worktree produced identical counts: **1,928 passed / 0 failed / 0 skipped**.

| Run | Command | Passed | Failed | Skipped | Duration | stdout SHA-256 |
|---|---|---:|---:|---:|---:|---|
| 1 | `py -m pytest -q -rs` | 1,928 | 0 | 0 | 150.60s | `9CBC6C39454CD7DCD6C9BDEF6B26CC25E39924974B47E48CA5F00F411D4EC722` |
| 2 | `py -m pytest -q -rs` | 1,928 | 0 | 0 | 150.48s | `3915AA9D72556D50588BB798A4DA7B8B925945DE5DBF43797B9AADE04D4FD7F7` |

Both full runs started from a clean Git worktree. Temporary data hydration was in ignored paths and removed after both runs.

## Missing-data recovery ? not a source-code defect

Initial preflight before data hydration: 1,849 passed / 51 failed / 28 skipped. Failures and skips were caused by missing pinned validation inputs in the isolated checkout. This preflight is not counted as a Stage 4-2 run.

- Compared current `tests/data_registry.json` with preserved `Q25_A10_D024_FULLRUN_20261202_03` (commit `b6ed75833648acf210c1e81f50d154fdc3ce1d38`, clean worktree).
- Registry SHA-256: `5d3ea7b6fa4201495d5a2357b93209087c2e77a0e58eb72309cfe673876a5709`.
- All 99 registry entries matched source SHA; 97 missing files were copied temporarily (215,795,740 bytes); 2 already-present matching files were retained.
- Re-ran the 51 previously failing tests: **51 passed / 0 failed / 0 skipped** (51.62s).
- Full pytest then passed twice, each 1,928 / 0 / 0.
- After tests, all 97 temporary copies were SHA-verified and removed. Preserved source files were reverified unchanged. Two preexisting matching files and 17 preexisting non-registry data files were left untouched.
- Restore manifest: `reports/synth/A10_S6_S9_STAGE4_2_DATA_RESTORE_20261203.json`, SHA-256 `2167a9a4ba836508e32c670dce5aa649b0405e55412435c3639802afdfec479f`.

## Evidence

- Reproducibility report: `reports/synth/A10_S6_S9_STAGE4_2_REPRODUCIBILITY_20261203.json`
- Report SHA-256: `758f0edf406c65c454091d3c0f9a7fc32823cd90364431261502556c664b76b4`
- Restore report: `reports/synth/A10_S6_S9_STAGE4_2_DATA_RESTORE_20261203.json`
- Full run logs:
  - `reports/synth/A10_S6_S9_STAGE4_2_FULL_RUN1_20261203.stdout.log`
  - `reports/synth/A10_S6_S9_STAGE4_2_FULL_RUN2_20261203.stdout.log`
- The initial preflight and 51-test recovery logs are retained as diagnostic evidence; the preflight is explicitly excluded from the two qualifying full runs.

## Scope and boundaries

- No production source-code change, no new source defect reproduced, and no defect-ledger entry added.
- Root checkout unchanged: HEAD `d21f6ab3450b58f03627feee05455cef1afd1cf6`; dirty/untracked count 205 preserved.
- Current Project200 HEAD during tests: `2b14c39896743b8ab1567d246bb985aac55808c2`.
- No Live/REAL_VTS/real account/order API/collector restart/new data collection/.env/token/scheduler/operating-setting changes.
- This is repository/test reproducibility evidence only; it does not certify contract identity, tradability, profitability, or Live readiness.

## Next stage

Stage 4-3: adversarial independent review of SSOT, current diff, test evidence, strategy acceptance matrix, and defect ledger. A truly separate reviewer/agent is still required before Stage 4-3 can be declared fully complete.

