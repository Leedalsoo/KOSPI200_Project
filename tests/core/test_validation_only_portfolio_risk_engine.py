from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace

import pytest

from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import RiskEngine
from core.risk.validation_only_portfolio_risk_engine import (
    SYNTHETIC_PORTFOLIO_MARGIN_CAP,
    SYNTHETIC_PORTFOLIO_MARGIN_POLICY_ID,
    ValidationOnlyPortfolioRiskEngine,
    require_stage13_portfolio_margin_policy,
)


class _MarginEngine:
    def calculate_order_margin(self, command):
        return Decimal("0")


def test_validation_engine_uses_separate_seventy_percent_cap_and_keeps_one_lot():
    sources = SimpleNamespace(source_name="SYNTHETIC:DERIVED_SCENARIO")
    engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=_MarginEngine(),
        synthetic_runtime_sources=sources,
        validation_only=True,
    )

    assert engine.validation_only is True
    assert engine.validation_policy_id == SYNTHETIC_PORTFOLIO_MARGIN_POLICY_ID
    assert engine.config.max_margin_utilization_ratio == Decimal("0.70")
    assert engine.config.max_order_qty == 1
    assert engine.sensor.config.max_margin_utilization_ratio == Decimal("0.70")


def test_operational_risk_engine_still_clamps_margin_to_global_fifty_percent():
    engine = RiskEngine(
        config=RiskConfig(
            max_order_qty=1,
            max_margin_utilization_ratio=Decimal("0.70"),
        ),
        margin_engine=_MarginEngine(),
    )

    assert engine.config.max_margin_utilization_ratio == Decimal("0.50")
    assert engine.config.max_order_qty == 1


@pytest.mark.parametrize(
    ("validation_only", "source_name", "expected"),
    [
        (False, "SYNTHETIC:DERIVED_SCENARIO", "PORTFOLIO_RISK_ENGINE_VALIDATION_ONLY_FLAG_REQUIRED"),
        (True, "KIS:LIVE", "PORTFOLIO_RISK_ENGINE_SYNTHETIC_SOURCE_REQUIRED"),
    ],
)
def test_validation_engine_rejects_non_validation_or_non_synthetic_context(
    validation_only, source_name, expected
):
    with pytest.raises(ValueError, match=expected):
        ValidationOnlyPortfolioRiskEngine(
            margin_engine=_MarginEngine(),
            synthetic_runtime_sources=SimpleNamespace(source_name=source_name),
            validation_only=validation_only,
        )


def test_validation_policy_cap_is_exactly_seventy_percent():
    assert SYNTHETIC_PORTFOLIO_MARGIN_CAP == Decimal("0.70")


def _build_bridge_bundle(margin_engine):
    from types import SimpleNamespace

    class _ExecutionOwner:
        def __init__(self):
            self.vssf_runtime = SimpleNamespace(margin_engine=margin_engine)

        def execute(self, *args, **kwargs):
            raise AssertionError("test bridge must not execute orders")

    owner = _ExecutionOwner()
    return SimpleNamespace(
        execution=SimpleNamespace(_authoritative_execute=owner.execute),
        broker=SimpleNamespace(),
    )


def test_virtual_bridge_accepts_only_matching_validation_engine_instance():
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    margin_engine = _MarginEngine()
    engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=margin_engine,
        synthetic_runtime_sources=SimpleNamespace(source_name="SYNTHETIC:DERIVED_SCENARIO"),
        validation_only=True,
    )
    bridge = VirtualMultiLegExecutionBridge(
        bundle=_build_bridge_bundle(margin_engine),
        run_id="stage12-validation-risk-engine-test",
        validation_only_portfolio_risk_engine=engine,
    )

    assert bridge.risk_gate.engine is engine
    assert bridge.risk_gate.engine.config.max_margin_utilization_ratio == Decimal("0.70")


def test_virtual_bridge_rejects_validation_engine_from_another_margin_engine():
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=_MarginEngine(),
        synthetic_runtime_sources=SimpleNamespace(source_name="SYNTHETIC:DERIVED_SCENARIO"),
        validation_only=True,
    )
    with pytest.raises(ValueError, match="PORTFOLIO_RISK_ENGINE_MUST_SHARE_VIRTUAL_MARGIN_ENGINE"):
        VirtualMultiLegExecutionBridge(
            bundle=_build_bridge_bundle(_MarginEngine()),
            run_id="stage12-validation-risk-engine-mismatch-test",
            validation_only_portfolio_risk_engine=engine,
        )


def test_virtual_bridge_rejects_operational_risk_engine_as_validation_override():
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    margin_engine = _MarginEngine()
    engine = RiskEngine(margin_engine=margin_engine)
    with pytest.raises(ValueError, match="PORTFOLIO_RISK_ENGINE_MUST_USE_VALIDATION_ONLY_IMPLEMENTATION"):
        VirtualMultiLegExecutionBridge(
            bundle=_build_bridge_bundle(margin_engine),
            run_id="stage12-validation-risk-engine-type-test",
            validation_only_portfolio_risk_engine=engine,
        )


def test_validation_engine_supports_explicit_fifty_percent_portfolio_baseline():
    sources = SimpleNamespace(source_name="SYNTHETIC:DERIVED_SCENARIO")
    engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=_MarginEngine(),
        synthetic_runtime_sources=sources,
        validation_only=True,
        margin_cap=Decimal("0.50"),
    )

    assert engine.validation_policy_id == "A23_SYNTHETIC_PORTFOLIO_MARGIN_50_V1"
    assert engine.config.max_margin_utilization_ratio == Decimal("0.50")
    assert engine.config.max_order_qty == 1
    assert engine.sensor.config.max_margin_utilization_ratio == Decimal("0.50")


def test_stage13_portfolio_policy_requires_explicit_fifty_percent_baseline():
    sources = SimpleNamespace(source_name="SYNTHETIC:DERIVED_SCENARIO")
    legacy_engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=_MarginEngine(),
        synthetic_runtime_sources=sources,
        validation_only=True,
    )
    with pytest.raises(ValueError, match="A23_STAGE13_REQUIRES_50_PERCENT_MARGIN_POLICY"):
        require_stage13_portfolio_margin_policy(legacy_engine)

    baseline_engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=_MarginEngine(),
        synthetic_runtime_sources=sources,
        validation_only=True,
        margin_cap=Decimal("0.50"),
    )
    require_stage13_portfolio_margin_policy(baseline_engine)


def test_validation_engine_rejects_unapproved_margin_cap():
    with pytest.raises(ValueError, match="PORTFOLIO_RISK_ENGINE_MARGIN_CAP_POLICY_NOT_APPROVED"):
        ValidationOnlyPortfolioRiskEngine(
            margin_engine=_MarginEngine(),
            synthetic_runtime_sources=SimpleNamespace(source_name="SYNTHETIC:DERIVED_SCENARIO"),
            validation_only=True,
            margin_cap=Decimal("0.60"),
        )
