from decimal import Decimal
from types import SimpleNamespace

import pytest

from environments.virtual.position.vssf_position_aggregate_adapter import VSSFPositionAggregateAdapter


def test_vssf_position_aggregate_adapter_accepts_decimal_average_price():
    source = SimpleNamespace(positions={
        "SYNTHETIC_CONTRACT:CALL": {
            "side": "BUY",
            "qty": 1,
            "avg_price": Decimal("1.25"),
        },
    })

    snapshot = VSSFPositionAggregateAdapter(source).snapshot()

    assert snapshot["SYNTHETIC_CONTRACT:CALL"].avg_price == 1.25


def test_vssf_position_aggregate_adapter_still_rejects_non_numeric_average_price():
    source = SimpleNamespace(positions={
        "SYNTHETIC_CONTRACT:CALL": {
            "side": "BUY",
            "qty": 1,
            "avg_price": "1.25",
        },
    })

    with pytest.raises(TypeError, match="VSSF_POSITION_AVG_PRICE_INVALID"):
        VSSFPositionAggregateAdapter(source).snapshot()
