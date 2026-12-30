"""Standard Core pre-trade RiskEngine and RiskGate."""
import copy
import dataclasses
import logging
import time
import uuid
from decimal import Decimal
from typing import Any, Mapping, Optional, Protocol

from contracts.risk import RiskApprovalToken, RiskEvaluationResult
from contracts.risk_guard import RiskGuardStatusSource
from contracts.order_quantity_limit import OrderQuantityLimitError, enforce_order_quantity_limit
from core.risk.risk_config import RiskConfig
from core.risk.risk_input import RiskAccountInput, RiskPositionInput
from core.risk.risk_sensor import RiskSensor, RiskSensorSnapshot

logger = logging.getLogger(__name__)

class RiskOrderCommand(Protocol):
    client_order_id: str
    track_id: str
    qty: int
    price: float
    side: Any
    tag_id: str
    group_id: str
    instrument_id: str
    def get_instrument_key(self) -> str: ...

@dataclasses.dataclass(frozen=True)
class ValidationOnlyReduceOnlyRecoveryAdmission:
    """Allow only exact synthetic position reductions while the runtime stop is latched."""

    group_id: str
    strategy_id: str
    allowed_positions: Mapping[str, tuple[str, int]]
    validation_only: bool = True

    def allows(self, command: RiskOrderCommand, positions: Optional[RiskPositionInput]) -> bool:
        if self.validation_only is not True or not self.group_id or not self.strategy_id:
            return False
        if str(getattr(command, "group_id", "") or "") != self.group_id:
            return False
        if str(getattr(command, "track_id", "") or "") != self.strategy_id:
            return False
        instrument_id = str(getattr(command, "instrument_id", "") or "")
        allowed = self.allowed_positions.get(instrument_id)
        if not instrument_id or allowed is None or positions is None:
            return False
        expected_side, max_qty = allowed
        expected_side = str(expected_side).upper()
        order_side = getattr(command, "side", None)
        order_side = getattr(order_side, "value", order_side)
        order_side = str(order_side).upper()
        quantity = int(getattr(command, "qty", 0) or 0)
        position = positions.positions.get(instrument_id)
        return bool(
            expected_side in {"BUY", "SELL"}
            and order_side in {"BUY", "SELL"}
            and order_side != expected_side
            and 0 < quantity <= int(max_qty)
            and position is not None
            and str(position.side).upper() == expected_side
            and 0 < quantity <= int(position.qty)
        )


class MarginCalculator(Protocol):
    def calculate_order_margin(self, command: RiskOrderCommand) -> float: ...

def _replace_command_qty(command: RiskOrderCommand, qty: int) -> RiskOrderCommand:
    if dataclasses.is_dataclass(command):
        return dataclasses.replace(command, qty=qty)
    cloned = copy.copy(command)
    try:
        setattr(cloned, "qty", qty)
    except Exception as exc:
        raise TypeError("RISK_REDUCED_COMMAND_NOT_MUTABLE") from exc
    return cloned


