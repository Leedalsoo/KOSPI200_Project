"""Runtime-owned multi-leg execution bridge for the Virtual environment."""
from __future__ import annotations

import inspect
from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
from types import SimpleNamespace
from typing import Any, Callable, Sequence

from application.composition.runtime_authoritative_risk_router_adapter import (
    RiskRouterContext,
    account_snapshot_to_risk_input,
    route_from_runtime_authoritative_sources,
)
from application.composition.s9_validation_only_projection_codec import (
    S9ValidationOnlyProjectionCodec,
)
from application.composition.strategy5_risk_diagnostic_jsonl import (
    Strategy5RiskDiagnosticJsonl,
)
from contracts.futures_contract_spec import (
    FuturesProductType,
    KRXFuturesContractSpecSource,
)
from contracts.futures_identity_source_port import (
    FuturesIdentitySourcePort,
    FuturesInstrumentIdentity,
    require_futures_identity,
)
from contracts.kis_option_product_spec import KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER
from contracts.order_quantity_limit import effective_max_order_qty
from contracts.market_data_freshness import (
    FreshnessStatus,
    FreshnessVerdict,
    admits_freshness_verdict_for_identity,
    permits_risk_increasing_order,
)
from contracts.option_expiry import (
    CanonicalOptionExpiryError,
    require_exact_option_expiry,
)
from contracts.position_provenance import PositionLotProvenance, PositionRole
from contracts.risk_guard import RiskGuardStatusSource
from contracts.track9_fee_ledger import Track9FeeRecord
from contracts.track9_position_read_models import (
    Track9InsurancePositionReadModel,
    Track9OptionPositionAttributionReadModel,
)
from contracts.types import (
    BrokerOrderCommand,
    ExecutionFill,
    ExecutionReport,
    MultiLegExecutionPlan,
    OptionInstrumentIdentity,
    SyntheticCashBasketIdentity,
)
from core.oms.oms_fsm import OrderStateMachine
from core.oms.order_router import StandardOrderRouter
from core.oms.position_group import (
    LegStatus,
    PositionGroup,
    PositionGroupLeg,
    PositionGroupLegPnL,
    PositionGroupRegistry,
    PositionGroupSnapshot,
)
from core.option.option_master import IOptionContractMaster
from core.risk.risk_approval_read_model import RiskApprovalReadModel, RiskApprovalRecord
from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import RiskEngine, RiskGate
from core.risk.risk_position import position_manager_to_risk_input
from core.runtime.reference_execution_pipeline import CanonicalRiskCommandAdapter
from environments.virtual.authoritative_vssf.track9_fee_ledger import (
    VirtualTrack9FeeLedger,
)
from environments.virtual.execution.vssf_command_context_provider import (
    CanonicalVSSFCommandContextProvider,
)
from environments.virtual.position.virtual_position_lot_store import (
    VirtualPositionLotStore,
)


@dataclass(frozen=True)
class MultiLegExecutionResult:
    group_id: str
    strategy_id: str
    planned_legs: int
    approved_legs: int
    routed_legs: int
    filled_legs: int
    reports: tuple[ExecutionReport, ...]
    group_complete: bool
    pending_legs: int = 0
    # True only when the authoritative execution-created PositionLotStore has no
    # remaining lot for this strategy on any instrument touched by this plan.
    position_flat: bool = False


