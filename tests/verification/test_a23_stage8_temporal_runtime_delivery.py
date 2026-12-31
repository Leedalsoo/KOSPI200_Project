from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from application.composition.runtime_strategy_result_collection_adapter import RuntimeStrategyEvaluation
from application.composition.runtime_strategy_to_decision_adapter import RuntimeStrategyToDecisionAdapter
import pytest

from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
from contracts.types import OptionInstrumentIdentity
from core.option.option_master import InMemoryOptionContractMaster
from core.decision.decision_arbiter import DecisionArbiter
from core.strategy.contracts import SignalKind
from core.strategy.canonical_signal_adapter import RuntimeSignalContext, signal_to_canonical
from core.strategy.contracts import AnalyticsMetric, AnalyticsSnapshot, AnalyticsStatus, StrategyContext, StrategyInput
from core.strategy.track4_gamma_scalping import Track4MarketInput
from core.strategy.track3_statistical_arbitrage import Track3MarketInput
from core.strategy.track5_gap_divergence import Track5ExecutionInput
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources
from environments.virtual.market.simulator_runtime import ReferenceCanonicalMarketTick

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "reports/evidence/A23/stage8_20261222/temporal_market_data.json"


def _loop(run_id: str, strategy_key=("track4_gamma_scalping", "1.0")):
    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=InMemoryOptionContractMaster(auto_load_kis_source=False),
        initial_capital=1_000_000_000.0,
        risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=(strategy_key,),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    return loop


def _context(loop, strategy, row, actual_hedge_qty: int):
    observed = datetime.fromisoformat(row["event_time"])
    market = row["market"]
    replay_tick = ReferenceCanonicalMarketTick(
        timestamp=observed.isoformat(),
        underlying_price=float(market["underlying_price"]),
        underlying_symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        seq_id=int(row["event_index"]),
        validation_only=True,
        scenario_id="A23_STAGE8_S4_TEMPORAL",
    )
    loop.multi_leg_bridge.bundle.market.publish_replay_tick(replay_tick)
    loop.multi_leg_bridge.bundle.market._futures_price = Decimal("1000")
    payload = Track4MarketInput(
        observed_at=observed,
        current_price=Decimal(str(market["underlying_price"])),
        active_vol=Decimal(str(market["active_vol_ratio"])),
        base_vol=Decimal("1"),
        time_str=observed.strftime("%H:%M:%S"),
        current_delta=Decimal(str(market["delta"])),
        current_gamma=Decimal("0.02"),
        current_pnl=Decimal(str(market["portfolio_pnl"])),
        current_equity=Decimal("100000"),
        price_history=(Decimal("99.8"), Decimal("100"), Decimal(str(market["underlying_price"]))),
        premium_spent=Decimal(str(market["premium_spent"])),
        max_hedge_qty=1,
        actual_hedge_qty=actual_hedge_qty,
        pending_hedge_qty=0,
        owned_option_quantity=1,
    )
    values = {
        "volatility.active": market["active_vol_ratio"],
        "volatility.base": 1.0,
        "volatility.ratio": market["active_vol_ratio"],
        "options.delta": market["delta"],
        "portfolio.current_pnl": market["portfolio_pnl"],
        "portfolio.premium_spent": market["premium_spent"],
        "portfolio.equity": 100000.0,
        "price.tick_deadband": 0.05,
    }
    metrics = {
        key: AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="ASSUMED_SYNTHETIC", as_of=observed,
            calculation_version="A23_STAGE8_SYNTHETIC_V1",
            provenance=("ASSUMED_SYNTHETIC",),
        )
        for key, value in values.items()
    }
    analytics = AnalyticsSnapshot(
        run_id="A23_STAGE8_S4_RUNTIME", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
        metrics=metrics,
    )
    context = StrategyContext(
        market_state=SimpleNamespace(ticks={"synthetic": replay_tick}),
        strategy_id=strategy.strategy_id,
        input=StrategyInput(payload=payload),
        analytics=analytics,
    )
    return context, observed, market


