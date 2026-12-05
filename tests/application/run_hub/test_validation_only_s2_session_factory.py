
from datetime import UTC, datetime

import pytest

from application.run_hub.contracts import RunContext
from application.run_hub.virtual_session_factory import create_virtual_run_session


def _context(*, environment="VIRTUAL", scenario="CALM"):
    return RunContext(
        run_id="SYNTHETIC:T10:SESSION-GUARD",
        environment=environment,
        scenario=scenario,
    )


def test_t10_s2_replay_requires_virtual_environment_before_startup(tmp_path):
    with pytest.raises(ValueError, match="T10_S2_REPLAY_VIRTUAL_ENVIRONMENT_REQUIRED"):
        create_virtual_run_session(
            _context(environment="LIVE"),
            option_master=object(),
            validation_only_s2_replay=True,
            validation_only_s2_original_source_root=tmp_path,
        )


def test_t10_s2_replay_requires_explicit_scenario_before_startup(tmp_path):
    with pytest.raises(ValueError, match="T10_S2_REPLAY_CALM_SCENARIO_REQUIRED"):
        create_virtual_run_session(
            _context(scenario="HIGH_VOLATILITY"),
            option_master=object(),
            validation_only_s2_replay=True,
            validation_only_s2_original_source_root=tmp_path,
        )


def test_t10_s2_replay_requires_original_source_root_before_startup():
    with pytest.raises(ValueError, match="T10_S2_REPLAY_ORIGINAL_SOURCE_ROOT_REQUIRED"):
        create_virtual_run_session(
            _context(),
            option_master=None,
            validation_only_s2_replay=True,
        )


def test_t10_s2_replay_owns_supervisor_factory_before_startup(tmp_path):
    with pytest.raises(ValueError, match="T10_S2_REPLAY_SUPERVISOR_IS_FACTORY_MANAGED"):
        create_virtual_run_session(
            _context(),
            option_master=object(),
            runtime_evidence_supervisor=object(),
            validation_only_s2_replay=True,
            validation_only_s2_original_source_root=tmp_path,
        )


def test_t10_original_source_root_requires_explicit_replay_mode(tmp_path):
    with pytest.raises(ValueError, match="T10_S2_SOURCE_ROOT_REQUIRES_EXPLICIT_REPLAY_MODE"):
        create_virtual_run_session(
            _context(),
            option_master=object(),
            validation_only_s2_original_source_root=tmp_path,
        )


def test_t10_s2_replay_rejects_external_option_master_to_prevent_lookahead(tmp_path):
    with pytest.raises(ValueError, match="T10_S2_REPLAY_EXTERNAL_OPTION_MASTER_FORBIDDEN"):
        create_virtual_run_session(
            _context(),
            option_master=object(),
            validation_only_s2_replay=True,
            validation_only_s2_original_source_root=tmp_path,
        )


def test_t10_s2_replay_rejects_unscoped_historical_store(tmp_path):
    context = RunContext(
        run_id="SYNTHETIC:T10:SESSION-GUARD",
        environment="VIRTUAL",
        scenario="CALM",
        historical_store_path=str(tmp_path / "historical.observations.jsonl"),
    )
    with pytest.raises(ValueError, match="T10_S2_REPLAY_USES_PINNED_SCENARIO_TICK_ONLY"):
        create_virtual_run_session(
            context,
            option_master=None,
            validation_only_s2_replay=True,
            validation_only_s2_original_source_root=tmp_path,
        )


def test_t10_s2_replay_rejects_strategy_execution_configuration(tmp_path):
    context = RunContext(
        run_id="SYNTHETIC:T10:SESSION-GUARD",
        environment="VIRTUAL",
        scenario="CALM",
        strategy_keys=(("strategy", "example"),),
    )
    with pytest.raises(ValueError, match="T10_S2_REPLAY_STRATEGIES_MUST_BE_EMPTY"):
        create_virtual_run_session(
            context,
            option_master=None,
            validation_only_s2_replay=True,
            validation_only_s2_original_source_root=tmp_path,
        )


from types import SimpleNamespace

from application.run_hub.virtual_session_factory import (
    attach_validation_only_s2_quote_only_replay,
)
from environments.virtual.market.simulator_runtime import VirtualMarketSimulatorRuntime
from tests.application.composition.test_validation_only_s2_quote_only_replay import (
    _loop,
)
from tests.application.composition.test_validation_only_s2_scenario_alternative_provider import (
    _provider,
)


