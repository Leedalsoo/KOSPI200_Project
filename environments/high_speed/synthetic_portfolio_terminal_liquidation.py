from __future__ import annotations

from dataclasses import dataclass, replace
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
                # S9's validation adapter and strategy callback require the
                # strategy-owned close purpose; the generic Stage13 purpose is
                # still used for every other strategy.
                close_purpose = (
                    "OVERNIGHT_INSURANCE_CLOSE"
                    if strategy_id == "track9_event_overnight_insurance"
                    else "STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION"
                )
                plan = self.bridge.build_close_plan_from_open_lots(
                    strategy_id=strategy_id,
                    purpose=close_purpose,
                    group_id=group_id,
                )
                if plan is None or not plan.legs or str(plan.group_id) != group_id:
                    raise RuntimeError("STAGE13_TERMINAL_LIQUIDATION_CLOSE_PLAN_INVALID")
                # A prior strategy-owned close intent can have the same group/leg
                # identity but was rejected at an earlier quote timestamp. Bridge
                # idempotency correctly replays that report unless a new explicit
                # attempt identity is supplied. Terminal liquidation is a distinct
                # close attempt; derive its sequence from the durable group report
                # history so a restored run cannot reuse the rejected client ID.
                prior_reports = tuple(getattr(self.bridge, "groups", {}).get(group_id, ()))
                terminal_attempt_id = f"STAGE13-TERMINAL-LIQUIDATION-{len(prior_reports) + 1:04d}"
                if hasattr(plan, "__dataclass_fields__"):
                    plan = replace(plan, attempt_id=terminal_attempt_id)
                else:
                    setattr(plan, "attempt_id", terminal_attempt_id)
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

def liquidate_strategy_expiry_snapshot(
    bridge: Any,
    *,
    strategy_id: str,
    expiry_scope: str | None,
    horizon_day: str,
    execute_plan: Any,
    on_execution_result: Any | None = None,
) -> tuple[dict[str, Any], ...]:
    """Close one strategy's due option lots while their declared terminal quotes are fresh."""
    if not str(strategy_id).strip() or len(str(horizon_day)) != 8 or not str(horizon_day).isdigit():
        raise ValueError("STAGE13_EXPIRY_SNAPSHOT_SCOPE_INVALID")
    lots = tuple(bridge.position_lot_store.open_lots())
    eligible = [
        lot for lot in lots
        if str(getattr(lot, "strategy_id", "")) == str(strategy_id)
        and int(getattr(lot, "remaining_quantity", 0) or 0) > 0
        and (
            str(getattr(getattr(lot, "instrument_identity", None), "expiry", "")) == str(expiry_scope)
            if expiry_scope is not None
            else str(getattr(getattr(lot, "instrument_identity", None), "expiry", "")) >= str(horizon_day)
        )
    ]
    expiry_values = sorted({str(lot.instrument_identity.expiry) for lot in eligible})
    results: list[dict[str, Any]] = []
    for expiry in expiry_values:
        before = sum(
            int(getattr(lot, "remaining_quantity", 0) or 0)
            for lot in tuple(bridge.position_lot_store.open_lots())
            if str(getattr(lot, "strategy_id", "")) == str(strategy_id)
            and str(getattr(getattr(lot, "instrument_identity", None), "expiry", "")) == expiry
        )
        plan = bridge.build_close_plan_from_open_lots(
            strategy_id=strategy_id,
            purpose="TRAP_CLOSE",
            asset_type="OPTION",
            expiry=expiry,
            leg_id_prefix="close",
        )
        if plan is None or not getattr(plan, "legs", ()) or str(getattr(plan, "strategy_id", strategy_id)) != str(strategy_id):
            raise RuntimeError(f"STAGE13_EXPIRY_SNAPSHOT_CLOSE_PLAN_INVALID:{strategy_id}:{expiry}")
        execution_result = execute_plan(plan)
        if on_execution_result is not None:
            on_execution_result(str(strategy_id), str(plan.purpose), execution_result)
        after = sum(
            int(getattr(lot, "remaining_quantity", 0) or 0)
            for lot in tuple(bridge.position_lot_store.open_lots())
            if str(getattr(lot, "strategy_id", "")) == str(strategy_id)
            and str(getattr(getattr(lot, "instrument_identity", None), "expiry", "")) == expiry
        )
        if after >= before or after != 0:
            raise RuntimeError(
                f"STAGE13_EXPIRY_SNAPSHOT_CLOSE_NO_PROGRESS:{strategy_id}:{expiry}:{before}:{after}"
            )
        reports = tuple(getattr(execution_result, "reports", ()) or ())
        results.append({
            "strategy_id": str(strategy_id),
            "expiry": expiry,
            "group_id": str(getattr(plan, "group_id", "")),
            "closed_quantity": before,
            "leg_count": len(plan.legs),
            "filled_quantity": sum(int(getattr(item, "filled_quantity", 0) or 0) for item in reports),
        })
    return tuple(results)



def publish_s4_futures_quotes_for_batch(
    order_book: Any, ticks: tuple[Any, ...], *, market: Any | None = None,
) -> int:
    """Publish timestamp-matched synthetic underlying quotes for S4 MINI hedges.

    Mirrors the established S4 common-market replay path: the underlying spot
    carried by each non-quote-only market tick is the validation-only futures
    bid/ask. No option premium or stale quote is used as a futures price.
    """
    if order_book is None:
        raise ValueError("STAGE13_S4_FUTURES_ORDER_BOOK_REQUIRED")
    published = 0
    for tick in tuple(ticks):
        if getattr(tick, "quote_only", False) is True:
            continue
        symbol = str(getattr(tick, "underlying_symbol", "") or "").strip()
        if not symbol:
            raise ValueError("STAGE13_S4_UNDERLYING_SYMBOL_REQUIRED")
        spot = float(getattr(tick, "underlying_price", 0) or 0)
        if not (spot > 0 and spot < float("inf")):
            raise ValueError("STAGE13_S4_UNDERLYING_PRICE_INVALID")
        order_book.update_bid_ask(spot, spot, instrument_id=f"{symbol}_FUTURES")
        if market is not None:
            # The bridge builds its futures limit from Market.futures_price while
            # VSSF matches against the instrument-scoped order-book quote. Keep
            # both synthetic inputs on the same batch observation.
            setattr(market, "_futures_price", spot)
        published += 1
    return published
