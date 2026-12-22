from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from application.composition.virtual_runtime_data_provider import VirtualRuntimeDataProvider
from contracts.track9_iv_event_materializer import Track9ATMIVSnapshot, Track9IVEventMaterializer
from environments.virtual.market.canonical import ReferenceCanonicalMarketTick


KST = ZoneInfo("Asia/Seoul")


class _ATMSource:
    def __init__(self, unit="source-native-unverified"):
        self.unit = unit

    def snapshot(self, *, symbol, expiry, current_price, observed_at):
        if self.unit == "decimal":
            call, put = (
                (Decimal("0.34"), Decimal("0.32"))
                if observed_at.hour == 9
                else (Decimal("0.40"), Decimal("0.38"))
            )
        elif observed_at.hour == 9:
            call, put = Decimal("34"), Decimal("32")
        else:
            call, put = Decimal("40"), Decimal("38")
        return Track9ATMIVSnapshot(
            symbol=symbol, expiry=expiry, strike=Decimal("500"),
            call_iv=call, put_iv=put, observed_at=observed_at,
            source="KIS:H0IOCNT0", unit=self.unit,
        )


class _Scenario:
    @staticmethod
    def active_config():
        return {}


def _tick(at, seq, price):
    return ReferenceCanonicalMarketTick(
        timestamp=at.isoformat(), underlying_price=500.0, strike_price=500.0,
        last_price=price, seq_id=seq, expiry="20261210", symbol="CALL500",
        instrument_id="CALL500",
    )


def test_track9_unverified_h0_iv_unit_does_not_create_decimal_active_vol_or_events():
    materializer = Track9IVEventMaterializer()
    source = _ATMSource()
    baseline_at = datetime(2026, 12, 22, 9, 0, tzinfo=KST)
    baseline = materializer.materialize(
        session_date="20261222", symbol="KOSPI200", expiry="20261210",
        current_price=Decimal("500"), observed_at=baseline_at, source=source,
    )
    assert baseline.status == "IV_UNIT_UNVERIFIED"

    previous = _tick(datetime(2026, 12, 22, 9, 59, tzinfo=KST), 1, 100.0)
    current = _tick(datetime(2026, 12, 22, 10, 0, tzinfo=KST), 2, 101.0)
    market = SimpleNamespace(recent_ticks=[previous, current], underlying_history=[], scenario=_Scenario())
    runtime = VirtualRuntimeDataProvider(
        market, track9_iv_event_materializer=materializer, track9_atm_iv_source=source,
    ).snapshot(current)

    assert runtime.active_vol == Decimal("0.01")
    assert runtime.iv_spike is None and runtime.iv_crush is None
    assert runtime.status["track9_iv_event"].available is False
    assert runtime.status["track9_iv_event"].reason == "TRACK9_IV_UNIT_UNVERIFIED"


def test_track9_explicit_decimal_iv_unit_is_consumed_without_percentage_rescaling():
    materializer = Track9IVEventMaterializer()
    source = _ATMSource(unit="decimal")
    baseline_at = datetime(2026, 12, 22, 9, 0, tzinfo=KST)
    materializer.materialize(
        session_date="20261222", symbol="KOSPI200", expiry="20261210",
        current_price=Decimal("500"), observed_at=baseline_at, source=source,
    )
    previous = _tick(datetime(2026, 12, 22, 9, 59, tzinfo=KST), 1, 100.0)
    current = _tick(datetime(2026, 12, 22, 10, 0, tzinfo=KST), 2, 101.0)
    market = SimpleNamespace(recent_ticks=[previous, current], underlying_history=[], scenario=_Scenario())
    runtime = VirtualRuntimeDataProvider(
        market, track9_iv_event_materializer=materializer, track9_atm_iv_source=source,
    ).snapshot(current)

    assert runtime.active_vol == Decimal("0.39")
    assert runtime.iv_spike == Decimal("6.00")
    assert runtime.status["track9_iv_event"].available is True
