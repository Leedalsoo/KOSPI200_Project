from types import SimpleNamespace

import pytest

from application.composition.validation_only_composite_order_gate import (
    ValidationOnlyCompositeOrderGate,
)


def test_composite_gate_dispatches_to_strategy_specific_gate():
    calls = []
    gate = ValidationOnlyCompositeOrderGate(
        gates_by_strategy_id={
            "S7": lambda plan, prepared: calls.append((plan.strategy_id, prepared)),
            "S8": lambda plan, prepared: calls.append((plan.strategy_id, prepared)),
        },
    )
    prepared = [("leg",)]

    gate(SimpleNamespace(strategy_id="S7"), prepared)
    gate(SimpleNamespace(strategy_id="S8"), prepared)

    assert calls == [("S7", prepared), ("S8", prepared)]


def test_composite_gate_allows_only_explicitly_ungated_strategy_ids():
    gate = ValidationOnlyCompositeOrderGate(
        gates_by_strategy_id={"S7": lambda plan, prepared: None},
        ungated_strategy_ids={"S1", "S4"},
    )

    assert gate(SimpleNamespace(strategy_id="S1"), []) is None
    assert gate(SimpleNamespace(strategy_id="S4"), []) is None
    with pytest.raises(ValueError, match="COMPOSITE_ORDER_GATE_STRATEGY_NOT_CONFIGURED:S9"):
        gate(SimpleNamespace(strategy_id="S9"), [])


def test_composite_gate_rejects_overlapping_or_invalid_gate_configuration():
    with pytest.raises(ValueError, match="COMPOSITE_ORDER_GATE_STRATEGY_CANNOT_BE_GATED_AND_UNGATED"):
        ValidationOnlyCompositeOrderGate(
            gates_by_strategy_id={"S7": lambda plan, prepared: None},
            ungated_strategy_ids={"S7"},
        )
    with pytest.raises(ValueError, match="COMPOSITE_ORDER_GATE_CALLABLE_REQUIRED"):
        ValidationOnlyCompositeOrderGate(gates_by_strategy_id={"S7": None})
    with pytest.raises(ValueError, match="COMPOSITE_ORDER_GATE_SCOPE_REQUIRED"):
        ValidationOnlyCompositeOrderGate(gates_by_strategy_id={})
