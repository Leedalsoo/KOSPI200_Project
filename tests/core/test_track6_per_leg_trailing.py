from datetime import datetime, timedelta, timezone
from decimal import Decimal
from contracts.analytics import AnalyticsStatus
from types import SimpleNamespace

import pytest

from core.strategy.track6_daily_tail_insurance import (
    Track6DailyTailInsurance,
    Track6LifecyclePersistenceError,
    Track6LifecycleRecoveryError,
    Track6ExecutionInput,
    Track6OptionMark,
    Track6State,
)

from core.strategy.track6_order_lifecycle import (
    Track6LifecycleConfig,
    Track6LifecycleSnapshot,
    Track6LifecycleStatus,
    Track6OrderLifecycle,
    Track6RankCandidate,
)
from environments.high_speed.track6_validation_state_store import Track6ValidationStateStore

KST = timezone(timedelta(hours=9))
PUT_ID = "SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-PUT-487.5"
CALL_ID = "SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-CALL-512.5"


def mark(instrument_id, option_type, strike, bid, as_of):
    return Track6OptionMark(
        instrument_id=instrument_id,
        option_type=option_type,
        strike=Decimal(str(strike)),
        expiry="20261102",
        bid_price=Decimal(str(bid)),
        ask_price=Decimal(str(bid)) + Decimal("0.02"),
        last_price=Decimal(str(bid)) + Decimal("0.01"),
        as_of=as_of,
        source="SYNTHETIC:DERIVED_SCENARIO",
        evidence_sha256="a" * 64,
    )


def context(as_of, marks):
    payload = Track6ExecutionInput(
        strategy_id="track6_daily_tail_insurance",
        date_str="20261102",
        time_str=as_of.strftime("%H:%M:%S"),
        listed_put_strike=Decimal("487.5"),
        listed_call_strike=Decimal("512.5"),
        contract_multiplier=Decimal("250000"),
        listed_put_instrument_id=PUT_ID,
        listed_call_instrument_id=CALL_ID,
        expiry="20261102",
        option_marks=tuple(marks),
    )
    return SimpleNamespace(analytics=SimpleNamespace(as_of=as_of), input=SimpleNamespace(payload=payload))


def active_strategy():
    strategy = Track6DailyTailInsurance(runtime_config_verified=True, risk_limits_available=True)
    strategy.state = Track6State(
        is_active=True,
        bought_date="20261102",
        long_put_strike=Decimal("487.5"),
        long_call_strike=Decimal("512.5"),
        put_instrument_id=PUT_ID,
        call_instrument_id=CALL_ID,
        put_entry_fill_price=Decimal("1.0"),
        call_entry_fill_price=Decimal("1.0"),
        put_open=True,
        call_open=True,
    )
    return strategy


def test_per_leg_trailing_uses_fill_price_and_executable_bid_only():
    strategy = active_strategy()
    t1 = datetime(2026, 11, 2, 10, 0, tzinfo=KST)
    assert strategy.evaluate_take_profit(context(t1, [
        mark(PUT_ID, "PUT", "487.5", "2.0", t1),
        mark(CALL_ID, "CALL", "512.5", "1.5", t1),
    ])) == ()
    assert strategy.state.put_trailing_active is True
    assert strategy.state.put_high_watermark == Decimal("2.0")
    assert strategy.state.call_trailing_active is False

    t2 = t1 + timedelta(seconds=1)
    assert strategy.evaluate_take_profit(context(t2, [
        mark(PUT_ID, "PUT", "487.5", "2.5", t2),
        mark(CALL_ID, "CALL", "512.5", "1.6", t2),
    ])) == ()
    assert strategy.state.put_high_watermark == Decimal("2.5")

    t3 = t2 + timedelta(seconds=1)
    signals = strategy.evaluate_take_profit(context(t3, [
        mark(PUT_ID, "PUT", "487.5", "2.25", t3),
        mark(CALL_ID, "CALL", "512.5", "1.6", t3),
    ]))
    assert len(signals) == 1
    proposal = signals[0].execution_proposal
    assert proposal.tag_id == "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT"
    assert proposal.option_type == "PUT"
    assert proposal.strike == Decimal("487.5")
    assert strategy.state.put_exit_pending is True

    strategy.on_execution_result(
        proposal.tag_id, SimpleNamespace(group_complete=True, position_flat=True, reports=())
    )
    assert strategy.state.is_active is True
    assert strategy.state.put_open is False
    assert strategy.state.call_open is True

    t4 = t3 + timedelta(seconds=1)
    assert strategy.evaluate_take_profit(context(t4, [mark(CALL_ID, "CALL", "512.5", "2.0", t4)])) == ()
    assert strategy.state.call_trailing_active is True
    t5 = t4 + timedelta(seconds=1)
    signals = strategy.evaluate_take_profit(context(t5, [mark(CALL_ID, "CALL", "512.5", "1.8", t5)]))
    assert len(signals) == 1
    assert signals[0].execution_proposal.tag_id == "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL"
    strategy.on_execution_result(
        signals[0].execution_proposal.tag_id,
        SimpleNamespace(group_complete=True, position_flat=True, reports=()),
    )
    assert strategy.state.is_active is False


