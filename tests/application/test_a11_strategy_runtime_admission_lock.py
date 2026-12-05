from __future__ import annotations

import multiprocessing

import pytest

from application.composition.strategy_runtime_admission_lock import (
    StrategyRuntimeAdmissionLocked,
    acquire_strategy_runtime_admission_lock,
)


def _hold_global_lock(lock_path: str, strategy_id: str, ready, release) -> None:
    with acquire_strategy_runtime_admission_lock(
        lock_path,
        strategy_id=strategy_id,
        instance_id=f"{strategy_id}-PROCESS-OWNER",
    ):
        ready.set()
        release.wait(15)


def test_global_admission_lock_serializes_s6_and_s9_across_processes(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    lock_path = tmp_path / "shared" / ".strategy-runtime-global.lock"
    process = context.Process(
        target=_hold_global_lock,
        args=(str(lock_path), "S6", ready, release),
    )
    process.start()
    try:
        assert ready.wait(10), "S6 process did not acquire shared admission lock"
        with pytest.raises(StrategyRuntimeAdmissionLocked, match="GLOBAL_ADMISSION_LOCKED"):
            acquire_strategy_runtime_admission_lock(
                lock_path,
                strategy_id="S9",
                instance_id="S9-SECOND-PROCESS",
            )
    finally:
        release.set()
        process.join(10)
        if process.is_alive():
            process.terminate()
            process.join(5)
    assert process.exitcode == 0
    with acquire_strategy_runtime_admission_lock(
        lock_path,
        strategy_id="S9",
        instance_id="S9-AFTER-S6-RELEASE",
    ):
        assert lock_path.is_file()


def test_global_admission_lock_is_released_by_owner_process_crash(tmp_path):
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    release = context.Event()
    lock_path = tmp_path / ".strategy-runtime-global.lock"
    process = context.Process(
        target=_hold_global_lock,
        args=(str(lock_path), "S9", ready, release),
    )
    process.start()
    assert ready.wait(10), "S9 process did not acquire shared admission lock"
    process.terminate()
    process.join(10)
    assert process.exitcode is not None
    with acquire_strategy_runtime_admission_lock(
        lock_path,
        strategy_id="S6",
        instance_id="S6-AFTER-S9-CRASH",
    ) as lease:
        assert lease.strategy_id == "S6"
        assert lock_path.is_file()


def test_global_admission_lock_rejects_missing_owner_identity(tmp_path):
    lock_path = tmp_path / ".strategy-runtime-global.lock"
    with pytest.raises(ValueError, match="STRATEGY_RUNTIME_ADMISSION_ID_REQUIRED"):
        acquire_strategy_runtime_admission_lock(
            lock_path,
            strategy_id="",
            instance_id="S6-EMPTY-STRATEGY",
        )


def _race_global_lock(lock_path: str, contender_id: int, start, results, release) -> None:
    start.wait(10)
    try:
        with acquire_strategy_runtime_admission_lock(
            lock_path,
            strategy_id="S6" if contender_id % 2 == 0 else "S9",
            instance_id=f"CONTENDER-{contender_id}",
        ):
            results.put(("acquired", contender_id))
            release.wait(15)
    except StrategyRuntimeAdmissionLocked:
        results.put(("locked", contender_id))
    except Exception as exc:  # pragma: no cover - diagnostic surfaced to parent
        results.put(("error", contender_id, repr(exc)))


def test_global_admission_lock_allows_exactly_one_of_eight_racing_processes(tmp_path):
    context = multiprocessing.get_context("spawn")
    lock_path = tmp_path / "contention" / ".strategy-runtime-global.lock"
    lock_path.parent.mkdir(parents=True)
    lock_path.write_bytes(b"\0")

    for round_index in range(3):
        start = context.Event()
        release = context.Event()
        results = context.Queue()
        processes = [
            context.Process(
                target=_race_global_lock,
                args=(str(lock_path), round_index * 8 + contender, start, results, release),
            )
            for contender in range(8)
        ]
        try:
            for process in processes:
                process.start()
            start.set()
            outcomes = [results.get(timeout=15) for _ in processes]
            assert sum(outcome[0] == "acquired" for outcome in outcomes) == 1
            assert sum(outcome[0] == "locked" for outcome in outcomes) == 7
            assert not [outcome for outcome in outcomes if outcome[0] == "error"]
        finally:
            release.set()
            for process in processes:
                process.join(10)
                if process.is_alive():
                    process.terminate()
                    process.join(5)
            results.close()
            results.join_thread()
        assert all(process.exitcode == 0 for process in processes)

    with acquire_strategy_runtime_admission_lock(
        lock_path,
        strategy_id="S6",
        instance_id="AFTER-CONTENTION-ROUNDS",
    ):
        assert lock_path.is_file()