from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from application.composition.validation_only_portfolio_runtime_checkpoint import (
    PortfolioRuntimeCheckpointIdentity,
    SqliteValidationOnlyPortfolioRuntimeCheckpointStore,
    backup_directory_store,
    backup_sqlite_store,
    restore_directory_store,
    restore_sqlite_store,
    ValidationOnlyPortfolioRuntimeCheckpointCoordinator,
)


def _identity() -> PortfolioRuntimeCheckpointIdentity:
    return PortfolioRuntimeCheckpointIdentity(
        run_id="A23-STAGE13-TEST-RUN", runtime_id="RUNTIME-ONE", account_id="ACCOUNT-ONE",
        option_master_sha256="a" * 64, source_manifest_sha256="b" * 64,
        scenario_id="SYNTHETIC-SCENARIO", risk_policy_id="A23_SYNTHETIC_PORTFOLIO_MARGIN_50_V1",
        margin_cap="0.50", seed="20261026",
    )


def _state(identity: PortfolioRuntimeCheckpointIdentity, next_batch: int) -> dict:
    strategy_ids = {
        "TRACK1_TAIL_DEFENSE", "track2_asymmetric_trap", "Strategy_3_StatArb",
        "track4_gamma_scalping", "track5_gap_divergence", "track6_daily_tail_insurance",
        "track7_volatility_skew_weekly_insurance", "track8_macro_regime_monthly_strangle",
        "track9_event_overnight_insurance",
    }
    return {
        "account_state": {"balances": {"cash": "250000000"}, "positions": {}, "ledger_transactions": [], "fees": []},
        "vssf_state": {"execution_reports": [], "execution_sequence": 0, "order_books": {}, "pending_orders": {}, "market_time": None},
        "bridge_state": {"groups": {}, "group_plans": {}, "position_groups": {}, "position_lots": {}, "fee_ledger": {},
                         "pending_legs": {}, "execution_legs": {}, "provenance": {},
                         "applied_execution_fingerprints": {}, "retry_state": {}},
        "strategy_states": {key: {} for key in strategy_ids},
        "adapter_states": {}, "market_state": {},
        "runtime_context": {"identity": identity.as_dict()},
        "replay_cursor": {"next_batch_index": next_batch, "last_timestamp": "2026-10-26T09:00:00+09:00"},
        "execution_watermarks": {}, "durable_store_manifest": {},
    }


def test_checkpoint_store_round_trips_full_nine_strategy_state_and_chain(tmp_path: Path) -> None:
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "runtime.sqlite3")
    identity = _identity()
    first = store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=_state(identity, 250))
    second = store.save(identity=identity, batch_index=500, timestamp="2026-10-26T11:00:00+09:00", state=_state(identity, 500))

    restored = store.load_latest(identity)

    assert restored == second
    assert restored.previous_checkpoint_id == first.checkpoint_id
    assert restored.previous_sha256 == first.payload_sha256
    assert store.checkpoint_count(identity.run_id) == 2
    assert store.integrity_check() == "ok"


def test_checkpoint_store_rejects_missing_strategy_state(tmp_path: Path) -> None:
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "runtime.sqlite3")
    identity = _identity()
    state = _state(identity, 250)
    state["strategy_states"].pop("track9_event_overnight_insurance")

    with pytest.raises(ValueError, match="NINE_STRATEGY_STATES_REQUIRED"):
        store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=state)


def test_checkpoint_store_rejects_nonadvancing_batch_and_identity_change(tmp_path: Path) -> None:
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "runtime.sqlite3")
    identity = _identity()
    store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=_state(identity, 250))

    with pytest.raises(ValueError, match="BATCH_NOT_ADVANCING"):
        store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:01:00+09:00", state=_state(identity, 250))
    changed = PortfolioRuntimeCheckpointIdentity(**{**identity.as_dict(), "option_master_sha256": "c" * 64})
    with pytest.raises(ValueError, match="IDENTITY_OR_ENVELOPE_MISMATCH"):
        store.load_latest(changed)


