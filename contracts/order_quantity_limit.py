"""Shared fail-closed order quantity limit for every broker submission boundary."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any

logger = logging.getLogger(__name__)
@lru_cache(maxsize=1)
def selected_max_order_qty() -> int:
    # Lazy import avoids a contracts -> core import cycle at module load time.
    from core.risk.risk_config import RiskConfig

    return RiskConfig.from_user_parameters().max_order_qty


def effective_max_order_qty(requested: int | None = None) -> int:
    selected = selected_max_order_qty()
    if requested is None:
        return selected
    if isinstance(requested, bool) or not isinstance(requested, int) or requested <= 0:
        raise ValueError("MAX_ORDER_QTY_POSITIVE_INT_REQUIRED")
    return min(requested, selected)


class OrderQuantityLimitError(ValueError):
    """An order exceeds the user-selected per-order quantity ceiling."""


def order_quantity(command: Any) -> int:
    value = getattr(command, "quantity", None)
    if value is None:
        value = getattr(command, "qty", None)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise OrderQuantityLimitError("INVALID_ORDER_QTY")
    return value


def enforce_order_quantity_limit(
    command: Any,
    max_order_qty: int | None = None,
    *,
    boundary: str = "UNSPECIFIED",
) -> int:
    max_order_qty = effective_max_order_qty(max_order_qty)
    quantity = order_quantity(command)
    if quantity > max_order_qty:
        reason = f"EXCEEDED_MAX_ORDER_QTY: {quantity} > {max_order_qty}"
        logger.warning(
            "ORDER_QTY_LIMIT_REJECTED",
            extra={
                "event": "ORDER_QTY_LIMIT_REJECTED",
                "boundary": boundary,
                "client_order_id": str(getattr(command, "client_order_id", "")),
                "requested_quantity": quantity,
                "max_order_qty": max_order_qty,
                "reason_code": "EXCEEDED_MAX_ORDER_QTY",
            },
        )
        raise OrderQuantityLimitError(reason)
    return quantity


def rejected_execution_report(command: Any, reason: str):
    from contracts.types import ExecutionReport

    quantity = getattr(command, "quantity", getattr(command, "qty", 0))
    quantity = quantity if isinstance(quantity, int) and not isinstance(quantity, bool) and quantity > 0 else 0
    return ExecutionReport(
        client_order_id=str(getattr(command, "client_order_id", "")),
        broker_order_id=None,
        execution_id=None,
        status="REJECTED",
        filled_quantity=0,
        remaining_quantity=quantity,
        execution_price=None,
        execution_timestamp=None,
        rejected_reason=reason,
        group_id=getattr(command, "group_id", None),
        leg_id=getattr(command, "leg_id", None),
    )

def require_order_quantity_within_selected_limit(quantity: int, *, context: str = "STRATEGY") -> int:
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        raise OrderQuantityLimitError(f"{context}:INVALID_ORDER_QTY")
    limit = selected_max_order_qty()
    if quantity > limit:
        raise OrderQuantityLimitError(f"{context}:EXCEEDED_MAX_ORDER_QTY:{quantity}>{limit}")
    return quantity