def test_missing_or_future_option_mark_never_triggers_trailing():
    strategy = active_strategy()
    t = datetime(2026, 11, 2, 10, 0, tzinfo=KST)
    future = t + timedelta(seconds=1)
    signals = strategy.evaluate_take_profit(context(t, [
        mark(PUT_ID, "PUT", "487.5", "3.0", future),
    ]))
    assert signals == ()
    assert strategy.state.put_trailing_active is False


def test_1510_force_close_waits_for_fresh_marks_for_each_open_leg():
    strategy = active_strategy()
    t = datetime(2026, 11, 2, 15, 10, tzinfo=KST)
    assert strategy.evaluate_expiry_cutoff(context(t, [])) == ()
    assert strategy.state.force_close_pending is False
    signals = strategy.evaluate_expiry_cutoff(context(t, [
        mark(PUT_ID, "PUT", "487.5", "0.5", t),
        mark(CALL_ID, "CALL", "512.5", "0.6", t),
    ]))
    assert len(signals) == 1
    assert signals[0].execution_proposal.tag_id == "DAILY_TAIL_INSURANCE_FORCE_CLOSE"
    assert strategy.state.force_close_pending is True


def test_entry_execution_plan_carries_selected_option_master_identities():
    from contracts.types import OptionInstrumentIdentity

    strategy = Track6DailyTailInsurance()
    put = OptionInstrumentIdentity(PUT_ID, PUT_ID, "20261102", "PUT", Decimal("487.5"), Decimal("250000"), "OPTION_MASTER")
    call = OptionInstrumentIdentity(CALL_ID, CALL_ID, "20261102", "CALL", Decimal("512.5"), Decimal("250000"), "OPTION_MASTER")
    strategy.state = Track6State(
        entry_pending=True, long_put_strike=Decimal("487.5"), long_call_strike=Decimal("512.5"),
        put_instrument_identity=put, call_instrument_identity=call,
    )
    plan = strategy.build_execution_plan("s6-group")
    assert plan is not None
    assert {leg.instrument_identity.instrument_id for leg in plan.legs} == {PUT_ID, CALL_ID}



def test_sequential_close_plan_reuses_persisted_group_id_not_new_decision_group_id():
    from contracts.types import OptionInstrumentIdentity

    config = Track6LifecycleConfig(first_rank=5, timeout_split="per_order")
    strategy = Track6DailyTailInsurance(
        runtime_config_verified=True, risk_limits_available=True, lifecycle_config=config,
    )
    put = OptionInstrumentIdentity(PUT_ID, PUT_ID, "20261102", "PUT", Decimal("487.5"), Decimal("250000"), "OPTION_MASTER")
    call = OptionInstrumentIdentity(CALL_ID, CALL_ID, "20261102", "CALL", Decimal("512.5"), Decimal("250000"), "OPTION_MASTER")
    strategy.state = Track6State(
        is_active=True, bought_date="20261102", long_put_strike=Decimal("487.5"),
        long_call_strike=Decimal("512.5"), put_instrument_id=PUT_ID,
        call_instrument_id=CALL_ID, put_instrument_identity=put,
        call_instrument_identity=call, put_open=True, call_open=True,
    )
    strategy.lifecycle = Track6OrderLifecycle(config, run_id="S6-GROUP-ID", trading_date="20261102")
    strategy.lifecycle.snapshot = Track6LifecycleSnapshot(
        run_id="S6-GROUP-ID", trading_date="20261102", group_id="PERSISTED-GROUP",
        status=Track6LifecycleStatus.PAIR_ACTIVE, selected_rank=5,
        filled_quantity={"put": 1, "call": 1}, open_quantity={"put": 1, "call": 1},
    )

    plan = strategy.build_execution_plan("NEW-DECISION-GROUP")

    assert plan is not None
    assert plan.group_id == "PERSISTED-GROUP"
    assert len(plan.legs) == 2


