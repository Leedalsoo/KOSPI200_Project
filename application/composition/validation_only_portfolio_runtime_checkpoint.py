"""Durable, hash-chained checkpoints for one validation-only portfolio Runtime."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping


_SCHEMA_VERSION = 1
_REQUIRED_SECTIONS = frozenset({
    "account_state", "vssf_state", "bridge_state", "strategy_states",
    "adapter_states", "market_state", "runtime_context", "replay_cursor",
    "execution_watermarks", "durable_store_manifest",
})
_REQUIRED_STRATEGIES = frozenset({
    "track1_tail_defense", "track2_asymmetric_trap", "Strategy_3_StatArb",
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
