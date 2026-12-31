from types import SimpleNamespace

import pytest

from application.composition.virtual_multi_leg_execution import _AckAdapter
from environments.high_speed.track6_validation_outbox_store import Track6ValidationOutboxStore


def _command():
    return SimpleNamespace(
        client_order_id="S6-OUTBOX-PUT", instrument_id="SYNTHETIC_CONTRACT:PUT:485",
        broker_symbol="SYNTHETIC_CONTRACT:PUT:485", side="BUY", quantity=1,
        order_type="LIMIT", asset_type="OPTION", requested_price="1.25",
        strategy_id="track6_daily_tail_insurance", order_purpose="DAILY_TAIL_INSURANCE_ENTRY",
        track_id="track6_daily_tail_insurance", tag_id="put", group_id="S6-OUTBOX",
        leg_id="put", position_role="LONG_PUT",
        instrument_identity=SimpleNamespace(
            instrument_id="SYNTHETIC_CONTRACT:PUT:485", symbol="SYNTHETIC_CONTRACT:PUT:485",
            expiry="20261210", option_type="PUT", strike="485", contract_multiplier="250000",
            identity_source="SYNTHETIC:DERIVED_SCENARIO",
        ),
    )


def test_ack_adapter_durably_records_intent_before_virtual_broker_submit(tmp_path):
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-OUTBOX")
    command = _command()

    class Broker:
        calls = 0

        def submit(self, received):
            self.calls += 1
            assert received is command
            assert store.unresolved_client_order_ids() == (command.client_order_id,)
            return SimpleNamespace(
                client_order_id=command.client_order_id, broker_order_id="VIRTUAL-1",
                execution_id="EXEC-1", status="FILLED", filled_quantity=1,
                remaining_quantity=0, execution_price="1.25", execution_timestamp="2026-12-01T09:01:00+09:00",
                fee="0", rejected_reason=None, group_id=command.group_id, leg_id=command.leg_id,
                execution_fills=(),
            )

    broker = Broker()
    adapter = _AckAdapter(broker, before_submit=store.record_submit_intent)
    adapter.submit(command)
    assert broker.calls == 1
    assert store.unresolved_client_order_ids() == (command.client_order_id,)
    store.record_execution_result(adapter.last_report)
    assert store.unresolved_client_order_ids() == ()


def test_ack_adapter_does_not_submit_when_durable_intent_write_fails():
    class Broker:
        calls = 0

        def submit(self, _command):
            self.calls += 1

    broker = Broker()

    def fail_before_submit(_command):
        raise RuntimeError("OUTBOX_WRITE_FAILED")

    adapter = _AckAdapter(broker, before_submit=fail_before_submit)
    with pytest.raises(RuntimeError, match="OUTBOX_WRITE_FAILED"):
        adapter.submit(_command())
    assert broker.calls == 0


def test_bridge_submit_intent_hook_is_s6_scoped(tmp_path):
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-OUTBOX")
    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.validation_only_track6_outbox_store = store
    bridge._record_validation_only_submit_intent(_command())
    assert store.unresolved_client_order_ids() == ("S6-OUTBOX-PUT",)

    non_s6 = _command()
    non_s6.strategy_id = "track5_gap_divergence"
    bridge._record_validation_only_submit_intent(non_s6)
    assert store.unresolved_client_order_ids() == ("S6-OUTBOX-PUT",)


def test_unresolved_outbox_restart_gate_trips_x2_before_runtime_admission(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )

    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-OUTBOX")
    store.record_submit_intent(_command())

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    unresolved = _enforce_track6_outbox_recovery_gate(store, stop)
    assert unresolved == ("S6-OUTBOX-PUT",)
    assert stop.reason == "X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:1"


def test_unresolved_outbox_restart_without_x2_switch_fails_closed(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )

    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-OUTBOX")
    store.record_submit_intent(_command())
    with pytest.raises(RuntimeError, match="TRACK6_OUTBOX_RECOVERY_REQUIRES_X2_STOP_SWITCH"):
        _enforce_track6_outbox_recovery_gate(store, None)
from decimal import Decimal


