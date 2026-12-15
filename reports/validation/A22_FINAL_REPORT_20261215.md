# A22 Final Report ? 2026-12-15

## Final validation

- Branch: `Project200`
- Clean-checkout source HEAD: `987f9e3fd20af0827ce66b7e5c91bea2c2c7e205`
- Full pytest: **2,220 passed / 0 failed / 5 skipped** (604.63s; exit 0)
- Fixture verification: **103/103 copied**, absent 0, SHA mismatch 0.
- JUnit: 2,225 collected; 0 failures; 0 errors; 5 skips.
- All five skips retain explicit reasons: one read-only KIS source fixture and four original KIS source inventory dependencies are not mounted.
- The S15B quote-supplement test now isolates generated outputs under per-test `tmp_path`; the quote/orderbook source manifests and datasets are not overwritten by tests. The prior 5 failures were all downstream SHA mismatches after the quote generator rewrote the checked-in quote manifest.

## P1 ? record cleanup

- S6 regression 48?59: `UNVERIFIED`; the original before/after node-id lists and exact command were not preserved. The available source-level comparison is attached in `A22_P1_S6_REGRESSION_NODEID_DIFF_20261213.md`.
- No.2028 is superseded by the A21 final summary; the old interim sentence and duplicate summaries are not authoritative.
- Decision card #22 is restored without changing its decision.
- GLOBAL-02 preserves three distinct sources: code/S8 0.85, global risk-config/code default 0.50, and A17 delegated documentation policy 0.30. No values were merged.

## P2 ? parameter connectivity

| Strategy | CONNECTED | FILE_ONLY | BLOCKED |
|---|---:|---:|---:|
| S6 | 3 | 2 | 0 |
| S1 | 0 | 0 | 0 |
| S2 | 1 | 2 | 0 |
| S3 | 2 | 23 | 0 |
| S5 | 7 | 4 | 0 |
| S7 | 7 | 0 | 0 |
| S8 | 4 | 0 | 0 |
| S9 | 0 | 0 | 0 |

- A22 P2 promotions: **23 CONNECTED / 58 FILE_ONLY** across the 81-item B audit; no `BLOCKED_*` items. FILE_ONLY items retain item-specific reasons. The 29 out-of-sequence items (S4: 9; shared execution: 20) remain explicitly `OUTSIDE_A22_TARGET_SCOPE`.
- S6 CONNECTED includes two pre-existing A21 values plus canonical `insurance_qty`; uppercase legacy alias and candidate-only suppression time remain FILE_ONLY.
- S7's separate manifest `TRAILING_DRAWDOWN=0.20` path is sensitivity-tested; the code fallback `0.10` remains distinct and `OPEN_MISMATCH`.
- New A22 direction-of-change sensitivity tests: **23**. Operating parameter values changed: **0**.
- Registry overall: USER_PARAMETERS 220 total; CONNECTED 25 / FILE_ONLY 195 / LOCAL_ONLY 0.

## P3 ? user decisions

- `docs/USER_DECISION_RESPONSES.md` is ready.
- 25 unique cards: 1 applied (S9 15:00), 21 awaiting user response, 3 unresolved mismatches (OM-02/03/04).
- No additional cards were applied; account capital and risk amounts remain null/fail-closed.

## P4 ? Control Tower

- CONNECTED/FILE_ONLY state and sensitivity-test paths are read-only.
- Decision-card status is read-only; no safety-switch UI, real API connection, or automatic capital input was added.
- UI/read-model/parameter-register focused tests: **19 passed**.
- Node syntax checks, `compileall`, and `git diff --check`: PASS.

## Safety and readiness

- `SYNTHETIC / NOT_READY_FOR_LIVE` retained.
- No KIS/KRX API, authentication/token/`.env`, new data collection, REAL_VTS, real account, order, scheduler, operational capital/risk input, source-data modification, safety-switch UI, deletion, or force push.
- The clean-checkout run used the exact local branch HEAD and SHA-verified fixtures; the repository's pre-existing untracked files were preserved.

> Connectivity and sensitivity tests establish only that changing a value changes program behavior in the expected direction; they do not establish that a value is appropriate or profitable. Synthetic/virtual results are plumbing validation only. Live readiness: `NOT_READY_FOR_LIVE`.
