"""Validation-only snapshot/restore for one shared Stage13 portfolio Runtime."""
from __future__ import annotations

from typing import Any, Mapping

from application.composition.validation_only_portfolio_runtime_checkpoint import (
    PortfolioRuntimeCheckpointIdentity,
)
from application.composition.validation_only_s4_runtime_snapshot import (
    ValidationOnlyS4RuntimeSnapshotAdapter,
)


_REQUIRED_STRATEGIES = frozenset({
    "track1_tail_defense", "track2_asymmetric_trap", "Strategy_3_StatArb",
    "track4_gamma_scalping", "track5_gap_divergence", "track6_daily_tail_insurance",
    "track7_volatility_skew_weekly_insurance", "track8_macro_regime_monthly_strangle",
    "track9_event_overnight_insurance",
})


class ValidationOnlyPortfolioRuntimeSnapshotAdapter:
    """Capture and restore the single shared VSSF, Bridge, account and nine strategies.

    Adapter-owned external stores are described by their durable manifest and their
    in-memory projections are supplied explicitly in ``adapter_states``. The caller
    must restore those stores before rebuilding the adapters and this Runtime.
    """

    RUNTIME_USE = "PROHIBITED_OUTSIDE_VALIDATION"

    def __init__(self, *, source_namespace: str, account_id: str, execution_source_id: str) -> None:
        self.codec = ValidationOnlyS4RuntimeSnapshotAdapter(
            source_namespace=source_namespace,
            account_id=account_id,
            execution_source_id=execution_source_id,
        )
        self.source_namespace = source_namespace
        self.account_id = account_id
        self.execution_source_id = execution_source_id

    @staticmethod
    def _require(owner: Any, names: tuple[str, ...], code: str) -> None:
        if owner is None or any(not hasattr(owner, name) for name in names):
            raise ValueError(code)

    def _encode(self, value: Any) -> Any:
        return self.codec.encode_value(value)

    def _decode(self, value: Any) -> Any:
        return self.codec.decode_value(value)

    def snapshot(
        self, *, runtime: Any, bridge: Any, market: Any, synthetic_sources: Any,
        strategy_registry: Any, orchestrator: Any, identity: PortfolioRuntimeCheckpointIdentity,
        replay_cursor: Mapping[str, Any], adapter_states: Mapping[str, Any],
        runner_state: Mapping[str, Any], durable_store_manifest: Mapping[str, Any],
    ) -> dict[str, Any]:
        if identity.account_id != self.account_id:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_ACCOUNT_SCOPE_MISMATCH")
        if getattr(runtime, "validation_run_id", None) != identity.run_id or getattr(bridge, "run_id", None) != identity.run_id:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_RUN_SCOPE_MISMATCH")
        candidate_id = getattr(runtime, "validation_candidate_id", None)
        if candidate_id is None:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_CANDIDATE_REQUIRED")
        self._require(runtime, ("account", "execution_engine", "order_book", "_submitted_at", "_lifecycle_results", "_market_time", "metrics"), "PORTFOLIO_RUNTIME_SNAPSHOT_VSSF_STATE_INCOMPLETE")
        bridge_fields = (
            "groups", "position_groups", "_group_plans", "_group_strategy_by_id",
            "_track2_entry_progress_disabled_groups", "position_lot_store", "fee_ledger",
            "provenance", "execution_legs", "leg_positions", "pending_legs",
            "_applied_execution_fingerprints", "_s9_retry_schedule", "_s9_retry_attempts",
            "_pending_attempt_ids",
        )
        self._require(bridge, bridge_fields, "PORTFOLIO_RUNTIME_SNAPSHOT_BRIDGE_STATE_INCOMPLETE")
        strategies = {
            strategy_id: strategy
            for (strategy_id, _version), strategy in getattr(strategy_registry, "_strategies", {}).items()
        }
        if set(strategies) != _REQUIRED_STRATEGIES:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_NINE_STRATEGIES_REQUIRED")
        if not all(isinstance(value, Mapping) for value in (replay_cursor, adapter_states, runner_state, durable_store_manifest)):
            raise TypeError("PORTFOLIO_RUNTIME_SNAPSHOT_CONTEXT_MAPPING_REQUIRED")

        account = runtime.account
        self._require(account, ("balance", "realized_pnl", "unrealized_pnl", "positions", "free_margin", "used_margin", "pnl_engine", "margin_engine", "ledger_engine"), "PORTFOLIO_RUNTIME_SNAPSHOT_ACCOUNT_STATE_INCOMPLETE")
        account_state = {
            "balances": self._encode({
                "balance": account.balance, "realized_pnl": account.realized_pnl,
                "unrealized_pnl": account.unrealized_pnl, "free_margin": account.free_margin,
                "used_margin": account.used_margin,
                "pnl_realized": account.pnl_engine.realized_pnl,
                "pnl_unrealized": account.pnl_engine.unrealized_pnl,
                "margin_initial_capital": account.margin_engine.initial_capital,
            }),
            "positions": self._encode(account.positions),
            "ledger_transactions": self._encode(account.ledger_engine.transactions),
            "fees": self._encode(bridge.fee_ledger._records),
        }
        vssf_state = {
            "execution_reports": self._encode(runtime.execution_engine.reports),
            "execution_sequence": self._encode(runtime.execution_engine._seq),
            "order_books": self._encode(runtime.order_book.books),
            "pending_orders": self._encode(runtime.order_book.orders),
            "submitted_at": self._encode(runtime._submitted_at),
            "lifecycle_results": self._encode(runtime._lifecycle_results),
            "market_time": self._encode(runtime._market_time),
            "metrics": self._encode(runtime.metrics),
            "tick": self._encode(vars(runtime._tick) if getattr(runtime, "_tick", None) is not None and hasattr(runtime._tick, "__dict__") else getattr(runtime, "_tick", None)),
        }
        position_lots = {
            "lots": bridge.position_lot_store._lots,
            "history": bridge.position_lot_store._history,
            "close_events": bridge.position_lot_store._close_events,
            "executions": bridge.position_lot_store._executions,
        }
        bridge_state = {
            "groups": self._encode(bridge.groups),
            "group_plans": self._encode(bridge._group_plans),
            "group_strategy_by_id": self._encode(bridge._group_strategy_by_id),
            "position_groups": self._encode({"groups": bridge.position_groups._groups, "snapshots": bridge.position_groups._snapshots}),
            "track2_entry_progress_disabled_groups": self._encode(bridge._track2_entry_progress_disabled_groups),
            "track2_entry_progress_block_reasons": self._encode(getattr(bridge, "_track2_entry_progress_block_reasons", {})),
            "s9_recovery_required": self._encode(getattr(bridge, "_s9_recovery_required", False)),
            "position_lots": self._encode(position_lots),
            "fee_ledger": self._encode(bridge.fee_ledger._records),
            "pending_legs": self._encode(bridge.pending_legs),
            "execution_legs": self._encode(bridge.execution_legs),
            "leg_positions": self._encode(bridge.leg_positions),
            "provenance": self._encode(bridge.provenance),
            "applied_execution_fingerprints": self._encode(bridge._applied_execution_fingerprints),
            "retry_state": self._encode({
                "schedule": bridge._s9_retry_schedule, "attempts": bridge._s9_retry_attempts,
                "pending_attempt_ids": bridge._pending_attempt_ids,
            }),
        }
        strategy_states = {strategy_id: self._encode(vars(strategy)) for strategy_id, strategy in strategies.items()}
        orchestrator_state = {
            "enabled": self._encode(orchestrator._orchestrator._enabled),
            "entry_enabled": self._encode(orchestrator._orchestrator._entry_enabled),
            "exit_enabled": self._encode(orchestrator._orchestrator._exit_enabled),
            "initialized": self._encode(orchestrator._orchestrator._initialized),
        }
        source_state = {
            "tick": self._encode(vars(synthetic_sources._tick) if getattr(synthetic_sources, "_tick", None) is not None and hasattr(synthetic_sources._tick, "__dict__") else getattr(synthetic_sources, "_tick", None)),
            "option_quote_cache": self._encode(synthetic_sources._option_quote_cache),
            "source_manifest_sha256": str(getattr(synthetic_sources, "source_manifest_sha256", "")),
            "source_quote_sidecar_sha256": str(getattr(synthetic_sources, "source_quote_sidecar_sha256", "")),
            "scenario_id": str(getattr(synthetic_sources, "scenario_id", "")),
        }
        market_state = {
            "last_tick": self._encode(vars(market.last_tick) if getattr(market, "last_tick", None) is not None and hasattr(market.last_tick, "__dict__") else getattr(market, "last_tick", None)),
            "futures_price": self._encode(getattr(market, "futures_price", None)),
            "option_quotes": self._encode(getattr(market, "option_quotes_by_instrument_id", {})),
            "cash_basket_quotes": self._encode(getattr(market, "cash_basket_quotes_by_instrument_id", {})),
            "validation_replay_guard": self._encode({
                "last_timestamp": getattr(market, "_last_validation_only_replay_timestamp", None),
                "active_invocation": getattr(market, "_active_validation_only_replay_invocation", "UNSCOPED"),
                "seen_event_keys": getattr(market, "_seen_validation_only_replay_event_keys", set()),
            }),
        }
        report_ids = [str(getattr(report, "exec_id", "")) for report in runtime.execution_engine.reports]
        account_ids = [str(row.get("exec_id")) for row in account.ledger_engine.transactions if isinstance(row, dict) and row.get("exec_id") is not None]
        state = {
            "account_state": account_state,
            "vssf_state": vssf_state,
            "bridge_state": bridge_state,
            "strategy_states": strategy_states,
            "adapter_states": {
                "adapters": self._encode(dict(adapter_states)),
                "synthetic_runtime_sources": source_state,
                "orchestrator": orchestrator_state,
                "runner": self._encode(dict(runner_state)),
            },
            "market_state": market_state,
            "runtime_context": {
                "identity": identity.as_dict(), "candidate_id": str(candidate_id),
                "strategy_versions": {strategy_id: str(getattr(strategy, "version", "")) for strategy_id, strategy in strategies.items()},
                "runtime_use": self.RUNTIME_USE,
            },
            "replay_cursor": dict(replay_cursor),
            "execution_watermarks": {
                "vssf_sequence": int(runtime.execution_engine._seq),
                "vssf_execution_ids": report_ids,
                "bridge_execution_ids": sorted(str(key) for key in bridge._applied_execution_fingerprints),
                "account_execution_ids": account_ids,
            },
            "durable_store_manifest": dict(durable_store_manifest),
        }
        return state

    def restore(
        self, *, state: Mapping[str, Any], runtime: Any, bridge: Any, market: Any,
        synthetic_sources: Any, strategy_registry: Any, orchestrator: Any,
        identity: PortfolioRuntimeCheckpointIdentity,
    ) -> dict[str, Any]:
        if not isinstance(state, Mapping) or not set((
            "account_state", "vssf_state", "bridge_state", "strategy_states", "adapter_states",
            "market_state", "runtime_context", "replay_cursor", "execution_watermarks", "durable_store_manifest",
        )).issubset(state):
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_STATE_INCOMPLETE")
        context = state["runtime_context"]
        if context.get("identity") != identity.as_dict() or context.get("runtime_use") != self.RUNTIME_USE:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_IDENTITY_MISMATCH")
        if getattr(runtime, "validation_run_id", None) != identity.run_id or getattr(bridge, "run_id", None) != identity.run_id:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_TARGET_SCOPE_MISMATCH")
        if str(getattr(runtime, "validation_candidate_id", None)) != context.get("candidate_id"):
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_CANDIDATE_MISMATCH")

        account_state = self._decode(state["account_state"]["balances"])
        account = runtime.account
        account.balance = account_state["balance"]
        account.realized_pnl = account_state["realized_pnl"]
        account.unrealized_pnl = account_state["unrealized_pnl"]
        account.free_margin = account_state["free_margin"]
        account.used_margin = account_state["used_margin"]
        account.pnl_engine.realized_pnl = account_state["pnl_realized"]
        account.pnl_engine.unrealized_pnl = account_state["pnl_unrealized"]
        account.margin_engine.initial_capital = account_state["margin_initial_capital"]
        account.positions.clear(); account.positions.update(self._decode(state["account_state"]["positions"]))
        account.ledger_engine.transactions = self._decode(state["account_state"]["ledger_transactions"])

        vssf = state["vssf_state"]
        runtime.execution_engine.reports = self._decode(vssf["execution_reports"])
        runtime.execution_engine._seq = self._decode(vssf["execution_sequence"])
        runtime.order_book.books = self._decode(vssf["order_books"])
        runtime.order_book.orders = self._decode(vssf["pending_orders"])
        runtime._submitted_at = self._decode(vssf["submitted_at"])
        runtime._lifecycle_results = self._decode(vssf["lifecycle_results"])
        runtime._market_time = self._decode(vssf["market_time"])
        runtime.metrics = self._decode(vssf["metrics"])
        restored_tick = self._decode(vssf["tick"])
        if isinstance(restored_tick, dict):
            runtime._tick = type("RestoredValidationTick", (), restored_tick)()
        else:
            runtime._tick = restored_tick

        bridge_state = state["bridge_state"]
        bridge.groups = self._decode(bridge_state["groups"])
        bridge._group_plans = self._decode(bridge_state["group_plans"])
        bridge._group_strategy_by_id = self._decode(bridge_state["group_strategy_by_id"])
        groups = self._decode(bridge_state["position_groups"])
        bridge.position_groups._groups = groups["groups"]
        bridge.position_groups._snapshots = groups["snapshots"]
        bridge._track2_entry_progress_disabled_groups = self._decode(bridge_state["track2_entry_progress_disabled_groups"])
        bridge._track2_entry_progress_block_reasons = self._decode(bridge_state["track2_entry_progress_block_reasons"])
        bridge._s9_recovery_required = self._decode(bridge_state["s9_recovery_required"])
        lots = self._decode(bridge_state["position_lots"])
        from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
        from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
        from contracts.track9_position_read_models import Track9InsurancePositionReadModel, Track9OptionPositionAttributionReadModel
        lot_store = VirtualPositionLotStore()
        lot_store._lots = lots["lots"]; lot_store._history = lots["history"]
        lot_store._close_events = lots["close_events"]; lot_store._executions = lots["executions"]
        fee_ledger = VirtualTrack9FeeLedger()
        fee_ledger._records = self._decode(bridge_state["fee_ledger"])
        bridge.position_lot_store = lot_store
        bridge.fee_ledger = fee_ledger
        bridge.option_position_attribution = Track9OptionPositionAttributionReadModel(lot_store)
        bridge.insurance_position = Track9InsurancePositionReadModel(lot_store)
        bridge.pending_legs = self._decode(bridge_state["pending_legs"])
        bridge.execution_legs = self._decode(bridge_state["execution_legs"])
        bridge.leg_positions = self._decode(bridge_state["leg_positions"])
        bridge.provenance = self._decode(bridge_state["provenance"])
        bridge._applied_execution_fingerprints = self._decode(bridge_state["applied_execution_fingerprints"])
        retry = self._decode(bridge_state["retry_state"])
        bridge._s9_retry_schedule = retry["schedule"]; bridge._s9_retry_attempts = retry["attempts"]
        bridge._pending_attempt_ids = retry["pending_attempt_ids"]

        strategies = {strategy_id: strategy for (strategy_id, _version), strategy in strategy_registry._strategies.items()}
        if set(strategies) != _REQUIRED_STRATEGIES or set(state["strategy_states"]) != _REQUIRED_STRATEGIES:
            raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_NINE_STRATEGIES_REQUIRED")
        for strategy_id, strategy in strategies.items():
            restored = self._decode(state["strategy_states"][strategy_id])
            if not isinstance(restored, dict):
                raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_STRATEGY_STATE_INVALID")
            strategy.__dict__.clear(); strategy.__dict__.update(restored)
        adapters = state["adapter_states"]
        orchestration = {key: self._decode(value) for key, value in adapters["orchestrator"].items()}
        orchestrator._orchestrator._enabled = orchestration["enabled"]
        orchestrator._orchestrator._entry_enabled = orchestration["entry_enabled"]
        orchestrator._orchestrator._exit_enabled = orchestration["exit_enabled"]
        orchestrator._orchestrator._initialized = orchestration["initialized"]
        source = adapters["synthetic_runtime_sources"]
        source_tick = self._decode(source["tick"])
        if isinstance(source_tick, dict):
            synthetic_sources._tick = type("RestoredSyntheticSourceTick", (), source_tick)()
        else:
            synthetic_sources._tick = source_tick
        synthetic_sources._option_quote_cache = self._decode(source["option_quote_cache"])
        synthetic_sources.source_manifest_sha256 = source["source_manifest_sha256"]
        synthetic_sources.source_quote_sidecar_sha256 = source["source_quote_sidecar_sha256"]
        synthetic_sources.scenario_id = source["scenario_id"]
        market_state = state["market_state"]
        restored_market_tick = self._decode(market_state["last_tick"])
        if isinstance(restored_market_tick, dict):
            market.last_tick = type("RestoredMarketTick", (), restored_market_tick)()
        else:
            market.last_tick = restored_market_tick
        market.futures_price = self._decode(market_state["futures_price"])
        market.option_quotes_by_instrument_id = self._decode(market_state["option_quotes"])
        market.cash_basket_quotes_by_instrument_id = self._decode(market_state["cash_basket_quotes"])
        replay_guard = self._decode(market_state["validation_replay_guard"])
        market._last_validation_only_replay_timestamp = replay_guard["last_timestamp"]
        market._active_validation_only_replay_invocation = replay_guard["active_invocation"]
        market._seen_validation_only_replay_event_keys = replay_guard["seen_event_keys"]
        return {
            "replay_cursor": dict(state["replay_cursor"]),
            "adapter_states": self._decode(adapters["adapters"]),
            "runner_state": self._decode(adapters["runner"]),
            "durable_store_manifest": dict(state["durable_store_manifest"]),
            "execution_watermarks": dict(state["execution_watermarks"]),
        }
