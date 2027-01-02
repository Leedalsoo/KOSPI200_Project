from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from application.composition.market_calendar_hub import MarketCalendarHub
from application.composition.automated_virtual_runtime_factory import (
    _should_release_track7_validation_reservation,
)
from core.strategy.track7_volatility_skew_weekly_insurance import Track7VolatilitySkewWeeklyInsurance
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources
from environments.high_speed.validation_only_track7_execution import (
    S7ValidationOnlyRuntimeAdapter,
    calculate_track7_validation_execution_fee,
)
from environments.high_speed.validation_only_trading_calendar import load_validation_only_trading_calendar

ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "data/derived_scenario/q25_s05_3_s7_concurrent"
MANIFEST = DATASET / "manifest.json"
PROFILE = ROOT / "config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json"


def _adapter() -> S7ValidationOnlyRuntimeAdapter:
    return S7ValidationOnlyRuntimeAdapter(
        dataset=DATASET, manifest_path=MANIFEST, risk_profile_path=PROFILE,
    )


def _prepared_leg(leg_id: str, expiry: str, ask: str):
    option_type = leg_id.upper()
    strike = Decimal("487.5") if option_type == "PUT" else Decimal("512.5")
    identity = SimpleNamespace(
        instrument_id=f"SYNTHETIC_CONTRACT:strategy7_weekly:{expiry}:{option_type}:{strike}",
        option_type=option_type, strike=strike, expiry=expiry,
        contract_multiplier=Decimal("250000"), identity_source="OPTION_MASTER",
    )
    leg = SimpleNamespace(leg_id=leg_id, side="BUY", quantity=1)
    return (leg, identity, f"client-{leg_id}", object(), object(), Decimal(ask)-Decimal("0.12"), Decimal(ask))


def test_s7_validation_gate_binds_manifest_and_keeps_operational_defaults_off():
    adapter = _adapter()
    strategy = Track7VolatilitySkewWeeklyInsurance()
    assert strategy.runtime_config_verified is False
    assert strategy.risk_limits_available is False

    adapter.bind_run_id("S7-UNIT-TEST")
    adapter.apply_to_strategy(strategy, synthetic_sources=SyntheticRuntimeSources())

    assert strategy.runtime_config_verified is True
    assert strategy.risk_limits_available is True
    assert Track7VolatilitySkewWeeklyInsurance().runtime_config_verified is False
    assert Track7VolatilitySkewWeeklyInsurance().risk_limits_available is False


def test_s7_validation_gate_tracks_two_expiry_groups_and_releases_only_requested_group():
    adapter = _adapter()
    adapter.bind_run_id("S7-RISK-UNIT-TEST")
    first = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY", group_id="group-mon",
    )
    second = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY", group_id="group-thu",
    )
    adapter.validate_group(first, [
        _prepared_leg("put", "20261109", "1.26"),
        _prepared_leg("call", "20261109", "1.16"),
    ])
    adapter.validate_group(second, [
        _prepared_leg("put", "20261112", "2.42"),
        _prepared_leg("call", "20261112", "2.20"),
    ])

    assert set(adapter._reserved) == {"group-mon", "group-thu"}
    assert adapter.risk_audit_records[0]["computed_gross_premium_krw"] == "605000.00"
    assert adapter.risk_audit_records[1]["computed_concurrent_exposure_krw"] == "1760000.00"
    assert all(item["status"] == "ALLOW" for item in adapter.risk_audit_records)

    adapter.release_group("group-mon")
    assert set(adapter._reserved) == {"group-thu"}
    adapter.release_group("group-thu")
    assert not adapter._reserved


def test_validation_calendar_entry_start_is_expiry_scoped():
    calendar = load_validation_only_trading_calendar(MANIFEST, DATASET / "20261103.jsonl")
    hub = MarketCalendarHub(calendar)

    assert hub.flags(date(2026, 11, 2), date(2026, 11, 9))[0] is True
    assert hub.flags(date(2026, 11, 5), date(2026, 11, 9))[0] is False
    assert hub.flags(date(2026, 11, 2), date(2026, 11, 12))[0] is False
    assert hub.flags(date(2026, 11, 5), date(2026, 11, 12))[0] is True


