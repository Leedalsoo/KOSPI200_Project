from __future__ import annotations

from collections.abc import Callable, Mapping
from decimal import Decimal
import sqlite3
from typing import Any

from environments.high_speed.validation_only_dynamic_risk_engine import (
    DynamicRiskPolicy,
    DynamicRiskResult,
    evaluate_dynamic_risk,
    _result,
)

from environments.high_speed.validation_only_dynamic_risk_state_store import (
    SqliteValidationOnlyAccountRiskStateStore,
)

S6_STRATEGY_ID = "track6_daily_tail_insurance"
S9_STRATEGY_ID = "track9_event_overnight_insurance"


class ValidationOnlyDynamicRiskGateAdapter:
    """Adapt validation-only dynamic sizing to the standard RiskGate contract.

    Missing approved account limits are deliberately represented as null. The
    engine then returns zero capacity before it consumes any synthetic fallback.
    """

    validation_only = True
    order_submission_enabled = False

    def __init__(
        self,
        policies: Mapping[str, DynamicRiskPolicy],
        *,
        input_provider: Callable[[object, object, object], Mapping[str, Any]] | None = None,
        risk_state_store: SqliteValidationOnlyAccountRiskStateStore | None = None,
    ) -> None:
        self.policies = dict(policies)
        self.input_provider = input_provider
        self.risk_state_store = risk_state_store
        if not self.policies:
            raise ValueError("DYNAMIC_RISK_POLICY_MAP_REQUIRED")
        for strategy_id, policy in self.policies.items():
            if not isinstance(strategy_id, str) or not strategy_id.strip():
                raise ValueError("DYNAMIC_RISK_STRATEGY_ID_REQUIRED")
            if not isinstance(policy, DynamicRiskPolicy):
                raise TypeError("DYNAMIC_RISK_POLICY_TYPE_REQUIRED")
            if policy.validation_only is not True or policy.runtime_eligible is not False or policy.allow_live_orders is not False:
                raise ValueError("DYNAMIC_RISK_POLICY_MUST_REMAIN_VALIDATION_ONLY")

    def evaluate(self, command: object, account: object, positions: object) -> DynamicRiskResult | None:
        strategy_id = str(getattr(command, "track_id", "") or "").strip()
        if not strategy_id:
            raise ValueError("DYNAMIC_RISK_STRATEGY_ID_REQUIRED")
        policy = self.policies.get(strategy_id)
        if policy is None:
            raise ValueError("DYNAMIC_RISK_STRATEGY_NOT_CONFIGURED")
        inputs: Mapping[str, Any] = {}
        if self.input_provider is not None:
            inputs = self.input_provider(command, account, positions)
            if not isinstance(inputs, Mapping):
                raise TypeError("DYNAMIC_RISK_INPUT_PROVIDER_MAPPING_REQUIRED")
        if self.risk_state_store is not None:
            try:
                persisted = self.risk_state_store.load()
            except RuntimeError as exc:
                if not str(exc).startswith("A12_RISK_STATE_"):
                    raise
                return _result("VALIDATION_ONLY_RISK_STATE_CORRUPT", (str(exc),))
            if persisted is None:
                return _result("VALIDATION_ONLY_RISK_STATE_UNAVAILABLE", ("PERSISTED_ACCOUNT_RISK_STATE_REQUIRED",))
            if persisted.drawdown_stop_latched:
                return _result("VALIDATION_ONLY_STOP_LATCHED", (persisted.stop_reason or "PERSISTED_DRAWDOWN_STOP",))
            account_snapshot = inputs.get("account")
            if account_snapshot is None:
                account_snapshot = inputs.get("synthetic_fallback_account")
            if account_snapshot is None:
                return _result("VALIDATION_ONLY_INPUT_INCOMPLETE", ("ACCOUNT_SNAPSHOT_MISSING",))
            persisted_loss_values = (
                persisted.daily_realized_loss_krw,
                persisted.weekly_realized_loss_krw,
            )
            supplied_loss_values = (
                getattr(account_snapshot, "daily_realized_loss_krw", None),
                getattr(account_snapshot, "weekly_realized_loss_krw", None),
            )
            equity = getattr(account_snapshot, "equity_krw", None)
            supplied_peak_equity = getattr(account_snapshot, "peak_equity_krw", None)
            if supplied_loss_values != persisted_loss_values:
                return _result("VALIDATION_ONLY_RISK_STATE_MISMATCH", ("ACCOUNT_RISK_SNAPSHOT_NOT_RESTORED_FROM_PERSISTED_STATE",))
            # Pair legs may evaluate the same account snapshot sequentially. The first
            # leg can persist that snapshot's new high-water mark before the second
            # leg reads it. Accept the stale lower peak only when current equity is
            # already at or above the persisted peak, so no drawdown is hidden.
            if supplied_peak_equity != persisted.peak_equity_krw and not (
                isinstance(equity, int)
                and not isinstance(equity, bool)
                and isinstance(supplied_peak_equity, int)
                and not isinstance(supplied_peak_equity, bool)
                and 0 < supplied_peak_equity < persisted.peak_equity_krw <= equity
            ):
                return _result("VALIDATION_ONLY_RISK_STATE_MISMATCH", ("ACCOUNT_RISK_SNAPSHOT_NOT_RESTORED_FROM_PERSISTED_STATE",))
            peak_equity = persisted.peak_equity_krw
            if isinstance(equity, int) and not isinstance(equity, bool) and equity >= 0:
                # Persist each new high-water mark before evaluating later drawdown.
                # Otherwise a later loss can be measured against an obsolete peak.
                updated_peak_equity = max(peak_equity, equity)
                if updated_peak_equity > peak_equity:
                    try:
                        persisted = self.risk_state_store.save(
                            type(persisted)(
                                period_day=persisted.period_day,
                                period_week=persisted.period_week,
                                daily_realized_loss_krw=persisted.daily_realized_loss_krw,
                                weekly_realized_loss_krw=persisted.weekly_realized_loss_krw,
                                peak_equity_krw=updated_peak_equity,
                                drawdown_stop_latched=persisted.drawdown_stop_latched,
                                stop_reason=persisted.stop_reason,
                            )
                        )
                    except (RuntimeError, ValueError, sqlite3.Error) as exc:
                        return _result(
                            "VALIDATION_ONLY_RISK_STATE_CONFLICT",
                            (f"RISK_STATE_PEAK_WRITE_REJECTED:{type(exc).__name__}",),
                        )
                    peak_equity = persisted.peak_equity_krw
                drawdown = Decimal(peak_equity - equity) / Decimal(peak_equity)
                if drawdown >= policy.max_drawdown_ratio:
                    try:
                        self.risk_state_store.save(
                            type(persisted)(
                                period_day=persisted.period_day,
                                period_week=persisted.period_week,
                                daily_realized_loss_krw=persisted.daily_realized_loss_krw,
                                weekly_realized_loss_krw=persisted.weekly_realized_loss_krw,
                                peak_equity_krw=peak_equity,
                                drawdown_stop_latched=True,
                                stop_reason="MAX_DRAWDOWN_10_PERCENT",
                            )
                        )
                    except (RuntimeError, ValueError, sqlite3.Error) as exc:
                        return _result(
                            "VALIDATION_ONLY_RISK_STATE_CONFLICT",
                            (f"RISK_STATE_STOP_LATCH_WRITE_REJECTED:{type(exc).__name__}",),
                        )
                    return _result("VALIDATION_ONLY_STOP_LATCHED", ("MAX_DRAWDOWN_10_PERCENT",))
        return evaluate_dynamic_risk(
            strategy_id=strategy_id,
            account=inputs.get("account"),
            market=inputs.get("market"),
            contract=inputs.get("contract"),
            policy=policy,
            synthetic_fallback_account=inputs.get("synthetic_fallback_account"),
            synthetic_fallback_market=inputs.get("synthetic_fallback_market"),
            synthetic_fallback_contract=inputs.get("synthetic_fallback_contract"),
        )


