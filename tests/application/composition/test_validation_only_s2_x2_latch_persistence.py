
from datetime import UTC, datetime
import multiprocessing
import sqlite3
from types import SimpleNamespace

import pytest

from application.composition.validation_only_runtime_auto_stop_switch import (
    SqliteRuntimeStopSwitchStateStore,
    ValidationOnlyRuntimeAutoStopSwitch,
)
from application.composition.validation_only_s2_source_evidence_providers import (
    build_validation_only_s2_runtime_evidence_chain,
)
from contracts.trading_state import SensorLevel
from core.risk.risk_guard import RiskGuard
from tests.application.composition.test_validation_only_s2_source_evidence_providers import (
    DECISIONS,
    ROOT,
    TICK,
    _pre_entry_alternative,
)

ORIGINAL_ROOT = ROOT.parent / "KOSPI200_Project" / "data" / "kis_market_data_restart"



def _trip_x2_store_from_process(database_path, anchor_path, index, start, results):
    if not start.wait(15):
        results.put(("error", index, "START_BARRIER_TIMEOUT"))
        return
    try:
        store = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
        persisted = store.trip(f"SYNTHETIC:PROCESS:{index}", datetime.now(UTC))
        results.put(("ok", index, len(persisted.reasons)))
    except Exception as exc:  # pragma: no cover - surfaced to parent process
        results.put(("error", index, repr(exc)))


class _RiskEngine:
    def __init__(self):
        self.active = False
        self.reasons = []

    def is_kill_switch_active(self):
        return self.active

    def trigger_kill_switch(self, reason):
        self.active = True
        self.reasons.append(reason)


def _risk_guard_source():
    return SimpleNamespace(
        snapshot=lambda: SimpleNamespace(
            observed_at=datetime.now(UTC),
            health_level=SensorLevel.GREEN,
            admission_allowed=True,
            kill_switch_engaged=False,
            reason="HEALTHY",
            decision_version="T11_SYNTHETIC_TEST",
        )
    )


def _chain(run_id, tmp_path):
    alternative = _pre_entry_alternative(run_id)
    stop = ValidationOnlyRuntimeAutoStopSwitch(
        risk_guard=RiskGuard(),
        risk_engine=_RiskEngine(),
        state_store=SqliteRuntimeStopSwitchStateStore(tmp_path / "x2.sqlite3"),
    )
    chain = build_validation_only_s2_runtime_evidence_chain(
        project_root=ROOT,
        original_source_root=ORIGINAL_ROOT,
        run_id=run_id,
        bridge=alternative.vssf_adapter.bridge,
        vssf_runtime=alternative.vssf_adapter.vssf_runtime,
        stop_switch=stop,
        risk_guard_status_source=_risk_guard_source(),
        u19_state_store_path=tmp_path / "u19.sqlite3",
        notion_decision_refs=DECISIONS,
        scenario_source_roots=(ROOT.parent / "Q25_A8_R10",),
    )
    return chain, stop


@pytest.mark.skipif(not ORIGINAL_ROOT.is_dir(), reason="original KIS source inventory is not mounted")
def test_t11_freshness_expiry_trips_durable_x2_and_new_run_recovers_without_reset(tmp_path):
    run_id = "SYNTHETIC:T11:FRESHNESS-LATCH"
    chain, stop = _chain(run_id, tmp_path / "old-run")

    fresh = chain.supervisor.evaluate(TICK)
    assert fresh.stop_snapshot.status == "ARMED"
    assert fresh.u19_decision.order_submission_enabled is False

    stale_tick = SimpleNamespace(
        timestamp="2026-10-12T09:26:06+09:00",
        underlying_price=1034.62,
        candidate_id="S2-CANDIDATE-001",
    )
    stale = chain.supervisor.evaluate(stale_tick)

    assert stale.stop_snapshot.status == "TRIPPED"
    assert any("FRESHNESS_NOT_FRESH:STALE" in item for item in stale.attempts)
    assert "MARKET_DATA_FRESHNESS_NOT_FRESH:STALE" in stale.stop_snapshot.reasons
    assert stale.stop_snapshot.persistence_confirmed is True
    assert stale.stop_snapshot.latch_confirmed is True
    assert stale.stop_snapshot.reset_supported is False
    assert stale.stop_snapshot.cancel_orders_requested is False
    assert stale.stop_snapshot.flatten_positions_requested is False
    assert stale.stop_snapshot.runtime_stop_requested is False
    assert not hasattr(stop, "reset")

    reopened = ValidationOnlyRuntimeAutoStopSwitch(
        risk_guard=RiskGuard(),
        risk_engine=_RiskEngine(),
        state_store=SqliteRuntimeStopSwitchStateStore(
            tmp_path / "old-run" / "x2.sqlite3"
        ),
    )
    reopened_snapshot = reopened.snapshot()
    assert reopened_snapshot.status == "TRIPPED"
    assert reopened_snapshot.persistence_confirmed is True
    assert reopened_snapshot.latch_confirmed is True
    assert reopened_snapshot.reset_supported is False

    recovered_chain, recovered_stop = _chain(
        "SYNTHETIC:T11:FRESH-RECOVERY",
        tmp_path / "new-run",
    )
    recovered = recovered_chain.supervisor.evaluate(TICK)

    assert recovered.stop_snapshot.status == "ARMED"
    assert recovered.u19_decision.status.value == "FLAT_CONFIRMED"
    assert recovered.u19_decision.new_entry_enabled is False
    assert recovered.u19_decision.order_submission_enabled is False
    assert recovered.invariant_report.status == "VALIDATION_ONLY_RUNTIME_INVARIANTS_PASS"
    assert recovered_stop.snapshot().status == "ARMED"
    assert reopened.snapshot().status == "TRIPPED"