def test_t10_session_attachment_publishes_one_evidence_only_s2_candidate():
    order = []

    class _Supervisor:
        def evaluate(self, tick):
            order.append("supervisor")
            return SimpleNamespace(
                candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
                stop_snapshot=SimpleNamespace(status="ARMED"),
            )

    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=_Supervisor(),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    bundle = SimpleNamespace(market=market)
    loop = _loop(chain.supervisor, order)
    market.subscribe_quote_only(loop.on_quote_only_tick)

    tick = attach_validation_only_s2_quote_only_replay(loop, bundle, chain)
    event = loop.replay_validation_only_s2_candidate()

    assert tick.last_price is None and tick.volume is None
    assert loop.validation_only_s2_replay is True
    assert loop.signal_observation_only is True
    assert len(market.option_quotes) == 4
    assert order == ["supervisor"] * 4
    assert len(event) == 4
    assert {item["u21_leg_role"] for item in event} == {
        "inner_put", "inner_call", "outer_put", "outer_call",
    }
    assert {item["u21_quote_side"] for item in event} == {"BUY", "SELL"}
    assert all(item["u21_policy_decision"] == "PRIMARY_QUOTE_ACCEPTED" for item in event)
    assert all(item["status"] == "EVIDENCE_VALIDATED_NO_EXECUTION" for item in event)
    assert all(item["order_routing"] == "NOT_INVOKED" for item in event)
    assert len({item["u21_derived_quote_digest"] for item in event}) == 4


def test_t10_session_attachment_replays_four_contract_events_with_individual_policy_diagnostics():
    order = []

    class _Supervisor:
        def evaluate(self, tick):
            order.append(("supervisor", tick.leg_role))
            return SimpleNamespace(
                candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
                stop_snapshot=SimpleNamespace(status="ARMED"),
            )

    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(supervisor=_Supervisor(), alternative_provider=alternative)
    market = VirtualMarketSimulatorRuntime(option_master=None)
    bundle = SimpleNamespace(market=market)
    loop = _loop(chain.supervisor, order)
    market.subscribe_quote_only(loop.on_quote_only_tick)

    attach_validation_only_s2_quote_only_replay(loop, bundle, chain)
    events = loop.replay_validation_only_s2_candidate()

    assert len(events) == 4
    assert [event["u21_leg_role"] for event in events] == [
        "inner_put", "inner_call", "outer_put", "outer_call",
    ]
    assert [event["u21_quote_side"] for event in events] == ["BUY", "BUY", "SELL", "SELL"]
    assert all(event["u21_policy_decision"] == "PRIMARY_QUOTE_ACCEPTED" for event in events)
    assert all(event["u21_policy_reason"] == "PRIMARY_QUOTE_WITHIN_EXPLICIT_VALIDATION_POLICY" for event in events)
    assert all(event["order_routing"] == "NOT_INVOKED" for event in events)
    assert len({event["u21_derived_quote_digest"] for event in events}) == 4
    assert len(order) == 4
    assert len({event["timestamp"] for event in events}) == 1
    assert [event["seq_id"] for event in events] == [tick.seq_id for tick in loop.validation_only_s2_candidate_ticks]
    expected_by_instrument = {
        tick.instrument_id: tick for tick in loop.validation_only_s2_candidate_ticks
    }
    assert len(market.option_quotes) == 4
    for quote in market.option_quotes.values():
        tick = expected_by_instrument[quote["instrument_id"]]
        assert quote["timestamp"] == tick.timestamp
        assert quote["option_type"] == tick.option_type
        assert quote["strike"] == tick.strike_price
        assert quote["bid"] == tick.bid_price
        assert quote["ask"] == tick.ask_price
        assert quote["contract_multiplier"] == tick.contract_multiplier
    assert {event["run_id"] for event in events} == {loop.run_id}
    assert len({event["replay_run_id"] for event in events}) == 1
    assert {event["replay_invocation"] for event in events} == {1}


def test_t10_s2_replay_rejects_missing_quote_only_subscriber_events():
    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)

    with pytest.raises(ValueError, match="T10_S2_QUOTE_ONLY_REPLAY_EVENT_COUNT_MISMATCH"):
        loop.replay_validation_only_s2_candidate()
    assert loop.quote_only_events == ()


