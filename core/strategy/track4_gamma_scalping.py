from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional, Sequence

from contracts.analytics import AnalyticsStatus
from core.strategy.contracts import NonExecutionEvent, Signal, StrategyContext, StrategyFeatureRequirement, validate_strategy_features
from core.strategy.strategy_execution_proposal import StrategyExecutionProposal
from core.instrument.strike_rules import round_to_strike_tick
from core.market.session_policy import MarketSessionPolicy
from core.risk.delta_hedge_quantity import delta_to_mini_futures_qty
from contracts.order_quantity_limit import effective_max_order_qty


@dataclass(frozen=True)
class Track4MarketInput:
    """Strategy-specific context; common observations are consumed from AnalyticsSnapshot."""
    observed_at: datetime
    current_price: Decimal
    active_vol: Decimal
    base_vol: Decimal
    time_str: str
    current_delta: Decimal
    current_gamma: Decimal
    current_pnl: Decimal
    current_equity: Decimal
    price_history: Sequence[Decimal]
    premium_spent: Optional[Decimal] = None
    accumulated_gamma_profit: Optional[Decimal] = None
    theta_decay_cost: Optional[Decimal] = None
    current_theta: Optional[Decimal] = None
    max_hedge_qty: int | None = None
    # Signed MINI quantities for this run/strategy/group/instrument only.
    # pending_hedge_qty is the net signed remaining quantity of non-terminal orders.
    # The caller must reconcile identity/status; None means unavailable or ambiguous.
    actual_hedge_qty: int | None = None
    pending_hedge_qty: int | None = None
    # Exact S4-owned option inventory matching the Greeks instrument.
    owned_option_quantity: int | None = None


@dataclass
class Track4State:
    basecamp_active: bool = False
    active_hedge_qty: int = 0
    scalp_high_pnl: Decimal = Decimal("0")
    is_active: bool = False


