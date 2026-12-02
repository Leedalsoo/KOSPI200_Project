import json
import os
import multiprocessing
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from environments.high_speed.track6_validation_state_store import (
    Track6ValidationStateStore,
    Track6ValidationStateStoreError,
)


def test_track6_validation_state_store_appends_and_restores_latest_snapshot(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-1")
    first = {"run_id": "S6-RUN-1", "status": "ORDER_WORKING", "open_quantity": {"put": 0, "call": 0}}
    second = {"run_id": "S6-RUN-1", "status": "SINGLE_LEG_FILLED", "open_quantity": {"put": 1, "call": 0}}

    first_hash = store.append(first)
    second_hash = store.append(second)

    latest = store.load_latest()
    assert latest["sequence"] == 2
    assert latest["record_sha256"] == second_hash
    assert latest["snapshot"] == second
    assert first_hash != second_hash
    assert len(store.path.read_text(encoding="utf-8").splitlines()) == 2


def test_track6_validation_state_store_rejects_run_id_mismatch(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-1")
    with pytest.raises(Track6ValidationStateStoreError, match="RUN_ID_MISMATCH"):
        store.append({"run_id": "S6-RUN-2"})


def test_track6_validation_state_store_rejects_tampered_record(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-1")
    store.append({"run_id": "S6-RUN-1", "status": "ORDER_WORKING"})
    lines = store.path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["snapshot"]["status"] = "PAIR_ACTIVE"
    store.path.write_text(json.dumps(record) + "\n", encoding="utf-8")
    with pytest.raises(Track6ValidationStateStoreError, match="HASH_MISMATCH"):
        store.load_latest()


def test_track6_validation_state_store_rejects_torn_tail(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-1")
    store.append({"run_id": "S6-RUN-1", "status": "ORDER_WORKING"})
    with store.path.open("a", encoding="utf-8") as stream:
        stream.write('{"partial":')
    with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
        store.load_latest()


def test_track6_validation_state_store_rejects_path_traversal(tmp_path):
    with pytest.raises(ValueError, match="RUN_ID_INVALID"):
        Track6ValidationStateStore(tmp_path, run_id="../outside")


def test_track6_validation_state_store_rejects_broken_previous_hash_chain(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-CHAIN")
    store.append({"run_id": "S6-RUN-CHAIN", "status": "FIRST"})
    store.append({"run_id": "S6-RUN-CHAIN", "status": "SECOND"})
    lines = store.path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[1])
    record["previous_record_sha256"] = "0" * 64
    lines[1] = json.dumps(record)
    store.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(Track6ValidationStateStoreError, match="CHAIN_INVALID"):
        Track6ValidationStateStore(tmp_path, run_id="S6-RUN-CHAIN").load_latest()


def test_track6_validation_state_store_rejects_sequence_gap(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-SEQ")
    store.append({"run_id": "S6-RUN-SEQ", "status": "FIRST"})
    lines = store.path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["sequence"] = 2
    body = {key: value for key, value in record.items() if key != "record_sha256"}
    record["record_sha256"] = __import__("hashlib").sha256(Track6ValidationStateStore._canonical(body)).hexdigest()
    store.path.write_text(json.dumps(record) + "\n", encoding="utf-8")
    with pytest.raises(Track6ValidationStateStoreError, match="SEQUENCE_INVALID"):
        Track6ValidationStateStore(tmp_path, run_id="S6-RUN-SEQ").load_latest()


def test_track6_validation_state_store_revalidates_cached_stream_before_append(tmp_path):
    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-CACHED")
    store.append({"run_id": "S6-RUN-CACHED", "status": "ORIGINAL"})
    lines = store.path.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["snapshot"]["status"] = "TAMPERED"
    store.path.write_text(json.dumps(record) + "\n", encoding="utf-8")
    with pytest.raises(Track6ValidationStateStoreError, match="HASH_MISMATCH"):
        store.append({"run_id": "S6-RUN-CACHED", "status": "SHOULD_NOT_APPEND"})
    assert len(store.path.read_text(encoding="utf-8").splitlines()) == 1


def test_track6_validation_state_store_recovers_after_fsync_failure(tmp_path, monkeypatch):
    import environments.high_speed.track6_validation_state_store as state_store_module

    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-FSYNC")
    snapshot = {"run_id": "S6-RUN-FSYNC", "status": "DURABILITY_UNCERTAIN"}

    def fail_fsync(_fd):
        raise OSError("simulated fsync failure")

    monkeypatch.setattr(state_store_module.os, "fsync", fail_fsync)
    with pytest.raises(OSError, match="simulated fsync failure"):
        store.append(snapshot)

    # The write may already be visible even though durability confirmation failed.
    # A fresh instance must validate the persisted chain before appending again.
    monkeypatch.undo()
    restored = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-FSYNC")
    latest = restored.load_latest()
    assert latest["sequence"] == 1
    assert latest["snapshot"] == snapshot
    restored.append({"run_id": "S6-RUN-FSYNC", "status": "AFTER_RESTART"})
    assert restored.load_latest()["sequence"] == 2


def test_track6_validation_state_store_rejects_short_write_and_keeps_torn_tail_fail_closed(tmp_path, monkeypatch):
    import environments.high_speed.track6_validation_state_store as state_store_module

    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-SHORT")
    real_fdopen = state_store_module.os.fdopen

    class ShortWriteStream:
        def __init__(self, raw):
            self.raw = raw

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            self.raw.close()

        def write(self, payload):
            return self.raw.write(payload[: max(1, len(payload) // 2)])

        def flush(self):
            self.raw.flush()

        def fileno(self):
            return self.raw.fileno()

    monkeypatch.setattr(
        state_store_module.os,
        "fdopen",
        lambda fd, mode, closefd=True: ShortWriteStream(real_fdopen(fd, mode, closefd=closefd)),
    )
    with pytest.raises(Track6ValidationStateStoreError, match="WRITE_INCOMPLETE"):
        store.append({"run_id": "S6-RUN-SHORT", "status": "PARTIAL"})

    monkeypatch.undo()
    restarted = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-SHORT")
    with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
        restarted.load_latest()
    with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
        restarted.append({"run_id": "S6-RUN-SHORT", "status": "MUST_NOT_APPEND"})


def _hold_track6_writer_lock(root, run_id, ready, release):
    store = Track6ValidationStateStore(root, run_id=run_id)
    handle = store._acquire_writer_lock()
    ready.set()
    release.wait(10)
    handle.close()


def test_track6_validation_state_store_rejects_second_process_writer_and_recovers(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    process = context.Process(
        target=_hold_track6_writer_lock,
        args=(str(tmp_path), "S6-RUN-MULTIPROCESS", ready, release),
    )
    process.start()
    try:
        assert ready.wait(10), "second process did not acquire the writer lock"
        store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-MULTIPROCESS")
        with pytest.raises(Track6ValidationStateStoreError, match="WRITER_LOCKED"):
            store.append({"run_id": "S6-RUN-MULTIPROCESS", "status": "MUST_NOT_APPEND"})
        assert not store.path.exists()
    finally:
        release.set()
        process.join(10)
        if process.is_alive():
            process.terminate()
            process.join(5)
    assert process.exitcode == 0

    store.append({"run_id": "S6-RUN-MULTIPROCESS", "status": "AFTER_LOCK_RELEASE"})
    latest = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-MULTIPROCESS").load_latest()
    assert latest["sequence"] == 1
    assert latest["snapshot"]["status"] == "AFTER_LOCK_RELEASE"


def test_track6_validation_state_store_recovers_lock_after_writer_process_crash(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    process = context.Process(
        target=_hold_track6_writer_lock,
        args=(str(tmp_path), "S6-RUN-CRASH-LOCK", ready, release),
    )
    process.start()
    assert ready.wait(10), "writer process did not acquire the lock"
    process.terminate()
    process.join(10)
    assert not process.is_alive()
    assert process.exitcode is not None and process.exitcode != 0

    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-CRASH-LOCK")
    store.append({"run_id": "S6-RUN-CRASH-LOCK", "status": "AFTER_CRASH"})
    latest = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-CRASH-LOCK").load_latest()
    assert latest["sequence"] == 1
    assert latest["snapshot"]["status"] == "AFTER_CRASH"


def test_track6_reader_fails_closed_while_writer_has_persisted_partial_record(tmp_path, monkeypatch):
    import environments.high_speed.track6_validation_state_store as state_store_module

    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-READER-RACE")
    real_fdopen = state_store_module.os.fdopen
    partial_written = threading.Event()
    continue_write = threading.Event()

    class PausedPartialWriteStream:
        def __init__(self, raw):
            self.raw = raw

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            self.raw.close()

        def write(self, payload):
            count = max(1, len(payload) // 2)
            written = self.raw.write(payload[:count])
            self.raw.flush()
            partial_written.set()
            assert continue_write.wait(10), "test did not release paused writer"
            return written

        def flush(self):
            self.raw.flush()

        def fileno(self):
            return self.raw.fileno()

    monkeypatch.setattr(
        state_store_module.os,
        "fdopen",
        lambda fd, mode, closefd=True: PausedPartialWriteStream(real_fdopen(fd, mode, closefd=closefd)),
    )
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(store.append, {"run_id": "S6-RUN-READER-RACE", "status": "PARTIAL"})
        assert partial_written.wait(10), "writer did not expose partial record"
        reader = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-READER-RACE")
        with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
            reader.load_latest()
        continue_write.set()
        with pytest.raises(Track6ValidationStateStoreError, match="WRITE_INCOMPLETE"):
            future.result(timeout=10)
    monkeypatch.undo()
    with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
        Track6ValidationStateStore(tmp_path, run_id="S6-RUN-READER-RACE").load_latest()


def _write_partial_state_and_hold_lock(root, run_id, ready, release):
    store = Track6ValidationStateStore(root, run_id=run_id)
    handle = store._acquire_writer_lock()
    try:
        fd = os.open(store.path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "ab") as stream:
            stream.write(b'{"schema_version":1,"run_id":"' + run_id.encode() + b'"')
            stream.flush()
        ready.set()
        release.wait(10)
    finally:
        handle.close()


def test_track6_process_crash_during_append_releases_lock_but_preserves_torn_tail(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    run_id = "S6-RUN-CRASH-DURING-APPEND"
    process = context.Process(
        target=_write_partial_state_and_hold_lock,
        args=(str(tmp_path), run_id, ready, release),
    )
    process.start()
    assert ready.wait(10), "writer did not persist partial tail"
    process.terminate()
    process.join(10)
    assert not process.is_alive()
    assert process.exitcode is not None and process.exitcode != 0

    recovered = Track6ValidationStateStore(tmp_path, run_id=run_id)
    with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
        recovered.append({"run_id": run_id, "status": "MUST_NOT_APPEND"})
    with pytest.raises(Track6ValidationStateStoreError, match="TORN_RECORD"):
        Track6ValidationStateStore(tmp_path, run_id=run_id).load_latest()
    assert recovered.path.read_bytes().endswith(b'"' )


def test_track6_different_run_ids_have_independent_writer_locks(tmp_path):
    first = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-LOCK-A")
    second = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-LOCK-B")
    handle = first._acquire_writer_lock()
    try:
        second.append({"run_id": "S6-RUN-LOCK-B", "status": "INDEPENDENT"})
        latest = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-LOCK-B").load_latest()
        assert latest["sequence"] == 1
        assert latest["snapshot"]["status"] == "INDEPENDENT"
    finally:
        handle.close()



def _append_duplicate_receipt_in_child(root, run_id, snapshot, receipts, output):
    store = Track6ValidationStateStore(root, run_id=run_id)
    output.put(store.append_if_receipts_unseen(snapshot, receipts))


def test_track6_validation_state_store_atomically_deduplicates_callback_receipts(tmp_path):
    import pytest

    store = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-RECEIPT-ATOMIC")
    first = {
        "run_id": "S6-RUN-RECEIPT-ATOMIC",
        "status": "LEG_CLOSED",
        "applied_close_execution_receipts": {"event-key": "contract-fingerprint-a"},
    }
    assert store.append_if_receipts_unseen(
        first, {"event-key": "contract-fingerprint-a"},
    ) is not None

    stale_writer = Track6ValidationStateStore(tmp_path, run_id="S6-RUN-RECEIPT-ATOMIC")
    duplicate = {
        "run_id": "S6-RUN-RECEIPT-ATOMIC",
        "status": "STALE_DUPLICATE_MUTATION",
        "applied_close_execution_receipts": {"event-key": "contract-fingerprint-a"},
    }
    assert stale_writer.append_if_receipts_unseen(
        duplicate, {"event-key": "contract-fingerprint-a"},
    ) is None
    latest = store.load_latest()
    assert latest["sequence"] == 1
    assert latest["snapshot"]["status"] == "LEG_CLOSED"

    with pytest.raises(Track6ValidationStateStoreError, match="RECEIPT_IDENTITY_CONFLICT"):
        stale_writer.append_if_receipts_unseen(
            duplicate, {"event-key": "contract-fingerprint-b"},
        )



def test_track6_validation_state_store_rejects_stale_distinct_callback_snapshot(tmp_path):
    import pytest

    run_id = "S6-RUN-DISTINCT-STALE-CALLBACK"
    initial = {
        "run_id": run_id,
        "closed_legs": [],
        "applied_close_execution_receipts": {},
    }
    seed = Track6ValidationStateStore(tmp_path, run_id=run_id)
    seed.append(initial)

    put_writer = Track6ValidationStateStore(tmp_path, run_id=run_id)
    call_writer = Track6ValidationStateStore(tmp_path, run_id=run_id)
    put_writer.load_latest()
    call_writer.load_latest()

    put_snapshot = {
        **initial,
        "closed_legs": ["put"],
        "applied_close_execution_receipts": {"put-event": "put-fingerprint"},
    }
    call_snapshot = {
        **initial,
        "closed_legs": ["call"],
        "applied_close_execution_receipts": {"call-event": "call-fingerprint"},
    }
    put_writer.append_if_receipts_unseen(
        put_snapshot, {"put-event": "put-fingerprint"}, expected_sequence=1,
    )
    with pytest.raises(Track6ValidationStateStoreError, match="STALE_SNAPSHOT"):
        call_writer.append_if_receipts_unseen(
            call_snapshot, {"call-event": "call-fingerprint"}, expected_sequence=1,
        )

    latest = seed.load_latest()
    assert latest["sequence"] == 2
    assert latest["snapshot"]["closed_legs"] == ["put"]
    assert latest["snapshot"]["applied_close_execution_receipts"] == {
        "put-event": "put-fingerprint",
    }


def test_track6_validation_state_store_deduplicates_receipt_from_second_process(tmp_path):
    context = multiprocessing.get_context("spawn")
    run_id = "S6-RUN-RECEIPT-CROSS-PROCESS"
    store = Track6ValidationStateStore(tmp_path, run_id=run_id)
    snapshot = {
        "run_id": run_id,
        "status": "LEG_CLOSED",
        "applied_close_execution_receipts": {"cross-process-event": "same-fingerprint"},
    }
    store.append_if_receipts_unseen(snapshot, {"cross-process-event": "same-fingerprint"})

    output = context.Queue()
    process = context.Process(
        target=_append_duplicate_receipt_in_child,
        args=(str(tmp_path), run_id, snapshot, {"cross-process-event": "same-fingerprint"}, output),
    )
    process.start()
    process.join(10)
    assert not process.is_alive()
    assert process.exitcode == 0
    assert output.get(timeout=2) is None
    assert Track6ValidationStateStore(tmp_path, run_id=run_id).load_latest()["sequence"] == 1


def _hold_track6_runtime_admission_lock(root, ready, release):
    store = Track6ValidationStateStore(root, run_id="S6-ADMISSION-OWNER")
    handle = store.acquire_runtime_admission_lock()
    ready.set()
    release.wait(10)
    handle.close()


def test_track6_runtime_admission_lock_serializes_distinct_run_ids_across_processes(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    process = context.Process(
        target=_hold_track6_runtime_admission_lock,
        args=(str(tmp_path), ready, release),
    )
    process.start()
    try:
        assert ready.wait(10), "first runtime did not acquire the global admission lock"
        second = Track6ValidationStateStore(tmp_path, run_id="S6-ADMISSION-SECOND")
        with pytest.raises(Track6ValidationStateStoreError, match="RUNTIME_ADMISSION_LOCKED"):
            second.acquire_runtime_admission_lock()
    finally:
        release.set()
        process.join(10)
        if process.is_alive():
            process.terminate()
            process.join(5)
    assert process.exitcode == 0
    handle = Track6ValidationStateStore(
        tmp_path, run_id="S6-ADMISSION-SECOND"
    ).acquire_runtime_admission_lock()
    handle.close()


def test_track6_runtime_admission_blocks_prior_unresolved_run_until_flat(tmp_path):
    prior = Track6ValidationStateStore(tmp_path, run_id="S6-PRIOR-ACTIVE")
    prior.append({
        "run_id": "S6-PRIOR-ACTIVE",
        "status": "ORDER_WORKING",
        "open_quantity": {"put": 1, "call": 0},
        "working_client_order_id": "S6-PRIOR-ORDER",
    })
    next_run = Track6ValidationStateStore(tmp_path, run_id="S6-NEXT-RUN")
    with pytest.raises(Track6ValidationStateStoreError, match="ACTIVE_RUNS_REQUIRE_RECONCILIATION"):
        next_run.acquire_runtime_admission_lock()

    prior.append({
        "run_id": "S6-PRIOR-ACTIVE",
        "status": "FLAT_CONFIRMED",
        "open_quantity": {"put": 0, "call": 0},
        "working_client_order_id": None,
    })
    handle = next_run.acquire_runtime_admission_lock()
    handle.close()


def test_track6_runtime_admission_lock_is_released_after_owner_process_crash(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    process = context.Process(
        target=_hold_track6_runtime_admission_lock,
        args=(str(tmp_path), ready, release),
    )
    process.start()
    assert ready.wait(10), "runtime process did not acquire the global admission lock"
    process.terminate()
    process.join(10)
    assert not process.is_alive()
    assert process.exitcode is not None and process.exitcode != 0

    handle = Track6ValidationStateStore(
        tmp_path, run_id="S6-ADMISSION-AFTER-CRASH"
    ).acquire_runtime_admission_lock()
    handle.close()
