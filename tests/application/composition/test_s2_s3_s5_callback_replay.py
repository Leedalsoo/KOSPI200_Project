from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest

from application.strategy_hub.hub import StrategyHub
from core.strategy.registry import StrategyRegistry

from core.strategy.track2_asymmetric_trap import Track2AsymmetricTrap
from core.strategy.track3_statistical_arbitrage import Track3StatisticalArbitrage
from core.strategy.track5_gap_divergence import Track5GapDivergence, Track5State


def _deliver_then_fail_once(strategy, purpose, result):
    original = strategy.on_execution_result
    calls = 0

    def callback():
        nonlocal calls
        original(purpose, result)
        calls += 1
        if calls == 1:
            raise RuntimeError("SYNTHETIC_CALLBACK_ACK_FAILURE")

    with pytest.raises(RuntimeError, match="SYNTHETIC_CALLBACK_ACK_FAILURE"):
        callback()
    state_after_first_delivery = _snapshot(strategy)
    callback()
    assert _snapshot(strategy) == state_after_first_delivery
    assert calls == 2


def _snapshot(strategy):
    if isinstance(strategy, Track2AsymmetricTrap):
        return (
            strategy._trap_active, strategy._entry_pending, strategy._entry_price,
            strategy._entry_instrument, strategy._entry_strike,
            strategy._high_pnl_ratio, strategy._pending_exit_reason,
            strategy._exit_pending, strategy._short_switched,
        )
    if isinstance(strategy, Track3StatisticalArbitrage):
        return (
            strategy.active_position, strategy.active_group_id,
            tuple(strategy.position_group_legs), strategy.cooldown_ticks,
            strategy.holding_ticks, strategy.last_exit_z_score,
            strategy.group_integrity, strategy._exit_pending,
            strategy._pending_exit_cooldown, strategy._pending_exit_z_score,
        )
    return strategy.state


def test_s2_trap_close_callback_replay_after_post_mutation_failure_is_idempotent():
    strategy = Track2AsymmetricTrap()
    strategy._trap_active = True
    strategy._entry_price = Decimal("100")
    strategy._entry_instrument = "SYNTHETIC_CONTRACT:PUT-880"
    strategy._entry_strike = Decimal("880")
    strategy._high_pnl_ratio = Decimal("1.25")
    strategy._pending_exit_reason = "STOP_LOSS"
    strategy._exit_pending = True
    result = SimpleNamespace(group_complete=True, position_flat=True)

    _deliver_then_fail_once(strategy, "TRAP_CLOSE", result)

    assert strategy._trap_active is False
    assert strategy._exit_pending is False
    assert strategy._entry_price is None
    assert strategy._entry_instrument is None
    assert strategy._entry_strike is None


def test_s3_stat_arb_close_callback_replay_after_post_mutation_failure_is_idempotent():
    strategy = Track3StatisticalArbitrage()
    strategy.active_position = "SHORT_SPREAD"
    strategy.active_group_id = "SYNTHETIC_GROUP:S3-01"
    strategy.position_group_legs = [{"leg_id": "FUTURES", "quantity": 1}]
    strategy.holding_ticks = 9
    strategy.group_integrity = False
    strategy._exit_pending = True
    strategy._pending_exit_cooldown = 5
    strategy._pending_exit_z_score = 0.15
    result = SimpleNamespace(group_complete=True, position_flat=True)

    _deliver_then_fail_once(strategy, "CLOSE_STAT_ARB", result)

    assert strategy.active_position is None
    assert strategy.active_group_id is None
    assert strategy.position_group_legs == []
    assert strategy.cooldown_ticks == 5
    assert strategy.last_exit_z_score == 0.15
    assert strategy._exit_pending is False


def test_s5_terminal_close_callback_replay_after_post_mutation_failure_is_idempotent():
    strategy = Track5GapDivergence()
    strategy.state = Track5State(
        is_active=True,
        direction="SHORT",
        entry_price=Decimal("100"),
        target_price=Decimal("98"),
        stop_loss_price=Decimal("103"),
        option_type="CALL",
        selected_strike=Decimal("880"),
        futures_side="SELL",
    )
    report = SimpleNamespace(
        status="FILLED",
        filled_quantity=2,
        remaining_quantity=0,
        execution_id="SYNTHETIC-EXEC-S5-001",
        execution_timestamp=datetime(2026, 11, 29, 9, 1, tzinfo=timezone.utc),
        execution_price=Decimal("2.5"),
    )
    result = SimpleNamespace(reports=(report,), group_complete=True, position_flat=True)

    _deliver_then_fail_once(strategy, "TRACK5_GAP_HEDGE_TERMINAL_EXIT", result)

    assert strategy.state == Track5State()


