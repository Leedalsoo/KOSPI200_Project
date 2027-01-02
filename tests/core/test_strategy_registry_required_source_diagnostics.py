from __future__ import annotations

import pytest

from core.strategy.contracts import StrategyContext, StrategyInput
from core.strategy.standard_registry import build_standard_strategy_registry
from core.strategy.track1_tail_defense import Track1TailDefense


def test_prepare_reports_all_missing_required_sources_in_one_diagnostic() -> None:
    registry = build_standard_strategy_registry()
    context = StrategyContext(
        market_state=None,
        strategy_id="Strategy_3_StatArb",
        input=StrategyInput(
            data_status={
                "track3": "AVAILABLE",
                "source": "VirtualExchange.VMS+VirtualBroker.VSSF",
            }
        ),
    )

    with pytest.raises(ValueError) as raised:
        registry.prepare("Strategy_3_StatArb", "1.0", context)

    message = str(raised.value)
    assert message.startswith("STRATEGY_REQUIRED_SOURCE_UNAVAILABLE:Strategy_3_StatArb:")
    assert "common_analytics=STATUS_UNDECLARED" in message
    assert "authoritative_futures_identity=STATUS_UNDECLARED" in message
    assert "execution_totals=STATUS_UNDECLARED" in message
    assert "contract_multiplier=STATUS_UNDECLARED" in message


def test_registry_accepts_synthetic_required_sources_only_in_explicit_validation_only_context() -> None:
    registry = build_standard_strategy_registry()
    required = {
        "common_analytics": "AVAILABLE",
        "authoritative_futures_identity": "SYNTHETIC_VALIDATION_ONLY",
        "execution_totals": "AVAILABLE",
        "contract_multiplier": "AVAILABLE",
        "validation_only": True,
        "production_runtime_eligible": False,
    }
    context = StrategyContext(
        market_state=None,
        strategy_id="Strategy_3_StatArb",
        input=StrategyInput(data_status=required),
    )
    strategy = registry.prepare("Strategy_3_StatArb", "1.0", context)
    assert strategy.strategy_id == "Strategy_3_StatArb"

    production_context = StrategyContext(
        market_state=None,
        strategy_id="Strategy_3_StatArb",
        input=StrategyInput(data_status={**required, "validation_only": False, "production_runtime_eligible": True}),
    )
    with pytest.raises(ValueError, match="authoritative_futures_identity=SYNTHETIC_VALIDATION_ONLY"):
        registry.prepare("Strategy_3_StatArb", "1.0", production_context)


def test_registry_allows_explicit_synthetic_validation_only_sources_for_s3_and_s5() -> None:
    registry = build_standard_strategy_registry()
    cases = (
        ("Strategy_3_StatArb", "1.0", ("authoritative_futures_identity",)),
        (
            "track5_gap_divergence",
            "2.0",
            ("authoritative_option_contract", "authoritative_futures_identity"),
        ),
    )
    for strategy_id, version, synthetic_sources in cases:
        definition = registry.definition_for(strategy_id, version)
        assert definition is not None
        data_status = {source: "AVAILABLE" for source in definition.required_sources}
        for source in synthetic_sources:
            data_status[source] = "SYNTHETIC_VALIDATION_ONLY"
        data_status.update(validation_only=True, production_runtime_eligible=False)
        context = StrategyContext(
            market_state=None,
            strategy_id=strategy_id,
            input=StrategyInput(data_status=data_status),
        )
        assert registry.prepare(strategy_id, version, context).strategy_id == strategy_id

        production_status = {**data_status, "validation_only": False, "production_runtime_eligible": True}
        production_context = StrategyContext(
            market_state=None,
            strategy_id=strategy_id,
            input=StrategyInput(data_status=production_status),
        )
        for source in synthetic_sources:
            with pytest.raises(ValueError, match=f"{source}=SYNTHETIC_VALIDATION_ONLY"):
                registry.prepare(strategy_id, version, production_context)


def test_track1_manifest_matches_current_code_and_configuration_contract() -> None:
    registry = build_standard_strategy_registry()
    strategy = registry.get(Track1TailDefense.strategy_id, Track1TailDefense.version)
    definition = registry.definition_for(Track1TailDefense.strategy_id, Track1TailDefense.version)

    assert definition is not None
    assert definition.code_version == strategy.version == "1.2.0"
    assert set(definition.parameters) == set(Track1TailDefense.CONFIGURABLE_PARAMETERS)
    assert definition.supported_exit_modes == ()
