from __future__ import annotations

import pytest
from contextlib import closing

from application.composition.s9_validation_only_durable_state_store import (
    S9ValidationOnlyDurableStateStore,
)


def test_reservation_and_retry_state_survive_reconstruction_and_require_reconciliation(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    first.reserve("G1", "12.5")
    first.schedule_retry("G1", "PUT", "2026-12-03T15:05:00+09:00", 2)

    restored = S9ValidationOnlyDurableStateStore(path)
    assert restored.active_reservations() == {"G1": "12.5"}
    assert restored.pending_retries() == {
        ("G1", "PUT"): {"retry_at": "2026-12-03T15:05:00+09:00", "attempt": 2}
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
    two.reserve("G2", "20")
    restored = S9ValidationOnlyDurableStateStore(path)
    assert restored.active_reservations() == {"G1": "10", "G2": "20"}


def test_concurrent_group_limit_is_checked_inside_serialized_write(tmp_path):
    path = tmp_path / "s9-state.sqlite3"
    first = S9ValidationOnlyDurableStateStore(path)
    second = S9ValidationOnlyDurableStateStore(path)
    first.reserve("G1", "10", max_concurrent_groups=1)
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

    restored = S9ValidationOnlyDurableStateStore(path)
    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.validation_only_s9_state_store = restored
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
