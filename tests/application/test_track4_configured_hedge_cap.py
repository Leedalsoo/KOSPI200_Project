from datetime import datetime
from decimal import Decimal

from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4MarketInput


def _input() -> Track4MarketInput:
    return Track4MarketInput(
        observed_at=datetime(2026, 10, 21, 10, 0),
        current_price=Decimal("880"),
        active_vol=Decimal("20"),
        base_vol=Decimal("15"),
        time_str="10:00:00",
        current_delta=Decimal("1000000"),
        current_gamma=Decimal("1"),
        current_pnl=Decimal("0"),
        current_equity=Decimal("1000000"),
        price_history=(Decimal("879"), Decimal("880")),
    )


def test_track4_delta_hedge_blocks_when_configured_max_hedge_qty_is_missing():
    strategy = Track4GammaScalping(enabled=True, capital_gate_min=Decimal("1"), risk_limits_available=True)

    result = strategy.evaluate_delta_hedge(
        _input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=None,
    )

    assert result == ()


def test_track4_delta_hedge_respects_configured_max_hedge_qty():
    strategy = Track4GammaScalping(enabled=True, capital_gate_min=Decimal("1"), risk_limits_available=True)

    result = strategy.evaluate_delta_hedge(
        _input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=2,
        actual_hedge_qty=0,
        pending_hedge_qty=0,
    )

    assert len(result) == 1
    assert result[0].execution_proposal.proposed_quantity == 1
    assert strategy.state.active_hedge_qty == -2


def test_track4_advances_a_multi_contract_target_one_confirmed_contract_per_order():
    strategy = Track4GammaScalping(enabled=True, capital_gate_min=Decimal("1"), risk_limits_available=True)
    data = _input()

    first = strategy.evaluate_delta_hedge(
        data, delta=Decimal("1000000"), deadband=Decimal("0"), equity=Decimal("1000000"),
        max_hedge_qty=5, actual_hedge_qty=0, pending_hedge_qty=0,
    )
    assert len(first) == 1 and first[0].execution_proposal.proposed_quantity == 1
    assert strategy.state.active_hedge_qty == -5

    # Pending order is not a fill: keep the target, but do not stack another order.
    pending = strategy.evaluate_delta_hedge(
        data, delta=Decimal("1000000"), deadband=Decimal("0"), equity=Decimal("1000000"),
        max_hedge_qty=5, actual_hedge_qty=0, pending_hedge_qty=-1,
    )
    assert pending == () and strategy.state.active_hedge_qty == -5

    # Each subsequent market evaluation uses the confirmed actual fill.
    for actual in (-1, -2, -3, -4):
        next_order = strategy.evaluate_delta_hedge(
            data, delta=Decimal("1000000"), deadband=Decimal("0"), equity=Decimal("1000000"),
            max_hedge_qty=5, actual_hedge_qty=actual, pending_hedge_qty=0,
        )
        assert len(next_order) == 1
        assert next_order[0].execution_proposal.proposed_quantity == 1
        assert next_order[0].execution_proposal.side == "SELL"

    # Unwind also advances one contract at a time and waits for each terminal fill.
    assert strategy.evaluate_profit_trailing(
        data, current_pnl=Decimal("50000"), premium_spent=Decimal("10000"),
        actual_hedge_qty=-5, pending_hedge_qty=0,
    ) == ()
    first_close = strategy.evaluate_profit_trailing(
        data, current_pnl=Decimal("40000"), premium_spent=Decimal("10000"),
        actual_hedge_qty=-5, pending_hedge_qty=0,
    )
    assert len(first_close) == 1
    assert first_close[0].execution_proposal.proposed_quantity == 1
    assert first_close[0].execution_proposal.side == "BUY"
    strategy.on_execution_result(
        "UNWIND_FUT_HEDGE",
        type("Result", (), {"group_complete": True, "position_flat": False, "pending_legs": 0})(),
    )
    next_close = strategy.evaluate_delta_hedge(
        data, delta=Decimal("1000000"), deadband=Decimal("0"), equity=Decimal("1000000"),
        max_hedge_qty=5, actual_hedge_qty=-4, pending_hedge_qty=0,
    )
    assert len(next_close) == 1
    assert next_close[0].execution_proposal.proposed_quantity == 1
    assert next_close[0].execution_proposal.side == "BUY"
