from __future__ import annotations

from decimal import Decimal
from typing import Any, Callable


def build_validation_only_execution_fee_calculator(
    *, track6_enabled: bool, track7_enabled: bool,
    track2_calculator: Callable[[Any, Any, int], Any] | None = None,
    fallback: Callable[[Any, Any, int], Any] | None = None,
):
    """Compose strategy-scoped synthetic execution fees without changing operational defaults."""
    calculators = {}
    if track2_calculator is not None:
        calculators["track2_asymmetric_trap"] = track2_calculator
    if track6_enabled:
        from environments.high_speed.validation_only_track6_execution import (
            calculate_track6_validation_execution_fee,
        )
        calculators["track6_daily_tail_insurance"] = calculate_track6_validation_execution_fee
    if track7_enabled:
        from environments.high_speed.validation_only_track7_execution import (
            calculate_track7_validation_execution_fee,
        )
        calculators["track7_volatility_skew_weekly_insurance"] = calculate_track7_validation_execution_fee

    def calculate(command: Any, execution_price: Any, quantity: int) -> Decimal:
        strategy_id = str(getattr(command, "strategy_id", ""))
        calculator = calculators.get(strategy_id)
        if calculator is not None:
            result = calculator(command, execution_price, quantity)
        elif fallback is not None:
            result = fallback(command, execution_price, quantity)
        else:
            result = Decimal("0")
        if result is None:
            raise ValueError("VALIDATION_ONLY_EXECUTION_FEE_MISSING")
        fee = Decimal(str(result))
        if not fee.is_finite() or fee < 0:
            raise ValueError("VALIDATION_ONLY_EXECUTION_FEE_INVALID")
        return fee

    return calculate
