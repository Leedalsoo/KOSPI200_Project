from datetime import datetime, timedelta, timezone
from decimal import Decimal

from application.composition.automated_virtual_runtime_factory import _track3_market_state_timestamp
from contracts.types import CanonicalMarketTick, MarketState
from core.strategy.track3_statistical_arbitrage import Track3StatisticalArbitrage


def test_track3_execution_uses_canonical_market_tick_observed_at() -> None:
    observed_at = datetime(2026, 11, 2, 9, 10, tzinfo=timezone(timedelta(hours=9)))
    tick = CanonicalMarketTick(instrument_id="KOSPI200", observed_at=observed_at, price=Decimal("1010"))
    market_state = MarketState(as_of=observed_at, ticks={"KOSPI200": tick}, quality={})

    assert _track3_market_state_timestamp(tick, market_state) == observed_at.isoformat()


def test_track3_execution_timestamp_falls_back_to_market_state_as_of() -> None:
    observed_at = datetime(2026, 11, 2, 9, 10, tzinfo=timezone(timedelta(hours=9)))
    market_state = MarketState(as_of=observed_at, ticks={}, quality={})

    assert _track3_market_state_timestamp(object(), market_state) == observed_at.isoformat()


def test_track3_reconciles_pending_close_without_open_lots_without_fabricating_fill():
    strategy = Track3StatisticalArbitrage(enabled=True)
    strategy.group_sequence = 7
    strategy.active_position = "SHORT_SPREAD"
    strategy.active_group_id = "ARB-GROUP-7"
    strategy.position_group_legs = [{"group_id": "ARB-GROUP-7"}]
    strategy._exit_pending = True
    strategy._pending_exit_cooldown = 20
    strategy._pending_exit_z_score = 0.1

    strategy.on_no_open_lots_close()

    assert strategy.active_position is None
    assert strategy.active_group_id is None
    assert strategy.position_group_legs == []
    assert strategy._exit_pending is False
    assert strategy.cooldown_ticks == 20
    assert strategy.last_exit_z_score == 0.1
    assert strategy.group_sequence == 7