class RiskEngine:
    def __init__(self, config: Optional[RiskConfig] = None, margin_engine: Optional[MarginCalculator] = None, risk_sensor: Optional[RiskSensor] = None):
        authoritative_limits = RiskConfig.from_user_parameters()
        if config is None:
            self.config = authoritative_limits
        else:
            # Explicit strategy/test configs may tighten, never loosen, the selected global limits.
            self.config = dataclasses.replace(
                config,
                max_order_qty=min(config.max_order_qty, authoritative_limits.max_order_qty),
                max_margin_utilization_ratio=min(
                    config.max_margin_utilization_ratio,
                    authoritative_limits.max_margin_utilization_ratio,
                ),
            )
        if margin_engine is None:
            raise ValueError("RISK_MARGIN_DEPENDENCY_REQUIRED")
        self.margin_engine = margin_engine
        self.sensor = risk_sensor or RiskSensor(self.config)
        self._is_kill_switch_active = False
        self._daily_realized_loss = Decimal("0")

    def trigger_kill_switch(self, reason: str = "MANUAL_PANIC_STOP") -> None:
        self._is_kill_switch_active = True
        logger.critical("[RiskEngine] KILL SWITCH ACTIVATED: %s", reason)

    def reset_kill_switch(self) -> None:
        was_active = self._is_kill_switch_active
        self._is_kill_switch_active = False
        if was_active:
            logger.warning("[RiskEngine] KILL SWITCH RESET")

    def is_kill_switch_active(self) -> bool:
        return self._is_kill_switch_active

    @staticmethod
    def _decimal(value: Any) -> Decimal:
        return value if isinstance(value, Decimal) else Decimal(str(value))

    def record_realized_loss(self, loss_amount: float | Decimal) -> None:
        amount = self._decimal(loss_amount)
        if amount < 0:
            self._daily_realized_loss += abs(amount)

    @staticmethod
    def _order_side(command: RiskOrderCommand) -> str:
        return command.side.value if hasattr(command.side, "value") else str(command.side)

    def calculate_expected_position(self, command: RiskOrderCommand, positions: Optional[RiskPositionInput] = None) -> dict[str, Any]:
        positions_map: Mapping[str, Any] = positions.positions if positions is not None else {}
        instrument_key = str(getattr(command, "instrument_id", "") or command.get_instrument_key())
        current = positions_map.get(instrument_key)
        if current is None:
            command_symbol = str(getattr(command, "symbol", "") or "").strip()
            if command_symbol:
                current = positions_map.get(command_symbol)
        curr_qty = int(getattr(current, "qty", 0)) if current is not None else 0
        curr_side = getattr(current, "side", None) if current is not None else None
        order_side = self._order_side(command)
        if curr_qty == 0 or not curr_side:
            return {"instrument_key": instrument_key, "side": order_side, "qty": command.qty}
        if curr_side == order_side:
            return {"instrument_key": instrument_key, "side": curr_side, "qty": curr_qty + command.qty}
        if command.qty < curr_qty:
            return {"instrument_key": instrument_key, "side": curr_side, "qty": curr_qty - command.qty}
        if command.qty == curr_qty:
            return {"instrument_key": instrument_key, "side": "FLAT", "qty": 0}
        return {"instrument_key": instrument_key, "side": order_side, "qty": command.qty - curr_qty}

    def evaluate_order(self, command: RiskOrderCommand, account: RiskAccountInput, positions: Optional[RiskPositionInput] = None, sensor_snapshot: Optional[RiskSensorSnapshot] = None, allow_reduction: bool = False, allow_kill_switch_reduction: bool = False) -> RiskEvaluationResult:
        original_qty = command.qty
        kill_switch_active = self._is_kill_switch_active
        if kill_switch_active and not allow_kill_switch_reduction:
            return RiskEvaluationResult(False, "DENY", original_qty, 0, "REJECTED_BY_KILL_SWITCH")
        if command.qty <= 0:
            return RiskEvaluationResult(False, "DENY", original_qty, 0, f"INVALID_ORDER_QTY: {command.qty}")
        if not bool(getattr(command, "allow_quantity_split", False)):
            try:
                enforce_order_quantity_limit(
                    command,
                    self.config.max_order_qty,
                    boundary="RiskEngine.evaluate_order",
                )
            except OrderQuantityLimitError as exc:
                return RiskEvaluationResult(False, "DENY", original_qty, 0, str(exc))
        realized_pnl = self._decimal(account.realized_pnl)
        total_loss = self._daily_realized_loss + abs(min(Decimal("0"), realized_pnl))
        max_daily_loss = self.config.max_daily_loss_krw
        if total_loss >= max_daily_loss and not (kill_switch_active and allow_kill_switch_reduction):
            return RiskEvaluationResult(False, "DENY", original_qty, 0, f"EXCEEDED_MAX_DAILY_LOSS: {total_loss:,.0f} >= {self.config.max_daily_loss_krw:,.0f} KRW")
        effective_cmd = command
        expected = self.calculate_expected_position(effective_cmd, positions)
        current_position = None
        if positions is not None:
            current_position = positions.positions.get(expected["instrument_key"])
            if current_position is None:
                command_symbol = str(getattr(effective_cmd, "symbol", "") or "").strip()
                if command_symbol:
                    current_position = positions.positions.get(command_symbol)
        current_qty = int(getattr(current_position, "qty", 0)) if current_position is not None else 0
        current_side = getattr(current_position, "side", None) if current_position is not None else None
        order_side = self._order_side(effective_cmd)
        is_pure_reduction = (
            current_qty > 0
            and current_side in {"BUY", "SELL"}
            and order_side in {"BUY", "SELL"}
            and current_side != order_side
            and effective_cmd.qty <= current_qty
            and expected["qty"] == current_qty - effective_cmd.qty
        )
        if kill_switch_active and not is_pure_reduction:
            return RiskEvaluationResult(False, "DENY", original_qty, 0, "REJECTED_BY_KILL_SWITCH")
        if is_pure_reduction:
            token = RiskApprovalToken(uuid.uuid4(), time.time_ns(), f"SIG-RISK-APPROVED-{effective_cmd.track_id}-{effective_cmd.client_order_id}")
            return RiskEvaluationResult(
                True, "ALLOW", original_qty, effective_cmd.qty, None,
                Decimal("0"),
                self._decimal(account.used_margin) / self._decimal(account.total_balance)
                if self._decimal(account.total_balance) > 0 else Decimal("1"),
                token, None,
            )
        if expected["qty"] > self.config.max_position_per_instrument:
            current_qty = int(getattr(current_position, "qty", 0)) if current_position is not None else 0
            remaining_capacity = self.config.max_position_per_instrument - current_qty
            if allow_reduction and 0 < remaining_capacity < effective_cmd.qty:
                effective_cmd = _replace_command_qty(effective_cmd, remaining_capacity)
            else:
                return RiskEvaluationResult(False, "DENY", original_qty, 0, f"EXCEEDED_INSTRUMENT_LIMIT: {expected['qty']} > {self.config.max_position_per_instrument}")
        required_margin = self._decimal(self.margin_engine.calculate_order_margin(effective_cmd))
        used_margin = self._decimal(account.used_margin)
        total_balance = self._decimal(account.total_balance)
        free_margin = self._decimal(account.free_margin)
        estimated_ratio = (used_margin + required_margin) / total_balance if total_balance > 0 else Decimal("1")
        if required_margin > free_margin:
            unit_margin = required_margin / effective_cmd.qty if effective_cmd.qty > 0 else Decimal("0")
            max_affordable_qty = int(free_margin / unit_margin) if unit_margin > 0 else 0
            if allow_reduction and 0 < max_affordable_qty < effective_cmd.qty:
                effective_cmd = _replace_command_qty(effective_cmd, max_affordable_qty)
                required_margin = self._decimal(self.margin_engine.calculate_order_margin(effective_cmd))
                estimated_ratio = (used_margin + required_margin) / total_balance if total_balance > 0 else Decimal("1")
            else:
                return RiskEvaluationResult(False, "DENY", original_qty, 0, f"INSUFFICIENT_FREE_MARGIN: req={required_margin:,.0f} > free={float(account.free_margin):,.0f} KRW", required_margin, estimated_ratio)
        if estimated_ratio > self.config.max_margin_utilization_ratio:
            return RiskEvaluationResult(False, "DENY", original_qty, 0, f"EXCEEDED_MAX_MARGIN_RATIO: {estimated_ratio:.2%} > {self.config.max_margin_utilization_ratio:.2%}", required_margin, estimated_ratio)
        if sensor_snapshot and sensor_snapshot.is_margin_diet_required and effective_cmd.tag_id != "RISK_HEDGE":
            return RiskEvaluationResult(False, "DENY", original_qty, 0, f"MARGIN_DIET_ACTIVE: Blocked new entry under {sensor_snapshot.reason}", required_margin, estimated_ratio)
        is_reduced = effective_cmd.qty < original_qty
        decision = "REDUCE" if is_reduced else "ALLOW"
        token = RiskApprovalToken(uuid.uuid4(), time.time_ns(), f"SIG-RISK-APPROVED-{effective_cmd.track_id}-{effective_cmd.client_order_id}")
        return RiskEvaluationResult(True, decision, original_qty, effective_cmd.qty, None, required_margin, estimated_ratio, token, effective_cmd if is_reduced else None)