class _QuantitySplittingBrokerAdapter:
    """Keep one logical leg while submitting only one-contract broker orders."""

    def __init__(self, broker: Any) -> None:
        self._broker = broker
        self._parents: dict[str, tuple[BrokerOrderCommand, tuple[str, ...]]] = {}

    def register_parent(self, command: BrokerOrderCommand) -> None:
        limit = effective_max_order_qty()
        if not bool(getattr(command, "allow_quantity_split", False)) or command.quantity <= limit:
            return
        child_ids = tuple(
            f"{command.client_order_id}::slice:{index:04d}"
            for index in range(1, (command.quantity + limit - 1) // limit + 1)
        )
        existing = self._parents.get(command.client_order_id)
        if existing is not None:
            prior, prior_ids = existing
            if prior != command or prior_ids != child_ids:
                raise ValueError("LOGICAL_ORDER_SPLIT_PARENT_CONFLICT")
            return
        self._parents[command.client_order_id] = (command, child_ids)

    def child_order_ids(self, client_order_id: str) -> tuple[str, ...]:
        registered = self._parents.get(client_order_id)
        return registered[1] if registered is not None else (client_order_id,)

    def submit(self, command: BrokerOrderCommand) -> ExecutionReport:
        self.register_parent(command)
        registered = self._parents.get(command.client_order_id)
        if registered is None:
            return self._broker.submit(command)
        parent, child_ids = registered
        limit = effective_max_order_qty()
        remaining = parent.quantity
        for child_id in child_ids:
            quantity = min(limit, remaining)
            if self._broker.query(child_id) is None:
                child = replace(
                    parent,
                    client_order_id=child_id,
                    quantity=quantity,
                    allow_quantity_split=False,
                )
                self._broker.submit(child)
            remaining -= quantity
        return self.query(command.client_order_id)

    def query(self, client_order_id: str) -> ExecutionReport | None:
        registered = self._parents.get(client_order_id)
        if registered is None:
            return self._broker.query(client_order_id)
        parent, child_ids = registered
        reports = [self._broker.query(child_id) for child_id in child_ids]
        return self._aggregate(parent, reports)

    def cancel(self, client_order_id: str, *, lifecycle_reason: str = "MANUAL") -> ExecutionReport:
        registered = self._parents.get(client_order_id)
        if registered is None:
            return self._broker.cancel(client_order_id, lifecycle_reason=lifecycle_reason)
        _parent, child_ids = registered
        for child_id in child_ids:
            report = self._broker.query(child_id)
            if report is None:
                continue
            status = str(getattr(report, "status", "")).upper()
            if status in {"NEW", "OPEN", "PENDING", "PARTIALLY_FILLED"} and int(report.remaining_quantity) > 0:
                self._broker.cancel(child_id, lifecycle_reason=lifecycle_reason)
        return self.query(client_order_id)

    @staticmethod
    def _aggregate(parent: BrokerOrderCommand, reports: list[ExecutionReport | None]) -> ExecutionReport:
        available = [item for item in reports if item is not None]
        filled = sum(int(item.filled_quantity or 0) for item in available)
        remaining = max(0, int(parent.quantity) - filled)
        statuses = {str(getattr(item, "status", "")).upper() for item in available}
        missing = len(available) != len(reports)
        if missing or statuses.intersection({"UNKNOWN", "RECONCILIATION_REQUIRED"}):
            status = "UNKNOWN"
        elif remaining == 0 and filled == parent.quantity:
            status = "FILLED"
        elif statuses.intersection({"NEW", "OPEN", "PENDING", "PARTIALLY_FILLED"}):
            status = "PARTIALLY_FILLED" if filled else "NEW"
        elif "CANCELLED" in statuses:
            status = "CANCELLED"
        elif "REJECTED" in statuses or "FAILED" in statuses:
            status = "REJECTED"
        elif filled:
            status = "PARTIALLY_FILLED"
        else:
            status = "REJECTED"

        fills = tuple(
            fill
            for item in available
            for fill in tuple(getattr(item, "execution_fills", ()) or ())
        )
        if not fills:
            fills = tuple(
                ExecutionFill(
                    execution_id=str(item.execution_id),
                    filled_quantity=int(item.filled_quantity),
                    execution_price=Decimal(str(item.execution_price)),
                    execution_timestamp=item.execution_timestamp,
                    fee=Decimal(str(item.fee or 0)),
                )
                for item in available
                if int(item.filled_quantity or 0) > 0
                and item.execution_id
                and item.execution_price is not None
                and item.execution_timestamp is not None
            )
        total_fill_qty = sum(item.filled_quantity for item in fills)
        execution_price = (
            sum((item.execution_price * item.filled_quantity for item in fills), Decimal("0")) / total_fill_qty
            if total_fill_qty else None
        )
        timestamps = [item.execution_timestamp for item in fills]
        submitted = [item.submitted_at for item in available if item.submitted_at is not None]
        reasons = sorted({str(item.rejected_reason) for item in available if item.rejected_reason})
        lifecycle = next((item.lifecycle_reason for item in reversed(available) if item.lifecycle_reason), None)
        fees = [Decimal(str(item.fee or 0)) for item in available if item.fee is not None]
        return ExecutionReport(
            client_order_id=parent.client_order_id,
            broker_order_id=f"VIRTUAL-BATCH-{sha256(parent.client_order_id.encode('utf-8')).hexdigest()[:16]}",
            execution_id=fills[0].execution_id if len(fills) == 1 else None,
            status=status,
            filled_quantity=filled,
            remaining_quantity=remaining,
            execution_price=execution_price,
            execution_timestamp=max(timestamps) if timestamps else None,
            fee=sum(fees, Decimal("0")) if fees else None,
            rejected_reason=";".join(reasons) if reasons else None,
            group_id=parent.group_id,
            leg_id=parent.leg_id,
            submitted_at=min(submitted) if submitted else None,
            lifecycle_reason=lifecycle,
            execution_fills=fills,
        )


class _AckAdapter:
    def __init__(self, broker: Any, *, before_submit: Callable[[BrokerOrderCommand], None] | None = None) -> None:
        self.broker = _QuantitySplittingBrokerAdapter(broker)
        self.before_submit = before_submit
        self.last_report = None

    def submit(self, command: BrokerOrderCommand, **kwargs: Any):
        if self.before_submit is not None:
            self.before_submit(command)
        try:
            report = self.broker.submit(command)
        except Exception:
            # A transport exception does not prove the broker rejected the order.
            # Reconcile by the deterministic client order ID before classifying it.
            report = None
            query = getattr(self.broker, "query", None)
            if callable(query):
                try:
                    report = query(command.client_order_id)
                except Exception:
                    report = None
            if report is None:
                report = ExecutionReport(
                    client_order_id=command.client_order_id,
                    broker_order_id=None,
                    execution_id=None,
                    status="UNKNOWN",
                    filled_quantity=0,
                    remaining_quantity=int(getattr(command, "quantity", 0) or 0),
                    execution_price=None,
                    execution_timestamp=None,
                    rejected_reason="VIRTUAL_ORDER_STATUS_RECONCILIATION_REQUIRED",
                    group_id=getattr(command, "group_id", None),
                    leg_id=getattr(command, "leg_id", None),
                )
        self.last_report = report
        from contracts.types import BrokerOrderResponse
        if report is None:
            return BrokerOrderResponse(command.client_order_id, False, message="VIRTUAL_ORDER_NOT_EXECUTED")
        status = str(getattr(report, "status", "")).strip().upper()
        if status in {"REJECTED", "FAILED", "CANCELLED", "EXPIRED", "UNKNOWN", "RECONCILIATION_REQUIRED"}:
            return BrokerOrderResponse(
                command.client_order_id,
                False,
                broker_code=status,
                message=str(getattr(report, "rejected_reason", None) or status),
            )
        broker_order_id = getattr(report, "broker_order_id", None)
        if not broker_order_id:
            execution_id = getattr(report, "execution_id", None)
            broker_order_id = (
                f"VIRTUAL-{execution_id}"
                if execution_id
                else f"VIRTUAL-ORDER-{command.client_order_id}"
            )
        return BrokerOrderResponse(command.client_order_id, True, broker_order_id=str(broker_order_id))


class VirtualMultiLegExecutionBridge:
    """Preserve group/leg identity while routing every leg through Risk -> OMS -> VSSF."""

    def __init__(self, *, bundle: Any, run_id: str, option_master: IOptionContractMaster | None = None, futures_identity_source: FuturesIdentitySourcePort | None = None, option_expiry_source: Any | None = None, risk_config: RiskConfig | None = None, risk_guard_status_source: RiskGuardStatusSource | None = None, execution_result_callback: Callable[[MultiLegExecutionPlan, MultiLegExecutionResult], None] | None = None, freshness_verdict_provider: Callable[..., FreshnessVerdict | None] | None = None, validation_order_gate: Callable[[MultiLegExecutionPlan, list[tuple]], None] | None = None, validation_only_track2_identity_validator: Callable[[MultiLegExecutionPlan, OptionInstrumentIdentity, Any], bool] | None = None, validation_only_track2_pnl_evidence_provider: Callable[..., dict[str, Any]] | None = None, validation_only_track6_outbox_store: Any | None = None, validation_only_s9_state_store: Any | None = None, validation_only_s9_reconcile_callback: Callable[..., None] | None = None, validation_only_dynamic_risk_gate_adapter: Any | None = None, validation_only_portfolio_risk_engine: RiskEngine | None = None) -> None:
        self.bundle = bundle
        self.option_master = option_master or getattr(bundle, "option_master", None)
        self.futures_identity_source = futures_identity_source
        self.option_expiry_source = option_expiry_source
        self.fsm = OrderStateMachine()
        self.validation_only_track6_outbox_store = validation_only_track6_outbox_store
        self.validation_only_s9_state_store = validation_only_s9_state_store
        self.validation_only_s9_reconcile_callback = validation_only_s9_reconcile_callback
        self._s9_recovery_required = bool(validation_only_s9_state_store is not None and validation_only_s9_state_store.recovery_required)
        self.ack = _AckAdapter(bundle.broker, before_submit=self._record_validation_only_submit_intent)
        self.router = StandardOrderRouter(order_state_machine=self.fsm, broker_adapter=self.ack)
        vssf = bundle.execution._authoritative_execute.__self__.vssf_runtime
        if validation_only_portfolio_risk_engine is not None:
            from core.risk.validation_only_portfolio_risk_engine import ValidationOnlyPortfolioRiskEngine
            if not isinstance(validation_only_portfolio_risk_engine, ValidationOnlyPortfolioRiskEngine):
                raise ValueError("PORTFOLIO_RISK_ENGINE_MUST_USE_VALIDATION_ONLY_IMPLEMENTATION")
            if validation_only_portfolio_risk_engine.margin_engine is not vssf.margin_engine:
                raise ValueError("PORTFOLIO_RISK_ENGINE_MUST_SHARE_VIRTUAL_MARGIN_ENGINE")
        self.risk_gate = RiskGate(
            validation_only_portfolio_risk_engine or RiskEngine(
                risk_config or RiskConfig.from_user_parameters(), margin_engine=vssf.margin_engine
            ),
            risk_guard_status_source=risk_guard_status_source,
            validation_only_dynamic_risk_gate_adapter=validation_only_dynamic_risk_gate_adapter,
        )
        self.risk_approval_read_model = RiskApprovalReadModel()
        self._strategy5_risk_diagnostic = Strategy5RiskDiagnosticJsonl()
        self.risk_diagnostic_status: dict[str, str | None] = {
            "status": "NOT_ATTEMPTED", "error": None, "artifact_path": None,
        }
        self.command_context = CanonicalVSSFCommandContextProvider()
        self.groups: dict[str, list[ExecutionReport]] = {}
        self.position_groups = PositionGroupRegistry()
        # Strategy 8 submits CALL then PUT as separate plans under one entry group.
        # Retain the group-level plan so PositionGroup/PnL reconciliation sees both legs.
        self._group_plans: dict[str, MultiLegExecutionPlan] = {}
        self._group_strategy_by_id: dict[str, str] = {}
        self._track2_entry_progress_disabled_groups: set[str] = set()
        if not run_id.strip():
            raise ValueError("MULTI_LEG_RUN_ID_REQUIRED")
        self.run_id = run_id
        self.execution_result_callback = execution_result_callback
        self.freshness_verdict_provider = freshness_verdict_provider
        self.validation_order_gate = validation_order_gate
        self.validation_only_track2_identity_validator = validation_only_track2_identity_validator
        self.validation_only_track2_pnl_evidence_provider = validation_only_track2_pnl_evidence_provider
        self.position_lot_store = VirtualPositionLotStore()
        self.fee_ledger = VirtualTrack9FeeLedger()
        self.option_position_attribution = Track9OptionPositionAttributionReadModel(self.position_lot_store)
        self.insurance_position = Track9InsurancePositionReadModel(self.position_lot_store)
        self.provenance: dict[str, dict[str, str]] = {}
        self.execution_legs: dict[str, dict[str, object]] = {}
        self.leg_positions: dict[str, Any] = {}
        self.pending_legs: dict[str, tuple[MultiLegExecutionPlan, Any, BrokerOrderCommand]] = {}
        self._applied_execution_fingerprints: dict[str, tuple] = {}
        self._s9_retry_schedule: dict[
            tuple[str, str], tuple[MultiLegExecutionPlan, Any, datetime, int]
        ] = {}
        self._s9_retry_attempts: dict[tuple[str, str], int] = {}
        self._pending_attempt_ids: dict[str, str | None] = {}
        self._restore_s9_durable_projections()

    def _persist_s9_execution_projection(
        self, *, plan: MultiLegExecutionPlan, leg: Any, identity: Any,
        broker_command: BrokerOrderCommand | None, report: ExecutionReport,
    ) -> None:
        store = getattr(self, "validation_only_s9_state_store", None)
        if store is None or getattr(self, "_s9_restoring", False):
            return
        plan_data = S9ValidationOnlyProjectionCodec.encode(plan)
        for item in plan_data["legs"]:
            if item["leg_id"] == leg.leg_id:
                item["instrument_identity"] = S9ValidationOnlyProjectionCodec.encode(identity)
        command_data = S9ValidationOnlyProjectionCodec.encode(broker_command)
        if command_data is not None and not command_data.get("instrument_identity"):
            command_data["instrument_identity"] = S9ValidationOnlyProjectionCodec.encode(identity)
        store.record_execution_projection({
            "run_id": self.run_id,
            "group_id": plan.group_id,
            "client_order_id": report.client_order_id,
            "leg_id": leg.leg_id,
            "plan": plan_data,
            "identity": S9ValidationOnlyProjectionCodec.encode(identity),
            "command": command_data,
            "report": S9ValidationOnlyProjectionCodec.encode(report),
        })

    def _restore_s9_account_fills(
        self, *, plan: MultiLegExecutionPlan, leg: Any,
        identity: OptionInstrumentIdentity | None, command: BrokerOrderCommand,
        report: ExecutionReport,
    ) -> None:
        if not report.filled_quantity:
            return
        if identity is None:
            raise RuntimeError("S9_DURABLE_EXECUTION_IDENTITY_MISSING")
        execution_owner = getattr(self.bundle.execution, "_authoritative_execute", None)
        runtime = getattr(getattr(execution_owner, "__self__", None), "vssf_runtime", None)
        account = getattr(runtime, "account", None)
        apply_execution = getattr(account, "apply_execution", None)
        if not callable(apply_execution):
            raise RuntimeError("S9_DURABLE_VSSF_ACCOUNT_RESTORE_UNSUPPORTED")
        fills = report.execution_fills
        if not fills:
            if not report.execution_id or report.execution_price is None or report.execution_timestamp is None:
                raise RuntimeError("S9_DURABLE_EXECUTION_FILL_FIELDS_MISSING")
            fills = (ExecutionFill(
                execution_id=str(report.execution_id),
                filled_quantity=int(report.filled_quantity),
                execution_price=Decimal(str(report.execution_price)),
                execution_timestamp=report.execution_timestamp,
                fee=Decimal(str(report.fee or 0)),
            ),)
        for fill in fills:
            apply_execution(SimpleNamespace(
                exec_id=fill.execution_id,
                client_order_id=report.client_order_id,
                track_id=command.track_id or plan.strategy_id,
                strategy_id=plan.strategy_id,
                group_id=plan.group_id,
                leg_id=leg.leg_id,
                instrument_id=identity.instrument_id,
                identity_source=identity.identity_source,
                symbol=identity.symbol,
                asset_type="OPTION",
                option_type=identity.option_type,
                strike=identity.strike,
                expiry=identity.expiry,
                side=command.side,
                executed_qty=fill.filled_quantity,
                executed_price=fill.execution_price,
                fee=fill.fee,
                contract_multiplier=identity.contract_multiplier,
                timestamp=fill.execution_timestamp,
            ))
        account.unrealized_pnl = Decimal("0")
        account.used_margin = account.margin_engine.calculate_used_margin(account.positions)
        account.free_margin = account.margin_engine.calculate_free_margin(
            account.balance + account.realized_pnl, account.used_margin
        )

    def _restore_s9_durable_projections(self) -> None:
        store = getattr(self, "validation_only_s9_state_store", None)
        if store is None:
            return
        pending_run_ids = store.pending_run_ids()
        if store.recovery_required:
            if len(pending_run_ids) != 1:
                raise RuntimeError("S9_DURABLE_RECOVERY_RUN_ID_AMBIGUOUS")
            if self.run_id not in pending_run_ids:
                raise RuntimeError("S9_DURABLE_RECOVERY_RUN_ID_MISMATCH")
        self._s9_restoring = True
        try:
            for payload in store.execution_projections(self.run_id):
                plan = S9ValidationOnlyProjectionCodec.plan(payload["plan"])
                prior_plan = self._group_plans.get(plan.group_id)
                if prior_plan is not None:
                    prior_identities = {
                        item.leg_id: item.instrument_identity
                        for item in prior_plan.legs
                        if item.instrument_identity is not None
                    }
                    plan = replace(plan, legs=tuple(
                        replace(
                            item,
                            instrument_identity=item.instrument_identity or prior_identities.get(item.leg_id),
                        )
                        for item in plan.legs
                    ))
                leg = next(
                    (item for item in plan.legs if item.leg_id == payload["leg_id"]),
                    None,
                )
                if leg is None:
                    raise RuntimeError("S9_DURABLE_EXECUTION_LEG_MISSING")
                identity = S9ValidationOnlyProjectionCodec.identity(payload.get("identity"))
                if identity is None:
                    raise RuntimeError("S9_DURABLE_EXECUTION_IDENTITY_MISSING")
                command_data = payload.get("command")
                if command_data:
                    command = S9ValidationOnlyProjectionCodec.command(command_data)
                else:
                    command = BrokerOrderCommand(
                        client_order_id=payload["client_order_id"],
                        instrument_id=identity.instrument_id,
                        side=leg.side,
                        quantity=leg.quantity,
                        order_type="LIMIT",
                        broker_symbol=identity.symbol,
                        instrument_identity=identity,
                        asset_type="OPTION",
                        requested_price=leg.requested_price,
                        strategy_id=plan.strategy_id,
                        order_purpose=plan.purpose,
                        track_id=plan.strategy_id,
                        tag_id=leg.leg_id,
                        group_id=plan.group_id,
                        leg_id=leg.leg_id,
                        position_role=leg.position_role,
                        allow_quantity_split=leg.quantity > effective_max_order_qty(),
                    )
                if command.quantity > effective_max_order_qty() and not command.allow_quantity_split:
                    command = replace(command, allow_quantity_split=True)
                report = S9ValidationOnlyProjectionCodec.report(payload["report"])
                self._group_plans[plan.group_id] = plan
                self._group_strategy_by_id[plan.group_id] = plan.strategy_id
                if plan.attempt_id:
                    self._pending_attempt_ids[plan.group_id] = plan.attempt_id
                self._apply_reconciled_execution(
                    plan=plan, leg=leg, identity=identity,
                    broker_command=command, report=report,
                )
                if report.filled_quantity > 0:
                    self._restore_s9_account_fills(
                        plan=plan, leg=leg, identity=identity,
                        command=command, report=report,
                    )
                self.groups.setdefault(plan.group_id, []).append(report)
                if (
                    payload.get("command")
                    and report.status.upper() in {"NEW", "OPEN", "PENDING", "UNKNOWN", "PARTIALLY_FILLED"}
                    and report.remaining_quantity > 0
                ):
                    self.pending_legs[report.client_order_id] = (plan, leg, command)
        finally:
            self._s9_restoring = False

        for group_id, payload in store.group_projections(self.run_id).items():
            group = S9ValidationOnlyProjectionCodec.group(payload["group"])
            if group_id in self.position_groups.all():
                self.position_groups.replace(group)
            else:
                self.position_groups.register(group)
            snapshot = S9ValidationOnlyProjectionCodec.snapshot(payload["snapshot"])
            self.position_groups.update_snapshot(snapshot)
        self._s9_recovery_required = bool(store.recovery_required)

    def _persist_s9_retry(self, group_plan: MultiLegExecutionPlan, leg: Any, retry_at: datetime, attempt: int) -> None:
        store = getattr(self, 'validation_only_s9_state_store', None)
        if store is None:
            return
        key = (group_plan.group_id, leg.leg_id)
        if self._s9_recovery_required or store.recovery_required:
            # No automatic retry is allowed after restore while an unresolved
            # reservation exists. Keep the reservation, suppress the in-memory
            # timer, and let the existing open leg follow its close/reconcile path.
            self._s9_recovery_required = True
            self._s9_retry_schedule.pop(key, None)
            return
        try:
            store.schedule_retry(
                group_plan.group_id, leg.leg_id, retry_at.isoformat(), attempt,
                run_id=self.run_id,
            )
        except RuntimeError as exc:
            if str(exc) != "S9_DURABLE_RECOVERY_RECONCILIATION_REQUIRED":
                raise
            self._s9_recovery_required = True
            self._s9_retry_schedule.pop(key, None)

    def _record_validation_only_submit_intent(self, command: BrokerOrderCommand) -> None:
        store = getattr(self, "validation_only_track6_outbox_store", None)
        if store is not None and str(getattr(command, "strategy_id", "") or "") == "track6_daily_tail_insurance":
            store.record_submit_intent(command)

    @staticmethod
    def _track2_mid_quote(quote: Any, instrument_id: str) -> tuple[Decimal, Decimal, Decimal, datetime]:
        if not isinstance(quote, dict):
            raise ValueError(f"TRACK2_GROUP_PNL_QUOTE_REQUIRED:{instrument_id}")
        try:
            bid = Decimal(str(quote.get("bid")))
            ask = Decimal(str(quote.get("ask")))
        except Exception as exc:
            raise ValueError(f"TRACK2_GROUP_PNL_MID_BID_ASK_REQUIRED:{instrument_id}") from exc
        if not bid.is_finite() or not ask.is_finite() or bid <= 0 or ask <= 0 or ask < bid:
            raise ValueError(f"TRACK2_GROUP_PNL_MID_BID_ASK_INVALID:{instrument_id}")
        raw_timestamp = quote.get("timestamp")
        if raw_timestamp is None:
            raise ValueError(f"TRACK2_GROUP_PNL_QUOTE_TIMESTAMP_REQUIRED:{instrument_id}")
        try:
            observed_at = raw_timestamp if isinstance(raw_timestamp, datetime) else datetime.fromisoformat(str(raw_timestamp))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"TRACK2_GROUP_PNL_QUOTE_TIMESTAMP_INVALID:{instrument_id}") from exc
        return (bid + ask) / Decimal("2"), bid, ask, observed_at

    def _option_quote_for_instrument_id(self, instrument_id: str) -> dict[str, Any] | None:
        market = getattr(self.bundle, "market", None)
        by_id = getattr(market, "option_quotes_by_instrument_id", {}) or {}
        quote = by_id.get(instrument_id)
        if isinstance(quote, dict):
            return quote
        option_master = getattr(self, "option_master", None)
        if option_master is None:
            return None
        identity = option_master.get_contract_identity(instrument_id)
        if identity is None:
            return None
        option_quotes = getattr(market, "option_quotes", {}) or {}
        expiry = str(getattr(identity, "expiry", "") or "").replace("-", "")[:8]
        for key, value in option_quotes.items():
            if (isinstance(key, tuple) and len(key) == 3
                    and str(key[0]).upper() == str(identity.option_type).upper()
                    and Decimal(str(key[1])) == Decimal(str(identity.strike))
                    and str(key[2]).replace("-", "")[:8] == expiry):
                return value if isinstance(value, dict) else None
        return None

    @staticmethod
    def _track2_fee_total(reports: Any) -> Decimal | None:
        filled_reports = [item for item in tuple(reports or ()) if int(getattr(item, "filled_quantity", 0) or 0) > 0]
        if not filled_reports:
            return Decimal("0")
        total = Decimal("0")
        seen: set[str] = set()
        for report in filled_reports:
            fills = tuple(getattr(report, "execution_fills", ()) or ())
            if fills:
                for fill in fills:
                    key = str(getattr(fill, "execution_id", "") or "")
                    if not key or key in seen:
                        continue
                    fee = getattr(fill, "fee", None)
                    if fee is None:
                        return None
                    total += Decimal(str(fee))
                    seen.add(key)
            else:
                key = str(getattr(report, "execution_id", None) or getattr(report, "client_order_id", ""))
                if not key or key in seen:
                    continue
                fee = getattr(report, "fee", None)
                if fee is None:
                    return None
                total += Decimal(str(fee))
                seen.add(key)
        return total

    @staticmethod
    def _track2_initial_net_premium(group_plan: Any, snapshot: PositionGroupSnapshot) -> float | None:
        """Return absolute initial group premium for both debit and credit entries."""
        if not snapshot.complete or len(snapshot.legs) != 4:
            return None
        side_by_leg = {item.leg_id: str(item.side).upper() for item in group_plan.legs}
        premium = Decimal("0")
        seen: set[str] = set()
        for pnl_leg in snapshot.legs:
            side = side_by_leg.get(pnl_leg.leg_id)
            if side not in {"BUY", "SELL"} or pnl_leg.leg_id in seen:
                return None
            quantity = Decimal(str(pnl_leg.quantity))
            multiplier = Decimal(str(pnl_leg.contract_multiplier))
            price = Decimal(str(pnl_leg.avg_price))
            if quantity <= 0 or multiplier <= 0 or price < 0:
                return None
            leg_premium = price * quantity * multiplier
            premium += leg_premium if side == "SELL" else -leg_premium
            seen.add(pnl_leg.leg_id)
        if len(seen) != 4 or premium == 0:
            return None
        return float(abs(premium))

    @staticmethod
    def _track2_net_pnl(realized: Decimal, unrealized: Decimal, fees: float | None, slippage: float | None) -> Decimal | None:
        if fees is None or slippage is None:
            return None
        return realized + unrealized - Decimal(str(fees)) - Decimal(str(slippage))

    def _record_strategy5_risk_preflight_diagnostic(self, **payload: Any) -> None:
        """Record diagnostic evidence without allowing storage failures to affect trading."""
        try:
            artifact = self._strategy5_risk_diagnostic.append_preflight(**payload)
            self.risk_diagnostic_status = {
                "status": "RECORDED", "error": None, "artifact_path": str(artifact),
            }
        except Exception as exc:
            self.risk_diagnostic_status = {
                "status": "FAILED", "error": type(exc).__name__, "artifact_path": None,
            }

    @staticmethod
    def _preflight_rejection_reason(evaluation, admitted: bool, aggregate_rejection: str | None) -> str:
        """Keep the originating leg rejection visible while retaining group fail-closed semantics."""
        if aggregate_rejection:
            return aggregate_rejection
        if not admitted and evaluation.rejection_reason:
            return str(evaluation.rejection_reason)
        return "GROUP_RISK_PREFLIGHT_REJECTED"

    def _has_pending_group_orders(self, plan: MultiLegExecutionPlan) -> bool:
        """A group cannot be flat while any of its orders can still fill."""
        return any(
            pending_plan.group_id == plan.group_id
            and pending_plan.strategy_id == plan.strategy_id
            for pending_plan, _pending_leg, _pending_command in getattr(self, "pending_legs", {}).values()
        )

    def _position_flat_for_plan(self, plan: MultiLegExecutionPlan) -> bool:
        """Conservatively verify flatness across the complete entry group."""
        if self._has_pending_group_orders(plan):
            return False
        group = self.position_groups.all().get(plan.group_id)
        if group is not None:
            instrument_ids = {leg.instrument_id for leg in group.legs}
        else:
            try:
                instrument_ids = {
                    self.identity_for_leg(plan, leg).instrument_id for leg in plan.legs
                }
            except (ValueError, TypeError, AttributeError):
                return False
        if not instrument_ids:
            return False
        if any(
            lot.run_id == self.run_id
            and lot.strategy_id == plan.strategy_id
            and lot.group_id == plan.group_id
            and lot.instrument_id in instrument_ids
            and lot.remaining_quantity > 0
            for lot in self.position_lot_store.open_lots()
        ):
            return False
        vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
        return not any(
            Decimal(str(position.get("qty", 0))) > 0
            for instrument_id, position in vssf.account.positions.items()
            if instrument_id in instrument_ids
        )

    def _position_flat_for_result(self, plan: MultiLegExecutionPlan) -> bool:
        """Return flatness for the closed leg scope; terminal S1/S8 paths keep full-group semantics."""
        if self._has_pending_group_orders(plan):
            return False
        purpose = str(plan.purpose or "").strip().upper()
        if plan.strategy_id == "TRACK1_TAIL_DEFENSE" and purpose == "S1_DTE4_TERMINAL_CLOSE":
            group = self.position_groups.all().get(plan.group_id)
            if group is None:
                return False
            instrument_ids = {leg.instrument_id for leg in group.legs}
            if not instrument_ids:
                return False
            if any(
                lot.run_id == self.run_id
                and lot.strategy_id == plan.strategy_id
                and lot.group_id == plan.group_id
                and lot.instrument_id in instrument_ids
                and lot.remaining_quantity > 0
                for lot in self.position_lot_store.open_lots()
            ):
                return False
            vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
            return not any(
                Decimal(str(position.get("qty", 0))) > 0
                for instrument_id, position in vssf.account.positions.items()
                if instrument_id in instrument_ids
            )
        if plan.strategy_id == "track6_daily_tail_insurance" and (
            purpose == "DAILY_TAIL_INSURANCE_FORCE_CLOSE"
            or purpose in {"DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL"}
        ):
            try:
                instrument_ids = {self.identity_for_leg(plan, leg).instrument_id for leg in plan.legs}
            except (ValueError, TypeError, AttributeError):
                return False
            if not instrument_ids:
                return False
            if any(
                lot.run_id == self.run_id and lot.strategy_id == plan.strategy_id
                and lot.group_id == plan.group_id and lot.instrument_id in instrument_ids
                and lot.remaining_quantity > 0
                for lot in self.position_lot_store.open_lots()
            ):
                return False
            vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
            return not any(
                Decimal(str(position.get("qty", 0))) > 0
                for instrument_id, position in vssf.account.positions.items()
                if instrument_id in instrument_ids
            )
        return self._position_flat_for_plan(plan)

    def _is_terminal_execution_plan(self, plan: MultiLegExecutionPlan) -> bool:
        if str(plan.purpose or "").upper() == "STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION":
            return True
        purpose = str(plan.purpose or "").strip().upper()
        if plan.strategy_id == "TRACK1_TAIL_DEFENSE":
            return purpose == "S1_DTE4_TERMINAL_CLOSE"
        if plan.strategy_id == "track6_daily_tail_insurance":
            return purpose == "DAILY_TAIL_INSURANCE_FORCE_CLOSE" or purpose in {
                "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT",
                "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL",
            }
        if plan.strategy_id == "track9_event_overnight_insurance":
            return purpose == "OVERNIGHT_INSURANCE_CLOSE"
        if plan.strategy_id == "track2_asymmetric_trap":
            return purpose == "TRAP_CLOSE"
        if plan.strategy_id not in {"track8_macro_regime_monthly_strangle", "track7_volatility_skew_weekly_insurance"}:
            return False
        return any(token in purpose for token in ("CLOSE", "EXPIRY", "SETTLEMENT", "LIQUIDATION"))

    def _build_terminal_position_group_snapshot(
        self, *, plan: MultiLegExecutionPlan,
        previous: PositionGroupSnapshot, realized_delta: Decimal,
        reports: tuple[ExecutionReport, ...],
    ) -> PositionGroupSnapshot:
        """Accumulate close realized PnL while retaining entry-leg provenance."""
        vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
        account_positions = vssf.account.positions
        open_lots = tuple(
            lot for lot in self.position_lot_store.open_lots()
            if lot.run_id == self.run_id
            and lot.strategy_id == plan.strategy_id
            and lot.group_id == plan.group_id
        )
        lot_quantities: dict[str, int] = {}
        for lot in open_lots:
            lot_quantities[lot.instrument_id] = (
                lot_quantities.get(lot.instrument_id, 0) + int(lot.remaining_quantity)
            )

        close_prices: dict[str, Decimal] = {}
        for report in reports:
            if report.filled_quantity <= 0 or report.execution_price is None:
                continue
            provenance = self.provenance.get(report.execution_id or "", {})
            instrument_id = provenance.get("instrument_id")
            if instrument_id:
                close_prices[instrument_id] = Decimal(str(report.execution_price))

        refreshed_legs = []
        for leg in previous.legs:
            open_quantity = lot_quantities.get(leg.instrument_id, 0)
            position = account_positions.get(leg.instrument_id)
            account_quantity = int(Decimal(str(position.get("qty", 0)))) if position else 0
            if account_quantity != open_quantity:
                raise ValueError(
                    f"POSITION_GROUP_TERMINAL_LOT_ACCOUNT_QUANTITY_MISMATCH:"
                    f"{leg.instrument_id}:{open_quantity}:{account_quantity}"
                )
            if position is None:
                quantity = 0
                unrealized = Decimal("0")
                current_price = close_prices.get(
                    leg.instrument_id, Decimal(str(leg.current_price))
                )
            else:
                quantity = Decimal(str(position.get("qty", 0)))
                side = str(position.get("side", "")).strip().upper()
                if side not in {"BUY", "SELL"}:
                    raise ValueError(
                        f"POSITION_GROUP_TERMINAL_SIDE_INVALID:{leg.instrument_id}"
                    )
                average_price = Decimal(str(position.get("avg_price")))
                mark_source = leg.mark_source
                quote_bid = leg.quote_bid
                quote_ask = leg.quote_ask
                quote_observed_at = leg.quote_observed_at
                if plan.strategy_id == "track2_asymmetric_trap":
                    quote = self._option_quote_for_instrument_id(leg.instrument_id)
                    mid, bid, ask, quote_observed_at = self._track2_mid_quote(quote, leg.instrument_id)
                    current_price = mid
                    mark_source = "BID_ASK_MID"
                    quote_bid = float(bid)
                    quote_ask = float(ask)
                else:
                    mark_value = position.get("mark_price")
                    if mark_value is None:
                        raise ValueError(
                            f"POSITION_GROUP_TERMINAL_MARK_PRICE_REQUIRED:{leg.instrument_id}"
                        )
                    current_price = Decimal(str(mark_value))
                multiplier = Decimal(str(leg.contract_multiplier))
                delta = current_price - average_price if side == "BUY" else average_price - current_price
                unrealized = delta * quantity * multiplier
            if position is None:
                mark_source = leg.mark_source
                quote_bid = leg.quote_bid
                quote_ask = leg.quote_ask
                quote_observed_at = leg.quote_observed_at
            refreshed_legs.append(
                replace(
                    leg,
                    quantity=int(quantity),
                    current_price=float(current_price),
                    unrealized_pnl=float(unrealized),
                    mark_source=mark_source,
                    quote_bid=quote_bid,
                    quote_ask=quote_ask,
                    quote_observed_at=quote_observed_at,
                )
            )

        realized_pnl = Decimal(str(previous.realized_pnl)) + realized_delta
        unrealized_pnl = sum(
            (Decimal(str(leg.unrealized_pnl)) for leg in refreshed_legs),
            Decimal("0"),
        )
        fees = previous.fees
        slippage = previous.slippage
        net_pnl = previous.net_pnl
        if plan.strategy_id == "track2_asymmetric_trap":
            close_fees = self._track2_fee_total(reports)
            fees = (float(Decimal(str(previous.fees)) + close_fees)
                    if previous.fees is not None and close_fees is not None else None)
            slippage = previous.slippage
            net_pnl = None
        return replace(
            previous,
            legs=tuple(refreshed_legs),
            realized_pnl=float(realized_pnl),
            unrealized_pnl=float(unrealized_pnl),
            total_pnl=float(realized_pnl + unrealized_pnl),
            fees=fees,
            slippage=slippage,
            net_pnl=net_pnl,
        )

    def refresh_position_group_marks(self, *, strategy_id: str | None = None) -> int:
        """Refresh open-leg MTM; Track2 uses the approved BID/ASK MID mark."""
        vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
        account_positions = vssf.account.positions
        pending_updates: list[PositionGroupSnapshot] = []

        for group_id, group in self.position_groups.all().items():
            if strategy_id is not None and group.strategy_id != strategy_id:
                continue
            snapshot = self.position_groups.snapshot(group_id)
            if snapshot is None:
                continue
            is_track2 = snapshot.strategy_id == "track2_asymmetric_trap"
            if is_track2:
                has_open_track2_lot = any(
                    Decimal(str((account_positions.get(leg.instrument_id) or {}).get("qty", 0))) > 0
                    for leg in snapshot.legs
                )
                if not has_open_track2_lot:
                    continue
            refreshed_legs = []
            for leg in snapshot.legs:
                position = account_positions.get(leg.instrument_id)
                if position is None:
                    refreshed_legs.append(replace(leg, quantity=0, unrealized_pnl=0.0))
                    continue

                quantity = Decimal(str(position.get("qty", 0)))
                if quantity <= 0:
                    raise ValueError(
                        f"POSITION_GROUP_MTM_POSITIVE_QUANTITY_REQUIRED:{leg.instrument_id}"
                    )
                side = str(position.get("side", "")).strip().upper()
                if side not in {"BUY", "SELL"}:
                    raise ValueError(
                        f"POSITION_GROUP_MTM_SIDE_INVALID:{leg.instrument_id}"
                    )
                average_price = Decimal(str(position.get("avg_price")))
                mark_source = leg.mark_source
                quote_bid = leg.quote_bid
                quote_ask = leg.quote_ask
                quote_observed_at = leg.quote_observed_at
                if is_track2:
                    quote = self._option_quote_for_instrument_id(leg.instrument_id)
                    mark_price, bid, ask, quote_observed_at = self._track2_mid_quote(
                        quote, leg.instrument_id
                    )
                    mark_source = "BID_ASK_MID"
                    quote_bid = float(bid)
                    quote_ask = float(ask)
                else:
                    mark_value = position.get("mark_price")
                    if mark_value is None:
                        raise ValueError(
                            f"POSITION_GROUP_MTM_MARK_PRICE_REQUIRED:{leg.instrument_id}"
                        )
                    mark_price = Decimal(str(mark_value))
                multiplier = Decimal(str(leg.contract_multiplier))
                if multiplier <= 0:
                    raise ValueError(
                        f"POSITION_GROUP_MTM_MULTIPLIER_INVALID:{leg.instrument_id}"
                    )
                price_delta = (
                    mark_price - average_price
                    if side == "BUY"
                    else average_price - mark_price
                )
                unrealized = price_delta * quantity * multiplier
                refreshed_legs.append(
                    replace(
                        leg,
                        quantity=int(quantity),
                        avg_price=float(average_price),
                        current_price=float(mark_price),
                        unrealized_pnl=float(unrealized),
                        mark_source=mark_source,
                        quote_bid=quote_bid,
                        quote_ask=quote_ask,
                        quote_observed_at=quote_observed_at,
                    )
                )

            unrealized_pnl = sum(
                (Decimal(str(leg.unrealized_pnl)) for leg in refreshed_legs),
                Decimal("0"),
            )
            realized_pnl = Decimal(str(snapshot.realized_pnl))
            updated_snapshot = replace(
                snapshot,
                legs=tuple(refreshed_legs),
                unrealized_pnl=float(unrealized_pnl),
                total_pnl=float(realized_pnl + unrealized_pnl),
                net_pnl=None if is_track2 else snapshot.net_pnl,
            )
            if is_track2 and getattr(self, "validation_only_track2_pnl_evidence_provider", None) is not None:
                evidence = self.validation_only_track2_pnl_evidence_provider(
                    snapshot=updated_snapshot, reports=(), is_entry=False,
                )
                updated_snapshot = replace(updated_snapshot, **evidence)
            pending_updates.append(updated_snapshot)

        # Validate every group before publishing any snapshot update.
        for snapshot in pending_updates:
            self.position_groups.update_snapshot(snapshot)
        return len(pending_updates)

    def build_close_plan_from_open_lots(
        self, *, strategy_id: str, purpose: str,
        asset_type: str | None = None, leg_id_prefix: str | None = None,
        option_type: str | None = None, strike: Decimal | None = None,
        expiry: str | None = None,
        group_id: str | None = None,
    ) -> MultiLegExecutionPlan:
        """Build a close plan from authoritative lots, optionally scoped to an asset class."""
        from collections import defaultdict

        from contracts.types import ExecutionLeg

        candidate_lots = tuple(
            lot for lot in self.position_lot_store.open_lots()
            if lot.run_id == self.run_id and lot.strategy_id == strategy_id and lot.remaining_quantity > 0
            and (group_id is None or lot.group_id == group_id)
        )
        if asset_type is not None:
            requested_type = asset_type.strip().upper()
            if requested_type not in {"OPTION", "FUTURES", "CASH_BASKET"}:
                raise ValueError(f"UNSUPPORTED_CLOSE_ASSET_TYPE:{asset_type}")
            selected = []
            for lot in candidate_lots:
                identity = lot.instrument_identity
                if identity is None:
                    raise ValueError(f"AUTHORITATIVE_INSTRUMENT_IDENTITY_REQUIRED:{strategy_id}:{lot.instrument_id}")
                if isinstance(identity, OptionInstrumentIdentity):
                    kind = "OPTION"
                elif isinstance(identity, FuturesInstrumentIdentity):
                    kind = "FUTURES"
                elif isinstance(identity, SyntheticCashBasketIdentity):
                    kind = "CASH_BASKET"
                else:
                    raise ValueError(f"AUTHORITATIVE_INSTRUMENT_IDENTITY_TYPE_REQUIRED:{strategy_id}:{lot.instrument_id}")
                if kind == requested_type:
                    selected.append(lot)
            lots = tuple(selected)
        else:
            lots = candidate_lots
        if option_type is not None or strike is not None or expiry is not None:
            requested_option_type = option_type.strip().upper() if option_type is not None else None
            requested_strike = Decimal(str(strike)) if strike is not None else None
            requested_expiry = require_exact_option_expiry(expiry) if expiry is not None else None
            selected = []
            for lot in lots:
                identity = lot.instrument_identity
                if not isinstance(identity, OptionInstrumentIdentity):
                    continue
                if requested_option_type is not None and identity.option_type != requested_option_type:
                    continue
                if requested_strike is not None and (identity.strike is None or Decimal(str(identity.strike)) != requested_strike):
                    continue
                if requested_expiry is not None and identity.expiry != requested_expiry:
                    continue
                selected.append(lot)
            lots = tuple(selected)
        if not lots:
            raise ValueError(f"AUTHORITATIVE_OPEN_LOTS_REQUIRED:{strategy_id}:{asset_type or 'ALL'}")
        group_ids = {lot.group_id for lot in lots}
        if len(group_ids) != 1:
            raise ValueError(f"AMBIGUOUS_OPEN_POSITION_GROUPS:{strategy_id}:{len(group_ids)}")
        selected_group_id = next(iter(group_ids))

        aggregated = defaultdict(int)
        identities = {}
        roles = {}
        sides = {}
        for lot in lots:
            identity = lot.instrument_identity
            if identity is None or not identity.instrument_id:
                raise ValueError(f"AUTHORITATIVE_INSTRUMENT_IDENTITY_REQUIRED:{strategy_id}:{lot.instrument_id}")
            if identity.instrument_id != lot.instrument_id:
                raise ValueError(f"POSITION_LOT_IDENTITY_MISMATCH:{strategy_id}:{lot.instrument_id}")
            if isinstance(identity, OptionInstrumentIdentity):
                if identity.option_type not in {"CALL", "PUT"} or identity.strike is None or not identity.expiry:
                    raise ValueError(f"AUTHORITATIVE_OPTION_IDENTITY_REQUIRED:{strategy_id}:{lot.instrument_id}")
                identity_kind = "OPTION"
                expiry = identity.expiry
                option_type = identity.option_type
                strike = str(identity.strike)
            elif isinstance(identity, FuturesInstrumentIdentity):
                identity_kind = "FUTURES"
                expiry = ""
                option_type = None
                strike = ""
            elif isinstance(identity, SyntheticCashBasketIdentity):
                identity_kind = "CASH_BASKET"
                expiry = ""
                option_type = None
                strike = ""
            else:
                raise ValueError(f"AUTHORITATIVE_INSTRUMENT_IDENTITY_TYPE_REQUIRED:{strategy_id}:{lot.instrument_id}")
            key = (identity_kind, identity.instrument_id, expiry, option_type, strike, str(lot.position_role), lot.side)
            aggregated[key] += int(lot.remaining_quantity)
            identities[key] = identity
            roles[key] = str(lot.position_role)
            sides[key] = lot.side

        # Filled close quantities are already reflected in PositionLots. Reserve only
        # the remaining quantity of a still-working close order to prevent duplicate
        # close plans from overselling the same owned lots.
        for client_order_id, (pending_plan, pending_leg, _pending_command) in tuple(
            getattr(self, "pending_legs", {}).items()
        ):
            if pending_plan.group_id != selected_group_id or pending_plan.strategy_id != strategy_id:
                continue
            pending_side = str(getattr(pending_leg, "side", "") or "").upper()
            if pending_side not in {"BUY", "SELL"}:
                raise ValueError("PENDING_CLOSE_ORDER_SIDE_REQUIRED")
            pending_identity = self.identity_for_leg(pending_plan, pending_leg)
            pending_role = str(getattr(pending_leg, "position_role", None) or "NONE")
            lot_side = "BUY" if pending_side == "SELL" else "SELL"
            matching_keys = [
                key for key in aggregated
                if key[1] == pending_identity.instrument_id
                and key[5] == pending_role
                and key[6] == lot_side
            ]
            if not matching_keys:
                continue
            if len(matching_keys) != 1:
                raise ValueError("PENDING_CLOSE_ORDER_POSITION_SCOPE_AMBIGUOUS")
            reports = [
                report for report in getattr(self, "groups", {}).get(selected_group_id, ())
                if str(getattr(report, "client_order_id", "")) == str(client_order_id)
            ]
            if len(reports) != 1:
                raise ValueError("PENDING_CLOSE_ORDER_RECONCILIATION_REQUIRED")
            report = reports[0]
            status = str(getattr(getattr(report, "status", ""), "value", getattr(report, "status", ""))).strip().upper()
            if (
                status not in {"NEW", "PARTIALLY_FILLED"}
                or getattr(report, "group_id", selected_group_id) not in {None, selected_group_id}
                or getattr(report, "leg_id", pending_leg.leg_id) not in {None, pending_leg.leg_id}
            ):
                raise ValueError("PENDING_CLOSE_ORDER_RECONCILIATION_REQUIRED")
            remaining = getattr(report, "remaining_quantity", None)
            if isinstance(remaining, bool) or not isinstance(remaining, int) or remaining <= 0:
                raise ValueError("PENDING_CLOSE_ORDER_REMAINING_QUANTITY_INVALID")
            key = matching_keys[0]
            if remaining > aggregated[key]:
                raise ValueError("PENDING_CLOSE_ORDER_EXCEEDS_OPEN_LOT_QUANTITY")
            aggregated[key] -= remaining

        for key in tuple(aggregated):
            if aggregated[key] == 0:
                aggregated.pop(key)
                identities.pop(key, None)
                roles.pop(key, None)
                sides.pop(key, None)

        if not aggregated:
            raise ValueError(f"PENDING_CLOSE_COVERS_ALL_OPEN_LOTS:{strategy_id}:{selected_group_id}")

        legs = []
        for key in sorted(aggregated, key=lambda item: tuple(str(part) for part in item)):
            identity = identities[key]
            digest = sha256("|".join(str(part) for part in key).encode("utf-8")).hexdigest()[:12]
            close_side = "SELL" if sides[key] == "BUY" else "BUY"
            leg_id = f"{leg_id_prefix}-{digest}" if leg_id_prefix else f"close-{digest}"
            # Each close request advances one confirmed contract per instrument.
            # Rebuild after terminal fill/reconciliation to close the next contract.
            legs.append(ExecutionLeg(
                leg_id=leg_id, side=close_side, quantity=aggregated[key],
                option_type=getattr(identity, "option_type", None),
                strike=getattr(identity, "strike", None),
                position_role=roles[key], instrument_identity=identity,
            ))
        if not legs:
            raise ValueError(f"PENDING_CLOSE_ORDER_RECONCILIATION_REQUIRED:{strategy_id}:{selected_group_id}")
        return MultiLegExecutionPlan(
            group_id=next(iter(group_ids)), strategy_id=strategy_id,
            purpose=purpose, legs=tuple(legs),
        )

    @staticmethod
    def _is_sha256(value: Any) -> bool:
        text = str(value or "").strip().lower()
        return len(text) == 64 and all(ch in "0123456789abcdef" for ch in text)

    @classmethod
    def _valid_monthly_expiry_provenance(cls, identity: Any) -> bool:
        source = str(getattr(identity, "expiry_source", "") or "").strip().upper()
        endpoint = str(getattr(identity, "expiry_endpoint", "") or "")
        tr_id = str(getattr(identity, "expiry_tr_id", "") or "")
        if source == "KIS_REST:FUTS_LAST_TR_DATE":
            return (
                cls._is_sha256(getattr(identity, "expiry_response_sha256", None))
                and endpoint == "/uapi/domestic-futureoption/v1/quotations/inquire-price"
                and tr_id == "FHMIF10000000"
                and bool(getattr(identity, "expiry_observed_at", None))
            )
        if source == "KIS_OFFICIAL_PRODUCT_SPEC:MONTHLY_SECOND_THURSDAY":
            return (
                endpoint == "https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp"
                and tr_id == "KIS_PRODUCT_GUIDE_MONTHLY_OPTION_EXPIRY"
            )
        if source == "KIS_OFFICIAL_INDEX_MASTER:EXACT_DATE":
            return (
                endpoint == "https://new.real.download.dws.co.kr/common/master/fo_idx_code_mts.mst.zip"
                and tr_id == "KIS_MST_EXACT_EXPIRY"
            )
        return False

    def get_group_plan(self, group_id: str) -> MultiLegExecutionPlan | None:
        """Read the authoritative execution plan retained for a group."""
        return self._group_plans.get(str(group_id))

    def group_plans_for_strategy(self, strategy_id: str) -> tuple[MultiLegExecutionPlan, ...]:
        return tuple(plan for plan in self._group_plans.values()
                     if plan.strategy_id == strategy_id)

    def block_track2_entry_progress(self, group_id: str, reason: str) -> None:
        """Fail closed against further sequential entry after U16 group failure."""
        if not str(group_id).strip() or not str(reason).strip():
            raise ValueError("TRACK2_ENTRY_PROGRESS_BLOCK_IDENTITY_REQUIRED")
        blocked = getattr(self, "_track2_entry_progress_disabled_groups", None)
        if blocked is None:
            blocked = set()
            self._track2_entry_progress_disabled_groups = blocked
        blocked.add(str(group_id))
        reasons = getattr(self, "_track2_entry_progress_block_reasons", None)
        if reasons is None:
            reasons = {}
            self._track2_entry_progress_block_reasons = reasons
        reasons[str(group_id)] = str(reason)

    def identity_for_leg(self, plan: MultiLegExecutionPlan, leg) -> OptionInstrumentIdentity | FuturesInstrumentIdentity | SyntheticCashBasketIdentity:
        stored_identity = getattr(leg, "instrument_identity", None)
        if stored_identity is not None:
            if not stored_identity.instrument_id:
                raise ValueError("MULTI_LEG_STORED_INSTRUMENT_IDENTITY_INVALID")
            # Some S4 pending futures legs are carried through the generic stored
            # option-identity container. Normalize only the exact synthetic MINI
            # futures shape; never reinterpret a real option identity.
            if (
                isinstance(stored_identity, OptionInstrumentIdentity)
                and plan.strategy_id == "track4_gamma_scalping"
                and str(getattr(leg, "leg_id", "")).startswith("futures-")
                and stored_identity.option_type is None
                and stored_identity.strike is None
                and not stored_identity.expiry
                and stored_identity.instrument_id.endswith("_FUTURES")
                and stored_identity.contract_multiplier is not None
                and Decimal(str(stored_identity.contract_multiplier))
                    == KRXFuturesContractSpecSource.get(FuturesProductType.MINI).contract_multiplier
                and stored_identity.identity_source == "SYNTHETIC:high-speed-market-model-v2"
            ):
                stored_identity = FuturesInstrumentIdentity(
                    instrument_id=stored_identity.instrument_id,
                    symbol=stored_identity.symbol,
                    product_type=FuturesProductType.MINI,
                    contract_multiplier=Decimal(str(stored_identity.contract_multiplier)),
                    identity_source=stored_identity.identity_source,
                )
            if isinstance(stored_identity, OptionInstrumentIdentity):
                if stored_identity.option_type not in {"CALL", "PUT"} or stored_identity.strike is None or not stored_identity.expiry:
                    raise ValueError(
                        "MULTI_LEG_STORED_OPTION_IDENTITY_INVALID:"
                        f"strategy={plan.strategy_id};group={plan.group_id};leg={getattr(leg, 'leg_id', None)};"
                        f"instrument={stored_identity.instrument_id};option_type={stored_identity.option_type};"
                        f"strike={stored_identity.strike};expiry={stored_identity.expiry};"
                        f"multiplier={stored_identity.contract_multiplier}"
                    )
                leg_option_type = str(getattr(leg, "option_type", "") or "").upper()
                leg_strike = getattr(leg, "strike", None)
                if (
                    leg_option_type != stored_identity.option_type
                    or leg_strike is None
                    or Decimal(str(leg_strike)) != Decimal(str(stored_identity.strike))
                ):
                    raise ValueError("MULTI_LEG_STORED_OPTION_IDENTITY_LEG_MISMATCH")
                if (plan.strategy_id == "track2_asymmetric_trap"
                        and getattr(self, "validation_only_track2_identity_validator", None) is not None):
                    if not getattr(self, "validation_only_track2_identity_validator")(plan, stored_identity, self.option_master.get_contract_identity(stored_identity.instrument_id)):
                        raise ValueError("TRACK2_VALIDATION_ONLY_SYNTHETIC_IDENTITY_NOT_MANIFEST_BOUND")
                elif plan.strategy_id == "track2_asymmetric_trap":
                    master_identity = (
                        self.option_master.get_contract_identity(stored_identity.instrument_id)
                        if self.option_master is not None else None
                    )
                    if (
                        master_identity is None
                        or str(getattr(master_identity, "instrument_family", "") or "").upper() != "STANDARD"
                        or str(getattr(master_identity, "product_series", "") or "").upper() != "MONTHLY"
                        or not self._is_sha256(getattr(master_identity, "expiry_master_sha256", None))
                        or not self._is_sha256(getattr(master_identity, "master_sha256", None))
                        or str(master_identity.expiry_master_sha256).lower() != str(master_identity.master_sha256).lower()
                        or not self._valid_monthly_expiry_provenance(master_identity)
                        or stored_identity.contract_multiplier is None
                        or Decimal(str(stored_identity.contract_multiplier)) <= 0
                        or not getattr(master_identity, "expiry", None)
                        or master_identity.strike is None
                        or str(master_identity.expiry).replace("-", "")[:8] != stored_identity.expiry.replace("-", "")[:8]
                        or str(master_identity.option_type).upper() != stored_identity.option_type
                        or Decimal(str(master_identity.strike)) != Decimal(str(stored_identity.strike))
                        or master_identity.contract_multiplier is None
                        or Decimal(str(master_identity.contract_multiplier)) != KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER
                        or Decimal(str(stored_identity.contract_multiplier)) != KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER
                    ):
                        raise ValueError("TRACK2_STORED_IDENTITY_NOT_AUTHORITATIVE_MONTHLY_STANDARD")
            elif isinstance(stored_identity, FuturesInstrumentIdentity):
                if getattr(leg, "option_type", None) is not None or getattr(leg, "strike", None) is not None:
                    raise ValueError("MULTI_LEG_STORED_FUTURES_IDENTITY_LEG_MISMATCH")
                if plan.strategy_id == "track4_gamma_scalping":
                    mini_spec = KRXFuturesContractSpecSource.get(FuturesProductType.MINI)
                    product_type = str(
                        getattr(stored_identity.product_type, "value", stored_identity.product_type)
                    ).strip().upper()
                    if (
                        product_type != FuturesProductType.MINI.value
                        or Decimal(str(stored_identity.contract_multiplier)) != mini_spec.contract_multiplier
                    ):
                        raise ValueError("TRACK4_MINI_FUTURES_IDENTITY_REQUIRED")
            elif isinstance(stored_identity, SyntheticCashBasketIdentity):
                if (
                    plan.strategy_id != "Strategy_3_StatArb"
                    or plan.purpose not in {"TRACK3_SYNTHETIC_VALIDATION_ONLY", "CLOSE_STAT_ARB"}
                    or not str(stored_identity.identity_source or "").startswith("SYNTHETIC:")
                    or getattr(leg, "option_type", None) is not None
                    or getattr(leg, "strike", None) is not None
                ):
                    raise ValueError("TRACK3_SYNTHETIC_CASH_BASKET_RUNTIME_SCOPE_REQUIRED")
            else:
                raise ValueError("MULTI_LEG_STORED_INSTRUMENT_IDENTITY_TYPE_INVALID")
            return stored_identity
        if leg.option_type is None and plan.strategy_id in {"Strategy_3_StatArb", "track5_gap_divergence"}:
            return require_futures_identity(self.futures_identity_source)
        if leg.option_type not in {"CALL", "PUT"} or leg.strike is None:
            raise ValueError("MULTI_LEG_OPTION_IDENTITY_REQUIRED")
        if self.option_master is None:
            raise ValueError("MULTI_LEG_OPTION_MASTER_REQUIRED")
        current_tick = getattr(self.bundle.market, "last_tick", None)
        authoritative_expiry = ""
        raw_tick_expiry = str(getattr(current_tick, "expiry", "") or "").strip()
        if raw_tick_expiry:
            try:
                authoritative_expiry = require_exact_option_expiry(raw_tick_expiry)
            except CanonicalOptionExpiryError:
                authoritative_expiry = ""
        if not authoritative_expiry and self.option_expiry_source is not None and current_tick is not None:
            observed_symbol = str(getattr(current_tick, "symbol", "") or "").strip()
            if observed_symbol:
                resolved_expiry = self.option_expiry_source.resolve_expiry(observed_symbol)
                if resolved_expiry is not None:
                    try:
                        authoritative_expiry = require_exact_option_expiry(resolved_expiry)
                    except CanonicalOptionExpiryError:
                        authoritative_expiry = ""
        # Quotes are not an authoritative contract-master source; never infer expiry from them.
        if not authoritative_expiry:
            raise ValueError("MULTI_LEG_AUTHORITATIVE_OPTION_EXPIRY_REQUIRED")
        if plan.strategy_id == "track7_volatility_skew_weekly_insurance":
            # Track7's input provider selects an expiry-specific Standard weekly
            # contract. Resolve the same product series here; an equal strike in
            # the monthly chain is not an interchangeable execution identity.
            weekly_candidates = tuple(
                candidate for candidate in self.option_master.list_contract_identities()
                if str(candidate.expiry).replace("-", "")[:8] == authoritative_expiry.replace("-", "")[:8]
                and str(candidate.option_type).upper() == str(leg.option_type).upper()
                and candidate.strike is not None
                and Decimal(str(candidate.strike)) == Decimal(str(leg.strike))
                and str(getattr(candidate, "product_series", "")).upper()
                in {"MONDAY_WEEKLY", "THURSDAY_WEEKLY"}
                and str(getattr(candidate, "instrument_family", "")).upper() == "STANDARD"
                and (
                    self.validation_order_gate is None
                    or str(getattr(candidate, "shrn_iscd", "")).startswith("SYNTHETIC_CONTRACT:")
                )
            )
            if len(weekly_candidates) != 1:
                raise ValueError("TRACK7_WEEKLY_OPTION_IDENTITY_NOT_FOUND_OR_AMBIGUOUS")
            identity = weekly_candidates[0]
        elif self.validation_order_gate is not None:
            # Validation-only adapters may use only identities materialized from
            # the manifest-adapted dataset; never invoke the synthetic fallback.
            identity = next((
                candidate for candidate in self.option_master.list_contract_identities()
                if str(candidate.expiry).replace("-", "")[:8] == authoritative_expiry.replace("-", "")[:8]
                and str(candidate.option_type).upper() == str(leg.option_type).upper()
                and candidate.strike is not None
                and Decimal(str(candidate.strike)) == Decimal(str(leg.strike))
                and str(getattr(candidate, "shrn_iscd", "")).startswith("SYNTHETIC_CONTRACT:")
            ), None)
        else:
            identity = self.option_master.find_contract_identity(
                authoritative_expiry, leg.option_type, Decimal(str(leg.strike))
            )
        if identity is None or not identity.shrn_iscd:
            raise ValueError("MULTI_LEG_AUTHORITATIVE_OPTION_IDENTITY_NOT_FOUND")
        return OptionInstrumentIdentity(
            instrument_id=identity.shrn_iscd,
            symbol=identity.shrn_iscd,
            expiry=identity.expiry.replace("-", "")[:8],
            option_type=identity.option_type,
            strike=identity.strike,
            contract_multiplier=Decimal(str(identity.contract_multiplier)),
            identity_source="OPTION_MASTER",
        )

    @staticmethod
    def _client_order_id(plan: MultiLegExecutionPlan, leg: Any, identity: Any) -> str:
        intent_parts = (
            plan.group_id, plan.strategy_id, leg.leg_id, identity.instrument_id,
            str(leg.side).upper(), str(int(leg.quantity)), str(leg.position_role),
        )
        if getattr(plan, "attempt_id", None):
            intent_parts += (str(plan.attempt_id),)
        intent = "|".join(intent_parts)
        digest = sha256(intent.encode("utf-8")).hexdigest()[:12]
        return f"{plan.group_id}-{leg.leg_id}-{digest}"

    @staticmethod
    def _execution_fill_reports(report: ExecutionReport) -> tuple[ExecutionReport, ...]:
        fills = tuple(getattr(report, "execution_fills", ()) or ())
        if not fills:
            if report.filled_quantity <= 0:
                return ()
            if not report.execution_id or report.execution_timestamp is None:
                raise RuntimeError("MULTI_LEG_POSITION_PROVENANCE_EXECUTION_REQUIRED")
            if report.fee is None or report.execution_price is None:
                raise RuntimeError("MULTI_LEG_FEE_PROVENANCE_EXECUTION_REQUIRED")
            return (report,)

        if any(
            not fill.execution_id or fill.filled_quantity <= 0
            or fill.execution_price is None or fill.execution_price <= 0
            or fill.execution_timestamp is None or fill.fee is None or fill.fee < 0
            for fill in fills
        ):
            raise RuntimeError("MULTI_LEG_EXECUTION_FILL_EVENT_INVALID")
        execution_ids = [fill.execution_id for fill in fills]
        if len(execution_ids) != len(set(execution_ids)):
            raise RuntimeError("MULTI_LEG_EXECUTION_FILL_ID_DUPLICATE")
        if sum(fill.filled_quantity for fill in fills) != report.filled_quantity:
            raise RuntimeError("MULTI_LEG_EXECUTION_FILL_TOTAL_MISMATCH")
        return tuple(
            replace(
                report,
                execution_id=fill.execution_id,
                filled_quantity=fill.filled_quantity,
                execution_price=fill.execution_price,
                execution_timestamp=fill.execution_timestamp,
                fee=fill.fee,
                execution_fills=(),
            )
            for fill in fills
        )

    def _apply_reconciled_execution(
        self, *, plan: MultiLegExecutionPlan, leg: Any, identity: Any,
        broker_command: BrokerOrderCommand | None, report: ExecutionReport,
    ) -> None:
        if report.client_order_id != broker_command.client_order_id:
            raise RuntimeError("MULTI_LEG_EXECUTION_ORDER_LINEAGE_MISMATCH")
        if getattr(broker_command, "group_id", None) is not None and broker_command.group_id != plan.group_id:
            raise RuntimeError("MULTI_LEG_EXECUTION_COMMAND_GROUP_LINEAGE_MISMATCH")
        if getattr(broker_command, "leg_id", None) is not None and broker_command.leg_id != leg.leg_id:
            raise RuntimeError("MULTI_LEG_EXECUTION_COMMAND_LEG_LINEAGE_MISMATCH")
        if report.group_id is not None and report.group_id != plan.group_id:
            raise RuntimeError("MULTI_LEG_EXECUTION_GROUP_LINEAGE_MISMATCH")
        if report.leg_id is not None and report.leg_id != leg.leg_id:
            raise RuntimeError("MULTI_LEG_EXECUTION_LEG_LINEAGE_MISMATCH")

        fill_reports = self._execution_fill_reports(report)
        if (fill_reports
                and plan.strategy_id == "track9_event_overnight_insurance"
                and str(plan.purpose or "").upper() == "OVERNIGHT_INSURANCE"
                and str(leg.side).upper() == "BUY"):
            group_plan = getattr(self, "_group_plans", {}).get(plan.group_id, plan)
            target_leg = next(
                (item for item in group_plan.legs if item.leg_id == leg.leg_id), None,
            )
            if target_leg is None:
                raise RuntimeError("MULTI_LEG_EXECUTION_LEG_OVERFILL_RECONCILIATION_REQUIRED")
            leg_reports = tuple(
                prior
                for prior in getattr(self, "groups", {}).get(plan.group_id, ())
                if prior.leg_id == leg.leg_id
            ) + (report,)
            canonical_fill_ids = {
                str(getattr(fill, "execution_id", "") or "")
                for item in leg_reports
                for fill in tuple(getattr(item, "execution_fills", ()) or ())
                if getattr(fill, "execution_id", None)
            }
            orders_with_fill_events = {
                str(getattr(item, "client_order_id", "") or "")
                for item in leg_reports
                if tuple(getattr(item, "execution_fills", ()) or ())
            }
            unique_fill_quantities: dict[str, int] = {}
            cumulative_quantities: dict[str, int] = {}
            for index, item in enumerate(leg_reports):
                fills = tuple(getattr(item, "execution_fills", ()) or ())
                if fills:
                    for fill in fills:
                        execution_id = str(getattr(fill, "execution_id", "") or "")
                        quantity = int(getattr(
                            fill, "filled_quantity", getattr(fill, "quantity", 0),
                        ) or 0)
                        if execution_id and quantity > 0:
                            unique_fill_quantities.setdefault(execution_id, quantity)
                    continue
                execution_id = str(getattr(item, "execution_id", "") or "")
                if execution_id:
                    if execution_id not in canonical_fill_ids:
                        unique_fill_quantities.setdefault(
                            execution_id, int(getattr(item, "filled_quantity", 0) or 0),
                        )
                    continue
                client_order_id = str(getattr(item, "client_order_id", "") or "")
                if client_order_id in orders_with_fill_events:
                    continue
                order_key = client_order_id or f"__report_{index}"
                cumulative_quantities[order_key] = max(
                    cumulative_quantities.get(order_key, 0),
                    int(getattr(item, "filled_quantity", 0) or 0),
                )
            total_filled = sum(unique_fill_quantities.values()) + sum(cumulative_quantities.values())
            if total_filled > int(target_leg.quantity):
                raise RuntimeError("MULTI_LEG_EXECUTION_LEG_OVERFILL_RECONCILIATION_REQUIRED")
        if not fill_reports:
            self.provenance[report.client_order_id] = {
                "strategy_id": plan.strategy_id, "group_id": plan.group_id,
                "leg_id": leg.leg_id, "client_order_id": report.client_order_id,
                "execution_id": "", "instrument_id": identity.instrument_id,
                "symbol": identity.symbol, "expiry": getattr(identity, "expiry", "") or "",
                "option_type": getattr(identity, "option_type", "") or "",
                "strike": str(getattr(identity, "strike", "") or ""),
                "contract_multiplier": str(identity.contract_multiplier),
                "identity_source": identity.identity_source or "",
            }
            self._persist_s9_execution_projection(
                plan=plan, leg=leg, identity=identity, broker_command=broker_command, report=report
            )
            return

        # Validate every fill ID against the applied ledger before mutating any
        # fill in this report. Otherwise an earlier new fill can be committed
        # before a later fill in the same report raises an ID conflict.
        for fill_report in fill_reports:
            execution_id = fill_report.execution_id
            fingerprint = (
                fill_report.client_order_id, identity.instrument_id, leg.side,
                fill_report.filled_quantity, fill_report.execution_price,
                fill_report.execution_timestamp, fill_report.fee,
                fill_report.group_id, fill_report.leg_id,
                identity.contract_multiplier, identity.identity_source or "",
            )
            prior_fingerprint = self._applied_execution_fingerprints.get(execution_id)
            if prior_fingerprint is not None and prior_fingerprint != fingerprint:
                raise RuntimeError("MULTI_LEG_EXECUTION_ID_CONFLICT_RECONCILIATION_REQUIRED")

        from environments.virtual.position.virtual_position_aggregate import (
            VirtualPositionAggregate,
        )
        from environments.virtual.position.virtual_position_fill_adapter import (
            VirtualPositionFillAdapter,
        )
        leg_position = self.leg_positions.get(identity.instrument_id)
        if leg_position is None:
            leg_position = VirtualPositionAggregate(instrument_id=identity.instrument_id)

        # Prepare and validate every new fill in the report before publishing any
        # sibling projection. A conflict in a later fill must not leave earlier
        # fills from the same broker report partially committed.
        prepared = []
        for fill_report in fill_reports:
            execution_id = fill_report.execution_id
            fingerprint = (
                fill_report.client_order_id, identity.instrument_id, leg.side,
                fill_report.filled_quantity, fill_report.execution_price,
                fill_report.execution_timestamp, fill_report.fee,
                fill_report.group_id, fill_report.leg_id,
                identity.contract_multiplier, identity.identity_source or "",
            )
            prior_fingerprint = self._applied_execution_fingerprints.get(execution_id)
            lot = PositionLotProvenance(
                run_id=self.run_id, instrument_id=identity.instrument_id,
                strategy_id=plan.strategy_id, group_id=plan.group_id,
                leg_id=leg.leg_id, client_order_id=fill_report.client_order_id,
                execution_id=execution_id, side=leg.side,
                opened_quantity=fill_report.filled_quantity,
                remaining_quantity=fill_report.filled_quantity,
                execution_timestamp=fill_report.execution_timestamp,
                instrument_identity=identity,
                contract_multiplier=identity.contract_multiplier,
                identity_source=identity.identity_source or "",
                position_role=PositionRole(leg.position_role),
            )
            fee_record = Track9FeeRecord(
                run_id=self.run_id, strategy_id=plan.strategy_id,
                group_id=plan.group_id, leg_id=leg.leg_id,
                client_order_id=fill_report.client_order_id,
                execution_id=execution_id, instrument_id=identity.instrument_id,
                fee_amount=fill_report.fee,
                executed_quantity=fill_report.filled_quantity,
                executed_price=fill_report.execution_price,
                executed_at=fill_report.execution_timestamp,
                source="VSSF:CanonicalExecutionReport.fee",
            )
            stored_lot_fingerprint = self.position_lot_store._executions.get(execution_id)
            stored_fee_record = self.fee_ledger._records.get(execution_id)
            if prior_fingerprint is None:
                # Preserve the specific duplicate-payload conflict errors, then
                # reject an otherwise-identical ledger row whose Bridge index
                # is absent: its aggregate may already have been applied.
                self.position_lot_store.validate_execution(lot)
                self.fee_ledger.validate_record(fee_record)
                if stored_lot_fingerprint is not None or stored_fee_record is not None:
                    raise RuntimeError("MULTI_LEG_EXECUTION_PROJECTION_DIVERGENCE_RECONCILIATION_REQUIRED")
            else:
                if prior_fingerprint != fingerprint:
                    raise RuntimeError("MULTI_LEG_EXECUTION_ID_CONFLICT_RECONCILIATION_REQUIRED")
                stored_execution_metadata = self.execution_legs.get(execution_id)
                stored_provenance = self.provenance.get(execution_id)
                stored_lot_core = (
                    stored_lot_fingerprint[0], stored_lot_fingerprint[1],
                    stored_lot_fingerprint[2], stored_lot_fingerprint[3],
                    stored_lot_fingerprint[4], stored_lot_fingerprint[8],
                ) if stored_lot_fingerprint is not None else None
                expected_lot_core = (
                    lot.run_id, lot.instrument_id, lot.side, lot.opened_quantity,
                    lot.execution_timestamp, lot.client_order_id,
                )
                expected_fee_record = (
                    replace(
                        fee_record,
                        strategy_id=stored_fee_record.strategy_id,
                        group_id=stored_fee_record.group_id,
                        leg_id=stored_fee_record.leg_id,
                    ) if stored_fee_record is not None else None
                )
                stored_role = (
                    getattr(stored_lot_fingerprint[9], "value", stored_lot_fingerprint[9])
                    if stored_lot_fingerprint is not None else None
                )
                if (
                    stored_lot_fingerprint is None
                    or stored_fee_record is None
                    or stored_lot_core != expected_lot_core
                    or stored_fee_record != expected_fee_record
                    or stored_lot_fingerprint[5] != stored_fee_record.strategy_id
                    or stored_lot_fingerprint[6] != stored_fee_record.group_id
                    or stored_lot_fingerprint[7] != stored_fee_record.leg_id
                    or stored_lot_fingerprint[8] != stored_fee_record.client_order_id
                    or stored_execution_metadata is None
                    or stored_provenance is None
                    or stored_execution_metadata.get("strategy_id") != stored_fee_record.strategy_id
                    or stored_execution_metadata.get("side") != stored_lot_fingerprint[2]
                    or stored_execution_metadata.get("position_role") != stored_role
                    or stored_provenance.get("strategy_id") != stored_fee_record.strategy_id
                    or stored_provenance.get("group_id") != stored_fee_record.group_id
                    or stored_provenance.get("leg_id") != stored_fee_record.leg_id
                    or stored_provenance.get("client_order_id") != stored_fee_record.client_order_id
                    or stored_provenance.get("execution_id") != execution_id
                    or stored_provenance.get("instrument_id") != identity.instrument_id
                ):
                    raise RuntimeError("MULTI_LEG_EXECUTION_PROJECTION_DIVERGENCE_RECONCILIATION_REQUIRED")
                continue

            # Apply to a private candidate in event order; no shared projection
            # changes until every fill and every derived aggregate has validated.
            candidate_position = replace(leg_position)
            VirtualPositionFillAdapter(candidate_position).apply(broker_command, fill_report)
            execution_metadata = {
                "strategy_id": plan.strategy_id, "side": leg.side,
                "position_role": leg.position_role,
                "asset_type": (
                    "OPTION" if isinstance(identity, OptionInstrumentIdentity)
                    else "CASH_BASKET" if isinstance(identity, SyntheticCashBasketIdentity)
                    else "FUTURES"
                ),
                "option_type": getattr(identity, "option_type", None),
                "contract_multiplier": identity.contract_multiplier,
            }
            provenance_metadata = {
                "strategy_id": plan.strategy_id, "group_id": plan.group_id,
                "leg_id": leg.leg_id, "client_order_id": fill_report.client_order_id,
                "execution_id": execution_id, "instrument_id": identity.instrument_id,
                "symbol": identity.symbol, "expiry": getattr(identity, "expiry", "") or "",
                "option_type": getattr(identity, "option_type", "") or "",
                "strike": str(getattr(identity, "strike", "") or ""),
                "contract_multiplier": str(identity.contract_multiplier),
                "identity_source": identity.identity_source or "",
            }
            prepared.append((lot, fee_record, execution_id, fingerprint,
                             execution_metadata, provenance_metadata, candidate_position))
            leg_position = candidate_position

        if not prepared:
            self._persist_s9_execution_projection(
                plan=plan, leg=leg, identity=identity, broker_command=broker_command, report=report
            )
            return

        # Each fill keeps its existing independent commit/replay boundary, but
        # all fill identities and both ledger validations have already completed
        # above. A conflict in a later fill therefore cannot partially apply an
        # earlier fill from this same canonical report.
        for (lot, fee_record, execution_id, fingerprint,
             execution_metadata, provenance_metadata, candidate_position) in prepared:
            missing = object()
            publication = (
                (self.leg_positions, identity.instrument_id, self.leg_positions.get(identity.instrument_id, missing), candidate_position),
                (self._applied_execution_fingerprints, execution_id, self._applied_execution_fingerprints.get(execution_id, missing), fingerprint),
                (self.execution_legs, execution_id, self.execution_legs.get(execution_id, missing), execution_metadata),
                (self.provenance, execution_id, self.provenance.get(execution_id, missing), provenance_metadata),
            )
            lot_store_before = (
                dict(self.position_lot_store._lots),
                list(self.position_lot_store._history),
                list(self.position_lot_store._close_events),
                dict(self.position_lot_store._executions),
            )
            fee_records_before = dict(self.fee_ledger._records)
            try:
                self.position_lot_store.apply_execution(lot)
                self.fee_ledger.record(fee_record)
                for mapping, key, _previous, value in publication:
                    mapping[key] = value
            except Exception:
                self.position_lot_store._lots = lot_store_before[0]
                self.position_lot_store._history = lot_store_before[1]
                self.position_lot_store._close_events = lot_store_before[2]
                self.position_lot_store._executions = lot_store_before[3]
                self.fee_ledger._records = fee_records_before
                for mapping, key, previous, _value in reversed(publication):
                    if previous is missing:
                        mapping.pop(key, None)
                    else:
                        mapping[key] = previous
                raise
        self._persist_s9_execution_projection(
            plan=plan, leg=leg, identity=identity, broker_command=broker_command, report=report
        )

    def _claim_group_strategy_identity(self, plan: MultiLegExecutionPlan) -> None:
        """Prevent one run-local group key from mixing multiple strategies."""
        group_id = str(plan.group_id)
        strategy_id = str(plan.strategy_id)
        owners = getattr(self, "_group_strategy_by_id", None)
        if not isinstance(owners, dict):
            owners = {}
            self._group_strategy_by_id = owners
        prior_strategy_ids = []
        mapped_strategy_id = owners.get(group_id)
        if mapped_strategy_id is not None:
            prior_strategy_ids.append(str(mapped_strategy_id))
        prior_plan = getattr(self, "_group_plans", {}).get(group_id)
        planned_strategy_id = getattr(prior_plan, "strategy_id", None)
        if planned_strategy_id is not None:
            prior_strategy_ids.append(str(planned_strategy_id))
        registry = getattr(self, "position_groups", None)
        prior_group = registry.all().get(group_id) if registry is not None else None
        registered_strategy_id = getattr(prior_group, "strategy_id", None)
        if registered_strategy_id is not None:
            prior_strategy_ids.append(str(registered_strategy_id))
        if any(prior_id != strategy_id for prior_id in prior_strategy_ids):
            raise RuntimeError("MULTI_LEG_GROUP_ID_STRATEGY_COLLISION_RECONCILIATION_REQUIRED")
        owners.setdefault(group_id, strategy_id)

    def execute(
        self,
        plan: MultiLegExecutionPlan,
        *,
        price: Decimal | None = None,
        group_plan: MultiLegExecutionPlan | None = None,
        reconciled_reports: dict[str, ExecutionReport] | None = None,
        reconciled_commands: dict[str, BrokerOrderCommand] | None = None,
    ) -> MultiLegExecutionResult:
        self._claim_group_strategy_identity(plan)
        if group_plan is None:
            group_plan = plan
            if (plan.strategy_id == "track9_event_overnight_insurance" and str(plan.purpose or "").upper() == "OVERNIGHT_INSURANCE"):
                self._group_plans[plan.group_id] = plan
            is_group_entry = (
                (plan.strategy_id == "track8_macro_regime_monthly_strangle" and plan.purpose in {"MONTHLY_STRANGLE_ENTRY_CALL", "MONTHLY_STRANGLE_ENTRY_PUT"})
                or (plan.strategy_id == "track6_daily_tail_insurance" and plan.purpose == "DAILY_TAIL_INSURANCE_ENTRY")
                or (plan.strategy_id == "track7_volatility_skew_weekly_insurance" and plan.purpose in {"WEEKLY_INSURANCE_ENTRY", "WEEKLY_INSURANCE_ENTRY_PUT", "WEEKLY_INSURANCE_ENTRY_CALL"})
                or (plan.strategy_id == "track2_asymmetric_trap" and str(plan.purpose or "").upper() != "TRAP_CLOSE")
            )
            if is_group_entry:
                prior_group_plan = self._group_plans.get(plan.group_id)
                if prior_group_plan is not None:
                    merged_legs = {leg.leg_id: leg for leg in prior_group_plan.legs}
                    merged_legs.update({leg.leg_id: leg for leg in plan.legs})
                    group_plan = replace(plan, legs=tuple(merged_legs.values()))
                self._group_plans[plan.group_id] = group_plan
                if prior_group_plan is not None:
                    merged_legs = {leg.leg_id: leg for leg in prior_group_plan.legs}
                    merged_legs.update({leg.leg_id: leg for leg in plan.legs})
                    group_plan = replace(plan, legs=tuple(merged_legs.values()))
                else:
                    group_plan = plan
                self._group_plans[plan.group_id] = group_plan
        reconciled_reports = dict(reconciled_reports or {})
        reconciled_commands = dict(reconciled_commands or {})
        if group_plan.group_id != plan.group_id or group_plan.strategy_id != plan.strategy_id:
            raise ValueError("MULTI_LEG_GROUP_PLAN_MISMATCH")
        if not plan.legs:
            raise ValueError("MULTI_LEG_PLAN_EMPTY")
        reports: list[ExecutionReport] = []
        approved = routed = filled = 0
        pending_legs = 0
        account = self.bundle.account.snapshot()
        position = self.bundle.position
        vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
        realized_before = Decimal(str(vssf.account.realized_pnl))

        # Resolve and validate every required leg before risk admission or submission.
        # A missing quote/identity on any leg blocks the whole group.
        prepared = []
        seen_leg_ids: set[str] = set()
        account_input = account_snapshot_to_risk_input(account)
        position_input = position_manager_to_risk_input(position)
        for leg in plan.legs:
            if not leg.leg_id or leg.leg_id in seen_leg_ids:
                raise ValueError("MULTI_LEG_UNIQUE_LEG_ID_REQUIRED")
            seen_leg_ids.add(leg.leg_id)
            if leg.side not in {"BUY", "SELL"} or int(leg.quantity) <= 0:
                raise ValueError("MULTI_LEG_SIDE_AND_POSITIVE_QUANTITY_REQUIRED")
            identity = self.identity_for_leg(plan, leg)
            # Persist the authoritative identity into the group plan at first
            # resolution. Pending orders may be reconciled on a later market tick
            # belonging to another expiry; re-resolving from that tick would bind
            # the pending leg to the wrong contract.
            group_plan_legs = []
            for group_leg in group_plan.legs:
                if group_leg.leg_id == leg.leg_id:
                    prior_identity = getattr(group_leg, "instrument_identity", None)
                    if prior_identity is not None and prior_identity != identity:
                        raise ValueError("MULTI_LEG_GROUP_LEG_IDENTITY_CONFLICT")
                    group_leg = replace(group_leg, instrument_identity=identity)
                group_plan_legs.append(group_leg)
            group_plan = replace(group_plan, legs=tuple(group_plan_legs))
            if plan.group_id in getattr(self, "_group_plans", {}):
                self._group_plans[plan.group_id] = group_plan
            client_order_id = self._client_order_id(plan, leg, identity)
            prior_intent = next((report for report in self.groups.get(group_plan.group_id, ())
                                 if report.client_order_id == client_order_id), None)
            if prior_intent is not None and client_order_id not in reconciled_reports:
                # Existing pending intents are observational unless an authoritative
                # broker query supplied a newer report for reconciliation.
                reports.append(prior_intent)
                continue
            if client_order_id in reconciled_commands:
                broker_command = reconciled_commands[client_order_id]
                canonical = self.command_context.build_command(broker_command)
                prepared.append((leg, identity, client_order_id, broker_command, canonical, Decimal("0"), Decimal("0")))
                continue
            is_futures = isinstance(identity, FuturesInstrumentIdentity)
            is_cash_basket = isinstance(identity, SyntheticCashBasketIdentity)
            quote = None
            if is_futures:
                futures_price = Decimal(str(getattr(self.bundle.market, "futures_price", "0")))
                if futures_price <= 0:
                    raise ValueError("MULTI_LEG_AUTHORITATIVE_FUTURES_QUOTE_REQUIRED")
                bid = ask = futures_price
                execution_reference = futures_price
            elif is_cash_basket:
                if plan.strategy_id != "Strategy_3_StatArb" or plan.purpose not in {"TRACK3_SYNTHETIC_VALIDATION_ONLY", "CLOSE_STAT_ARB"}:
                    raise ValueError("TRACK3_SYNTHETIC_CASH_BASKET_RUNTIME_SCOPE_REQUIRED")
                quote = getattr(self.bundle.market, "cash_basket_quotes_by_instrument_id", {}).get(identity.instrument_id)
                if (
                    not isinstance(quote, dict)
                    or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                    or str(quote.get("instrument_id", "")) != identity.instrument_id
                    or quote.get("unit_multiplier") is None
                    or Decimal(str(quote.get("unit_multiplier"))) != identity.unit_multiplier
                ):
                    raise ValueError("MULTI_LEG_SYNTHETIC_CASH_BASKET_QUOTE_REQUIRED")
                bid = Decimal(str(quote.get("bid", "0")))
                ask = Decimal(str(quote.get("ask", "0")))
                execution_reference = ask if leg.side == "BUY" else bid
                if bid <= 0 or ask < bid or execution_reference <= 0:
                    raise ValueError("MULTI_LEG_SYNTHETIC_CASH_BASKET_QUOTE_INVALID")
            else:
                option_quotes = getattr(self.bundle.market, "option_quotes", {})
                if str(identity.instrument_id).startswith("SYNTHETIC_CONTRACT:"):
                    quote = getattr(self.bundle.market, "option_quotes_by_instrument_id", {}).get(identity.instrument_id)
                    if (not isinstance(quote, dict) or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                            or str(quote.get("instrument_id", "")) != identity.instrument_id
                            or str(quote.get("option_type", "")).upper() != identity.option_type
                            or Decimal(str(quote.get("strike", "0"))) != Decimal(str(identity.strike))
                            or str(quote.get("expiry", "")).replace("-", "")[:8] != identity.expiry.replace("-", "")[:8]):
                        quote = None
                else:
                    quote_key = next((key for key in option_quotes if isinstance(key, tuple) and len(key) == 3
                        and str(key[0]).upper() == identity.option_type
                        and float(key[1]) == float(identity.strike)
                        and str(key[2]).replace("-", "")[:8] == identity.expiry.replace("-", "")[:8]), None)
                    quote = option_quotes.get(quote_key)
                authoritative = self.option_master.get_contract_identity(identity.instrument_id)
                if authoritative is None or authoritative.contract_multiplier is None:
                    raise ValueError("MULTI_LEG_AUTHORITATIVE_OPTION_MULTIPLIER_REQUIRED")
                if quote is None:
                    if client_order_id not in reconciled_reports:
                        raise ValueError("MULTI_LEG_GROUP_PREFLIGHT_QUOTE_REQUIRED")
                    # A previously accepted order is reconciled by client ID even
                    # when its latest quote is absent; no new order is submitted.
                    bid = ask = Decimal("0")
                    execution_reference = Decimal(str(leg.requested_price or "0"))
                else:
                    quote_multiplier = quote.get("contract_multiplier")
                    if quote_multiplier is None or Decimal(str(quote_multiplier)) != Decimal(str(authoritative.contract_multiplier)):
                        raise ValueError("MULTI_LEG_OPTION_CONTRACT_MULTIPLIER_MISMATCH")
                    bid = Decimal(str(quote.get("bid", "0")))
                    ask = Decimal(str(quote.get("ask", "0")))
                    execution_reference = ask if leg.side == "BUY" else bid
                    if bid <= 0 or ask <= 0 or ask < bid or execution_reference <= 0:
                        raise ValueError("MULTI_LEG_OPTION_QUOTE_INVALID")
            requested_price = Decimal(str(leg.requested_price)) if leg.requested_price is not None else execution_reference
            broker_command = BrokerOrderCommand(
                client_order_id=client_order_id, instrument_id=identity.instrument_id,
                side=leg.side, quantity=leg.quantity, order_type="LIMIT",
                allow_quantity_split=leg.quantity > effective_max_order_qty(),
                broker_symbol=identity.symbol, instrument_identity=identity,
                asset_type="FUTURES" if is_futures else "CASH_BASKET" if is_cash_basket else "OPTION", requested_price=requested_price,
                strategy_id=plan.strategy_id, order_purpose=plan.purpose or "MULTI_LEG",
                track_id=plan.strategy_id, tag_id=leg.leg_id, group_id=plan.group_id,
                leg_id=leg.leg_id, position_role=leg.position_role,
            )
            canonical = self.command_context.build_command(broker_command)
            if quote is not None:
                vssf.order_book.update_bid_ask(float(bid), float(ask), identity.instrument_id)
            prepared.append((leg, identity, client_order_id, broker_command, canonical, bid, ask))

        new_prepared = [item for item in prepared if item[2] not in reconciled_reports]
        if self.validation_order_gate is not None and new_prepared:
            try:
                self.validation_order_gate(plan, new_prepared)
            except ValueError as exc:
                # Validation-only policy denials are explicit group rejections, not
                # runtime crashes. No Risk/OMS/Router/Broker call is made for any leg.
                reason = str(exc)
                for leg, _identity, client_order_id, _command, _canonical, _bid, _ask in prepared:
                    reports.append(ExecutionReport(
                        client_order_id=client_order_id, broker_order_id=None, execution_id=None,
                        status="REJECTED", filled_quantity=0, remaining_quantity=int(leg.quantity),
                        execution_price=None, execution_timestamp=None, rejected_reason=reason,
                        group_id=plan.group_id, leg_id=leg.leg_id,
                    ))
                merged_reports = self._merge_group_reports(group_plan, reports)
                self.groups[group_plan.group_id] = list(merged_reports)
                result = MultiLegExecutionResult(
                    group_id=plan.group_id, strategy_id=plan.strategy_id,
                    planned_legs=len(group_plan.legs), approved_legs=0, routed_legs=0,
                    filled_legs=0, reports=merged_reports, group_complete=False,
                    pending_legs=0, position_flat=self._position_flat_for_result(group_plan),
                )
                if self.execution_result_callback is not None:
                    self.execution_result_callback(plan, result)
                return result

        # Preflight all legs against one account/position snapshot. No router call is
        # allowed until every leg and aggregate group margin have passed.
        evaluations = []
        for leg, identity, client_order_id, broker_command, canonical, _bid, _ask in prepared:
            if client_order_id in reconciled_reports:
                continue
            adapted = replace(
                CanonicalRiskCommandAdapter.from_command(canonical),
                allow_quantity_split=broker_command.allow_quantity_split,
            )
            admitted, _token, _reason = self.risk_gate.admit_order(adapted, account_input, position_input)
            evaluation = self.risk_gate.last_evaluation_result
            if evaluation is None:
                raise RuntimeError("MULTI_LEG_RISK_RESULT_UNAVAILABLE")
            dynamic_risk_result = self.risk_gate.last_dynamic_risk_result
            evaluations.append((leg, identity, client_order_id, broker_command, canonical, dynamic_risk_result, evaluation, admitted))
        failed = any(not admitted for *_rest, admitted in evaluations)
        dynamic_risk_results = [item[5] for item in evaluations if item[5] is not None]
        dynamic_risk_rejection = None
        if dynamic_risk_results and not failed:
            dynamic_entry_evaluations = [
                item for item in evaluations
                if str(getattr(item[0], "side", "")).upper() == "BUY"
            ]
            if len(dynamic_risk_results) != len(dynamic_entry_evaluations):
                dynamic_risk_rejection = "DYNAMIC_RISK_GROUP_LEG_RESULT_REQUIRED"
            else:
                group_stress_loss = 0
                for item in evaluations:
                    dynamic_result = item[5]
                    if dynamic_result is None:
                        continue
                    evaluation = item[6]
                    capacity = int(getattr(dynamic_result, "computed_contracts", 0) or 0)
                    estimated_stress = int(getattr(dynamic_result, "estimated_stress_loss_krw", 0) or 0)
                    approved_quantity = int(getattr(evaluation, "approved_qty", 0) or 0)
                    if (
                        capacity <= 0
                        or estimated_stress < 0
                        or estimated_stress % capacity != 0
                        or approved_quantity <= 0
                    ):
                        dynamic_risk_rejection = "DYNAMIC_RISK_GROUP_LEG_RESULT_INVALID"
                        break
                    per_contract_stress = estimated_stress // capacity
                    group_stress_loss += per_contract_stress * approved_quantity
                group_risk_budget = min(
                    int(getattr(result, "adjusted_risk_budget_krw", 0) or 0)
                    for result in dynamic_risk_results
                )
                if dynamic_risk_rejection is None and group_risk_budget <= 0:
                    dynamic_risk_rejection = "DYNAMIC_RISK_GROUP_BUDGET_INVALID"
                elif dynamic_risk_rejection is None and group_stress_loss > group_risk_budget:
                    dynamic_risk_rejection = "DYNAMIC_RISK_GROUP_STRESS_LOSS_EXCEEDS_BUDGET"
        total_required_margin = sum((evaluation.required_margin or Decimal("0") for *_, evaluation, _admitted in evaluations), Decimal("0"))
        config = self.risk_gate.engine.config
        total_balance = Decimal(str(account_input.total_balance))
        used_margin = Decimal(str(account_input.used_margin))
        free_margin = Decimal(str(account_input.free_margin))
        group_margin_ratio = (used_margin + total_required_margin) / total_balance if total_balance > 0 else Decimal("1")
        # Resolve freshness for every leg before any leg can reach the router.
        # Missing provider/evidence is a group-level rejection, never a partial submit.
        freshness_verdict_by_leg: dict[str, FreshnessVerdict] = {}
        freshness_rejection: str | None = None
        for leg, identity, _client_order_id, broker_command, _canonical, _dynamic_result, _evaluation, _admitted in evaluations:
            try:
                verdict = (
                    self.freshness_verdict_provider(plan, leg, identity, broker_command)
                    if self.freshness_verdict_provider is not None else None
                )
            except Exception as exc:
                verdict = None
                freshness_rejection = freshness_rejection or f"MARKET_DATA_FRESHNESS_PROVIDER_ERROR:{type(exc).__name__}"
            invalid_shape = None
            if verdict is not None:
                if not isinstance(verdict, FreshnessVerdict):
                    invalid_shape = type(verdict).__name__
                elif not isinstance(verdict.status, FreshnessStatus):
                    invalid_shape = "FreshnessVerdict.status"
                elif not isinstance(verdict.policy_version, str):
                    invalid_shape = "FreshnessVerdict.policy_version"
                elif verdict.source_instant is not None and not isinstance(verdict.source_instant, datetime):
                    invalid_shape = "FreshnessVerdict.source_instant"
                elif verdict.received_at is not None and not isinstance(verdict.received_at, datetime):
                    invalid_shape = "FreshnessVerdict.received_at"
                elif verdict.evidence_sha256 is not None and not isinstance(verdict.evidence_sha256, str):
                    invalid_shape = "FreshnessVerdict.evidence_sha256"
            if invalid_shape is not None:
                freshness_rejection = freshness_rejection or (
                    f"MARKET_DATA_FRESHNESS_VERDICT_INVALID:{invalid_shape}"
                )
                continue
            expected_symbol = str(broker_command.broker_symbol or broker_command.instrument_id or "").strip()
            if not admits_freshness_verdict_for_identity(
                verdict, expected_instrument_id=broker_command.instrument_id,
                expected_symbol=expected_symbol,
            ):
                if freshness_rejection is None:
                    if verdict is None or not permits_risk_increasing_order(verdict):
                        freshness_rejection = "MARKET_DATA_FRESHNESS_VERDICT_REQUIRED" if verdict is None else f"MARKET_DATA_FRESHNESS_{verdict.status.value}:{verdict.reason}"
                    elif verdict.instrument_id != broker_command.instrument_id or verdict.symbol != expected_symbol:
                        freshness_rejection = "MARKET_DATA_FRESHNESS_COMMAND_IDENTITY_MISMATCH"
                    else:
                        freshness_rejection = "MARKET_DATA_FRESHNESS_EVIDENCE_REQUIRED"
            else:
                freshness_verdict_by_leg[leg.leg_id] = verdict

        aggregate_rejection = freshness_rejection or dynamic_risk_rejection
        if aggregate_rejection is None and total_required_margin > free_margin:
            aggregate_rejection = "GROUP_INSUFFICIENT_FREE_MARGIN"
        elif aggregate_rejection is None and group_margin_ratio > Decimal(str(config.max_margin_utilization_ratio)):
            aggregate_rejection = "GROUP_MAX_MARGIN_UTILIZATION_EXCEEDED"

        # Strategy 5 diagnostics are best-effort and must never change Risk/order flow.
        if plan.strategy_id == "track5_gap_divergence":
            self._record_strategy5_risk_preflight_diagnostic(
                run_id=self.run_id,
                strategy_id=plan.strategy_id,
                group_id=plan.group_id,
                evaluations=[{
                    "leg_id": leg.leg_id,
                    "client_order_id": client_order_id,
                    "instrument_id": identity.instrument_id,
                    "side": str(leg.side),
                    "quantity": int(leg.quantity),
                    "admitted": bool(admitted),
                    "risk_decision": str(evaluation.decision),
                    "risk_approved": bool(evaluation.is_approved),
                    "rejection_reason": evaluation.rejection_reason,
                    "required_margin": str(evaluation.required_margin),
                    "estimated_margin_ratio": str(evaluation.estimated_margin_ratio),
                } for leg, identity, client_order_id, _command, _canonical, _dynamic_result, evaluation, admitted in evaluations],
                total_required_margin=total_required_margin,
                total_balance=total_balance,
                used_margin=used_margin,
                free_margin=free_margin,
                max_margin_utilization_ratio=config.max_margin_utilization_ratio,
                group_margin_ratio=group_margin_ratio,
                aggregate_rejection=aggregate_rejection,
                leg_rejected=failed,
            )
        if failed or aggregate_rejection:
            for leg, _identity, client_order_id, _command, _canonical, _dynamic_result, evaluation, admitted in evaluations:
                reason = self._preflight_rejection_reason(evaluation, admitted, aggregate_rejection)
                final_evaluation = replace(evaluation, is_approved=False, decision="DENY", rejection_reason=reason)
                self.risk_approval_read_model.record(RiskApprovalRecord(plan.strategy_id, plan.group_id, leg.leg_id, client_order_id, final_evaluation))
                reports.append(ExecutionReport(client_order_id, None, None, "REJECTED", 0, leg.quantity, None, None,
                    rejected_reason=reason, group_id=plan.group_id, leg_id=leg.leg_id))
            merged_reports = self._merge_group_reports(group_plan, reports)
            for rejected_report in reports:
                if rejected_report.filled_quantity > 0:
                    continue
                rejected_leg = next(
                    item for item in group_plan.legs if item.leg_id == rejected_report.leg_id
                )
                self._persist_s9_execution_projection(
                    plan=group_plan,
                    leg=rejected_leg,
                    identity=self.identity_for_leg(group_plan, rejected_leg),
                    broker_command=None,
                    report=rejected_report,
                )
            group_legs_list = []
            for group_leg in group_plan.legs:
                identity = self.identity_for_leg(group_plan, group_leg)
                filled_qty = sum(r.filled_quantity for r in merged_reports if r.leg_id == group_leg.leg_id)
                status = (LegStatus.FILLED if filled_qty >= group_leg.quantity else
                          LegStatus.PARTIALLY_FILLED if filled_qty > 0 else
                          LegStatus.REJECTED if any(r.leg_id == group_leg.leg_id and r.status == "REJECTED" for r in merged_reports) else
                          LegStatus.PENDING)
                group_legs_list.append(PositionGroupLeg(group_leg.leg_id, plan.group_id, identity.instrument_id,
                    group_leg.side, group_leg.quantity, identity.contract_multiplier,
                    identity.identity_source or "", status))
            group = PositionGroup(plan.group_id, plan.strategy_id, "MULTI_LEG", tuple(group_legs_list))
            if plan.group_id not in self.position_groups.all():
                self.position_groups.register(group)
            else:
                self.position_groups.replace(group)
            self.groups[plan.group_id] = list(merged_reports)
            result = MultiLegExecutionResult(
                plan.group_id,
                plan.strategy_id,
                len(plan.legs),
                0,
                0,
                0,
                tuple(reports),
                False,
                0,
                self._position_flat_for_result(group_plan),
            )
            if self.execution_result_callback is not None:
                self.execution_result_callback(plan, result)
            return result

        track2_next_leg_id = None
        if plan.strategy_id == "track2_asymmetric_trap" and str(plan.purpose or "").upper() != "TRAP_CLOSE":
            from core.strategy.track2_entry_sequence import (
                evaluate_track2_entry_progress,
            )
            progress = evaluate_track2_entry_progress(
                group_plan, self.groups.get(group_plan.group_id, ())
            )
            track2_next_leg_id = progress.next_leg_id
            if track2_next_leg_id and not self._track2_zero_fill_cancel_reconciled(
                group_plan, self.groups.get(group_plan.group_id, ())
            ):
                track2_next_leg_id = None

        for leg, identity, client_order_id, broker_command, canonical, _dynamic_result, preflight_evaluation, _admitted in evaluations:
            if plan.strategy_id == "track2_asymmetric_trap" and str(plan.purpose or "").upper() != "TRAP_CLOSE":
                if track2_next_leg_id is None or leg.leg_id != track2_next_leg_id:
                    continue
            freshness_verdict = freshness_verdict_by_leg[leg.leg_id]
            result = route_from_runtime_authoritative_sources(
                canonical, risk_gate=self.risk_gate,
                context=RiskRouterContext(account_snapshot=account, position_source=position,
                    order_router=self.router, broker_command=broker_command),
                freshness_verdict=freshness_verdict,
            )
            if result.rejection_reason and result.rejection_reason.startswith("MARKET_DATA_FRESHNESS_"):
                risk_evaluation = replace(
                    preflight_evaluation, is_approved=False, decision="DENY",
                    rejection_reason=result.rejection_reason,
                )
            else:
                risk_evaluation = self.risk_gate.last_evaluation_result
                if risk_evaluation is None:
                    raise RuntimeError("MULTI_LEG_RISK_RESULT_UNAVAILABLE")
            self.risk_approval_read_model.record(RiskApprovalRecord(plan.strategy_id, plan.group_id, leg.leg_id, client_order_id, risk_evaluation))
            if not result.routed:
                if result.rejection_reason and result.rejection_reason.startswith("MARKET_DATA_FRESHNESS_"):
                    reports.append(ExecutionReport(
                        client_order_id=client_order_id, broker_order_id=None, execution_id=None,
                        status="REJECTED", filled_quantity=0, remaining_quantity=leg.quantity,
                        execution_price=None, execution_timestamp=None,
                        rejected_reason=result.rejection_reason, group_id=plan.group_id, leg_id=leg.leg_id,
                    ))
                    self._persist_s9_execution_projection(
                        plan=plan, leg=leg, identity=identity,
                        broker_command=broker_command, report=reports[-1],
                    )
                    continue
                raw = self.ack.last_report
                raw_status = str(getattr(raw, "status", "")).strip().upper() if raw is not None else ""
                if raw_status in {"UNKNOWN", "RECONCILIATION_REQUIRED"}:
                    reports.append(ExecutionReport(
                        client_order_id=client_order_id,
                        broker_order_id=getattr(raw, "broker_order_id", None),
                        execution_id=getattr(raw, "execution_id", None),
                        status=raw_status,
                        filled_quantity=int(getattr(raw, "filled_quantity", 0) or 0),
                        remaining_quantity=int(getattr(raw, "remaining_quantity", leg.quantity) or 0),
                        execution_price=getattr(raw, "execution_price", None),
                        execution_timestamp=getattr(raw, "execution_timestamp", None),
                        fee=getattr(raw, "fee", None),
                        source_freshness=getattr(raw, "source_freshness", None),
                        rejected_reason=getattr(raw, "rejected_reason", None) or "VIRTUAL_ORDER_STATUS_RECONCILIATION_REQUIRED",
                        submitted_at=getattr(raw, "submitted_at", None),
                        lifecycle_reason=getattr(raw, "lifecycle_reason", None),
                        group_id=plan.group_id,
                        leg_id=leg.leg_id,
                    ))
                else:
                    reports.append(ExecutionReport(client_order_id, None, None, "REJECTED", 0, leg.quantity, None, None,
                        rejected_reason=getattr(risk_evaluation, "rejection_reason", None) or "RISK_REJECTED_AFTER_PREFLIGHT",
                        group_id=plan.group_id, leg_id=leg.leg_id))
                self._persist_s9_execution_projection(
                    plan=plan, leg=leg, identity=identity,
                    broker_command=broker_command, report=reports[-1],
                )
                continue
            approved += 1
            routed += 1
            raw = self.ack.last_report
            if raw is None:
                reports.append(ExecutionReport(client_order_id, None, None, "UNKNOWN", 0, leg.quantity, None, None,
                    rejected_reason="VIRTUAL_EXECUTION_REPORT_UNAVAILABLE", group_id=plan.group_id, leg_id=leg.leg_id))
                continue
            report = ExecutionReport(
                client_order_id=raw.client_order_id,
                broker_order_id=getattr(raw, "broker_order_id", None) or (f"VIRTUAL-{raw.execution_id}" if raw.execution_id else None),
                execution_id=raw.execution_id, status=str(raw.status).upper(),
                filled_quantity=int(raw.filled_quantity), remaining_quantity=int(raw.remaining_quantity),
                execution_price=raw.execution_price, execution_timestamp=raw.execution_timestamp,
                fee=(Decimal(str(raw.fee)) if getattr(raw, "fee", None) is not None else None),
                source_freshness=getattr(raw, "source_freshness", None),
                rejected_reason=getattr(raw, "rejected_reason", None),
                submitted_at=getattr(raw, "submitted_at", None),
                lifecycle_reason=getattr(raw, "lifecycle_reason", None),
                execution_fills=tuple(getattr(raw, "execution_fills", ()) or ()),
                group_id=plan.group_id, leg_id=leg.leg_id,
            )
            reports.append(report)
            if report.status in {"NEW", "PARTIALLY_FILLED", "UNKNOWN", "RECONCILIATION_REQUIRED"} and report.remaining_quantity > 0:
                stored_leg = next(group_leg for group_leg in group_plan.legs if group_leg.leg_id == leg.leg_id)
                self.pending_legs[client_order_id] = (group_plan, stored_leg, broker_command)
                self._pending_attempt_ids[client_order_id] = plan.attempt_id
            else:
                self.pending_legs.pop(client_order_id, None)
                self._pending_attempt_ids.pop(client_order_id, None)
            if report.status == "FILLED" and report.filled_quantity <= 0:
                raise RuntimeError("MULTI_LEG_FILLED_QUANTITY_REQUIRED")
            self._apply_reconciled_execution(
                plan=plan, leg=leg, identity=identity,
                broker_command=broker_command, report=report,
            )
            if report.filled_quantity > 0:
                filled += report.filled_quantity

        for leg, identity, client_order_id, broker_command, _canonical, _bid, _ask in prepared:
            raw = reconciled_reports.get(client_order_id)
            if raw is None:
                continue
            report = replace(
                raw, group_id=plan.group_id, leg_id=leg.leg_id,
                client_order_id=client_order_id,
            )
            if report.status == "FILLED" and report.filled_quantity <= 0:
                raise RuntimeError("MULTI_LEG_FILLED_QUANTITY_REQUIRED")
            reports.append(report)
            self._apply_reconciled_execution(
                plan=plan, leg=leg, identity=identity,
                broker_command=broker_command, report=report,
            )
            if report.status in {"NEW", "PARTIALLY_FILLED", "UNKNOWN", "RECONCILIATION_REQUIRED"} and report.remaining_quantity > 0:
                stored_leg = next(group_leg for group_leg in group_plan.legs if group_leg.leg_id == leg.leg_id)
                self.pending_legs[client_order_id] = (group_plan, stored_leg, broker_command)
                self._pending_attempt_ids[client_order_id] = plan.attempt_id
            else:
                self.pending_legs.pop(client_order_id, None)
                self._pending_attempt_ids.pop(client_order_id, None)
            if report.filled_quantity > 0:
                filled += report.filled_quantity

        merged_reports = self._merge_group_reports(group_plan, reports)
        self.groups[group_plan.group_id] = list(merged_reports)
        group_legs = tuple(
            PositionGroupLeg(
                leg_id=leg.leg_id, group_id=group_plan.group_id,
                instrument_id=self.identity_for_leg(group_plan, leg).instrument_id,
                side=leg.side, quantity=leg.quantity,
                contract_multiplier=self.identity_for_leg(group_plan, leg).contract_multiplier,
                identity_source=self.identity_for_leg(group_plan, leg).identity_source or "",
                status=(
                    LegStatus.FILLED
                    if sum(r.filled_quantity for r in merged_reports if r.leg_id == leg.leg_id) >= leg.quantity
                    else LegStatus.PARTIALLY_FILLED
                    if sum(r.filled_quantity for r in merged_reports if r.leg_id == leg.leg_id) > 0
                    else LegStatus.PENDING
                    if (
                        any(r.leg_id == leg.leg_id and r.status in {"NEW", "PARTIALLY_FILLED"} for r in merged_reports)
                        or self._client_order_id(group_plan, leg, self.identity_for_leg(group_plan, leg)) in self.pending_legs
                    )
                    else LegStatus.CANCELLED
                    if any(r.leg_id == leg.leg_id and str(getattr(r.status, "value", r.status)).upper() == "CANCELLED"
                           and int(r.filled_quantity or 0) == 0 for r in merged_reports)
                    else LegStatus.REJECTED
                ),
            ) for leg in group_plan.legs
        )
        terminal_execution = self._is_terminal_execution_plan(plan)
        if terminal_execution and group_plan.strategy_id == "track2_asymmetric_trap":
            disabled = getattr(self, "_track2_entry_progress_disabled_groups", None)
            if disabled is None:
                self._track2_entry_progress_disabled_groups = set()
            self._track2_entry_progress_disabled_groups.add(group_plan.group_id)
        existing_group = self.position_groups.all().get(group_plan.group_id)
        if terminal_execution and existing_group is None:
            raise ValueError("POSITION_GROUP_TERMINAL_ENTRY_GROUP_REQUIRED")
        group = existing_group if terminal_execution else PositionGroup(
            group_plan.group_id, group_plan.strategy_id, "MULTI_LEG", group_legs
        )
        if plan.group_id not in self.position_groups.all():
            self.position_groups.register(group)
        else:
            self.position_groups.replace(group)
        if terminal_execution:
            self.position_groups.replace(existing_group)
        current_futures = float(getattr(self.bundle.market, "futures_price", price))
        option_quotes = getattr(self.bundle.market, "option_quotes", {})
        option_quotes_by_id = getattr(self.bundle.market, "option_quotes_by_instrument_id", {})
        pnl_legs = []
        for leg in group_plan.legs:
            leg_reports = [r for r in merged_reports if r.leg_id == leg.leg_id and r.filled_quantity > 0 and r.execution_price is not None]
            if not leg_reports:
                continue
            rep = leg_reports[-1]
            total_leg_fill = sum(r.filled_quantity for r in leg_reports)
            weighted_fill_value = sum((Decimal(str(r.execution_price)) * r.filled_quantity for r in leg_reports), Decimal("0"))
            average_fill_price = weighted_fill_value / Decimal(total_leg_fill)
            execution_ids = tuple(dict.fromkeys(
                fill.execution_id
                for item in leg_reports
                for fill in (tuple(getattr(item, "execution_fills", ()) or ()) or ())
                if fill.execution_id
            )) or tuple(dict.fromkeys(
                item.execution_id for item in leg_reports if item.execution_id
            ))
            identity = self.identity_for_leg(group_plan, leg)
            mark_source = (
                "FUTURES_MARK" if isinstance(identity, FuturesInstrumentIdentity)
                else "CASH_BASKET_SYNTHETIC_MARK" if isinstance(identity, SyntheticCashBasketIdentity)
                else None
            )
            mark_bid = mark_ask = None
            mark_observed_at = None
            if isinstance(identity, FuturesInstrumentIdentity):
                current = current_futures
            elif isinstance(identity, SyntheticCashBasketIdentity):
                quote = getattr(self.bundle.market, "cash_basket_quotes_by_instrument_id", {}).get(identity.instrument_id)
                if (not isinstance(quote, dict) or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                        or str(quote.get("instrument_id", "")) != identity.instrument_id
                        or quote.get("unit_multiplier") is None
                        or Decimal(str(quote.get("unit_multiplier"))) != identity.unit_multiplier):
                    raise ValueError("MULTI_LEG_SYNTHETIC_CASH_BASKET_MARK_NOT_FOUND")
                current = float(quote.get("last", quote.get("mid", "0")))
                if current <= 0:
                    raise ValueError("MULTI_LEG_SYNTHETIC_CASH_BASKET_MARK_INVALID")
            else:
                if str(identity.instrument_id).startswith("SYNTHETIC_CONTRACT:"):
                    quote = option_quotes_by_id.get(identity.instrument_id)
                    if not isinstance(quote, dict) or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO":
                        quote = None
                else:
                    quote = next(
                        (
                            value
                            for key, value in option_quotes.items()
                            if isinstance(key, tuple)
                            and len(key) == 3
                            and str(key[0]).upper() == identity.option_type
                            and float(key[1]) == float(identity.strike)
                            and str(key[2]).replace("-", "")[:8]
                            == identity.expiry.replace("-", "")[:8]
                        ),
                        None,
                    )
                if quote is None:
                    raise ValueError("MULTI_LEG_AUTHORITATIVE_OPTION_MARK_NOT_FOUND")
                if plan.strategy_id == "track2_asymmetric_trap":
                    mid, bid, ask, mark_observed_at = self._track2_mid_quote(
                        quote, identity.instrument_id
                    )
                    current = float(mid)
                    mark_source = "BID_ASK_MID"
                    mark_bid = float(bid)
                    mark_ask = float(ask)
                else:
                    if quote.get("last") is None:
                        raise ValueError("MULTI_LEG_AUTHORITATIVE_OPTION_MARK_NOT_FOUND")
                    current = float(quote["last"])
                    mark_source = "LAST"
            position_state = self.leg_positions.get(identity.instrument_id)
            if position_state is None:
                raise ValueError("MULTI_LEG_POSITION_STATE_REQUIRED")
            position_snapshot = position_state.snapshot().get(identity.instrument_id)
            if isinstance(identity, (FuturesInstrumentIdentity, SyntheticCashBasketIdentity)):
                multiplier = identity.contract_multiplier
            else:
                if position_snapshot is None:
                    # A closing fill may flatten the position before realized PnL is calculated.
                    # The execution identity remains authoritative for the multiplier.
                    multiplier = identity.contract_multiplier
                else:
                    if position_snapshot.contract_multiplier is None:
                        raise ValueError("MULTI_LEG_POSITION_CONTRACT_MULTIPLIER_REQUIRED")
                    multiplier = position_snapshot.contract_multiplier
                    if position_snapshot.identity_source != identity.identity_source:
                        raise ValueError("MULTI_LEG_POSITION_IDENTITY_PROVENANCE_MISMATCH")
            # The execution-time mark is not realized PnL.  For the leg read model
            # retain only an MTM projection when the authoritative VSSF position is open.
            position_snapshot = vssf.account.positions.get(identity.instrument_id)
            if position_snapshot is None:
                leg_unrealized = Decimal("0")
            else:
                avg_price = Decimal(str(position_snapshot["avg_price"]))
                quantity = Decimal(str(position_snapshot["qty"]))
                side = str(position_snapshot["side"])
                mark = Decimal(str(current))
                leg_unrealized = (
                    (mark - avg_price) if side == "BUY" else (avg_price - mark)
                ) * quantity * multiplier
            pnl_legs.append(
                PositionGroupLegPnL(
                    leg.leg_id, group_plan.group_id, identity.instrument_id, total_leg_fill,
                    multiplier, identity.identity_source or "",
                    float(average_fill_price), current, float(leg_unrealized),
                    self.run_id, rep.client_order_id,
                    rep.execution_id or (execution_ids[0] if len(execution_ids) == 1 else ""),
                    execution_ids,
                    mark_source=mark_source,
                    quote_bid=mark_bid,
                    quote_ask=mark_ask,
                    quote_observed_at=mark_observed_at,
                )
            )
        if terminal_execution:
            # Execution changes positions immediately; refresh the remaining account
            # marks before comparing the terminal group snapshot with account PnL.
            for entry_leg in existing_group.legs:
                instrument_id = entry_leg.instrument_id
                if instrument_id not in vssf.account.positions:
                    continue
                identity = self.option_master.get_contract_identity(instrument_id)
                if identity is None:
                    raise ValueError(f"POSITION_GROUP_TERMINAL_OPTION_IDENTITY_REQUIRED:{instrument_id}")
                if str(instrument_id).startswith("SYNTHETIC_CONTRACT:"):
                    quote = option_quotes_by_id.get(instrument_id)
                    if not isinstance(quote, dict) or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO":
                        quote = None
                else:
                    quote_key = next((
                        key for key in option_quotes
                        if isinstance(key, tuple) and len(key) == 3
                        and str(key[0]).upper() == str(identity.option_type).upper()
                        and Decimal(str(key[1])) == Decimal(str(identity.strike))
                        and str(key[2]).replace("-", "")[:8] == str(identity.expiry).replace("-", "")[:8]
                    ), None)
                    quote = option_quotes.get(quote_key) if quote_key is not None else None
                if not isinstance(quote, dict):
                    raise ValueError(f"POSITION_GROUP_TERMINAL_ACCOUNT_MARK_REQUIRED:{instrument_id}")
                if plan.strategy_id == "track2_asymmetric_trap":
                    mid, _bid, _ask, _observed_at = self._track2_mid_quote(quote, instrument_id)
                    account_mark = float(mid)
                else:
                    if quote.get("last") is None:
                        raise ValueError(f"POSITION_GROUP_TERMINAL_ACCOUNT_MARK_REQUIRED:{instrument_id}")
                    account_mark = quote["last"]
                vssf.account.update_tick_price(account_mark, instrument_id=instrument_id)
        realized_after = Decimal(str(vssf.account.realized_pnl))
        realized_pnl = realized_after - realized_before
        unrealized_pnl = sum(Decimal(str(x.unrealized_pnl)) for x in pnl_legs)
        total_pnl = realized_pnl + unrealized_pnl
        if terminal_execution:
            previous_snapshot = self.position_groups.snapshot(group_plan.group_id)
            if previous_snapshot is None:
                raise ValueError("POSITION_GROUP_TERMINAL_ENTRY_SNAPSHOT_REQUIRED")
            snapshot = self._build_terminal_position_group_snapshot(
                plan=plan, previous=previous_snapshot,
                realized_delta=realized_pnl, reports=tuple(reports),
            )
        else:
            snapshot = PositionGroupSnapshot(
            group_plan.group_id, group_plan.strategy_id, group.is_complete, tuple(pnl_legs),
            float(realized_pnl), float(unrealized_pnl), float(total_pnl)
        )
        if not terminal_execution and group_plan.strategy_id == "track2_asymmetric_trap":
            fees = self._track2_fee_total(merged_reports)
            initial_net_premium = self._track2_initial_net_premium(group_plan, snapshot)
            snapshot = replace(
                snapshot,
                fees=float(fees) if fees is not None else None,
                slippage=None,
                net_pnl=None,
                initial_net_premium_received=initial_net_premium,
                quote_freshness_verified=None,
            )
        if (group_plan.strategy_id == "track2_asymmetric_trap"
                and getattr(self, "validation_only_track2_pnl_evidence_provider", None) is not None):
            evidence = self.validation_only_track2_pnl_evidence_provider(
                snapshot=snapshot, reports=(tuple(reports) if terminal_execution else tuple(merged_reports)), is_entry=not terminal_execution,
            )
            snapshot = replace(snapshot, **evidence)
        self.position_groups.update_snapshot(snapshot)
        if self.validation_only_s9_state_store is not None:
            self.validation_only_s9_state_store.record_group_projection(
                self.run_id,
                group_plan.group_id,
                S9ValidationOnlyProjectionCodec.encode(group),
                S9ValidationOnlyProjectionCodec.encode(snapshot),
            )
        result = MultiLegExecutionResult(
            group_id=group_plan.group_id,
            strategy_id=group_plan.strategy_id,
            planned_legs=len(group_plan.legs),
            approved_legs=approved,
            routed_legs=routed,
            filled_legs=filled,
            reports=tuple(reports),
            group_complete=(all(
                sum(r.filled_quantity for r in merged_reports if r.leg_id == leg.leg_id) >= leg.quantity
                for leg in group_plan.legs
            )),
            pending_legs=pending_legs + sum(
                1 for leg in group_plan.legs
                if any(
                    pending_plan.group_id == group_plan.group_id and pending_leg.leg_id == leg.leg_id
                    for pending_plan, pending_leg, _pending_command in self.pending_legs.values()
                )
                and sum(r.filled_quantity for r in merged_reports if r.leg_id == leg.leg_id) < leg.quantity
            ),
            position_flat=self._position_flat_for_result(group_plan),
        )
        if self.execution_result_callback is not None:
            self.execution_result_callback(plan, result)
        return result

    @staticmethod
    def _validate_pending_query_identity(
        client_order_id: str,
        group_plan: MultiLegExecutionPlan,
        leg: Any,
        broker_command: BrokerOrderCommand,
        report: Any,
    ) -> None:
        expected = {
            "client_order_id": str(client_order_id),
            "group_id": str(group_plan.group_id),
            "leg_id": str(leg.leg_id),
        }
        command_strategy_id = (
            getattr(broker_command, "strategy_id", None)
            or getattr(broker_command, "track_id", None)
        )
        if command_strategy_id is not None and str(command_strategy_id) != str(group_plan.strategy_id):
            raise RuntimeError("MULTI_LEG_PENDING_QUERY_IDENTITY_MISMATCH")
        for field, value in expected.items():
            command_value = getattr(broker_command, field, None)
            if command_value is None or str(command_value) != value:
                raise RuntimeError("MULTI_LEG_PENDING_QUERY_IDENTITY_MISMATCH")
            report_value = getattr(report, field, None)
            if field == "client_order_id":
                if report_value is None or str(report_value) != value:
                    raise RuntimeError("MULTI_LEG_PENDING_QUERY_IDENTITY_MISMATCH")
            elif report_value not in (None, "") and str(report_value) != value:
                raise RuntimeError("MULTI_LEG_PENDING_QUERY_IDENTITY_MISMATCH")

    @staticmethod
    def _validate_pending_query_quantity_conservation(
        report: Any, broker_command: BrokerOrderCommand,
    ) -> None:
        try:
            ordered_quantity = int(getattr(broker_command, "quantity", 0))
            filled_quantity = int(getattr(report, "filled_quantity", 0))
            remaining_quantity = int(getattr(report, "remaining_quantity", 0))
        except (TypeError, ValueError):
            raise RuntimeError(
                "MULTI_LEG_PENDING_QUERY_QUANTITY_CONSERVATION_MISMATCH"
            ) from None
        if (
            ordered_quantity <= 0
            or filled_quantity < 0
            or remaining_quantity < 0
            or filled_quantity + remaining_quantity != ordered_quantity
        ):
            raise RuntimeError(
                "MULTI_LEG_PENDING_QUERY_QUANTITY_CONSERVATION_MISMATCH"
            )

    @staticmethod
    def _pending_query_fill_signature(report: Any) -> tuple:
        fills = tuple(getattr(report, "execution_fills", ()) or ())
        if fills:
            return (
                "fills",
                tuple(sorted((
                    str(getattr(fill, "execution_id", getattr(fill, "exec_id", "")) or ""),
                    int(getattr(fill, "filled_quantity", getattr(fill, "quantity", getattr(fill, "executed_qty", 0))) or 0),
                    str(getattr(fill, "execution_price", getattr(fill, "executed_price", None))),
                    str(getattr(fill, "execution_timestamp", getattr(fill, "timestamp", None))),
                    str(getattr(fill, "fee", None)),
                ) for fill in fills)),
            )
        return (
            "single",
            str(getattr(report, "execution_id", None) or ""),
            int(getattr(report, "filled_quantity", 0) or 0),
            str(getattr(report, "execution_price", None)),
            str(getattr(report, "execution_timestamp", None)),
            str(getattr(report, "fee", None)),
        )

    @classmethod
    def _validate_pending_query_fill_progression(
        cls, report: Any, prior_reports: Sequence[ExecutionReport],
    ) -> None:
        latest_filled = int(getattr(report, "filled_quantity", 0) or 0)
        prior_filled = [int(getattr(prior, "filled_quantity", 0) or 0) for prior in prior_reports]
        if prior_filled and latest_filled < max(prior_filled):
            raise RuntimeError("MULTI_LEG_PENDING_QUERY_CUMULATIVE_FILL_REGRESSION")
        if latest_filled <= 0:
            return
        same_quantity = [
            prior for prior in prior_reports
            if int(getattr(prior, "filled_quantity", 0) or 0) == latest_filled
        ]
        signature = cls._pending_query_fill_signature(report)
        if any(cls._pending_query_fill_signature(prior) != signature for prior in same_quantity):
            raise RuntimeError("MULTI_LEG_PENDING_QUERY_CUMULATIVE_FILL_CONFLICT")

    def cancel_pending_order(
        self, client_order_id: str, *, reason: str = "MANUAL"
    ) -> MultiLegExecutionResult:
        pending = self.pending_legs.get(client_order_id)
        if pending is None:
            raise ValueError("VIRTUAL_PENDING_ORDER_NOT_FOUND")
        group_plan, leg, broker_command = pending
        outbox_store = getattr(self, "validation_only_track6_outbox_store", None)
        if outbox_store is not None and group_plan.strategy_id == "track6_daily_tail_insurance":
            outbox_store.record_cancel_intent(broker_command, reason=reason)
        register_parent = getattr(self.ack.broker, "register_parent", None)
        if callable(register_parent):
            register_parent(broker_command)
        cancel = getattr(self.ack.broker, "cancel", None)
        query = getattr(self.ack.broker, "query", None)
        if not callable(cancel) or not callable(query):
            raise RuntimeError("VIRTUAL_CANCEL_QUERY_PORT_REQUIRED")
        try:
            cancel_parameters = inspect.signature(cancel).parameters
        except (TypeError, ValueError):
            cancel_parameters = {}
        if "lifecycle_reason" in cancel_parameters:
            cancel(client_order_id, lifecycle_reason=str(reason))
        else:
            cancel(client_order_id)
        confirmed = query(client_order_id)
        if confirmed is not None:
            self._validate_pending_query_identity(
                client_order_id, group_plan, leg, broker_command, confirmed,
            )
            self._validate_pending_query_quantity_conservation(confirmed, broker_command)
            prior_reports = tuple(
                report for report in self.groups.get(group_plan.group_id, ())
                if report.client_order_id == client_order_id
            )
            self._validate_pending_query_fill_progression(confirmed, prior_reports)
        status = str(getattr(confirmed, "status", "")).upper() if confirmed is not None else ""
        if status not in {"CANCELLED", "FILLED", "REJECTED"}:
            raise RuntimeError("VIRTUAL_CANCEL_TERMINAL_RECONCILIATION_REQUIRED")
        single_plan = MultiLegExecutionPlan(
            group_id=group_plan.group_id, strategy_id=group_plan.strategy_id,
            purpose=group_plan.purpose, legs=(leg,),
            attempt_id=self._pending_attempt_ids.get(client_order_id, group_plan.attempt_id),
        )
        result = self.execute(
            single_plan, group_plan=group_plan,
            reconciled_reports={client_order_id: confirmed},
            reconciled_commands={client_order_id: broker_command},
        )
        return result

    def process_pending_quotes(self) -> tuple[MultiLegExecutionResult, ...]:
        """Reconcile already-routed VSSF orders after each Virtual market event."""
        completed: list[MultiLegExecutionResult] = []
        query = getattr(self.ack.broker, "query", None)
        if not callable(query):
            return ()
        for client_order_id, (group_plan, leg, broker_command) in tuple(self.pending_legs.items()):
            register_parent = getattr(self.ack.broker, "register_parent", None)
            if callable(register_parent):
                register_parent(broker_command)
            try:
                latest = query(client_order_id)
            except Exception:
                # Query failure is not evidence of cancellation or rejection.
                continue
            if latest is None:
                continue
            self._validate_pending_query_identity(
                client_order_id, group_plan, leg, broker_command, latest,
            )
            self._validate_pending_query_quantity_conservation(latest, broker_command)
            prior_reports = tuple(
                report for report in self.groups.get(group_plan.group_id, ())
                if report.client_order_id == client_order_id
            )
            self._validate_pending_query_fill_progression(latest, prior_reports)
            prior = max(
                prior_reports,
                key=lambda report: int(getattr(report, "filled_quantity", 0) or 0),
                default=None,
            )
            if prior is not None and (
                str(getattr(prior.status, "value", prior.status)).upper()
                == str(getattr(latest.status, "value", latest.status)).upper()
                and int(prior.filled_quantity) == int(latest.filled_quantity)
                and int(prior.remaining_quantity) == int(latest.remaining_quantity)
                and prior.execution_id == latest.execution_id
                and prior.execution_price == latest.execution_price
                and prior.fee == latest.fee
                and prior.submitted_at == latest.submitted_at
                and prior.lifecycle_reason == latest.lifecycle_reason
                and tuple(getattr(prior, "execution_fills", ()) or ())
                == tuple(getattr(latest, "execution_fills", ()) or ())
            ):
                continue
            single_plan = MultiLegExecutionPlan(
                group_id=group_plan.group_id,
                strategy_id=group_plan.strategy_id,
                purpose=group_plan.purpose,
                legs=(leg,),
                attempt_id=self._pending_attempt_ids.get(client_order_id, group_plan.attempt_id),
            )
            result = self.execute(
                single_plan,
                group_plan=group_plan,
                reconciled_reports={client_order_id: latest},
                reconciled_commands={client_order_id: broker_command},
            )
            completed.append(result)
        return tuple(completed)

    def _track2_zero_fill_cancel_reconciled(
        self, group_plan: MultiLegExecutionPlan, reports: Any,
    ) -> bool:
        """Require terminal zero-fill, no group lot, and flat account position before U20 advance."""
        for leg in group_plan.legs:
            leg_reports = [
                item for item in reports
                if str(getattr(item, "group_id", "") or "") == group_plan.group_id
                and str(getattr(item, "leg_id", "") or "") == leg.leg_id
            ]
            if not leg_reports:
                continue
            statuses = {
                str(getattr(getattr(item, "status", ""),
                            "value", getattr(item, "status", ""))).upper()
                for item in leg_reports
            }
            filled = sum(int(getattr(item, "filled_quantity", 0) or 0) for item in leg_reports)
            fill_events = sum(
                int(getattr(fill, "quantity", getattr(fill, "filled_quantity", 0)) or 0)
                for item in leg_reports
                for fill in tuple(getattr(item, "execution_fills", ()) or ())
            )
            if statuses != {"CANCELLED"} or filled != 0 or fill_events != 0:
                continue
            if any(
                pending_plan.group_id == group_plan.group_id
                and pending_leg.leg_id == leg.leg_id
                for pending_plan, pending_leg, _command in self.pending_legs.values()
            ):
                return False
            try:
                identity = self.identity_for_leg(group_plan, leg)
            except (ValueError, TypeError, AttributeError):
                return False
            if identity is None or not identity.instrument_id:
                return False
            if any(
                lot.run_id == self.run_id
                and lot.strategy_id == group_plan.strategy_id
                and lot.group_id == group_plan.group_id
                and lot.instrument_id == identity.instrument_id
                and int(lot.remaining_quantity) > 0
                for lot in self.position_lot_store.open_lots()
            ):
                return False
            vssf = self.bundle.execution._authoritative_execute.__self__.vssf_runtime
            position = vssf.account.positions.get(identity.instrument_id)
            quantity = Decimal(str(position.get("qty", 0) or 0)) if position else Decimal("0")
            if quantity != 0:
                return False
        return True

    def process_track2_entry_progress(self) -> tuple[MultiLegExecutionResult, ...]:
        """Submit only the next S2 leg after predecessor fills are fully reconciled.

        Partial, rejected, unknown, or otherwise unresolved reports remain blocked.
        A zero-fill CANCELLED leg advances only after account/lot reconciliation.
        U16 repair/retry/flatten is deliberately not inferred here.
        """
        from core.strategy.track2_entry_sequence import evaluate_track2_entry_progress

        results: list[MultiLegExecutionResult] = []
        for group_id, group_plan in tuple(self._group_plans.items()):
            if group_plan.strategy_id != "track2_asymmetric_trap":
                continue
            if str(group_plan.purpose or "").upper() == "TRAP_CLOSE":
                continue
            if group_id in getattr(self, "_track2_entry_progress_disabled_groups", set()):
                continue
            if any(
                pending_plan.group_id == group_id
                for pending_plan, _pending_leg, _pending_command in self.pending_legs.values()
            ):
                continue
            group_reports = self.groups.get(group_id, ())
            progress = evaluate_track2_entry_progress(group_plan, group_reports)
            if progress.status != "READY" or not progress.next_leg_id:
                continue
            if not self._track2_zero_fill_cancel_reconciled(group_plan, group_reports):
                continue
            next_leg = next(
                (leg for leg in group_plan.legs if leg.leg_id == progress.next_leg_id),
                None,
            )
            if next_leg is None:
                continue
            # Re-run preflight for the complete remaining group; execute() routes
            # only the progress-approved next leg.
            results.append(self.execute(group_plan, group_plan=group_plan))
        return tuple(results)

    def process_s9_entry_retries(
        self, as_of: datetime, *, strategy: Any | None = None,
    ) -> tuple[MultiLegExecutionResult, ...]:
        """S9 BUY-only regular-session timeout/cancel/confirm/wait/retry.

        KRX KOSPI200 options regular session closes at 15:45 KST (15:20 on
        the contract's last trading day). The separate KRX night session is
        intentionally outside this S9 retry policy pending explicit approval.
        """
        if getattr(self, '_s9_recovery_required', False):
            return ()
        if not isinstance(as_of, datetime) or as_of.tzinfo is None:
            return ()
        kst = timezone(timedelta(hours=9))
        now = as_of.astimezone(kst)
        results: list[MultiLegExecutionResult] = []

        def cutoff_for(group_plan: MultiLegExecutionPlan) -> time:
            for item in group_plan.legs:
                identity = getattr(item, "instrument_identity", None)
                expiry = str(getattr(identity, "expiry", "") or "").replace("-", "")[:8]
                if len(expiry) == 8 and expiry.isdigit():
                    try:
                        if datetime.strptime(expiry, "%Y%m%d").date() == now.date():
                            return time(15, 20)
                    except ValueError:
                        pass
            return time(15, 45)

        for client_id, pending in tuple(self.pending_legs.items()):
            group_plan, leg, _command = pending
            if (group_plan.strategy_id != "track9_event_overnight_insurance"
                    or str(group_plan.purpose or "").upper() != "OVERNIGHT_INSURANCE"
                    or str(leg.side).upper() != "BUY"):
                continue
            cutoff = cutoff_for(group_plan)
            latest = next((r for r in self.groups.get(group_plan.group_id, ())
                           if r.client_order_id == client_id), None)
            submitted = getattr(latest, "submitted_at", None)
            timed_out = (submitted is not None and submitted.tzinfo is not None
                         and now - submitted.astimezone(kst) >= timedelta(minutes=5))
            if now.time() < cutoff and not timed_out:
                continue
            try:
                cancelled = self.cancel_pending_order(client_id)
            except Exception:
                if strategy is not None:
                    strategy.state = replace(strategy.state, state="RECONCILIATION_REQUIRED")
                continue
            report = next((r for r in cancelled.reports if r.client_order_id == client_id), None)
            if str(getattr(getattr(report, "status", ""), "value",
                           getattr(report, "status", ""))).upper() != "CANCELLED":
                continue
            remaining = int(getattr(report, "remaining_quantity", 0) or 0)
            if remaining <= 0 or now.time() >= cutoff:
                continue
            key = (group_plan.group_id, leg.leg_id)
            attempt = self._s9_retry_attempts.get(key, 0) + 1
            self._s9_retry_schedule[key] = (group_plan, leg, now + timedelta(minutes=5), attempt)
            self._persist_s9_retry(group_plan, leg, now + timedelta(minutes=5), attempt)

        # A broker-side REJECTED order is already terminal (there is nothing left
        # to cancel). Wait five minutes from its rejection/submission evidence before
        # retrying the still-unfilled BUY leg.
        for group_id, group_plan in tuple(self._group_plans.items()):
            if (group_plan.strategy_id != "track9_event_overnight_insurance"
                    or str(group_plan.purpose or "").upper() != "OVERNIGHT_INSURANCE"):
                continue
            for leg in group_plan.legs:
                key = (group_id, leg.leg_id)
                if key in self._s9_retry_schedule:
                    continue
                if any(p[0].group_id == group_id and p[1].leg_id == leg.leg_id
                       for p in self.pending_legs.values()):
                    continue
                filled = sum(int(getattr(r, "filled_quantity", 0) or 0)
                             for r in self.groups.get(group_id, ()) if r.leg_id == leg.leg_id)
                if filled >= int(leg.quantity):
                    continue
                leg_reports = [r for r in self.groups.get(group_id, ()) if r.leg_id == leg.leg_id]
                if not leg_reports:
                    continue
                def report_clock(report):
                    value = (getattr(report, "execution_timestamp", None)
                             or getattr(report, "submitted_at", None))
                    return (value.astimezone(kst) if value is not None and value.tzinfo is not None
                            else datetime.min.replace(tzinfo=kst))
                latest = max(leg_reports, key=report_clock)
                if str(getattr(getattr(latest, "status", ""), "value",
                               getattr(latest, "status", ""))).upper() != "REJECTED":
                    continue
                evidence_time = getattr(latest, "execution_timestamp", None)
                if evidence_time is not None and evidence_time.tzinfo is not None:
                    retry_at = evidence_time.astimezone(kst) + timedelta(minutes=5)
                else:
                    retry_at = now + timedelta(minutes=5)
                if retry_at.time() >= cutoff_for(group_plan):
                    continue
                attempt = self._s9_retry_attempts.get(key, 0) + 1
                self._s9_retry_schedule[key] = (group_plan, leg, retry_at, attempt)
                self._persist_s9_retry(group_plan, leg, retry_at, attempt)

        for key, (group_plan, leg, retry_at, attempt) in tuple(self._s9_retry_schedule.items()):
            if now.time() >= cutoff_for(group_plan):
                self._s9_retry_schedule.pop(key, None)
                continue
            if now < retry_at:
                continue
            if any(x[0].group_id == group_plan.group_id and x[1].leg_id == leg.leg_id
                   for x in self.pending_legs.values()):
                self._s9_retry_schedule.pop(key, None)
                continue
            target = next((x for x in group_plan.legs if x.leg_id == leg.leg_id), None)
            if target is None:
                self._s9_retry_schedule.pop(key, None)
                continue
            filled = sum(int(getattr(r, "filled_quantity", 0) or 0)
                         for r in self.groups.get(group_plan.group_id, ()) if r.leg_id == leg.leg_id)
            remaining = int(target.quantity) - filled
            if remaining <= 0:
                self._s9_retry_schedule.pop(key, None)
                continue
            retry_leg = replace(leg, quantity=remaining)
            retry_plan = MultiLegExecutionPlan(
                group_id=group_plan.group_id, strategy_id=group_plan.strategy_id,
                purpose=group_plan.purpose, legs=(retry_leg,),
                strategy_code_version=group_plan.strategy_code_version,
                strategy_config_version=group_plan.strategy_config_version,
                strategy_config_hash=group_plan.strategy_config_hash,
                attempt_id=f"S9-RETRY-{attempt:04d}",
            )
            try:
                result = self.execute(retry_plan, group_plan=group_plan)
            except Exception:
                if strategy is not None:
                    strategy.state = replace(strategy.state, state="RECONCILIATION_REQUIRED")
                self._s9_retry_schedule[key] = (
                    group_plan, leg, now + timedelta(minutes=5), attempt,
                )
                self._persist_s9_retry(group_plan, leg, now + timedelta(minutes=5), attempt)
                continue
            self._s9_retry_attempts[key] = attempt
            state_store = getattr(self, 'validation_only_s9_state_store', None)
            if state_store is not None:
                state_store.complete_retry(group_plan.group_id, leg.leg_id)
            self._s9_retry_schedule.pop(key, None)
            results.append(result)
        return tuple(results)

    def reconcile_s9_recovery(self, group_id: str, *, evidence_ref: str) -> None:
        store = getattr(self, 'validation_only_s9_state_store', None)
        if store is None:
            raise RuntimeError('S9_DURABLE_STATE_STORE_REQUIRED')
        open_lots = tuple(
            lot for lot in self.position_lot_store.open_lots()
            if str(getattr(lot, "group_id", "")) == str(group_id)
        )
        if open_lots:
            if any(key[0] == group_id for key in store.pending_retries()):
                store.reconcile_retries(group_id, evidence_ref=evidence_ref)
            store.reconcile_open_group(group_id, evidence_ref=evidence_ref)
        else:
            callback = getattr(self, "validation_only_s9_reconcile_callback", None)
            if callback is not None:
                callback(group_id, evidence_ref=evidence_ref)
            else:
                store.reconcile(group_id, evidence_ref=evidence_ref)
        self._s9_recovery_required = bool(store.recovery_required)

    def _merge_group_reports(
        self, group_plan: MultiLegExecutionPlan, new_reports: Sequence[ExecutionReport]
    ) -> tuple[ExecutionReport, ...]:
        """Keep the latest report for every leg, including fills completed after deferral."""
        existing = list(self.groups.get(group_plan.group_id, ()))
        for report in new_reports:
            if not report.leg_id:
                continue
            if report.execution_id and getattr(report, "client_order_id", None):
                match = next((i for i, prior in enumerate(existing)
                              if prior.leg_id == report.leg_id
                              and prior.execution_id == report.execution_id
                              and getattr(prior, "client_order_id", None) == report.client_order_id), None)
                if match is None:
                    existing.append(report)
                else:
                    existing[match] = report
            else:
                client_order_id = getattr(report, "client_order_id", None)
                if client_order_id:
                    match = next((i for i, prior in enumerate(existing)
                                  if prior.leg_id == report.leg_id
                                  and getattr(prior, "client_order_id", None) == client_order_id), None)
                    if match is None:
                        existing.append(report)
                    else:
                        existing[match] = report
                else:
                    # Compatibility with legacy reports that have only leg identity.
                    existing = [prior for prior in existing if prior.leg_id != report.leg_id]
                    existing.append(report)
        order = {leg.leg_id: i for i, leg in enumerate(group_plan.legs)}
        return tuple(sorted(existing, key=lambda report: (order.get(report.leg_id, len(order)),
                         str(getattr(report, "execution_timestamp", "") or ""),
                         str(getattr(report, "execution_id", "") or ""))))

    def group_reports(self, group_id: str) -> tuple[ExecutionReport, ...]:
        return tuple(self.groups.get(group_id, ()))

    def risk_approvals(self, group_id: str) -> tuple[RiskApprovalRecord, ...]:
        return self.risk_approval_read_model.for_group(group_id)
