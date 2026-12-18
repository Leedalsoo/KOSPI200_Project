"""Runtime-owned Strategy -> Orchestrator -> Risk/OMS -> Virtual Broker loop."""
from __future__ import annotations

import inspect
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal

from application.composition.runtime_authoritative_risk_router_adapter import (
    RiskRouterContext,
    route_from_runtime_authoritative_sources,
)
from application.composition.runtime_decision_command_adapter import (
    RuntimeDecisionCommandAdapter,
)
from application.composition.runtime_strategy_result_collection_adapter import (
    RuntimeStrategyResultCollectionAdapter,
)
from application.composition.runtime_strategy_to_decision_adapter import (
    RuntimeStrategyToDecisionAdapter,
)
from application.strategy_hub.contracts import StrategyHubPort
from contracts.risk_guard import RiskGuardStatusSource
from contracts.strategy_runtime_status import StrategyRuntimeStatus
from contracts.track9_fee_ledger import Track9FeeLedger, Track9FeeRecord
from contracts.order_quantity_limit import OrderQuantityLimitError, enforce_order_quantity_limit
from contracts.types import (
    BrokerOrderCommand,
    BrokerOrderResponse,
    ExecutionReport,
    MultiLegExecutionPlan,
    OptionInstrumentIdentity,
)
from core.decision.decision_arbiter import DecisionArbiter
from core.domain.market_models import MarketState
from core.oms.oms_fsm import OrderStateMachine
from core.oms.order_router import StandardOrderRouter
from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import RiskEngine, RiskGate
from core.strategy.contracts import SignalKind, StrategyContext
from core.strategy.execution_plan import ExecutionPlanKind
from core.strategy.track6_daily_tail_insurance import (
    Track6LifecyclePersistenceError,
    Track6LifecycleRecoveryError,
)


def _track2_entry_progress_is_pending(plan: MultiLegExecutionPlan, result: object) -> bool:
    """A sequentially filled predecessor is progress, not a rejected group."""
    if (getattr(plan, "strategy_id", None) != "track2_asymmetric_trap"
            or str(getattr(plan, "purpose", "") or "").upper() == "TRAP_CLOSE"):
        return False
    from core.strategy.track2_entry_sequence import evaluate_track2_entry_progress
    progress = evaluate_track2_entry_progress(plan, getattr(result, "reports", ()) or ())
    return progress.status == "READY" and bool(progress.next_leg_id)


@dataclass(frozen=True)
class AutomatedTickResult:
    tick_sequence: int
    signals: int
    approved: int
    routed: int
    filled: int
    rejected: int
    execution_ids: tuple[str, ...]
    strategy_status: tuple[StrategyRuntimeStatus, ...] = ()


def summarize_pending_multi_leg_results(
    results: tuple[object, ...]
) -> tuple[int, int, tuple[str, ...]]:
    """Count routes/fills completed by deferred legs and retain their execution IDs."""
    routed = sum(int(getattr(result, "routed_legs", 0) or 0) for result in results)
    filled = sum(int(getattr(result, "filled_legs", 0) or 0) for result in results)
    execution_ids = tuple(
        report.execution_id
        for result in results
        for report in (getattr(result, "reports", ()) or ())
        if getattr(report, "execution_id", None)
    )
    return routed, filled, execution_ids


class _VirtualBrokerAckAdapter:
    def __init__(self, broker) -> None:
        self.broker = broker
        self.last_report = None

    def submit(self, command, **kwargs):
        try:
            enforce_order_quantity_limit(command, boundary="AutomatedVirtualTradingLoop.submit")
        except OrderQuantityLimitError as exc:
            return BrokerOrderResponse(command.client_order_id, False, broker_code="EXCEEDED_MAX_ORDER_QTY", message=str(exc))
        report = self.broker.submit(command)
        self.last_report = report
        if report is None:
            return BrokerOrderResponse(command.client_order_id, False, message="VIRTUAL_ORDER_NOT_EXECUTED")
        return BrokerOrderResponse(
            command.client_order_id, True, broker_order_id=(f"VIRTUAL-{report.execution_id}" if report.execution_id else f"VIRTUAL-{report.client_order_id}")
        )

    def cancel(self, client_order_id: str):
        report = self.broker.cancel(client_order_id)
        self.last_report = report
        return report