def test_sequential_close_callback_rejects_mismatched_group_id():
    config = Track6LifecycleConfig(first_rank=5, timeout_split="per_order")
    strategy = Track6DailyTailInsurance(lifecycle_config=config)
    strategy.lifecycle = Track6OrderLifecycle(config, run_id="S6-GROUP-MISMATCH", trading_date="20261102")
    strategy.lifecycle.snapshot = Track6LifecycleSnapshot(
        run_id="S6-GROUP-MISMATCH", trading_date="20261102", group_id="PERSISTED-GROUP",
        status=Track6LifecycleStatus.PAIR_ACTIVE, selected_rank=5,
        filled_quantity={"put": 1, "call": 1}, open_quantity={"put": 1, "call": 1},
    )
    report = SimpleNamespace(
        group_id="OTHER-GROUP", client_order_id="S6-CLOSE-ORDER", execution_id="EXEC-1",
        status="FILLED", filled_quantity=1, execution_fills=(),
    )

    with pytest.raises(Track6LifecycleRecoveryError, match="TRACK6_CLOSE_EXECUTION_GROUP_ID_MISMATCH"):
        strategy.on_execution_result(
            "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL",
            SimpleNamespace(reports=(report,), group_complete=True),
        )

    assert strategy.lifecycle.snapshot.open_quantity == {"put": 1, "call": 1}


def test_no_retry_after_both_legs_exit_on_same_trading_date():
    strategy = active_strategy()
    strategy.state = __import__("dataclasses").replace(
        strategy.state, bought_date="20261102", force_close_pending=True,
        put_exit_pending=True, call_exit_pending=True,
    )
    strategy.on_execution_result(
        "DAILY_TAIL_INSURANCE_FORCE_CLOSE",
        SimpleNamespace(group_complete=True, position_flat=True, reports=()),
    )
    assert strategy.state.is_active is False
    assert strategy.state.bought_date == "20261102"
    t = datetime(2026, 11, 2, 10, 30, tzinfo=KST)
    ctx = context(t, [
        mark(PUT_ID, "PUT", "487.5", "0.8", t),
        mark(CALL_ID, "CALL", "512.5", "0.9", t),
    ])
    # Force an otherwise valid volatility snapshot and contract input.
    ctx.analytics.get = lambda key: SimpleNamespace(status=SimpleNamespace(name="AVAILABLE"), value=Decimal("1.5"))
    strategy.runtime_config_verified = True
    strategy.risk_limits_available = True
    assert strategy.evaluate_buy(ctx) == ()



def test_s6_entry_is_blocked_before_regular_session_open():
    strategy = Track6DailyTailInsurance(runtime_config_verified=True, risk_limits_available=True)
    t = datetime(2026, 11, 2, 8, 59, 59, tzinfo=KST)
    ctx = context(t, [
        mark(PUT_ID, "PUT", "487.5", "1.0", t),
        mark(CALL_ID, "CALL", "512.5", "1.0", t),
    ])
    assert strategy.evaluate_buy(ctx) == ()
    assert strategy.state.entry_pending is False


from core.strategy.track6_daily_tail_insurance import (
    Track6DailyTailInsurance,
    Track6LifecyclePersistenceError,
    Track6State,
)
from core.strategy.track6_order_lifecycle import (
    Track6LifecycleConfig,
    Track6OrderLifecycle,
    Track6RankCandidate,
)
from environments.high_speed.track6_validation_state_store import Track6ValidationStateStore


