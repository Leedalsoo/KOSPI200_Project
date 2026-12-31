from __future__ import annotations

import multiprocessing
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from application.composition.s9_validation_only_durable_state_store import (
    S9ValidationOnlyDurableStateStore,
)


def test_reservation_and_retry_state_survive_reconstruction_and_require_reconciliation(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    first.reserve("G1", "12.5")
    first.schedule_retry("G1", "PUT", "2026-12-03T15:05:00+09:00", 2)
    first.release_writer_lease()

    restored = S9ValidationOnlyDurableStateStore(path)
    assert restored.active_reservations() == {"G1": "12.5"}
    assert restored.pending_retries() == {
        ("G1", "PUT"): {"retry_at": "2026-12-03T15:05:00+09:00", "attempt": 2, "run_id": None}
    }
    assert restored.recovery_required is True
    with pytest.raises(RuntimeError, match="RECONCILIATION_REQUIRED"):
        restored.reserve("G2", "1")

    restored.reconcile("G1", evidence_ref="human-reconciliation-001")
    assert restored.recovery_required is False
    assert restored.active_reservations() == {}
    assert restored.pending_retries() == {}


def test_hash_chain_tampering_fails_closed(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    store = S9ValidationOnlyDurableStateStore(path)
    store.reserve("G1", "10")

    import sqlite3
    with closing(sqlite3.connect(path)) as db:
        db.execute("UPDATE events SET payload='{}' WHERE seq=1")
        db.commit()

    with pytest.raises(RuntimeError, match="HASH_CHAIN_INVALID"):
        S9ValidationOnlyDurableStateStore(path)


def test_independent_store_instances_share_serialized_journal(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    one = S9ValidationOnlyDurableStateStore(path)
    two = S9ValidationOnlyDurableStateStore(path)
    one.reserve("G1", "10")
    one.release_writer_lease()
    two.reserve("G2", "20")
    restored = S9ValidationOnlyDurableStateStore(path)
    assert restored.active_reservations() == {"G1": "10", "G2": "20"}


def test_concurrent_group_limit_is_checked_inside_serialized_write(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    second = S9ValidationOnlyDurableStateStore(path)
    first.reserve("G1", "10", max_concurrent_groups=1)
    first.release_writer_lease()
    with pytest.raises(ValueError, match="CONCURRENT_GROUP_LIMIT_EXCEEDED"):
        second.reserve("G2", "20", max_concurrent_groups=1)
    assert second.active_reservations() == {"G1": "10"}


def test_bridge_does_not_auto_retry_restored_schedule_before_human_reconciliation(tmp_path):
    from datetime import datetime, timezone

    from application.composition.virtual_multi_leg_execution import (
        VirtualMultiLegExecutionBridge,
    )

    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    first.reserve("G1", "12.5")
    first.schedule_retry("G1", "CALL", "2026-12-03T15:05:00+09:00", 1)
    first.release_writer_lease()

    restored = S9ValidationOnlyDurableStateStore(path)
    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.validation_only_s9_state_store = restored
    from environments.virtual.position.virtual_position_lot_store import (
        VirtualPositionLotStore,
    )
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge._s9_recovery_required = True
    assert bridge.process_s9_entry_retries(datetime.now(timezone.utc)) == ()

    bridge.reconcile_s9_recovery("G1", evidence_ref="manual-virtual-reconciliation")
    assert bridge._s9_recovery_required is False
    assert restored.pending_retries() == {}
    assert restored.active_reservations() == {}


def test_store_releases_sqlite_file_handles_after_operations(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    store = S9ValidationOnlyDurableStateStore(path)
    store.reserve("G1", "10")
    store.schedule_retry("G1", "PUT", "2026-12-03T15:05:00+09:00", 1)
    assert store.active_reservations() == {"G1": "10"}
    path.unlink()
    assert not path.exists()


def _child_reserve(path: str, group_id: str, output_queue) -> None:
    store = S9ValidationOnlyDurableStateStore(path)
    try:
        store.reserve(group_id, "10")
        output_queue.put("ACCEPTED")
    except Exception as exc:  # return the exact fail-closed boundary to the parent
        output_queue.put(str(exc))


def test_separate_process_writer_lease_fencing_rejects_stale_writer(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    parent_store = S9ValidationOnlyDurableStateStore(path)
    parent_store.reserve("G0", "1")
    parent_store.release("G0")

    context = multiprocessing.get_context("spawn")
    output = context.Queue()
    child = context.Process(target=_child_reserve, args=(str(path), "G1", output))
    child.start()
    child.join(15)
    assert child.exitcode == 0
    assert output.get(timeout=2) == "S9_DURABLE_WRITER_LEASE_HELD"

    parent_store.release_writer_lease()
    output = context.Queue()
    child = context.Process(target=_child_reserve, args=(str(path), "G2", output))
    child.start()
    child.join(15)
    assert child.exitcode == 0
    assert output.get(timeout=2) == "ACCEPTED"

    with pytest.raises(RuntimeError, match="WRITER_LEASE_STALE"):
        parent_store.reserve("G3", "1")


def test_projection_events_round_trip_by_run_id(tmp_path):
    store = S9ValidationOnlyDurableStateStore(tmp_path / "s9-state.sqlite3")
    execution = {
        "run_id": "RUN-1", "group_id": "G1", "client_order_id": "C1",
        "report": {"execution_id": "E1"},
    }
    store.record_execution_projection(execution)
    store.record_group_projection("RUN-1", "G1", {"legs": []}, {"net_pnl": 1.25})
    store.record_group_projection("RUN-2", "G2", {"legs": []}, {"net_pnl": 2.5})
    assert store.execution_projections("RUN-1") == (execution,)
    assert store.group_projections("RUN-1") == {
        "G1": {"run_id": "RUN-1", "group_id": "G1", "group": {"legs": []}, "snapshot": {"net_pnl": 1.25}}
    }


def test_retry_reconciliation_keeps_open_group_reservation(tmp_path):
    store = S9ValidationOnlyDurableStateStore(tmp_path / "s9-state.sqlite3")
    store.reserve("G1", "10", run_id="RUN-1")
    store.schedule_retry("G1", "CALL", "2026-12-03T15:05:00+09:00", 1, run_id="RUN-1")
    store.reconcile_retries("G1", evidence_ref="human-confirmed-open-put")
    assert store.pending_retries() == {}
    assert store.active_reservations() == {"G1": "10"}
    assert store.recovery_required is True
    assert store.active_reservation_run_ids() == {"RUN-1"}

@pytest.mark.parametrize("projection_kind", ["execution", "group"])
def test_concurrent_duplicate_projection_is_journaled_once(tmp_path, projection_kind):
    store = S9ValidationOnlyDurableStateStore(tmp_path / "s9-state.sqlite3")
    barrier = threading.Barrier(2)
    original_append = store._append

    def gated_append(*args, **kwargs):
        barrier.wait(timeout=5)
        return original_append(*args, **kwargs)

    store._append = gated_append
    if projection_kind == "execution":
        write_projection = lambda: store.record_execution_projection({
            "run_id": "RUN-RACE", "group_id": "G1", "client_order_id": "C1",
            "report": {"execution_id": "E1"},
        })
        event_type = "EXECUTION_PROJECTION_APPLIED"
    else:
        write_projection = lambda: store.record_group_projection(
            "RUN-RACE", "G1", {"legs": []}, {"net_pnl": 1.25}
        )
        event_type = "GROUP_PROJECTION_SNAPSHOT"

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(write_projection) for _ in range(2)]
        for future in futures:
            future.result(timeout=10)

    with closing(store._connect()) as db:
        count = db.execute(
            "SELECT COUNT(*) FROM events WHERE event_type=?", (event_type,)
        ).fetchone()[0]
    assert count == 1


def test_recovery_required_clears_after_last_terminal_reservation_release(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    first.reserve("G1", "12.5")
    first.reserve("G2", "10.0")
    first.release_writer_lease()

    restored = S9ValidationOnlyDurableStateStore(path)
    assert restored.recovery_required is True
    restored.release("G1")
    assert restored.recovery_required is True
    assert restored.active_reservations() == {"G2": "10.0"}
    restored.release("G2")
    assert restored.recovery_required is False
    assert restored.active_reservations() == {}
    restored.release_writer_lease()

    reopened = S9ValidationOnlyDurableStateStore(path)
    assert reopened.recovery_required is False
    assert reopened.active_reservations() == {}


def test_recovery_required_clears_after_last_retry_completes(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    first.schedule_retry("G1", "PUT", "2026-12-03T15:05:00+09:00", 1)
    first.release_writer_lease()

    restored = S9ValidationOnlyDurableStateStore(path)
    assert restored.recovery_required is True
    restored.complete_retry("G1", "PUT")
    assert restored.recovery_required is False
    assert restored.pending_retries() == {}
    restored.release_writer_lease()

    reopened = S9ValidationOnlyDurableStateStore(path)
    assert reopened.recovery_required is False
