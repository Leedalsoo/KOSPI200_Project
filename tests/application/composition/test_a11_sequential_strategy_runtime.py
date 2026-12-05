from __future__ import annotations

from types import SimpleNamespace

import pytest
from application.composition.validation_only_runtime_auto_stop_switch import (
    SqliteRuntimeStopSwitchStateStore,
    ValidationOnlyRuntimeAutoStopSwitch,
)

from application.composition.automated_virtual_runtime_factory import (
    attach_a11_s6_s9_sequential_validation_runtime,
)
from application.composition.automated_virtual_trading_loop import (
    AutomatedVirtualTradingLoop,
)
from application.composition.strategy_runtime_admission_lock import (
    StrategyRuntimeAdmissionLocked,
)
from application.composition.validation_only_sequential_strategy_runtime import (
    S6_STRATEGY_KEY,
    S9_STRATEGY_KEY,
    SequentialStrategyFlatnessEvidence,
    SequentialStrategyTransitionError,
    SqliteSequentialStrategyAllocatorStateStore,
    ValidationOnlySequentialStrategyRuntimeAdapter,
    build_s9_sequential_flatness_evidence,
)


def _evidence(strategy_id: str, **overrides) -> SequentialStrategyFlatnessEvidence:
    values = {
        "strategy_id": strategy_id,
        "lifecycle_status": "FLAT_CONFIRMED",
        "open_position_count": 0,
        "pending_order_count": 0,
        "unresolved_multi_leg_count": 0,
        "unresolved_reservation_count": 0,
        "position_snapshot_complete": True,
        "orders_reconciled": True,
        "provenance": "SYNTHETIC_VALIDATION_ONLY",
    }
    values.update(overrides)
    return SequentialStrategyFlatnessEvidence(**values)


def _adapter(tmp_path, *, s9_validation_enabled=False, run_id="A11-SEQ-TEST"):
    return ValidationOnlySequentialStrategyRuntimeAdapter(
        run_id=run_id,
        state_store=SqliteSequentialStrategyAllocatorStateStore(tmp_path / "allocator.sqlite3"),
        lock_path=tmp_path / "global-runtime.lock",
        s9_validation_enabled=s9_validation_enabled,
    )


def test_a11_sequential_allocator_starts_s6_only_and_holds_s9_by_default(tmp_path):
    adapter = _adapter(tmp_path)
    try:
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
        assert adapter.selected_strategy_keys((S6_STRATEGY_KEY, S9_STRATEGY_KEY)) == (S6_STRATEGY_KEY,)
        adapter.confirm_flat(_evidence(S6_STRATEGY_KEY[0]))
        assert adapter.active_strategy_id is None
        assert adapter.selected_strategy_keys((S6_STRATEGY_KEY, S9_STRATEGY_KEY)) == ()
        assert adapter.snapshot().completed_strategy_ids == (S6_STRATEGY_KEY[0],)
        assert adapter.snapshot().reason == "S9_NOT_APPROVED_OR_ENABLED"
    finally:
        adapter.close()


def test_a11_sequential_allocator_rejects_incomplete_flatness_evidence(tmp_path):
    adapter = _adapter(tmp_path)
    try:
        with pytest.raises(SequentialStrategyTransitionError, match="FLAT_EVIDENCE_INCOMPLETE"):
            adapter.confirm_flat(_evidence(S6_STRATEGY_KEY[0], pending_order_count=1))
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
    finally:
        adapter.close()


@pytest.mark.parametrize(
    "overrides",
    [
        {"lifecycle_status": "PAIR_ACTIVE"},
        {"open_position_count": 1},
        {"pending_order_count": 1},
        {"unresolved_multi_leg_count": 1},
        {"unresolved_reservation_count": 1},
        {"position_snapshot_complete": False},
        {"orders_reconciled": False},
        {"provenance": "UNVERIFIED"},
    ],
)
def test_a11_sequential_allocator_fails_closed_for_every_nonflat_boundary(tmp_path, overrides):
    adapter = _adapter(tmp_path)
    try:
        with pytest.raises(SequentialStrategyTransitionError):
            adapter.confirm_flat(_evidence(S6_STRATEGY_KEY[0], **overrides))
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
    finally:
        adapter.close()


