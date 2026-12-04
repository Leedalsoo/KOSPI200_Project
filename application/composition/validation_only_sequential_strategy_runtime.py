from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Iterable
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path

from application.composition.strategy_runtime_admission_lock import (
    StrategyRuntimeAdmissionLease,
    acquire_strategy_runtime_admission_lock,
)

S6_STRATEGY_KEY = ("track6_daily_tail_insurance", "1.0")
S9_STRATEGY_KEY = ("track9_event_overnight_insurance", "3.0")


class SequentialStrategyTransitionError(RuntimeError):
    """Raised when a sequential strategy handoff lacks complete flat evidence."""


@dataclass(frozen=True)
class SequentialStrategyFlatnessEvidence:
    strategy_id: str
    lifecycle_status: str
    open_position_count: int
    pending_order_count: int
    unresolved_multi_leg_count: int
    unresolved_reservation_count: int
    position_snapshot_complete: bool
    orders_reconciled: bool
    provenance: str

    @property
    def is_flat(self) -> bool:
        counts = (
            self.open_position_count,
            self.pending_order_count,
            self.unresolved_multi_leg_count,
            self.unresolved_reservation_count,
        )
        return (
            self.strategy_id in {S6_STRATEGY_KEY[0], S9_STRATEGY_KEY[0]}
            and self.lifecycle_status in {
                "FLAT_CONFIRMED",
                "ENTRY_WINDOW_CLOSED",
                "OVERNIGHT_INSURANCE_CLOSED",
            }
            and all(isinstance(value, int) and not isinstance(value, bool) and value == 0 for value in counts)
            and self.position_snapshot_complete is True
            and self.orders_reconciled is True
            and self.provenance == "SYNTHETIC_VALIDATION_ONLY"
        )


@dataclass(frozen=True)
class SequentialStrategyAllocatorSnapshot:
    run_id: str
    active_strategy_id: str | None
    completed_strategy_ids: tuple[str, ...]
    s9_validation_enabled: bool
    reason: str | None
    version: int


def build_s9_sequential_flatness_evidence(
    *,
    strategy: object,
    account_positions: object,
    open_lots: Iterable[object],
    pending_order_ids: Iterable[object],
    pending_multi_leg_count: int,
    durable_state_store: object,
) -> SequentialStrategyFlatnessEvidence | None:
    """Build fail-closed S9 flatness evidence from synthetic Runtime projections."""
    if not hasattr(account_positions, "items"):
        return None
    try:
        open_account_positions = 0
        for position in account_positions.values():
            quantity = getattr(position, "quantity", getattr(position, "qty", position))
            if isinstance(quantity, bool):
                return None
            normalized = int(quantity or 0)
            if normalized != 0:
                open_account_positions += 1
        lots = tuple(open_lots)
        pending_ids = tuple(pending_order_ids)
        pending_legs = int(pending_multi_leg_count)
        if pending_legs < 0:
            return None
        for lot in lots:
            remaining = getattr(lot, "remaining_quantity", None)
            if isinstance(remaining, bool) or remaining is None or int(remaining) <= 0:
                return None
        store = durable_state_store
        reservations = store.active_reservations()
        retries = store.pending_retries()
        pending_run_ids = store.pending_run_ids()
        lifecycle = getattr(getattr(strategy, "state", None), "state", None)
        lifecycle_status = str(getattr(lifecycle, "value", lifecycle) or "")
        recovery_required = bool(getattr(store, "recovery_required", True))
    except (AttributeError, TypeError, ValueError, OverflowError):
        return None
    evidence = SequentialStrategyFlatnessEvidence(
        strategy_id=S9_STRATEGY_KEY[0],
        lifecycle_status=lifecycle_status,
        open_position_count=open_account_positions + len(lots),
        pending_order_count=len(pending_ids) + len(retries),
        unresolved_multi_leg_count=pending_legs,
        unresolved_reservation_count=len(reservations),
        position_snapshot_complete=True,
        orders_reconciled=(not pending_ids and not retries and not pending_run_ids and not recovery_required),
        provenance="SYNTHETIC_VALIDATION_ONLY",
    )
    return evidence if evidence.is_flat else None


