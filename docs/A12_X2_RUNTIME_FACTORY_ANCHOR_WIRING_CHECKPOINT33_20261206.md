# A12 X2 Runtime Factory Anchor Wiring ? Checkpoint 33 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=wire the X2 independent anchor through the virtual runtime factory while preserving legacy state)` / `NOT_READY_FOR_LIVE`.

## Implementation

- Added `KOSPI200_X2_ANCHOR_ROOT` as an optional absolute-path override for the validation-only X2 anchor directory. Relative overrides are rejected.
- Default behavior preserves the existing sibling-anchor location under the current validation-only stop-state root; no environment variable or operational setting was changed during this checkpoint.
- The virtual session factory now creates the SQLite DB and anchor paths separately, passes the anchor path into `SqliteRuntimeStopSwitchStateStore`, and exposes both paths on the validation loop.
- Run IDs are SHA-256 hashed independently for both stores, preventing sessions from sharing stop-state files.
- When an external anchor root is configured, existing legacy sibling anchors are validated and migrated to the external path. If both old and new anchors exist, their monotonic state must agree. A surviving legacy tripped anchor still blocks initialization if the DB and marker are missing.

## Validation

- Test-first RED: three new resolver tests failed because the factory did not expose an anchor-root resolver.
- Factory path/resolver/migration tests: included in focused suite.
- Focused session-factory / X2 persistence / runtime auto-stop / virtual admission / dynamic-risk / global-lock regression: **111 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,075 passed / 0 failed / 0 skipped** in **204.60s**.
- `py -m compileall -q application core environments tests`: PASS.
- Changed-file Ruff F63/F7/F82: PASS.
- `git diff --check`: PASS.
- Full pytest output: `reports/synth/A12_CHECKPOINT33_FULL_PYTEST_SINGLE_20261206.out`; exit marker `reports/synth/A12_CHECKPOINT33_FULL_PYTEST_SINGLE_20261206.exit` = `0`.

## Scope and limitations

- Validation-only factory wiring; no real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new data collection, scheduler, or operational environment variable was accessed or changed.
- The override makes a separate protected volume configurable; no external volume was configured or tested here. The default remains on the same local storage as the DB for compatibility.
- Multi-host/network-filesystem and power-loss behavior remain unverified. Loss of the DB, marker, and every available anchor copy still requires external backup evidence.
- S6 remains validation-only; S9 remains unapproved/disabled; account admission remains null/fail-closed (0 pairs); Phase B was not entered. Overall `NOT_READY_FOR_LIVE`.

## Changed files

- `application/run_hub/virtual_session_factory.py`
- `tests/application/run_hub/test_validation_only_s2_session_factory.py`
- `AGENTS.md`, `README.md`, `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
