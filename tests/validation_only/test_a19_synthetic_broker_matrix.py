"""A19 fixed-matrix gaps for a deterministic validation-only broker model.

SYNTHETIC_BROKER_MODEL only. This test driver is not a broker adapter and
cannot establish real broker ACK, queue, depth, or fill semantics.
"""
from __future__ import annotations

from dataclasses import dataclass

import pytest


MODEL_LABEL = "SYNTHETIC_BROKER_MODEL"
MODEL_AUTHORITY = "NONE"
PRODUCTION_RUNTIME_ELIGIBLE = False
STRATEGY_FAMILIES = ("S1", "S2", "S3", "S5", "S6", "S7", "S8", "S9")


@dataclass
class SyntheticOrder:
    strategy_id: str
    order_id: str
    quantity: int
    ack_delay_ticks: int
    accepted: bool
    status: str = "PENDING_ACK"
    filled_quantity: int = 0
    remaining_quantity: int = 0
    queue_ahead: int = 0

    def __post_init__(self) -> None:
        self.remaining_quantity = self.quantity


class SyntheticBrokerModel:
    """Small deterministic state model used only by the fixed A19 gap matrix."""

    label = MODEL_LABEL
    authority = MODEL_AUTHORITY
    production_runtime_eligible = PRODUCTION_RUNTIME_ELIGIBLE

    def submit(
        self,
        *,
        strategy_id: str,
        order_id: str,
        quantity: int,
        ack_delay_ticks: int,
        accepted: bool = True,
        queue_ahead: int = 0,
    ) -> SyntheticOrder:
        if self.label != MODEL_LABEL or self.authority != "NONE":
            raise AssertionError("SYNTHETIC_BROKER_MODEL_AUTHORITY_INVALID")
        if self.production_runtime_eligible:
            raise AssertionError("SYNTHETIC_BROKER_MODEL_MUST_NOT_BE_PRODUCTION_ELIGIBLE")
        if strategy_id not in STRATEGY_FAMILIES or quantity <= 0 or ack_delay_ticks < 0:
            raise ValueError("SYNTHETIC_BROKER_MODEL_INPUT_INVALID")
        return SyntheticOrder(
            strategy_id=strategy_id,
            order_id=order_id,
            quantity=quantity,
            ack_delay_ticks=ack_delay_ticks,
            accepted=accepted,
            queue_ahead=queue_ahead,
        )

    @staticmethod
    def advance_ack(order: SyntheticOrder) -> str:
        if order.status != "PENDING_ACK":
            return order.status
        if order.ack_delay_ticks > 0:
            order.ack_delay_ticks -= 1
        if order.ack_delay_ticks == 0:
            order.status = "ACKNOWLEDGED" if order.accepted else "REJECTED"
        return order.status

    @staticmethod
    def consume_depth(order: SyntheticOrder, *, available_quantity: int) -> int:
        if order.status not in {"ACKNOWLEDGED", "PARTIALLY_FILLED"}:
            return 0
        fill = min(order.remaining_quantity, max(0, available_quantity))
        order.filled_quantity += fill
        order.remaining_quantity -= fill
        order.status = "FILLED" if order.remaining_quantity == 0 else (
            "PARTIALLY_FILLED" if order.filled_quantity else "ACKNOWLEDGED"
        )
        return fill

    @staticmethod
    def consume_queue_volume(order: SyntheticOrder, *, traded_quantity: int) -> int:
        if order.status not in {"ACKNOWLEDGED", "PARTIALLY_FILLED"}:
            return 0
        volume = max(0, traded_quantity)
        ahead_consumed = min(order.queue_ahead, volume)
        order.queue_ahead -= ahead_consumed
        executable = volume - ahead_consumed
        fill = min(order.remaining_quantity, executable)
        order.filled_quantity += fill
        order.remaining_quantity -= fill
        order.status = "FILLED" if order.remaining_quantity == 0 else (
            "PARTIALLY_FILLED" if order.filled_quantity else "ACKNOWLEDGED"
        )
        return fill


@pytest.mark.parametrize("strategy_id", STRATEGY_FAMILIES)
def test_delayed_ack_is_not_a_fill_or_terminal_state(strategy_id: str) -> None:
    model = SyntheticBrokerModel()
    order = model.submit(
        strategy_id=strategy_id,
        order_id=f"A19-{strategy_id}-ACK",
        quantity=1,
        ack_delay_ticks=2,
    )

    assert model.label == "SYNTHETIC_BROKER_MODEL"
    assert model.authority == "NONE"
    assert model.production_runtime_eligible is False
    assert order.status == "PENDING_ACK"
    assert model.advance_ack(order) == "PENDING_ACK"
    assert order.filled_quantity == 0
    assert model.advance_ack(order) == "ACKNOWLEDGED"
    assert order.filled_quantity == 0


@pytest.mark.parametrize("strategy_id", STRATEGY_FAMILIES)
def test_insufficient_depth_preserves_unfilled_residual(strategy_id: str) -> None:
    model = SyntheticBrokerModel()
    order = model.submit(
        strategy_id=strategy_id,
        order_id=f"A19-{strategy_id}-DEPTH",
        quantity=2,
        ack_delay_ticks=0,
    )
    assert model.advance_ack(order) == "ACKNOWLEDGED"

    assert model.consume_depth(order, available_quantity=1) == 1
    assert order.status == "PARTIALLY_FILLED"
    assert order.filled_quantity == 1
    assert order.remaining_quantity == 1
    assert model.consume_depth(order, available_quantity=0) == 0
    assert order.remaining_quantity == 1


@pytest.mark.parametrize("strategy_id", STRATEGY_FAMILIES)
def test_queue_priority_delays_fill_until_ahead_volume_is_consumed(strategy_id: str) -> None:
    model = SyntheticBrokerModel()
    order = model.submit(
        strategy_id=strategy_id,
        order_id=f"A19-{strategy_id}-QUEUE",
        quantity=1,
        ack_delay_ticks=0,
        queue_ahead=1,
    )
    assert model.advance_ack(order) == "ACKNOWLEDGED"

    assert model.consume_queue_volume(order, traded_quantity=1) == 0
    assert order.queue_ahead == 0
    assert order.status == "ACKNOWLEDGED"
    assert model.consume_queue_volume(order, traded_quantity=1) == 1
    assert order.status == "FILLED"
    assert order.remaining_quantity == 0