class SqliteSequentialStrategyAllocatorStateStore:
    """Checksummed SQLite state for validation-only sequential strategy selection."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).expanduser().resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS sequential_allocator_state (
                    run_id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    state_sha256 TEXT NOT NULL
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        db.execute("PRAGMA busy_timeout=30000")
        return db

    @staticmethod
    def _encode(snapshot: SequentialStrategyAllocatorSnapshot) -> str:
        return json.dumps(asdict(snapshot), sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @staticmethod
    def _digest(encoded: str) -> str:
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def load(self, run_id: str) -> SequentialStrategyAllocatorSnapshot | None:
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT state_json,state_sha256 FROM sequential_allocator_state WHERE run_id=?",
                (run_id,),
            ).fetchone()
        if row is None:
            return None
        encoded, stored_digest = row
        if self._digest(encoded) != stored_digest:
            raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_STATE_CHECKSUM_INVALID")
        payload = json.loads(encoded)
        return SequentialStrategyAllocatorSnapshot(
            run_id=str(payload["run_id"]),
            active_strategy_id=(str(payload["active_strategy_id"]) if payload.get("active_strategy_id") else None),
            completed_strategy_ids=tuple(str(item) for item in payload.get("completed_strategy_ids", ())),
            s9_validation_enabled=bool(payload["s9_validation_enabled"]),
            reason=(str(payload["reason"]) if payload.get("reason") else None),
            version=int(payload["version"]),
        )

    def create(self, snapshot: SequentialStrategyAllocatorSnapshot) -> None:
        encoded = self._encode(snapshot)
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                existing = db.execute(
                    "SELECT 1 FROM sequential_allocator_state WHERE run_id=?",
                    (snapshot.run_id,),
                ).fetchone()
                if existing is not None:
                    raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_STATE_ALREADY_EXISTS")
                db.execute(
                    "INSERT INTO sequential_allocator_state(run_id,state_json,state_sha256) VALUES(?,?,?)",
                    (snapshot.run_id, encoded, self._digest(encoded)),
                )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise

    def save(self, snapshot: SequentialStrategyAllocatorSnapshot, *, expected_version: int) -> None:
        encoded = self._encode(snapshot)
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                row = db.execute(
                    "SELECT state_json FROM sequential_allocator_state WHERE run_id=?",
                    (snapshot.run_id,),
                ).fetchone()
                if row is None:
                    raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_STATE_MISSING")
                current = json.loads(row[0])
                if int(current.get("version", -1)) != expected_version:
                    raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_STALE_VERSION")
                db.execute(
                    "UPDATE sequential_allocator_state SET state_json=?,state_sha256=? WHERE run_id=?",
                    (encoded, self._digest(encoded), snapshot.run_id),
                )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise


class ValidationOnlySequentialStrategyRuntimeAdapter:
    """Select exactly one S6/S9 strategy and hold the shared OS runtime lease."""

    validation_only = True
    order_submission_enabled = False

    def __init__(
        self,
        *,
        run_id: str,
        state_store: SqliteSequentialStrategyAllocatorStateStore,
        lock_path: str | Path,
        s9_validation_enabled: bool = False,
    ) -> None:
        self.run_id = str(run_id or "").strip()
        if not self.run_id:
            raise ValueError("SEQUENTIAL_ALLOCATOR_RUN_ID_REQUIRED")
        if not isinstance(s9_validation_enabled, bool):
            raise TypeError("S9_VALIDATION_ENABLE_FLAG_MUST_BE_BOOLEAN")
        self.state_store = state_store
        self._lease: StrategyRuntimeAdmissionLease = acquire_strategy_runtime_admission_lock(
            lock_path,
            strategy_id="A11_S6_S9_SEQUENTIAL",
            instance_id=self.run_id,
        )
        try:
            existing = state_store.load(self.run_id)
            if existing is None:
                self._snapshot = SequentialStrategyAllocatorSnapshot(
                    run_id=self.run_id,
                    active_strategy_id=S6_STRATEGY_KEY[0],
                    completed_strategy_ids=(),
                    s9_validation_enabled=s9_validation_enabled,
                    reason="S6_FIRST",
                    version=1,
                )
                state_store.create(self._snapshot)
            else:
                if existing.s9_validation_enabled != s9_validation_enabled:
                    raise SequentialStrategyTransitionError("S9_VALIDATION_POLICY_CHANGED")
                self._snapshot = existing
        except Exception:
            self._lease.close()
            raise

    @property
    def s9_validation_enabled(self) -> bool:
        return self._snapshot.s9_validation_enabled

    @property
    def active_strategy_id(self) -> str | None:
        return self._snapshot.active_strategy_id

    def snapshot(self) -> SequentialStrategyAllocatorSnapshot:
        return self._snapshot

    def selected_strategy_keys(self, available_keys: Iterable[tuple[str, str]]) -> tuple[tuple[str, str], ...]:
        available = tuple((str(key[0]), str(key[1])) for key in available_keys)
        active = self._snapshot.active_strategy_id
        if active is None:
            return ()
        expected = S6_STRATEGY_KEY if active == S6_STRATEGY_KEY[0] else S9_STRATEGY_KEY if active == S9_STRATEGY_KEY[0] else None
        if expected is None:
            raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_ACTIVE_STRATEGY_INVALID")
        # A staged replay may contain only the currently active strategy. If it
        # contains the next strategy too early, return no strategy rather than
        # permitting out-of-order execution.
        return (expected,) if expected in available else ()

    def confirm_flat(self, evidence: SequentialStrategyFlatnessEvidence) -> SequentialStrategyAllocatorSnapshot:
        active = self._snapshot.active_strategy_id
        if active is None or evidence.strategy_id != active:
            raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_ACTIVE_STRATEGY_MISMATCH")
        if not evidence.is_flat:
            raise SequentialStrategyTransitionError("SEQUENTIAL_ALLOCATOR_FLAT_EVIDENCE_INCOMPLETE")
        completed = self._snapshot.completed_strategy_ids + (active,)
        if active == S6_STRATEGY_KEY[0] and self._snapshot.s9_validation_enabled:
            next_strategy = S9_STRATEGY_KEY[0]
            reason = "S6_FLAT_CONFIRMED_S9_VALIDATION_NEXT"
        elif active == S6_STRATEGY_KEY[0]:
            next_strategy = None
            reason = "S9_NOT_APPROVED_OR_ENABLED"
        else:
            next_strategy = None
            reason = "SEQUENTIAL_PLAN_COMPLETE"
        updated = SequentialStrategyAllocatorSnapshot(
            run_id=self.run_id,
            active_strategy_id=next_strategy,
            completed_strategy_ids=completed,
            s9_validation_enabled=self._snapshot.s9_validation_enabled,
            reason=reason,
            version=self._snapshot.version + 1,
        )
        self.state_store.save(updated, expected_version=self._snapshot.version)
        self._snapshot = updated
        return updated

    def close(self) -> None:
        self._lease.close()