def test_checkpoint_store_detects_payload_tampering(tmp_path: Path) -> None:
    path = tmp_path / "runtime.sqlite3"
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(path)
    identity = _identity()
    store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=_state(identity, 250))
    with sqlite3.connect(path) as connection:
        connection.execute("UPDATE portfolio_runtime_checkpoint SET payload_json=REPLACE(payload_json, '250000000', '249000000')")

    with pytest.raises(ValueError, match="INTEGRITY_FAILURE"):
        store.load_latest(identity)


def _portfolio_runtime(run_id: str):
    from types import SimpleNamespace
    from decimal import Decimal

    account = SimpleNamespace(
        balance=Decimal("250000000"), realized_pnl=Decimal("0"), unrealized_pnl=Decimal("0"),
        positions={"SYNTHETIC:OPT": 1}, free_margin=Decimal("230000000"), used_margin=Decimal("20000000"),
        pnl_engine=SimpleNamespace(realized_pnl=Decimal("0"), unrealized_pnl=Decimal("0")),
        margin_engine=SimpleNamespace(initial_capital=Decimal("250000000")),
        ledger_engine=SimpleNamespace(transactions=[{"exec_id": "EXEC-1", "fee": "100"}]),
    )
    runtime = SimpleNamespace(
        validation_run_id=run_id, validation_candidate_id="CANDIDATE-ONE", account=account,
        execution_engine=SimpleNamespace(reports=[], _seq=1),
        order_book=SimpleNamespace(books={"OPT": {"bid": "1", "ask": "2"}}, orders={}),
        _submitted_at={"ORDER-1": "2026-10-26T09:01:00+09:00"},
        _lifecycle_results={"ORDER-1": "FILLED"}, _market_time="2026-10-26T09:01:00+09:00",
        metrics={"executions": 1}, _tick=None,
    )
    bridge = SimpleNamespace(
        run_id=run_id, groups={"G1": []}, position_groups=SimpleNamespace(_groups={"G1": {"state": "OPEN"}}, _snapshots={}),
        _group_plans={}, _group_strategy_by_id={"G1": "track4_gamma_scalping"},
        _track2_entry_progress_disabled_groups={"G2"}, _track2_entry_progress_block_reasons={"G2": "test"},
        _s9_recovery_required=False,
        position_lot_store=SimpleNamespace(_lots={"LOT-1": {"qty": 1}}, _history=[], _close_events=[], _executions={}),
        fee_ledger=SimpleNamespace(_records={"FEE-1": {"amount": "100"}}),
        provenance={"EXEC-1": {"strategy_id": "track4_gamma_scalping"}}, execution_legs={},
        leg_positions={}, pending_legs={}, _applied_execution_fingerprints={"EXEC-1": ("x",)},
        _s9_retry_schedule={}, _s9_retry_attempts={}, _pending_attempt_ids={},
    )
    market = SimpleNamespace(
        last_tick=SimpleNamespace(timestamp="2026-10-26T09:01:00+09:00", symbol="SYNTHETIC_KOSPI200"),
        futures_price=Decimal("350"), option_quotes_by_instrument_id={"SYNTHETIC:OPT": {"bid": "1", "ask": "2"}},
        cash_basket_quotes_by_instrument_id={},
        _last_validation_only_replay_timestamp=__import__("datetime").datetime.fromisoformat("2026-10-26T09:01:00+09:00"),
        _active_validation_only_replay_invocation="A23-STAGE13-TEST-INVOCATION",
        _seen_validation_only_replay_event_keys={("A23-STAGE13-TEST-INVOCATION", "SYNTHETIC:OPT", 1, "2026-10-26T09:01:00+09:00")},
    )
    sources = SimpleNamespace(
        _tick=SimpleNamespace(timestamp="2026-10-26T09:01:00+09:00"),
        _option_quote_cache={"SYNTHETIC:OPT": {"bid": "1", "ask": "2"}},
        source_manifest_sha256="b" * 64, source_quote_sidecar_sha256="c" * 64, scenario_id="SCENARIO-ONE",
    )
    return runtime, bridge, market, sources