def _route_signal(loop, strategy, context, observed, market, tag_id: str):
    run = loop.strategy_hub.run({strategy.strategy_id: context})
    assert not run.failures
    signal = next(
        item for item in run.signals
        if item.execution_proposal is not None and item.execution_proposal.tag_id == tag_id
    )
    canonical = signal_to_canonical(
        signal,
        RuntimeSignalContext(
            signal_id=f"A23-S4-{tag_id}-{observed.isoformat()}",
            track_id=strategy.strategy_id,
            price=float(market["underlying_price"]),
            timestamp=observed.isoformat(),
        ),
    )
    evaluation = SimpleNamespace(
        context=context,
        result=SimpleNamespace(execution_proposal=signal.execution_proposal),
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    identity = plan.legs[0].instrument_identity
    bridge = loop.multi_leg_bridge
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)

    def freshness(_plan, _leg, resolved_identity, command):
        digest = sha256(
            f"{observed.isoformat()}|{resolved_identity.instrument_id}|A23_STAGE8_S4".encode()
        ).hexdigest()
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="A23_STAGE8_ASSUMED_SYNTHETIC",
            policy_version="A23-STAGE8-S4-TEMPORAL-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="A23_STAGE8_VIRTUAL_ONLY",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed,
            received_at=observed,
            evidence_sha256=digest,
        )

    bridge.freshness_verdict_provider = freshness
    return bridge.execute(plan), signal, canonical


def test_validation_only_replay_rejects_duplicate_and_regressed_market_events():
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=InMemoryOptionContractMaster(auto_load_kis_source=False),
        initial_capital=1_000_000_000.0,
    )
    market = bootstrap.bundle.market
    vssf = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime
    first = ReferenceCanonicalMarketTick(
        timestamp="2026-11-02T09:00:00+09:00", underlying_price=100.0,
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=1, validation_only=True, scenario_id="A23_STAGE8_EVENT_GUARD",
    )
    market.publish_replay_tick(first)
    accepted_time = market.clock.current_time
    with pytest.raises(ValueError, match="VMS_VALIDATION_ONLY_REPLAY_DUPLICATE_EVENT"):
        market.publish_replay_tick(first)
    regressed = ReferenceCanonicalMarketTick(
        timestamp="2026-11-02T08:59:59+09:00", underlying_price=99.9,
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=2, validation_only=True, scenario_id="A23_STAGE8_EVENT_GUARD",
    )
    with pytest.raises(ValueError, match="VMS_VALIDATION_ONLY_REPLAY_TIMESTAMP_REGRESSION"):
        market.publish_replay_tick(regressed)
    assert market.clock.current_time == accepted_time
    assert vssf.metrics["order_commands"] == 0


def test_runtime_decision_adapter_rejects_duplicate_signal_identity():
    adapter = RuntimeStrategyToDecisionAdapter(DecisionArbiter())
    context = SimpleNamespace(strategy_id="A23_STAGE8_DUPLICATE_SIGNAL")
    result = SimpleNamespace(
        kind=SignalKind.EXECUTION,
        direction="BUY",
        instrument_identity=None,
        reason="ASSUMED_SYNTHETIC",
        execution_proposal=SimpleNamespace(proposed_quantity=1, asset_type="FUTURES", side="BUY", tag_id="A23_STAGE8_TEST"),
    )
    runtime_context = SimpleNamespace(
        signal_id=lambda _strategy_id: "A23-STAGE8-DUPLICATE-SIGNAL-ID",
        client_order_id=lambda _strategy_id: "A23-STAGE8-CLIENT-ID",
    )
    first = RuntimeStrategyEvaluation(context, result, 1, runtime_context)
    second = RuntimeStrategyEvaluation(context, result, 2, runtime_context)
    with pytest.raises(ValueError, match="RUNTIME_DUPLICATE_SIGNAL_ID"):
        adapter.arbitrate(
            (first, second), price=100.0, timestamp="2026-11-02T09:00:00+09:00",
            account=SimpleNamespace(),
        )


