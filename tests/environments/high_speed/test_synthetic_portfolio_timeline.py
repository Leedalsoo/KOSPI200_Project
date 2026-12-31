from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from environments.high_speed import synthetic_portfolio_timeline as timeline_module
from environments.high_speed.synthetic_portfolio_timeline import (
    SyntheticPortfolioReplaySource,
    SyntheticPortfolioReplayTimeline,
)


def _tick(timestamp, instrument_id, *, spot="500", bid="1.0", ask="1.1", last="1.05", volume=1):
    return SimpleNamespace(
        timestamp=timestamp,
        instrument_id=instrument_id,
        underlying_price=Decimal(spot),
        expiry="20261210",
        option_type="CALL",
        strike_price=Decimal("500"),
        bid_price=Decimal(bid),
        ask_price=Decimal(ask),
        last_price=Decimal(last),
        volume=volume,
        contract_multiplier=Decimal("250000"),
        delta=Decimal("0.5"),
        gamma=Decimal("0.01"),
    )


class _Runner:
    events_by_root = {}

    def __init__(self, root, *, synthetic_adapter):
        self.root = Path(root)
        self.synthetic_adapter = synthetic_adapter

    def events(self):
        yield from self.events_by_root[self.root]


def _source(root, strategy_id):
    root.mkdir()
    return SyntheticPortfolioReplaySource(strategy_id, root, SimpleNamespace(root=root))