def test_track6_close_callback_replays_from_last_durable_snapshot_after_persist_failure(tmp_path, monkeypatch):
    config = Track6LifecycleConfig(first_rank=5, timeout_split="per_order")
    store = Track6ValidationStateStore(tmp_path, run_id="S6-CALLBACK-REPLAY")
    lifecycle = Track6OrderLifecycle(config, run_id="S6-CALLBACK-REPLAY", trading_date="20261102")
    candidates = (
        Track6RankCandidate(5, Decimal("487.5"), Decimal("512.5"), "P5", "C5"),
        Track6RankCandidate(6, Decimal("485"), Decimal("515"), "P6", "C6"),
    )
    start = datetime(2026, 11, 2, 1, 0, tzinfo=timezone.utc)
    action = lifecycle.start_preflight(candidates, start, group_id="S6-GROUP")
    lifecycle.preflight_result(rank=action.rank, available=True, now=start)
    lifecycle.submit_order(leg_id="put", client_order_id="P-1", quantity=1, now=start)
    lifecycle.execution_report(
        leg_id="put", client_order_id="P-1", status="FILLED", filled_quantity=1,
        remaining_quantity=0, average_fill_price=Decimal("1.0"), now=start,
    )
    lifecycle.submit_order(leg_id="call", client_order_id="C-1", quantity=1, now=start)
    lifecycle.execution_report(
        leg_id="call", client_order_id="C-1", status="FILLED", filled_quantity=1,
        remaining_quantity=0, average_fill_price=Decimal("1.1"), now=start,
    )
    store.append(lifecycle.export_snapshot())

    first = Track6DailyTailInsurance(
        lifecycle_config=config, lifecycle_state_store=store,
        lifecycle_run_id="S6-CALLBACK-REPLAY",
    )
    first.lifecycle = lifecycle
    first._lifecycle_store_sequence = store.load_latest()["sequence"]
    first.state = Track6State(is_active=True, bought_date="20261102", put_open=True, call_open=True)
    real_append_if_receipts_unseen = store.append_if_receipts_unseen

    def fail_before_append(_snapshot, _receipts, **_kwargs):
        raise OSError("synthetic persistence failure before durable append")

    monkeypatch.setattr(store, "append_if_receipts_unseen", fail_before_append)
    result = SimpleNamespace(
        group_complete=True, position_flat=False, pending_legs=0,
        reports=(SimpleNamespace(
            status="FILLED", filled_quantity=1, client_order_id="PUT-CLOSE-REPLAY-1",
            execution_id="SYNTHETIC-S6-REPLAY-CLOSE-001", group_id="S6-GROUP", leg_id="put",
        ),),
    )
    with pytest.raises(Track6LifecyclePersistenceError):
        first.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    assert first.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert first.state.put_open is True
    assert store.load_latest()["snapshot"]["open_quantity"] == {"put": 1, "call": 1}

    monkeypatch.setattr(store, "append_if_receipts_unseen", real_append_if_receipts_unseen)
    restarted = Track6DailyTailInsurance(
        lifecycle_config=config, lifecycle_state_store=store,
        lifecycle_run_id="S6-CALLBACK-REPLAY",
    )
    restored = restarted._ensure_lifecycle("20261102")
    assert restored.snapshot.open_quantity == {"put": 1, "call": 1}
    restarted.state = Track6State(is_active=True, bought_date="20261102", put_open=True, call_open=True)
    restarted.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    assert restarted.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert restarted.state.put_open is False
    assert restarted.state.call_open is True
    assert store.load_latest()["snapshot"]["open_quantity"] == {"put": 0, "call": 1}