def _deliver_through_strategy_hub_then_fail_once(strategy, purpose, result):
    original = strategy.on_execution_result
    calls = 0

    def callback(callback_purpose, callback_result):
        nonlocal calls
        original(callback_purpose, callback_result)
        calls += 1
        if calls == 1:
            raise RuntimeError("SYNTHETIC_STRATEGYHUB_CALLBACK_ACK_FAILURE")

    strategy.on_execution_result = callback
    registry = StrategyRegistry()
    registry.register(strategy)
    hub = StrategyHub(registry, ((strategy.strategy_id, strategy.version),))

    with pytest.raises(RuntimeError, match="SYNTHETIC_STRATEGYHUB_CALLBACK_ACK_FAILURE"):
        hub.on_execution_result(strategy.strategy_id, purpose, result)
    state_after_first_delivery = _snapshot(strategy)
    hub.on_execution_result(strategy.strategy_id, purpose, result)

    assert _snapshot(strategy) == state_after_first_delivery
    assert calls == 2


def test_s2_strategyhub_trap_close_callback_replay_after_post_mutation_failure_is_idempotent():
    strategy = Track2AsymmetricTrap()
    strategy._trap_active = True
    strategy._entry_price = Decimal("100")
    strategy._entry_instrument = "SYNTHETIC_CONTRACT:PUT-880"
    strategy._entry_strike = Decimal("880")
    strategy._high_pnl_ratio = Decimal("1.25")
    strategy._pending_exit_reason = "STOP_LOSS"
    strategy._exit_pending = True
    result = SimpleNamespace(group_complete=True, position_flat=True)

    _deliver_through_strategy_hub_then_fail_once(strategy, "TRAP_CLOSE", result)

    assert strategy._trap_active is False
    assert strategy._exit_pending is False


def test_s3_strategyhub_stat_arb_close_callback_replay_after_post_mutation_failure_is_idempotent():
    strategy = Track3StatisticalArbitrage()
    strategy.active_position = "SHORT_SPREAD"
    strategy.active_group_id = "SYNTHETIC_GROUP:S3-01"
    strategy.position_group_legs = [{"leg_id": "FUTURES", "quantity": 1}]
    strategy.holding_ticks = 9
    strategy.group_integrity = False
    strategy._exit_pending = True
    strategy._pending_exit_cooldown = 5
    strategy._pending_exit_z_score = 0.15
    result = SimpleNamespace(group_complete=True, position_flat=True)

    _deliver_through_strategy_hub_then_fail_once(strategy, "CLOSE_STAT_ARB", result)

    assert strategy.active_position is None
    assert strategy.active_group_id is None
    assert strategy.position_group_legs == []
    assert strategy.cooldown_ticks == 5
    assert strategy.last_exit_z_score == 0.15


def test_s5_strategyhub_terminal_close_callback_replay_after_post_mutation_failure_is_idempotent():
    strategy = Track5GapDivergence()
    strategy.state = Track5State(
        is_active=True,
        direction="SHORT",
        entry_price=Decimal("100"),
        target_price=Decimal("98"),
        stop_loss_price=Decimal("103"),
        option_type="CALL",
        selected_strike=Decimal("880"),
        futures_side="SELL",
    )
    report = SimpleNamespace(
        status="FILLED",
        filled_quantity=2,
        remaining_quantity=0,
        execution_id="SYNTHETIC-EXEC-S5-HUB-001",
        execution_timestamp=datetime(2026, 11, 29, 9, 1, tzinfo=timezone.utc),
        execution_price=Decimal("2.5"),
    )
    result = SimpleNamespace(reports=(report,), group_complete=True, position_flat=True)

    _deliver_through_strategy_hub_then_fail_once(
        strategy, "TRACK5_GAP_HEDGE_TERMINAL_EXIT", result,
    )

    assert strategy.state == Track5State()
