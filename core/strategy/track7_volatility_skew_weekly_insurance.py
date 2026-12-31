from contracts.trading_date import format_trading_date
from dataclasses import dataclass, replace
from decimal import Decimal
from datetime import datetime, timedelta
from typing import Sequence
from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
from contracts.analytics import AnalyticsSnapshot, AnalyticsStatus
from contracts.types import MultiLegExecutionPlan
from core.strategy.contracts import Signal, StrategyContext, StrategyFeatureRequirement
from core.strategy.multi_leg_plan import ExecutionLeg
from core.strategy.strategy_execution_proposal import StrategyExecutionProposal

from contracts.order_quantity_limit import require_order_quantity_within_selected_limit


@dataclass(frozen=True)
class Track7ExecutionInput:
    strategy_id: str
    expiry: str
    reference_price: Decimal
    put_strike: Decimal
    call_strike: Decimal
    contract_multiplier: Decimal

    def __post_init__(self) -> None:
        try:
            object.__setattr__(self, "expiry", require_exact_option_expiry(self.expiry))
        except CanonicalOptionExpiryError as exc:
            raise ValueError("OPTION_EXPIRY_EXACT_DATE_REQUIRED") from exc

@dataclass(frozen=True)
class Track7State:
    insurance_active: bool = False
    entry_pending: bool = False
    bought_date: str | None = None
    expiry: str | None = None
    reference_price: Decimal = Decimal("0")
    put_strike: Decimal = Decimal("0")
    call_strike: Decimal = Decimal("0")
    contract_multiplier: Decimal = Decimal("0")
    peak_profit: Decimal = Decimal("0")
    put_entry_fill_price: Decimal | None = None
    put_entry_filled_at: datetime | None = None
    call_entry_fill_price: Decimal | None = None
    put_peak_mark: Decimal = Decimal("0")
    call_peak_mark: Decimal = Decimal("0")
    put_open: bool = False
    call_open: bool = False
    entry_stage: str = "IDLE"
    entry_group_id: str | None = None
    entry_block_reason: str | None = None
    call_client_order_id: str | None = None
    call_submitted_at: datetime | None = None
    entry_cancel_requested: bool = False
    entry_cancel_reason: str | None = None

    def __post_init__(self) -> None:
        if self.expiry:
            try:
                object.__setattr__(self, "expiry", require_exact_option_expiry(self.expiry))
            except CanonicalOptionExpiryError as exc:
                raise ValueError("OPTION_EXPIRY_EXACT_DATE_REQUIRED") from exc

