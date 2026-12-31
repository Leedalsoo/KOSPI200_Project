"""Explicit adapter-owned state capture for resumable Stage13 validation replay."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

_ADAPTER_STATE_FIELDS: dict[str, tuple[str, ...]] = {
    "s2": (
        "preflight_checked", "preflight_passed", "blocked_entries",
        "candidate_scenarios", "quote_scenario_candidate_by_timestamp",
        "_active_candidate_role_by_instrument_id", "_active_candidate_timestamp",
    ),
    "s6": ("risk_audit_records", "_group_premium_by_leg"),
    "s7": (
        "_reserved", "_reserved_entry_fees", "_group_expiry_by_id",
        "risk_audit_records",
    ),
    "s8": ("_reserved", "risk_audit_records"),
    "s9": ("_reserved", "_last_input", "risk_audit_records"),
}


def capture_validation_only_adapter_states(adapters: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    if set(adapters) != set(_ADAPTER_STATE_FIELDS):
        raise ValueError("STAGE13_ADAPTER_STATE_SET_MISMATCH")
    captured: dict[str, dict[str, Any]] = {}
    for name, fields in _ADAPTER_STATE_FIELDS.items():
        adapter = adapters[name]
        missing = tuple(field for field in fields if not hasattr(adapter, field))
        if missing:
            raise ValueError(f"STAGE13_ADAPTER_STATE_FIELDS_MISSING:{name}:{','.join(missing)}")
        captured[name] = {field: getattr(adapter, field) for field in fields}
    return captured


def restore_validation_only_adapter_states(
    adapters: Mapping[str, Any], states: Mapping[str, Mapping[str, Any]], *,
    position_lot_store: Any | None = None,
    runtime_input_provider: Any | None = None,
) -> None:
    if set(adapters) != set(_ADAPTER_STATE_FIELDS) or set(states) != set(_ADAPTER_STATE_FIELDS):
        raise ValueError("STAGE13_ADAPTER_STATE_SET_MISMATCH")
    for name, fields in _ADAPTER_STATE_FIELDS.items():
        values = states[name]
        if not isinstance(values, Mapping) or set(values) != set(fields):
            raise ValueError(f"STAGE13_ADAPTER_STATE_FIELDS_MISMATCH:{name}")
        for field in fields:
            setattr(adapters[name], field, values[field])
    if position_lot_store is not None:
        s9_adapter = adapters["s9"]
        bind_position_lot_store = getattr(s9_adapter, "bind_position_lot_store", None)
        if not callable(bind_position_lot_store):
            raise ValueError("STAGE13_S9_POSITION_LOT_STORE_BINDER_REQUIRED")
        # The checkpoint restore may replace Bridge's PositionLotStore object.
        # Rebind after restoring adapter fields so S9 close validation always
        # reads the exact live store owned by the restored shared Runtime.
        bind_position_lot_store(position_lot_store)
    if runtime_input_provider is not None:
        if position_lot_store is None:
            raise ValueError("STAGE13_S9_RUNTIME_INPUT_PROVIDER_REBIND_REQUIRES_POSITION_LOT_STORE")
        if not hasattr(runtime_input_provider, "track9_position_lot_store"):
            raise ValueError("STAGE13_S9_RUNTIME_INPUT_PROVIDER_STORE_BINDING_REQUIRED")
        # The provider also retains a runtime-only reference used to build
        # Track9RuntimeInput.open_lots; update it alongside the S9 validator.
        runtime_input_provider.track9_position_lot_store = position_lot_store
