from __future__ import annotations

import os
import sys
from pathlib import Path

TESTS_ROOT = Path(__file__).resolve().parent
REPO_ROOT = TESTS_ROOT.parent
sys.path.insert(0, str(TESTS_ROOT))

from support.data_registry import (
    cleanup_registered_inputs,
    materialize_registered_inputs,
)

REGISTRY_PATH = TESTS_ROOT / "data_registry.json"
MARKER_PATH = REPO_ROOT / ".pytest_cache" / "kospi200-test-data-registry.json"
LOCK_PATH = REPO_ROOT / ".pytest_cache" / "kospi200-test-data-registry.lock"


def _configured_source_roots() -> list[Path]:
    raw = os.environ.get("KOSPI200_TEST_DATA_ROOTS", "")
    return [Path(item.strip()) for item in raw.split(os.pathsep) if item.strip()]


def _acquire_session_lock():
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    handle = LOCK_PATH.open("a+b")
    if LOCK_PATH.stat().st_size == 0:
        handle.write(b"\0")
        handle.flush()
    handle.seek(0)
    try:
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        handle.close()
        raise RuntimeError(
            "another pytest session is using this worktree's temporary data overlay"
        ) from exc
    return handle


def _release_session_lock(handle) -> None:
    if os.name == "nt":
        import msvcrt

        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    handle.close()


def pytest_sessionstart(session):
    roots = _configured_source_roots()
    session.config._kospi200_registry_created = []
    session.config._kospi200_registry_roots = roots
    session.config._kospi200_registry_lock = None
    if not roots:
        return

    lock = _acquire_session_lock()
    session.config._kospi200_registry_lock = lock
    try:
        created = materialize_registered_inputs(
            REPO_ROOT, roots, REGISTRY_PATH, marker_path=MARKER_PATH
        )
    except Exception:
        _release_session_lock(lock)
        session.config._kospi200_registry_lock = None
        raise
    session.config._kospi200_registry_created = created


def pytest_sessionfinish(session, exitstatus):
    lock = getattr(session.config, "_kospi200_registry_lock", None)
    try:
        preserved = cleanup_registered_inputs(REPO_ROOT, MARKER_PATH)
        if preserved:
            session.config._kospi200_registry_cleanup_conflicts = preserved
    finally:
        if lock is not None:
            _release_session_lock(lock)
            session.config._kospi200_registry_lock = None


def pytest_report_header(config):
    roots = getattr(config, "_kospi200_registry_roots", [])
    created = getattr(config, "_kospi200_registry_created", [])
    if not roots:
        return "KOSPI200 test data registry: disabled (set KOSPI200_TEST_DATA_ROOTS)"
    return (
        f"KOSPI200 test data registry: {len(created)} SHA-verified temporary files "
        f"from {len(roots)} preserved roots; cleanup enabled; single-session lock"
    )


def pytest_runtest_setup(item):
    # Each test gets a clean validation-only S9 journal. Restart behavior is
    # exercised within an individual test by reopening its tmp_path database.
    for folder in (REPO_ROOT / "data" / "derived_scenario").glob("**"):
        if folder.is_dir():
            for journal in folder.glob("manifest*.s9-validation-state.sqlite3*"):
                journal.unlink(missing_ok=True)
