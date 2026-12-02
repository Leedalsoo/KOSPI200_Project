from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any, ClassVar


class Track6ValidationOutboxError(RuntimeError):
    """Fail-closed error raised by the validation-only S6 intent journal."""


class Track6ValidationOutboxStore:
    """Append-only, hash-chained S6 validation-only outbound intent journal.

    This records intent before the Virtual broker submit call and the applied
    Virtual execution result after the StrategyHub callback. It is not a live
    broker outbox and does not establish provider idempotency or broker ACK.
    """

    _TERMINAL_STATUSES: ClassVar[frozenset[str]] = frozenset({"FILLED", "REJECTED", "FAILED", "CANCELLED", "EXPIRED"})

    def __init__(self, root: str | Path, *, run_id: str) -> None:
        normalized = str(run_id or "").strip()
        if not normalized or not re.fullmatch(r"[A-Za-z0-9_.-]+", normalized):
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_RUN_ID_INVALID")
        self.root = Path(root)
        self.run_id = normalized
        self.path = self.root / f"{normalized}.jsonl"

    @staticmethod
    def _canonical(value: dict[str, Any]) -> bytes:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    @staticmethod
    def _text(value: Any) -> str | None:
        if value is None:
            return None
        raw = getattr(value, "value", value)
        return str(raw)

    @classmethod
    def _command_payload(cls, command: Any) -> dict[str, Any]:
        identity = getattr(command, "instrument_identity", None)
        identity_payload = None
        if identity is not None:
            identity_payload = {
                name: cls._text(getattr(identity, name, None))
                for name in (
                    "instrument_id", "symbol", "expiry", "option_type", "strike",
                    "contract_multiplier", "identity_source",
                )
            }
        return {
            "client_order_id": cls._text(getattr(command, "client_order_id", None)),
            "instrument_id": cls._text(getattr(command, "instrument_id", None)),
            "broker_symbol": cls._text(getattr(command, "broker_symbol", None)),
            "side": cls._text(getattr(command, "side", None)),
            "quantity": int(getattr(command, "quantity", 0) or 0),
            "order_type": cls._text(getattr(command, "order_type", None)),
            "asset_type": cls._text(getattr(command, "asset_type", None)),
            "requested_price": cls._text(getattr(command, "requested_price", None)),
            "strategy_id": cls._text(getattr(command, "strategy_id", None)),
            "order_purpose": cls._text(getattr(command, "order_purpose", None)),
            "track_id": cls._text(getattr(command, "track_id", None)),
            "tag_id": cls._text(getattr(command, "tag_id", None)),
            "group_id": cls._text(getattr(command, "group_id", None)),
            "leg_id": cls._text(getattr(command, "leg_id", None)),
            "position_role": cls._text(getattr(command, "position_role", None)),
            "instrument_identity": identity_payload,
        }

    @classmethod
    def _report_payload(cls, report: Any) -> dict[str, Any]:
        fills = []
        for fill in tuple(getattr(report, "execution_fills", ()) or ()):
            fills.append({
                "execution_id": cls._text(getattr(fill, "execution_id", None)),
                "filled_quantity": int(getattr(fill, "filled_quantity", getattr(fill, "quantity", 0)) or 0),
                "execution_price": cls._text(getattr(fill, "execution_price", None)),
                "execution_timestamp": cls._text(getattr(fill, "execution_timestamp", None)),
                "fee": cls._text(getattr(fill, "fee", None)),
            })
        return {
            "client_order_id": cls._text(getattr(report, "client_order_id", None)),
            "broker_order_id": cls._text(getattr(report, "broker_order_id", None)),
            "execution_id": cls._text(getattr(report, "execution_id", None)),
            "status": cls._text(getattr(report, "status", None)),
            "filled_quantity": int(getattr(report, "filled_quantity", 0) or 0),
            "remaining_quantity": int(getattr(report, "remaining_quantity", 0) or 0),
            "execution_price": cls._text(getattr(report, "execution_price", None)),
            "execution_timestamp": cls._text(getattr(report, "execution_timestamp", None)),
            "fee": cls._text(getattr(report, "fee", None)),
            "rejected_reason": cls._text(getattr(report, "rejected_reason", None)),
            "group_id": cls._text(getattr(report, "group_id", None)),
            "leg_id": cls._text(getattr(report, "leg_id", None)),
            "execution_fills": fills,
        }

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
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_WRITER_LOCKED") from exc

    def _load_records(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        previous_hash = None
        try:
            with self.path.open("r", encoding="utf-8") as stream:
                for expected_sequence, line in enumerate(stream, start=1):
                    if not line.endswith("\n"):
                        raise Track6ValidationOutboxError("TRACK6_OUTBOX_TORN_RECORD")
                    record = json.loads(line)
                    digest = record.pop("record_sha256")
                    if record.get("schema_version") != 1 or record.get("run_id") != self.run_id:
                        raise Track6ValidationOutboxError("TRACK6_OUTBOX_IDENTITY_INVALID")
                    if int(record.get("sequence", 0)) != expected_sequence:
                        raise Track6ValidationOutboxError("TRACK6_OUTBOX_SEQUENCE_INVALID")
                    if record.get("previous_record_sha256") != previous_hash:
                        raise Track6ValidationOutboxError("TRACK6_OUTBOX_CHAIN_INVALID")
                    actual = hashlib.sha256(self._canonical(record)).hexdigest()
                    if actual != digest:
                        raise Track6ValidationOutboxError("TRACK6_OUTBOX_HASH_MISMATCH")
                    previous_hash = digest
                    records.append(dict(record, record_sha256=digest))
        except Track6ValidationOutboxError:
            raise
        except Exception as exc:
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_READ_FAILED") from exc
        return records

    def load_records(self) -> tuple[dict[str, Any], ...]:
        return tuple(self._load_records())

    def _append_locked(self, records: list[dict[str, Any]], *, event: str,
                       client_order_id: str, payload: dict[str, Any]) -> None:
        prior = records[-1] if records else None
        body = {
            "schema_version": 1,
            "run_id": self.run_id,
            "sequence": int(prior["sequence"]) + 1 if prior else 1,
            "previous_record_sha256": prior["record_sha256"] if prior else None,
            "event": event,
            "client_order_id": client_order_id,
            "payload": payload,
        }
        digest = hashlib.sha256(self._canonical(body)).hexdigest()
        encoded = self._canonical(dict(body, record_sha256=digest)) + b"\n"
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "ab", closefd=True) as stream:
            written = stream.write(encoded)
            if written != len(encoded):
                raise Track6ValidationOutboxError("TRACK6_OUTBOX_WRITE_INCOMPLETE")
            stream.flush()
            os.fsync(stream.fileno())

    def record_submit_intent(self, command: Any) -> None:
        if self._text(getattr(command, "strategy_id", None)) != "track6_daily_tail_insurance":
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_STRATEGY_ID_MISMATCH")
        payload = self._command_payload(command)
        client_order_id = str(payload.get("client_order_id") or "").strip()
        if not client_order_id or int(payload["quantity"]) <= 0 or not payload.get("instrument_id"):
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_COMMAND_IDENTITY_REQUIRED")
        fingerprint = hashlib.sha256(self._canonical(payload)).hexdigest()
        self.root.mkdir(parents=True, exist_ok=True)
        lock = self._acquire_writer_lock()
        try:
            records = self._load_records()
            prior = [item for item in records if item["client_order_id"] == client_order_id
                     and item["event"] == "SUBMIT_INTENT"]
            if prior:
                existing = str(prior[0]["payload"].get("command_fingerprint", ""))
                if existing != fingerprint:
                    raise Track6ValidationOutboxError("TRACK6_OUTBOX_IDENTITY_CONFLICT")
                raise Track6ValidationOutboxError("TRACK6_OUTBOX_DUPLICATE_CLIENT_ORDER_ID")
            self._append_locked(records, event="SUBMIT_INTENT", client_order_id=client_order_id,
                                payload={"command_fingerprint": fingerprint, "command": payload})
        finally:
            lock.close()

    def record_cancel_intent(self, command: Any, *, reason: str) -> None:
        if self._text(getattr(command, "strategy_id", None)) != "track6_daily_tail_insurance":
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_STRATEGY_ID_MISMATCH")
        client_order_id = str(self._text(getattr(command, "client_order_id", None)) or "").strip()
        normalized_reason = str(reason or "").strip()
        if not client_order_id or not normalized_reason:
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_CANCEL_IDENTITY_REQUIRED")
        self.root.mkdir(parents=True, exist_ok=True)
        lock = self._acquire_writer_lock()
        try:
            records = self._load_records()
            if not any(item["client_order_id"] == client_order_id and item["event"] == "SUBMIT_INTENT"
                       for item in records):
                raise Track6ValidationOutboxError("TRACK6_OUTBOX_CANCEL_WITHOUT_SUBMIT_INTENT")
            self._append_locked(records, event="CANCEL_INTENT", client_order_id=client_order_id,
                                payload={"reason": normalized_reason})
        finally:
            lock.close()

    def record_execution_result(self, report: Any) -> bool:
        payload = self._report_payload(report)
        client_order_id = str(payload.get("client_order_id") or "").strip()
        if not client_order_id:
            raise Track6ValidationOutboxError("TRACK6_OUTBOX_RESULT_CLIENT_ORDER_ID_REQUIRED")
        self.root.mkdir(parents=True, exist_ok=True)
        lock = self._acquire_writer_lock()
        try:
            records = self._load_records()
            matching = [item for item in records if item["client_order_id"] == client_order_id]
            if not any(item["event"] == "SUBMIT_INTENT" for item in matching):
                return False
            report_fingerprint = hashlib.sha256(self._canonical(payload)).hexdigest()
            if (matching and matching[-1]["event"] in {"RESULT_OBSERVED", "TERMINAL_RESULT_APPLIED"}
                    and matching[-1]["payload"].get("report_fingerprint") == report_fingerprint):
                return False
            status = str(payload.get("status") or "").upper()
            terminal = status in self._TERMINAL_STATUSES
            self._append_locked(
                records,
                event="TERMINAL_RESULT_APPLIED" if terminal else "RESULT_OBSERVED",
                client_order_id=client_order_id,
                payload={"terminal": terminal, "report_fingerprint": report_fingerprint, "report": payload},
            )
            return True
        finally:
            lock.close()

    def unresolved_intents_across_runs(self) -> tuple[tuple[str, str], ...]:
        """Return unresolved S6 intents from every persisted runtime run.

        A process restart creates a new RunContext UUID. Recovery must therefore
        inspect prior run journals instead of looking only at the new run ID.
        """
        if not self.root.exists():
            return ()
        unresolved: list[tuple[str, str]] = []
        for path in sorted(self.root.glob("*.jsonl")):
            run_id = path.name[:-len(".jsonl")]
            store = type(self)(self.root, run_id=run_id)
            unresolved.extend(
                (run_id, client_order_id)
                for client_order_id in store.unresolved_client_order_ids()
            )
        return tuple(sorted(unresolved))

    def unresolved_client_order_ids(self) -> tuple[str, ...]:
        records = self._load_records()
        latest_by_id: dict[str, dict[str, Any]] = {}
        for record in records:
            latest_by_id[record["client_order_id"]] = record
        unresolved = [
            client_order_id for client_order_id, latest in latest_by_id.items()
            if any(item["client_order_id"] == client_order_id and item["event"] == "SUBMIT_INTENT"
                   for item in records)
            and latest["event"] != "TERMINAL_RESULT_APPLIED"
        ]
        return tuple(sorted(unresolved))

    def has_unresolved_intents(self) -> bool:
        return bool(self.unresolved_client_order_ids())