def test_timeline_merges_same_timestamp_sources_deterministically(tmp_path, monkeypatch):
    first = _source(tmp_path / "s1", "strategy_1")
    second = _source(tmp_path / "s2", "strategy_2")
    t0 = "2026-12-01T09:00:00+09:00"
    t1 = "2026-12-01T09:00:01+09:00"
    _Runner.events_by_root = {
        first.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:S1"), _tick(t1, "SYNTHETIC_CONTRACT:S1")),
        second.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:S2"),),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    batches = tuple(SyntheticPortfolioReplayTimeline((first, second)).batches())

    assert len(batches) == 2
    assert batches[0].source_strategy_ids == ("strategy_1", "strategy_2")
    assert tuple(t.instrument_id for t in batches[0].option_ticks) == (
        "SYNTHETIC_CONTRACT:S1", "SYNTHETIC_CONTRACT:S2",
    )
    assert batches[1].source_strategy_ids == ("strategy_1",)


def test_timeline_rejects_different_underlying_prices_at_same_time(tmp_path, monkeypatch):
    first = _source(tmp_path / "s1", "strategy_1")
    second = _source(tmp_path / "s2", "strategy_2")
    t0 = "2026-12-01T09:00:00+09:00"
    _Runner.events_by_root = {
        first.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:S1", spot="500"),),
        second.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:S2", spot="501"),),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_UNDERLYING_PRICE_CONFLICT"):
        tuple(SyntheticPortfolioReplayTimeline((first, second)).batches())


def test_timeline_rejects_duplicate_instrument_quote_conflict(tmp_path, monkeypatch):
    first = _source(tmp_path / "s1", "strategy_1")
    second = _source(tmp_path / "s2", "strategy_2")
    t0 = "2026-12-01T09:00:00+09:00"
    _Runner.events_by_root = {
        first.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:SHARED", bid="1.0"),),
        second.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:SHARED", bid="1.2"),),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_DUPLICATE_QUOTE_CONFLICT"):
        tuple(SyntheticPortfolioReplayTimeline((first, second)).batches())


def test_timeline_rejects_naive_timestamps_and_unsorted_source(tmp_path, monkeypatch):
    source = _source(tmp_path / "s1", "strategy_1")
    _Runner.events_by_root = {
        source.dataset: (
            _tick("2026-12-01T09:00:01+09:00", "SYNTHETIC_CONTRACT:S1"),
            _tick("2026-12-01T09:00:00+09:00", "SYNTHETIC_CONTRACT:S1"),
        ),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_SOURCE_TIMESTAMP_ORDER_INVALID"):
        tuple(SyntheticPortfolioReplayTimeline((source,)).batches())


def test_publish_batch_primes_every_quote_before_publishing_each_source_tick():
    from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioMarketBatch

    t0 = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    ticks = (_tick(t0.isoformat(), "SYNTHETIC_CONTRACT:S1"), _tick(t0.isoformat(), "SYNTHETIC_CONTRACT:S2"))
    calls = []
    runtime_sources = SimpleNamespace(
        source_name="SYNTHETIC:portfolio",
        prime_option_quote=lambda tick: calls.append(("prime", tick.instrument_id)),
        set_tick=lambda tick: calls.append(("set", tick.instrument_id)),
    )
    market = SimpleNamespace(
        register_replay_option_quote=lambda **kwargs: calls.append(("register", kwargs["symbol"])),
        publish_replay_tick=lambda tick: calls.append(("publish", tick.instrument_id)),
    )
    batch = SyntheticPortfolioMarketBatch(t0, ticks[0], ticks, ("strategy_1", "strategy_2"))

    SyntheticPortfolioReplayTimeline.publish_batch(batch, market=market, runtime_sources=runtime_sources)

    assert calls == [
        ("prime", "SYNTHETIC_CONTRACT:S1"),
        ("register", "SYNTHETIC_CONTRACT:S1"),
        ("prime", "SYNTHETIC_CONTRACT:S2"),
        ("register", "SYNTHETIC_CONTRACT:S2"),
        ("set", "SYNTHETIC_CONTRACT:S1"),
        ("publish", "SYNTHETIC_CONTRACT:S1"),
        ("set", "SYNTHETIC_CONTRACT:S2"),
        ("publish", "SYNTHETIC_CONTRACT:S2"),
    ]


def test_publish_batch_keeps_quote_only_sidecar_out_of_runtime_analytics_tick():
    from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioMarketBatch

    t0 = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    trade = _tick(t0.isoformat(), "SYNTHETIC_CONTRACT:BASE")
    quote_only = _tick(t0.isoformat(), "SYNTHETIC_CONTRACT:S2_QUOTE", volume=None)
    calls = []
    runtime_sources = SimpleNamespace(
        source_name="SYNTHETIC:portfolio",
        prime_option_quote=lambda tick: calls.append(("prime", tick.instrument_id)),
        set_tick=lambda tick: calls.append(("set", tick.instrument_id)),
    )
    market = SimpleNamespace(
        register_replay_option_quote=lambda **kwargs: calls.append(("register", kwargs["symbol"])),
        publish_replay_tick=lambda tick: calls.append(("publish", tick.instrument_id)),
    )
    batch = SyntheticPortfolioMarketBatch(t0, trade, (trade, quote_only), ("a23_common_market", "track2_asymmetric_trap"))

    SyntheticPortfolioReplayTimeline.publish_batch(batch, market=market, runtime_sources=runtime_sources)

    assert ("set", "SYNTHETIC_CONTRACT:BASE") in calls
    assert ("set", "SYNTHETIC_CONTRACT:S2_QUOTE") not in calls
    assert ("prime", "SYNTHETIC_CONTRACT:S2_QUOTE") in calls
    assert ("register", "SYNTHETIC_CONTRACT:S2_QUOTE") in calls
    assert ("publish", "SYNTHETIC_CONTRACT:S2_QUOTE") not in calls


def test_timeline_explicit_greeks_rebase_aligns_underlying_and_reprices_quotes(tmp_path, monkeypatch):
    anchor = _source(tmp_path / "anchor", "strategy_anchor")
    shifted = _source(tmp_path / "shifted", "strategy_shifted")
    t0 = "2026-12-01T09:00:00+09:00"
    _Runner.events_by_root = {
        anchor.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:ANCHOR", spot="500"),),
        shifted.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:SHIFTED", spot="506", bid="10.0", ask="10.2", last="10.1"),),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    timeline = SyntheticPortfolioReplayTimeline(
        (anchor, shifted), anchor_strategy_id="strategy_anchor", rebase_to_anchor=True,
    )
    batch = next(timeline.batches())
    rebased = next(tick for tick in batch.option_ticks if tick.instrument_id.endswith("SHIFTED"))

    assert rebased.underlying_price == Decimal("500")
    assert rebased.bid_price == Decimal("7.18")
    assert rebased.ask_price == Decimal("7.38")
    assert rebased.delta == Decimal("0.44")
    assert batch.rebase_audit == (("strategy_shifted", "-6"),)
    assert {tick.underlying_price for tick in batch.option_ticks} == {Decimal("500")}


def test_timeline_rebase_fails_closed_without_valid_greeks(tmp_path, monkeypatch):
    anchor = _source(tmp_path / "anchor", "strategy_anchor")
    shifted = _source(tmp_path / "shifted", "strategy_shifted")
    t0 = "2026-12-01T09:00:00+09:00"
    invalid = _tick(t0, "SYNTHETIC_CONTRACT:SHIFTED", spot="506")
    invalid.delta = None
    _Runner.events_by_root = {
        anchor.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:ANCHOR", spot="500"),),
        shifted.dataset: (invalid,),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    timeline = SyntheticPortfolioReplayTimeline(
        (anchor, shifted), anchor_strategy_id="strategy_anchor", rebase_to_anchor=True,
    )
    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_REBASE_GREEKS_OR_QUOTES_INVALID"):
        next(timeline.batches())


def test_timeline_rebase_requires_explicit_anchor_mode(tmp_path):
    source = _source(tmp_path / "anchor", "strategy_anchor")
    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_ANCHOR_REQUIRES_EXPLICIT_REBASE_MODE"):
        SyntheticPortfolioReplayTimeline((source,), anchor_strategy_id="strategy_anchor")


def test_timeline_uses_deterministic_fallback_when_preferred_anchor_has_no_event(tmp_path, monkeypatch):
    preferred = _source(tmp_path / "preferred", "strategy_preferred")
    fallback = _source(tmp_path / "fallback", "strategy_fallback")
    t0 = "2026-12-01T09:00:00+09:00"
    _Runner.events_by_root = {
        preferred.dataset: (),
        fallback.dataset: (_tick(t0, "SYNTHETIC_CONTRACT:FALLBACK", spot="501"),),
    }
    monkeypatch.setattr(timeline_module, "HighSpeedReplayRunner", _Runner)

    timeline = SyntheticPortfolioReplayTimeline(
        (preferred, fallback), anchor_strategy_id="strategy_preferred", rebase_to_anchor=True,
    )
    batch = next(timeline.batches())

    assert batch.anchor_strategy_id == "strategy_fallback"
    assert batch.anchor_tick.instrument_id == "SYNTHETIC_CONTRACT:FALLBACK"


def test_publish_batch_restores_explicit_context_tick_after_all_source_events():
    from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioMarketBatch

    t0 = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    base = _tick(t0.isoformat(), "SYNTHETIC_CONTRACT:BASE")
    other = _tick(t0.isoformat(), "SYNTHETIC_CONTRACT:OTHER")
    calls = []
    runtime_sources = SimpleNamespace(
        source_name="SYNTHETIC:portfolio",
        prime_option_quote=lambda tick: None,
        set_tick=lambda tick: calls.append(("set", tick.instrument_id)),
    )
    market = SimpleNamespace(
        register_replay_option_quote=lambda **kwargs: None,
        publish_replay_tick=lambda tick: calls.append(("publish", tick.instrument_id)),
    )
    batch = SyntheticPortfolioMarketBatch(t0, base, (base, other), ("BASE", "S6"))

    SyntheticPortfolioReplayTimeline.publish_batch(
        batch, market=market, runtime_sources=runtime_sources, context_tick=base,
    )

    assert calls[-1] == ("set", "SYNTHETIC_CONTRACT:BASE")
    assert calls.count(("publish", "SYNTHETIC_CONTRACT:BASE")) == 1
    assert calls.count(("publish", "SYNTHETIC_CONTRACT:OTHER")) == 1


def test_publish_batch_rejects_context_tick_from_another_timestamp():
    from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioMarketBatch

    t0 = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)
    base = _tick(t0.isoformat(), "SYNTHETIC_CONTRACT:BASE")
    other_time = _tick(datetime(2026, 12, 1, 9, 0, 1, tzinfo=timezone.utc).isoformat(), "SYNTHETIC_CONTRACT:OTHER")
    runtime_sources = SimpleNamespace(
        source_name="SYNTHETIC:portfolio",
        prime_option_quote=lambda tick: None,
        set_tick=lambda tick: None,
    )
    market = SimpleNamespace(
        register_replay_option_quote=lambda **kwargs: None,
        publish_replay_tick=lambda tick: None,
    )
    batch = SyntheticPortfolioMarketBatch(t0, base, (base,), ("BASE",))

    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_CONTEXT_TICK_TIMESTAMP_MISMATCH"):
        SyntheticPortfolioReplayTimeline.publish_batch(
            batch, market=market, runtime_sources=runtime_sources, context_tick=other_time,
        )
