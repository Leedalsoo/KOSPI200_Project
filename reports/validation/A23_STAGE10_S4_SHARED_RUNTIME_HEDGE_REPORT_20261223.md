# A23 Stage 10 — S4 Shared Runtime Hedge Flow (2026-12-23)

## Decision and scope

The user explicitly directed S4 to generate natural signals and execute entry/exit through the common Runtime. This checkpoint applies that instruction only to the synthetic Virtual Runtime. It does not enable Production Runtime, REAL_VTS, Live, KIS, external broker orders, or real-account access.

Approval record: `config/validation_only/A23_STAGE10_S4_SHARED_RUNTIME_APPROVAL_20261223.json`.

## Implemented path

- `ValidationOnlyS4RuntimePositionSource` projects the S4-owned synthetic option lot, filled MINI-futures hedge quantity, and still-open pending hedge quantity from the Virtual Bridge ledgers. It scopes by run and strategy, requires synthetic provenance and exact option/Greeks instrument identity, and fails closed when more than one option instrument would require unsupported aggregate Greeks.
- `StandardRuntimeInputProvider` now supplies S4 with underlying-price history, current Greeks, exact owned-option quantity, actual filled hedge quantity, pending hedge quantity, and the approved one-contract synthetic hedge cap.
- S4 is enabled by the factory only when the Stage 10 approval file and synthetic runtime sources are present. It can be co-selected with other approved strategies in the same Standard Runtime; the end-to-end test co-selects `TRACK1_TAIL_DEFENSE` and `track4_gamma_scalping`. Default/production runtime remains disabled.
- A delta returning inside the deadband while a MINI-futures hedge is open now emits `GAMMA_REBALANCE_CLOSE`; the resolver closes only the S4 futures lots through the open-lot close plan.
- Existing attempt-ID/client-order identity policy was not changed; S4 plan `attempt_id` remains `None` as characterized in Notion No.1855.
- No.1784 and the DRAFT strategy specification's S4 row were preserved: basecamp remains `NON_EXECUTION`, and no option legs or option-entry policy were invented.
- No.1824's unresolved fill-event owner, report-vs-fill consumption, partial-fill, acknowledgement/replay, and recovery contracts were not changed. Stage 10 verifies one fully filled entry and one fully filled close only.

## Verified result

`test_s4_shared_runtime_natural_hedge_entry_and_deadband_close` passes through the common Runtime and Virtual Bridge:

1. A pre-existing synthetic option lot is seeded as a validation precondition.
2. A natural delta signal creates and fills a one-contract MINI-futures hedge entry.
3. When delta returns inside the deadband, a natural close signal creates and fills the opposite one-contract close.
4. The S4 MINI-futures position and pending hedge orders return to zero.

Focused S4 / Stage 8 regression batches: **223 passed** across the application, composition, validation-only, and temporal Runtime suites. The post-run focused S4 + approval + parameter-register verification passed **13 tests**. `compileall` passed. The S4 hardcoded-default source locations in `config/parameter_register.v1.yaml` were synchronized with the updated strategy source; `tests/config/test_parameter_register_consistency.py`: **10 passed**, and the register SHA sidecar was refreshed.

## Full clean-checkout regression

- D-drive clean checkout at base HEAD `6d20f1eb465de80b1638d11148166d74c68021df` plus the SHA-verified working-tree overlay completed successfully.
- Result: **2,370 passed / 0 failed / 0 errors / 1 skipped / 2,371 total**; exit code 0.
- Partitioning: **382 serial stages**, at most 10 node IDs per stage, 180-second stage timeout; **0 timeouts**, no node-ID count mismatch.
- Preserved fixtures: **103/103 copied**, absent 0, SHA mismatch 0.
- The only skip is `tests/verification/test_a23_synthetic_data_generator.py:158`: Windows directory symlinks are unavailable in this environment.
- Evidence: `reports/evidence/A23/stage10_20261223/full_regression_verified_20261223/`.
- `result.json` SHA-256: `02fd2ca41cc19c8cbcdc251b0e5c29e07552b1d4aa796a0ff19085f179f0846b`; aggregate JUnit SHA-256: `932531581d13687898ca9aaf42e8ec2e01d5f541f49b2cc18f880e76ec922d26`; per-stage results SHA-256: `ba783cdba1cb6af2bc574e5c9711c511a6607bc09d1920d5ce38814f48137347`.

## Explicit remaining boundary

This is a shared-Runtime hedge-flow pass, not full S4 lifecycle completion:

- The option basecamp remains a non-execution state/event; the strategy does not generate option-entry orders.
- The test's synthetic owned-option lot is a pre-existing inventory fixture, not an S4 option-entry fill.
- Multi-option aggregate Greeks are not implemented; the shared-runtime adapter currently requires one exact option instrument.
- The strategy does not yet emit a terminal option-exit signal. The test fixture removes its synthetic option lot outside the S4 strategy after verifying the futures hedge is flat.
- Option entry and terminal option-exit policy remain explicitly unapproved in the Stage 10 approval record.

Accordingly, S4 is no longer `isolated-only` for its MINI-futures hedge subflow, but full option-plus-hedge strategy lifecycle remains incomplete. Do not describe S4 as fully integrated or Live-ready.

## Safety

No KIS/KRX API, credentials, `.env`, real account, REAL_VTS, Live, external broker order, scheduler, or new data collection was used. Account capital and loss limits remain null/fail-closed; global per-order quantity remains one. Overall status remains `SYNTHETIC / NOT_READY_FOR_LIVE`.