def test_prime_option_quote_does_not_advance_runtime_tick_or_history():
    sources = SyntheticRuntimeSources()
    timestamp = "2026-11-05T08:45:00+09:00"
    for option_type, strike in (("PUT", "487.5"), ("CALL", "512.5")):
        tick = SimpleNamespace(
            instrument_id=f"SYNTHETIC_CONTRACT:strategy7_weekly:20261112:{option_type}:{strike}",
            timestamp=timestamp, bid_price="1.00", ask_price="1.10", last_price="1.05",
            option_type=option_type, strike_price=strike, expiry="20261112", volume=10,
        )
        sources.prime_option_quote(tick)

    assert len(sources._option_quote_cache) == 2
    assert sources._tick is None
    assert len(sources._history) == 0
    assert all(value["timestamp"].isoformat() == timestamp for value in sources._option_quote_cache.values())
def test_s7_validation_gate_reserves_put_then_call_with_one_shared_group():
    adapter = _adapter()
    adapter.bind_run_id("S7-SEQUENTIAL-RISK-TEST")
    put_plan = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY_PUT", group_id="group-sequential",
    )
    call_plan = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY_CALL", group_id="group-sequential",
    )
    adapter.validate_group(put_plan, [_prepared_leg("put", "20261109", "1.26")])
    assert adapter._reserved["group-sequential"] == {"put": Decimal("315000.00")}
    adapter.validate_group(call_plan, [_prepared_leg("call", "20261109", "1.16")])

    assert adapter._reserved["group-sequential"] == {
        "put": Decimal("315000.00"), "call": Decimal("290000.00")
    }
    assert adapter.risk_audit_records[-1]["computed_gross_premium_krw"] == "605000.00"


def test_s7_group_reservations_are_instance_local_across_runtime_reconstruction():
    original = _adapter()
    original.bind_run_id("S7-RESTART-RESERVATION-TEST")
    for group_id, expiry, put_ask, call_ask in (
        ("group-mon", "20261109", "1.26", "1.16"),
        ("group-thu", "20261112", "2.42", "2.20"),
    ):
        plan = SimpleNamespace(
            strategy_id="track7_volatility_skew_weekly_insurance",
            purpose="WEEKLY_INSURANCE_ENTRY",
            group_id=group_id,
        )
        original.validate_group(plan, [
            _prepared_leg("put", expiry, put_ask),
            _prepared_leg("call", expiry, call_ask),
        ])

    assert set(original._reserved) == {"group-mon", "group-thu"}

    # A newly constructed adapter has no durable reservation restore input.
    recovered = _adapter()
    recovered.bind_run_id("S7-RESTART-RESERVATION-TEST")
    assert recovered._reserved == {}
    assert recovered._reserved_entry_fees == {}
    assert recovered._group_expiry_by_id == {}

    # The fresh instance can consume its local two-group capacity without
    # knowledge of the two still-reserved groups in the previous instance.
    new_plan = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY",
        group_id="group-after-reconstruction",
    )
    recovered.validate_group(new_plan, [
        _prepared_leg("put", "20261116", "1.26"),
        _prepared_leg("call", "20261116", "1.16"),
    ])
    assert set(recovered._reserved) == {"group-after-reconstruction"}


def test_s7_group_reservation_release_is_idempotent_for_duplicate_terminal_delivery():
    adapter = _adapter()
    adapter.bind_run_id("S7-DUPLICATE-TERMINAL-TEST")
    plan = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY",
        group_id="group-terminal",
    )
    adapter.validate_group(plan, [
        _prepared_leg("put", "20261109", "1.26"),
        _prepared_leg("call", "20261109", "1.16"),
    ])

    adapter.release_group("group-terminal")
    adapter.release_group("group-terminal")

    assert adapter._reserved == {}
    assert adapter._reserved_entry_fees == {}
    assert adapter._group_expiry_by_id == {}