def test_bridge_persists_cancel_intent_before_virtual_broker_cancel(tmp_path):
    from contracts.types import ExecutionLeg, MultiLegExecutionPlan
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-CANCEL-OUTBOX")
    command = _command()
    command.client_order_id = "S6-CANCEL-PUT"
    command.group_id = "S6-CANCEL-OUTBOX"
    store.record_submit_intent(command)

    def report(status, execution_id, remaining_quantity):
        return SimpleNamespace(
            client_order_id=command.client_order_id, broker_order_id="VIRTUAL-CANCEL-1",
            execution_id=execution_id, status=status, filled_quantity=1,
            remaining_quantity=remaining_quantity, execution_price="1.25",
            execution_timestamp="2026-12-01T09:01:00+09:00", fee="0",
            rejected_reason=None, group_id=command.group_id, leg_id="put",
            execution_fills=(),
        )

    store.record_execution_result(report("PARTIALLY_FILLED", "EXEC-PARTIAL", 1))

    class Broker:
        def cancel(self, client_order_id, lifecycle_reason=None):
            assert client_order_id == command.client_order_id
            events = [record["event"] for record in store.load_records()]
            assert events[-1] == "CANCEL_INTENT"
            assert store.unresolved_client_order_ids() == (command.client_order_id,)

        def query(self, client_order_id):
            assert client_order_id == command.client_order_id
            return report("CANCELLED", "EXEC-CANCELLED", 0)

    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.validation_only_track6_outbox_store = store
    leg = ExecutionLeg(leg_id="put", side="SELL", quantity=1,
                       option_type="PUT", strike=Decimal("485"))
    bridge.pending_legs = {
        command.client_order_id: (
            MultiLegExecutionPlan(
                group_id=command.group_id, strategy_id="track6_daily_tail_insurance",
                purpose="DAILY_TAIL_INSURANCE_CLOSE", legs=(leg,), attempt_id="A1",
            ),
            leg,
            command,
        )
    }
    bridge.ack = SimpleNamespace(broker=Broker())
    bridge._pending_attempt_ids = {}
    bridge.groups = {}
    bridge._validate_pending_query_identity = lambda *_args: None
    bridge._validate_pending_query_quantity_conservation = lambda *_args: None
    bridge._validate_pending_query_fill_progression = lambda *_args: None
    bridge.execute = lambda *_args, **_kwargs: SimpleNamespace(reports=())

    result = bridge.cancel_pending_order(command.client_order_id, reason="S6_TIMEOUT")
    assert result.reports == ()
    assert store.unresolved_client_order_ids() == (command.client_order_id,)
    store.record_execution_result(Broker().query(command.client_order_id))
    assert store.unresolved_client_order_ids() == ()


def test_new_runtime_run_id_detects_unresolved_intent_from_previous_process_run(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )

    previous_process = Track6ValidationOutboxStore(tmp_path, run_id="S6-PREVIOUS-PROCESS")
    previous_process.record_submit_intent(_command())

    restarted_process = Track6ValidationOutboxStore(tmp_path, run_id="S6-NEW-PROCESS")

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    unresolved = _enforce_track6_outbox_recovery_gate(restarted_process, stop)

    assert unresolved == ("S6-PREVIOUS-PROCESS:S6-OUTBOX-PUT",)
    assert stop.reason == "X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:1"


def test_new_runtime_run_id_blocks_previous_nonflat_lifecycle_snapshot(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
    )

    state_root = tmp_path / "state"
    previous_process = Track6ValidationStateStore(
        state_root, run_id="S6-PREVIOUS-PROCESS",
    )
    previous_process.append({
        "run_id": "S6-PREVIOUS-PROCESS",
        "status": "PAIR_ACTIVE",
        "open_quantity": {"put": 1, "call": 1},
        "working_client_order_id": None,
    })

    current_outbox = Track6ValidationOutboxStore(
        tmp_path / "outbox", run_id="S6-NEW-PROCESS",
    )
    current_state = Track6ValidationStateStore(
        state_root, run_id="S6-NEW-PROCESS",
    )

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    recovery = _enforce_track6_outbox_recovery_gate(
        current_outbox, stop, current_state,
    )

    assert recovery == ("S6-PREVIOUS-PROCESS:LIFECYCLE:PAIR_ACTIVE",)
    assert stop.reason == "X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:1"


def test_new_runtime_run_id_allows_previous_flat_lifecycle_snapshot(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
    )

    state_root = tmp_path / "state"
    previous_process = Track6ValidationStateStore(
        state_root, run_id="S6-PREVIOUS-FLAT",
    )
    previous_process.append({
        "run_id": "S6-PREVIOUS-FLAT",
        "status": "FLAT_CONFIRMED",
        "open_quantity": {"put": 0, "call": 0},
        "working_client_order_id": None,
    })

    current_outbox = Track6ValidationOutboxStore(
        tmp_path / "outbox", run_id="S6-NEW-PROCESS",
    )
    current_state = Track6ValidationStateStore(
        state_root, run_id="S6-NEW-PROCESS",
    )

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    recovery = _enforce_track6_outbox_recovery_gate(
        current_outbox, stop, current_state,
    )

    assert recovery == ()
    assert stop.reason is None