class Track7VolatilitySkewWeeklyInsurance:
    strategy_id = "track7_volatility_skew_weekly_insurance"
    version = "1.0"
    INSURANCE_QTY = 1
    STRIKE_OFFSET = Decimal("12.5")
    TRAILING_DRAWDOWN = Decimal("0.10")
    PER_LEG_STOP_MULTIPLE = Decimal("0.50")
    PER_LEG_TRAILING_ACTIVATION_MULTIPLE = Decimal("2.0")
    s7_call_followup_timeout_minutes = 10
    s7_entry_cutoff_time = "15:00:00"
    s7_expiry_close_time = 1510
    s7_volatility_entry_multiplier = Decimal("1.3")
    CONFIGURABLE_PARAMETERS = (
        "STRIKE_OFFSET", "TRAILING_DRAWDOWN", "PER_LEG_STOP_MULTIPLE",
        "PER_LEG_TRAILING_ACTIVATION_MULTIPLE", "s7_call_followup_timeout_minutes",
        "s7_entry_cutoff_time", "s7_expiry_close_time", "s7_volatility_entry_multiplier",
    )

    def __init__(
        self,
        insurance_qty: int = INSURANCE_QTY,
        *,
        runtime_config_verified: bool = False,
        risk_limits_available: bool = False,
    ) -> None:
        # Rank selection, timeout split and aggregate risk remain provisional/null.
        self.runtime_config_verified = runtime_config_verified
        self.risk_limits_available = risk_limits_available
        self.insurance_qty = require_order_quantity_within_selected_limit(insurance_qty, context="S7_INSURANCE_QTY")
        self._legacy_state = Track7State()
        self._active_expiry: str | None = None
        self._states_by_expiry: dict[str, Track7State] = {}
        self._group_expiry: dict[str, str] = {}
        self._legacy_exit_pending = False
        self._exit_pending_expiries: set[str] = set()

    def _entry_cutoff_reached(self, value: datetime) -> bool:
        return value.strftime("%H:%M:%S") >= self.s7_entry_cutoff_time

    def _call_followup_timeout_reached(self, put_entry_filled_at: datetime | None, now_kst: datetime) -> bool:
        if put_entry_filled_at is None or put_entry_filled_at.tzinfo is None:
            return False
        kst = __import__("zoneinfo").ZoneInfo("Asia/Seoul")
        return now_kst >= put_entry_filled_at.astimezone(kst) + timedelta(minutes=self.s7_call_followup_timeout_minutes)

    def _expiry_close_reached(self, value: datetime) -> bool:
        return value.hour * 100 + value.minute >= self.s7_expiry_close_time

    def _volatility_entry_allowed(self, active_vol: Decimal, base_vol: Decimal) -> bool:
        return base_vol > 0 and active_vol >= base_vol * self.s7_volatility_entry_multiplier

    def _per_leg_stop_reached(self, mark: Decimal, entry_fill: Decimal) -> bool:
        return mark <= entry_fill * self.PER_LEG_STOP_MULTIPLE

    def _per_leg_trailing_triggered(self, entry_fill: Decimal, peak: Decimal, mark: Decimal) -> bool:
        return (
            peak >= entry_fill * self.PER_LEG_TRAILING_ACTIVATION_MULTIPLE
            and mark <= peak * (Decimal("1") - self.TRAILING_DRAWDOWN)
        )

    @property
    def state(self) -> Track7State:
        if self._active_expiry is not None:
            return self._states_by_expiry.get(
                self._active_expiry, Track7State(expiry=self._active_expiry)
            )
        return self._legacy_state

    @state.setter
    def state(self, value: Track7State) -> None:
        if value.expiry is not None:
            self._active_expiry = value.expiry
            self._states_by_expiry[value.expiry] = value
        else:
            self._active_expiry = None
            self._legacy_state = value

    @property
    def _exit_pending(self) -> bool:
        if self._active_expiry is None:
            return self._legacy_exit_pending
        return self._active_expiry in self._exit_pending_expiries

    @_exit_pending.setter
    def _exit_pending(self, value: bool) -> None:
        if self._active_expiry is None:
            self._legacy_exit_pending = bool(value)
        elif value:
            self._exit_pending_expiries.add(self._active_expiry)
        else:
            self._exit_pending_expiries.discard(self._active_expiry)

    def _activate_expiry(self, expiry: str | None) -> None:
        if expiry is None:
            self._active_expiry = None
            return
        canonical = require_exact_option_expiry(expiry)
        self._active_expiry = canonical
        self._states_by_expiry.setdefault(canonical, Track7State(expiry=canonical))

    def _bind_group(self, group_id: str) -> None:
        expiry = self.state.expiry
        if expiry is None:
            return
        existing = self._group_expiry.get(group_id)
        if existing is not None and existing != expiry:
            raise ValueError("TRACK7_GROUP_EXPIRY_CONFLICT")
        self._group_expiry[group_id] = expiry

    def feature_requirements(self) -> Sequence[StrategyFeatureRequirement]:
        return tuple(StrategyFeatureRequirement(k, "tick", 1.0, frozenset({AnalyticsStatus.AVAILABLE}))
                     for k in ("price.last", "calendar.is_new_week_start", "calendar.is_expiry_day",
                               "volatility.active", "volatility.base",
                               "options.track7_put_mark_price", "options.track7_call_mark_price"))

    def initialize(self, context: StrategyContext) -> None:
        self.reset()

    def on_market_state(self, context: StrategyContext) -> None:
        return None

    def reset(self) -> None:
        self._legacy_state = Track7State()
        self._active_expiry = None
        self._states_by_expiry.clear()
        self._group_expiry.clear()
        self._legacy_exit_pending = False
        self._exit_pending_expiries.clear()

    def _reset_active_expiry(self) -> None:
        expiry = self._active_expiry
        if expiry is None:
            self._legacy_state = Track7State()
            self._legacy_exit_pending = False
            return
        self._states_by_expiry.pop(expiry, None)
        self._exit_pending_expiries.discard(expiry)
        self._group_expiry = {
            group_id: group_expiry
            for group_id, group_expiry in self._group_expiry.items()
            if group_expiry != expiry
        }

    def mark_exit_pending(self) -> None:
        self._exit_pending = True

    def on_execution_result(self, purpose: str, result: object) -> None:
        """Route fills to the expiry state bound to the execution group."""
        group_id = getattr(result, "group_id", None)
        if group_id:
            expiry = self._group_expiry.get(str(group_id))
            if expiry is None:
                return
            self._activate_expiry(expiry)
        reports = tuple(getattr(result, "reports", ()) or ())
        if purpose in {"WEEKLY_INSURANCE_ENTRY_PUT", "WEEKLY_INSURANCE_ENTRY_CALL"} and self.state.entry_pending:
            expected_group = self.state.entry_group_id
            observed_group = str(group_id or "")
            if not expected_group or observed_group != expected_group:
                self.state = replace(self.state, entry_stage="BLOCKED", entry_block_reason="TRACK7_ENTRY_RESULT_GROUP_ID_MISMATCH")
                return
            leg_id = "put" if purpose.endswith("_PUT") else "call"
            report = next((item for item in reversed(reports) if str(getattr(item, "leg_id", "")).lower() == leg_id), None)
            if report is None:
                self.state = replace(self.state, entry_stage="BLOCKED", entry_block_reason=f"TRACK7_{leg_id.upper()}_ENTRY_REPORT_MISSING")
                return
            raw_status = getattr(report, "status", "")
            status = str(getattr(raw_status, "value", raw_status)).upper()
            filled = int(getattr(report, "filled_quantity", 0) or 0)
            remaining = int(getattr(report, "remaining_quantity", max(0, self.insurance_qty - filled)) or 0)
            if status in {"NEW", "PENDING", "PARTIALLY_FILLED", "ACCEPTED", "UNKNOWN", "RECONCILIATION_REQUIRED"} and remaining > 0:
                if leg_id == "call" and self.state.entry_stage == "CALL_PENDING":
                    client_order_id = getattr(report, "client_order_id", None)
                    submitted_at = getattr(report, "submitted_at", None)
                    if not client_order_id or not isinstance(submitted_at, datetime) or submitted_at.tzinfo is None:
                        self.state = replace(
                            self.state, entry_block_reason="TRACK7_CALL_TIMEOUT_METADATA_MISSING",
                        )
                    else:
                        self.state = replace(
                            self.state, call_client_order_id=str(client_order_id),
                            call_submitted_at=submitted_at,
                        )
                return
            fill_price = getattr(report, "execution_price", None)
            valid_fill = (
                status == "FILLED" and filled == self.insurance_qty and remaining == 0
                and bool(getattr(report, "execution_id", None))
                and isinstance(getattr(report, "execution_timestamp", None), datetime)
                and getattr(report, "execution_timestamp").tzinfo is not None
                and isinstance(fill_price, Decimal) and fill_price > 0
                and not bool(getattr(result, "position_flat", True))
            )
            if not valid_fill:
                reason = str(getattr(report, "rejected_reason", "") or f"TRACK7_{leg_id.upper()}_ENTRY_NOT_FULLY_FILLED:{status}")
                blocked_stage = "BLOCKED"
                if leg_id == "call" and self.state.put_open:
                    blocked_stage = (
                        "BLOCKED_U17" if self.state.entry_cancel_reason == "15:00_CUTOFF"
                        else "BLOCKED_U16"
                    )
                self.state = replace(
                    self.state, entry_stage=blocked_stage,
                    entry_block_reason=reason, put_open=self.state.put_open or (leg_id == "put" and filled > 0),
                    call_open=self.state.call_open or (leg_id == "call" and filled > 0),
                    entry_pending=True,
                )
                return
            if leg_id == "put":
                if self.state.entry_stage != "PUT_PENDING":
                    self.state = replace(self.state, entry_stage="BLOCKED", entry_block_reason="TRACK7_PUT_FILL_STAGE_MISMATCH")
                    return
                self.state = replace(
                    self.state, put_open=True, put_entry_fill_price=fill_price,
                    put_entry_filled_at=report.execution_timestamp,
                    put_peak_mark=fill_price, entry_stage="CALL_READY", entry_block_reason=None,
                    call_client_order_id=None, call_submitted_at=None,
                    entry_cancel_requested=False, entry_cancel_reason=None,
                )
                return
            if (self.state.entry_stage != "CALL_PENDING" or not self.state.put_open
                    or self.state.put_entry_fill_price is None
                    or not bool(getattr(result, "group_complete", False))):
                self.state = replace(self.state, entry_stage="BLOCKED_U16", entry_block_reason="TRACK7_CALL_FILL_WITHOUT_RECONCILED_PUT_GROUP")
                return
            self.state = replace(
                self.state, insurance_active=True, entry_pending=False, entry_stage="COMPLETE",
                call_open=True, call_entry_fill_price=fill_price, call_peak_mark=fill_price,
                entry_block_reason=None, call_client_order_id=None,
                call_submitted_at=None, entry_cancel_requested=False,
                entry_cancel_reason=None,
            )
            return
        if purpose == "WEEKLY_INSURANCE_ENTRY" and self.state.entry_pending:
            by_leg = {str(getattr(report, "leg_id", "")).lower(): report for report in reports}
            put = by_leg.get("put")
            call = by_leg.get("call")
            def valid_fill(report) -> bool:
                return bool(report) and str(getattr(report, "status", "")).upper() == "FILLED" and int(getattr(report, "filled_quantity", 0) or 0) == self.insurance_qty and int(getattr(report, "remaining_quantity", -1)) == 0 and bool(getattr(report, "execution_id", None)) and getattr(report, "execution_timestamp", None) is not None and isinstance(getattr(report, "execution_price", None), Decimal)
            if valid_fill(put) and valid_fill(call) and bool(getattr(result, "group_complete", False)) and not bool(getattr(result, "position_flat", True)):
                self.state = replace(self.state, insurance_active=True, entry_pending=False, entry_stage="COMPLETE",
                    put_entry_fill_price=put.execution_price, call_entry_fill_price=call.execution_price,
                    put_peak_mark=put.execution_price, call_peak_mark=call.execution_price,
                    put_open=True, call_open=True)
            return
        if purpose in {"WEEKLY_INSURANCE_CLOSE_PUT", "WEEKLY_INSURANCE_CLOSE_CALL"} and self._exit_pending:
            if reports and all(str(getattr(r, "status", "")).upper() == "FILLED" and int(getattr(r, "filled_quantity", 0) or 0) == self.insurance_qty and int(getattr(r, "remaining_quantity", -1)) == 0 and bool(getattr(r, "execution_id", None)) and getattr(r, "execution_timestamp", None) is not None for r in reports):
                self.state = replace(self.state, put_open=False if purpose.endswith("_PUT") else self.state.put_open,
                    call_open=False if purpose.endswith("_CALL") else self.state.call_open)
                self._exit_pending = False
                if not self.state.put_open and not self.state.call_open and bool(getattr(result, "position_flat", False)):
                    self._reset_active_expiry()
            return
        if purpose == "WEEKLY_INSURANCE_CLOSE" and self._exit_pending and bool(getattr(result, "group_complete", False)) and bool(getattr(result, "position_flat", False)):
            self._reset_active_expiry()
        # Partial/unknown outcomes stay pending; do not silently reopen entry evaluation.

    @staticmethod
    def _metric(snapshot: AnalyticsSnapshot, key: str):
        m = snapshot.get(key)
        if m is None or m.status is not AnalyticsStatus.AVAILABLE:
            return None
        return m.value

    @staticmethod
    def _execution_input(context: StrategyContext) -> Track7ExecutionInput | None:
        payload = getattr(getattr(context, "input", None), "payload", None)
        return payload if isinstance(payload, Track7ExecutionInput) else None

    def _close_signal(self, reason: str, *, option_type: str | None = None) -> Signal:
        if option_type == "PUT":
            tag_id, strike = "WEEKLY_INSURANCE_CLOSE_PUT", self.state.put_strike
        elif option_type == "CALL":
            tag_id, strike = "WEEKLY_INSURANCE_CLOSE_CALL", self.state.call_strike
        else:
            tag_id, strike = "WEEKLY_INSURANCE_CLOSE", self.state.put_strike
        self._exit_pending = True
        return Signal(self.strategy_id, "CLOSE_WEEKLY_INSURANCE", 1.0, reason,
            execution_proposal=StrategyExecutionProposal(
                proposed_quantity=self.insurance_qty, asset_type="OPTION", side="SELL",
                track_id=self.strategy_id, tag_id=tag_id,
                option_type=option_type or "PUT", strike=strike))

    def lifecycle_clock_action(self, now: datetime):
        """Cancel a working sequential CALL at its 10-minute deadline or 15:00 cutoff."""
        state = self.state
        if (state.entry_stage != "CALL_PENDING" or not state.put_open
                or not state.call_client_order_id or state.entry_cancel_requested):
            return None
        if not isinstance(now, datetime) or now.tzinfo is None:
            return None
        kst = now.astimezone(__import__("zoneinfo").ZoneInfo("Asia/Seoul"))
        if self._entry_cutoff_reached(kst):
            reason = "15:00_CUTOFF"
        elif self._call_followup_timeout_reached(state.put_entry_filled_at, kst):
            reason = "TIMEOUT_10M"
        else:
            return None
        self.state = replace(
            state, entry_cancel_requested=True, entry_cancel_reason=reason,
            entry_block_reason=f"TRACK7_CALL_CANCEL_REQUESTED:{reason}",
        )
        return type("Track7LifecycleAction", (), {
            "kind": "CANCEL_AND_RECONCILE",
            "client_order_id": state.call_client_order_id,
            "reason": reason,
        })()

    def cancel_reconciliation_retry(self) -> None:
        """Permit a later clock tick to retry when cancel/query did not reach terminal state."""
        if self.state.entry_stage == "CALL_PENDING":
            self.state = replace(self.state, entry_cancel_requested=False)

    def _call_entry_signal(self, as_of: datetime | None) -> Sequence[Signal]:
        if self.state.entry_stage != "CALL_READY":
            return ()
        if not isinstance(as_of, datetime) or as_of.tzinfo is None:
            self.state = replace(self.state, entry_stage="BLOCKED_U16", entry_block_reason="TRACK7_PUT_FILL_OR_RUNTIME_TIMESTAMP_UNAVAILABLE")
            return ()
        kst_as_of = as_of.astimezone(__import__("zoneinfo").ZoneInfo("Asia/Seoul"))
        if self._entry_cutoff_reached(kst_as_of):
            self.state = replace(self.state, entry_stage="BLOCKED_U17", entry_block_reason="TRACK7_CALL_FOLLOWUP_AFTER_1500_CUTOFF_UNRESOLVED")
            return ()
        put_filled_at = self.state.put_entry_filled_at
        if put_filled_at is None or put_filled_at.tzinfo is None:
            self.state = replace(self.state, entry_stage="BLOCKED_U16", entry_block_reason="TRACK7_PUT_FILL_TIMESTAMP_UNAVAILABLE")
            return ()
        if self._call_followup_timeout_reached(put_filled_at, kst_as_of):
            self.state = replace(self.state, entry_stage="BLOCKED_U16", entry_block_reason="TRACK7_CALL_FOLLOWUP_AFTER_PUT_FILL_10M_TIMEOUT")
            return ()
        return (Signal(self.strategy_id, "BUY_WEEKLY_INSURANCE_CALL", 1.0, "SEQUENTIAL_ENTRY_PUT_FILLED",
            execution_proposal=StrategyExecutionProposal(
                proposed_quantity=self.insurance_qty, asset_type="OPTION", side="BUY",
                track_id=self.strategy_id, tag_id="WEEKLY_INSURANCE_ENTRY_CALL",
                option_type="CALL", strike=self.state.call_strike)),)

    def _open_leg_exit_signals(self, context: StrategyContext) -> Sequence[Signal]:
        as_of = context.analytics.as_of
        if not isinstance(as_of, datetime):
            return ()
        kst_as_of = (as_of.astimezone(__import__("zoneinfo").ZoneInfo("Asia/Seoul"))
                     if as_of.tzinfo is not None else as_of)
        # A partial sequential entry remains risk-managed. At the existing expiry
        # cutoff, close only the leg(s) that actually filled; never invent the
        # rejected counterpart or change the U16/U17 no-retry rule.
        if (self.state.expiry == kst_as_of.strftime("%Y%m%d")
                and self._expiry_close_reached(kst_as_of)):
            if self.state.put_open and self.state.call_open:
                return (self._close_signal("WEEKLY_EXACT_EXPIRY_15:10"),)
            if self.state.put_open:
                return (self._close_signal("WEEKLY_EXACT_EXPIRY_15:10", option_type="PUT"),)
            if self.state.call_open:
                return (self._close_signal("WEEKLY_EXACT_EXPIRY_15:10", option_type="CALL"),)
        put_mark = self._metric(context.analytics, "options.track7_put_mark_price")
        call_mark = self._metric(context.analytics, "options.track7_call_mark_price")
        if isinstance(put_mark, Decimal) and self.state.put_open and self.state.put_entry_fill_price is not None:
            peak = max(self.state.put_peak_mark, put_mark)
            self.state = replace(self.state, put_peak_mark=peak)
            if self._per_leg_stop_reached(put_mark, self.state.put_entry_fill_price):
                return (self._close_signal("PUT_LEG_50PCT_STOP", option_type="PUT"),)
            if self._per_leg_trailing_triggered(self.state.put_entry_fill_price, peak, put_mark):
                return (self._close_signal("PUT_LEG_2X_ARMED_10PCT_DRAWDOWN", option_type="PUT"),)
        if isinstance(call_mark, Decimal) and self.state.call_open and self.state.call_entry_fill_price is not None:
            peak = max(self.state.call_peak_mark, call_mark)
            self.state = replace(self.state, call_peak_mark=peak)
            if self._per_leg_stop_reached(call_mark, self.state.call_entry_fill_price):
                return (self._close_signal("CALL_LEG_50PCT_STOP", option_type="CALL"),)
            if self._per_leg_trailing_triggered(self.state.call_entry_fill_price, peak, call_mark):
                return (self._close_signal("CALL_LEG_2X_ARMED_10PCT_DRAWDOWN", option_type="CALL"),)
        return ()

    def evaluate(self, context: StrategyContext) -> Sequence[Signal]:
        if context.strategy_id != self.strategy_id or context.analytics is None:
            return ()
        execution_input = self._execution_input(context)
        if execution_input is not None:
            self._activate_expiry(execution_input.expiry)
        if self._exit_pending:
            return ()
        if self.state.put_open or self.state.call_open:
            exit_signals = self._open_leg_exit_signals(context)
            if exit_signals:
                return exit_signals
        if self.state.entry_pending:
            if self.state.entry_stage != "CALL_READY":
                return ()
            return self._call_entry_signal(getattr(context.analytics, "as_of", None))
        if self.state.insurance_active:
            return ()
        if not self.runtime_config_verified or not self.risk_limits_available:
            return ()
        # Approved spec: no new entry/retry at or after the group-start day's 15:00 cutoff.
        if self._entry_cutoff_reached(context.analytics.as_of):
            return ()
        if self._metric(context.analytics, "calendar.is_new_week_start") is not True:
            return ()
        active_vol = self._metric(context.analytics, "volatility.active")
        base_vol = self._metric(context.analytics, "volatility.base")
        if not isinstance(active_vol, Decimal) or not isinstance(base_vol, Decimal) or not self._volatility_entry_allowed(active_vol, base_vol):
            return ()
        contract = self._execution_input(context)
        if contract is None or contract.contract_multiplier <= 0:
            return ()
        self.state = replace(self.state, insurance_active=False, entry_pending=True,
            bought_date=format_trading_date(context.analytics.as_of.date()), expiry=contract.expiry,
            reference_price=contract.reference_price, put_strike=contract.put_strike,
            call_strike=contract.call_strike, contract_multiplier=contract.contract_multiplier,
            peak_profit=Decimal("0"), put_open=False, call_open=False,
            entry_stage="PUT_READY", entry_group_id=None, entry_block_reason=None)
        return (Signal(self.strategy_id, "BUY_WEEKLY_INSURANCE_PUT", 1.0,
            f"NEW_WEEK:{self.state.bought_date};REF:{contract.reference_price};PUT:{contract.put_strike};CALL:{contract.call_strike}",
            execution_proposal=StrategyExecutionProposal(
                proposed_quantity=self.insurance_qty, asset_type="OPTION", side="BUY",
                track_id=self.strategy_id, tag_id="WEEKLY_INSURANCE_ENTRY_PUT",
                option_type="PUT", strike=contract.put_strike)),)

    def build_execution_plan(self, group_id: str, *, proposal: StrategyExecutionProposal) -> MultiLegExecutionPlan:
        if proposal.option_type not in {"PUT", "CALL"} or proposal.strike is None:
            raise ValueError("TRACK7_EXECUTION_PROPOSAL_CONTRACT_REQUIRED")
        side = str(proposal.side).upper()
        if side == "BUY":
            if not self.runtime_config_verified or not self.risk_limits_available or not self.state.entry_pending:
                raise ValueError("TRACK7_CONFIG_OR_RISK_GATE_BLOCKED")
            if proposal.tag_id == "WEEKLY_INSURANCE_ENTRY_PUT":
                if self.state.entry_stage != "PUT_READY" or proposal.option_type != "PUT" or Decimal(str(proposal.strike)) != self.state.put_strike:
                    raise ValueError("TRACK7_PUT_ENTRY_STAGE_OR_IDENTITY_MISMATCH")
                self._bind_group(group_id)
                self.state = replace(self.state, entry_stage="PUT_PENDING", entry_group_id=group_id)
                return MultiLegExecutionPlan(group_id=group_id, strategy_id=self.strategy_id,
                    purpose="WEEKLY_INSURANCE_ENTRY_PUT",
                    legs=(ExecutionLeg("put", "BUY", self.insurance_qty, "PUT", self.state.put_strike),))
            if proposal.tag_id == "WEEKLY_INSURANCE_ENTRY_CALL":
                if (self.state.entry_stage != "CALL_READY" or not self.state.entry_group_id
                        or proposal.option_type != "CALL" or Decimal(str(proposal.strike)) != self.state.call_strike):
                    raise ValueError("TRACK7_CALL_ENTRY_STAGE_OR_IDENTITY_MISMATCH")
                entry_group_id = self.state.entry_group_id
                self._bind_group(entry_group_id)
                self.state = replace(self.state, entry_stage="CALL_PENDING")
                return MultiLegExecutionPlan(group_id=entry_group_id, strategy_id=self.strategy_id,
                    purpose="WEEKLY_INSURANCE_ENTRY_CALL",
                    legs=(ExecutionLeg("call", "BUY", self.insurance_qty, "CALL", self.state.call_strike),))
            # Legacy two-leg proposal remains available to older callers/tests only.
            if proposal.tag_id == "WEEKLY_INSURANCE_ENTRY" and proposal.option_type == "PUT" and Decimal(str(proposal.strike)) == self.state.put_strike:
                self._bind_group(group_id)
                self.state = replace(self.state, entry_stage="PUT_PENDING", entry_group_id=group_id)
                return MultiLegExecutionPlan(group_id=group_id, strategy_id=self.strategy_id,
                    purpose="WEEKLY_INSURANCE_ENTRY",
                    legs=(ExecutionLeg("put", "BUY", self.insurance_qty, "PUT", self.state.put_strike),
                          ExecutionLeg("call", "BUY", self.insurance_qty, "CALL", self.state.call_strike)))
            raise ValueError("TRACK7_EXECUTION_STRIKE_MISMATCH")
        if side == "SELL":
            self._exit_pending = True
            if proposal.tag_id == "WEEKLY_INSURANCE_CLOSE_PUT":
                if proposal.option_type != "PUT" or Decimal(str(proposal.strike)) != self.state.put_strike:
                    raise ValueError("TRACK7_PUT_CLOSE_IDENTITY_MISMATCH")
                self._bind_group(group_id)
                return MultiLegExecutionPlan(group_id=group_id, strategy_id=self.strategy_id,
                    purpose="WEEKLY_INSURANCE_CLOSE_PUT",
                    legs=(ExecutionLeg("put","SELL",self.insurance_qty,"PUT",self.state.put_strike),))
            if proposal.tag_id == "WEEKLY_INSURANCE_CLOSE_CALL":
                if proposal.option_type != "CALL" or Decimal(str(proposal.strike)) != self.state.call_strike:
                    raise ValueError("TRACK7_CALL_CLOSE_IDENTITY_MISMATCH")
                self._bind_group(group_id)
                return MultiLegExecutionPlan(group_id=group_id, strategy_id=self.strategy_id,
                    purpose="WEEKLY_INSURANCE_CLOSE_CALL",
                    legs=(ExecutionLeg("call","SELL",self.insurance_qty,"CALL",self.state.call_strike),))
            if proposal.option_type != "PUT" or Decimal(str(proposal.strike)) != self.state.put_strike:
                raise ValueError("TRACK7_EXECUTION_STRIKE_MISMATCH")
            self._bind_group(group_id)
            return MultiLegExecutionPlan(group_id=group_id, strategy_id=self.strategy_id,
                purpose="WEEKLY_INSURANCE_CLOSE",
                legs=(ExecutionLeg("put","SELL",self.insurance_qty,"PUT",self.state.put_strike),
                      ExecutionLeg("call","SELL",self.insurance_qty,"CALL",self.state.call_strike)))
        raise ValueError("TRACK7_EXECUTION_SIDE_REQUIRED")
