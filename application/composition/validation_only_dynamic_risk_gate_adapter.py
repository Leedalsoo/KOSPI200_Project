from __future__ import annotations

from collections.abc import Callable, Mapping
from decimal import Decimal
from typing import Any

from environments.high_speed.validation_only_dynamic_risk_engine import (
    DynamicRiskPolicy,
    DynamicRiskResult,
    evaluate_dynamic_risk,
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
    ) -> None:
        self.policies = dict(policies)
        self.input_provider = input_provider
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
