from __future__ import annotations

import hashlib
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

CONFIG_RELATIVE = Path("config/synthetic/a23_s9_daily_open_close_lineage_v1.json")
PROVENANCE = "ASSUMED_SYNTHETIC"
GENERATOR_VERSION = "A23_SYNTHETIC_GENERATOR_V1"


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def validate_lineage_config(document: dict[str, Any]) -> dict[str, Any]:
    if document.get("provenance") != PROVENANCE:
        raise ValueError("A23_S9_SYNTHETIC_PROVENANCE_REQUIRED")
    if document.get("generator_version") != GENERATOR_VERSION:
        raise ValueError("A23_S9_GENERATOR_VERSION_MISMATCH")
    if document.get("official_values_available") is not False:
        raise ValueError("A23_S9_OFFICIAL_VALUES_MUST_REMAIN_UNAVAILABLE")
    if document.get("runtime_eligible") is not False or document.get("orders_allowed") is not False:
        raise ValueError("A23_S9_SYNTHETIC_INPUT_MUST_NOT_ENABLE_RUNTIME_OR_ORDERS")
    for row in document.get("scenarios", []):
        if row.get("provenance") != PROVENANCE or row.get("seed") != document.get("seed") or row.get("generator_version") != GENERATOR_VERSION:
            raise ValueError("A23_S9_SCENARIO_ROW_PROVENANCE_INVALID")
        supplied_hash = row.get("sha256")
        unhashed = {key: value for key, value in row.items() if key != "sha256"}
        expected_hash = sha256_bytes(canonical_json(unhashed).encode("utf-8"))
        if supplied_hash != expected_hash:
            raise ValueError("A23_S9_SCENARIO_ROW_SHA256_MISMATCH")
    return document


def load_lineage_config(root: Path) -> dict[str, Any]:
    document = json.loads((root / CONFIG_RELATIVE).read_text(encoding="utf-8-sig"))
    return validate_lineage_config(document)
def validate_reference(value: dict[str, Any], field_name: str) -> Decimal:
    if value.get("provenance") != PROVENANCE:
        raise ValueError(f"A23_S9_{field_name.upper()}_PROVENANCE_INVALID")
    try:
        number = Decimal(str(value["value"]))
    except (KeyError, InvalidOperation, TypeError) as exc:
        raise ValueError(f"A23_S9_{field_name.upper()}_VALUE_INVALID") from exc
    if not number.is_finite() or number <= 0:
        raise ValueError(f"A23_S9_{field_name.upper()}_VALUE_INVALID")
    try:
        stamp = datetime.fromisoformat(value["event_time"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"A23_S9_{field_name.upper()}_EVENT_TIME_INVALID") from exc
    if stamp.tzinfo is None or not value.get("trading_date"):
        raise ValueError(f"A23_S9_{field_name.upper()}_EVENT_TIME_MUST_BE_TIMEZONE_AWARE")
    for key in ("source_artifact", "source_artifact_sha256", "source_dataset_sha256"):
        if not value.get(key):
            raise ValueError(f"A23_S9_{field_name.upper()}_{key.upper()}_REQUIRED")
    for key in ("source_artifact_sha256", "source_dataset_sha256"):
        digest = value[key]
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"A23_S9_{field_name.upper()}_{key.upper()}_INVALID")
    return number


def evaluate_open_close_scenario(document: dict[str, Any], scenario_name: str) -> dict[str, str]:
    matches = [row for row in document.get("scenarios", []) if row.get("scenario_name") == scenario_name]
    if len(matches) != 1:
        raise ValueError("A23_S9_SCENARIO_MISSING_OR_DUPLICATED")
    scenario = matches[0]
    previous_close = validate_reference(scenario.get("previous_close", {}), "previous_close")
    next_open = validate_reference(scenario.get("next_session_open", {}), "next_session_open")
    threshold = Decimal(str(document["opening_move_threshold"]))
    if threshold <= 0 or threshold >= 1:
        raise ValueError("A23_S9_OPENING_MOVE_THRESHOLD_INVALID")
    move = abs((next_open - previous_close) / previous_close)
    action = "CLOSE_INSURANCE" if move >= threshold else "STOP_LOSS"
    result = {
        "scenario_name": scenario_name,
        "previous_close": str(previous_close),
        "next_session_open": str(next_open),
        "opening_move": str(move),
        "threshold": str(threshold),
        "action": action,
        "provenance": PROVENANCE,
        "runtime_eligible": "false",
        "orders_allowed": "false",
        "seed": str(document["seed"]),
        "generator_version": GENERATOR_VERSION,
        "scenario_sha256": matches[0]["sha256"],
    }
    result["result_sha256"] = sha256_bytes(canonical_json(result).encode("utf-8"))
    return result


def config_sha256(root: Path) -> str:
    return sha256_bytes((root / CONFIG_RELATIVE).read_bytes())