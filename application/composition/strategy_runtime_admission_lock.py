from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Self


class StrategyRuntimeAdmissionError(RuntimeError):
    """Base error for the shared validation-only runtime admission lock."""


class StrategyRuntimeAdmissionLocked(StrategyRuntimeAdmissionError):
    """Raised when another process already owns the shared runtime slot."""


_LOCAL_GUARD = threading.RLock()
_ACTIVE_LEASES: dict[str, StrategyRuntimeAdmissionLease] = {}
_ID_PATTERN = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")


class StrategyRuntimeAdmissionLease:
    """OS-backed exclusive lock shared by all strategy runtime processes.

    The lock file is persistent. Its JSON tail is diagnostic only; the OS file
    lock is authoritative and is released by the kernel if the owner crashes.
    """

    def __init__(
        self,
        *,
        lock_path: Path,
        handle: Any,
        strategy_id: str,
        instance_id: str,
    ) -> None:
        self.lock_path = lock_path
        self.strategy_id = strategy_id
        self.instance_id = instance_id
        self.owner_pid = os.getpid()
        self._handle = handle
        self._key = str(lock_path)
        self._closed = False
        self._acquired_at = time.time()

    def _write_metadata(self, state: str) -> None:
        payload = {
            "state": state,
            "strategy_id": self.strategy_id,
            "instance_id": self.instance_id,
            "owner_pid": self.owner_pid,
            "timestamp_epoch": time.time(),
        }
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self._handle.seek(1)
        self._handle.truncate()
        self._handle.write(encoded)
        self._handle.flush()
        os.fsync(self._handle.fileno())

    def close(self) -> None:
        if self._closed:
            return
        with _LOCAL_GUARD:
            if self._closed:
                return
            if _ACTIVE_LEASES.get(self._key) is self:
                _ACTIVE_LEASES.pop(self._key, None)
            try:
                self._write_metadata("released")
            except OSError:
                # The OS lock still must be released even if diagnostic metadata fails.
                pass
            try:
                if os.name == "nt":
                    import msvcrt

                    self._handle.seek(0)
                    msvcrt.locking(self._handle.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(self._handle.fileno(), fcntl.LOCK_UN)
            finally:
                self._handle.close()
                self._closed = True

    def __enter__(self) -> Self:
        if self._closed:
            raise StrategyRuntimeAdmissionError("GLOBAL_ADMISSION_LEASE_CLOSED")
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()


def _validate_identity(value: str) -> str:
    normalized = str(value or "").strip()
    if not _ID_PATTERN.fullmatch(normalized):
        raise ValueError("STRATEGY_RUNTIME_ADMISSION_ID_REQUIRED")
    return normalized


def _unlock_after_failed_acquire(handle: Any) -> None:
    try:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    except OSError:
        pass
    finally:
        handle.close()


def acquire_strategy_runtime_admission_lock(
    lock_path: str | Path,
    *,
    strategy_id: str,
    instance_id: str,
) -> StrategyRuntimeAdmissionLease:
    """Acquire one shared process-wide slot; fail immediately if it is held.

    S6 and S9 must be passed the same canonical lock path by their common
    runtime composition root. This helper does not select an operational path.
    """

    strategy = _validate_identity(strategy_id)
    instance = _validate_identity(instance_id)
    path = Path(lock_path).expanduser().resolve()
    key = str(path)
    with _LOCAL_GUARD:
        if key in _ACTIVE_LEASES:
            raise StrategyRuntimeAdmissionLocked("GLOBAL_ADMISSION_LOCKED")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            handle = path.open("a+b")
        except OSError as exc:
            raise StrategyRuntimeAdmissionError("GLOBAL_ADMISSION_LOCK_UNAVAILABLE") from exc
        try:
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
            handle.seek(0)
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            handle.close()
            raise StrategyRuntimeAdmissionLocked("GLOBAL_ADMISSION_LOCKED") from exc
        try:
            lease = StrategyRuntimeAdmissionLease(
                lock_path=path,
                handle=handle,
                strategy_id=strategy,
                instance_id=instance,
            )
            lease._write_metadata("active")
            _ACTIVE_LEASES[key] = lease
            return lease
        except Exception as exc:
            _unlock_after_failed_acquire(handle)
            raise StrategyRuntimeAdmissionError("GLOBAL_ADMISSION_LOCK_METADATA_FAILED") from exc
