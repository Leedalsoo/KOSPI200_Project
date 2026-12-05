# A12 checkpoint 18 — S6 rank-6 lifecycle restart restore (2026-12-05 KST)

## Decision

VALIDATION_ONLY_PASS(scope=S6 rank-6 selection and contract identities restore after process restart; no re-entry before reconciliation) / NOT_READY_FOR_LIVE.

## Test target and result

- Extended `test_sequential_s6_entry_falls_back_to_rank6_only_when_rank5_is_unavailable` in `tests/core/test_track6_per_leg_trailing.py`.
- First strategy instance selects rank 6 after rank-5 preflight is unavailable, persists the lifecycle snapshot, then closes its validation lifecycle.
- A new strategy instance uses the same validation-only state store and run ID. `initialize(context)` restores `selected_rank=6`, the rank-6 PUT/CALL instrument IDs and trading date, and marks the lifecycle `RECONCILIATION_REQUIRED`.
- Calling `evaluate_buy(context)` before restart reconciliation returns no signal; the persisted rank remains 6. This prevents a duplicate entry and does not infer broker state from the local snapshot.
- New restart assertion: 1 passed. Focused S6 strategy/lifecycle/contract/dynamic-risk/sequential/X2/lineage regression: **123 passed / 0 failed / 0 skipped**.
- Full repository pytest: **2,028 passed / 0 failed / 0 skipped** in **195.46s**. This single-process run includes D-036 source fix commit `a28ad5835c20474a72431f27e36d1206f0551de9` and this checkpoint''s restart regression. It supersedes the earlier checkpoint-16/17 full-suite blocked status.
- No No.1534 fixture restore was required; no original or accepted data was modified.

## Quality gates

- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on Track6 strategy, lifecycle, validation state store and changed test: PASS.
- `git diff --check`: PASS.
- No new production source defect reproduced; this checkpoint changes tests only.

## Git

- Test commit: `7779fbbafa7e0c516a333c63270d82841c520d21`.
- Work branch: `work/q25-a12-strategy-validation-20261205`.
- At checkpoint start, `origin/Project200` was `657866ce5867cf120fa87961460152a024fce805`; the A12 work branch contained six validation-only commits beyond it, including D-036. Non-force fast-forward eligibility must be checked against the live remote immediately before promotion.

## Safety and remaining limits

- Account capital/risk remain null and fail-closed; approved new-entry capacity remains 0 pairs.
- S6 remains the first candidate. S9 v0.3 remains draft, unapproved and disabled.
- The D-036 Mini multiplier parser fix and synthetic regression do not certify an actual KIS Option Master or account response. Mini remains outside the S6/S9 candidate scope; its premium tick helper is not implemented.
- No real account, Live/REAL_VTS, KIS/provider/order API, credentials, .env, collector restart, new collection, scheduler or operations setting was accessed or changed.
- Overall readiness remains `NOT_READY_FOR_LIVE`.
