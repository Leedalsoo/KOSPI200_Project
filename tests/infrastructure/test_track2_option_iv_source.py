from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from contracts.kis_index_option_market_ws_adapter import KisIndexOptionMarketObservation
from infrastructure.kis.track2_option_iv_source import KISTrack2OptionIVSource


class _OptionMaster:
    def get_contract_identity(self, symbol):
        return SimpleNamespace(
            expiry="20261210",
            option_type="CALL",
            strike=Decimal("500"),
        ) if symbol == "CALL500" else None


def _observation(hour: str, iv: str) -> KisIndexOptionMarketObservation:
    return KisIndexOptionMarketObservation(
        shrn_iscd="CALL500",
        observed_hour=hour,
        last_price=Decimal("12.5"),
        ask_price=Decimal("12.6"),
        bid_price=Decimal("12.4"),
        volume=Decimal("10"),
        source="KIS:H0IOCNT0",
        implied_volatility=Decimal(iv),
    )


def test_out_of_order_option_iv_observation_does_not_replace_newer_value():
    source = KISTrack2OptionIVSource(_OptionMaster())
    latest = source.update_observation(
        _observation("090005", "0.24"), session_date=date(2026, 11, 30)
    )

    returned = source.update_observation(
        _observation("090003", "0.39"), session_date=date(2026, 11, 30)
    )

    assert returned == latest
    assert source.get_iv(
        expiry="20261210", option_type="CALL", strike=Decimal("500")
    ) == Decimal("0.24")
    stored = source.get_observation(
        expiry="20261210", option_type="CALL", strike=Decimal("500")
    )
    assert stored is not None
    assert stored.observed_at == latest.observed_at


def test_same_second_option_iv_observations_remain_acceptable():
    source = KISTrack2OptionIVSource(_OptionMaster())
    source.update_observation(
        _observation("090005", "0.24"), session_date=date(2026, 11, 30)
    )

    updated = source.update_observation(
        _observation("090005", "0.25"), session_date=date(2026, 11, 30)
    )

    assert updated.implied_volatility == Decimal("0.25")
    assert source.get_iv(
        expiry="20261210", option_type="CALL", strike=Decimal("500")
    ) == Decimal("0.25")