class Track4GammaScalping:
    strategy_id = "track4_gamma_scalping"
    version = "1.0"

    def __init__(
        self,
        equity_threshold: Decimal = Decimal("0"),
        *,
        enabled: bool = False,
        capital_gate_min: Decimal | None = None,
        risk_limits_available: bool = False,
    ):
        self.equity_threshold = equity_threshold
        self.enabled = enabled
        self.capital_gate_min = capital_gate_min
        self.risk_limits_available = risk_limits_available
        self.state = Track4State()
        self._exit_pending = False
        self._hedge_exit_latched = False

    def initialize(self, context: StrategyContext) -> None:
        self.reset()

    def on_market_state(self, context: StrategyContext) -> None:
        return None

    def on_execution_result(self, purpose: str, result: object) -> None:
        if purpose not in {"UNWIND_FUT_HEDGE", "PROFIT_TAKEN_TRAILING_STOP", "GAMMA_REBALANCE_CLOSE"} or not self._exit_pending:
            return
        if not bool(getattr(result, "group_complete", False)) or int(getattr(result, "pending_legs", 0) or 0) > 0:
            return
        if bool(getattr(result, "position_flat", False)):
            self.state.active_hedge_qty = 0
            self.state.scalp_high_pnl = Decimal("0")
            self.state.is_active = False
            self._hedge_exit_latched = False
        else:
            # Continue a confirmed multi-contract unwind with a new one-lot order
            # only after the previous order is terminal and reconciled.
            self._hedge_exit_latched = True
        self._exit_pending = False

    def feature_requirements(self):
        return tuple(
            StrategyFeatureRequirement(key, "tick", 1.0, frozenset({AnalyticsStatus.AVAILABLE}))
            for key in (
                "volatility.active",
                "volatility.base",
                "volatility.ratio",
                "options.delta",
                "portfolio.current_pnl",
                "portfolio.equity",
                "price.tick_deadband",
            )
        )

    @staticmethod
    def atm_strike(price: Decimal) -> Decimal:
        return round_to_strike_tick(price)

    def evaluate_basecamp(self, data: Track4MarketInput, *, active_vol: Decimal, base_vol: Decimal) -> Sequence[Signal]:
        if self.state.basecamp_active or data.time_str >= MarketSessionPolicy.text(MarketSessionPolicy.MARKET_CUTOFF):
            return ()
        atm = self.atm_strike(data.current_price)
        if active_vol <= base_vol * Decimal("0.85"):
            self.state.basecamp_active = True
            return (Signal(self.strategy_id, "BUILD", 1.0, f"WIDE_BASECAMP call={atm + Decimal('2.5')} put={atm - Decimal('2.5')}", kind="NON_EXECUTION", non_execution_event=NonExecutionEvent("BASECAMP_BUILD", "TRACK4_BASECAMP_STATE_ONLY", {"call": atm + Decimal("2.5"), "put": atm - Decimal("2.5")})),)
        if active_vol >= base_vol * Decimal("1.30"):
            self.state.basecamp_active = True
            return (Signal(self.strategy_id, "BUILD", 1.0, f"ATM_BASECAMP call={atm} put={atm}", kind="NON_EXECUTION", non_execution_event=NonExecutionEvent("BASECAMP_BUILD", "TRACK4_BASECAMP_STATE_ONLY", {"call": atm, "put": atm})),)
        return ()

    def evaluate_delta_hedge(
        self,
        data: Track4MarketInput,
        *,
        delta: Decimal,
        deadband: Decimal,
        equity: Decimal,
        max_hedge_qty: int | None = None,
        actual_hedge_qty: int | None = None,
        pending_hedge_qty: int | None = None,
    ) -> Sequence[Signal]:
        if self._exit_pending:
            return ()
        if (
            not isinstance(actual_hedge_qty, int) or isinstance(actual_hedge_qty, bool)
            or not isinstance(pending_hedge_qty, int) or isinstance(pending_hedge_qty, bool)
        ):
            return ()
        if self._hedge_exit_latched or equity < self.equity_threshold:
            self._hedge_exit_latched = True
            self.state.active_hedge_qty = 0
            if pending_hedge_qty != 0:
                return ()
            if actual_hedge_qty == 0:
                self._hedge_exit_latched = False
                self.state.is_active = False
                return ()
            side = "SELL" if actual_hedge_qty > 0 else "BUY"
            qty = min(abs(actual_hedge_qty), effective_max_order_qty())
            self._exit_pending = True
            return (Signal(
                self.strategy_id, side, 1.0,
                f"UNWIND_FUT_HEDGE one_lot_step qty={qty} actual={actual_hedge_qty}",
                execution_proposal=StrategyExecutionProposal(
                    proposed_quantity=qty, asset_type="FUTURES", requested_price=None,
                    side=side, track_id=self.strategy_id, tag_id="UNWIND_FUT_HEDGE",
                    option_type=None, strike=None,
                ),
            ),)
        self.state.is_active = True
        if max_hedge_qty is None or max_hedge_qty <= 0:
            return ()
        if abs(delta) <= deadband:
            target_signed_qty = 0
        else:
            target_abs_qty = min(delta_to_mini_futures_qty(abs(delta)), max_hedge_qty)
            target_signed_qty = -target_abs_qty if delta > 0 else target_abs_qty
        self.state.active_hedge_qty = target_signed_qty
        # Keep the target visible while an order is unresolved, but never stack
        # another order until its terminal report has been reconciled.
        if pending_hedge_qty != 0:
            return ()
        projected_signed_qty = actual_hedge_qty + pending_hedge_qty
        adjustment = target_signed_qty - projected_signed_qty
        if adjustment == 0:
            return ()
        hedge_side = "BUY" if adjustment > 0 else "SELL"
        # A move into the deadband is an actual hedge close, not a no-op.
        # Route it through the open-lot close path so the fill reduces the owned lot.
        closing_to_flat = target_signed_qty == 0 and actual_hedge_qty != 0
        qty = min(abs(adjustment), effective_max_order_qty())
        if closing_to_flat:
            self._exit_pending = True
        tag = "GAMMA_REBALANCE_CLOSE" if closing_to_flat else "GAMMA_REBALANCE"
        return (Signal(
            self.strategy_id,
            hedge_side,
            1.0,
            f"{tag} target_qty={target_signed_qty} adjustment={adjustment} order_qty={qty} delta={delta} band={deadband}",
            execution_proposal=StrategyExecutionProposal(
                proposed_quantity=qty, asset_type="FUTURES", requested_price=None, side=hedge_side,
                track_id=self.strategy_id, tag_id=tag, option_type=None, strike=None
            ),
        ),)

    def evaluate_profit_trailing(
        self, data: Track4MarketInput, *, current_pnl: Decimal, premium_spent: Optional[Decimal],
        actual_hedge_qty: int | None = None, pending_hedge_qty: int | None = None,
    ) -> Sequence[Signal]:
        self.state.scalp_high_pnl = max(self.state.scalp_high_pnl, current_pnl)
        high = self.state.scalp_high_pnl
        if high <= Decimal("30000") or premium_spent is None:
            return ()
        ratio = high / max(Decimal("1"), premium_spent)
        trailing = Decimal("0.90") if ratio >= Decimal("2.0") else Decimal("0.88") if ratio >= Decimal("1.3") else Decimal("0.85")
        if current_pnl > high * trailing:
            return ()
        self._hedge_exit_latched = True
        if (not isinstance(actual_hedge_qty, int) or isinstance(actual_hedge_qty, bool)
                or not isinstance(pending_hedge_qty, int) or isinstance(pending_hedge_qty, bool)
                or pending_hedge_qty != 0 or actual_hedge_qty == 0 or self._exit_pending):
            return ()
        side = "SELL" if actual_hedge_qty > 0 else "BUY"
        qty = min(abs(actual_hedge_qty), effective_max_order_qty())
        self.state.active_hedge_qty = 0
        self._exit_pending = True
        return (Signal(
            self.strategy_id, "CLOSE", 1.0,
            f"PROFIT_TAKEN_TRAILING_STOP high={high} ratio={trailing};ONE_LOT_STEP qty={qty}",
            execution_proposal=StrategyExecutionProposal(
                proposed_quantity=qty, asset_type="FUTURES", requested_price=None, side=side,
                track_id=self.strategy_id, tag_id="PROFIT_TAKEN_TRAILING_STOP",
                option_type=None, strike=None,
            ),
        ),)

    def evaluate(self, context: StrategyContext) -> Sequence[Signal]:
        # Approved S4 specification keeps the strategy disabled until a separate
        # activation decision and authoritative capital/margin gate are supplied.
        # Missing capital gate must not be interpreted as zero capital requirement.
        if not self.enabled or self.capital_gate_min is None or not self.risk_limits_available:
            return ()
        data = context.input.payload if context.input is not None else None
        analytics = context.analytics
        if not isinstance(data, Track4MarketInput) or analytics is None or context.strategy_id != self.strategy_id or self._exit_pending:
            return ()
        if not isinstance(data.owned_option_quantity, int) or isinstance(data.owned_option_quantity, bool) or data.owned_option_quantity <= 0:
            return ()
        metrics = validate_strategy_features(self.feature_requirements(), analytics)
        if any(metric.status is not AnalyticsStatus.AVAILABLE or metric.value is None for metric in metrics):
            return ()
        active_vol = Decimal(str(analytics.get("volatility.active").value))
        base_vol = Decimal(str(analytics.get("volatility.base").value))
        delta = Decimal(str(analytics.get("options.delta").value))
        deadband = Decimal(str(analytics.get("price.tick_deadband").value))
        equity = Decimal(str(analytics.get("portfolio.equity").value))
        current_pnl = Decimal(str(analytics.get("portfolio.current_pnl").value))
        premium_metric = analytics.get("portfolio.premium_spent")
        premium_spent = None if premium_metric is None or premium_metric.value is None else Decimal(str(premium_metric.value))
        signals = list(self.evaluate_basecamp(data, active_vol=active_vol, base_vol=base_vol))
        trailing = self.evaluate_profit_trailing(
            data, current_pnl=current_pnl, premium_spent=premium_spent,
            actual_hedge_qty=data.actual_hedge_qty, pending_hedge_qty=data.pending_hedge_qty,
        )
        if trailing:
            return tuple((*signals, *trailing))
        signals.extend(self.evaluate_delta_hedge(
            data, delta=delta, deadband=deadband, equity=equity,
            max_hedge_qty=data.max_hedge_qty, actual_hedge_qty=data.actual_hedge_qty,
            pending_hedge_qty=data.pending_hedge_qty,
        ))
        return tuple(signals)

    def reset(self) -> None:
        self.state = Track4State()
        self._exit_pending = False
        self._hedge_exit_latched = False