def _scoped_tick(timestamp, underlying_price=1034.62):
    return SimpleNamespace(
        timestamp=timestamp,
        underlying_price=underlying_price,
        candidate_id="S2-CANDIDATE-001",
    )


@pytest.mark.skipif(not ORIGINAL_ROOT.is_dir(), reason="original KIS source inventory is not mounted")
def test_t12_exact_five_second_boundary_is_fresh_and_duplicate_tick_is_idempotent(tmp_path):
    chain, stop = _chain("SYNTHETIC:T12:BOUNDARY", tmp_path)

    first = chain.supervisor.evaluate(_scoped_tick("2026-10-12T09:26:00+09:00"))
    duplicate = chain.supervisor.evaluate(_scoped_tick("2026-10-12T09:26:00+09:00"))
    boundary = chain.supervisor.evaluate(_scoped_tick("2026-10-12T09:26:05+09:00"))

    assert first.stop_snapshot.status == "ARMED"
    assert duplicate.stop_snapshot.status == "ARMED"
    assert duplicate.attempts[-1] == "PROVENANCE_PRESERVING_ALTERNATIVE:VALIDATED"
    assert boundary.stop_snapshot.status == "ARMED"
    assert boundary.attempts[-1] == "PROVENANCE_PRESERVING_ALTERNATIVE:VALIDATED"
    assert stop.snapshot().persistence_confirmed is True


@pytest.mark.skipif(not ORIGINAL_ROOT.is_dir(), reason="original KIS source inventory is not mounted")
def test_t12_underlying_anchor_mismatch_and_time_reversal_trip_x2(tmp_path):
    chain, stop = _chain("SYNTHETIC:T12:INVALID-TICK", tmp_path)

    mismatch = chain.supervisor.evaluate(
        _scoped_tick("2026-10-12T09:26:00+09:00", underlying_price=1034.70)
    )
    assert mismatch.stop_snapshot.status == "TRIPPED"
    assert any("T7_TICK_UNDERLYING_ANCHOR_MISMATCH" in item for item in mismatch.attempts)

    reverse_chain, reverse_stop = _chain(
        "SYNTHETIC:T12:TIME-REVERSAL",
        tmp_path / "reverse",
    )
    reversed_result = reverse_chain.supervisor.evaluate(
        _scoped_tick("2026-10-12T09:25:59+09:00")
    )
    assert reversed_result.stop_snapshot.status == "TRIPPED"
    assert any("T7_TICK_PRECEDES_SYNTHETIC_SCENARIO" in item for item in reversed_result.attempts)
    assert stop.snapshot().cancel_orders_requested is False
    assert reverse_stop.snapshot().runtime_stop_requested is False


@pytest.mark.skipif(not ORIGINAL_ROOT.is_dir(), reason="original KIS source inventory is not mounted")
def test_t12_repeated_stale_tick_keeps_x2_tripped_without_duplicate_side_effects(tmp_path):
    chain, stop = _chain("SYNTHETIC:T12:REPEATED-STALE", tmp_path)
    stale_tick = _scoped_tick("2026-10-12T09:26:06+09:00")

    first = chain.supervisor.evaluate(stale_tick)
    first_snapshot = stop.snapshot()
    second = chain.supervisor.evaluate(stale_tick)
    second_snapshot = stop.snapshot()

    assert first.stop_snapshot.status == "TRIPPED"
    assert second.stop_snapshot.status == "TRIPPED"
    assert "MARKET_DATA_FRESHNESS_NOT_FRESH:STALE" in second_snapshot.reasons
    assert second_snapshot.reasons == first_snapshot.reasons
    assert second_snapshot.persistence_confirmed is True
    assert second_snapshot.latch_confirmed is True
    assert second_snapshot.cancel_orders_requested is False
    assert second_snapshot.flatten_positions_requested is False
    assert second_snapshot.runtime_stop_requested is False


