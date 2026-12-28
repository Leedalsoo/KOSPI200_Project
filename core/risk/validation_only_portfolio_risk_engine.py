"""Explicit synthetic-only portfolio risk engine for multi-strategy validation.

This is the sole opt-in boundary that may use a 70% margin ceiling. The
operational RiskEngine and USER_PARAMETERS remain unchanged and fail closed
at the configured global limit.
"""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import Any

from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import RiskEngine
from core.risk.risk_sensor import RiskSensor


SYNTHETIC_PORTFOLIO_MARGIN_POLICY_ID = "A23_SYNTHETIC_PORTFOLIO_MARGIN_70_V1"
SYNTHETIC_PORTFOLIO_MARGIN_CAP = Decimal("0.70")


class ValidationOnlyPortfolioRiskEngine(RiskEngine):
    """RiskEngine variant gated to synthetic virtual-account simulations."""

    def __init__(
        self,
        *,
        margin_engine: Any,
        synthetic_runtime_sources: Any,
        validation_only: bool,
    ) -> None:
        source_name = str(getattr(synthetic_runtime_sources, "source_name", "") or "")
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
                max_margin_utilization_ratio=SYNTHETIC_PORTFOLIO_MARGIN_CAP,
            ),
            margin_engine=margin_engine,
        )
        self.config = replace(
            self.config,
            max_order_qty=1,
            max_margin_utilization_ratio=SYNTHETIC_PORTFOLIO_MARGIN_CAP,
        )
        self.sensor = RiskSensor(self.config)
        self.validation_only = True
        self.validation_policy_id = SYNTHETIC_PORTFOLIO_MARGIN_POLICY_ID
        self.synthetic_source_name = source_name