def test_a11_sequential_allocator_switches_to_s9_only_after_confirmed_s6_flat_and_persists(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=True)
    adapter.confirm_flat(_evidence(S6_STRATEGY_KEY[0]))
    assert adapter.active_strategy_id == S9_STRATEGY_KEY[0]
    assert adapter.selected_strategy_keys((S6_STRATEGY_KEY, S9_STRATEGY_KEY)) == (S9_STRATEGY_KEY,)
    assert adapter.selected_strategy_keys((S6_STRATEGY_KEY,)) == ()
    adapter.close()

    restored = _adapter(tmp_path, s9_validation_enabled=True)
    try:
        assert restored.active_strategy_id == S9_STRATEGY_KEY[0]
        assert restored.snapshot().completed_strategy_ids == (S6_STRATEGY_KEY[0],)
        restored.confirm_flat(_evidence(S9_STRATEGY_KEY[0]))
        assert restored.active_strategy_id is None
        assert restored.snapshot().completed_strategy_ids == (S6_STRATEGY_KEY[0], S9_STRATEGY_KEY[0])
    finally:
        restored.close()


def test_a11_sequential_allocator_rejects_s9_completion_before_s6_and_policy_change_on_restart(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=False)
    with pytest.raises(SequentialStrategyTransitionError, match="ACTIVE_STRATEGY_MISMATCH"):
        adapter.confirm_flat(_evidence(S9_STRATEGY_KEY[0]))
    adapter.close()

    with pytest.raises(SequentialStrategyTransitionError, match="S9_VALIDATION_POLICY_CHANGED"):
        _adapter(tmp_path, s9_validation_enabled=True)


def test_a11_sequential_allocator_owns_one_shared_process_lock_until_close(tmp_path):
    first = _adapter(tmp_path)
    try:
        with pytest.raises(StrategyRuntimeAdmissionLocked, match="GLOBAL_ADMISSION_LOCKED"):
            ValidationOnlySequentialStrategyRuntimeAdapter(
                run_id="A11-SEQ-SECOND",
                state_store=SqliteSequentialStrategyAllocatorStateStore(tmp_path / "second.sqlite3"),
                lock_path=tmp_path / "global-runtime.lock",
                s9_validation_enabled=False,
            )
    finally:
        first.close()

    second = ValidationOnlySequentialStrategyRuntimeAdapter(
        run_id="A11-SEQ-SECOND",
        state_store=SqliteSequentialStrategyAllocatorStateStore(tmp_path / "second.sqlite3"),
        lock_path=tmp_path / "global-runtime.lock",
        s9_validation_enabled=False,
    )
    second.close()


def test_a11_runtime_loop_uses_allocator_to_select_exactly_one_strategy(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=True)

    class _RecordingHub:
        def __init__(self):
            self.selected = []

        def run(self, contexts, selected=None):
            self.selected.append(tuple(selected or ()))
            return type("Result", (), {"signals": (), "failures": ()})()

    loop = object.__new__(AutomatedVirtualTradingLoop)
    loop.strategy_hub = _RecordingHub()
    loop.validation_only_sequential_strategy_adapter = adapter
    loop.validation_only_sequential_strategy_keys = (S6_STRATEGY_KEY, S9_STRATEGY_KEY)
    try:
        loop._run_strategy_hub({S6_STRATEGY_KEY[0]: object(), S9_STRATEGY_KEY[0]: object()})
        assert loop.strategy_hub.selected[-1] == (S6_STRATEGY_KEY,)
        adapter.confirm_flat(_evidence(S6_STRATEGY_KEY[0]))
        loop._run_strategy_hub({S6_STRATEGY_KEY[0]: object(), S9_STRATEGY_KEY[0]: object()})
        assert loop.strategy_hub.selected[-1] == (S9_STRATEGY_KEY,)
    finally:
        adapter.close()


def test_a11_runtime_loop_advances_allocator_only_after_flatness_provider_evidence(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=True)
    loop = object.__new__(AutomatedVirtualTradingLoop)
    loop.validation_only_sequential_strategy_adapter = adapter
    loop.sequential_flatness_evidence_provider = lambda strategy_id: None
    try:
        loop._advance_sequential_allocator_if_flat()
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
        loop.sequential_flatness_evidence_provider = lambda strategy_id: _evidence(strategy_id)
        loop._advance_sequential_allocator_if_flat()
        assert adapter.active_strategy_id == S9_STRATEGY_KEY[0]
    finally:
        adapter.close()


