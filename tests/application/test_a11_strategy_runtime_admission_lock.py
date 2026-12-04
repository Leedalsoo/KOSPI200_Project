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