def test_portfolio_snapshot_restores_one_runtime_and_all_nine_strategy_states(tmp_path: Path) -> None:
    from types import SimpleNamespace
    from application.composition.validation_only_portfolio_runtime_snapshot import (
        ValidationOnlyPortfolioRuntimeSnapshotAdapter,
    )

    identity = _identity()
    strategy_ids = sorted(_state(identity, 250)["strategy_states"])
    registry = SimpleNamespace(_strategies={
        (strategy_id, "v1"): SimpleNamespace(counter=index, definition=object())
        for index, strategy_id in enumerate(strategy_ids)
    })
    orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(
        _enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _entry_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _exit_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _initialized={(strategy_ids[0], "v1")},
    ))
    runtime, bridge, market, sources = _portfolio_runtime(identity.run_id)
    adapter = ValidationOnlyPortfolioRuntimeSnapshotAdapter(
        source_namespace="SYNTHETIC:STAGE13", account_id=identity.account_id,
        execution_source_id="SYNTHETIC:STAGE13-VSSF",
    )
    state = adapter.snapshot(
        runtime=runtime, bridge=bridge, market=market, synthetic_sources=sources,
        strategy_registry=registry, orchestrator=orchestrator, identity=identity,
        replay_cursor={"next_batch_index": 250, "last_timestamp": "2026-10-26T09:01:00+09:00"},
        adapter_states={"S2": {"last_batch": 249}, "S9": {"state_db": "run-scoped"}},
        runner_state={"signal_counts": {"S1": 1}},
        durable_store_manifest={"s9_state": {"sha256": "d" * 64}},
    )
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "portfolio-smoke.sqlite3")
    checkpoint = store.save(
        identity=identity, batch_index=250,
        timestamp="2026-10-26T09:01:00+09:00", state=state,
    )
    assert store.load_latest(identity) == checkpoint

    target_runtime, target_bridge, target_market, target_sources = _portfolio_runtime(identity.run_id)
    target_runtime.account.balance = 0
    target_bridge.groups = {}
    target_definitions = {strategy_id: object() for strategy_id in strategy_ids}
    target_registry = SimpleNamespace(_strategies={
        (strategy_id, "v1"): SimpleNamespace(counter=-1, definition=target_definitions[strategy_id])
        for strategy_id in strategy_ids
    })
    target_orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(_enabled={}, _entry_enabled={}, _exit_enabled={}, _initialized=set()))
    restored = adapter.restore(
        state=state, runtime=target_runtime, bridge=target_bridge, market=target_market,
        synthetic_sources=target_sources, strategy_registry=target_registry,
        orchestrator=target_orchestrator, identity=identity,
    )

    assert target_runtime.account.balance == 250000000
    assert target_runtime.execution_engine._seq == 1
    assert target_runtime.order_book.books["OPT"]["bid"] == "1"
    assert target_bridge.position_lot_store._lots["LOT-1"]["qty"] == 1
    assert target_bridge.fee_ledger._records["FEE-1"]["amount"] == "100"
    assert target_bridge._track2_entry_progress_disabled_groups == {"G2"}
    assert target_market.futures_price == 350
    assert target_market._active_validation_only_replay_invocation == "A23-STAGE13-TEST-INVOCATION"
    assert len(target_market._seen_validation_only_replay_event_keys) == 1
    assert target_sources._option_quote_cache["SYNTHETIC:OPT"]["ask"] == "2"
    assert {strategy.counter for strategy in target_registry._strategies.values()} == set(range(9))
    assert all(
        strategy.definition is target_definitions[strategy_id]
        for (strategy_id, _version), strategy in target_registry._strategies.items()
    )
    assert restored["replay_cursor"]["next_batch_index"] == 250
    assert restored["runner_state"]["signal_counts"]["S1"] == 1


