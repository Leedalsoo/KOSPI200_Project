from datetime import datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

from application.composition.validation_only_s4_freshness_provider import S4ValidationOnlyFreshnessProvider
from contracts.futures_contract_spec import FuturesProductType, KRXFuturesContractSpecSource
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.market_data_freshness import FreshnessStatus
from contracts.types import OptionInstrumentIdentity


def _option_provider(*, age_seconds: int = 0, standard_id=None):
    now = datetime.fromisoformat("2026-10-12T08:45:00+09:00")
    instrument_id = "SYNTHETIC_CONTRACT:S4-CALL-1045"
    expiry = "20261015"
    strike = Decimal("1045")
    multiplier = Decimal("250000")
    quote_time = now - timedelta(seconds=age_seconds)
    identity = OptionInstrumentIdentity(
        instrument_id=instrument_id, symbol=instrument_id, expiry=expiry,
        option_type="CALL", strike=strike, contract_multiplier=multiplier,
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    master = SimpleNamespace(
        shrn_iscd=instrument_id, stnd_iscd=standard_id, option_type="CALL",
        expiry=expiry, strike=strike, contract_multiplier=multiplier,
    )
    quote = {
        "instrument_id": instrument_id, "source": "SYNTHETIC:DERIVED_SCENARIO",
        "option_type": "CALL", "expiry": expiry, "strike": strike,
        "contract_multiplier": multiplier, "timestamp": quote_time.isoformat(),
        "bid": Decimal("1.00"), "ask": Decimal("1.10"), "last": Decimal("1.05"),
    }
    source_quote = {
        **quote, "scenario_id": "S4-SCENARIO", "scenario_group_id": "S4-GROUP-1",
    }
    sources = SimpleNamespace(
        _tick=SimpleNamespace(
            validation_only=True, scenario_id="S4-SCENARIO", underlying_symbol="KOSPI200",
            timestamp=now.isoformat(), underlying_price=Decimal("1045"),
        ),
        source_manifest_sha256="a" * 64,
        source_quote_sidecar_sha256="b" * 64,
        _option_quote_cache={instrument_id: source_quote},
    )
    market = SimpleNamespace(option_quotes_by_instrument_id={instrument_id: quote})
    provider = S4ValidationOnlyFreshnessProvider(
        option_master=SimpleNamespace(get_contract_identity=lambda _symbol: master),
        market=market, synthetic_sources=sources, max_age_seconds=5,
    )
    plan = SimpleNamespace(strategy_id="track4_gamma_scalping")
    leg = SimpleNamespace(leg_id="s4-long-call")
    command = SimpleNamespace(instrument_id=instrument_id, broker_symbol=instrument_id)
    return provider, plan, leg, identity, command


def test_s4_synthetic_option_quote_freshness_is_manifest_and_identity_bound():
    provider, plan, leg, identity, command = _option_provider()
    verdict = provider(plan, leg, identity, command)
    assert verdict.status is FreshnessStatus.FRESH
    assert verdict.evidence_sha256 and len(verdict.evidence_sha256) == 64
    assert verdict.source == "SYNTHETIC:DERIVED_SCENARIO"


def test_s4_synthetic_option_quote_freshness_rejects_stale_quote():
    provider, plan, leg, identity, command = _option_provider(age_seconds=6)
    verdict = provider(plan, leg, identity, command)
    assert verdict.status is FreshnessStatus.STALE
    assert verdict.reason == "S4_SYNTHETIC_OPTION_QUOTE_STALE"


def test_s4_synthetic_option_quote_freshness_rejects_authoritative_identity_mismatch():
    provider, plan, leg, identity, command = _option_provider(standard_id="REAL-STANDARD-ID")
    verdict = provider(plan, leg, identity, command)
    assert verdict.status is FreshnessStatus.IDENTITY_CONFLICT


def test_s4_synthetic_mini_futures_freshness_requires_exact_synthetic_identity():
    now = datetime.fromisoformat("2026-10-12T08:45:00+09:00")
    instrument_id = "KOSPI200_FUTURES"
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id, symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=KRXFuturesContractSpecSource.get(FuturesProductType.MINI).contract_multiplier,
        identity_source="SYNTHETIC:high-speed-market-model-v2",
    )
    sources = SimpleNamespace(
        _tick=SimpleNamespace(
            validation_only=True, scenario_id="S4-SCENARIO", underlying_symbol="KOSPI200",
            timestamp=now.isoformat(), underlying_price=Decimal("1045"),
        ),
        source_manifest_sha256="a" * 64, source_quote_sidecar_sha256="b" * 64,
    )
    provider = S4ValidationOnlyFreshnessProvider(
        option_master=object(), market=object(), synthetic_sources=sources,
    )
    plan = SimpleNamespace(strategy_id="track4_gamma_scalping")
    leg = SimpleNamespace(leg_id="futures-gamma_rebalance")
    command = SimpleNamespace(instrument_id=instrument_id, broker_symbol=instrument_id)
    verdict = provider(plan, leg, identity, command)
    assert verdict.status is FreshnessStatus.FRESH
    assert verdict.reason == "S4_MANIFEST_BOUND_SYNTHETIC_MINI_FUTURES_QUOTE"