def test_s3_natural_signal_delivers_approved_two_leg_plan_without_broker_submission():
    dataset = json.loads(DATASET.read_text(encoding="utf-8-sig"))
    row = next(item for item in dataset["rows"] if item["strategy_name"] == "S3" and item["event_index"] == 3)
    observed = datetime.fromisoformat(row["event_time"])
    market = row["market"]
    loop = _loop("A23-STAGE8-S3-SPREAD-LEG-BLOCK", ("Strategy_3_StatArb", "1.0"))
    strategy = loop.strategy_hub._orchestrator._registry.get("Strategy_3_StatArb", "1.0")
    assert strategy.enabled is True
    assert strategy.capital_gate_min == Decimal("1")
    assert strategy.risk_limits_available is True
    strategy.base_round_trip_cost = 10000.0

    tick = ReferenceCanonicalMarketTick(
        timestamp=observed.isoformat(), underlying_price=float(market["underlying_price"]),
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=3, validation_only=True, scenario_id="A23_STAGE8_S3_TEMPORAL",
    )
    loop.multi_leg_bridge.bundle.market.publish_replay_tick(tick)
    payload = Track3MarketInput(
        spread_history=(0.5, 1.2, market["spread_z"]), active_vol=1.0, base_vol=1.0,
        time_str=observed.strftime("%H:%M:%S"), current_price=market["underlying_price"],
        contract_multiplier=250000.0, regime="NORMAL", date_str=observed.strftime("%Y%m%d"),
        spread_identity_verified=True, futures_identity_verified=True, cost_model_verified=True,
    )
    values = {
        "spread.z_score": market["spread_z"], "spread.std": 10.0,
        "volatility.ratio": 1.0, "microstructure.spread": 0.1,
        "price.change_rate": 0.0, "market.gap_pct": 0.0, "cost.fees": 0.0,
        "portfolio.current_pnl": 0.0, "portfolio.options_pnl": 0.0,
        "portfolio.premium_spent": 100000.0, "market.current_regime": "NORMAL",
    }
    metrics = {
        key: AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="ASSUMED_SYNTHETIC", as_of=observed,
            calculation_version="A23_STAGE8_SYNTHETIC_V1",
            provenance=("ASSUMED_SYNTHETIC",),
        )
        for key, value in values.items()
    }
    analytics = AnalyticsSnapshot(
        run_id="A23_STAGE8_S3_RUNTIME_BLOCK", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
        metrics=metrics,
    )
    context = StrategyContext(
        market_state=SimpleNamespace(ticks={"synthetic": tick}),
        strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
    )
    run = loop.strategy_hub.run({strategy.strategy_id: context})
    assert not run.failures
    signal = next(item for item in run.signals if item.execution_proposal is not None)
    identity = loop.identity_provider(
        SimpleNamespace(context=context, result=SimpleNamespace(execution_proposal=signal.execution_proposal)),
        tick, asset_type="FUTURES",
    )
    canonical = signal_to_canonical(
        signal,
        RuntimeSignalContext("A23-S3-T3-BLOCKED", strategy.strategy_id,
                             float(market["underlying_price"]), observed.isoformat()),
        instrument_identity=identity,
    )
    assert canonical.timestamp == observed.isoformat()
    plan = loop.multi_leg_plan_resolver(
        SimpleNamespace(context=context, result=SimpleNamespace(execution_proposal=signal.execution_proposal)),
        canonical,
    )
    assert plan.strategy_id == "Strategy_3_StatArb"
    assert plan.purpose == "TRACK3_SYNTHETIC_VALIDATION_ONLY"
    assert len(plan.legs) == 2
    assert plan.legs[0].side == canonical.side.value
    assert plan.legs[1].side == ("BUY" if canonical.side.value == "SELL" else "SELL")
    assert plan.legs[1].instrument_identity.instrument_id == "SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET"
    assert loop.multi_leg_bridge.identity_for_leg(plan, plan.legs[1]) == plan.legs[1].instrument_identity
    bridge = loop.multi_leg_bridge
    cash_identity = plan.legs[1].instrument_identity
    bridge.bundle.market.register_replay_cash_basket_quote(
        instrument_id=cash_identity.instrument_id, bid=49999.0, ask=50001.0, last=50000.0,
        timestamp=observed.isoformat(), unit_multiplier=float(cash_identity.unit_multiplier),
        source="SYNTHETIC:DERIVED_SCENARIO",
    )
    prepared_commands = []

    def stop_before_router(_plan, prepared):
        prepared_commands.extend(item[3] for item in prepared)
        raise ValueError("A23_STAGE9_S3_PRE_SUBMIT_VALIDATION_ONLY")

    bridge.validation_order_gate = stop_before_router
    preflight_result = bridge.execute(plan)
    assert preflight_result.routed_legs == 0
    assert preflight_result.filled_legs == 0
    assert len(prepared_commands) == 2
    assert [command.asset_type for command in prepared_commands] == ["FUTURES", "CASH_BASKET"]
    assert prepared_commands[1].instrument_identity == cash_identity
    assert prepared_commands[1].quantity == plan.legs[1].quantity
    assert all(report.rejected_reason == "A23_STAGE9_S3_PRE_SUBMIT_VALIDATION_ONLY" for report in preflight_result.reports)
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    assert vssf.metrics["order_commands"] == 0
    assert bridge.position_lot_store.open_lots() == ()


