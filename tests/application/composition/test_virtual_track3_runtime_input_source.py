from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace

from application.composition.track3_runtime_input_provider import Track3RuntimeInputProvider
from application.composition.virtual_track3_runtime_input_source import VirtualTrack3RuntimeInputSource
from contracts.types import MarketState


class _OptionMaster:
    def find_contract_identity(self, expiry, option_type, strike):
        return SimpleNamespace(
            shrn_iscd=f'SYNTH-{expiry}-{option_type}-{strike}',
            contract_multiplier=Decimal('250000'),
        )


def _runtime_input_source(observed_at):
    underlying_history = tuple(
        (observed_at - timedelta(minutes=5 * (11 - index)), Decimal(1000 + index))
        for index in range(12)
    )
    recent_ticks = tuple(
        SimpleNamespace(
            timestamp=observed_at.isoformat(), underlying_price=1011.0,
            bid_price=1.0, ask_price=1.1,
        )
        for _ in range(60)
    )
    tick = SimpleNamespace(
        symbol='SYNTHETIC_CONTRACT:CURRENT', timestamp=observed_at.isoformat(),
        expiry='20261008', bid_price=1.0, ask_price=1.1, underlying_price=1011.0,
    )
    market = SimpleNamespace(
        last_tick=tick,
        recent_ticks=recent_ticks,
        underlying_history=underlying_history,
        option_quotes={
            ('CALL', 1010.0, '20261008'): {'last': 10.0, 'contract_multiplier': 250000},
            ('PUT', 1010.0, '20261008'): {'last': 11.0, 'contract_multiplier': 250000},
        },
    )
    vssf = SimpleNamespace(execution_engine=SimpleNamespace(reports=()))
    return VirtualTrack3RuntimeInputSource(market, SimpleNamespace(), vssf, _OptionMaster())


def test_track3_uses_unique_underlying_history_not_repeated_same_timestamp_option_ticks():
    observed_at = datetime(2026, 10, 8, 9, 30, tzinfo=timezone(timedelta(hours=9)))
    payload = _runtime_input_source(observed_at).get_input('KOSPI200', observed_at)

    assert payload is not None
    assert len(payload.spread_history) == 11
    assert payload.active_vol > 0
    assert payload.spread_history[-1] == 1.0


def test_track3_runtime_input_provider_accepts_timestamp_deduplicated_underlying_history():
    observed_at = datetime(2026, 10, 8, 9, 30, tzinfo=timezone(timedelta(hours=9)))
    market_state = MarketState(
        as_of=observed_at,
        ticks={'KOSPI200': SimpleNamespace(price=Decimal('1011'))},
        quality={},
    )
    context = Track3RuntimeInputProvider(
        _runtime_input_source(observed_at), validation_only_synthetic=True
    ).build(market_state)

    assert context.input.data_status['track3'] == 'AVAILABLE'
    assert context.input.payload.active_vol > 0
    assert len(context.input.payload.spread_history) == 11

