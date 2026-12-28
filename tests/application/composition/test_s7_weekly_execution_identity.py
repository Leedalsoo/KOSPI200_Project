from decimal import Decimal
from types import SimpleNamespace

import pytest

from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge


STRATEGY_ID = "track7_volatility_skew_weekly_insurance"


def _identity(symbol, *, series, family="STANDARD"):
    return SimpleNamespace(
        shrn_iscd=symbol,
        expiry="20261112",
        option_type="PUT",
        strike=Decimal("1102.5"),
        contract_multiplier=Decimal("250000"),
        product_series=series,
        instrument_family=family,
    )


def _bridge(identities):
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.option_master = SimpleNamespace(list_contract_identities=lambda: tuple(identities))
    bridge.bundle = SimpleNamespace(
        market=SimpleNamespace(last_tick=SimpleNamespace(expiry="20261112"))
    )
    bridge.option_expiry_source = None
    bridge.validation_order_gate = object()
    bridge.futures_identity_source = None
    return bridge


def _plan_and_leg():
    plan = SimpleNamespace(strategy_id=STRATEGY_ID)
    leg = SimpleNamespace(option_type="PUT", strike=Decimal("1102.5"))
    return plan, leg


def test_s7_execution_identity_resolves_weekly_not_same_strike_monthly():
    monthly = _identity("SYNTHETIC_CONTRACT:MONTHLY", series="MONTHLY")
    weekly = _identity("SYNTHETIC_CONTRACT:WEEKLY", series="THURSDAY_WEEKLY")
    bridge = _bridge((monthly, weekly))
    plan, leg = _plan_and_leg()

    resolved = bridge.identity_for_leg(plan, leg)

    assert resolved.instrument_id == "SYNTHETIC_CONTRACT:WEEKLY"
    assert resolved.identity_source == "OPTION_MASTER"
    assert resolved.contract_multiplier == Decimal("250000")


def test_s7_execution_identity_fails_closed_when_only_monthly_contract_exists():
    bridge = _bridge((_identity("SYNTHETIC_CONTRACT:MONTHLY", series="MONTHLY"),))
    plan, leg = _plan_and_leg()

    with pytest.raises(ValueError, match="TRACK7_WEEKLY_OPTION_IDENTITY_NOT_FOUND_OR_AMBIGUOUS"):
        bridge.identity_for_leg(plan, leg)


def test_s7_execution_identity_fails_closed_when_weekly_contract_is_ambiguous():
    bridge = _bridge((
        _identity("SYNTHETIC_CONTRACT:WEEKLY-A", series="THURSDAY_WEEKLY"),
        _identity("SYNTHETIC_CONTRACT:WEEKLY-B", series="MONDAY_WEEKLY"),
    ))
    plan, leg = _plan_and_leg()

    with pytest.raises(ValueError, match="TRACK7_WEEKLY_OPTION_IDENTITY_NOT_FOUND_OR_AMBIGUOUS"):
        bridge.identity_for_leg(plan, leg)