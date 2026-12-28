from datetime import datetime
from decimal import Decimal
from hashlib import sha256

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
from contracts.types import CanonicalFuturesQuote, OptionInstrumentIdentity
from core.option.option_master import InMemoryOptionContractMaster, KisOptionContractIdentity
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources
from environments.virtual.market.canonical import ReferenceCanonicalMarketTick


def test_s4_option_entry_hedge_and_terminal_close_run_through_shared_runtime(record_property):
    run_id = "A23-STAGE11-S4-SHARED-RUNTIME-LIFECYCLE"
    sources = SyntheticRuntimeSources()
    master = InMemoryOptionContractMaster(auto_load_kis_source=False)
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=master,
        initial_capital=1_000_000_000.0,
        risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=(("TRACK1_TAIL_DEFENSE", "1.0"), ("track4_gamma_scalping", "1.0")),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    bridge = loop.multi_leg_bridge
    market = bridge.bundle.market
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    option_master = loop.standard_runtime_input_provider.option_master
    expiry = "20261210"
    strike = Decimal("350")
    call_id = f"SYNTHETIC_CONTRACT:S4-CALL-350-{expiry}"
    put_id = f"SYNTHETIC_CONTRACT:S4-PUT-350-{expiry}"
    for option_type, symbol in (("CALL", call_id), ("PUT", put_id)):
        option_master.register_contract_identity(KisOptionContractIdentity(
            shrn_iscd=symbol, stnd_iscd=None, expiry=expiry, option_type=option_type,
            strike=strike, info_type="SYNTHETIC", contract_multiplier=Decimal("250000"),
        ))
    observed = {"at": datetime.fromisoformat("2026-12-23T09:01:00+09:00")}
    market.begin_validation_only_replay_invocation("A23-STAGE11-S4-LIFECYCLE")

    def freshness(_plan, _leg, identity, command):
        at = observed["at"]
        source_at = at
        status = FreshnessStatus.FRESH
        reason = "A23_STAGE11_SYNTHETIC_OPTION_LIFECYCLE"
        if isinstance(identity, OptionInstrumentIdentity):
            quote = market.option_quotes_by_instrument_id.get(identity.instrument_id)
            if quote is None:
                status = FreshnessStatus.STALE
                reason = "S4_SYNTHETIC_OPTION_QUOTE_MISSING"
            else:
                source_at = datetime.fromisoformat(str(quote["timestamp"]))
                age = (at - source_at).total_seconds()
                if (
                    quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                    or age < 0 or age > 5
                ):
                    status = FreshnessStatus.STALE
                    reason = "S4_SYNTHETIC_OPTION_QUOTE_STALE_OR_UNTRUSTED"
        return FreshnessVerdict(
            status=status,
            reason=reason,
            policy_version="A23-STAGE11-S4-OPTION-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-STAGE11-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=source_at,
            received_at=at,
            evidence_sha256=sha256(
                f"{at.isoformat()}|{identity.instrument_id}|S4-STAGE11".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness

    # Seed one prior underlying observation so the shared Runtime can calculate
    # its normal price tick-deadband feature before the first option entry signal.
    warmup_at = "2026-12-23T09:00:59+09:00"
    warmup_call = ReferenceCanonicalMarketTick(
        timestamp=warmup_at, underlying_price=350.0, underlying_symbol="SYNTHETIC_KOSPI200",
        strike_price=float(strike), option_type="CALL", contract_multiplier=250000.0,
        bid_price=9.95, ask_price=10.05, last_price=10.0, volume=100, seq_id=0,
        expiry=expiry, symbol=call_id, instrument_id=call_id,
        delta=0.5, gamma=0.01, validation_only=True,
        scenario_id="A23-STAGE11-S4", scenario_group_id="S4-LONG-STRADDLE",
        scenario_regime="SYNTHETIC", dte_trading_days=10,
    )
    warmup_put = ReferenceCanonicalMarketTick(
        timestamp=warmup_at, underlying_price=350.0, underlying_symbol="SYNTHETIC_KOSPI200",
        strike_price=float(strike), option_type="PUT", contract_multiplier=250000.0,
        bid_price=9.95, ask_price=10.05, last_price=10.0, volume=100, seq_id=1000,
        expiry=expiry, symbol=put_id, instrument_id=put_id,
        delta=-0.5, gamma=0.01, validation_only=True,
        scenario_id="A23-STAGE11-S4", scenario_group_id="S4-LONG-STRADDLE",
        scenario_regime="SYNTHETIC", dte_trading_days=10,
    )
    sources.prime_option_quote(warmup_call)
    sources.prime_option_quote(warmup_put)
    market.register_replay_option_quote(
        symbol=call_id, option_type="CALL", strike=float(strike), expiry=expiry,
        bid=9.95, ask=10.05, last=10.0, timestamp=warmup_at,
        contract_multiplier=250000.0, source="SYNTHETIC:DERIVED_SCENARIO",
    )
    market.register_replay_option_quote(
        symbol=put_id, option_type="PUT", strike=float(strike), expiry=expiry,
        bid=9.95, ask=10.05, last=10.0, timestamp=warmup_at,
        contract_multiplier=250000.0, source="SYNTHETIC:DERIVED_SCENARIO",
    )
    sources.set_tick(warmup_call)
    market.unsubscribe(loop.on_tick)
    market.publish_replay_tick(warmup_call)
    market.subscribe(loop.on_tick)

    def publish(seq, timestamp, spot, delta, premium):
        at = datetime.fromisoformat(timestamp)
        observed["at"] = at
        call_tick = ReferenceCanonicalMarketTick(
            timestamp=timestamp, underlying_price=spot, underlying_symbol="SYNTHETIC_KOSPI200",
            strike_price=float(strike), option_type="CALL", contract_multiplier=250000.0,
            bid_price=premium-0.05, ask_price=premium+0.05, last_price=premium,
            volume=100, seq_id=seq, expiry=expiry, symbol=call_id, instrument_id=call_id,
            delta=0.5 + delta/2, gamma=0.01, validation_only=True,
            scenario_id="A23-STAGE11-S4", scenario_group_id="S4-LONG-STRADDLE",
            scenario_regime="SYNTHETIC", dte_trading_days=10,
        )
        put_tick = ReferenceCanonicalMarketTick(
            timestamp=timestamp, underlying_price=spot, underlying_symbol="SYNTHETIC_KOSPI200",
            strike_price=float(strike), option_type="PUT", contract_multiplier=250000.0,
            bid_price=premium-0.05, ask_price=premium+0.05, last_price=premium,
            volume=100, seq_id=seq+1000, expiry=expiry, symbol=put_id, instrument_id=put_id,
            delta=-0.5 + delta/2, gamma=0.01, validation_only=True,
            scenario_id="A23-STAGE11-S4", scenario_group_id="S4-LONG-STRADDLE",
            scenario_regime="SYNTHETIC", dte_trading_days=10,
        )
        sources.prime_option_quote(call_tick)
        sources.prime_option_quote(put_tick)
        market._futures_price = Decimal(str(spot))
        market.publish_authoritative_futures_quote(CanonicalFuturesQuote(
            instrument_id="SYNTHETIC_KOSPI200_FUTURES", observed_at=at,
            bid_price=Decimal(str(spot)), ask_price=Decimal(str(spot)),
            last_price=Decimal(str(spot)), source="SYNTHETIC:DERIVED_SCENARIO",
        ))
        vssf.order_book.update_bid_ask(premium-0.05, premium+0.05, call_id)
        vssf.order_book.update_bid_ask(premium-0.05, premium+0.05, put_id)
        sources.set_tick(call_tick)
        aggregate_greeks = sources.snapshot_s4_straddle_greeks(
            expiry=expiry, strike=strike, observed_at=at, max_age_seconds=5,
        )
        assert aggregate_greeks is not None
        assert aggregate_greeks.delta == Decimal(str(delta))
        assert aggregate_greeks.active_iv / Decimal("0.30") <= Decimal("0.85")
        for option_type, symbol in (("CALL", call_id), ("PUT", put_id)):
            market.register_replay_option_quote(
                symbol=symbol, option_type=option_type, strike=float(strike), expiry=expiry,
                bid=premium-0.05, ask=premium+0.05, last=premium, timestamp=timestamp,
                contract_multiplier=250000.0, source="SYNTHETIC:DERIVED_SCENARIO",
            )
        market.publish_replay_tick(call_tick)
        for client_order_id, (plan, leg, command) in tuple(bridge.pending_legs.items()):
            identity = leg.instrument_identity
            if isinstance(identity, FuturesInstrumentIdentity):
                market.publish_authoritative_futures_quote(CanonicalFuturesQuote(
                    instrument_id=identity.instrument_id, observed_at=at,
                    bid_price=Decimal(str(spot)), ask_price=Decimal(str(spot)),
                    last_price=Decimal(str(spot)), source="SYNTHETIC:DERIVED_SCENARIO",
                ))
                vssf.order_book.update_bid_ask(spot, spot, identity.instrument_id)
                vssf.order_book.update_bid_ask(spot, spot, command.instrument_id)
                vssf.order_book.update_bid_ask(spot, spot, command.broker_symbol)
            elif isinstance(identity, OptionInstrumentIdentity):
                vssf.order_book.update_bid_ask(premium-0.05, premium+0.05, identity.instrument_id)
                vssf.order_book.update_bid_ask(premium-0.05, premium+0.05, identity.symbol)
        bridge.process_pending_quotes()

    # Natural low-IV/base-vol edge: buy one call and one put in a single S4 group.
    publish(1, "2026-12-23T09:01:00+09:00", 350.0, 0.0, 10.0)
    option_lots = tuple(
        lot for lot in bridge.position_lot_store.open_lots()
        if isinstance(lot.instrument_identity, OptionInstrumentIdentity)
    )
    assert {lot.instrument_identity.option_type for lot in option_lots} == {"CALL", "PUT"}
    assert all(lot.group_id == f"{run_id}-track4_gamma_scalping-FUTURES-HEDGE" for lot in option_lots)
    assert not any(
        isinstance(lot.instrument_identity, FuturesInstrumentIdentity)
        for lot in bridge.position_lot_store.open_lots()
    )

    # Natural delta expansion triggers the MINI hedge in the same Runtime.
    publish(2, "2026-12-23T09:01:01+09:00", 351.0, 0.25, 10.2)
    futures_lots = tuple(
        lot for lot in bridge.position_lot_store.open_lots()
        if isinstance(lot.instrument_identity, FuturesInstrumentIdentity)
    )
    assert len(futures_lots) == 1
    assert futures_lots[0].instrument_identity.product_type.value == "MINI"

    # Delta returns inside the deadband; the filled hedge is closed.
    publish(3, "2026-12-23T09:01:02+09:00", 350.0, 0.0, 10.1)
    futures_lots = tuple(
        lot for lot in bridge.position_lot_store.open_lots()
        if isinstance(lot.instrument_identity, FuturesInstrumentIdentity)
    )
    assert futures_lots == ()

    # The configured terminal time closes every owned option leg and any residual MINI hedge.
    publish(4, "2026-12-23T15:10:00+09:00", 350.0, 0.0, 10.0)
    s4_open_lots = tuple(
        lot for lot in bridge.position_lot_store.open_lots()
        if lot.run_id == run_id and lot.strategy_id == "track4_gamma_scalping"
    )
    assert s4_open_lots == ()
    assert bridge.pending_legs == {}
    assert vssf.metrics["executions_issued"] >= 5
    record_property("lifecycle_status", "PASS")
    record_property("option_entry_filled_lots", len(option_lots))
    record_property("futures_hedge_entry_filled_lots", 1)
    record_property("futures_hedge_residual_lots_after_unwind", len(futures_lots))
    record_property("terminal_s4_open_lots", len(s4_open_lots))
    record_property("pending_legs", len(bridge.pending_legs))
    record_property("execution_commands_issued", vssf.metrics["executions_issued"])
    record_property("scenario_id", "A23-STAGE11-S4")
    record_property("entry_time", "09:01:00 KST")
    record_property("terminal_exit_time", "15:10:00 KST")