class AutomatedVirtualTradingLoop:
    """Connect real Virtual Market ticks to registered Strategy execution."""

    def __init__(self, *, bundle, strategy_hub: StrategyHubPort, run_id: str, fee_ledger: Track9FeeLedger | None = None,
                 context_builder: Callable[[object, MarketState], dict[str, StrategyContext]],
                 identity_provider: Callable[[object], OptionInstrumentIdentity],
                 multi_leg_plan_resolver: Callable[[object, object], MultiLegExecutionPlan | None] | None = None,
                 multi_leg_executor: Callable[[MultiLegExecutionPlan], object] | None = None,
                 pending_multi_leg_observer: Callable[[object], object] | None = None,
                 pending_multi_leg_planner: Callable[[object], object] | None = None,
                 pending_multi_leg_processor: Callable[[object], object] | None = None,
                 risk_config: RiskConfig | None = None, risk_guard_status_source: RiskGuardStatusSource | None = None,
                 risk_engine: RiskEngine | None = None, runtime_stop_switch=None, runtime_evidence_supervisor=None,
                 signal_observation_only: bool = False,
                 validation_only_u21_quote_policy_adapter=None,
                 validation_only_dynamic_risk_gate_adapter=None,
                 validation_only_sequential_strategy_adapter=None,
                 validation_only_sequential_strategy_keys: tuple[tuple[str, str], ...] = (),
                 sequential_flatness_evidence_provider: Callable[[str], object | None] | None = None,
                 runtime_close_callbacks: tuple[Callable[[], None], ...] = ()) -> None:
        if not run_id.strip():
            raise ValueError("AUTOMATED_RUNTIME_RUN_ID_REQUIRED")
        self.bundle = bundle
        self.run_id = run_id
        self.fee_ledger = fee_ledger
        self.strategy_hub = strategy_hub
        self.context_builder = context_builder
        self.identity_provider = identity_provider
        self.multi_leg_plan_resolver = multi_leg_plan_resolver
        self.multi_leg_executor = multi_leg_executor
        self.pending_multi_leg_observer = pending_multi_leg_observer
        self.pending_multi_leg_planner = pending_multi_leg_planner
        self.pending_multi_leg_processor = pending_multi_leg_processor
        self.signal_observation_only = bool(signal_observation_only)
        if validation_only_u21_quote_policy_adapter is not None and (
            getattr(validation_only_u21_quote_policy_adapter, "validation_only", False) is not True
            or getattr(validation_only_u21_quote_policy_adapter, "order_submission_enabled", True) is not False
        ):
            raise ValueError("U21_QUOTE_POLICY_ADAPTER_MUST_BE_VALIDATION_ONLY_NO_ORDERS")
        self.validation_only_u21_quote_policy_adapter = validation_only_u21_quote_policy_adapter
        if validation_only_sequential_strategy_adapter is not None:
            from application.composition.validation_only_sequential_strategy_runtime import (
                S6_STRATEGY_KEY,
                S9_STRATEGY_KEY,
            )
            if (getattr(validation_only_sequential_strategy_adapter, "validation_only", False) is not True
                    or getattr(validation_only_sequential_strategy_adapter, "order_submission_enabled", True) is not False):
                raise ValueError("A11_SEQUENTIAL_STRATEGY_ADAPTER_MUST_BE_VALIDATION_ONLY_NO_ORDERS")
            if tuple(validation_only_sequential_strategy_keys) != (S6_STRATEGY_KEY, S9_STRATEGY_KEY):
                raise ValueError("A11_SEQUENTIAL_STRATEGY_KEYS_MUST_BE_ORDERED_S6_THEN_S9")
            if not callable(sequential_flatness_evidence_provider):
                raise ValueError("A11_SEQUENTIAL_FLATNESS_EVIDENCE_PROVIDER_REQUIRED")
        elif validation_only_sequential_strategy_keys or sequential_flatness_evidence_provider is not None:
            raise ValueError("A11_SEQUENTIAL_STRATEGY_ADAPTER_REQUIRED")
        self.validation_only_sequential_strategy_adapter = validation_only_sequential_strategy_adapter
        self.validation_only_sequential_strategy_keys = tuple(validation_only_sequential_strategy_keys)
        self.sequential_flatness_evidence_provider = sequential_flatness_evidence_provider
        self.runtime_close_callbacks = tuple(runtime_close_callbacks)
        self._closed = False
        self.strategy_results = RuntimeStrategyResultCollectionAdapter()
        self.strategy_to_decision = RuntimeStrategyToDecisionAdapter(DecisionArbiter())
        self.decision_to_command = RuntimeDecisionCommandAdapter()
        self.fsm = OrderStateMachine()
        self.broker_adapter = _VirtualBrokerAckAdapter(bundle.broker)
        self.router = StandardOrderRouter(order_state_machine=self.fsm, broker_adapter=self.broker_adapter)
        vssf = bundle.execution._authoritative_execute.__self__.vssf_runtime
        self.risk_engine = risk_engine or RiskEngine(risk_config or RiskConfig.from_user_parameters(), margin_engine=vssf.margin_engine)
        self.runtime_stop_switch = runtime_stop_switch
        self.runtime_evidence_supervisor = runtime_evidence_supervisor
        self.last_runtime_evidence_supervision = None
        self.risk_gate = RiskGate(
            self.risk_engine,
            risk_guard_status_source=risk_guard_status_source,
            validation_only_dynamic_risk_gate_adapter=validation_only_dynamic_risk_gate_adapter,
        )
        self._last_result: AutomatedTickResult | None = None
        self._last_strategy_status: tuple[StrategyRuntimeStatus, ...] = ()
        self._quote_only_events: list[dict[str, object]] = []

    def _trip_runtime_stop(self, reason: str) -> bool:
        try:
            self.runtime_stop_switch.trip(reason)
        except Exception as exc:
            raise RuntimeError("X2_RUNTIME_STOP_COULD_NOT_BE_LATCHED") from exc
        return True

    def _runtime_orders_blocked(self) -> bool:
        if self.runtime_stop_switch is None:
            return False
        try:
            if self.runtime_stop_switch.snapshot().status != "ARMED":
                return True
            status_source = self.risk_gate.risk_guard_status_source
            if status_source is None:
                return self._trip_runtime_stop("X2_RISK_GUARD_STATUS_SOURCE_UNAVAILABLE")
            guard_snapshot = status_source.snapshot()
            if guard_snapshot is None:
                return self._trip_runtime_stop("X2_RISK_GUARD_STATUS_UNAVAILABLE")
            if not guard_snapshot.admission_allowed or guard_snapshot.kill_switch_engaged:
                return self._trip_runtime_stop(
                    "X2_RISK_GUARD_BLOCKED:" + str(guard_snapshot.reason or "UNKNOWN")
                )
            if self.risk_engine.is_kill_switch_active():
                return self._trip_runtime_stop("X2_RISK_ENGINE_KILL_SWITCH_ACTIVE")
            return False
        except RuntimeError as exc:
            if str(exc) == "X2_RUNTIME_STOP_COULD_NOT_BE_LATCHED":
                raise
            return self._trip_runtime_stop("X2_RUNTIME_STOP_STATUS_UNAVAILABLE:RuntimeError")
        except Exception:  # noqa: BLE001 - inability to verify X2/RiskGuard must not permit submission
            return self._trip_runtime_stop("X2_RUNTIME_STOP_STATUS_UNAVAILABLE")

    def _reconcile_pending_multi_leg(self, tick) -> tuple[object, ...]:
        """Refresh already-routed fill/position evidence before strategy evaluation.

        This callback is reconciliation-only: it must not cancel or submit orders.
        It remains available after X2 is latched so late fills can still update the
        authoritative virtual position/fee state.
        """
        observer = getattr(self, "pending_multi_leg_observer", None)
        if observer is None or self.signal_observation_only:
            return ()
        parameters = inspect.signature(observer).parameters
        result = observer(tick) if parameters else observer()
        return tuple(result) if isinstance(result, (tuple, list)) else ()

    def _plan_pending_multi_leg_if_admitted(self, tick) -> None:
        planner = getattr(self, "pending_multi_leg_planner", None)
        if planner is None or self.signal_observation_only or self._runtime_orders_blocked():
            return
        parameters = inspect.signature(planner).parameters
        try:
            if parameters:
                planner(tick)
            else:
                planner()
        except Track6LifecycleRecoveryError:
            self._trip_runtime_stop("X2_TRACK6_LIFECYCLE_STATE_RECOVERY_FAILED")
        except Track6LifecyclePersistenceError:
            self._trip_runtime_stop("X2_TRACK6_LIFECYCLE_STATE_PERSISTENCE_FAILED")
        except Exception as exc:  # noqa: BLE001 - lifecycle planning failure blocks subsequent actions
            self._trip_runtime_stop(f"X2_PENDING_LIFECYCLE_PLANNING_FAILED:{type(exc).__name__}")

    def _process_pending_multi_leg_if_admitted(self, tick) -> tuple[object, ...]:
        if (
            self.pending_multi_leg_processor is None
            or self.signal_observation_only
            or self._runtime_orders_blocked()
        ):
            return ()
        parameters = inspect.signature(self.pending_multi_leg_processor).parameters
        result = (
            self.pending_multi_leg_processor(tick)
            if parameters else self.pending_multi_leg_processor()
        )
        return tuple(result) if isinstance(result, (tuple, list)) else ()

    def _execute_multi_leg_if_admitted(self, plan: MultiLegExecutionPlan) -> tuple[bool, object | None]:
        if self._runtime_orders_blocked():
            return False, None
        if self.multi_leg_executor is None:
            raise RuntimeError("MULTI_LEG_EXECUTOR_REQUIRED")
        return True, self.multi_leg_executor(plan)

    @property
    def quote_only_events(self) -> tuple[dict[str, object], ...]:
        return tuple(self._quote_only_events)

    def on_quote_only_tick(self, tick) -> dict[str, object]:
        """Evaluate quote-only inputs without inventing trade fields or routing orders."""
        event: dict[str, object] = {
            "timestamp": tick.timestamp,
            "seq_id": tick.seq_id,
            "symbol": tick.symbol,
            "instrument_id": getattr(tick, "instrument_id", None),
            "leg_role": getattr(tick, "leg_role", None),
            "option_type": getattr(tick, "option_type", None),
            "strike_price": getattr(tick, "strike_price", None),
            "expiry": getattr(tick, "expiry", None),
            "source": getattr(tick, "option_source", None) or "UNKNOWN",
            "status": "BLOCKED",
            "reason": None,
            "evaluation_mode": "QUOTE_ONLY_NO_EXECUTION",
            "order_routing": "NOT_INVOKED",
            "last_price": getattr(tick, "last_price", None),
            "volume": getattr(tick, "volume", None),
        }
        bid_price = getattr(tick, "bid_price", None)
        ask_price = getattr(tick, "ask_price", None)
        event["bid_price"] = bid_price
        event["ask_price"] = ask_price
        if getattr(self, "runtime_evidence_supervisor", None) is not None:
            try:
                supervision = self.runtime_evidence_supervisor.evaluate(tick)
                self.last_runtime_evidence_supervision = supervision
                stop_snapshot = getattr(supervision, "stop_snapshot", None)
                event["evidence_candidate_source"] = getattr(supervision, "candidate_source", None)
                event["evidence_stop_status"] = getattr(stop_snapshot, "status", None)
                if getattr(stop_snapshot, "status", None) != "ARMED":
                    event["status"] = "BLOCKED"
                    event["reason"] = "X2_RUNTIME_STOP_LATCH_NOT_ARMED"
                    self._quote_only_events.append(event)
                    return event
            except Exception as exc:  # noqa: BLE001 - quote-only evidence failure must latch X2
                self._trip_runtime_stop(f"X2_T5_QUOTE_ONLY_EVIDENCE_FAILED:{type(exc).__name__}")
                event["status"] = "EVIDENCE_SUPERVISION_FAILED"
                event["reason"] = f"{type(exc).__name__}:{exc}"
                self._quote_only_events.append(event)
                return event
        u21_adapter = getattr(self, "validation_only_u21_quote_policy_adapter", None)
        if u21_adapter is not None:
            try:
                if (
                    getattr(u21_adapter, "validation_only", False) is not True
                    or getattr(u21_adapter, "order_submission_enabled", True) is not False
                ):
                    raise ValueError("U21_QUOTE_POLICY_ADAPTER_MUST_BE_VALIDATION_ONLY_NO_ORDERS")
                u21_result = u21_adapter.evaluate(tick)
                event["u21_leg_role"] = getattr(u21_adapter, "last_leg_role", None)
                event["u21_quote_side"] = getattr(u21_adapter, "last_quote_side", None)
                event["u21_policy_decision"] = getattr(getattr(u21_result, "decision", None), "value", None)
                event["u21_policy_reason"] = getattr(u21_result, "reason", None)
                event["u21_policy_source"] = getattr(u21_result, "source", None)
                event["u21_policy_spread"] = str(getattr(u21_result, "spread_value", None)) if getattr(u21_result, "spread_value", None) is not None else None
                event["u21_derived_quote_digest"] = getattr(u21_adapter, "last_quote_digest", None)
                if getattr(u21_result, "order_submission_enabled", True) is not False:
                    raise ValueError("U21_POLICY_RESULT_ORDER_SUBMISSION_MUST_REMAIN_DISABLED")
                if getattr(getattr(u21_result, "decision", None), "value", None) != "PRIMARY_QUOTE_ACCEPTED":
                    event["reason"] = "U21_QUOTE_POLICY_NOT_ACCEPTED:" + str(getattr(u21_result, "reason", "UNKNOWN"))
                    self._quote_only_events.append(event)
                    return event
            except Exception as exc:  # noqa: BLE001 - quote policy errors must not reach strategy evaluation
                event["status"] = "U21_POLICY_EVALUATION_FAILED"
                event["reason"] = f"{type(exc).__name__}:{exc}"
                self._quote_only_events.append(event)
                return event

        try:
            valid_book = (
                bid_price is not None
                and ask_price is not None
                and Decimal(str(bid_price)) > 0
                and Decimal(str(ask_price)) > 0
                and Decimal(str(ask_price)) >= Decimal(str(bid_price))
            )
        except Exception:
            valid_book = False
        if not valid_book:
            event["reason"] = "AUTHORITATIVE_TWO_SIDED_QUOTE_UNAVAILABLE"
            self._quote_only_events.append(event)
            return event

        underlying_price = getattr(tick, "underlying_price", None)
        if underlying_price is None or Decimal(str(underlying_price)) <= 0:
            event["reason"] = "AUTHORITATIVE_UNDERLYING_PRICE_UNAVAILABLE"
            self._quote_only_events.append(event)
            return event

        if getattr(self, "validation_only_s2_replay", False):
            event["status"] = "EVIDENCE_VALIDATED_NO_EXECUTION"
            event["reason"] = (
                "S2_X1_U19_FRESHNESS_EVIDENCE_VALIDATED; "
                "NO STRATEGY/DECISION/ORDER PATH INVOKED"
            )
            self._quote_only_events.append(event)
            return event

        try:
            as_of = datetime.fromisoformat(tick.timestamp)
            state = MarketState(
                as_of=as_of,
                ticks={"KOSPI200": type("Tick", (), {
                    "instrument_id": "KOSPI200",
                    "observed_at": as_of,
                    "price": Decimal(str(underlying_price)),
                    "volume": None,
                })()},
                quality={},
            )
            contexts = self.context_builder(tick, state)
            result = self.strategy_hub.run(contexts)
            strategy_results: dict[str, dict[str, object]] = {}
            for strategy_id in contexts:
                strategy_results[strategy_id] = {
                    "signals": sum(
                        1 for signal in result.signals
                        if getattr(signal, "strategy_id", None) == strategy_id
                    ),
                    "failures": [
                        {
                            "stage": failure.stage,
                            "error_type": failure.error_type,
                            "message": failure.message,
                        }
                        for failure in result.failures
                        if failure.strategy_id == strategy_id
                    ],
                }
            event["strategy_results"] = strategy_results
            event["status"] = "EVALUATED_NO_EXECUTION"
            event["reason"] = (
                "STRATEGY_INPUTS_EVALUATED; NO ORDER/DECISION/EXECUTION PATH INVOKED"
            )
        except Exception as exc:
            event["status"] = "EVALUATION_FAILED"
            event["reason"] = f"{type(exc).__name__}:{exc}"
        self._quote_only_events.append(event)
        return event

    @property
    def last_result(self) -> AutomatedTickResult | None:
        return self._last_result

    @property
    def last_strategy_status(self) -> tuple[StrategyRuntimeStatus, ...]:
        return self._last_strategy_status

    def _advance_sequential_allocator_if_flat(self) -> None:
        adapter = getattr(self, "validation_only_sequential_strategy_adapter", None)
        if adapter is None or adapter.active_strategy_id is None:
            return
        stop_switch = getattr(self, "runtime_stop_switch", None)
        if stop_switch is not None:
            try:
                if stop_switch.snapshot().status != "ARMED":
                    return
            except Exception as exc:
                self._trip_runtime_stop(f"X2_SEQUENTIAL_ALLOCATOR_STOP_STATUS_FAILED:{type(exc).__name__}")
                raise RuntimeError("A11_SEQUENTIAL_ALLOCATOR_STOP_STATUS_UNAVAILABLE") from exc
        try:
            provider = getattr(self, "sequential_flatness_evidence_provider", None)
            if not callable(provider):
                raise RuntimeError("A11_SEQUENTIAL_FLATNESS_EVIDENCE_PROVIDER_REQUIRED")
            evidence = provider(adapter.active_strategy_id)
            if evidence is not None:
                adapter.confirm_flat(evidence)
        except Exception as exc:
            stop_switch = getattr(self, "runtime_stop_switch", None)
            if stop_switch is not None:
                self._trip_runtime_stop(f"X2_SEQUENTIAL_ALLOCATOR_EVIDENCE_FAILED:{type(exc).__name__}")
            raise RuntimeError("A11_SEQUENTIAL_ALLOCATOR_HANDOFF_FAILED_CLOSED") from exc

    def _selected_strategy_keys(self):
        adapter = getattr(self, "validation_only_sequential_strategy_adapter", None)
        if adapter is None:
            return None
        strategy_keys = getattr(self, "validation_only_sequential_strategy_keys", ())
        return adapter.selected_strategy_keys(strategy_keys)

    def _run_strategy_hub(self, contexts):
        return self.strategy_hub.run(contexts, selected=self._selected_strategy_keys())

    def close(self) -> None:
        if getattr(self, "_closed", False):
            return
        try:
            unsubscribe = getattr(self.bundle.market, "unsubscribe", None)
            if callable(unsubscribe):
                unsubscribe(self.on_tick)
            unsubscribe_quote_only = getattr(self.bundle.market, "unsubscribe_quote_only", None)
            if callable(unsubscribe_quote_only):
                unsubscribe_quote_only(self.on_quote_only_tick)
        finally:
            close_errors = []
            for callback in getattr(self, "runtime_close_callbacks", ()):
                try:
                    callback()
                except Exception as exc:  # noqa: BLE001 - always release the global lease
                    close_errors.append(exc)
            adapter = getattr(self, "validation_only_sequential_strategy_adapter", None)
            if adapter is not None:
                adapter.close()
            self._closed = True
            if close_errors:
                raise RuntimeError("AUTOMATED_RUNTIME_CLOSE_CALLBACK_FAILED") from close_errors[0]

    def on_tick(self, tick) -> AutomatedTickResult:
        if getattr(self, "_closed", False):
            raise RuntimeError("AUTOMATED_RUNTIME_LOOP_CLOSED")
        as_of = datetime.fromisoformat(tick.timestamp)
        state = MarketState(
            as_of=as_of,
            ticks={"KOSPI200": type("Tick", (), {
                "instrument_id": "KOSPI200", "observed_at": as_of,
                "price": Decimal(str(tick.underlying_price)), "volume": Decimal(str(tick.volume)),
            })()},
            quality={},
        )
        if getattr(self, "runtime_evidence_supervisor", None) is not None:
            try:
                self.last_runtime_evidence_supervision = self.runtime_evidence_supervisor.evaluate(tick)
            except Exception as exc:  # noqa: BLE001 - evidence supervision failure must latch X2
                self._trip_runtime_stop(f"X2_T5_EVIDENCE_SUPERVISOR_FAILED:{type(exc).__name__}")
        pending_reconciliation_results = self._reconcile_pending_multi_leg(tick)
        self._advance_sequential_allocator_if_flat()
        self._plan_pending_multi_leg_if_admitted(tick)
        contexts = self.context_builder(tick, state)
        selected_strategy_keys = self._selected_strategy_keys()
        if selected_strategy_keys is None:
            strategy_result = self.strategy_hub.run(contexts)
        else:
            strategy_result = self.strategy_hub.run(contexts, selected=selected_strategy_keys)
        track6_state_failure = next((
            failure for failure in strategy_result.failures
            if failure.strategy_id == "track6_daily_tail_insurance"
            and failure.error_type in {
                "Track6LifecyclePersistenceError",
                "Track6LifecycleRecoveryError",
            }
        ), None)
        if track6_state_failure is not None:
            reason = (
                "X2_TRACK6_LIFECYCLE_STATE_RECOVERY_FAILED"
                if track6_state_failure.error_type == "Track6LifecycleRecoveryError"
                else "X2_TRACK6_LIFECYCLE_STATE_PERSISTENCE_FAILED"
            )
            self._trip_runtime_stop(reason)
        try:
            pending_action_results = self._process_pending_multi_leg_if_admitted(tick)
        except Track6LifecycleRecoveryError:
            self._trip_runtime_stop("X2_TRACK6_LIFECYCLE_STATE_RECOVERY_FAILED")
            pending_action_results = ()
        except Track6LifecyclePersistenceError:
            self._trip_runtime_stop("X2_TRACK6_LIFECYCLE_STATE_PERSISTENCE_FAILED")
            pending_action_results = ()
        pending_execution_results = pending_reconciliation_results + pending_action_results
        pending_routed, pending_filled, pending_execution_ids = summarize_pending_multi_leg_results(
            pending_execution_results
        )
        evaluations = self.strategy_results.collect(
            tick_sequence=tick.seq_id, context=contexts, result=strategy_result
        )
        status_by_strategy = {
            strategy_id: StrategyRuntimeStatus(strategy_id)
            for strategy_id in contexts
        }
        for pending_result in pending_execution_results:
            strategy_id = str(getattr(pending_result, "strategy_id", "") or "")
            if not strategy_id:
                continue
            status = status_by_strategy.get(strategy_id, StrategyRuntimeStatus(strategy_id))
            status_by_strategy[strategy_id] = status.add(
                routed=int(getattr(pending_result, "routed_legs", 0) or 0),
                filled_quantity=int(getattr(pending_result, "filled_legs", 0) or 0),
            )
        for failure in strategy_result.failures:
            status = status_by_strategy.get(failure.strategy_id, StrategyRuntimeStatus(failure.strategy_id))
            warmup_reasons = {"TRACK3_WARMUP_INSUFFICIENT_HISTORY"}
            is_warmup = failure.message in warmup_reasons
            unavailable = int(
                (failure.error_type == "UnavailableData" or "UNAVAILABLE" in failure.message)
                and not is_warmup
            )
            status_by_strategy[failure.strategy_id] = status.add(
                unavailable=unavailable,
                runtime_failures=0 if unavailable or is_warmup else 1,
            )
        for evaluation in evaluations:
            strategy_id = str(getattr(evaluation.context, "strategy_id", "") or "")
            status = status_by_strategy.get(strategy_id, StrategyRuntimeStatus(strategy_id))
            kind = SignalKind(getattr(evaluation.result, "kind", SignalKind.EXECUTION))
            status_by_strategy[strategy_id] = status.add(
                reaction_signals=1,
                execution_signals=int(kind is SignalKind.EXECUTION),
                non_execution_signals=int(kind is SignalKind.NON_EXECUTION),
            )
        if self.signal_observation_only:
            self._last_strategy_status = tuple(
                sorted(status_by_strategy.values(), key=lambda item: item.strategy_id)
            )
            self._last_result = AutomatedTickResult(
                tick_sequence=tick.seq_id,
                signals=len(strategy_result.signals),
                approved=0,
                routed=0,
                filled=0,
                rejected=0,
                execution_ids=(),
                strategy_status=self._last_strategy_status,
            )
            return self._last_result
        decision = self.strategy_to_decision.arbitrate(
            evaluations, price=tick.ask_price, timestamp=tick.timestamp,
            account=self.bundle.account.snapshot(),
            instrument_identity_provider=self.identity_provider,
            market_tick=tick,
            multi_leg_plan_resolver=self.multi_leg_plan_resolver,
            pending_order_ids_provider=self.fsm.pending_client_order_ids,
        )
        approved = tuple(decision.arbitration.approved_signals)
        for canonical in approved:
            status = status_by_strategy.get(canonical.track_id, StrategyRuntimeStatus(canonical.track_id))
            status_by_strategy[canonical.track_id] = status.add(approved=1)
        for canonical, _reason in decision.arbitration.rejected_signals:
            status = status_by_strategy.get(canonical.track_id, StrategyRuntimeStatus(canonical.track_id))
            status_by_strategy[canonical.track_id] = status.add(decision_rejected=1)
        multi_leg_signal_ids = {
            item.signal_id
            for item in decision.execution_plans
            if item.kind is ExecutionPlanKind.MULTI_LEG
        }
        approved_single_leg = tuple(signal for signal in approved if signal.signal_id not in multi_leg_signal_ids)
        commands = self.decision_to_command.build_commands(evaluations, approved_single_leg)
        routed = pending_routed
        filled = pending_filled
        rejected = len(decision.arbitration.rejected_signals)
        execution_ids: list[str] = list(pending_execution_ids)

        for cancel_request in decision.cancel_requests:
            if self._runtime_orders_blocked():
                rejected += len(cancel_request.client_order_ids)
                continue
            status = status_by_strategy.get(cancel_request.strategy_id, StrategyRuntimeStatus(cancel_request.strategy_id))
            for client_order_id in cancel_request.client_order_ids:
                report = self.broker_adapter.cancel(client_order_id)
                if report is None or report.status != "CANCELLED":
                    rejected += 1
                    status = status.add(risk_rejected=1)
                    continue
                self.fsm.apply_cancel(report)
                routed += 1
                status = status.add(routed=1)
            status_by_strategy[cancel_request.strategy_id] = status

        multi_leg_plans = tuple(
            item for item in decision.execution_plans
            if item.kind is ExecutionPlanKind.MULTI_LEG
        )
        if multi_leg_plans:
            if self.multi_leg_executor is None:
                raise RuntimeError("MULTI_LEG_EXECUTOR_REQUIRED")
            for execution_plan in multi_leg_plans:
                multi_leg_plan = execution_plan.multi_leg_plan
                if multi_leg_plan is None:
                    raise RuntimeError("MULTI_LEG_EXECUTION_PLAN_REQUIRED")
                admitted, executed = self._execute_multi_leg_if_admitted(multi_leg_plan)
                if not admitted:
                    rejected += 1
                    continue
                routed_legs = getattr(executed, "routed_legs", 0)
                filled_legs = getattr(executed, "filled_legs", 0)
                routed += routed_legs
                filled += filled_legs
                strategy_id = execution_plan.strategy_id
                status = status_by_strategy.get(strategy_id, StrategyRuntimeStatus(strategy_id))
                status_by_strategy[strategy_id] = status.add(routed=routed_legs, filled_quantity=filled_legs)
                execution_ids.extend(report.execution_id for report in getattr(executed, "reports", ()) if report.execution_id)
                if (
                    not getattr(executed, "group_complete", False)
                    and getattr(executed, "pending_legs", 0) == 0
                    and not _track2_entry_progress_is_pending(multi_leg_plan, executed)
                ):
                    rejected += 1

        for canonical in commands:
            is_futures = canonical.asset_type.value == "FUTURES"
            execution_price = Decimal(str(tick.underlying_price)) if is_futures else Decimal(str(tick.ask_price))
            futures_identity = None
            if is_futures:
                futures_identity = self.identity_provider(
                    next(e for e in evaluations if e.runtime_context.client_order_id(canonical.track_id) == canonical.client_order_id),
                    tick,
                )
                vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
                vssf.order_book.update_bid_ask(
                    float(execution_price), float(execution_price), futures_identity.instrument_id
                )
            broker_command = BrokerOrderCommand(
                client_order_id=canonical.client_order_id,
                instrument_id=canonical.instrument_id or canonical.symbol or "KOSPI200",
                side=canonical.side.value,
                quantity=canonical.qty,
                order_type="LIMIT",
                broker_symbol=canonical.symbol or "KOSPI200",
                instrument_identity=(futures_identity if is_futures else self.identity_provider(next(e for e in evaluations if e.runtime_context.client_order_id(canonical.track_id) == canonical.client_order_id), tick) if canonical.asset_type.value == "OPTION" else None),
                asset_type=canonical.asset_type.value,
                requested_price=execution_price,
                strategy_id=canonical.track_id,
                order_purpose="AUTOMATED_STRATEGY",
                track_id=canonical.track_id,
                tag_id=canonical.tag_id or "STRATEGY",
                group_id=canonical.client_order_id,
                leg_id=canonical.tag_id or canonical.client_order_id,
            )
            account = self.bundle.account.snapshot()
            risk_command = replace(canonical, symbol=canonical.symbol or "KOSPI200")
            matching_evaluation = next(
                e for e in evaluations
                if e.runtime_context.client_order_id(canonical.track_id) == canonical.client_order_id
            )
            freshness_verdict = getattr(matching_evaluation.context, "freshness_verdict", None)
            result = route_from_runtime_authoritative_sources(
                risk_command, risk_gate=self.risk_gate,
                context=RiskRouterContext(account, self.bundle.position, self.router, broker_command),
                freshness_verdict=freshness_verdict,
            )
            if not result.routed or self.broker_adapter.last_report is None:
                rejected += 1
                status = status_by_strategy.get(canonical.track_id, StrategyRuntimeStatus(canonical.track_id))
                status_by_strategy[canonical.track_id] = status.add(risk_rejected=1)
                continue
            routed += 1
            status = status_by_strategy.get(canonical.track_id, StrategyRuntimeStatus(canonical.track_id))
            status_by_strategy[canonical.track_id] = status.add(routed=1)
            report = self.broker_adapter.last_report
            broker_id = f"VIRTUAL-{report.execution_id}"
            if report.status not in {"PARTIALLY_FILLED", "FILLED"}:
                continue
            self.fsm.apply_execution(ExecutionReport(
                client_order_id=report.client_order_id,
                broker_order_id=broker_id,
                execution_id=report.execution_id,
                status=report.status,
                filled_quantity=report.filled_quantity,
                remaining_quantity=report.remaining_quantity,
                execution_price=report.execution_price,
                execution_timestamp=report.execution_timestamp,
                fee=report.fee,
                group_id=report.group_id,
                leg_id=report.leg_id,
            ))
            if report.status == "FILLED":
                if self.fee_ledger is not None:
                    if report.execution_id is None or report.execution_timestamp is None or report.execution_price is None or report.fee is None:
                        raise RuntimeError("AUTOMATED_RUNTIME_FEE_PROVENANCE_REQUIRED")
                    self.fee_ledger.record(
                        Track9FeeRecord(
                            run_id=self.run_id,
                            strategy_id=canonical.track_id,
                            group_id=broker_command.group_id or "",
                            leg_id=broker_command.leg_id or "",
                            client_order_id=report.client_order_id,
                            execution_id=report.execution_id,
                            instrument_id=broker_command.instrument_id,
                            fee_amount=report.fee,
                            executed_quantity=report.filled_quantity,
                            executed_price=report.execution_price,
                            executed_at=report.execution_timestamp,
                            source="VSSF:CanonicalExecutionReport.fee",
                        )
                    )
                filled += report.filled_quantity
                execution_ids.append(report.execution_id)
                status = status_by_strategy.get(canonical.track_id, StrategyRuntimeStatus(canonical.track_id))
                status_by_strategy[canonical.track_id] = status.add(filled_quantity=report.filled_quantity)

        self._last_strategy_status = tuple(sorted(status_by_strategy.values(), key=lambda item: item.strategy_id))
        self._last_result = AutomatedTickResult(
            tick_sequence=tick.seq_id, signals=len(strategy_result.signals),
            approved=len(approved), routed=routed, filled=filled,
            rejected=rejected, execution_ids=tuple(execution_ids),
            strategy_status=self._last_strategy_status,
        )
        return self._last_result