def test_sqlite_durable_store_backup_restores_consistent_snapshot(tmp_path: Path) -> None:
    source = tmp_path / "s9_state.sqlite3"
    backup = tmp_path / "checkpoints" / "s9_state.sqlite3"
    connection = sqlite3.connect(source)
    try:
        connection.execute("CREATE TABLE state (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        connection.execute("INSERT INTO state VALUES ('cash', '250000000')")
        connection.commit()
    finally:
        connection.close()
    manifest = backup_sqlite_store(source, backup)
    connection = sqlite3.connect(source)
    try:
        connection.execute("UPDATE state SET value='1' WHERE key='cash'")
        connection.commit()
    finally:
        connection.close()

    restore_sqlite_store(manifest)

    connection = sqlite3.connect(source)
    try:
        assert connection.execute("SELECT value FROM state WHERE key='cash'").fetchone()[0] == "250000000"
    finally:
        connection.close()


def test_directory_durable_store_backup_restores_and_verifies_files(tmp_path: Path) -> None:
    source = tmp_path / "track6_state"
    source.mkdir()
    (source / "state.jsonl").write_text('{"seq":1}\n', encoding="utf-8")
    (source / "transient.lock").write_text("pid=1", encoding="utf-8")
    manifest = backup_directory_store(source, tmp_path / "checkpoints" / "track6_state")
    (source / "state.jsonl").write_text('{"seq":2}\n', encoding="utf-8")
    (source / "new.jsonl").write_text('{"seq":3}\n', encoding="utf-8")

    restore_directory_store(manifest)

    assert (source / "state.jsonl").read_text(encoding="utf-8") == '{"seq":1}\n'
    assert not (source / "new.jsonl").exists()
    assert not (source / "transient.lock").exists()


def test_portfolio_coordinator_checkpoints_every_250_and_restores_durable_stores_first(tmp_path: Path) -> None:
    from types import SimpleNamespace
    from application.composition.validation_only_portfolio_runtime_snapshot import (
        ValidationOnlyPortfolioRuntimeSnapshotAdapter,
    )

    identity = _identity()
    strategy_ids = sorted(_state(identity, 250)["strategy_states"])
    registry = SimpleNamespace(_strategies={
        (strategy_id, "v1"): SimpleNamespace(counter=index)
        for index, strategy_id in enumerate(strategy_ids)
    })
    orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(
        _enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _entry_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _exit_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _initialized=set(),
    ))
    runtime, bridge, market, sources = _portfolio_runtime(identity.run_id)
    snapshot_adapter = ValidationOnlyPortfolioRuntimeSnapshotAdapter(
        source_namespace="SYNTHETIC:STAGE13", account_id=identity.account_id,
        execution_source_id="SYNTHETIC:STAGE13-VSSF",
    )
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "portfolio.sqlite3")
    coordinator = ValidationOnlyPortfolioRuntimeCheckpointCoordinator(
        store=store, snapshot_adapter=snapshot_adapter, interval_batches=250,
    )
    s9_source = tmp_path / "s9.sqlite3"
    connection = sqlite3.connect(s9_source)
    try:
        connection.execute("CREATE TABLE durable_state (value TEXT NOT NULL)")
        connection.execute("INSERT INTO durable_state VALUES ('committed')")
        connection.commit()
    finally:
        connection.close()
    track6_source = tmp_path / "track6_state"
    track6_source.mkdir()
    (track6_source / "state.jsonl").write_text('{"sequence":250}\n', encoding="utf-8")
    context = {
        "runtime": runtime, "bridge": bridge, "market": market,
        "synthetic_sources": sources, "strategy_registry": registry,
        "orchestrator": orchestrator, "identity": identity,
        "replay_cursor": {"last_timestamp": "2026-10-26T09:01:00+09:00"},
        "adapter_states": {"S2": {"last_batch": 250}},
        "runner_state": {"signal_counts": {"S1": 1}},
    }
    specs = {
        "s9": {"kind": "sqlite", "source_path": s9_source, "backup_path": tmp_path / "backup" / "s9.sqlite3"},
        "track6": {"kind": "directory", "source_path": track6_source, "backup_path": tmp_path / "backup" / "track6"},
    }

    assert coordinator.checkpoint_if_due(
        completed_batch_index=249, timestamp="2026-10-26T09:01:00+09:00",
        snapshot_context=context, durable_store_specs=specs,
    ) is None
    assert store.checkpoint_count(identity.run_id) == 0

    checkpoint = coordinator.checkpoint_if_due(
        completed_batch_index=250, timestamp="2026-10-26T09:02:00+09:00",
        snapshot_context=context, durable_store_specs=specs,
    )
    assert checkpoint is not None and checkpoint.batch_index == 251
    assert checkpoint.state["replay_cursor"]["next_batch_index"] == 251
    assert ".B00000250" in checkpoint.state["durable_store_manifest"]["s9"]["backup_path"]
    assert ".B00000250" in checkpoint.state["durable_store_manifest"]["track6"]["backup_path"]

    connection = sqlite3.connect(s9_source)
    try:
        connection.execute("UPDATE durable_state SET value='dirty'")
        connection.commit()
    finally:
        connection.close()
    (track6_source / "state.jsonl").write_text('{"sequence":999}\n', encoding="utf-8")
    coordinator.restore_durable_stores(checkpoint)

    connection = sqlite3.connect(s9_source)
    try:
        assert connection.execute("SELECT value FROM durable_state").fetchone()[0] == "committed"
    finally:
        connection.close()
    assert (track6_source / "state.jsonl").read_text(encoding="utf-8") == '{"sequence":250}\n'

    target_runtime, target_bridge, target_market, target_sources = _portfolio_runtime(identity.run_id)
    target_registry = SimpleNamespace(_strategies={
        (strategy_id, "v1"): SimpleNamespace(counter=-1) for strategy_id in strategy_ids
    })
    target_orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(
        _enabled={}, _entry_enabled={}, _exit_enabled={}, _initialized=set(),
    ))
    restored = coordinator.restore_runtime(
        checkpoint, runtime=target_runtime, bridge=target_bridge, market=target_market,
        synthetic_sources=target_sources, strategy_registry=target_registry,
        orchestrator=target_orchestrator,
    )
    assert target_runtime.account.balance == 250000000
    assert {strategy.counter for strategy in target_registry._strategies.values()} == set(range(9))
    assert restored["replay_cursor"]["next_batch_index"] == 251
    assert restored["runner_state"]["signal_counts"]["S1"] == 1