def test_t10_s2_replay_rejects_duplicate_quote_only_subscriber_delivery():
    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    market.subscribe_quote_only(loop.on_quote_only_tick)
    market.subscribe_quote_only(loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)

    with pytest.raises(ValueError, match="T10_S2_QUOTE_ONLY_REPLAY_EVENT_COUNT_MISMATCH"):
        loop.replay_validation_only_s2_candidate()
    assert len(loop.quote_only_events) == 8


def test_t10_s2_replay_rejects_event_identity_or_order_mismatch(monkeypatch):
    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    market.subscribe_quote_only(loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)
    original = loop.on_quote_only_tick

    def altered(tick):
        event = original(tick)
        event["instrument_id"] = "TAMPERED_INSTRUMENT"
        return event

    market._quote_only_subscribers = [altered]
    with pytest.raises(ValueError, match="T10_S2_QUOTE_ONLY_REPLAY_EVENT_IDENTITY_OR_ORDER_MISMATCH"):
        loop.replay_validation_only_s2_candidate()


def test_t10_s2_explicit_replay_invocations_have_distinct_run_identity():
    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    market.subscribe_quote_only(loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)

    first = loop.replay_validation_only_s2_candidate()
    second = loop.replay_validation_only_s2_candidate()

    assert len(first) == len(second) == 4
    assert {event["replay_invocation"] for event in first} == {1}
    assert {event["replay_invocation"] for event in second} == {2}
    assert len({event["replay_run_id"] for event in first + second}) == 2
    assert {event["run_id"] for event in first + second} == {loop.run_id}
    assert len(loop.quote_only_events) == 8