def test_a11_factory_holds_s9_when_validation_flag_is_not_enabled(tmp_path):
    required = {
        "synthetic_runtime_sources": object(),
        "validation_only_track6_execution_gate": object(),
        "validation_only_track6_lifecycle_config": object(),
        "validation_only_runtime_stop_switch": object(),
        "risk_engine": object(),
        "risk_guard_status_source": object(),
        "validation_only_s9_runtime_adapter": object(),
    }
    with pytest.raises(ValueError, match="A11_S9_UNAPPROVED_DEFAULT_MUST_HOLD_S9"):
        attach_a11_s6_s9_sequential_validation_runtime(
            None,
            strategy_keys=(S6_STRATEGY_KEY, S9_STRATEGY_KEY),
            run_id="A11-FACTORY-S9-HELD",
            lock_path=tmp_path / "factory.lock",
            state_store_path=tmp_path / "factory.sqlite3",
            s9_validation_enabled=False,
            **required,
        )


def test_a11_factory_requires_manifest_bound_s9_adapter_for_synthetic_s9_scenario(tmp_path):
    required = {
        "synthetic_runtime_sources": object(),
        "validation_only_track6_execution_gate": object(),
        "validation_only_track6_lifecycle_config": object(),
        "validation_only_runtime_stop_switch": object(),
        "risk_engine": object(),
        "risk_guard_status_source": object(),
    }
    with pytest.raises(ValueError, match="A11_S9_VALIDATION_SCENARIO_REQUIRES_SYNTHETIC_S9_ADAPTER"):
        attach_a11_s6_s9_sequential_validation_runtime(
            None,
            strategy_keys=(S6_STRATEGY_KEY, S9_STRATEGY_KEY),
            run_id="A11-FACTORY-S9-SYNTHETIC",
            lock_path=tmp_path / "factory.lock",
            state_store_path=tmp_path / "factory.sqlite3",
            s9_validation_enabled=True,
            **required,
        )


def test_a11_runtime_loop_close_releases_shared_process_lock(tmp_path):
    adapter = _adapter(tmp_path)

    class _Market:
        def unsubscribe(self, callback):
            self.unsubscribed = callback

        def unsubscribe_quote_only(self, callback):
            self.quote_unsubscribed = callback

    loop = object.__new__(AutomatedVirtualTradingLoop)
    loop._closed = False
    loop.bundle = type("Bundle", (), {"market": _Market()})()
    loop.validation_only_sequential_strategy_adapter = adapter
    loop.runtime_close_callbacks = ()
    loop.on_tick = lambda tick: None
    loop.on_quote_only_tick = lambda tick: None

    loop.close()
    assert loop._closed is True

    replacement = _adapter(tmp_path)
    replacement.close()


def test_a11_runtime_loop_latches_x2_when_flatness_provider_raises(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=True)

    class _Stop:
        def __init__(self):
            self.reasons = []

        def snapshot(self):
            return type('Snapshot', (), {'status': 'ARMED'})()

        def trip(self, reason):
            self.reasons.append(reason)

    loop = object.__new__(AutomatedVirtualTradingLoop)
    loop.validation_only_sequential_strategy_adapter = adapter
    loop.sequential_flatness_evidence_provider = lambda strategy_id: (_ for _ in ()).throw(OSError("synthetic read failure"))
    loop.runtime_stop_switch = _Stop()
    try:
        with pytest.raises(RuntimeError, match="A11_SEQUENTIAL_ALLOCATOR_HANDOFF_FAILED_CLOSED"):
            loop._advance_sequential_allocator_if_flat()
        assert loop.runtime_stop_switch.reasons[0].startswith("X2_SEQUENTIAL_ALLOCATOR_EVIDENCE_FAILED:")
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
    finally:
        adapter.close()

class _EmptyS9DurableStore:
    recovery_required = False

    def active_reservations(self):
        return {}

    def pending_retries(self):
        return {}

    def pending_run_ids(self):
        return set()