def test_portfolio_runtime_checkpoint_restores_in_fresh_python_process(tmp_path: Path) -> None:
    from types import SimpleNamespace
    from application.composition.validation_only_portfolio_runtime_snapshot import (
        ValidationOnlyPortfolioRuntimeSnapshotAdapter,
    )

    identity = _identity()
    strategy_ids = sorted(_state(identity, 251)["strategy_states"])
    registry = SimpleNamespace(_strategies={
        (strategy_id, "v1"): SimpleNamespace(counter=index)
        for index, strategy_id in enumerate(strategy_ids)
    })
    orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(
        _enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _entry_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _exit_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _initialized=set(),
    ))
    runtime, bridge, market, sources = _portfolio_runtime(identity.run_id)
    adapter = ValidationOnlyPortfolioRuntimeSnapshotAdapter(
        source_namespace="SYNTHETIC:STAGE13", account_id=identity.account_id,
        execution_source_id="SYNTHETIC:STAGE13-VSSF",
    )
    database = tmp_path / "cross-process.sqlite3"
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(database)
    state = adapter.snapshot(
        runtime=runtime, bridge=bridge, market=market, synthetic_sources=sources,
        strategy_registry=registry, orchestrator=orchestrator, identity=identity,
        replay_cursor={"next_batch_index": 251, "last_timestamp": "2026-10-26T09:02:00+09:00"},
        adapter_states={"S6": {"durable_state": "run-scoped"}},
        runner_state={"signal_counts": {"S1": 2}},
        durable_store_manifest={},
    )
    store.save(identity=identity, batch_index=251, timestamp="2026-10-26T09:02:00+09:00", state=state)

    child_lines = [
        "import json, runpy, sys",
        "from pathlib import Path",
        "from types import SimpleNamespace",
        "from application.composition.validation_only_portfolio_runtime_checkpoint import SqliteValidationOnlyPortfolioRuntimeCheckpointStore",
        "from application.composition.validation_only_portfolio_runtime_snapshot import ValidationOnlyPortfolioRuntimeSnapshotAdapter",
        "ns = runpy.run_path(sys.argv[1])",
        "identity = ns['_identity']()",
        "checkpoint = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(Path(sys.argv[2])).load_latest(identity)",
        "assert checkpoint is not None",
        "strategy_ids = sorted(ns['_state'](identity, 251)['strategy_states'])",
        "runtime, bridge, market, sources = ns['_portfolio_runtime'](identity.run_id)",
        "registry = SimpleNamespace(_strategies={(sid, 'v1'): SimpleNamespace(counter=-1) for sid in strategy_ids})",
        "orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(_enabled={}, _entry_enabled={}, _exit_enabled={}, _initialized=set()))",
        "adapter = ValidationOnlyPortfolioRuntimeSnapshotAdapter(source_namespace='SYNTHETIC:STAGE13', account_id=identity.account_id, execution_source_id='SYNTHETIC:STAGE13-VSSF')",
        "restored = adapter.restore(state=checkpoint.state, runtime=runtime, bridge=bridge, market=market, synthetic_sources=sources, strategy_registry=registry, orchestrator=orchestrator, identity=identity)",
        "assert runtime.account.balance == 250000000",
        "assert {item.counter for item in registry._strategies.values()} == set(range(9))",
        "assert restored['replay_cursor']['next_batch_index'] == 251",
        "assert restored['runner_state']['signal_counts']['S1'] == 2",
        "print(json.dumps({'batch': checkpoint.batch_index, 'strategies': len(registry._strategies), 'cash': str(runtime.account.balance)}))",
    ]
    result = subprocess.run(
        [sys.executable, "-c", "\n".join(child_lines), str(Path(__file__).resolve()), str(database)],
        cwd=Path(__file__).resolve().parents[3], capture_output=True, text=True,
        timeout=30, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"batch": 251, "strategies": 9, "cash": "250000000"}



