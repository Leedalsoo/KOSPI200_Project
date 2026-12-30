"""Build a validation-only S1 input sidecar aligned to the shared common-base timeline."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from decimal import Decimal
from datetime import datetime
from typing import Any

from core.strategy.track1_tail_defense import Track1TailDefense
from environments.high_speed.validation_only_track1_input import S1ValidationOnlyRuntimeInputAdapter

SCENARIO_ID = "S1_STAGE13_COMMON_BASE"
DATASET_RELATIVE_PATH = Path("data/derived_scenario/a23_stage13_s1_common_base_runtime_input/events.jsonl")
MANIFEST_RELATIVE_PATH = Path("config/validation_only/a23_stage13_s1_common_base_runtime_input/manifest.json")
RISK_PROFILE_RELATIVE_PATH = Path("config/validation_only/a23_stage13_s1_common_base_runtime_input/risk_profile.json")
REFERENCE_POINT_BASIS = "SCENARIO_INITIAL_REFERENCE_ONLY_NOT_U23_POLICY"
DTE_BASIS = "SCENARIO_GATE_VALUE_ONLY_NOT_U22_CALENDAR_SEMANTICS"


def build_stage13_s1_common_base_input(
    *,
    repo_root: str | Path,
    base_root: str | Path,
    overwrite: bool = True,
) -> dict[str, Any]:
    """Derive S1 signal-only events from the exact common-base underlying timeline.

    The base market prices are not modified. The only scenario inputs are the
    initial reference point and the already-approved DTE test value. No option
    identity, expiry, quote, order, or fill is introduced.
    """
    root = Path(repo_root).resolve()
    base = Path(base_root).resolve()
    source_manifest = base / "manifest.json"
    template_manifest = root / "config/validation_only/q25_a5_s15a_s1_runtime_input/manifest.json"
    template_profile = root / "config/validation_only/q25_a5_s15a_s1_runtime_input/risk_profile.json"
    dataset_path = root / DATASET_RELATIVE_PATH
    manifest_path = root / MANIFEST_RELATIVE_PATH
    risk_profile_path = root / RISK_PROFILE_RELATIVE_PATH

    if not base.is_dir() or not source_manifest.is_file():
        raise FileNotFoundError("A23_STAGE13_S1_COMMON_BASE_SOURCE_REQUIRED")
    if not template_manifest.is_file() or not template_profile.is_file():
        raise FileNotFoundError("A23_STAGE13_S1_APPROVED_TEMPLATE_REQUIRED")
    if not overwrite and all(path.is_file() for path in (dataset_path, manifest_path, risk_profile_path)):
        return validate_stage13_s1_common_base_input(repo_root=root, base_root=base)

    timestamp_prices: dict[datetime, Decimal] = {}
    for source_file in sorted(base.glob("*.jsonl")):
        with source_file.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                record = json.loads(line)
                tick = record.get("tick") or {}
                observed = datetime.fromisoformat(str(tick["timestamp"]))
                price = Decimal(str(tick["underlying_price"]))
                if observed in timestamp_prices and timestamp_prices[observed] != price:
                    raise ValueError("A23_STAGE13_S1_COMMON_BASE_TIMESTAMP_PRICE_MISMATCH")
                timestamp_prices[observed] = price

    ordered = sorted(timestamp_prices.items(), key=lambda item: item[0])
    if len(ordered) < 2:
        raise ValueError("A23_STAGE13_S1_COMMON_BASE_TIMELINE_TOO_SHORT")

    template = json.loads(template_manifest.read_text(encoding="utf-8"))
    profile = json.loads(template_profile.read_text(encoding="utf-8"))
    initial_reference = ordered[0][1]
    step_points = Decimal(str(Track1TailDefense.SHORT_STEP_POINTS))
    quantity_per_crossing = int(profile["limits"]["quantity_per_crossing"])
    max_pending = int(profile["limits"]["max_pending_short_contracts"])
    dte_value = float(profile["limits"]["dte_gate_test_value"])

    reference = initial_reference
    pending = 0
    expected_signal_count = 0
    event_lines: list[str] = []
    for event_index, (observed, price) in enumerate(ordered):
        pending_before = pending
        expected_signals: list[dict[str, Any]] = []
        while price - reference >= step_points:
            reference += step_points
            if pending < max_pending:
                pending = min(max_pending, pending + quantity_per_crossing)
                expected_signal_count += quantity_per_crossing
                expected_signals.append({"option_type": "PUT", "side": "SELL", "quantity": quantity_per_crossing})
        while reference - price >= step_points:
            reference -= step_points
            if pending < max_pending:
                pending = min(max_pending, pending + quantity_per_crossing)
                expected_signal_count += quantity_per_crossing
                expected_signals.append({"option_type": "CALL", "side": "SELL", "quantity": quantity_per_crossing})

        row = {
            "schema": S1ValidationOnlyRuntimeInputAdapter.EVENT_SCHEMA,
            "scenario_id": SCENARIO_ID,
            "event_index": event_index,
            "timestamp": observed.isoformat(),
            "underlying_price": str(price),
            "reference_point_test_input": str(initial_reference),
            "reference_point_basis": REFERENCE_POINT_BASIS,
            "days_to_expiry_test_value": dte_value,
            "dte_basis": DTE_BASIS,
            "open_short_quantity": 0,
            "pending_short_quantity": pending_before,
            "expected_signal": expected_signals or None,
            "provenance": "DERIVED_SCENARIO",
            "synthetic": True,
            "validation_only": True,
            "runtime_eligible": False,
            "production_runtime_eligible": False,
            "execution_enabled": False,
            "contract_identity": None,
            "expiry_yyyymmdd": None,
            "contract_multiplier": None,
            "quote": None,
        }
        event_lines.append(json.dumps(row, ensure_ascii=False, separators=(",", ":")))

    dataset_bytes = ("\n".join(event_lines) + "\n").encode("utf-8")
    dataset_hash = sha256(dataset_bytes).hexdigest()
    profile["dataset_sha256"] = dataset_hash
    profile["profile_id"] = "A23_STAGE13_S1_COMMON_BASE_SIGNAL_ONLY"
    profile["notes"] = [
        "Signal-generation-only profile derived from the shared three-month common-base timeline.",
        "Initial reference is the first common-base underlying observation; DTE=10 remains an explicit synthetic gate value, not U22/U23 policy.",
        "No option contract identity, expiry, multiplier, quote, order, fill, KIS API, live order, or real account is supplied.",
        "Pending quantity tracks prior S1 signal proposals only to preserve the approved 10-contract signal cap; it is not an actual position.",
    ]
    profile_bytes = (json.dumps(profile, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    profile_hash = sha256(profile_bytes).hexdigest()

    manifest = dict(template)
    manifest.update({
        "dataset_id": "A23_STAGE13_S1_COMMON_BASE_SIGNAL_ONLY",
        "dataset_path": DATASET_RELATIVE_PATH.as_posix(),
        "dataset_sha256": dataset_hash,
        "event_count": len(ordered),
        "scenario_ids": [SCENARIO_ID],
        "risk_profile_path": RISK_PROFILE_RELATIVE_PATH.as_posix(),
        "risk_profile_sha256": profile_hash,
        "source_dataset": base.name,
        "source_manifest_sha256": sha256(source_manifest.read_bytes()).hexdigest(),
        "source_unique_timestamp_count": len(ordered),
        "initial_reference_point": str(initial_reference),
        "short_step_points": str(step_points),
        "expected_signal_count_under_approved_cap": expected_signal_count,
        "max_pending_short_contracts": max_pending,
        "no_common_base_price_overlay": True,
    })
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    for path in (dataset_path, manifest_path, risk_profile_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    dataset_path.write_bytes(dataset_bytes)
    risk_profile_path.write_bytes(profile_bytes)
    manifest_path.write_bytes(manifest_bytes)

    return validate_stage13_s1_common_base_input(repo_root=root, base_root=base)


def validate_stage13_s1_common_base_input(*, repo_root: str | Path, base_root: str | Path) -> dict[str, Any]:
    root = Path(repo_root).resolve()
    adapter = S1ValidationOnlyRuntimeInputAdapter(
        manifest_path=root / MANIFEST_RELATIVE_PATH,
        root=root,
    )
    source_manifest_hash = sha256((Path(base_root).resolve() / "manifest.json").read_bytes()).hexdigest()
    if adapter.manifest.get("source_manifest_sha256") != source_manifest_hash:
        raise ValueError("A23_STAGE13_S1_COMMON_BASE_SOURCE_MANIFEST_MISMATCH")
    return {
        "manifest_path": str(adapter.manifest_path.relative_to(root)).replace("\\", "/"),
        "manifest_sha256": adapter.evidence.manifest_sha256,
        "dataset_path": str(adapter.dataset_path.relative_to(root)).replace("\\", "/"),
        "dataset_sha256": adapter.evidence.dataset_sha256,
        "risk_profile_path": str(adapter.risk_profile_path.relative_to(root)).replace("\\", "/"),
        "risk_profile_sha256": adapter.evidence.risk_profile_sha256,
        "event_count": adapter.evidence.event_count,
        "scenario_ids": list(adapter.evidence.scenario_ids),
        "initial_reference_point": adapter.manifest.get("initial_reference_point"),
        "expected_signal_count_under_approved_cap": adapter.manifest.get("expected_signal_count_under_approved_cap"),
        "source_manifest_sha256": source_manifest_hash,
        "validation_only": True,
        "execution_enabled": False,
        "production_runtime_eligible": False,
    }