def test_a11_s9_flatness_evidence_requires_closed_state_and_zero_runtime_debt():
    from types import SimpleNamespace

    strategy = SimpleNamespace(state=SimpleNamespace(state="OVERNIGHT_INSURANCE_CLOSED"))
    evidence = build_s9_sequential_flatness_evidence(
        strategy=strategy, account_positions={}, open_lots=(), pending_order_ids=(),
        pending_multi_leg_count=0, durable_state_store=_EmptyS9DurableStore(),
    )
    assert evidence is not None and evidence.is_flat

    pending_store = _EmptyS9DurableStore()
    pending_store.active_reservations = lambda: {"S9-GROUP": "1000"}
    blocked = build_s9_sequential_flatness_evidence(
        strategy=strategy, account_positions={}, open_lots=(), pending_order_ids=(),
        pending_multi_leg_count=0, durable_state_store=pending_store,
    )
    assert blocked is None

    open_strategy = SimpleNamespace(state=SimpleNamespace(state="OVERNIGHT_INSURANCE_PARTIAL"))
    blocked_open = build_s9_sequential_flatness_evidence(
        strategy=open_strategy, account_positions={}, open_lots=(), pending_order_ids=(),
        pending_multi_leg_count=0, durable_state_store=_EmptyS9DurableStore(),
    )
    assert blocked_open is None



def test_a12_x2_latched_runtime_does_not_advance_s6_allocator_to_s9(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=True)

    class _LatchedStop:
        def snapshot(self):
            return type("Snapshot", (), {"status": "LATCHED"})()

        def trip(self, reason):
            raise AssertionError(f"already-latched stop must not be retripped: {reason}")

    loop = object.__new__(AutomatedVirtualTradingLoop)
    loop.validation_only_sequential_strategy_adapter = adapter
    loop.sequential_flatness_evidence_provider = lambda strategy_id: _evidence(strategy_id)
    loop.runtime_stop_switch = _LatchedStop()
    try:
        loop._advance_sequential_allocator_if_flat()
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
        assert adapter.snapshot().completed_strategy_ids == ()
    finally:
        adapter.close()


def test_a12_sequential_handoff_latches_x2_when_stop_snapshot_is_unavailable(tmp_path):
    adapter = _adapter(tmp_path, s9_validation_enabled=True)

    class _SyntheticRiskGuard:
        def __init__(self):
            self.latched = False

        def snapshot(self):
            return SimpleNamespace(
                admission_allowed=not self.latched,
                kill_switch_engaged=self.latched,
            )

        def engage(self, reason):
            self.latched = True

        def evaluate(self, *, health, kill_switch_engaged):
            self.latched = bool(kill_switch_engaged)

    class _SyntheticRiskEngine:
        def __init__(self):
            self.latched = False

        def is_kill_switch_active(self):
            return self.latched

        def trigger_kill_switch(self, reason):
            self.latched = True

    guard = _SyntheticRiskGuard()
    engine = _SyntheticRiskEngine()
    actual_stop = ValidationOnlyRuntimeAutoStopSwitch(
        risk_guard=guard,
        risk_engine=engine,
        state_store=SqliteRuntimeStopSwitchStateStore(tmp_path / "x2-stop.sqlite3"),
    )

    class _UnavailableSnapshotProxy:
        def snapshot(self):
            raise OSError("synthetic stop-state read failure")

        def trip(self, reason):
            return actual_stop.trip(reason)

    loop = object.__new__(AutomatedVirtualTradingLoop)
    loop.validation_only_sequential_strategy_adapter = adapter
    loop.sequential_flatness_evidence_provider = lambda strategy_id: _evidence(strategy_id)
    loop.runtime_stop_switch = _UnavailableSnapshotProxy()
    try:
        with pytest.raises(RuntimeError, match="A11_SEQUENTIAL_ALLOCATOR_STOP_STATUS_UNAVAILABLE"):
            loop._advance_sequential_allocator_if_flat()
        state = actual_stop.snapshot()
        assert state.status == "TRIPPED"
        assert state.reasons == ("X2_SEQUENTIAL_ALLOCATOR_STOP_STATUS_FAILED:OSError",)
        assert state.persistence_confirmed is True
        assert state.latch_confirmed is True
        assert state.order_admission_blocked is True
        assert guard.latched is True
        assert engine.latched is True
        assert adapter.active_strategy_id == S6_STRATEGY_KEY[0]
        assert adapter.snapshot().completed_strategy_ids == ()
    finally:
        adapter.close()