def _fail_closed_policy() -> DynamicRiskPolicy:
    # Non-risk fields are inert placeholders: null daily/base limits make the
    # engine return POLICY_UNSET before any capacity calculation is attempted.
    return DynamicRiskPolicy(
        daily_loss_limit_krw=None,
        base_risk_fraction=None,
        strategy_allocation_weight=Decimal("0.50"),
        baseline_volatility=Decimal(20),
        max_spread_ratio=Decimal("0.20"),
        required_depth_contracts=2,
        minimum_days_to_expiry=4,
        max_quote_age_seconds=5,
        max_account_age_seconds=10,
        max_margin_utilization_ratio=Decimal("0.75"),
        max_drawdown_ratio=Decimal("0.20"),
        max_contracts_per_order=1,
        validation_only=True,
        runtime_eligible=False,
        allow_live_orders=False,
    )


def build_a11_fail_closed_dynamic_risk_gate_adapter() -> ValidationOnlyDynamicRiskGateAdapter:
    policy = _fail_closed_policy()
    return ValidationOnlyDynamicRiskGateAdapter(
        {
            S6_STRATEGY_ID: policy,
            S9_STRATEGY_ID: policy,
        }
    )

def build_a12_validation_dynamic_risk_gate_adapter(
    *, risk_state_store: SqliteValidationOnlyAccountRiskStateStore | None = None,
) -> ValidationOnlyDynamicRiskGateAdapter:
    """Build the approved A12 policy for synthetic validation only; S9 stays held."""
    policy = DynamicRiskPolicy(
        daily_loss_limit_krw=None,
        base_risk_fraction=None,
        strategy_allocation_weight=Decimal("1.0"),
        baseline_volatility=Decimal(20),
        max_spread_ratio=Decimal("0.20"),
        required_depth_contracts=2,
        minimum_days_to_expiry=4,
        max_quote_age_seconds=5,
        max_account_age_seconds=10,
        max_margin_utilization_ratio=Decimal("0.75"),
        max_drawdown_ratio=Decimal("0.10"),
        max_contracts_per_order=1,
        per_trade_risk_ratio=Decimal("0.005"),
        daily_loss_limit_ratio=Decimal("0.02"),
        weekly_loss_limit_ratio=Decimal("0.05"),
        max_concurrent_risk_ratio=Decimal("0.01"),
    )
    return ValidationOnlyDynamicRiskGateAdapter(
        {S6_STRATEGY_ID: policy}, risk_state_store=risk_state_store
    )