def test_same_run_id_restart_blocks_nonflat_lifecycle_even_after_terminal_order(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
    )

    state_root = tmp_path / "state"
    state = Track6ValidationStateStore(state_root, run_id="S6-SAME-RUN")
    state.append({
        "run_id": "S6-SAME-RUN",
        "status": "PAIR_ACTIVE",
        "open_quantity": {"put": 1, "call": 1},
        "working_client_order_id": None,
    })
    outbox = Track6ValidationOutboxStore(
        tmp_path / "outbox", run_id="S6-SAME-RUN",
    )
    outbox.record_submit_intent(_command())
    outbox.record_execution_result(SimpleNamespace(
        client_order_id="S6-OUTBOX-PUT",
        broker_order_id="VIRTUAL-ORDER-1",
        execution_id="EXEC-S6-OPEN",
        status="FILLED",
        filled_quantity=1,
        remaining_quantity=0,
        execution_price="1.25",
        execution_timestamp="2026-12-02T09:00:00+09:00",
        fee="0",
        rejected_reason=None,
        group_id="S6-OUTBOX",
        leg_id="put",
        execution_fills=(),
    ))
    assert outbox.unresolved_client_order_ids() == ()

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    recovery = _enforce_track6_outbox_recovery_gate(outbox, stop, state)

    assert recovery == ("S6-SAME-RUN:LIFECYCLE:PAIR_ACTIVE",)
    assert stop.reason == "X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:1"

def test_verified_checkpoint_restore_allows_same_run_active_lifecycle(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
    )

    run_id = "S6-CHECKPOINT-RESUME"
    state = Track6ValidationStateStore(tmp_path / "state", run_id=run_id)
    state.append({
        "run_id": run_id,
        "status": "PAIR_ACTIVE",
        "open_quantity": {"put": 1, "call": 1},
        "working_client_order_id": None,
    })
    outbox = Track6ValidationOutboxStore(tmp_path / "outbox", run_id=run_id)

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    recovery = _enforce_track6_outbox_recovery_gate(
        outbox,
        stop,
        state,
        allow_current_run_active_lifecycle=True,
    )

    assert recovery == ()
    assert stop.reason is None


def test_checkpoint_restore_still_blocks_unresolved_current_run_outbox(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
    )

    run_id = "S6-CHECKPOINT-UNRESOLVED"
    state = Track6ValidationStateStore(tmp_path / "state", run_id=run_id)
    state.append({
        "run_id": run_id,
        "status": "PAIR_ACTIVE",
        "open_quantity": {"put": 1, "call": 1},
        "working_client_order_id": None,
    })
    outbox = Track6ValidationOutboxStore(tmp_path / "outbox", run_id=run_id)
    outbox.record_submit_intent(_command())

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    recovery = _enforce_track6_outbox_recovery_gate(
        outbox,
        stop,
        state,
        allow_current_run_active_lifecycle=True,
    )

    assert recovery == ("S6-OUTBOX-PUT",)
    assert stop.reason == "X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:1"


def test_checkpoint_restore_still_blocks_other_run_active_lifecycle(tmp_path):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
    )

    state_root = tmp_path / "state"
    previous = Track6ValidationStateStore(state_root, run_id="S6-OTHER-RUN")
    previous.append({
        "run_id": "S6-OTHER-RUN",
        "status": "PAIR_ACTIVE",
        "open_quantity": {"put": 1, "call": 1},
        "working_client_order_id": None,
    })
    current_id = "S6-CURRENT-RESUME"
    state = Track6ValidationStateStore(state_root, run_id=current_id)
    outbox = Track6ValidationOutboxStore(tmp_path / "outbox", run_id=current_id)

    class StopSwitch:
        reason = None

        def trip(self, reason):
            self.reason = reason

    stop = StopSwitch()
    recovery = _enforce_track6_outbox_recovery_gate(
        outbox,
        stop,
        state,
        allow_current_run_active_lifecycle=True,
    )

    assert recovery == ("S6-OTHER-RUN:LIFECYCLE:PAIR_ACTIVE",)
    assert stop.reason == "X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:1"


@pytest.mark.parametrize(
    "open_quantity",
    [
        {"put": 0.5, "call": 0},
        {"put": 0},
    ],
    ids=["fractional-positive-quantity", "missing-call-leg"],
)
def test_recovery_gate_rejects_malformed_flat_lifecycle_quantities(tmp_path, open_quantity):
    from application.composition.automated_virtual_runtime_factory import (
        _enforce_track6_outbox_recovery_gate,
    )
    from environments.high_speed.track6_validation_state_store import (
        Track6ValidationStateStore,
        Track6ValidationStateStoreError,
    )

    state = Track6ValidationStateStore(tmp_path / "state", run_id="S6-OLD-RUN")
    state.append({
        "run_id": "S6-OLD-RUN",
        "status": "FLAT_CONFIRMED",
        "open_quantity": open_quantity,
        "working_client_order_id": None,
    })
    outbox = Track6ValidationOutboxStore(tmp_path / "outbox", run_id="S6-NEW-RUN")

    class StopSwitch:
        def trip(self, reason):
            self.reason = reason

    with pytest.raises(Track6ValidationStateStoreError):
        _enforce_track6_outbox_recovery_gate(outbox, StopSwitch(), state)
