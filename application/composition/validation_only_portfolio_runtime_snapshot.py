"""Validation-only snapshot/restore for one shared Stage13 portfolio Runtime."""
from __future__ import annotations

from collections import deque
from dataclasses import is_dataclass
from typing import Any, Mapping

from application.composition.validation_only_portfolio_runtime_checkpoint import (
    PortfolioRuntimeCheckpointIdentity,
)
from application.composition.validation_only_s4_runtime_snapshot import (
    ValidationOnlyS4RuntimeSnapshotAdapter,
)


_REQUIRED_STRATEGIES = frozenset({
    "TRACK1_TAIL_DEFENSE", "track2_asymmetric_trap", "Strategy_3_StatArb",
    "track4_gamma_scalping", "track5_gap_divergence", "track6_daily_tail_insurance",
    "track7_volatility_skew_weekly_insurance", "track8_macro_regime_monthly_strangle",
    "track9_event_overnight_insurance",
})

_RUNTIME_BOUND_STRATEGY_FIELDS: dict[str, tuple[str, ...]] = {
    "__all__": ("definition",),
    "track2_asymmetric_trap": ("validation_only_entry_plan_preflight",),
    "track4_gamma_scalping": ("validation_only_option_policy",),
    "track6_daily_tail_insurance": (
        "lifecycle_config", "lifecycle_state_store", "lifecycle",
        "_runtime_admission_lock_handle", "restart_reconciliation_provider",
        "restart_reconciliation_restore_provider",
    ),
    "track8_macro_regime_monthly_strangle": ("retry_calendar",),
}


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

    def _encode_market_tick(self, value: Any) -> Any:
        if value is not None and not is_dataclass(value) and hasattr(value, "__dict__"):
            return self._encode(vars(value))
        return self._encode(value)

    def _decode_market_tick(self, value: Any) -> Any:
        decoded = self._decode(value)
        return type("RestoredMarketTick", (), decoded)() if isinstance(decoded, dict) else decoded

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
            "timeout_source_state": self._encode(
                None if getattr(runtime, "timeout_source", None) is None else {
                    "submissions": runtime.timeout_source._submissions,
                    "statuses": runtime.timeout_source._statuses,
                }
            ),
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
        strategy_states: dict[str, Any] = {}
        strategy_runtime_binding_fields: dict[str, list[str]] = {}
        for strategy_id, strategy in strategies.items():
            binding_names = tuple(dict.fromkeys(
                _RUNTIME_BOUND_STRATEGY_FIELDS.get("__all__", ())
                + _RUNTIME_BOUND_STRATEGY_FIELDS.get(strategy_id, ())
            ))
            binding_fields = {
                name: getattr(strategy, name)
                for name in binding_names
                if hasattr(strategy, name)
            }
            strategy_runtime_binding_fields[strategy_id] = sorted(binding_fields)
            strategy_values = {
                name: value for name, value in vars(strategy).items()
                if name not in binding_fields
            }
            try:
                strategy_states[strategy_id] = self._encode(strategy_values)
            except ValueError as exc:
                for name, value in strategy_values.items():
                    try:
                        self._encode(value)
                    except ValueError as field_error:
                        raise ValueError(
                            f"PORTFOLIO_RUNTIME_SNAPSHOT_STRATEGY_FIELD_UNSUPPORTED:"
                            f"{strategy_id}:{name}:{type(value).__name__}"
                        ) from field_error
                raise exc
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
            "last_tick": self._encode_market_tick(getattr(market, "last_tick", None)),
            "underlying_price": self._encode(getattr(market, "_price", None)),
            "futures_price": self._encode(getattr(market, "_futures_price", getattr(market, "futures_price", None))),
            "option_quotes": self._encode(getattr(market, "_option_quotes_by_instrument_id", getattr(market, "option_quotes_by_instrument_id", {}))),
            "cash_basket_quotes": self._encode(getattr(market, "_cash_basket_quotes_by_instrument_id", getattr(market, "cash_basket_quotes_by_instrument_id", {}))),
            "legacy_option_quotes": self._encode(getattr(market, "_option_quotes", {})),
            "recent_ticks": {
                "$type": "tuple",
                "items": [
                    self._encode_market_tick(tick)
                    for tick in getattr(market, "_recent_ticks", ())
                ],
            },
            "recent_ticks_maxlen": getattr(getattr(market, "_recent_ticks", None), "maxlen", 50),
            "underlying_history": self._encode(tuple(getattr(market, "_underlying_history", ()))),
            "underlying_history_maxlen": getattr(getattr(market, "_underlying_history", None), "maxlen", 600),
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
                "strategy_runtime_binding_fields": strategy_runtime_binding_fields,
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
        timeout_source_state = self._decode(vssf["timeout_source_state"])
        if timeout_source_state is None:
            runtime.timeout_source = None
        else:
            timeout_source = getattr(runtime, "timeout_source", None)
            if timeout_source is None:
                raise ValueError("PORTFOLIO_RUNTIME_SNAPSHOT_TRACK7_TIMEOUT_SOURCE_MISSING")
            timeout_source._submissions = timeout_source_state["submissions"]
            timeout_source._statuses = timeout_source_state["statuses"]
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
            binding_fields = context.get("strategy_runtime_binding_fields", {}).get(strategy_id, ())
            runtime_bindings = {}
            for name in binding_fields:
                if not hasattr(strategy, name):
                    raise ValueError(
                        f"PORTFOLIO_RUNTIME_SNAPSHOT_STRATEGY_BINDING_MISSING:{strategy_id}:{name}"
                    )
                runtime_bindings[name] = getattr(strategy, name)
            strategy.__dict__.clear()
            strategy.__dict__.update(restored)
            strategy.__dict__.update(runtime_bindings)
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
        market.last_tick = self._decode_market_tick(market_state["last_tick"])
        market._price = self._decode(market_state["underlying_price"])
        market._futures_price = self._decode(market_state["futures_price"])
        market._option_quotes_by_instrument_id = self._decode(market_state["option_quotes"])
        market._cash_basket_quotes_by_instrument_id = self._decode(market_state["cash_basket_quotes"])
        market._option_quotes = self._decode(market_state["legacy_option_quotes"])
        recent_ticks = self._decode(market_state["recent_ticks"])
        market._recent_ticks = deque(
            (
                type("RestoredMarketTick", (), item)() if isinstance(item, dict) else item
                for item in recent_ticks
            ),
            maxlen=int(market_state["recent_ticks_maxlen"]),
        )
        market._underlying_history = deque(
            self._decode(market_state["underlying_history"]),
            maxlen=int(market_state["underlying_history_maxlen"]),
        )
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
