# A12 X2 Anchor Migration Failure Recovery — Checkpoint 34 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=legacy X2 stop latch remains recoverable when external-anchor migration cannot write its destination)` / `NOT_READY_FOR_LIVE`.

## Commits and baseline`r`n`r`n- Test commit: `bd5eb7905ddffc4482fea7bbcfe08d34bf0bc62b` (test-only).`r`n- Documentation commit: recorded after this report is committed.`r`n- `docs/CURRENT_BASELINE_V2.md` SHA-256: `0B2F55EBC98CA5AC823F54E519AF1B17D393B3DB6080B7079C4215783679176E`.`r`n`r`n## Test added

- Added `test_t10_x2_failed_external_anchor_migration_preserves_legacy_trip` to `tests/application/run_hub/test_validation_only_s2_session_factory.py`.
- The test initializes the legacy sibling anchor, persists a synthetic X2 trip, then makes the configured external anchor root a regular file so the migration destination cannot be created.
- Migration fails closed. The original legacy anchor remains present and tripped; reopening the legacy configuration returns the persisted synthetic stop reason.
- No production source defect was reproduced; no production source file was changed.

## Validation

- Focused session-factory / X2 persistence / runtime auto-stop / virtual admission / dynamic-risk / sequential StrategyHub regression: **106 passed / 0 failed / 0 skipped** (7.66s).
- Authoritative single-process full pytest: **2,076 passed / 0 failed / 0 skipped** (206.56s).
- `py -m compileall -q application core environments tests`: PASS.
- Ruff F63/F7/F82 on the changed test file: PASS.
- `git diff --check`: PASS.
- Full-suite output: `reports/synth/A12_CHECKPOINT34_FULL_PYTEST_SINGLE_20261206.out`.

## Scope and limitations

- Synthetic validation-only file-system failure test. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new collection, scheduler, or operational environment setting was accessed or changed.
- The test proves preservation of the legacy stop latch when external migration cannot create its destination. It does not prove a physically independent external volume, multi-host/network-filesystem semantics, or power-loss behavior.
- S6 remains validation-only; S9 remains unapproved/disabled. Actual account admission remains fail-closed at 0 pairs because actual account equity/authoritative account limits are not verified. Phase B was not entered. Overall `NOT_READY_FOR_LIVE`.

## Changed files

- `tests/application/run_hub/test_validation_only_s2_session_factory.py`
- `AGENTS.md`
- `README.md`
- `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
