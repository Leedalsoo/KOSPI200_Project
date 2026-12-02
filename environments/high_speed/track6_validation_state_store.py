"""Append-only durable snapshots for validation-only Track6 lifecycle runs.

This store is intentionally separate from production/Live settlement storage.
It records no credentials and refuses to rewrite an existing event stream.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from pathlib import Path
from typing import Any


class Track6ValidationStateStoreError(RuntimeError):
    pass


_RUNTIME_ADMISSION_LOCKS: dict[str, dict[str, Any]] = {}
_RUNTIME_ADMISSION_LOCKS_GUARD = threading.RLock()


class _Track6RuntimeAdmissionLease:
    def __init__(self, root_key: str, run_id: str) -> None:
        self.root_key = root_key
        self.run_id = run_id
        self._closed = False

    def close(self) -> None:
        if self._closed:
            return
        with _RUNTIME_ADMISSION_LOCKS_GUARD:
            entry = _RUNTIME_ADMISSION_LOCKS.get(self.root_key)
            if entry is not None and entry["run_id"] == self.run_id:
                entry["references"] -= 1
                if entry["references"] <= 0:
                    _RUNTIME_ADMISSION_LOCKS.pop(self.root_key, None)
                    entry["handle"].close()
        self._closed = True

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass


class Track6ValidationStateStore:
    def __init__(self, root: str | Path, *, run_id: str) -> None:
        safe_run_id = re.sub(r"[^A-Za-z0-9_.-]", "_", str(run_id)).strip("._-")
        if not safe_run_id or safe_run_id != str(run_id):
            raise ValueError("TRACK6_VALIDATION_RUN_ID_INVALID")
        self.root = Path(root)
        self.run_id = safe_run_id
        self.path = self.root / f"{safe_run_id}.jsonl"
        self._last_record: dict[str, Any] | None = None

    @staticmethod
    def _canonical(payload: dict[str, Any]) -> bytes:
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    def _acquire_writer_lock(self):
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        handle = lock_path.open("a+b")
        try:
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except (OSError, BlockingIOError) as exc:
            handle.close()
            raise Track6ValidationStateStoreError(
                "TRACK6_VALIDATION_STATE_WRITER_LOCKED"
            ) from exc

    def acquire_runtime_admission_lock(self):
        """Hold the S6 runtime slot across processes and reject other active runs."""
        self.root.mkdir(parents=True, exist_ok=True)
        root_key = str(self.root.resolve())
        with _RUNTIME_ADMISSION_LOCKS_GUARD:
            existing = _RUNTIME_ADMISSION_LOCKS.get(root_key)
            if existing is not None:
                if existing["run_id"] != self.run_id:
                    raise Track6ValidationStateStoreError(
                        "TRACK6_VALIDATION_RUNTIME_ADMISSION_LOCKED_BY_OTHER_RUN"
                    )
                existing["references"] += 1
                return _Track6RuntimeAdmissionLease(root_key, self.run_id)

            lock_path = self.root / ".track6-runtime-admission.lock"
            handle = lock_path.open("a+b")
            try:
                handle.seek(0, os.SEEK_END)
                if handle.tell() == 0:
                    handle.write(b"0")
                    handle.flush()
                handle.seek(0)
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except (OSError, BlockingIOError) as exc:
                handle.close()
                raise Track6ValidationStateStoreError(
                    "TRACK6_VALIDATION_RUNTIME_ADMISSION_LOCKED"
                ) from exc

            try:
                active_runs = tuple(
                    item for item in self.active_runs_requiring_reconciliation()
                    if item[0] != self.run_id
                )
                if active_runs:
                    detail = ",".join(
                        f"{run_id}:{status}" for run_id, status in active_runs
                    )
                    raise Track6ValidationStateStoreError(
                        f"TRACK6_VALIDATION_ACTIVE_RUNS_REQUIRE_RECONCILIATION:{detail}"
                    )
                _RUNTIME_ADMISSION_LOCKS[root_key] = {
                    "run_id": self.run_id,
                    "handle": handle,
                    "references": 1,
                }
                return _Track6RuntimeAdmissionLease(root_key, self.run_id)
            except Exception:
                handle.close()
                raise

    def append(
        self, snapshot: dict[str, Any], *, expected_sequence: int | None = None,
    ) -> str:
        return self._append(
            snapshot, required_receipts=None, expected_sequence=expected_sequence,
        )

    def append_if_receipts_unseen(
        self, snapshot: dict[str, Any], receipts: dict[str, str], *,
        expected_sequence: int | None = None,
    ) -> str | None:
        if not isinstance(receipts, dict) or not receipts:
            raise ValueError("TRACK6_VALIDATION_STATE_RECEIPTS_REQUIRED")
        normalized = {str(key): str(value) for key, value in receipts.items()}
        if any(not key or not value for key, value in normalized.items()):
            raise ValueError("TRACK6_VALIDATION_STATE_RECEIPT_INVALID")
        return self._append(
            snapshot, required_receipts=normalized, expected_sequence=expected_sequence,
        )

    def _append(
        self, snapshot: dict[str, Any], *,
        required_receipts: dict[str, str] | None,
        expected_sequence: int | None,
    ) -> str | None:
        if str(snapshot.get("run_id", "")) != self.run_id:
            raise Track6ValidationStateStoreError("TRACK6_VALIDATION_RUN_ID_MISMATCH")
        self.root.mkdir(parents=True, exist_ok=True)
        # Receipt uniqueness and hash-chain append share the same cross-process lock.
        lock_handle = self._acquire_writer_lock()
        try:
            prior = self.load_latest() if self.path.exists() else self._last_record
            prior_snapshot = prior.get("snapshot", {}) if prior else {}
            prior_sequence = int(prior.get("sequence", 0)) if prior else 0
            prior_receipts = prior_snapshot.get("applied_close_execution_receipts", {})
            if not isinstance(prior_receipts, dict):
                raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_RECEIPTS_INVALID")
            prior_receipts = {str(key): str(value) for key, value in prior_receipts.items()}

            if required_receipts is not None:
                for key, fingerprint in required_receipts.items():
                    existing = prior_receipts.get(key)
                    if existing is not None:
                        if existing != fingerprint:
                            raise Track6ValidationStateStoreError(
                                "TRACK6_VALIDATION_STATE_RECEIPT_IDENTITY_CONFLICT"
                            )
                        return None

            if expected_sequence is not None:
                if isinstance(expected_sequence, bool) or not isinstance(expected_sequence, int) or expected_sequence < 0:
                    raise ValueError("TRACK6_VALIDATION_STATE_EXPECTED_SEQUENCE_INVALID")
                if expected_sequence != prior_sequence:
                    raise Track6ValidationStateStoreError(
                        "TRACK6_VALIDATION_STATE_STALE_SNAPSHOT"
                    )

            snapshot_to_write = dict(snapshot)
            snapshot_receipts = snapshot_to_write.get("applied_close_execution_receipts", {})
            if not isinstance(snapshot_receipts, dict):
                raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_RECEIPTS_INVALID")
            merged_receipts = dict(prior_receipts)
            for key, value in snapshot_receipts.items():
                key, value = str(key), str(value)
                existing = merged_receipts.get(key)
                if existing is not None and existing != value:
                    raise Track6ValidationStateStoreError(
                        "TRACK6_VALIDATION_STATE_RECEIPT_IDENTITY_CONFLICT"
                    )
                merged_receipts[key] = value
            if required_receipts is not None:
                merged_receipts.update(required_receipts)
            if prior_receipts or snapshot_receipts or required_receipts is not None:
                snapshot_to_write["applied_close_execution_receipts"] = merged_receipts

            sequence = int(prior.get("sequence", 0)) + 1 if prior else 1
            previous_hash = str(prior.get("record_sha256", "")) if prior else None
            body = {
                "schema_version": 1,
                "run_id": self.run_id,
                "sequence": sequence,
                "previous_record_sha256": previous_hash,
                "snapshot": snapshot_to_write,
            }
            digest = hashlib.sha256(self._canonical(body)).hexdigest()
            record = dict(body, record_sha256=digest)
            encoded = self._canonical(record) + b"\n"
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            with os.fdopen(fd, "ab", closefd=True) as stream:
                written = stream.write(encoded)
                if written != len(encoded):
                    raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_WRITE_INCOMPLETE")
                stream.flush()
                os.fsync(stream.fileno())
            self._last_record = {
                "sequence": sequence,
                "record_sha256": digest,
                "snapshot": snapshot_to_write,
            }
            return digest
        finally:
            lock_handle.close()

    def load_latest(self) -> dict[str, Any] | None:
        if not self.path.exists():
            return None
        previous_hash = None
        latest = None
        try:
            with self.path.open("r", encoding="utf-8") as stream:
                for expected_sequence, line in enumerate(stream, start=1):
                    if not line.endswith("\n"):
                        raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_TORN_RECORD")
                    record = json.loads(line)
                    digest = record.pop("record_sha256")
                    if record.get("schema_version") != 1 or record.get("run_id") != self.run_id:
                        raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_IDENTITY_INVALID")
                    if int(record.get("sequence", 0)) != expected_sequence:
                        raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_SEQUENCE_INVALID")
                    if record.get("previous_record_sha256") != previous_hash:
                        raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_CHAIN_INVALID")
                    actual = hashlib.sha256(self._canonical(record)).hexdigest()
                    if actual != digest:
                        raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_HASH_MISMATCH")
                    previous_hash = digest
                    latest = {
                        "sequence": expected_sequence,
                        "record_sha256": digest,
                        "snapshot": record["snapshot"],
                    }
        except Track6ValidationStateStoreError:
            raise
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise Track6ValidationStateStoreError("TRACK6_VALIDATION_STATE_READ_FAILED") from exc
        self._last_record = latest
        return latest

    def active_runs_requiring_reconciliation(self) -> tuple[tuple[str, str], ...]:
        """Find every persisted run snapshot that is not known-safe and flat.

        This includes the current run ID: a terminal order result can coexist
        with an open position, so an active snapshot must block admission until
        the Virtual position state has been independently reconciled.
        """
        if not self.root.exists():
            return ()
        safe_statuses = {"BLOCKED_CONFIG", "ENTRY_WINDOW_CLOSED", "FLAT_CONFIRMED"}
        active: list[tuple[str, str]] = []
        for path in sorted(self.root.glob("*.jsonl")):
            run_id = path.name[:-len(".jsonl")]
            prior_store = Track6ValidationStateStore(self.root, run_id=run_id)
            latest = prior_store.load_latest()
            if latest is None:
                continue
            snapshot = latest.get("snapshot")
            if not isinstance(snapshot, dict):
                raise Track6ValidationStateStoreError(
                    "TRACK6_VALIDATION_STATE_RECOVERY_SNAPSHOT_INVALID"
                )
            status = str(snapshot.get("status") or "").upper()
            open_quantity = snapshot.get("open_quantity")
            if not isinstance(open_quantity, dict) or set(open_quantity) != {"put", "call"}:
                raise Track6ValidationStateStoreError(
                    "TRACK6_VALIDATION_STATE_RECOVERY_QUANTITY_INVALID"
                )
            quantities: list[int] = []
            for value in open_quantity.values():
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise Track6ValidationStateStoreError(
                        "TRACK6_VALIDATION_STATE_RECOVERY_QUANTITY_INVALID"
                    )
                quantities.append(value)
            working_client_order_id = str(
                snapshot.get("working_client_order_id") or ""
            ).strip()
            if (
                working_client_order_id
                or any(quantity > 0 for quantity in quantities)
                or status not in safe_statuses
            ):
                active.append((run_id, status or "STATUS_MISSING"))
        return tuple(sorted(active))
