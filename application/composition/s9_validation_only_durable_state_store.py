
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from typing import Any


class S9ValidationOnlyDurableStateStore:
    """SQLite-backed, hash-chained state journal for S9 synthetic validation only."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.owner_id = uuid.uuid4().hex
        self.lease_seconds = 5.0
        self.fencing_token: int | None = None
        self._initialize()
        self._verify_chain()
        state = self._state()
        self.recovery_required = bool(state["reservations"] or state["retries"])

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        connection.execute("PRAGMA busy_timeout=30000")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute(
                """CREATE TABLE IF NOT EXISTS events (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    entity_key TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL
                )"""
            )
            db.execute(
                """CREATE TABLE IF NOT EXISTS writer_lease (
                    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
                    owner_id TEXT,
                    lease_until REAL NOT NULL,
                    fencing_token INTEGER NOT NULL
                )"""
            )

    @staticmethod
    def _canonical(value: Any) -> str:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @classmethod
    def _event_hash(cls, seq: int, event_type: str, entity_key: str,
                    payload: str, previous_hash: str) -> str:
        material = cls._canonical({
            "seq": seq, "event_type": event_type, "entity_key": entity_key,
            "payload": payload, "previous_hash": previous_hash,
        })
        return sha256(material.encode("utf-8")).hexdigest()

    def _verify_chain(self) -> None:
        previous = "0" * 64
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT seq,event_type,entity_key,payload,previous_hash,event_hash "
                "FROM events ORDER BY seq"
            ).fetchall()
        for seq, event_type, entity_key, payload, stored_previous, stored_hash in rows:
            expected = self._event_hash(seq, event_type, entity_key, payload, previous)
            if stored_previous != previous or stored_hash != expected:
                raise RuntimeError("S9_DURABLE_STATE_HASH_CHAIN_INVALID")
            previous = stored_hash

    def _append(self, event_type: str, entity_key: str, payload: dict[str, Any], *, max_concurrent_groups: int | None = None) -> None:
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                now = time.time()
                lease = db.execute(
                    "SELECT owner_id,lease_until,fencing_token FROM writer_lease WHERE singleton=1"
                ).fetchone()
                if lease is None:
                    token = 1
                    db.execute(
                        "INSERT INTO writer_lease(singleton,owner_id,lease_until,fencing_token) VALUES(1,?,?,?)",
                        (self.owner_id, now + self.lease_seconds, token),
                    )
                else:
                    current_owner, lease_until, current_token = lease
                    if current_owner == self.owner_id:
                        token = int(current_token)
                        db.execute(
                            "UPDATE writer_lease SET lease_until=? WHERE singleton=1",
                            (now + self.lease_seconds,),
                        )
                    elif float(lease_until) > now:
                        error = (
                            "S9_DURABLE_WRITER_LEASE_STALE"
                            if self.fencing_token is not None and int(current_token) != self.fencing_token
                            else "S9_DURABLE_WRITER_LEASE_HELD"
                        )
                        raise RuntimeError(error)
                    else:
                        token = int(current_token) + 1
                        db.execute(
                            "UPDATE writer_lease SET owner_id=?,lease_until=?,fencing_token=? WHERE singleton=1",
                            (self.owner_id, now + self.lease_seconds, token),
                        )
                self.fencing_token = token
                event_payload = dict(payload)
                event_payload["_writer_fencing_token"] = token
                encoded = self._canonical(event_payload)
                if event_type in {"EXECUTION_PROJECTION_APPLIED", "GROUP_PROJECTION_SNAPSHOT"}:
                    duplicate = db.execute(
                        "SELECT 1 FROM events WHERE event_type=? AND entity_key=? LIMIT 1",
                        (event_type, entity_key),
                    ).fetchone()
                    if duplicate:
                        db.execute("COMMIT")
                        return
                if event_type == "RESERVATION_ACQUIRED" and max_concurrent_groups is not None:
                    active: set[str] = set()
                    for kind, key in db.execute(
                        "SELECT event_type,entity_key FROM events ORDER BY seq"
                    ).fetchall():
                        if kind == "RESERVATION_ACQUIRED":
                            active.add(key)
                        elif kind in {"RESERVATION_RELEASED", "HUMAN_RECONCILED"}:
                            active.discard(key)
                    if entity_key not in active and len(active) >= max_concurrent_groups:
                        raise ValueError("S9_VALIDATION_CONCURRENT_GROUP_LIMIT_EXCEEDED")
                row = db.execute(
                    "SELECT seq,event_hash FROM events ORDER BY seq DESC LIMIT 1"
                ).fetchone()
                previous = row[1] if row else "0" * 64
                seq = int(row[0]) + 1 if row else 1
                digest = self._event_hash(seq, event_type, entity_key, encoded, previous)
                db.execute(
                    "INSERT INTO events(seq,event_type,entity_key,payload,previous_hash,event_hash) "
                    "VALUES(?,?,?,?,?,?)",
                    (seq, event_type, entity_key, encoded, previous, digest),
                )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise

    def _state(self) -> dict[str, dict]:
        reservations: dict[str, str] = {}
        reservation_runs: dict[str, str | None] = {}
        retries: dict[tuple[str, str], dict] = {}
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT event_type,entity_key,payload FROM events ORDER BY seq"
            ).fetchall()
        for event_type, entity_key, encoded in rows:
            payload = json.loads(encoded)
            if event_type == "RESERVATION_ACQUIRED":
                reservations[entity_key] = str(payload["gross_premium"])
                reservation_runs[entity_key] = payload.get("run_id")
            elif event_type == "RESERVATION_RELEASED":
                reservations.pop(entity_key, None)
                reservation_runs.pop(entity_key, None)
            elif event_type == "RETRY_SCHEDULED":
                retries[(payload["group_id"], payload["leg_id"])] = {
                    "retry_at": payload["retry_at"], "attempt": int(payload["attempt"]),
                    "run_id": payload.get("run_id"),
                }
            elif event_type in {"RETRY_COMPLETED", "RETRY_CANCELLED"}:
                retries.pop((payload["group_id"], payload["leg_id"]), None)
            elif event_type == "RETRY_RECONCILED":
                retries = {key: value for key, value in retries.items() if key[0] != entity_key}
            elif event_type == "HUMAN_RECONCILED":
                reservations.pop(entity_key, None)
                reservation_runs.pop(entity_key, None)
                retries = {key: value for key, value in retries.items() if key[0] != entity_key}
        return {"reservations": reservations, "reservation_runs": reservation_runs, "retries": retries}

    def release_writer_lease(self) -> None:
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                row = db.execute(
                    "SELECT owner_id FROM writer_lease WHERE singleton=1"
                ).fetchone()
                if row is not None and row[0] == self.owner_id:
                    db.execute(
                        "UPDATE writer_lease SET owner_id=NULL,lease_until=0 WHERE singleton=1"
                    )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise

    def active_reservations(self) -> dict[str, str]:
        return dict(self._state()["reservations"])

    def pending_retries(self) -> dict[tuple[str, str], dict]:
        return dict(self._state()["retries"])

    def reserve(self, group_id: str, gross_premium: str, *, max_concurrent_groups: int | None = None, run_id: str | None = None) -> None:
        if self.recovery_required:
            raise RuntimeError("S9_DURABLE_RECOVERY_RECONCILIATION_REQUIRED")
        if not group_id:
            raise ValueError("S9_DURABLE_GROUP_ID_REQUIRED")
        state = self._state()
        if group_id not in state["reservations"]:
            self._append(
                "RESERVATION_ACQUIRED", group_id, {"gross_premium": str(gross_premium), "run_id": run_id},
                max_concurrent_groups=max_concurrent_groups,
            )

    def release(self, group_id: str) -> None:
        if group_id in self.active_reservations():
            self._append("RESERVATION_RELEASED", group_id, {})
        # A terminal group release is the reconciliation point after the
        # execution callback has verified flat position and zero pending legs.
        # Keep the recovery gate raised while any other reservation or retry
        # remains; clear it only when the durable journal is fully resolved.
        state = self._state()
        self.recovery_required = bool(state["reservations"] or state["retries"])

    def schedule_retry(self, group_id: str, leg_id: str, retry_at: str, attempt: int, *, run_id: str | None = None) -> None:
        if self.recovery_required:
            raise RuntimeError("S9_DURABLE_RECOVERY_RECONCILIATION_REQUIRED")
        if not group_id or not leg_id or attempt < 1 or not retry_at:
            raise ValueError("S9_DURABLE_RETRY_FIELDS_INVALID")
        self._append("RETRY_SCHEDULED", f"{group_id}:{leg_id}", {
            "group_id": group_id, "leg_id": leg_id, "retry_at": retry_at, "attempt": int(attempt),
            "run_id": run_id,
        })

    def complete_retry(self, group_id: str, leg_id: str) -> None:
        self._append("RETRY_COMPLETED", f"{group_id}:{leg_id}", {
            "group_id": group_id, "leg_id": leg_id
        })
        state = self._state()
        self.recovery_required = bool(state["reservations"] or state["retries"])

    def active_reservation_run_ids(self) -> set[str]:
        return {value for value in self._state()["reservation_runs"].values() if value}

    def pending_retry_run_ids(self) -> set[str]:
        return {value["run_id"] for value in self._state()["retries"].values() if value.get("run_id")}

    def pending_run_ids(self) -> set[str]:
        return self.active_reservation_run_ids() | self.pending_retry_run_ids()

    def reconcile_retries(self, group_id: str, *, evidence_ref: str) -> None:
        if not evidence_ref or not evidence_ref.strip():
            raise ValueError("S9_HUMAN_RECONCILIATION_EVIDENCE_REQUIRED")
        if not any(key[0] == group_id for key in self._state()["retries"]):
            raise ValueError("S9_DURABLE_RETRY_NOT_PENDING")
        self._append("RETRY_RECONCILED", group_id, {"evidence_ref": evidence_ref.strip()})
        state = self._state()
        self.recovery_required = bool(state["reservations"] or state["retries"])

    def record_execution_projection(self, payload: dict[str, Any]) -> None:
        run_id = str(payload.get("run_id") or "").strip()
        group_id = str(payload.get("group_id") or "").strip()
        client_order_id = str(payload.get("client_order_id") or "").strip()
        if not run_id or not group_id or not client_order_id:
            raise ValueError("S9_EXECUTION_PROJECTION_IDENTITY_REQUIRED")
        digest = sha256(self._canonical(payload).encode("utf-8")).hexdigest()
        entity_key = f"{run_id}:{group_id}:{client_order_id}:{digest}"
        with closing(self._connect()) as db:
            if db.execute(
                "SELECT 1 FROM events WHERE event_type=? AND entity_key=? LIMIT 1",
                ("EXECUTION_PROJECTION_APPLIED", entity_key),
            ).fetchone():
                return
        self._append("EXECUTION_PROJECTION_APPLIED", entity_key, payload)

    def execution_projections(self, run_id: str) -> tuple[dict[str, Any], ...]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT payload FROM events WHERE event_type=? ORDER BY seq",
                ("EXECUTION_PROJECTION_APPLIED",),
            ).fetchall()
        restored = []
        for (encoded,) in rows:
            payload = json.loads(encoded)
            if payload.get("run_id") == run_id:
                payload.pop("_writer_fencing_token", None)
                restored.append(payload)
        return tuple(restored)

    def record_group_projection(
        self, run_id: str, group_id: str, group_data: dict[str, Any], snapshot_data: dict[str, Any]
    ) -> None:
        if not run_id or not group_id:
            raise ValueError("S9_GROUP_PROJECTION_IDENTITY_REQUIRED")
        payload = {
            "run_id": run_id, "group_id": group_id,
            "group": group_data, "snapshot": snapshot_data,
        }
        digest = sha256(self._canonical(payload).encode("utf-8")).hexdigest()
        entity_key = f"{run_id}:{group_id}:{digest}"
        with closing(self._connect()) as db:
            if db.execute(
                "SELECT 1 FROM events WHERE event_type=? AND entity_key=? LIMIT 1",
                ("GROUP_PROJECTION_SNAPSHOT", entity_key),
            ).fetchone():
                return
        self._append("GROUP_PROJECTION_SNAPSHOT", entity_key, payload)

    def group_projections(self, run_id: str) -> dict[str, dict[str, Any]]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT entity_key,payload FROM events WHERE event_type=? ORDER BY seq",
                ("GROUP_PROJECTION_SNAPSHOT",),
            ).fetchall()
        result: dict[str, dict[str, Any]] = {}
        for _, encoded in rows:
            payload = json.loads(encoded)
            if payload.get("run_id") == run_id:
                payload.pop("_writer_fencing_token", None)
                result[payload["group_id"]] = payload
        return result

    def reconcile_open_group(self, group_id: str, *, evidence_ref: str) -> None:
        if not evidence_ref or not evidence_ref.strip():
            raise ValueError("S9_HUMAN_RECONCILIATION_EVIDENCE_REQUIRED")
        if group_id not in self.active_reservations():
            raise ValueError("S9_DURABLE_OPEN_GROUP_NOT_RESERVED")
        self._append("OPEN_GROUP_RECONCILED", group_id, {"evidence_ref": evidence_ref.strip()})
        self.recovery_required = True

    def reconcile(self, group_id: str, *, evidence_ref: str) -> None:
        if not evidence_ref or not evidence_ref.strip():
            raise ValueError("S9_HUMAN_RECONCILIATION_EVIDENCE_REQUIRED")
        state = self._state()
        if group_id not in state["reservations"] and not any(
            key[0] == group_id for key in state["retries"]
        ):
            raise ValueError("S9_DURABLE_GROUP_NOT_PENDING")
        self._append("HUMAN_RECONCILED", group_id, {"evidence_ref": evidence_ref.strip()})
        state = self._state()
        self.recovery_required = bool(state["reservations"] or state["retries"])