def test_s4_temporal_natural_signal_reaches_virtual_runtime_and_closes_flat():
    dataset = json.loads(DATASET.read_text(encoding="utf-8-sig"))
    rows = [row for row in dataset["rows"] if row["strategy_name"] == "S4"]
    loop = _loop("A23-STAGE8-S4-NATURAL-RUNTIME-E2E")
    strategy = loop.strategy_hub._orchestrator._registry.get("track4_gamma_scalping", "1.0")
    # Validation-only instance flags; production config and account limits are untouched.
    strategy.enabled = True
    strategy.capital_gate_min = Decimal("1")
    strategy.risk_limits_available = True

    entry_context, entry_time, entry_market = _context(loop, strategy, rows[2], actual_hedge_qty=0)
    entry_result, entry_signal, entry_canonical = _route_signal(
        loop, strategy, entry_context, entry_time, entry_market, "GAMMA_REBALANCE",
    )
    assert entry_signal.reason.startswith("GAMMA_REBALANCE")
    assert entry_canonical.timestamp == entry_time.isoformat()
    assert entry_result.filled_legs == 1
    assert entry_result.group_complete is True
    assert entry_result.position_flat is False
    assert entry_result.reports[0].execution_timestamp == entry_time
    assert entry_result.reports[0].filled_quantity == 1
    assert strategy.state.active_hedge_qty == -1

    hold_context, _, _ = _context(loop, strategy, rows[3], actual_hedge_qty=-1)
    hold_result = loop.strategy_hub.run({strategy.strategy_id: hold_context})
    assert not hold_result.failures
    assert hold_result.signals == ()
    assert strategy.state.scalp_high_pnl == Decimal("50000")

    close_context, close_time, close_market = _context(loop, strategy, rows[4], actual_hedge_qty=-1)
    close_result, close_signal, close_canonical = _route_signal(
        loop, strategy, close_context, close_time, close_market, "PROFIT_TAKEN_TRAILING_STOP",
    )
    assert close_signal.direction == "CLOSE"
    assert close_canonical.timestamp == close_time.isoformat()
    assert close_result.filled_legs == 1
    assert close_result.group_complete is True
    assert close_result.position_flat is True
    assert close_result.reports[0].execution_timestamp == close_time
    assert close_result.reports[0].filled_quantity == 1
    assert strategy.state.active_hedge_qty == 0
    assert strategy.state.is_active is False
    assert loop.multi_leg_bridge.position_lot_store.open_lots() == ()
    assert loop.multi_leg_bridge.pending_legs == {}
    assert loop.multi_leg_bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime.account.positions == {}


def test_s5_natural_gap_signal_delivers_approved_option_only_plan_to_runtime_without_broker_submission():
    loop = _loop("A23-STAGE9-S5-RUNTIME-APPROVAL", ("track5_gap_divergence", "2.0"))
    strategy = loop.strategy_hub._orchestrator._registry.get("track5_gap_divergence", "2.0")
    assert strategy.validation_only_policy_approved is True
    assert strategy.runtime_config_verified is True
    assert strategy.risk_limits_available is True

    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    tick = ReferenceCanonicalMarketTick(
        timestamp=observed.isoformat(), underlying_price=102.7,
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=3, validation_only=True, scenario_id="A23_STAGE9_S5_TEMPORAL",
    )
    loop.multi_leg_bridge.bundle.market.publish_replay_tick(tick)
    values = {
        "price.open": Decimal("101.2"), "price.gap": Decimal("1.2"),
        "price.last": Decimal("102.7"), "price.previous_close": Decimal("100"),
        "volatility.expected_move": Decimal("1.5"), "stats.z_score": Decimal("2.0"),
        "regime.market": "NORMAL",
    }
    metrics = {key: AnalyticsMetric(
        metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
        unit="ASSUMED_SYNTHETIC", as_of=observed,
        calculation_version="A23_STAGE9_S5_POLICY_V1", provenance=("ASSUMED_SYNTHETIC",),
    ) for key, value in values.items()}
    analytics = AnalyticsSnapshot(
        run_id="A23-STAGE9-S5-RUNTIME", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=metrics,
    )
    payload = Track5ExecutionInput(
        expiry="20261105", atm_strike=Decimal("100"), selected_strike=Decimal("110"),
        option_type="CALL", strike_rank=2, liquidity_score=Decimal("1"),
        gap_anchor_provenance="ASSUMED_SYNTHETIC",
    )
    context = StrategyContext(
        market_state=SimpleNamespace(ticks={"synthetic": tick}),
        strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
    )
    run = loop.strategy_hub.run({strategy.strategy_id: context})
    assert not run.failures
    signal = next(item for item in run.signals if item.execution_proposal is not None)
    identity = OptionInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S5:20261105:CALL:110",
        symbol="SYNTHETIC_S5_CALL_110", expiry="20261105", option_type="CALL",
        strike=Decimal("110"), contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    canonical = signal_to_canonical(
        signal, RuntimeSignalContext("A23-S5-RUNTIME", strategy.strategy_id, 102.7, observed.isoformat()),
        instrument_identity=identity,
    )
    plan = loop.multi_leg_plan_resolver(
        SimpleNamespace(context=context, result=SimpleNamespace(execution_proposal=signal.execution_proposal)),
        canonical,
    )
    assert plan.purpose == "TRACK5_OPTION_ONLY_ENTRY"
    assert len(plan.legs) == 1
    assert plan.legs[0].side == "BUY" and plan.legs[0].quantity == 1
    assert plan.legs[0].instrument_identity == identity
    assert loop.multi_leg_bridge.identity_for_leg(plan, plan.legs[0]) == identity
    vssf = loop.multi_leg_bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    assert vssf.metrics["order_commands"] == 0

