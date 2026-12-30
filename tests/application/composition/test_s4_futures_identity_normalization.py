from decimal import Decimal
from types import SimpleNamespace

from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
from contracts.futures_identity_source_port import FuturesInstrumentIdentity, FuturesProductType
from contracts.types import OptionInstrumentIdentity


def test_s4_pending_mini_futures_identity_is_recovered_from_strict_synthetic_shape():
    stored = OptionInstrumentIdentity(
        instrument_id='KOSPI200_FUTURES',
        symbol='KOSPI200_FUTURES',
        expiry=None,
        option_type=None,
        strike=None,
        contract_multiplier=Decimal('50000'),
        identity_source='SYNTHETIC:high-speed-market-model-v2',
    )
    plan = SimpleNamespace(strategy_id='track4_gamma_scalping', group_id='S4-FUTURES-HEDGE')
    leg = SimpleNamespace(leg_id='futures-gamma_rebalance', instrument_identity=stored)

    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    identity = bridge.identity_for_leg(plan, leg)

    assert isinstance(identity, FuturesInstrumentIdentity)
    assert identity.product_type is FuturesProductType.MINI
    assert identity.contract_multiplier == Decimal("50000")


def test_s4_option_identity_is_not_reinterpreted_as_futures():
    stored = OptionInstrumentIdentity(
        instrument_id='S4-OPTION-TEST',
        symbol='S4-OPTION-TEST',
        expiry='20270114',
        option_type='CALL',
        strike=Decimal('1100'),
        contract_multiplier=Decimal('250000'),
        identity_source='OPTION_MASTER',
    )
    plan = SimpleNamespace(strategy_id='track4_gamma_scalping', group_id='S4-FUTURES-HEDGE')
    leg = SimpleNamespace(leg_id='call-long', option_type='CALL', strike=Decimal('1100'), instrument_identity=stored)

    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    identity = bridge.identity_for_leg(plan, leg)

    assert identity is stored
