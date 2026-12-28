from decimal import Decimal
from types import SimpleNamespace

import pytest

from application.composition.validation_only_execution_fee_dispatcher import (
    build_validation_only_execution_fee_calculator,
)


def _command(strategy_id, asset_type="OPTION", multiplier=250000):
    return SimpleNamespace(
        strategy_id=strategy_id,
        asset_type=asset_type,
        contract_multiplier=Decimal(str(multiplier)) if multiplier is not None else None,
    )


def test_dispatcher_routes_s7_to_shared_public_option_fee_model():
    calculate = build_validation_only_execution_fee_calculator(track6_enabled=False, track7_enabled=True)

    fee = calculate(_command("track7_volatility_skew_weekly_insurance"), Decimal("0.57"), 1)

    assert fee > 0


def test_dispatcher_routes_s6_and_s7_without_overwriting_either_calculator():
    calculate = build_validation_only_execution_fee_calculator(track6_enabled=True, track7_enabled=True)

    s6_fee = calculate(_command("track6_daily_tail_insurance"), Decimal("0.57"), 1)
    s7_fee = calculate(_command("track7_volatility_skew_weekly_insurance"), Decimal("0.57"), 1)

    assert s6_fee > 0
    assert s7_fee > 0


def test_dispatcher_preserves_fallback_for_other_strategies():
    fallback = lambda command, price, quantity: Decimal("123")
    calculate = build_validation_only_execution_fee_calculator(
        track6_enabled=True, track7_enabled=True, fallback=fallback,
    )

    assert calculate(_command("track4_gamma_scalping"), Decimal("1"), 1) == Decimal("123")


def test_dispatcher_returns_zero_for_other_strategies_without_fallback():
    calculate = build_validation_only_execution_fee_calculator(track6_enabled=False, track7_enabled=True)

    assert calculate(_command("track4_gamma_scalping"), Decimal("1"), 1) == Decimal("0")


def test_dispatcher_fails_closed_when_s7_option_multiplier_is_missing():
    calculate = build_validation_only_execution_fee_calculator(track6_enabled=False, track7_enabled=True)

    with pytest.raises(ValueError, match="TRACK7_VALIDATION_EXECUTION_FEE_MULTIPLIER_REQUIRED"):
        calculate(_command("track7_volatility_skew_weekly_insurance", multiplier=None), Decimal("0.57"), 1)


def test_dispatcher_routes_s2_to_injected_validation_only_fee_model():
    calculate = build_validation_only_execution_fee_calculator(
        track6_enabled=False, track7_enabled=False,
        track2_calculator=lambda command, price, quantity: Decimal("1000") * quantity,
    )
    fee = calculate(_command("track2_asymmetric_trap"), Decimal("0.55"), 1)
    assert fee == Decimal("1000")


def test_dispatcher_preserves_s2_fee_scope_and_other_strategy_fallback():
    calculate = build_validation_only_execution_fee_calculator(
        track6_enabled=False, track7_enabled=False,
        track2_calculator=lambda command, price, quantity: Decimal("1000") * quantity,
        fallback=lambda command, price, quantity: Decimal("17"),
    )
    assert calculate(_command("track2_asymmetric_trap"), Decimal("0.55"), 2) == Decimal("2000")
    assert calculate(_command("track4_gamma_scalping"), Decimal("1"), 1) == Decimal("17")