def test_track6_distinct_concurrent_close_callbacks_reload_and_replay_stale_writer(tmp_path):
    config = Track6LifecycleConfig(first_rank=5, timeout_split="per_order")
    run_id = "S6-DISTINCT-CROSS-PROCESS-CALLBACKS"
    store = Track6ValidationStateStore(tmp_path, run_id=run_id)
    lifecycle = Track6OrderLifecycle(config, run_id=run_id, trading_date="20261102")
    candidates = (
        Track6RankCandidate(5, Decimal("487.5"), Decimal("512.5"), "P5", "C5"),
        Track6RankCandidate(6, Decimal("485"), Decimal("515"), "P6", "C6"),
    )
    start = datetime(2026, 11, 2, 1, 0, tzinfo=timezone.utc)
    action = lifecycle.start_preflight(candidates, start, group_id="S6-DISTINCT-GROUP")
    lifecycle.preflight_result(rank=action.rank, available=True, now=start)
    for leg, client_order_id, price in (("put", "P-1", "1.0"), ("call", "C-1", "1.1")):
        lifecycle.submit_order(leg_id=leg, client_order_id=client_order_id, quantity=1, now=start)
        lifecycle.execution_report(
            leg_id=leg, client_order_id=client_order_id, status="FILLED", filled_quantity=1,
            remaining_quantity=0, average_fill_price=Decimal(price), now=start,
        )
    store.append(lifecycle.export_snapshot(), expected_sequence=0)

    put_runtime = Track6DailyTailInsurance(
        lifecycle_config=config, lifecycle_state_store=store, lifecycle_run_id=run_id,
    )
    call_runtime = Track6DailyTailInsurance(
        lifecycle_config=config, lifecycle_state_store=store, lifecycle_run_id=run_id,
    )
    put_runtime._ensure_lifecycle("20261102")
    call_runtime._ensure_lifecycle("20261102")
    put_runtime.state = Track6State(is_active=True, bought_date="20261102", put_open=True, call_open=True)
    call_runtime.state = Track6State(is_active=True, bought_date="20261102", put_open=True, call_open=True)

    put_result = SimpleNamespace(
        group_complete=True, position_flat=False, pending_legs=0,
        reports=(SimpleNamespace(
            status="FILLED", filled_quantity=1, client_order_id="PUT-CLOSE-CONCURRENT",
            execution_id="SYNTHETIC-S6-PUT-CLOSE-001", group_id="S6-DISTINCT-GROUP", leg_id="put",
        ),),
    )
    call_result = SimpleNamespace(
        group_complete=True, position_flat=True, pending_legs=0,
        reports=(SimpleNamespace(
            status="FILLED", filled_quantity=1, client_order_id="CALL-CLOSE-CONCURRENT",
            execution_id="SYNTHETIC-S6-CALL-CLOSE-001", group_id="S6-DISTINCT-GROUP", leg_id="call",
        ),),
    )

    put_runtime.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", put_result)
    with pytest.raises(Track6LifecyclePersistenceError, match="STALE_SNAPSHOT_RELOADED"):
        call_runtime.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL", call_result)

    assert call_runtime.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert store.load_latest()["snapshot"]["open_quantity"] == {"put": 0, "call": 1}
    assert call_runtime._pending_close_execution_results == {}

    call_runtime.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL", call_result)
    latest = store.load_latest()
    assert call_runtime.lifecycle.snapshot.open_quantity == {"put": 0, "call": 0}
    assert latest["snapshot"]["open_quantity"] == {"put": 0, "call": 0}
    assert set(latest["snapshot"]["applied_close_execution_receipts"]) == {
        put_runtime._close_execution_callback_fingerprint(
            "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", put_result.reports[0],
            "S6-DISTINCT-GROUP", "put",
        )[0],
        call_runtime._close_execution_callback_fingerprint(
            "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL", call_result.reports[0],
            "S6-DISTINCT-GROUP", "call",
        )[0],
    }