def test_s5_natural_option_entry_reaches_virtual_runtime_and_fills_one_lot():
    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    loop = _loop("A23-STAGE9-S5-VIRTUAL-FILL", ("track5_gap_divergence", "2.0"))
    strategy = loop.strategy_hub._orchestrator._registry.get("track5_gap_divergence", "2.0")
    strategy.runtime_config_verified = True
    strategy.risk_limits_available = True
    strategy.validation_only_policy_approved = True
    tick = ReferenceCanonicalMarketTick(
        timestamp=observed.isoformat(), underlying_price=102.7,
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=4, validation_only=True, scenario_id="A23_STAGE9_S5_VIRTUAL_FILL",
    )
    loop.multi_leg_bridge.bundle.market.publish_replay_tick(tick)
    values = {
        "price.open": Decimal("101.2"), "price.gap": Decimal("1.2"),
        "price.last": Decimal("102.7"), "price.previous_close": Decimal("100"),
        "volatility.expected_move": Decimal("1.5"), "stats.z_score": Decimal("2.0"),
        "regime.market": "NORMAL",
    }
    metrics = {key: AnalyticsMetric(
        metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
        unit="ASSUMED_SYNTHETIC", as_of=observed,
        calculation_version="A23_STAGE9_S5_POLICY_V1", provenance=("ASSUMED_SYNTHETIC",),
    ) for key, value in values.items()}
    analytics = AnalyticsSnapshot(
        run_id="A23-STAGE9-S5-VIRTUAL-FILL", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=metrics,
    )
    payload = Track5ExecutionInput(
        expiry="20261105", atm_strike=Decimal("100"), selected_strike=Decimal("110"),
        option_type="CALL", strike_rank=2, liquidity_score=Decimal("1"),
        gap_anchor_provenance="ASSUMED_SYNTHETIC",
    )
    context = StrategyContext(
        market_state=SimpleNamespace(ticks={"synthetic": tick}), strategy_id=strategy.strategy_id,
        input=StrategyInput(payload=payload), analytics=analytics,
    )
    run = loop.strategy_hub.run({strategy.strategy_id: context})
    assert not run.failures
    signal = next(item for item in run.signals if item.execution_proposal is not None)
    identity = OptionInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S5:20261105:CALL:110",
        symbol="SYNTHETIC_S5_CALL_110", expiry="20261105", option_type="CALL",
        strike=Decimal("110"), contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    canonical = signal_to_canonical(
        signal, RuntimeSignalContext("A23-S5-VIRTUAL-FILL", strategy.strategy_id, 102.7, observed.isoformat()),
        instrument_identity=identity,
    )
    plan = loop.multi_leg_plan_resolver(
        SimpleNamespace(context=context, result=SimpleNamespace(execution_proposal=signal.execution_proposal)),
        canonical,
    )
    assert plan.purpose == "TRACK5_OPTION_ONLY_ENTRY"
    assert len(plan.legs) == 1 and plan.legs[0].quantity == 1
    bridge = loop.multi_leg_bridge
    from core.option.option_master import KisOptionContractIdentity
    bridge.option_master.register_contract_identity(KisOptionContractIdentity(
        shrn_iscd=identity.instrument_id, stnd_iscd=identity.symbol, expiry=identity.expiry,
        option_type=identity.option_type, strike=identity.strike,
        contract_multiplier=identity.contract_multiplier, instrument_family="STANDARD",
        product_series="MONTHLY", expiry_source="SYNTHETIC:DERIVED_SCENARIO",
    ))
    bridge.bundle.market.register_replay_option_quote(
        symbol=identity.instrument_id, option_type=identity.option_type,
        strike=float(identity.strike), expiry=identity.expiry, bid=10.9, ask=11.0, last=10.95,
        timestamp=observed.isoformat(), contract_multiplier=250000,
        source="SYNTHETIC:DERIVED_SCENARIO",
    )
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime

    event_time = observed

    def freshness(_plan, _leg, resolved_identity, command):
        digest = sha256(f"{event_time.isoformat()}|{resolved_identity.instrument_id}|A23_STAGE9_S5".encode()).hexdigest()
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH, reason="A23_STAGE9_ASSUMED_SYNTHETIC",
            policy_version="A23-STAGE9-S5-TEMPORAL-v1", source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="A23_STAGE9_VIRTUAL_ONLY", environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id, symbol=command.broker_symbol,
            source_instant=event_time, received_at=event_time, evidence_sha256=digest,
        )

    bridge.freshness_verdict_provider = freshness
    result = bridge.execute(plan)
    assert result.filled_legs == 1
    assert result.group_complete is True
    assert result.position_flat is False
    assert result.reports[0].filled_quantity == 1
    assert result.reports[0].execution_timestamp == observed
    assert strategy.state.is_active is True
    assert vssf.metrics["order_commands"] == 1

    exit_signal = None
    for minute, seq_id in ((11, 5), (12, 6)):
        event_time = observed.replace(minute=minute)
        exit_tick = ReferenceCanonicalMarketTick(
            timestamp=event_time.isoformat(), underlying_price=99.8,
            underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
            seq_id=seq_id, validation_only=True, scenario_id="A23_STAGE9_S5_VIRTUAL_EXIT",
        )
        bridge.bundle.market.publish_replay_tick(exit_tick)
        exit_values = dict(values)
        exit_values["price.last"] = Decimal("99.8")
        exit_metrics = {key: AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="ASSUMED_SYNTHETIC", as_of=event_time,
            calculation_version="A23_STAGE9_S5_POLICY_V1", provenance=("ASSUMED_SYNTHETIC",),
        ) for key, value in exit_values.items()}
        exit_analytics = AnalyticsSnapshot(
            run_id="A23-STAGE9-S5-VIRTUAL-EXIT", instrument_identity=None, as_of=event_time,
            timeframe="tick", window=1, analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=exit_metrics,
        )
        exit_context = StrategyContext(
            market_state=SimpleNamespace(ticks={"synthetic": exit_tick}), strategy_id=strategy.strategy_id,
            input=StrategyInput(payload=payload), analytics=exit_analytics,
        )
        exit_run = loop.strategy_hub.run({strategy.strategy_id: exit_context})
        assert not exit_run.failures
        proposals = [item for item in exit_run.signals if item.execution_proposal is not None]
        if proposals:
            exit_signal = proposals[0]

    assert exit_signal is not None
    assert exit_signal.execution_proposal.tag_id == "GAP_DIVERGENCE_OPTION_SECOND_EXIT"
    canonical_exit = signal_to_canonical(
        exit_signal, RuntimeSignalContext("A23-S5-VIRTUAL-EXIT", strategy.strategy_id, 99.8, event_time.isoformat()),
        instrument_identity=identity,
    )
    exit_plan = loop.multi_leg_plan_resolver(
        SimpleNamespace(context=exit_context, result=SimpleNamespace(execution_proposal=exit_signal.execution_proposal)),
        canonical_exit,
    )
    assert exit_plan.purpose == "TRACK5_GAP_HEDGE_OPTION_EXIT"
    assert len(exit_plan.legs) == 1 and exit_plan.legs[0].side == "SELL" and exit_plan.legs[0].quantity == 1
    bridge.bundle.market.register_replay_option_quote(
        symbol=identity.instrument_id, option_type=identity.option_type, strike=float(identity.strike),
        expiry=identity.expiry, bid=9.8, ask=9.9, last=9.85, timestamp=event_time.isoformat(),
        contract_multiplier=250000, source="SYNTHETIC:DERIVED_SCENARIO",
    )
    exit_result = bridge.execute(exit_plan)
    assert exit_result.filled_legs == 1
    assert exit_result.group_complete is True
    assert exit_result.position_flat is True
    assert exit_result.reports[0].filled_quantity == 1
    assert exit_result.reports[0].execution_timestamp == event_time
    assert bridge.position_lot_store.open_lots() == ()
    assert strategy.state.is_active is False
    assert vssf.metrics["order_commands"] == 2




