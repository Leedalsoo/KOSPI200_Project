"""Fail-closed dispatcher for strategy-scoped synthetic order validation."""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any


class ValidationOnlyCompositeOrderGate:
    """Dispatch each strategy's prepared order group to its own policy gate.

    Strategies without a dedicated group gate must be explicitly listed in
    ``ungated_strategy_ids``. This prevents a missing adapter from silently
    bypassing validation when the portfolio composition changes.
    """

    def __init__(
        self,
        *,
        gates_by_strategy_id: Mapping[str, Callable[[Any, list[tuple]], None]],
        ungated_strategy_ids: Iterable[str] = (),
    ) -> None:
        gates = {str(key).strip(): value for key, value in gates_by_strategy_id.items()}
        if any(not key for key in gates):
            raise ValueError("COMPOSITE_ORDER_GATE_STRATEGY_ID_REQUIRED")
        if any(not callable(value) for value in gates.values()):
            raise ValueError("COMPOSITE_ORDER_GATE_CALLABLE_REQUIRED")
        ungated = frozenset(str(value).strip() for value in ungated_strategy_ids)
        if "" in ungated:
            raise ValueError("COMPOSITE_ORDER_GATE_UNGATED_STRATEGY_ID_REQUIRED")
        overlap = set(gates).intersection(ungated)
        if overlap:
            raise ValueError("COMPOSITE_ORDER_GATE_STRATEGY_CANNOT_BE_GATED_AND_UNGATED")
        if not gates and not ungated:
            raise ValueError("COMPOSITE_ORDER_GATE_SCOPE_REQUIRED")
        self.gates_by_strategy_id = gates
        self.ungated_strategy_ids = ungated

    def __call__(self, plan: Any, prepared: list[tuple]) -> None:
        strategy_id = str(getattr(plan, "strategy_id", "") or "").strip()
        if not strategy_id:
            raise ValueError("COMPOSITE_ORDER_GATE_PLAN_STRATEGY_ID_REQUIRED")
        gate = self.gates_by_strategy_id.get(strategy_id)
        if gate is not None:
            gate(plan, prepared)
            return
        if strategy_id in self.ungated_strategy_ids:
            return
        raise ValueError(f"COMPOSITE_ORDER_GATE_STRATEGY_NOT_CONFIGURED:{strategy_id}")
