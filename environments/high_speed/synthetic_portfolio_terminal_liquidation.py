from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Stage13TerminalLiquidationGroupResult:
    strategy_id: str
    group_id: str
    execution_result: Any
    closed_quantity: int


class SyntheticPortfolioTerminalLiquidator:
    """Close every remaining synthetic position group through the shared Virtual Runtime bridge."""

    def __init__(self, bridge: Any, *, max_attempts_per_group: int = 20) -> None:
        if max_attempts_per_group < 1:
            raise ValueError("STAGE13_TERMINAL_LIQUIDATION_ATTEMPT_LIMIT_INVALID")
        self.bridge = bridge
        self.max_attempts_per_group = int(max_attempts_per_group)

    @staticmethod
    def _group_remaining(lots: tuple[Any, ...], strategy_id: str, group_id: str) -> int:
        return sum(
            int(getattr(lot, "remaining_quantity", 0) or 0)
            for lot in lots
            if str(getattr(lot, "strategy_id", "")) == strategy_id
            and str(getattr(lot, "group_id", "")) == group_id
        )

    def liquidate(self) -> tuple[Stage13TerminalLiquidationGroupResult, ...]:
        initial_lots = tuple(self.bridge.position_lot_store.open_lots())
        group_keys = sorted({
            (str(lot.strategy_id), str(lot.group_id))
            for lot in initial_lots
            if int(getattr(lot, "remaining_quantity", 0) or 0) > 0
        })
        results: list[Stage13TerminalLiquidationGroupResult] = []
        for strategy_id, group_id in group_keys:
            execution_result = None
            initial_quantity = self._group_remaining(initial_lots, strategy_id, group_id)
            for _ in range(self.max_attempts_per_group):
                current_lots = tuple(self.bridge.position_lot_store.open_lots())
                before = self._group_remaining(current_lots, strategy_id, group_id)
                if before == 0:
                    break
                plan = self.bridge.build_close_plan_from_open_lots(
                    strategy_id=strategy_id,
                    purpose="STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION",
                    group_id=group_id,
                )
                if plan is None or not plan.legs or str(plan.group_id) != group_id:
                    raise RuntimeError("STAGE13_TERMINAL_LIQUIDATION_CLOSE_PLAN_INVALID")
                execution_result = self.bridge.execute(plan, group_plan=plan)
                if getattr(self.bridge, "pending_legs", ()):
                    self.bridge.process_pending_quotes()
                if getattr(self.bridge, "pending_legs", ()):
                    raise RuntimeError(
                        f"STAGE13_TERMINAL_LIQUIDATION_PENDING_CLOSE_UNRESOLVED:{strategy_id}:{group_id}"
                    )
                after_lots = tuple(self.bridge.position_lot_store.open_lots())
                after = self._group_remaining(after_lots, strategy_id, group_id)
                if after == 0:
                    break
                if after >= before:
                    raise RuntimeError(
                        f"STAGE13_TERMINAL_LIQUIDATION_NO_PROGRESS:{strategy_id}:{group_id}:{before}:{after}"
                    )
            remaining = self._group_remaining(tuple(self.bridge.position_lot_store.open_lots()), strategy_id, group_id)
            if remaining:
                raise RuntimeError(f"STAGE13_TERMINAL_LIQUIDATION_GROUP_NOT_FLAT:{strategy_id}:{group_id}:{remaining}")
            results.append(Stage13TerminalLiquidationGroupResult(
                strategy_id=strategy_id,
                group_id=group_id,
                execution_result=execution_result,
                closed_quantity=initial_quantity,
            ))
        remaining_lots = tuple(self.bridge.position_lot_store.open_lots())
        if remaining_lots:
            raise RuntimeError("STAGE13_TERMINAL_LIQUIDATION_ACCOUNT_NOT_FLAT")
        if getattr(self.bridge, "pending_legs", ()):
            raise RuntimeError("STAGE13_TERMINAL_LIQUIDATION_PENDING_ORDERS_REMAIN")
        execution_owner = self.bridge.bundle.execution._authoritative_execute.__self__
        positions = getattr(execution_owner.vssf_runtime.account, "positions", {})
        nonzero_positions = {
            str(instrument_id): str(position.get("qty", 0))
            for instrument_id, position in positions.items()
            if int(position.get("qty", 0) or 0) != 0
        }
        if nonzero_positions:
            raise RuntimeError(
                f"STAGE13_TERMINAL_LIQUIDATION_ACCOUNT_POSITION_NOT_FLAT:{nonzero_positions}"
            )
        return tuple(results)
