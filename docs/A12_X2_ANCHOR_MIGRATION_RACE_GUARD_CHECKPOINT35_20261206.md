# A12 X2 Anchor Migration Race Guard — Checkpoint 35 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=external-anchor migration fails closed when the legacy latch changes during migration)` / `NOT_READY_FOR_LIVE`.

## RED reproduction and source fix

- Added `test_t10_x2_anchor_migration_fails_closed_if_legacy_trip_races_copy`.
- The test creates a synthetic SQLite trigger that aborts the X2 metadata update. During the factory's second legacy-anchor read, it injects a legacy trip: the anchor advances to TRIPPED, while the SQLite transaction rolls back and metadata remains ARMED.
- Before the fix, the factory copied the stale ARMED value to the external anchor and returned a store; the test failed because `X2_PERSISTED_STOP_ANCHOR_MIGRATION_MISMATCH` was not raised.
- Source fix in `application/run_hub/virtual_session_factory.py`: instantiate the external store from the persisted SQLite state, then re-read the legacy and external anchors. Any legacy state change or disagreement now raises `X2_PERSISTED_STOP_ANCHOR_MIGRATION_MISMATCH` and prevents the factory from returning a usable store.
- The prior migration-write-failure recovery test remains, proving that an unavailable external destination does not erase the legacy trip.

## Validation

- Focused session-factory / X2 persistence / runtime auto-stop / virtual admission / dynamic-risk / sequential StrategyHub regression: **107 passed / 0 failed / 0 skipped** (8.24s).
- Authoritative single-process full pytest: **2,077 passed / 0 failed / 0 skipped** (207.07s; exit code 0).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on changed source and test files: PASS.
- `git diff --check`: PASS.
- Full-suite output and exit marker: `reports/synth/A12_CHECKPOINT35_FULL_PYTEST_SINGLE_20261206.out` and `.exit` (`0`).

## Commits and baseline

- Code/test commit: `8c2c116ad82223425bd1486a1eb48aa8a4cb3cd3`.
- `docs/CURRENT_BASELINE_V2.md` SHA-256: `FAFF56086C21B028A54C8DBEC6CBB6E3E042332B6D626C41983C9946F4DD31E4`.

## Scope and limitations

- Synthetic validation-only race injection. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational environment setting was accessed or changed.
- This verifies the deterministic migration interleaving and fail-closed response; it does not prove multi-host/network-filesystem or power-loss behavior, nor a physically independent external volume.
- S6 remains validation-only; S9 remains unapproved/disabled. Actual account admission remains fail-closed at 0 pairs because actual account equity and authoritative account limits are not verified. Phase B was not entered. Overall `NOT_READY_FOR_LIVE`.

## Changed files

- `application/run_hub/virtual_session_factory.py`
- `tests/application/run_hub/test_validation_only_s2_session_factory.py`
- `AGENTS.md`
- `README.md`
- `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
