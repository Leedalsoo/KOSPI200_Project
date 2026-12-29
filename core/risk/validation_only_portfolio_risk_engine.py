"""Explicit synthetic-only portfolio risk engine for multi-strategy validation.

This validation-only boundary supports only explicitly named 50% and 70%
synthetic portfolio policies. The operational RiskEngine and USER_PARAMETERS
remain unchanged and fail closed at the configured global limit.
"""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import Any

from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import RiskEngine
from core.risk.risk_sensor import RiskSensor


SYNTHETIC_PORTFOLIO_MARGIN_50_POLICY_ID = "A23_SYNTHETIC_PORTFOLIO_MARGIN_50_V1"
SYNTHETIC_PORTFOLIO_MARGIN_50_CAP = Decimal("0.50")
SYNTHETIC_PORTFOLIO_MARGIN_POLICY_ID = "A23_SYNTHETIC_PORTFOLIO_MARGIN_70_V1"
SYNTHETIC_PORTFOLIO_MARGIN_CAP = Decimal("0.70")
_ALLOWED_PORTFOLIO_MARGIN_POLICIES = {
    SYNTHETIC_PORTFOLIO_MARGIN_50_CAP: SYNTHETIC_PORTFOLIO_MARGIN_50_POLICY_ID,
    SYNTHETIC_PORTFOLIO_MARGIN_CAP: SYNTHETIC_PORTFOLIO_MARGIN_POLICY_ID,
}


class ValidationOnlyPortfolioRiskEngine(RiskEngine):
    """RiskEngine variant gated to synthetic virtual-account simulations."""

    def __init__(
        self,
        *,
        margin_engine: Any,
        synthetic_runtime_sources: Any,
        validation_only: bool,
        margin_cap: Decimal = SYNTHETIC_PORTFOLIO_MARGIN_CAP,
    ) -> None:
        source_name = str(getattr(synthetic_runtime_sources, "source_name", "") or "")
        normalized_margin_cap = Decimal(str(margin_cap))
        policy_id = _ALLOWED_PORTFOLIO_MARGIN_POLICIES.get(normalized_margin_cap)
        if policy_id is None:
            raise ValueError("PORTFOLIO_RISK_ENGINE_MARGIN_CAP_POLICY_NOT_APPROVED")
        if validation_only is not True:
            raise ValueError("PORTFOLIO_RISK_ENGINE_VALIDATION_ONLY_FLAG_REQUIRED")
        if not source_name.startswith("SYNTHETIC:"):
            raise ValueError("PORTFOLIO_RISK_ENGINE_SYNTHETIC_SOURCE_REQUIRED")
        if margin_engine is None:
            raise ValueError("PORTFOLIO_RISK_ENGINE_MARGIN_ENGINE_REQUIRED")

        # Let the operational engine apply every current global limit first.
        # Only the margin ceiling is then replaced by this explicit validation
        # policy; max_order_qty and all other risk controls remain unchanged.
        super().__init__(
            config=RiskConfig(
                max_order_qty=1,
                max_margin_utilization_ratio=normalized_margin_cap,
            ),
            margin_engine=margin_engine,
        )
        self.config = replace(
            self.config,
            max_order_qty=1,
            max_margin_utilization_ratio=normalized_margin_cap,
        )
        self.sensor = RiskSensor(self.config)
        self.validation_only = True
        self.validation_policy_id = policy_id
        self.margin_cap = normalized_margin_cap
        self.synthetic_source_name = source_name


def require_stage13_portfolio_margin_policy(engine: Any) -> None:
    """Require the explicitly approved 50% baseline for Stage13 portfolio runs."""
    if not isinstance(engine, ValidationOnlyPortfolioRiskEngine):
        raise ValueError("A23_STAGE13_PORTFOLIO_RISK_ENGINE_REQUIRED")
    if (
        engine.margin_cap != SYNTHETIC_PORTFOLIO_MARGIN_50_CAP
        or engine.validation_policy_id != SYNTHETIC_PORTFOLIO_MARGIN_50_POLICY_ID
    ):
        raise ValueError("A23_STAGE13_REQUIRES_50_PERCENT_MARGIN_POLICY")
