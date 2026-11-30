from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from application.composition.virtual_runtime_data_provider import VirtualRuntimeDataProvider
from contracts.track2_option_iv_source import Track2OptionIVObservation


class _Scenario:
    @staticmethod
    def active_config():
        return {}


class _IVSource:
    def __init__(self, call_symbol="CALL350", put_symbol="PUT350"):
        self.records = {
            ("CALL", Decimal("350")): Track2OptionIVObservation(
                symbol=call_symbol, expiry="20261210", option_type="CALL",
                strike=Decimal("350"), implied_volatility=Decimal("24.5"),
                observed_at=datetime(2026, 11, 30, 10, 14, 59), source="KIS:H0IOCNT0",
            ),
            ("PUT", Decimal("350")): Track2OptionIVObservation(
                symbol=put_symbol, expiry="20261210", option_type="PUT",
                strike=Decimal("350"), implied_volatility=Decimal("27.0"),
                observed_at=datetime(2026, 11, 30, 10, 14, 59), source="KIS:H0IOCNT0",
            ),
        }

    def get_observation(self, *, expiry, option_type, strike):
        return self.records.get((option_type, strike))


def _runtime(source, symbol="CALL350"):
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    tick = SimpleNamespace(
        timestamp=as_of.isoformat(), underlying_price=350.0, last_price=10.0,
        strike_price=Decimal("350"), volume=1, seq_id=1, expiry="20261210",
        option_type="CALL", symbol=symbol, instrument_id=symbol,
    )
    market = SimpleNamespace(recent_ticks=[tick], underlying_history=[], scenario=_Scenario())
    return VirtualRuntimeDataProvider(
        market, track2_option_iv_source=source, track2_option_iv_max_age_seconds=2,
    ).snapshot(tick)


def test_track2_iv_pair_rejects_current_leg_when_symbol_differs_from_runtime_tick():
    runtime = _runtime(_IVSource(call_symbol="OTHER_CALL350"), symbol="CALL350")

    assert runtime.option_iv is None
    assert runtime.put_iv is None
    assert runtime.status["iv_greeks"].available is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_IDENTITY_MISMATCH"