def test_virtual_bootstrap_accepts_stable_validation_run_and_candidate_identity() -> None:
    from application.bootstrap import create_virtual_runtime_bootstrap
    from core.option.option_master import InMemoryOptionContractMaster

    bootstrap = create_virtual_runtime_bootstrap(
        option_master=InMemoryOptionContractMaster(auto_load_kis_source=False),
        initial_capital=250_000_000.0,
        run_id="A23-STAGE13-BOOTSTRAP-IDENTITY-TEST",
        validation_candidate_id="A23-STAGE13-CANDIDATE-TEST",
    )
    runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime

    assert bootstrap.run_context.run_id == "A23-STAGE13-BOOTSTRAP-IDENTITY-TEST"
    assert runtime.validation_run_id == "A23-STAGE13-BOOTSTRAP-IDENTITY-TEST"
    assert runtime.validation_candidate_id == "A23-STAGE13-CANDIDATE-TEST"
    assert runtime.account.validation_run_id == runtime.validation_run_id
    assert runtime.account.validation_candidate_id == runtime.validation_candidate_id


def test_portfolio_snapshot_restores_virtual_market_private_state_and_bounded_history() -> None:
    from collections import deque
    from datetime import datetime
    from decimal import Decimal
    from types import SimpleNamespace

    from environments.virtual.market.simulator_runtime import VirtualMarketSimulatorRuntime
    from environments.virtual.market.canonical import ReferenceCanonicalMarketTick
    from application.composition.validation_only_portfolio_runtime_snapshot import (
        ValidationOnlyPortfolioRuntimeSnapshotAdapter,
    )

    identity = _identity()
    strategy_ids = sorted(_state(identity, 1)["strategy_states"])
    registry = SimpleNamespace(_strategies={
        (strategy_id, "v1"): SimpleNamespace(counter=index, definition=object())
        for index, strategy_id in enumerate(strategy_ids)
    })
    orchestrator = SimpleNamespace(_orchestrator=SimpleNamespace(
        _enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _entry_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _exit_enabled={(strategy_id, "v1"): True for strategy_id in strategy_ids},
        _initialized=set(),
    ))
    runtime, bridge, _, sources = _portfolio_runtime(identity.run_id)
    runtime.timeout_source = SimpleNamespace(
        _submissions={"ORDER-1": ("track4_gamma_scalping", datetime.fromisoformat("2026-10-26T09:00:00+09:00"))},
        _statuses={"ORDER-1": "NEW"}, _clock=object(), _policy=object(),
    )
    timeout_clock = object()
    timeout_policy = object()
    target_runtime, target_bridge, _, target_sources = _portfolio_runtime(identity.run_id)
    target_runtime.timeout_source = SimpleNamespace(_submissions={}, _statuses={}, _clock=timeout_clock, _policy=timeout_policy)
    market = VirtualMarketSimulatorRuntime()
    tick = ReferenceCanonicalMarketTick(
        timestamp="2026-10-26T09:01:00+09:00",
        symbol="SYNTHETIC_KOSPI200",
        underlying_price=351.25,
        last_price=351.25,
        volume=1,
    )
    market.last_tick = tick
    market._price = 351.25
    market._futures_price = 351.35
    market._option_quotes = {("CALL", 350.0, "20261029"): {"bid": 1.0, "ask": 1.2}}
    market._option_quotes_by_instrument_id = {"SYNTHETIC:OPT": {"bid": "1", "ask": "2"}}
    market._cash_basket_quotes_by_instrument_id = {"SYNTHETIC:CASH": {"bid": "350", "ask": "351"}}
    market._recent_ticks = deque((tick,), maxlen=50)
    market._underlying_history = deque(
        ((datetime.fromisoformat("2026-10-26T09:00:00+09:00"), 350.0),
         (datetime.fromisoformat("2026-10-26T09:01:00+09:00"), 351.25)),
        maxlen=600,
    )
    market._last_validation_only_replay_timestamp = datetime.fromisoformat("2026-10-26T09:01:00+09:00")
    market._active_validation_only_replay_invocation = "A23-STAGE13-TEST-INVOCATION"
    market._seen_validation_only_replay_event_keys = {("A23-STAGE13-TEST-INVOCATION", "SYNTHETIC:OPT", 1, "2026-10-26T09:01:00+09:00")}

    adapter = ValidationOnlyPortfolioRuntimeSnapshotAdapter(
        source_namespace="SYNTHETIC:STAGE13", account_id=identity.account_id,
        execution_source_id="SYNTHETIC:STAGE13-VSSF",
    )
    state = adapter.snapshot(
        runtime=runtime, bridge=bridge, market=market, synthetic_sources=sources,
        strategy_registry=registry, orchestrator=orchestrator, identity=identity,
        replay_cursor={"next_batch_index": 2, "last_timestamp": tick.timestamp},
        adapter_states={"adapters": {}}, runner_state={"batches": 1},
        durable_store_manifest={"track6_state": {"sha256": "e" * 64}},
    )

    target_market = VirtualMarketSimulatorRuntime()
    target_market._recent_ticks = deque(maxlen=50)
    target_market._underlying_history = deque(maxlen=600)
    adapter.restore(
        state=state, runtime=target_runtime, bridge=target_bridge, market=target_market,
        synthetic_sources=target_sources, strategy_registry=registry,
        orchestrator=orchestrator, identity=identity,
    )
    assert target_market.futures_price == 351.35
    assert target_market._price == 351.25
    assert target_market.option_quotes_by_instrument_id["SYNTHETIC:OPT"]["ask"] == "2"
    assert target_market.cash_basket_quotes_by_instrument_id["SYNTHETIC:CASH"]["bid"] == "350"
    assert len(target_market.recent_ticks) == 1
    assert len(target_market.underlying_history) == 2
    assert target_market.underlying_history[-1][1] == 351.25
    assert target_runtime.timeout_source._submissions == runtime.timeout_source._submissions
    assert target_runtime.timeout_source._statuses == runtime.timeout_source._statuses
    assert target_runtime.timeout_source._clock is timeout_clock
    assert target_runtime.timeout_source._policy is timeout_policy
