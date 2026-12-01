from datetime import datetime, timezone
from decimal import Decimal

from application.strategy_hub.hub import StrategyHub
from core.strategy.registry import StrategyRegistry
from core.strategy.track6_daily_tail_insurance import Track6DailyTailInsurance, Track6State
from core.strategy.track6_order_lifecycle import (
    Track6LifecycleConfig,
    Track6OrderLifecycle,
    Track6RankCandidate,
)
from environments.high_speed.track6_validation_state_store import Track6ValidationStateStore


def _strategy_with_two_open_legs(tmp_path):
    config = Track6LifecycleConfig(first_rank=5, timeout_split="per_order")
    run_id = "S6-STRATEGYHUB-RESERVATION-RETRY"
    store = Track6ValidationStateStore(tmp_path, run_id=run_id)
    lifecycle = Track6OrderLifecycle(config, run_id=run_id, trading_date="20261102")
    candidates = (
        Track6RankCandidate(5, Decimal("487.5"), Decimal("512.5"), "P5", "C5"),
        Track6RankCandidate(6, Decimal("485"), Decimal("515"), "P6", "C6"),
    )
    start = datetime(2026, 11, 2, 1, 0, tzinfo=timezone.utc)
    action = lifecycle.start_preflight(candidates, start, group_id="S6-STRATEGYHUB-GROUP")
    lifecycle.preflight_result(rank=action.rank, available=True, now=start)
    for leg, client_order_id, price in (("put", "P-1", "1.0"), ("call", "C-1", "1.1")):
        lifecycle.submit_order(leg_id=leg, client_order_id=client_order_id, quantity=1, now=start)
        lifecycle.execution_report(
            leg_id=leg, client_order_id=client_order_id, status="FILLED", filled_quantity=1,
            remaining_quantity=0, average_fill_price=Decimal(price), now=start,
        )
    store.append(lifecycle.export_snapshot())

    strategy = Track6DailyTailInsurance(
        lifecycle_config=config, lifecycle_state_store=store, lifecycle_run_id=run_id,
    )
    strategy.lifecycle = lifecycle
    strategy._lifecycle_store_sequence = store.load_latest()["sequence"]
    strategy.state = Track6State(is_active=True, bought_date="20261102", put_open=True, call_open=True)
    return strategy, store


def test_strategyhub_callback_retry_after_reservation_sync_failure_is_idempotent(tmp_path):
    strategy, store = _strategy_with_two_open_legs(tmp_path)
    registry = StrategyRegistry()
    registry.register(strategy)
    hub = StrategyHub(registry, ((strategy.strategy_id, strategy.version),))

    result = type("SyntheticResult", (), {})()
    result.group_complete = True
    result.position_flat = False
    result.pending_legs = 0
    result.reports = (type("SyntheticReport", (), {
        "status": "FILLED",
        "filled_quantity": 1,
        "client_order_id": "PUT-CLOSE-1",
        "execution_id": "SYNTHETIC-S6-CLOSE-PUT-RESERVATION-001",
        "group_id": "S6-STRATEGYHUB-GROUP",
        "leg_id": "put",
    })(),)

    class _ReservationGate:
        def __init__(self):
            self.calls = 0
            self.reservations = {}

        def sync_group_reservation(self, group_id, premiums):
            self.calls += 1
            if self.calls == 1:
                raise RuntimeError("SYNTHETIC_RESERVATION_SYNC_FAILURE")
            self.reservations[group_id] = premiums

    gate = _ReservationGate()

    def factory_callback():
        hub.on_execution_result(
            strategy.strategy_id, "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result,
        )
        gate.sync_group_reservation("S6-STRATEGYHUB-GROUP", {"call": {
            "client_order_id": "C-1",
            "instrument_id": "SYNTHETIC:CALL-1",
            "premium_krw": "275000",
        }})

    import pytest

    with pytest.raises(RuntimeError, match="SYNTHETIC_RESERVATION_SYNC_FAILURE"):
        factory_callback()
    assert strategy.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert strategy.lifecycle.snapshot.status.value == "SINGLE_LEG_HELD"

    factory_callback()

    assert gate.calls == 2
    assert gate.reservations["S6-STRATEGYHUB-GROUP"]["call"]["premium_krw"] == "275000"
    assert strategy.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert strategy.lifecycle.snapshot.status.value == "SINGLE_LEG_HELD"
    assert strategy.state.put_open is False
    assert strategy.state.call_open is True
    assert store.load_latest()["snapshot"]["open_quantity"] == {"put": 0, "call": 1}