def test_s7_two_group_pending_and_terminal_lifecycle_keeps_reservations_isolated():
    adapter = _adapter()
    adapter.bind_run_id("S7-TWO-GROUP-PENDING-LIFECYCLE")
    plans = {
        group_id: SimpleNamespace(
            strategy_id="track7_volatility_skew_weekly_insurance",
            purpose="WEEKLY_INSURANCE_ENTRY",
            group_id=group_id,
        )
        for group_id in ("group-pending", "group-open")
    }
    for group_id, expiry, put_ask, call_ask in (
        ("group-pending", "20261109", "1.26", "1.16"),
        ("group-open", "20261112", "2.42", "2.20"),
    ):
        adapter.validate_group(plans[group_id], [
            _prepared_leg("put", expiry, put_ask),
            _prepared_leg("call", expiry, call_ask),
        ])

    assert set(adapter._reserved) == {"group-pending", "group-open"}

    # Group A is position-flat but still has a pending entry order.
    pending_result = SimpleNamespace(pending_legs=1)
    assert not _should_release_track7_validation_reservation(
        pending_result, group_has_open_lots=False,
    )

    # Group B has no pending order, but its PositionLot is still open.
    terminal_order_result = SimpleNamespace(pending_legs=0)
    assert not _should_release_track7_validation_reservation(
        terminal_order_result, group_has_open_lots=True,
    )

    # Group B closes independently; Group A's pending reservation remains.
    assert _should_release_track7_validation_reservation(
        terminal_order_result, group_has_open_lots=False,
    )
    adapter.release_group("group-open")
    assert set(adapter._reserved) == {"group-pending"}
    assert set(adapter._reserved_entry_fees) == {"group-pending"}
    assert set(adapter._group_expiry_by_id) == {"group-pending"}

    # A pending order can resolve while a partial PositionLot remains open.
    assert not _should_release_track7_validation_reservation(
        terminal_order_result, group_has_open_lots=True,
    )
    assert set(adapter._reserved) == {"group-pending"}

    # Only after both pending orders and open lots are absent may Group A release.
    assert _should_release_track7_validation_reservation(
        terminal_order_result, group_has_open_lots=False,
    )
    adapter.release_group("group-pending")
    adapter.release_group("group-pending")
    assert adapter._reserved == {}
    assert adapter._reserved_entry_fees == {}
    assert adapter._group_expiry_by_id == {}

    # Capacity is reusable only after both independent group reservations release.
    next_plan = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        purpose="WEEKLY_INSURANCE_ENTRY",
        group_id="group-next",
    )
    adapter.validate_group(next_plan, [
        _prepared_leg("put", "20261116", "1.26"),
        _prepared_leg("call", "20261116", "1.16"),
    ])
    assert set(adapter._reserved) == {"group-next"}


def _freshness_fixture(*, include_identity_quote: bool):
    adapter = _adapter()
    adapter.bind_run_id("S7-IDENTITY-FRESHNESS-TEST")
    instrument_id = "SYNTHETIC_CONTRACT:WEEKLY-PUT"
    timestamp = "2026-11-05T10:00:00+09:00"
    identity = SimpleNamespace(
        instrument_id=instrument_id,
        shrn_iscd=instrument_id,
        stnd_iscd=None,
        option_type="PUT",
        strike=Decimal("1102.5"),
        expiry="20261112",
        contract_multiplier=Decimal("250000"),
    )
    correct_quote = {
        "instrument_id": instrument_id,
        "option_type": "PUT",
        "strike": 1102.5,
        "expiry": "20261112",
        "bid": 0.55,
        "ask": 0.57,
        "last": 0.56,
        "timestamp": timestamp,
        "contract_multiplier": 250000.0,
        "source": "SYNTHETIC:DERIVED_SCENARIO",
    }
    # Same strike/expiry monthly quote deliberately differs from the weekly quote.
    monthly_quote = {
        "bid": 6.23,
        "ask": 6.30,
        "last": 6.27,
        "timestamp": timestamp,
        "contract_multiplier": 250000.0,
    }
    market = SimpleNamespace(
        option_quotes={("PUT", 1102.5, "20261112"): monthly_quote},
        option_quotes_by_instrument_id=(
            {instrument_id: correct_quote} if include_identity_quote else {}
        ),
    )
    option_master = SimpleNamespace(
        get_contract_identity=lambda symbol: identity if symbol == instrument_id else None
    )
    synthetic_sources = SimpleNamespace(_tick=SimpleNamespace(timestamp=timestamp))
    plan = SimpleNamespace(strategy_id="track7_volatility_skew_weekly_insurance")
    command = SimpleNamespace(instrument_id=instrument_id, broker_symbol=instrument_id)
    return adapter, plan, identity, command, option_master, market, synthetic_sources


