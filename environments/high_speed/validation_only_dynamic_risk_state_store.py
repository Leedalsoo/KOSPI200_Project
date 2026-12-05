from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import date, datetime
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class PersistedAccountRiskState:
    period_day: str
    period_week: str
    daily_realized_loss_krw: int
    weekly_realized_loss_krw: int
    peak_equity_krw: int
    drawdown_stop_latched: bool
    stop_reason: str | None

    def __post_init__(self) -> None:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", self.period_day) is None:
            raise ValueError("A12_RISK_STATE_DAY_INVALID")
        if re.fullmatch(r"\d{4}-W\d{2}", self.period_week) is None:
            raise ValueError("A12_RISK_STATE_WEEK_INVALID")
        try:
            day = date.fromisoformat(self.period_day)
        except ValueError as exc:
            raise ValueError("A12_RISK_STATE_DAY_INVALID") from exc
        try:
            declared_year, declared_week = int(self.period_week[:4]), int(self.period_week[6:])
            date.fromisocalendar(declared_year, declared_week, 1)
        except ValueError as exc:
            raise ValueError("A12_RISK_STATE_WEEK_INVALID") from exc
        week_year, week_number, _ = day.isocalendar()
        if (week_year, week_number) != (declared_year, declared_week):
            raise ValueError("A12_RISK_STATE_PERIOD_WEEK_MISMATCH")
        for name in ("daily_realized_loss_krw", "weekly_realized_loss_krw", "peak_equity_krw"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"A12_RISK_STATE_{name.upper()}_INVALID")
        if self.peak_equity_krw == 0:
            raise ValueError("A12_RISK_STATE_PEAK_EQUITY_INVALID")
        if not isinstance(self.drawdown_stop_latched, bool):
            raise ValueError("A12_RISK_STATE_LATCH_INVALID")
        if self.drawdown_stop_latched and not (self.stop_reason and self.stop_reason.strip()):
            raise ValueError("A12_RISK_STATE_STOP_REASON_REQUIRED")
        if not self.drawdown_stop_latched and self.stop_reason is not None:
            raise ValueError("A12_RISK_STATE_STOP_REASON_UNEXPECTED")


class SqliteValidationOnlyAccountRiskStateStore:
    """Durable monotonic risk counters and an append-only drawdown stop latch."""

    TABLE = "a12_validation_only_account_risk_state"

    def __init__(
        self, path: str | Path, *, current_day_provider: Callable[[], date] | None = None,
    ) -> None:
        self.path = Path(path)
        self._current_day_provider = current_day_provider or (lambda: datetime.now(ZoneInfo("Asia/Seoul")).date())
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path, timeout=10) as db:
            db.execute(
                f"CREATE TABLE IF NOT EXISTS {self.TABLE} ("
                "singleton INTEGER PRIMARY KEY CHECK(singleton=1), "
                "payload TEXT NOT NULL, payload_sha256 TEXT NOT NULL)"
            )
        self._state = self.load()

    @staticmethod
    def _encode(state: PersistedAccountRiskState) -> tuple[str, str]:
        payload = json.dumps(asdict(state), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return payload, hashlib.sha256(payload.encode("utf-8")).hexdigest()

    @property
    def entry_blocked(self) -> bool:
        return self._state is None or self._state.drawdown_stop_latched is True

    def load(self) -> PersistedAccountRiskState | None:
        self._state = None
        with sqlite3.connect(self.path, timeout=10) as db:
            row = db.execute(
                f"SELECT payload, payload_sha256 FROM {self.TABLE} WHERE singleton=1"
            ).fetchone()
        if row is None:
            return None
        payload, digest = str(row[0]), str(row[1])
        if hashlib.sha256(payload.encode("utf-8")).hexdigest() != digest:
            raise RuntimeError("A12_RISK_STATE_CHECKSUM_MISMATCH")
        values = json.loads(payload)
        if not isinstance(values, dict):
            raise RuntimeError("A12_RISK_STATE_PAYLOAD_INVALID")
        state = PersistedAccountRiskState(**values)
        if date.fromisoformat(state.period_day) > self._current_day_provider():
            raise RuntimeError("A12_RISK_STATE_PERIOD_IN_FUTURE")
        self._state = state
        return state

    def save(self, state: PersistedAccountRiskState) -> PersistedAccountRiskState:
        if not isinstance(state, PersistedAccountRiskState):
            raise TypeError("A12_RISK_STATE_TYPE_REQUIRED")
        if date.fromisoformat(state.period_day) > self._current_day_provider():
            raise ValueError("A12_RISK_STATE_PERIOD_IN_FUTURE")
        self._state = None
        payload, digest = self._encode(state)
        with sqlite3.connect(self.path, timeout=10, isolation_level=None) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                f"SELECT payload, payload_sha256 FROM {self.TABLE} WHERE singleton=1"
            ).fetchone()
            previous = None
            if row is not None:
                previous_payload, previous_digest = str(row[0]), str(row[1])
                if hashlib.sha256(previous_payload.encode("utf-8")).hexdigest() != previous_digest:
                    raise RuntimeError("A12_RISK_STATE_CHECKSUM_MISMATCH")
                previous_values = json.loads(previous_payload)
                previous = PersistedAccountRiskState(**previous_values)
                if date.fromisoformat(state.period_day) < date.fromisoformat(previous.period_day):
                    raise ValueError("A12_RISK_STATE_PERIOD_REGRESSION")
                if state.peak_equity_krw < previous.peak_equity_krw:
                    raise ValueError("A12_RISK_STATE_PEAK_EQUITY_REGRESSION")
                if state.period_day == previous.period_day and state.daily_realized_loss_krw < previous.daily_realized_loss_krw:
                    raise ValueError("A12_RISK_STATE_LOSS_REGRESSION")
                if state.period_week == previous.period_week and state.weekly_realized_loss_krw < previous.weekly_realized_loss_krw:
                    raise ValueError("A12_RISK_STATE_LOSS_REGRESSION")
                if previous.drawdown_stop_latched and not state.drawdown_stop_latched:
                    raise ValueError("A12_RISK_STATE_STOP_LATCH_CANNOT_CLEAR")
                if previous.drawdown_stop_latched and state.stop_reason != previous.stop_reason:
                    raise ValueError("A12_RISK_STATE_STOP_REASON_IMMUTABLE")
            db.execute(
                f"INSERT INTO {self.TABLE}(singleton,payload,payload_sha256) VALUES(1,?,?) "
                "ON CONFLICT(singleton) DO UPDATE SET payload=excluded.payload, payload_sha256=excluded.payload_sha256",
                (payload, digest),
            )
            db.execute("COMMIT")
        self._state = state
        return state