def test_x2_trip_cannot_rearm_after_database_and_marker_loss_when_anchor_survives(tmp_path):
    database_path = tmp_path / "x2.sqlite3"
    anchor_path = tmp_path / "separate-anchor-volume" / "independent-x2-anchor.json"
    store = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    stop = ValidationOnlyRuntimeAutoStopSwitch(
        risk_guard=RiskGuard(),
        risk_engine=_RiskEngine(),
        state_store=store,
    )

    tripped = stop.trip("SYNTHETIC:ANCHOR:STOP")
    assert tripped.status == "TRIPPED"
    assert anchor_path.is_file()

    database_path.unlink()
    database_path.with_name(database_path.name + ".initialized").unlink()

    with pytest.raises(RuntimeError, match="X2_PERSISTED_STOP_STATE_DATABASE_MISSING"):
        SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)



def test_x2_corrupt_independent_anchor_fails_closed(tmp_path):
    database_path = tmp_path / "x2.sqlite3"
    anchor_path = tmp_path / "separate-anchor-volume" / "independent-x2-anchor.json"
    store = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    stop = ValidationOnlyRuntimeAutoStopSwitch(
        risk_guard=RiskGuard(),
        risk_engine=_RiskEngine(),
        state_store=store,
    )
    assert stop.trip("SYNTHETIC:ANCHOR:CORRUPTION").status == "TRIPPED"

    anchor_path.write_text('{"version":"X2_EXTERNAL_ANCHOR_V1","has_ever_tripped":0,"sha256":"bad"}', encoding="utf-8")

    with pytest.raises(RuntimeError, match="X2_PERSISTED_STOP_ANCHOR_INVALID"):
        SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)



def test_x2_armed_store_load_does_not_trip_independent_anchor(tmp_path):
    database_path = tmp_path / "x2.sqlite3"
    anchor_path = tmp_path / "separate-anchor-volume" / "independent-x2-anchor.json"
    first = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    assert first.load() is None
    second = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    assert second.load() is None
    assert second._read_anchor() == 0



def test_x2_anchor_ahead_of_database_after_interrupted_trip_fails_closed(tmp_path):
    database_path = tmp_path / "x2.sqlite3"
    anchor_path = tmp_path / "separate-anchor-volume" / "independent-x2-anchor.json"
    store = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    assert store.load() is None
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            f"CREATE TRIGGER reject_x2_meta_update BEFORE UPDATE ON {store.META_TABLE} "
            "BEGIN SELECT RAISE(ABORT, 'SYNTHETIC_DB_COMMIT_FAILURE'); END"
        )

    with pytest.raises(sqlite3.IntegrityError, match="SYNTHETIC_DB_COMMIT_FAILURE"):
        store.trip("SYNTHETIC:INTERRUPTED:TRIP", datetime.now(UTC))

    assert store._read_anchor() == 1
    with pytest.raises(RuntimeError, match="X2_PERSISTED_STOP_ANCHOR_METADATA_MISMATCH"):
        SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)


def test_x2_database_latch_survives_anchor_storage_failure(tmp_path, monkeypatch):
    database_path = tmp_path / "x2.sqlite3"
    anchor_path = tmp_path / "separate-anchor-volume" / "independent-x2-anchor.json"
    store = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    assert store.load() is None

    def fail_anchor(_value):
        raise OSError("SYNTHETIC_ANCHOR_STORAGE_FAILURE")

    monkeypatch.setattr(store, "_write_anchor", fail_anchor)
    with pytest.raises(RuntimeError, match="X2_PERSISTED_STOP_ANCHOR_WRITE_FAILED"):
        store.trip("SYNTHETIC:DB:FALLBACK", datetime.now(UTC))

    recovered = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    persisted = recovered.load()
    assert persisted is not None
    assert persisted.reasons == ("SYNTHETIC:DB:FALLBACK",)
    assert recovered._read_anchor() == 1


def test_x2_concurrent_process_trips_preserve_all_reasons_and_monotonic_anchor(tmp_path):
    context = multiprocessing.get_context("spawn")
    database_path = tmp_path / "shared-x2.sqlite3"
    anchor_path = tmp_path / "separate-anchor-volume" / "shared-x2-anchor.json"
    initial = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path)
    assert initial.load() is None

    start = context.Event()
    results = context.Queue()
    processes = [
        context.Process(
            target=_trip_x2_store_from_process,
            args=(str(database_path), str(anchor_path), index, start, results),
        )
        for index in range(8)
    ]
    try:
        for process in processes:
            process.start()
        start.set()
        outcomes = [results.get(timeout=30) for _ in processes]
    finally:
        for process in processes:
            process.join(15)
            if process.is_alive():
                process.terminate()
                process.join(5)
        results.close()
        results.join_thread()

    assert all(process.exitcode == 0 for process in processes)
    assert all(outcome[0] == "ok" for outcome in outcomes), outcomes
    persisted = SqliteRuntimeStopSwitchStateStore(database_path, anchor_path=anchor_path).load()
    assert persisted is not None
    assert set(persisted.reasons) == {f"SYNTHETIC:PROCESS:{index}" for index in range(8)}
    assert initial._read_anchor() == 1
