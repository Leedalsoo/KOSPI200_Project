from __future__ import annotations

from types import SimpleNamespace

import pytest

from application.composition.validation_only_portfolio_adapter_state import (
    capture_validation_only_adapter_states,
    restore_validation_only_adapter_states,
)


def _adapters():
    return {
        "s2": SimpleNamespace(
            preflight_checked=3, preflight_passed=2, blocked_entries=[{"reason": "x"}],
            candidate_scenarios=[{"id": "a"}], quote_scenario_candidate_by_timestamp={"t": {"x": 1}},
            _active_candidate_role_by_instrument_id={"i": "call"}, _active_candidate_timestamp="t",
        ),
        "s6": SimpleNamespace(risk_audit_records=[{"id": 6}], _group_premium_by_leg={"g": {"call": {"premium": 10}}}),
        "s7": SimpleNamespace(
            _reserved={"g": {"call": 10}}, _reserved_entry_fees={"g": {"call": 1}},
            _group_expiry_by_id={"g": "2027-01-01"}, risk_audit_records=[{"id": 7}],
        ),
        "s8": SimpleNamespace(_reserved={"g": {"call": 20}}, risk_audit_records=[{"id": 8}]),
        "s9": SimpleNamespace(_reserved={"g": 30}, _last_input=None, risk_audit_records=[{"id": 9}]),
    }


def test_stage13_adapter_state_round_trip_restores_all_mutable_fields():
    source = _adapters()
    state = capture_validation_only_adapter_states(source)
    target = _adapters()
    for adapter in target.values():
        for field in vars(adapter):
            value = getattr(adapter, field)
            if isinstance(value, (dict, list)):
                value.clear()
    restore_validation_only_adapter_states(target, state)
    assert capture_validation_only_adapter_states(target) == state


def test_stage13_adapter_state_capture_fails_closed_when_field_is_missing():
    adapters = _adapters()
    del adapters["s9"]._last_input
    with pytest.raises(ValueError, match="STATE_FIELDS_MISSING:s9"):
        capture_validation_only_adapter_states(adapters)
from datetime import date, datetime, timedelta
from decimal import Decimal

from application.composition.validation_only_s4_runtime_snapshot import (
    ValidationOnlyS4RuntimeSnapshotAdapter,
)
from core.strategy.track9_independent_policy import (
    Track9OptionCandidate,
    Track9RuntimeInput,
    Track9SyntheticQuote,
)


def test_s9_last_runtime_input_is_allowlisted_for_cross_process_checkpoint():
    candidate = Track9OptionCandidate(
        symbol="SYNTHETIC-S9-PUT", expiry=date(2027, 1, 7), option_type="PUT",
        strike=Decimal(350), instrument_family="STANDARD", contract_multiplier=Decimal(250000),
        tradable=True,
    )
    quote = Track9SyntheticQuote(
        instrument_id="SYNTHETIC_CONTRACT:S9-PUT", option_type="PUT", strike=Decimal(350),
        expiry=date(2027, 1, 7), bid=Decimal(1), ask=Decimal(2), last=Decimal("1.5"),
        observed_at=datetime.fromisoformat("2026-12-31T15:00:00+09:00"), source="SYNTHETIC:STAGE13",
    )
    runtime_input = Track9RuntimeInput(
        contract_candidates=(candidate,), underlying_price=Decimal(350),
        as_of=datetime.fromisoformat("2026-12-31T15:00:00+09:00"),
        previous_official_close=None, next_session_official_open=None,
        option_quotes=(quote,), open_lots=(), provenance="SYNTHETIC:DERIVED_SCENARIO",
        source_provenance=(("options", "SYNTHETIC:STAGE13"),), scenario_id="S9-SCENARIO",
        manifest_sha256="a" * 64, dataset_sha256="b" * 64,
        contract_profile_sha256="c" * 64, risk_profile_sha256="d" * 64,
        max_quote_age_seconds=Decimal(5),
    )
    codec = ValidationOnlyS4RuntimeSnapshotAdapter(
        source_namespace="SYNTHETIC:STAGE13", account_id="ACC-VSSF-001",
        execution_source_id="SYNTHETIC:STAGE13-VSSF",
    )
    assert codec.decode_value(codec.encode_value(runtime_input)) == runtime_input
    assert codec.decode_value(codec.encode_value(timedelta(days=1, seconds=17))) == timedelta(days=1, seconds=17)


def test_stage13_adapter_restore_rebinds_s9_to_restored_shared_position_lot_store():
    target = _adapters()
    target["s9"].bind_position_lot_store = lambda store: setattr(target["s9"], "_position_lot_store", store)
    state = capture_validation_only_adapter_states(target)

    restored = _adapters()
    restored["s9"].bind_position_lot_store = lambda store: setattr(restored["s9"], "_position_lot_store", store)
    shared_store = SimpleNamespace(open_lots=lambda: ())
    provider = SimpleNamespace(track9_position_lot_store=object())
    restore_validation_only_adapter_states(
        restored, state, position_lot_store=shared_store, runtime_input_provider=provider,
    )

    assert restored["s9"]._position_lot_store is shared_store
    assert provider.track9_position_lot_store is shared_store
