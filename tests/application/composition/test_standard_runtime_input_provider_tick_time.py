from datetime import datetime, timezone
from types import SimpleNamespace

from application.composition.standard_runtime_input_provider import StandardRuntimeInputProvider
from core.domain.market_models import MarketState
from core.strategy.contracts import StrategyContext, StrategyInput
from core.strategy.standard_registry import build_standard_strategy_registry


def test_provider_prefers_canonical_tick_observed_at_over_cached_market_state_time():
    observed_at = datetime(2026, 10, 8, 13, 30, tzinfo=timezone.utc)
    stale_market_time = datetime(2026, 10, 8, 8, 45, tzinfo=timezone.utc)
    tick = SimpleNamespace(timestamp=None, observed_at=observed_at)
    market_state = SimpleNamespace(as_of=stale_market_time)
    data_snapshot = SimpleNamespace(as_of=stale_market_time)

    assert StandardRuntimeInputProvider._current_tick_as_of(tick, market_state, data_snapshot) == observed_at


def test_provider_parses_validation_tick_timestamp_before_cached_market_state_time():
    tick_time = "2026-10-08T13:30:00+09:00"
    tick = SimpleNamespace(timestamp=tick_time, observed_at=None)
    market_state = SimpleNamespace(as_of=datetime(2026, 10, 8, 8, 45))
    data_snapshot = SimpleNamespace(as_of=datetime(2026, 10, 8, 8, 45))

    assert StandardRuntimeInputProvider._current_tick_as_of(tick, market_state, data_snapshot) == datetime.fromisoformat(tick_time)


def test_s1_provider_declares_manifest_required_market_state_source_available():
    registry = build_standard_strategy_registry(strategy_ids=("TRACK1_TAIL_DEFENSE",))
    strategy = registry.get("TRACK1_TAIL_DEFENSE", "1.2.0")
    market_state = MarketState(
        as_of=datetime(2026, 10, 8, 13, 30, tzinfo=timezone.utc),
        ticks={"KOSPI200": SimpleNamespace(price=100)},
        quality={},
    )
    status = StandardRuntimeInputProvider._track1_validation_data_status(
        payload_available=True,
        market_state_available=bool(market_state.ticks),
    )
    context = StrategyContext(
        market_state=market_state,
        strategy_id="TRACK1_TAIL_DEFENSE",
        input=StrategyInput(payload=SimpleNamespace(), data_status=status),
    )

    assert status["market_state.ticks"] == "AVAILABLE"
    assert registry.prepare("TRACK1_TAIL_DEFENSE", "1.2.0", context) is strategy