def test_track6_same_process_close_callback_retry_after_persist_failure_is_idempotent(tmp_path, monkeypatch):
    config = Track6LifecycleConfig(first_rank=5, timeout_split="per_order")
    store = Track6ValidationStateStore(tmp_path, run_id="S6-SAME-PROCESS-RETRY")
    lifecycle = Track6OrderLifecycle(config, run_id="S6-SAME-PROCESS-RETRY", trading_date="20261102")
    candidates = (
        Track6RankCandidate(5, Decimal("487.5"), Decimal("512.5"), "P5", "C5"),
        Track6RankCandidate(6, Decimal("485"), Decimal("515"), "P6", "C6"),
    )
    start = datetime(2026, 11, 2, 1, 0, tzinfo=timezone.utc)
    action = lifecycle.start_preflight(candidates, start, group_id="S6-SAME-GROUP")
    lifecycle.preflight_result(rank=action.rank, available=True, now=start)
    for leg, client_order_id, price in (("put", "P-1", "1.0"), ("call", "C-1", "1.1")):
        lifecycle.submit_order(leg_id=leg, client_order_id=client_order_id, quantity=1, now=start)
        lifecycle.execution_report(
            leg_id=leg, client_order_id=client_order_id, status="FILLED", filled_quantity=1,
            remaining_quantity=0, average_fill_price=Decimal(price), now=start,
        )
    store.append(lifecycle.export_snapshot())

    strategy = Track6DailyTailInsurance(
        lifecycle_config=config, lifecycle_state_store=store,
        lifecycle_run_id="S6-SAME-PROCESS-RETRY",
    )
    strategy.lifecycle = lifecycle
    strategy._lifecycle_store_sequence = store.load_latest()["sequence"]
    strategy.state = Track6State(is_active=True, bought_date="20261102", put_open=True, call_open=True)
    real_append_if_receipts_unseen = store.append_if_receipts_unseen

    def fail_before_append(_snapshot, _receipts, **_kwargs):
        raise OSError("synthetic persistence failure before durable append")

    result = SimpleNamespace(
        group_complete=True, position_flat=False, pending_legs=0,
        reports=(SimpleNamespace(
            status="FILLED", filled_quantity=1, client_order_id="PUT-CLOSE-1",
            execution_id="SYNTHETIC-S6-CLOSE-PUT-001", group_id="S6-SAME-GROUP", leg_id="put",
        ),),
    )
    monkeypatch.setattr(store, "append_if_receipts_unseen", fail_before_append)
    with pytest.raises(Track6LifecyclePersistenceError):
        strategy.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    assert strategy.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert strategy.lifecycle.snapshot.status.value == "SINGLE_LEG_HELD"
    assert store.load_latest()["snapshot"]["open_quantity"] == {"put": 1, "call": 1}

    monkeypatch.setattr(store, "append_if_receipts_unseen", real_append_if_receipts_unseen)
    strategy.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    assert strategy.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert strategy.lifecycle.snapshot.status.value == "SINGLE_LEG_HELD"
    assert strategy.state.put_open is False
    assert strategy.state.call_open is True
    assert store.load_latest()["snapshot"]["open_quantity"] == {"put": 0, "call": 1}


def test_sequential_s6_entry_selects_configured_rank5_and_persists_before_signal(tmp_path):
    as_of = datetime(2026, 11, 2, 10, 0, tzinfo=KST)
    rank6_put_id = "SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-PUT-485"
    rank6_call_id = "SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-CALL-515"
    ranked = (
        Track6RankCandidate(
            5, Decimal("487.5"), Decimal("512.5"),
            SimpleNamespace(instrument_id=PUT_ID),
            SimpleNamespace(instrument_id=CALL_ID),
        ),
        Track6RankCandidate(
            6, Decimal("485"), Decimal("515"),
            SimpleNamespace(instrument_id=rank6_put_id),
            SimpleNamespace(instrument_id=rank6_call_id),
        ),
    )
    payload = Track6ExecutionInput(
        strategy_id="track6_daily_tail_insurance",
        date_str="20261102",
        time_str="10:00:00",
        listed_put_strike=Decimal("487.5"),
        listed_call_strike=Decimal("512.5"),
        contract_multiplier=Decimal("250000"),
        listed_put_instrument_id=PUT_ID,
        listed_call_instrument_id=CALL_ID,
        expiry="20261102",
        option_marks=(
            mark(PUT_ID, "PUT", "487.5", "1.0", as_of),
            mark(CALL_ID, "CALL", "512.5", "1.0", as_of),
        ),
        ranked_candidates=ranked,
    )
    values = {
        "price.last": Decimal("500"),
        "volatility.active": Decimal("30"),
        "volatility.base": Decimal("20"),
    }
    analytics = SimpleNamespace(
        as_of=as_of,
        get=lambda key: SimpleNamespace(
            status=AnalyticsStatus.AVAILABLE, value=values.get(key),
        ),
    )
    context = SimpleNamespace(analytics=analytics, input=SimpleNamespace(payload=payload))
    run_id = "S6-RANK5-RUNTIME-ENTRY"
    store = Track6ValidationStateStore(tmp_path, run_id=run_id)
    strategy = Track6DailyTailInsurance(
        runtime_config_verified=True,
        risk_limits_available=True,
        lifecycle_config=Track6LifecycleConfig(first_rank=5, timeout_split="per_order"),
        lifecycle_state_store=store,
        lifecycle_run_id=run_id,
    )

    try:
        signals = strategy.evaluate_buy(context)

        assert len(signals) == 1
        assert "RANK:5" in signals[0].reason
        assert strategy.state.long_put_strike == Decimal("487.5")
        assert strategy.state.long_call_strike == Decimal("512.5")
        assert strategy.state.put_instrument_id == PUT_ID
        assert strategy.state.call_instrument_id == CALL_ID
        assert strategy.lifecycle.snapshot.selected_rank == 5
        assert strategy.lifecycle.config.timeout_split == "per_order"
        assert store.load_latest()["snapshot"]["selected_rank"] == 5
    finally:
        strategy.close_validation_lifecycle()