def test_s7_freshness_uses_exact_weekly_identity_quote_not_ambiguous_strike_quote():
    adapter, plan, identity, command, master, market, sources = _freshness_fixture(
        include_identity_quote=True
    )

    verdict = adapter.freshness_verdict(
        plan=plan, identity=identity, command=command,
        option_master=master, market=market, synthetic_sources=sources,
    )

    assert verdict.status.value == "FRESH"
    assert verdict.reason == "S7_MANIFEST_BOUND_SYNTHETIC_QUOTE"


def test_s7_freshness_fails_closed_when_only_same_strike_monthly_quote_exists():
    adapter, plan, identity, command, master, market, sources = _freshness_fixture(
        include_identity_quote=False
    )

    verdict = adapter.freshness_verdict(
        plan=plan, identity=identity, command=command,
        option_master=master, market=market, synthetic_sources=sources,
    )

    assert verdict.status.value == "UNKNOWN"
    assert verdict.reason == "S7_SYNTHETIC_IDENTITY_QUOTE_MISSING"

def test_track7_validation_execution_fee_uses_shared_public_option_fee_model():
    from environments.high_speed.validation_only_option_fee_model import calculate_option_fee

    command = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        asset_type="OPTION",
        contract_multiplier=Decimal("250000"),
    )
    expected = calculate_option_fee(Decimal("0.57"), Decimal("250000"), 1)

    actual = calculate_track7_validation_execution_fee(command, Decimal("0.57"), 1)

    assert actual == Decimal(str(expected["total_fee_krw"]))
    assert actual > 0


def test_track7_validation_execution_fee_is_zero_for_other_strategies():
    command = SimpleNamespace(
        strategy_id="track6_daily_tail_insurance",
        asset_type="OPTION",
        contract_multiplier=Decimal("250000"),
    )

    assert calculate_track7_validation_execution_fee(command, Decimal("0.57"), 1) == Decimal("0")


def test_track7_validation_execution_fee_fails_closed_for_non_option_or_missing_multiplier():
    non_option = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        asset_type="FUTURES",
        contract_multiplier=Decimal("250000"),
    )
    missing_multiplier = SimpleNamespace(
        strategy_id="track7_volatility_skew_weekly_insurance",
        asset_type="OPTION",
        contract_multiplier=None,
    )

    with pytest.raises(ValueError, match="TRACK7_VALIDATION_EXECUTION_FEE_OPTION_REQUIRED"):
        calculate_track7_validation_execution_fee(non_option, Decimal("0.57"), 1)
    with pytest.raises(ValueError, match="TRACK7_VALIDATION_EXECUTION_FEE_MULTIPLIER_REQUIRED"):
        calculate_track7_validation_execution_fee(missing_multiplier, Decimal("0.57"), 1)

def test_prime_option_quote_accepts_datetime_timestamp_and_builds_identity_bound_orderbook():
    sources = SyntheticRuntimeSources()
    observed_at = datetime(2026, 11, 5, 9, 0, tzinfo=timezone.utc)
    symbol = "SYNTHETIC_CONTRACT:track5_test:20261112:CALL:880"
    tick = SimpleNamespace(
        instrument_id=symbol,
        timestamp=observed_at,
        bid_price=Decimal("4.0"),
        ask_price=Decimal("4.2"),
        last_price=Decimal("4.1"),
        option_type="CALL",
        strike_price=Decimal("880"),
        expiry="20261112",
        contract_multiplier=Decimal("250000"),
        volume=5,
        bid_quantity=2,
        ask_quantity=3,
    )

    sources.prime_option_quote(tick)
    sources._tick = SimpleNamespace(timestamp=observed_at.isoformat())
    book = sources.get_order_book(symbol)

    assert sources.max_quote_age_seconds == 5
    assert book is not None
    assert book.observed_at == observed_at
    assert book.bid_levels[0].quantity == Decimal("2")
    assert book.ask_levels[0].quantity == Decimal("3")
    assert book.source.endswith(":identity-bound")