def test_s3_natural_signal_executes_both_approved_synthetic_legs_in_virtual_runtime():
    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    loop = _loop("A23-STAGE9-S3-VIRTUAL-RUNTIME", ("Strategy_3_StatArb", "1.0"))
    strategy = loop.strategy_hub._orchestrator._registry.get("Strategy_3_StatArb", "1.0")
    assert strategy.enabled is True
    assert strategy.capital_gate_min == Decimal("1")
    assert strategy.risk_limits_available is True
    strategy.base_round_trip_cost = 10000.0

    tick = ReferenceCanonicalMarketTick(
        timestamp=observed.isoformat(), underlying_price=0.2,
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=3, validation_only=True, scenario_id="A23_STAGE9_S3_VIRTUAL_RUNTIME",
    )
    loop.multi_leg_bridge.bundle.market.publish_replay_tick(tick)
    loop.multi_leg_bridge.bundle.market._futures_price = Decimal("0.2")
    payload = Track3MarketInput(
        spread_history=(0.5, 1.2, 2.2), active_vol=1.0, base_vol=1.0,
        time_str=observed.strftime("%H:%M:%S"), current_price=0.2,
        contract_multiplier=250000.0, regime="NORMAL", date_str="20261102",
        spread_identity_verified=True, futures_identity_verified=True, cost_model_verified=True,
    )
    values = {
        "spread.z_score": 2.2, "spread.std": 10.0, "volatility.ratio": 1.0,
        "microstructure.spread": 0.1, "price.change_rate": 0.0, "market.gap_pct": 0.0,
        "cost.fees": 0.0, "portfolio.current_pnl": 0.0, "portfolio.options_pnl": 0.0,
        "portfolio.premium_spent": 100000.0, "market.current_regime": "NORMAL",
    }
    metrics = {key: AnalyticsMetric(
        metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
        unit="ASSUMED_SYNTHETIC", as_of=observed,
        calculation_version="A23_STAGE9_S3_POLICY_V1", provenance=("ASSUMED_SYNTHETIC",),
    ) for key, value in values.items()}
    analytics = AnalyticsSnapshot(
        run_id="A23-STAGE9-S3-VIRTUAL-RUNTIME", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE9_S3_POLICY_V1", metrics=metrics,
    )
    context = StrategyContext(
        market_state=SimpleNamespace(ticks={"synthetic": tick}),
        strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
    )
    run = loop.strategy_hub.run({strategy.strategy_id: context})
    assert not run.failures
    signal = next(item for item in run.signals if item.execution_proposal is not None)
    evaluation = SimpleNamespace(context=context, result=SimpleNamespace(execution_proposal=signal.execution_proposal))
    identity = loop.identity_provider(evaluation, tick, asset_type="FUTURES")
    canonical = signal_to_canonical(
        signal, RuntimeSignalContext("A23-S3-VIRTUAL-RUNTIME", strategy.strategy_id, 0.2, observed.isoformat()),
        instrument_identity=identity,
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan.purpose == "TRACK3_SYNTHETIC_VALIDATION_ONLY"
    assert len(plan.legs) == 2
    assert [leg.quantity for leg in plan.legs] == [1, 1]

    bridge = loop.multi_leg_bridge
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    vssf.order_book.update_bid_ask(0.2, 0.2, identity.instrument_id)
    event_time = observed

    def freshness(_plan, _leg, resolved_identity, command):
        digest = sha256(f"{event_time.isoformat()}|{command.instrument_id}|A23_STAGE9_S3_VIRTUAL_RUNTIME".encode()).hexdigest()
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH, reason="A23_STAGE9_ASSUMED_SYNTHETIC",
            policy_version="A23-STAGE9-S3-TEMPORAL-v1", source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="A23_STAGE9_VIRTUAL_ONLY", environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id, symbol=command.broker_symbol,
            source_instant=event_time, received_at=event_time, evidence_sha256=digest,
        )

    bridge.freshness_verdict_provider = freshness
    result = bridge.execute(plan)
    assert result.routed_legs == 2
    assert result.filled_legs == 2
    assert result.group_complete is True
    assert result.position_flat is False
    assert len(result.reports) == 2
    assert all(report.status == "FILLED" and report.filled_quantity == 1 for report in result.reports)
    assert all(report.execution_timestamp == observed for report in result.reports)
    assert {lot.instrument_id for lot in bridge.position_lot_store.open_lots()} == {
        plan.legs[0].instrument_identity.instrument_id,
        plan.legs[1].instrument_identity.instrument_id,
    }
    assert vssf.metrics["order_commands"] == 2

    # A later, converged synthetic spread observation must generate a natural close signal.
    exit_at = datetime.fromisoformat("2026-11-02T09:25:00+09:00")
    event_time = exit_at
    exit_tick = ReferenceCanonicalMarketTick(
        timestamp=exit_at.isoformat(), underlying_price=0.2,
        underlying_symbol="SYNTHETIC_KOSPI200", instrument_id="SYNTHETIC_KOSPI200",
        seq_id=4, validation_only=True, scenario_id="A23_STAGE9_S3_VIRTUAL_RUNTIME",
    )
    bridge.bundle.market.publish_replay_tick(exit_tick)
    bridge.bundle.market._futures_price = Decimal("0.2")
    cash_identity = plan.legs[1].instrument_identity
    bridge.bundle.market.register_replay_cash_basket_quote(
        instrument_id=cash_identity.instrument_id, bid=49999.0, ask=50001.0, last=50000.0,
        timestamp=exit_at.isoformat(), unit_multiplier=float(cash_identity.unit_multiplier),
        source="SYNTHETIC:DERIVED_SCENARIO",
    )
    vssf.order_book.update_bid_ask(0.2, 0.2, identity.instrument_id)
    exit_values = dict(values)
    exit_values.update({"spread.z_score": 0.1, "portfolio.current_pnl": 50000.0})
    exit_metrics = {key: AnalyticsMetric(
        metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
        unit="ASSUMED_SYNTHETIC", as_of=exit_at,
        calculation_version="A23_STAGE9_S3_POLICY_V1", provenance=("ASSUMED_SYNTHETIC",),
    ) for key, value in exit_values.items()}
    exit_analytics = AnalyticsSnapshot(
        run_id="A23-STAGE9-S3-VIRTUAL-RUNTIME", instrument_identity=None, as_of=exit_at,
        timeframe="tick", window=1, analytics_version="A23_STAGE9_S3_POLICY_V1", metrics=exit_metrics,
    )
    exit_payload = Track3MarketInput(
        spread_history=(0.5, 1.2, 0.1), active_vol=1.0, base_vol=1.0,
        time_str=exit_at.strftime("%H:%M:%S"), current_price=0.2,
        contract_multiplier=250000.0, regime="NORMAL", date_str="20261102",
        spread_identity_verified=True, futures_identity_verified=True, cost_model_verified=True,
    )
    exit_context = StrategyContext(
        market_state=SimpleNamespace(ticks={"synthetic": exit_tick}),
        strategy_id=strategy.strategy_id, input=StrategyInput(payload=exit_payload), analytics=exit_analytics,
    )
    exit_run = loop.strategy_hub.run({strategy.strategy_id: exit_context})
    assert not exit_run.failures
    exit_signal = next(item for item in exit_run.signals if item.execution_proposal is not None)
    assert exit_signal.execution_proposal.tag_id == "CLOSE_STAT_ARB"
    exit_evaluation = SimpleNamespace(context=exit_context, result=SimpleNamespace(execution_proposal=exit_signal.execution_proposal))
    exit_canonical = signal_to_canonical(
        exit_signal, RuntimeSignalContext("A23-S3-VIRTUAL-RUNTIME-CLOSE", strategy.strategy_id, 0.2, exit_at.isoformat()),
        instrument_identity=identity,
    )
    exit_plan = loop.multi_leg_plan_resolver(exit_evaluation, exit_canonical)
    exit_sides = {leg.instrument_identity.instrument_id: leg.side for leg in exit_plan.legs}
    assert exit_sides[identity.instrument_id] == "BUY"
    assert exit_sides[cash_identity.instrument_id] == "SELL"
    exit_result = bridge.execute(exit_plan)
    assert exit_result.routed_legs == 2
    assert exit_result.filled_legs == 2
    assert exit_result.group_complete is True
    assert exit_result.position_flat is True
    assert all(report.status == "FILLED" and report.filled_quantity == 1 for report in exit_result.reports)
    assert all(report.execution_timestamp == exit_at for report in exit_result.reports)
    assert bridge.position_lot_store.open_lots() == ()
    assert vssf.account.positions == {}
    assert vssf.metrics["order_commands"] == 4



def test_validation_only_replay_duplicate_key_memory_is_bounded_to_current_timestamp():
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=InMemoryOptionContractMaster(auto_load_kis_source=False),
        initial_capital=1_000_000_000.0,
    )
    market = bootstrap.bundle.market
    for sequence in range(1, 1001):
        tick = ReferenceCanonicalMarketTick(
            timestamp=f"2026-11-02T09:{sequence // 60:02d}:{sequence % 60:02d}+09:00",
            underlying_price=100.0,
            underlying_symbol="SYNTHETIC_KOSPI200",
            instrument_id="SYNTHETIC_KOSPI200",
            seq_id=sequence,
            validation_only=True,
            scenario_id="A23_STAGE8_BOUNDED_EVENT_GUARD",
        )
        market.publish_replay_tick(tick)
        assert len(market._seen_validation_only_replay_event_keys) == 1
