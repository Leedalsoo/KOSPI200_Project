# A23 Full Pytest — D: clean-checkout result (2026-12-16)

- Base HEAD: `5704c38c57489347ae0bf17821a5f7715bf4cd46` (`Project200`).
- Execution: `scripts/run_clean_full_pytest.py --repo D:\A23\repo`; fresh local clone; SHA-verified working-tree overlay (104 files, including all six A23 test modules); preserved fixture copies SHA-verified.
- Storage: D: sole write/temp/cache/evidence volume; D: free space above 5 GiB. C: free-space gate disabled. No C: files moved or deleted.
- Collected: 2,248 JUnit test cases (node-id collection output reports 2,249 lines including summary).
- Result: **2,213 passed / 30 failed / 5 skipped**; pytest exit code 1; duration 561.04s.
- A23 tests: 23 collected, 23 passed, 0 failed.
- Skips: 5 existing KIS source-fixture skips; see `skip_audit.md`.

## Failure classification

| Category | Count | Interpretation |
|---|---:|---|
| Existing synthetic/runtime scenarios affected by the selected global order/margin limits | 24 | Legacy scenarios expect quantities or admission behavior above the new global cap; execution correctly stops before routing in several cases. Strategy-level adjustment and explicit impact decisions are still required. |
| Parameter register AST source mapping | 1 | `vol_spike_threshold_multiplier` source/default extraction does not match the register location. |
| Parameter initial-sync dry-run | 1 | Two register/source mismatches remain for the newly selected global values. |
| T4 schema classification aggregate | 1 | Schema says 83 blocked, but current hardcoded classification count is 81 after two runtime-applied items; status accounting needs reconciliation. |
| Control Tower UI contracts | 3 | Two A22 decision-count assertions are stale; one renderer assertion expects the old one-argument call signature. |

The 24 cap-related failures are not waived: they demonstrate that the selected limits materially change existing strategy/runtime behavior. No order was submitted and no live/KIS/KRX endpoint was called. These failures prevent A23 completion and push.

## Evidence files

- `junit.xml` — full JUnit report.
- `pytest.stdout.txt` / `pytest.stderr.txt` — exact pytest output.
- `pytest_nodeids.txt` — collected node IDs.
- `working_tree_overlay.json` — SHA-verified source overlay manifest.
- `result.json` — run metadata and counts.
- `failure_inventory.tsv` — all 30 failing test IDs and categories.
- `SHA256SUMS.txt` — hashes of this evidence set.

## Verdict

`A23_BLOCKED_FULL_PYTEST_FAILURES`. No commit or push. Preserve the selected global caps; do not weaken them to make old tests pass. Reconcile strategy sizing/admission and update only affected tests after explicit behavior review. Live readiness remains `NOT_READY_FOR_LIVE`.