def test_t10_s2_restart_uses_new_session_run_id_and_does_not_restore_ephemeral_quote_diagnostics():
    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    first_market = VirtualMarketSimulatorRuntime(option_master=None)
    first_loop = _loop(chain.supervisor, [])
    first_loop.run_id = "SYNTHETIC:T10:SESSION-A"
    first_market.subscribe_quote_only(first_loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(first_loop, SimpleNamespace(market=first_market), chain)
    first_events = first_loop.replay_validation_only_s2_candidate()

    restarted_market = VirtualMarketSimulatorRuntime(option_master=None)
    restarted_loop = _loop(chain.supervisor, [])
    restarted_loop.run_id = "SYNTHETIC:T10:SESSION-B"
    restarted_market.subscribe_quote_only(restarted_loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(
        restarted_loop, SimpleNamespace(market=restarted_market), chain,
    )
    assert restarted_loop.quote_only_events == ()
    restarted_events = restarted_loop.replay_validation_only_s2_candidate()

    assert len(first_events) == len(restarted_events) == 4
    assert {event["run_id"] for event in first_events} == {"SYNTHETIC:T10:SESSION-A"}
    assert {event["run_id"] for event in restarted_events} == {"SYNTHETIC:T10:SESSION-B"}
    assert {event["replay_run_id"] for event in first_events}.isdisjoint(
        {event["replay_run_id"] for event in restarted_events}
    )
    assert restarted_loop.quote_only_events == restarted_events


def test_t10_s2_replay_rejects_out_of_order_four_leg_event_publication():
    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    market.subscribe_quote_only(loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)
    original_publish = market.publish_replay_tick
    pending = []

    def reverse_publication(tick):
        pending.append(tick)
        if len(pending) == 4:
            for item in reversed(pending):
                original_publish(item)
        return tick

    market.publish_replay_tick = reverse_publication
    with pytest.raises(ValueError, match="T10_S2_QUOTE_ONLY_REPLAY_EVENT_IDENTITY_OR_ORDER_MISMATCH"):
        loop.replay_validation_only_s2_candidate()
    assert [event["leg_role"] for event in loop.quote_only_events] == [
        "outer_call", "outer_put", "inner_call", "inner_put",
    ]
    assert len(market.option_quotes) == 4


@pytest.mark.parametrize("batch_shape", ["partial", "mixed_timestamp"])
def test_t10_s2_attachment_rejects_partial_or_mixed_timestamp_quote_batch(batch_shape):
    from dataclasses import replace

    alternative = _provider("2026-10-12T09:26:00+09:00")
    ticks = alternative.build_quote_only_ticks()
    if batch_shape == "partial":
        alternative.build_quote_only_ticks = lambda: ticks[:3]
    else:
        alternative.build_quote_only_ticks = lambda: (
            *ticks[:3], replace(ticks[3], timestamp="2026-10-12T09:26:01+09:00"),
        )
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    with pytest.raises(ValueError, match="T10_S2_QUOTE_ONLY_CANDIDATE_SET_OR_TIME_ALIGNMENT_INVALID"):
        attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)
    assert loop.quote_only_events == ()
    assert market.option_quotes == {}


def test_t10_s2_quote_map_preserves_per_contract_timestamps_after_one_later_quote():
    from dataclasses import replace

    alternative = _provider("2026-10-12T09:26:00+09:00")
    chain = SimpleNamespace(
        supervisor=SimpleNamespace(evaluate=lambda tick: SimpleNamespace(
            candidate_source="PROVENANCE_PRESERVING_ALTERNATIVE",
            stop_snapshot=SimpleNamespace(status="ARMED"),
        )),
        alternative_provider=alternative,
    )
    market = VirtualMarketSimulatorRuntime(option_master=None)
    loop = _loop(chain.supervisor, [])
    market.subscribe_quote_only(loop.on_quote_only_tick)
    attach_validation_only_s2_quote_only_replay(loop, SimpleNamespace(market=market), chain)
    loop.replay_validation_only_s2_candidate()
    before = market.option_quotes
    stale_tick = replace(
        loop.validation_only_s2_candidate_ticks[0],
        timestamp="2026-10-12T09:26:06+09:00",
    )
    market.publish_replay_tick(stale_tick)

    event = loop.quote_only_events[-1]
    after = market.option_quotes
    assert len(before) == len(after) == 4
    assert {quote["timestamp"] for quote in before.values()} == {"2026-10-12T09:26:00+09:00"}
    assert sorted(quote["timestamp"] for quote in after.values()) == [
        "2026-10-12T09:26:00+09:00",
        "2026-10-12T09:26:00+09:00",
        "2026-10-12T09:26:00+09:00",
        "2026-10-12T09:26:06+09:00",
    ]
    assert event["u21_policy_decision"] == "FALLBACK_UNAVAILABLE_BLOCKED"
    assert "PRIMARY_QUOTE_STALE" in event["reason"]
    assert event["order_routing"] == "NOT_INVOKED"


def test_t10_s2_virtual_market_does_not_allow_older_tick_to_overwrite_newer_contract_quote():
    from dataclasses import replace
    from datetime import datetime

    alternative = _provider("2026-10-12T09:26:00+09:00")
    market = VirtualMarketSimulatorRuntime(option_master=None)
    market.set_authoritative_option_quote_provider(alternative.option_quotes_at)
    tick = alternative.build_quote_only_ticks()[0]
    market.publish_replay_tick(tick)
    later = replace(tick, timestamp="2026-10-12T09:26:06+09:00")
    market.publish_replay_tick(later)
    key = (tick.option_type, tick.strike_price, tick.expiry)
    latest_before = market.option_quotes[key]
    clock_before = market.clock.current_time
    older = replace(tick, timestamp="2026-10-12T09:26:03+09:00")

    with pytest.raises(ValueError, match="VMS_VALIDATION_ONLY_REPLAY_TIMESTAMP_REGRESSION"):
        market.publish_replay_tick(older)

    assert market.option_quotes[key]["timestamp"] == latest_before["timestamp"]
    assert market.last_tick is later
    assert market.clock.current_time == clock_before == datetime.fromisoformat("2026-10-12T09:26:06+09:00")


def test_t10_s2_virtual_market_rejects_same_contract_duplicate_tick_in_same_invocation():
    alternative = _provider("2026-10-12T09:26:00+09:00")
    market = VirtualMarketSimulatorRuntime(option_master=None)
    market.set_authoritative_option_quote_provider(alternative.option_quotes_at)
    market.begin_validation_only_replay_invocation("SYNTHETIC:T10:RUN-1")
    tick = alternative.build_quote_only_ticks()[0]
    market.publish_replay_tick(tick)
    quote_before = market.option_quotes
    recent_before = market.recent_ticks
    clock_before = market.clock.current_time

    with pytest.raises(ValueError, match="VMS_VALIDATION_ONLY_REPLAY_DUPLICATE_EVENT"):
        market.publish_replay_tick(tick)

    assert market.option_quotes == quote_before
    assert market.recent_ticks == recent_before
    assert market.clock.current_time == clock_before
    assert market.last_tick is tick

def test_t10_x2_anchor_root_defaults_to_separate_localappdata_directory(tmp_path, monkeypatch):
    from application.run_hub.virtual_session_factory import resolve_validation_only_x2_anchor_root

    local_app_data = tmp_path / "localappdata"
    monkeypatch.setenv("LOCALAPPDATA", str(local_app_data))
    monkeypatch.delenv("KOSPI200_X2_ANCHOR_ROOT", raising=False)

    assert resolve_validation_only_x2_anchor_root(
        local_app_data / "KOSPI200_Project" / "validation_only_runtime_stop_switch"
    ) == local_app_data / "KOSPI200_Project" / "validation_only_runtime_stop_switch"


def test_t10_x2_anchor_root_accepts_explicit_absolute_external_path(tmp_path, monkeypatch):
    from application.run_hub.virtual_session_factory import resolve_validation_only_x2_anchor_root

    external_root = tmp_path / "external-anchor"
    monkeypatch.setenv("KOSPI200_X2_ANCHOR_ROOT", str(external_root))

    assert resolve_validation_only_x2_anchor_root(tmp_path / "state") == external_root


def test_t10_x2_anchor_root_rejects_relative_override(tmp_path, monkeypatch):
    from application.run_hub.virtual_session_factory import resolve_validation_only_x2_anchor_root

    monkeypatch.setenv("KOSPI200_X2_ANCHOR_ROOT", "relative\\anchor")

    with pytest.raises(ValueError, match="X2_ANCHOR_ROOT_MUST_BE_ABSOLUTE"):
        resolve_validation_only_x2_anchor_root(tmp_path)



def test_t10_x2_factory_state_store_uses_separate_anchor_root(tmp_path):
    from application.run_hub.virtual_session_factory import build_validation_only_x2_state_store

    store, state_path, anchor_path = build_validation_only_x2_state_store(
        "SYNTHETIC:T10:X2-PATHS",
        state_root=tmp_path / "state-db",
        anchor_root=tmp_path / "anchor-store",
    )

    assert state_path.parent == tmp_path / "state-db"
    assert anchor_path.parent == tmp_path / "anchor-store"
    assert state_path.is_file()
    assert anchor_path.is_file()
    assert store.path == state_path
    assert store.anchor_path == anchor_path


def test_t10_x2_factory_state_store_paths_are_run_scoped(tmp_path):
    from application.run_hub.virtual_session_factory import build_validation_only_x2_state_store

    _, first_db, first_anchor = build_validation_only_x2_state_store(
        "SYNTHETIC:T10:RUN-A", state_root=tmp_path / "db", anchor_root=tmp_path / "anchor",
    )
    _, second_db, second_anchor = build_validation_only_x2_state_store(
        "SYNTHETIC:T10:RUN-B", state_root=tmp_path / "db", anchor_root=tmp_path / "anchor",
    )

    assert first_db != second_db
    assert first_anchor != second_anchor



def test_t10_x2_factory_migrates_legacy_anchor_to_configured_root(tmp_path):
    from application.run_hub.virtual_session_factory import build_validation_only_x2_state_store

    run_id = "SYNTHETIC:T10:X2-LEGACY-MIGRATION"
    state_root = tmp_path / "state"
    legacy_store, state_path, legacy_anchor = build_validation_only_x2_state_store(
        run_id, state_root=state_root, anchor_root=state_root,
    )
    assert legacy_store.trip("SYNTHETIC:LEGACY:TRIPPED", datetime.now(UTC)).reasons

    migrated, migrated_db, external_anchor = build_validation_only_x2_state_store(
        run_id, state_root=state_root, anchor_root=tmp_path / "external-anchor",
    )

    assert migrated_db == state_path
    assert legacy_anchor.is_file()
    assert external_anchor.is_file()
    assert migrated.anchor_path == external_anchor
    assert migrated._read_anchor() == 1
    assert migrated.load().reasons == ("SYNTHETIC:LEGACY:TRIPPED",)


def test_t10_x2_external_anchor_migration_does_not_ignore_legacy_trip_after_db_loss(tmp_path):
    from application.run_hub.virtual_session_factory import build_validation_only_x2_state_store

    run_id = "SYNTHETIC:T10:X2-LEGACY-LOSS"
    state_root = tmp_path / "state"
    legacy_store, state_path, legacy_anchor = build_validation_only_x2_state_store(
        run_id, state_root=state_root, anchor_root=state_root,
    )
    legacy_store.trip("SYNTHETIC:LEGACY:STOP", datetime.now(UTC))
    state_path.unlink()
    state_path.with_name(state_path.name + ".initialized").unlink()

    with pytest.raises(RuntimeError, match="X2_PERSISTED_STOP_STATE_DATABASE_MISSING"):
        build_validation_only_x2_state_store(
            run_id, state_root=state_root, anchor_root=tmp_path / "external-anchor",
        )
    assert legacy_anchor.is_file()


def test_t10_x2_failed_external_anchor_migration_preserves_legacy_trip(tmp_path):
    from application.run_hub.virtual_session_factory import build_validation_only_x2_state_store

    run_id = "SYNTHETIC:T10:X2-MIGRATION-WRITE-FAILURE"
    state_root = tmp_path / "state"
    legacy_store, _, legacy_anchor = build_validation_only_x2_state_store(
        run_id, state_root=state_root, anchor_root=state_root,
    )
    legacy_store.trip("SYNTHETIC:MIGRATION:STOP", datetime.now(UTC))

    external_root = tmp_path / "external-anchor"
    external_root.write_text("not-a-directory", encoding="utf-8")
    with pytest.raises((OSError, RuntimeError)):
        build_validation_only_x2_state_store(
            run_id, state_root=state_root, anchor_root=external_root,
        )

    assert legacy_anchor.is_file()
    fallback_store, _, fallback_anchor = build_validation_only_x2_state_store(
        run_id, state_root=state_root, anchor_root=state_root,
    )
    assert fallback_anchor == legacy_anchor
    assert fallback_store._read_anchor() == 1
    assert fallback_store.load().reasons == ("SYNTHETIC:MIGRATION:STOP",)


def test_t10_x2_anchor_migration_fails_closed_if_legacy_trip_races_copy(
    tmp_path, monkeypatch,
):
    import sqlite3

    from application.composition.validation_only_runtime_auto_stop_switch import (
        SqliteRuntimeStopSwitchStateStore,
    )
    from application.run_hub.virtual_session_factory import build_validation_only_x2_state_store

    run_id = "SYNTHETIC:T10:X2-MIGRATION-RACE"
    state_root = tmp_path / "state"
    legacy_store, state_path, legacy_anchor = build_validation_only_x2_state_store(
        run_id, state_root=state_root, anchor_root=state_root,
    )
    with sqlite3.connect(state_path) as connection:
        connection.execute(
            f"CREATE TRIGGER force_x2_meta_commit_failure "
            f"BEFORE UPDATE OF has_ever_tripped ON {SqliteRuntimeStopSwitchStateStore.META_TABLE} "
            "BEGIN SELECT RAISE(ABORT, 'synthetic commit failure'); END"
        )

    original_read_anchor = SqliteRuntimeStopSwitchStateStore._read_anchor
    reads_by_store = {}

    def inject_trip_between_legacy_read_and_external_copy(store):
        value = original_read_anchor(store)
        if store is not legacy_store and store.anchor_path == legacy_anchor:
            reads_by_store[id(store)] = reads_by_store.get(id(store), 0) + 1
            if reads_by_store[id(store)] == 2:
                with pytest.raises(sqlite3.DatabaseError):
                    legacy_store.trip("SYNTHETIC:RACE:ANCHOR_ADVANCED_DB_ROLLED_BACK", datetime.now(UTC))
        return value

    monkeypatch.setattr(
        SqliteRuntimeStopSwitchStateStore,
        "_read_anchor",
        inject_trip_between_legacy_read_and_external_copy,
    )

    with pytest.raises(RuntimeError, match="X2_PERSISTED_STOP_ANCHOR_MIGRATION_MISMATCH"):
        build_validation_only_x2_state_store(
            run_id, state_root=state_root, anchor_root=tmp_path / "external-anchor",
        )