def test_sequential_s6_entry_falls_back_to_rank6_only_when_rank5_is_unavailable(tmp_path):
    as_of = datetime(2026, 11, 2, 10, 0, tzinfo=KST)
    rank6_put_id = "SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-PUT-485"
    rank6_call_id = "SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-CALL-515"
    ranked = (
        Track6RankCandidate(
            6, Decimal("485"), Decimal("515"),
            SimpleNamespace(instrument_id=rank6_put_id),
            SimpleNamespace(instrument_id=rank6_call_id),
        ),
    )
    payload = Track6ExecutionInput(
        strategy_id="track6_daily_tail_insurance",
        date_str="20261102",
        time_str="10:00:00",
        listed_put_strike=Decimal("485"),
        listed_call_strike=Decimal("515"),
        contract_multiplier=Decimal("250000"),
        listed_put_instrument_id=rank6_put_id,
        listed_call_instrument_id=rank6_call_id,
        expiry="20261102",
        option_marks=(
            mark(rank6_put_id, "PUT", "485", "1.0", as_of),
            mark(rank6_call_id, "CALL", "515", "1.0", as_of),
        ),
        ranked_candidates=ranked,
    )
    values = {
        "price.last": Decimal("500"),
        "volatility.active": Decimal("30"),
        "volatility.base": Decimal("20"),
    }
    analytics = SimpleNamespace(
        as_of=as_of,
        get=lambda key: SimpleNamespace(
            status=AnalyticsStatus.AVAILABLE, value=values.get(key),
        ),
    )
    context = SimpleNamespace(analytics=analytics, input=SimpleNamespace(payload=payload))
    run_id = "S6-RANK6-PREFLIGHT-FALLBACK"
    store = Track6ValidationStateStore(tmp_path, run_id=run_id)
    strategy = Track6DailyTailInsurance(
        runtime_config_verified=True,
        risk_limits_available=True,
        lifecycle_config=Track6LifecycleConfig(first_rank=5, timeout_split="per_order"),
        lifecycle_state_store=store,
        lifecycle_run_id=run_id,
    )

    try:
        signals = strategy.evaluate_buy(context)

        assert len(signals) == 1
        assert "RANK:6" in signals[0].reason
        assert strategy.state.long_put_strike == Decimal("485")
        assert strategy.state.long_call_strike == Decimal("515")
        assert strategy.state.put_instrument_id == rank6_put_id
        assert strategy.state.call_instrument_id == rank6_call_id
        assert strategy.lifecycle.snapshot.selected_rank == 6
        assert store.load_latest()["snapshot"]["selected_rank"] == 6
    finally:
        strategy.close_validation_lifecycle()

    restarted = Track6DailyTailInsurance(
        runtime_config_verified=True,
        risk_limits_available=True,
        lifecycle_config=Track6LifecycleConfig(first_rank=5, timeout_split="per_order"),
        lifecycle_state_store=store,
        lifecycle_run_id=run_id,
    )
    try:
        restarted.initialize(context)

        assert restarted.lifecycle is not None
        assert restarted.lifecycle.snapshot.selected_rank == 6
        assert restarted.lifecycle.snapshot.status.value == "RECONCILIATION_REQUIRED"
        assert restarted.state.bought_date == "20261102"
        assert restarted.state.put_instrument_id == rank6_put_id
        assert restarted.state.call_instrument_id == rank6_call_id
        assert restarted.evaluate_buy(context) == ()
        assert store.load_latest()["snapshot"]["selected_rank"] == 6

        blocked = restarted.complete_restart_reconciliation(
            open_orders={}, positions={"put": 0, "call": 0}, order_ids_match=False,
        )
        assert blocked.kind == "BLOCKED"
        assert blocked.reason == "TRACK6_ORDER_ID_RECONCILIATION_FAILED"
        assert restarted.lifecycle.snapshot.status.value == "RECONCILIATION_REQUIRED"
        assert restarted.evaluate_buy(context) == ()
        assert store.load_latest()["snapshot"]["selected_rank"] == 6
    finally:
        restarted.close_validation_lifecycle()