class RiskGate:
    def __init__(
        self,
        risk_engine: RiskEngine,
        *,
        risk_guard_status_source: Optional[RiskGuardStatusSource] = None,
        validation_only_dynamic_risk_gate_adapter: object | None = None,
        validation_only_reduce_only_recovery_admission: ValidationOnlyReduceOnlyRecoveryAdmission | None = None,
    ):
        self.engine = risk_engine
        self.risk_guard_status_source = risk_guard_status_source
        self.validation_only_dynamic_risk_gate_adapter = validation_only_dynamic_risk_gate_adapter
        self.validation_only_reduce_only_recovery_admission = validation_only_reduce_only_recovery_admission
        self.last_evaluation_result: Optional[RiskEvaluationResult] = None
        self.last_dynamic_risk_result = None

    def _check_risk_guard(self) -> Optional[str]:
        if self.risk_guard_status_source is None:
            return "RISK_GUARD_STATUS_UNAVAILABLE"
        snapshot = self.risk_guard_status_source.snapshot()
        if snapshot is None:
            return "RISK_GUARD_STATUS_UNAVAILABLE"
        if not snapshot.admission_allowed:
            return f"RISK_GUARD_BLOCKED:{snapshot.reason}"
        return None

    def admit_order(self, command: RiskOrderCommand, account: RiskAccountInput, positions: Optional[RiskPositionInput] = None, sensor_snapshot: Optional[RiskSensorSnapshot] = None, allow_reduction: bool = False) -> tuple[bool, Optional[RiskApprovalToken], Optional[str]]:
        self.last_dynamic_risk_result = None
        recovery_admission = self.validation_only_reduce_only_recovery_admission
        recovery_allowed = bool(recovery_admission and recovery_admission.allows(command, positions))
        guard_reason = self._check_risk_guard()
        if guard_reason is not None and not recovery_allowed:
            self.last_evaluation_result = RiskEvaluationResult(False, "DENY", command.qty, 0, guard_reason)
            return False, None, guard_reason

        original_qty = int(command.qty)
        effective_command = command
        side_value = getattr(command, "side", None)
        side = getattr(side_value, "value", side_value)
        dynamic_adapter = self.validation_only_dynamic_risk_gate_adapter
        if dynamic_adapter is not None and not (allow_reduction or recovery_allowed):
            if side is None:
                reason = "DYNAMIC_RISK_ORDER_SIDE_REQUIRED"
                self.last_evaluation_result = RiskEvaluationResult(False, "DENY", original_qty, 0, reason)
                return False, None, reason
            side_token = str(side).upper()
            if side_token not in {"BUY", "SELL"}:
                reason = "DYNAMIC_RISK_ORDER_SIDE_UNSUPPORTED"
                self.last_evaluation_result = RiskEvaluationResult(False, "DENY", original_qty, 0, reason)
                return False, None, reason
            if side_token == "BUY":
                try:
                    dynamic_result = dynamic_adapter.evaluate(command, account, positions)
                except Exception as exc:  # noqa: BLE001 - risk adapter errors fail closed
                    reason = f"DYNAMIC_RISK_ADAPTER_FAILED:{type(exc).__name__}"
                    self.last_evaluation_result = RiskEvaluationResult(False, "DENY", original_qty, 0, reason)
                    return False, None, reason
                self.last_dynamic_risk_result = dynamic_result
                if dynamic_result is not None:
                    if (
                        getattr(dynamic_result, "validation_only", False) is not True
                        or getattr(dynamic_result, "order_submission_enabled", True) is not False
                    ):
                        reason = "DYNAMIC_RISK_RESULT_NOT_VALIDATION_ONLY"
                        self.last_evaluation_result = RiskEvaluationResult(False, "DENY", original_qty, 0, reason)
                        return False, None, reason
                    if (
                        getattr(dynamic_result, "verdict", None) != "VALIDATION_ONLY_ALLOW"
                        or int(getattr(dynamic_result, "computed_contracts", 0) or 0) <= 0
                    ):
                        verdict = str(getattr(dynamic_result, "verdict", "UNKNOWN"))
                        reasons = ",".join(getattr(dynamic_result, "reason_codes", ()) or ())
                        reason = f"DYNAMIC_RISK_{verdict}:{reasons}"
                        self.last_evaluation_result = RiskEvaluationResult(False, "DENY", original_qty, 0, reason)
                        return False, None, reason
                    effective_qty = min(original_qty, int(dynamic_result.computed_contracts))
                    if effective_qty <= 0:
                        reason = "DYNAMIC_RISK_ZERO_CAPACITY"
                        self.last_evaluation_result = RiskEvaluationResult(False, "DENY", original_qty, 0, reason)
                        return False, None, reason
                    if effective_qty < original_qty:
                        effective_command = _replace_command_qty(command, effective_qty)

        evaluate_kwargs = {"allow_reduction": allow_reduction or recovery_allowed}
        if recovery_allowed:
            evaluate_kwargs["allow_kill_switch_reduction"] = True
        result = self.engine.evaluate_order(
            effective_command,
            account,
            positions,
            sensor_snapshot,
            **evaluate_kwargs,
        )
        if result.is_approved and effective_command.qty < original_qty:
            reduced_command = (
                result.reduced_command
                if result.decision == "REDUCE" and result.reduced_command is not None
                else effective_command
            )
            result = dataclasses.replace(
                result,
                decision="REDUCE",
                original_qty=original_qty,
                reduced_command=reduced_command,
            )
        self.last_evaluation_result = result
        if result.is_approved and result.token is not None:
            return True, result.token, None
        return False, None, result.rejection_reason
