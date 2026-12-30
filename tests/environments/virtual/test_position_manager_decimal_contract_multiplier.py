from decimal import Decimal

import pytest

from environments.virtual.authoritative_vssf.position_manager import PositionManager


def test_position_manager_calculates_realized_pnl_with_decimal_price_and_float_multiplier():
    manager = PositionManager()

    assert manager.update_position(
        "SYNTHETIC_CONTRACT:CALL", "BUY", 1, Decimal("1.25"),
        contract_multiplier=250000.0,
    ) == Decimal("0")
    realized = manager.update_position(
        "SYNTHETIC_CONTRACT:CALL", "SELL", 1, Decimal("1.30"),
        contract_multiplier=Decimal("250000"),
    )

    assert realized == Decimal("12500.00")
    assert manager.positions == {}


def test_position_manager_keeps_decimal_average_price_and_multiplier_for_adds():
    manager = PositionManager()
    manager.update_position("SYNTHETIC_CONTRACT:PUT", "BUY", 1, 1.2, contract_multiplier=250000.0)
    manager.update_position("SYNTHETIC_CONTRACT:PUT", "BUY", 1, Decimal("1.4"), contract_multiplier=Decimal("250000"))

    position = manager.positions["SYNTHETIC_CONTRACT:PUT"]
    assert position["avg_price"] == Decimal("1.3")
    assert position["contract_multiplier"] == Decimal("250000")


def test_position_manager_still_rejects_contract_multiplier_mismatch():
    manager = PositionManager()
    manager.update_position("SYNTHETIC_CONTRACT:CALL", "BUY", 1, Decimal("1.25"), contract_multiplier=250000)

    with pytest.raises(ValueError, match="POSITION_CONTRACT_MULTIPLIER_MISMATCH"):
        manager.update_position("SYNTHETIC_CONTRACT:CALL", "SELL", 1, Decimal("1.30"), contract_multiplier=100000)
