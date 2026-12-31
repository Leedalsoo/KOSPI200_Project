"""Durable, hash-chained checkpoints for one validation-only portfolio Runtime."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_SCHEMA_VERSION = 1
_REQUIRED_SECTIONS = frozenset({
    "account_state", "vssf_state", "bridge_state", "strategy_states",
    "adapter_states", "market_state", "runtime_context", "replay_cursor",
    "execution_watermarks", "durable_store_manifest",
})
_REQUIRED_STRATEGIES = frozenset({
    "TRACK1_TAIL_DEFENSE", "track2_asymmetric_trap", "Strategy_3_StatArb",
    "track4_gamma_scalping", "track5_gap_divergence", "track6_daily_tail_insurance",
    "track7_volatility_skew_weekly_insurance", "track8_macro_regime_monthly_strangle",
    "track9_event_overnight_insurance",
})


@dataclass(frozen=True)
class PortfolioRuntimeCheckpointIdentity:
    run_id: str
    runtime_id: str
    account_id: str
    option_master_sha256: str
    source_manifest_sha256: str
    scenario_id: str
    risk_policy_id: str
    margin_cap: str
    seed: str

    def __post_init__(self) -> None:
        for name in ("run_id", "runtime_id", "account_id", "scenario_id", "risk_policy_id", "margin_cap", "seed"):
            if not str(getattr(self, name) or "").strip():
                raise ValueError("PORTFOLIO_CHECKPOINT_IDENTITY_REQUIRED")
        if not self.run_id.startswith(("A23-STAGE13-", "SYNTHETIC:", "VALIDATION_ONLY:")):
            raise ValueError("PORTFOLIO_CHECKPOINT_VALIDATION_RUN_REQUIRED")
        for name in ("option_master_sha256", "source_manifest_sha256"):
            value = getattr(self, name)
            if len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value.lower()):
                raise ValueError("PORTFOLIO_CHECKPOINT_SOURCE_HASH_INVALID")

    def as_dict(self) -> dict[str, str]:
        return {
            "run_id": self.run_id, "runtime_id": self.runtime_id,
            "account_id": self.account_id, "option_master_sha256": self.option_master_sha256,
            "source_manifest_sha256": self.source_manifest_sha256, "scenario_id": self.scenario_id,
            "risk_policy_id": self.risk_policy_id, "margin_cap": self.margin_cap, "seed": self.seed,
        }


@dataclass(frozen=True)
class PortfolioRuntimeCheckpoint:
    checkpoint_id: str
    revision: int
    batch_index: int
    timestamp: str
    previous_checkpoint_id: str | None
    previous_sha256: str | None
    payload_sha256: str
    identity: PortfolioRuntimeCheckpointIdentity
    state: dict[str, Any]


class SqliteValidationOnlyPortfolioRuntimeCheckpointStore:
    """Append-only SQLite checkpoint chain; payloads are pre-encoded JSON values."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS portfolio_runtime_checkpoint (
                checkpoint_id TEXT PRIMARY KEY,
                run_id TEXT NOT NULL,
                revision INTEGER NOT NULL,
                batch_index INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                previous_checkpoint_id TEXT,
                previous_sha256 TEXT,
                payload_json TEXT NOT NULL,
                payload_sha256 TEXT NOT NULL,
                UNIQUE(run_id, revision),
                UNIQUE(run_id, batch_index)
            )""")
            connection.execute("CREATE INDEX IF NOT EXISTS idx_portfolio_checkpoint_latest ON portfolio_runtime_checkpoint(run_id, revision DESC)")

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=30)
        try:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("PRAGMA foreign_keys=ON")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _canonical_json(value: Any) -> str:
        try:
            return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise ValueError("PORTFOLIO_CHECKPOINT_PAYLOAD_NOT_CANONICAL_JSON") from exc

    @staticmethod
    def _validate_state(state: Mapping[str, Any]) -> None:
        if not isinstance(state, Mapping) or not _REQUIRED_SECTIONS.issubset(state):
            raise ValueError("PORTFOLIO_CHECKPOINT_STATE_INCOMPLETE")
        strategies = state.get("strategy_states")
        if not isinstance(strategies, Mapping) or set(strategies) != _REQUIRED_STRATEGIES:
            raise ValueError("PORTFOLIO_CHECKPOINT_NINE_STRATEGY_STATES_REQUIRED")
        for name in ("account_state", "vssf_state", "bridge_state", "adapter_states", "market_state",
                     "runtime_context", "replay_cursor", "execution_watermarks", "durable_store_manifest"):
            if not isinstance(state.get(name), Mapping):
                raise ValueError(f"PORTFOLIO_CHECKPOINT_SECTION_INVALID:{name}")
        account = state["account_state"]
        if not {"balances", "positions", "ledger_transactions", "fees"}.issubset(account):
            raise ValueError("PORTFOLIO_CHECKPOINT_ACCOUNT_STATE_INCOMPLETE")
        vssf = state["vssf_state"]
        if not {"execution_reports", "execution_sequence", "order_books", "pending_orders", "market_time"}.issubset(vssf):
            raise ValueError("PORTFOLIO_CHECKPOINT_VSSF_STATE_INCOMPLETE")
        bridge = state["bridge_state"]
        if not {"groups", "group_plans", "position_groups", "position_lots", "fee_ledger", "pending_legs",
                "execution_legs", "provenance", "applied_execution_fingerprints", "retry_state"}.issubset(bridge):
            raise ValueError("PORTFOLIO_CHECKPOINT_BRIDGE_STATE_INCOMPLETE")
        cursor = state["replay_cursor"]
        next_batch = cursor.get("next_batch_index")
        if isinstance(next_batch, bool) or not isinstance(next_batch, int) or next_batch < 0:
            raise ValueError("PORTFOLIO_CHECKPOINT_REPLAY_CURSOR_INVALID")

    def save(
        self, *, identity: PortfolioRuntimeCheckpointIdentity, batch_index: int,
        timestamp: str, state: Mapping[str, Any],
    ) -> PortfolioRuntimeCheckpoint:
        if isinstance(batch_index, bool) or not isinstance(batch_index, int) or batch_index <= 0:
            raise ValueError("PORTFOLIO_CHECKPOINT_BATCH_INDEX_INVALID")
        if not isinstance(timestamp, str) or not timestamp.strip():
            raise ValueError("PORTFOLIO_CHECKPOINT_TIMESTAMP_REQUIRED")
        self._validate_state(state)
        runtime_context = state["runtime_context"]
        if runtime_context.get("identity") != identity.as_dict():
            raise ValueError("PORTFOLIO_CHECKPOINT_RUNTIME_IDENTITY_MISMATCH")
        if state["replay_cursor"].get("next_batch_index") != batch_index:
            raise ValueError("PORTFOLIO_CHECKPOINT_CURSOR_BATCH_MISMATCH")
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            latest = connection.execute(
                "SELECT checkpoint_id, revision, batch_index, payload_sha256 FROM portfolio_runtime_checkpoint WHERE run_id=? ORDER BY revision DESC LIMIT 1",
                (identity.run_id,),
            ).fetchone()
            previous_id = str(latest[0]) if latest else None
            previous_hash = str(latest[3]) if latest else None
            revision = int(latest[1]) + 1 if latest else 1
            if latest and batch_index <= int(latest[2]):
                raise ValueError("PORTFOLIO_CHECKPOINT_BATCH_NOT_ADVANCING")
            checkpoint_id = f"{identity.run_id}:B{batch_index:08d}:R{revision:04d}"
            body_data = {
                "schema_version": _SCHEMA_VERSION, "checkpoint_id": checkpoint_id,
                "revision": revision, "batch_index": batch_index, "timestamp": timestamp,
                "previous_checkpoint_id": previous_id, "previous_sha256": previous_hash,
                "identity": identity.as_dict(), "state": dict(state),
            }
            body = self._canonical_json(body_data)
            digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
            connection.execute(
                "INSERT INTO portfolio_runtime_checkpoint VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (checkpoint_id, identity.run_id, revision, batch_index, timestamp,
                 previous_id, previous_hash, body, digest),
            )
        return PortfolioRuntimeCheckpoint(checkpoint_id, revision, batch_index, timestamp,
                                          previous_id, previous_hash, digest, identity, dict(state))

    def load_latest(self, identity: PortfolioRuntimeCheckpointIdentity) -> PortfolioRuntimeCheckpoint | None:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT checkpoint_id, revision, batch_index, timestamp, previous_checkpoint_id, previous_sha256, payload_json, payload_sha256 FROM portfolio_runtime_checkpoint WHERE run_id=? ORDER BY revision ASC",
                (identity.run_id,),
            ).fetchall()
        if not rows:
            return None
        previous_id = previous_hash = None
        latest: PortfolioRuntimeCheckpoint | None = None
        for expected_revision, row in enumerate(rows, start=1):
            checkpoint_id, revision, batch_index, timestamp, prior_id, prior_hash, body, digest = row
            if revision != expected_revision or prior_id != previous_id or prior_hash != previous_hash:
                raise ValueError("PORTFOLIO_CHECKPOINT_CHAIN_INVALID")
            if hashlib.sha256(body.encode("utf-8")).hexdigest() != digest:
                raise ValueError("PORTFOLIO_CHECKPOINT_INTEGRITY_FAILURE")
            data = json.loads(body)
            if (data.get("schema_version") != _SCHEMA_VERSION or data.get("checkpoint_id") != checkpoint_id
                    or data.get("revision") != revision or data.get("batch_index") != batch_index
                    or data.get("timestamp") != timestamp or data.get("previous_checkpoint_id") != prior_id
                    or data.get("previous_sha256") != prior_hash or data.get("identity") != identity.as_dict()):
                raise ValueError("PORTFOLIO_CHECKPOINT_IDENTITY_OR_ENVELOPE_MISMATCH")
            state = data.get("state")
            self._validate_state(state)
            if state["runtime_context"].get("identity") != identity.as_dict():
                raise ValueError("PORTFOLIO_CHECKPOINT_RUNTIME_IDENTITY_MISMATCH")
            latest = PortfolioRuntimeCheckpoint(checkpoint_id, revision, batch_index, timestamp,
                                                prior_id, prior_hash, digest, identity, state)
            previous_id, previous_hash = checkpoint_id, digest
        return latest

    def checkpoint_count(self, run_id: str) -> int:
        with self._connect() as connection:
            row = connection.execute("SELECT COUNT(*) FROM portfolio_runtime_checkpoint WHERE run_id=?", (run_id,)).fetchone()
        return int(row[0])

    def integrity_check(self) -> str:
        with self._connect() as connection:
            row = connection.execute("PRAGMA integrity_check").fetchone()
        return str(row[0])

    def maintain_sqlite(self) -> None:
        """Flush the checkpoint WAL after a durable commit without deleting history."""
        connection = sqlite3.connect(self.path, timeout=30)
        try:
            result = connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
            if result and int(result[0]) != 0:
                raise RuntimeError("PORTFOLIO_CHECKPOINT_WAL_CHECKPOINT_BUSY")
            connection.execute("PRAGMA optimize")
        finally:
            connection.close()


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def backup_sqlite_store(source_path: str | Path, backup_path: str | Path) -> dict[str, Any]:
    """Create a consistent SQLite online backup and return a verifiable manifest."""
    source = Path(source_path).resolve()
    backup = Path(backup_path).resolve()
    if not source.is_file():
        raise FileNotFoundError("PORTFOLIO_CHECKPOINT_SQLITE_SOURCE_MISSING")
    backup.parent.mkdir(parents=True, exist_ok=True)
    temporary = backup.with_name(backup.name + ".tmp")
    temporary.unlink(missing_ok=True)
    source_connection = sqlite3.connect(f"file:{source.as_posix()}?mode=ro", uri=True, timeout=30)
    backup_connection = sqlite3.connect(temporary, timeout=30)
    try:
        source_connection.backup(backup_connection)
        check = backup_connection.execute("PRAGMA integrity_check").fetchone()
        if not check or str(check[0]).lower() != "ok":
            raise ValueError("PORTFOLIO_CHECKPOINT_SQLITE_BACKUP_INTEGRITY_FAILURE")
        backup_connection.commit()
    finally:
        backup_connection.close()
        source_connection.close()
    os.replace(temporary, backup)
    return {
        "kind": "sqlite", "source_path": str(source), "backup_path": str(backup),
        "sha256": _file_sha256(backup), "size_bytes": backup.stat().st_size,
        "integrity_check": "ok",
    }


def restore_sqlite_store(manifest: Mapping[str, Any]) -> None:
    """Verify and atomically restore a SQLite backup before reopening its store."""
    if manifest.get("kind") != "sqlite":
        raise ValueError("PORTFOLIO_CHECKPOINT_SQLITE_MANIFEST_INVALID")
    backup = Path(str(manifest.get("backup_path", ""))).resolve()
    destination = Path(str(manifest.get("source_path", ""))).resolve()
    if not backup.is_file() or _file_sha256(backup) != manifest.get("sha256"):
        raise ValueError("PORTFOLIO_CHECKPOINT_SQLITE_BACKUP_HASH_MISMATCH")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".restore.tmp")
    shutil.copy2(backup, temporary)
    check_connection = sqlite3.connect(temporary, timeout=30)
    try:
        check = check_connection.execute("PRAGMA integrity_check").fetchone()
        if not check or str(check[0]).lower() != "ok":
            raise ValueError("PORTFOLIO_CHECKPOINT_SQLITE_RESTORE_INTEGRITY_FAILURE")
    finally:
        check_connection.close()
    Path(str(destination) + "-wal").unlink(missing_ok=True)
    Path(str(destination) + "-shm").unlink(missing_ok=True)
    os.replace(temporary, destination)


def backup_directory_store(source_path: str | Path, backup_path: str | Path) -> dict[str, Any]:
    """Snapshot an append-only file store, excluding transient lock files."""
    source = Path(source_path).resolve()
    backup = Path(backup_path).resolve()
    if not source.is_dir():
        raise FileNotFoundError("PORTFOLIO_CHECKPOINT_DIRECTORY_SOURCE_MISSING")
    temporary = backup.with_name(backup.name + ".tmp")
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    entries: list[dict[str, Any]] = []
    for item in sorted(source.rglob("*")):
        if item.is_symlink():
            raise ValueError("PORTFOLIO_CHECKPOINT_DIRECTORY_SYMLINK_NOT_ALLOWED")
        if not item.is_file() or item.name.endswith(".lock"):
            continue
        relative = item.relative_to(source)
        target = temporary / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        entries.append({"relative_path": relative.as_posix(), "sha256": _file_sha256(target), "size_bytes": target.stat().st_size})
    tree_body = SqliteValidationOnlyPortfolioRuntimeCheckpointStore._canonical_json(entries)
    tree_hash = hashlib.sha256(tree_body.encode("utf-8")).hexdigest()
    if backup.exists():
        old = backup.with_name(backup.name + ".old")
        if old.exists():
            shutil.rmtree(old)
        os.replace(backup, old)
        os.replace(temporary, backup)
        shutil.rmtree(old)
    else:
        os.replace(temporary, backup)
    return {"kind": "directory", "source_path": str(source), "backup_path": str(backup), "files": entries, "tree_sha256": tree_hash}


def restore_directory_store(manifest: Mapping[str, Any]) -> None:
    """Verify a file-store snapshot and atomically replace its destination tree."""
    if manifest.get("kind") != "directory" or not isinstance(manifest.get("files"), list):
        raise ValueError("PORTFOLIO_CHECKPOINT_DIRECTORY_MANIFEST_INVALID")
    backup = Path(str(manifest.get("backup_path", ""))).resolve()
    destination = Path(str(manifest.get("source_path", ""))).resolve()
    entries = manifest["files"]
    tree_body = SqliteValidationOnlyPortfolioRuntimeCheckpointStore._canonical_json(entries)
    if hashlib.sha256(tree_body.encode("utf-8")).hexdigest() != manifest.get("tree_sha256"):
        raise ValueError("PORTFOLIO_CHECKPOINT_DIRECTORY_MANIFEST_HASH_MISMATCH")
    temporary = destination.with_name(destination.name + ".restore.tmp")
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        relative = Path(str(entry["relative_path"]))
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("PORTFOLIO_CHECKPOINT_DIRECTORY_RELATIVE_PATH_INVALID")
        source = backup / relative
        if not source.is_file() or source.is_symlink() or _file_sha256(source) != entry.get("sha256"):
            raise ValueError("PORTFOLIO_CHECKPOINT_DIRECTORY_FILE_HASH_MISMATCH")
        target = temporary / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    if destination.exists():
        old = destination.with_name(destination.name + ".restore.old")
        if old.exists():
            shutil.rmtree(old)
        os.replace(destination, old)
        os.replace(temporary, destination)
        shutil.rmtree(old)
    else:
        os.replace(temporary, destination)


class ValidationOnlyPortfolioRuntimeCheckpointCoordinator:
    """Coordinate 250-batch full-portfolio checkpoints and ordered store restore."""

    def __init__(self, *, store: SqliteValidationOnlyPortfolioRuntimeCheckpointStore,
                 snapshot_adapter: Any, interval_batches: int = 250) -> None:
        if not isinstance(store, SqliteValidationOnlyPortfolioRuntimeCheckpointStore):
            raise TypeError("PORTFOLIO_CHECKPOINT_STORE_REQUIRED")
        if snapshot_adapter is None or isinstance(interval_batches, bool) or interval_batches < 1:
            raise ValueError("PORTFOLIO_CHECKPOINT_COORDINATOR_CONFIGURATION_INVALID")
        self.store = store
        self.snapshot_adapter = snapshot_adapter
        self.interval_batches = int(interval_batches)

    def checkpoint_if_due(
        self, *, completed_batch_index: int, timestamp: str,
        snapshot_context: Mapping[str, Any],
        durable_store_specs: Mapping[str, Mapping[str, Any]],
    ) -> PortfolioRuntimeCheckpoint | None:
        if isinstance(completed_batch_index, bool) or not isinstance(completed_batch_index, int) or completed_batch_index < 1:
            raise ValueError("PORTFOLIO_CHECKPOINT_COMPLETED_BATCH_INVALID")
        if completed_batch_index % self.interval_batches:
            return None
        if not isinstance(snapshot_context, Mapping) or not isinstance(durable_store_specs, Mapping):
            raise TypeError("PORTFOLIO_CHECKPOINT_COORDINATOR_CONTEXT_INVALID")
        identity = snapshot_context.get("identity")
        if not isinstance(identity, PortfolioRuntimeCheckpointIdentity):
            raise ValueError("PORTFOLIO_CHECKPOINT_COORDINATOR_IDENTITY_REQUIRED")
        manifests: dict[str, Any] = {}
        for name, spec in sorted(durable_store_specs.items()):
            if not isinstance(name, str) or not name.strip() or not isinstance(spec, Mapping):
                raise ValueError("PORTFOLIO_CHECKPOINT_DURABLE_STORE_SPEC_INVALID")
            kind = spec.get("kind")
            source_path = spec.get("source_path")
            raw_backup_path = spec.get("backup_path")
            if not raw_backup_path:
                raise ValueError("PORTFOLIO_CHECKPOINT_DURABLE_STORE_SPEC_INVALID")
            base_backup_path = Path(raw_backup_path)
            # Each checkpoint owns immutable durable-store backup paths so a
            # later checkpoint cannot overwrite the previous recovery point.
            if kind == "sqlite":
                backup_path = base_backup_path.with_name(
                    f"{base_backup_path.stem}.B{completed_batch_index:08d}{base_backup_path.suffix}"
                )
                manifest = backup_sqlite_store(source_path, backup_path)
            elif kind == "directory":
                backup_path = base_backup_path.with_name(
                    f"{base_backup_path.name}.B{completed_batch_index:08d}"
                )
                manifest = backup_directory_store(source_path, backup_path)
            else:
                raise ValueError("PORTFOLIO_CHECKPOINT_DURABLE_STORE_KIND_UNSUPPORTED")
            manifests[name] = manifest
        context = dict(snapshot_context)
        context["replay_cursor"] = {
            **dict(context.get("replay_cursor", {})),
            "next_batch_index": completed_batch_index + 1,
        }
        state = self.snapshot_adapter.snapshot(
            **context, durable_store_manifest=manifests,
        )
        checkpoint = self.store.save(
            identity=identity, batch_index=completed_batch_index + 1,
            timestamp=timestamp, state=state,
        )
        self.store.maintain_sqlite()
        return checkpoint

    def load_latest(self, identity: PortfolioRuntimeCheckpointIdentity) -> PortfolioRuntimeCheckpoint | None:
        return self.store.load_latest(identity)

    @staticmethod
    def restore_durable_stores(checkpoint: PortfolioRuntimeCheckpoint) -> None:
        """Restore external stores before constructing adapters that open them."""
        manifests = checkpoint.state.get("durable_store_manifest")
        if not isinstance(manifests, Mapping):
            raise ValueError("PORTFOLIO_CHECKPOINT_DURABLE_STORE_MANIFEST_INVALID")
        for _name, manifest in sorted(manifests.items()):
            if not isinstance(manifest, Mapping):
                raise ValueError("PORTFOLIO_CHECKPOINT_DURABLE_STORE_MANIFEST_INVALID")
            kind = manifest.get("kind")
            if kind == "sqlite":
                restore_sqlite_store(manifest)
            elif kind == "directory":
                restore_directory_store(manifest)
            else:
                raise ValueError("PORTFOLIO_CHECKPOINT_DURABLE_STORE_KIND_UNSUPPORTED")

    def restore_runtime(
        self, checkpoint: PortfolioRuntimeCheckpoint, *,
        runtime: Any, bridge: Any, market: Any, synthetic_sources: Any,
        strategy_registry: Any, orchestrator: Any,
    ) -> dict[str, Any]:
        if not isinstance(checkpoint, PortfolioRuntimeCheckpoint):
            raise TypeError("PORTFOLIO_CHECKPOINT_OBJECT_REQUIRED")
        return self.snapshot_adapter.restore(
            state=checkpoint.state, runtime=runtime, bridge=bridge, market=market,
            synthetic_sources=synthetic_sources, strategy_registry=strategy_registry,
            orchestrator=orchestrator, identity=checkpoint.identity,
        )