def test_s6_close_callback_receipt_survives_restart_and_deduplicates_replay(tmp_path):
    strategy, store = _strategy_with_two_open_legs(tmp_path)
    result = type("SyntheticResult", (), {})()
    result.group_complete = True
    result.position_flat = False
    result.pending_legs = 0
    result.reports = (type("SyntheticReport", (), {
        "status": "FILLED",
        "filled_quantity": 1,
        "client_order_id": "PUT-CLOSE-DURABLE-1",
        "execution_id": "SYNTHETIC-S6-DURABLE-CLOSE-001",
        "group_id": "S6-STRATEGYHUB-GROUP",
        "leg_id": "put",
        "instrument_id": "SYNTHETIC:PUT-1",
    })(),)

    strategy.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)
    first_snapshot = store.load_latest()["snapshot"]
    assert first_snapshot["open_quantity"] == {"put": 0, "call": 1}

    restored = Track6DailyTailInsurance(
        lifecycle_config=strategy.lifecycle_config,
        lifecycle_state_store=store,
        lifecycle_run_id=strategy.lifecycle_run_id,
    )
    lifecycle = restored._ensure_lifecycle("20261102")
    assert lifecycle is not None
    lifecycle.complete_restart_reconciliation(
        open_orders={}, positions={"put": 0, "call": 1}, order_ids_match=True,
    )
    before_replay = lifecycle.export_snapshot()

    restored.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    assert lifecycle.export_snapshot() == before_replay
    latest = store.load_latest()["snapshot"]
    assert latest["open_quantity"] == {"put": 0, "call": 1}
    assert latest["applied_close_execution_receipts"]



def test_s6_replayed_execution_id_with_different_contract_identity_fails_closed(tmp_path):
    import pytest
    from core.strategy.track6_daily_tail_insurance import Track6LifecycleRecoveryError

    strategy, store = _strategy_with_two_open_legs(tmp_path)
    result = type("SyntheticResult", (), {})()
    result.group_complete = True
    result.position_flat = False
    result.pending_legs = 0
    report = type("SyntheticReport", (), {
        "status": "FILLED",
        "filled_quantity": 1,
        "client_order_id": "PUT-CLOSE-IDENTITY-1",
        "execution_id": "SYNTHETIC-S6-IDENTITY-CLOSE-001",
        "group_id": "S6-STRATEGYHUB-GROUP",
        "leg_id": "put",
        "instrument_id": "SYNTHETIC:PUT-1",
    })()
    result.reports = (report,)
    strategy.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    restored = Track6DailyTailInsurance(
        lifecycle_config=strategy.lifecycle_config,
        lifecycle_state_store=store,
        lifecycle_run_id=strategy.lifecycle_run_id,
    )
    lifecycle = restored._ensure_lifecycle("20261102")
    lifecycle.complete_restart_reconciliation(
        open_orders={}, positions={"put": 0, "call": 1}, order_ids_match=True,
    )
    report.instrument_id = "SYNTHETIC:OTHER-PUT"

    with pytest.raises(Track6LifecycleRecoveryError, match="IDENTITY_CONFLICT"):
        restored.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)



def test_s6_stale_runtime_instance_does_not_append_duplicate_callback_snapshot(tmp_path):
    strategy_a, store = _strategy_with_two_open_legs(tmp_path)
    strategy_b = Track6DailyTailInsurance(
        lifecycle_config=strategy_a.lifecycle_config,
        lifecycle_state_store=store,
        lifecycle_run_id=strategy_a.lifecycle_run_id,
    )
    lifecycle_b = strategy_b._ensure_lifecycle("20261102")
    assert lifecycle_b is not None
    lifecycle_b.complete_restart_reconciliation(
        open_orders={}, positions={"put": 1, "call": 1}, order_ids_match=True,
    )
    strategy_b.state = Track6State(
        is_active=True, bought_date="20261102", put_open=True, call_open=True,
    )
    result = type("SyntheticResult", (), {})()
    result.group_complete = True
    result.position_flat = False
    result.pending_legs = 0
    result.reports = (type("SyntheticReport", (), {
        "status": "FILLED",
        "filled_quantity": 1,
        "client_order_id": "PUT-CLOSE-CONCURRENT-1",
        "execution_id": "SYNTHETIC-S6-CONCURRENT-CLOSE-001",
        "group_id": "S6-STRATEGYHUB-GROUP",
        "leg_id": "put",
        "instrument_id": "SYNTHETIC:PUT-1",
    })(),)

    strategy_a.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)
    first_sequence = store.load_latest()["sequence"]
    strategy_b.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    latest = store.load_latest()
    assert latest["sequence"] == first_sequence
    assert latest["snapshot"]["open_quantity"] == {"put": 0, "call": 1}
    assert strategy_b.lifecycle.snapshot.open_quantity == {"put": 0, "call": 1}
    assert strategy_b.lifecycle.snapshot.status.value == "RECONCILIATION_REQUIRED"
    assert strategy_b.state.put_open is False
    assert strategy_b.state.call_open is True



def test_s6_close_callback_without_stable_order_identity_fails_closed(tmp_path):
    import pytest
    from core.strategy.track6_daily_tail_insurance import Track6LifecycleRecoveryError

    strategy, store = _strategy_with_two_open_legs(tmp_path)
    result = type("SyntheticResult", (), {})()
    result.group_complete = True
    result.position_flat = False
    result.pending_legs = 0
    result.reports = (type("SyntheticReport", (), {
        "status": "FILLED",
        "filled_quantity": 1,
        "group_id": "S6-STRATEGYHUB-GROUP",
        "leg_id": "put",
    })(),)
    before = store.load_latest()

    with pytest.raises(Track6LifecycleRecoveryError, match="IDENTITY_MISSING"):
        strategy.on_execution_result("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", result)

    assert store.load_latest()["record_sha256"] == before["record_sha256"]
    assert strategy.lifecycle.snapshot.open_quantity == {"put": 1, "call": 1}
