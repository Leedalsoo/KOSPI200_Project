# A12 X2 Independent Latch Anchor ? Checkpoint 31 (2026-12-06 KST)

## Decision

`VALIDATION_ONLY_PASS(scope=X2 stop latch cannot silently re-arm after SQLite database and initialization marker loss while an independent anchor survives)` / `NOT_READY_FOR_LIVE`.

## Test-first finding and change

- RED reproduced before implementation: the state store did not accept or consult an independent anchor path (`TypeError` for `anchor_path`). With the SQLite database and `.initialized` marker both absent, a new store could otherwise initialize as a fresh ARMED store if no surviving evidence existed.
- Added a separately configurable anchor file containing a versioned `has_ever_tripped` monotonic bit and SHA-256 integrity digest. The default is a sibling file for compatibility; callers can place it at a separately protected path.
- Anchor writes use temporary-file replacement. The anchor is advanced to tripped inside the serialized SQLite write transaction and before the DB latch commit. A later DB failure therefore leaves the independent anchor tripped, which fails closed on restart.
- On construction, a tripped anchor combined with missing DB/marker, metadata disagreement, or anchor corruption raises a specific error rather than initializing a new ARMED state. Existing databases migrate by deriving the anchor from validated persisted metadata.
- Added regressions for DB+marker loss with surviving anchor, anchor checksum corruption, and confirming ordinary ARMED reads do not trip the anchor.

## Validation

- RED: 1 expected failure before implementation (`anchor_path` unsupported).
- Focused X2 / runtime auto-stop / virtual admission / dynamic risk / global admission-lock regression: **80 passed / 0 failed / 0 skipped**.
- Authoritative single-process full pytest: **2,065 passed / 0 failed / 0 skipped** in **205.85s**.
- `py -m compileall -q application core environments tests`: PASS.
- Changed-file Ruff F63/F7/F82: PASS.
- `git diff --check`: PASS.
- Full pytest output: `reports/synth/A12_CHECKPOINT31_FULL_PYTEST_SINGLE_20261206.out`; exit marker `reports/synth/A12_CHECKPOINT31_FULL_PYTEST_SINGLE_20261206.exit` = `0`.

## Scope and limitations

- This is validation-only code and synthetic local-filesystem evidence. No real account, Live/REAL_VTS, KIS/provider/order API, credentials, `.env`, collector restart, new data collection, scheduler, or operational setting was accessed or changed.
- The test uses a distinct anchor path, not a physically independent disk. The default anchor path is adjacent to the SQLite database. A real deployment would need an explicitly configured, separately protected failure domain and backup policy; this checkpoint does not configure one.
- SHA-256 detects accidental corruption but is not an authenticated signature against a malicious writer with access to the anchor.
- If the database, marker, and anchor are all lost together, no local component can infer the former latch state. External backup/restore evidence remains required.
- S6 remains validation-only; S9 remains unapproved/disabled; account risk/admission remains null/fail-closed (0 pairs); Phase B remains outside this checkpoint. Overall `NOT_READY_FOR_LIVE`.

## Changed files

- `application/composition/validation_only_runtime_auto_stop_switch.py`
- `tests/application/composition/test_validation_only_s2_x2_latch_persistence.py`
- `AGENTS.md`, `README.md`, `docs/CURRENT_BASELINE_V2.md`
- This checkpoint report.
