from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from application.composition.virtual_runtime_data_provider import VirtualRuntimeDataProvider
from contracts.track2_option_iv_source import Track2OptionIVObservation
from environments.virtual.market.canonical import ReferenceCanonicalMarketTick
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources


class _Scenario:
    @staticmethod
    def active_config():
        return {}


class _OptionMaster:
    def find_contract_identity(self, expiry, option_type, strike):
        symbol = "CALL350" if option_type == "CALL" else "PUT350"
        return SimpleNamespace(
            shrn_iscd=symbol, expiry=expiry, option_type=option_type, strike=strike,
        )

class _IVSource:
    def __init__(self, call_at, put_at):
        self.records = {
            ("CALL", Decimal("350")): Track2OptionIVObservation(
                symbol="CALL350", expiry="20261210", option_type="CALL",
                strike=Decimal("350"), implied_volatility=Decimal("24.5"),
                observed_at=call_at, source="KIS:H0IOCNT0",
            ),
            ("PUT", Decimal("350")): Track2OptionIVObservation(
                symbol="PUT350", expiry="20261210", option_type="PUT",
                strike=Decimal("350"), implied_volatility=Decimal("27.0"),
                observed_at=put_at, source="KIS:H0IOCNT0",
            ),
        }

    def get_iv(self, *, expiry, option_type, strike):
        record = self.records.get((option_type, strike))
        return record.implied_volatility if record else None

    def get_observation(self, *, expiry, option_type, strike):
        return self.records.get((option_type, strike))


def _snapshot(as_of, source, max_age_seconds=None, pair_skew_seconds=None):
    tick = ReferenceCanonicalMarketTick(
        timestamp=as_of.isoformat(), underlying_price=350.0, strike_price=350.0,
        last_price=10.0, seq_id=1, expiry="20261210", symbol="CALL350",
        instrument_id="CALL350",
    )
    market = SimpleNamespace(recent_ticks=[tick], underlying_history=[], scenario=_Scenario())
    return VirtualRuntimeDataProvider(
        market, option_master=_OptionMaster(), track2_option_iv_source=source,
        track2_option_iv_max_age_seconds=max_age_seconds,
        track2_option_iv_max_pair_skew_seconds=pair_skew_seconds,
    ).snapshot(tick)


def test_track2_iv_from_prior_trading_session_is_not_used():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 27, 15, 20), datetime(2026, 11, 27, 15, 20))
    runtime = _snapshot(as_of, source, max_age_seconds=120)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].fresh is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_PRIOR_SESSION_OBSERVATION"


def test_track2_iv_observation_after_runtime_as_of_is_not_used():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 16), datetime(2026, 11, 30, 10, 14))
    runtime = _snapshot(as_of, source, max_age_seconds=120)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].fresh is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_EVENT_AFTER_RUNTIME_AS_OF"


def test_track2_same_session_iv_without_approved_freshness_window_is_not_exposed():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 14), datetime(2026, 11, 30, 10, 13))
    runtime = _snapshot(as_of, source)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].available is False
    assert runtime.status["iv_greeks"].fresh is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_FRESHNESS_WINDOW_UNAPPROVED"


def test_track2_iv_pair_within_explicit_synthetic_age_window_is_available():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 14, 59), datetime(2026, 11, 30, 10, 14, 58))
    runtime = _snapshot(as_of, source, max_age_seconds=2, pair_skew_seconds=1)
    assert runtime.option_iv == Decimal("24.5")
    assert runtime.put_iv == Decimal("27.0")
    assert runtime.status["iv_greeks"].available is True
    assert runtime.status["iv_greeks"].fresh is True
    assert runtime.status["iv_greeks"].reason is None


def test_track2_iv_pair_outside_explicit_synthetic_age_window_is_not_available():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 14, 59), datetime(2026, 11, 30, 10, 14, 57))
    runtime = _snapshot(as_of, source, max_age_seconds=2, pair_skew_seconds=2)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].fresh is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_OBSERVATION_STALE"


def test_track2_synthetic_iv_pair_with_exact_tick_timestamp_accepts_zero_age_window():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 15), datetime(2026, 11, 30, 10, 15))
    runtime = _snapshot(as_of, source, max_age_seconds=0, pair_skew_seconds=0)
    assert runtime.option_iv == Decimal("24.5")
    assert runtime.put_iv == Decimal("27.0")
    assert runtime.status["iv_greeks"].fresh is True


def test_track2_synthetic_iv_pair_preserves_synthetic_provenance_in_runtime_status():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    tick = SimpleNamespace(
        timestamp=as_of.isoformat(), underlying_price=350.0, last_price=10.0,
        strike_price=Decimal("350"), volume=1, seq_id=1, expiry="20261210",
        option_type="CALL", symbol="SYNTHETIC_OPTION",
        instrument_id="SYNTHETIC_CONTRACT:CALL350",
    )
    source = SyntheticRuntimeSources()
    source.set_tick(tick)
    market = SimpleNamespace(recent_ticks=[tick], underlying_history=[], scenario=_Scenario())
    runtime = VirtualRuntimeDataProvider(
        market, option_master=_OptionMaster(), track2_option_iv_source=source, track2_option_iv_max_age_seconds=0,
        track2_option_iv_max_pair_skew_seconds=0,
    ).snapshot(tick)
    assert runtime.option_iv is not None and runtime.put_iv is not None
    assert runtime.status["iv_greeks"].source.startswith("SYNTHETIC:")
    assert runtime.status["iv_greeks"].available is True
    assert runtime.status["iv_greeks"].fresh is True


def test_track2_iv_pair_without_approved_pair_skew_window_is_not_exposed():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 14, 59), datetime(2026, 11, 30, 10, 14, 59))
    runtime = _snapshot(as_of, source, max_age_seconds=2)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].available is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_PAIR_SYNCHRONIZATION_WINDOW_UNAPPROVED"


def test_track2_iv_pair_rejects_observations_outside_synthetic_pair_skew_limit():
    as_of = datetime(2026, 11, 30, 10, 15, tzinfo=ZoneInfo("Asia/Seoul"))
    source = _IVSource(datetime(2026, 11, 30, 10, 14, 59), datetime(2026, 11, 30, 10, 14, 57))
    runtime = _snapshot(as_of, source, max_age_seconds=3, pair_skew_seconds=1)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].available is False
    assert runtime.status["iv_greeks"].reason == "OPTION_IV_PAIR_OBSERVATION_UNSYNCHRONIZED"
