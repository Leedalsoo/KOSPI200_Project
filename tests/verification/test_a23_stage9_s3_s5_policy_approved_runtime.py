from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

from application.composition.track3_multi_leg_execution_plan_adapter import Track3MultiLegExecutionPlanAdapter
from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
from contracts.futures_contract_spec import FuturesProductType
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.types import SyntheticCashBasketIdentity, ExecutionLeg, MultiLegExecutionPlan
from contracts.analytics import AnalyticsMetric, AnalyticsSnapshot, AnalyticsStatus
from core.strategy.track5_gap_divergence import Track5ExecutionInput, Track5GapDivergence


def test_s3_approved_synthetic_cash_basket_identity_builds_notional_hedged_runtime_plan():
    futures = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S3:FUTURES_PROXY",
        symbol="SYNTHETIC_FUTURES_PROXY",
        product_type=FuturesProductType.STANDARD,
        contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    cash = SyntheticCashBasketIdentity(
        instrument_id="SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET",
        symbol="SYNTHETIC_CASH_PROXY",
        unit_multiplier=Decimal("1"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    plan = Track3MultiLegExecutionPlanAdapter().build_plan(
        strategy_id="Strategy_3_StatArb", group_id="A23-S3-APPROVED-SYNTHETIC",
        side="SELL", quantity=1, identity=futures, cash_basket_identity=cash,
        futures_price=Decimal("1081.05615793134986150"), cash_price=Decimal("50000"), cash_beta=Decimal("1"),
        validation_only_synthetic=True,
    )
    assert plan.purpose == "TRACK3_SYNTHETIC_VALIDATION_ONLY"
    assert len(plan.legs) == 2
    assert (plan.legs[0].leg_id, plan.legs[0].side, plan.legs[0].quantity) == ("FUTURES_SPREAD", "SELL", 1)
    assert plan.legs[0].instrument_identity == futures
    assert (plan.legs[1].leg_id, plan.legs[1].side, plan.legs[1].quantity) == ("CASH_BASKET_HEDGE", "BUY", 5405)
    assert plan.legs[1].instrument_identity == cash


def test_s3_virtual_runtime_accepts_only_explicit_synthetic_cash_identity_for_s3_plan():
    cash = SyntheticCashBasketIdentity(
        instrument_id="SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET", symbol="SYNTHETIC_CASH_PROXY",
        unit_multiplier=Decimal("1"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    plan = MultiLegExecutionPlan(
        group_id="A23-S3-CASH-IDENTITY", strategy_id="Strategy_3_StatArb",
        purpose="TRACK3_SYNTHETIC_VALIDATION_ONLY",
        legs=(ExecutionLeg("CASH_BASKET_HEDGE", "BUY", 1, instrument_identity=cash),),
    )
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    assert bridge.identity_for_leg(plan, plan.legs[0]) == cash


def test_s3_virtual_command_context_accepts_synthetic_cash_basket_without_live_transport_alias():
    from environments.virtual.execution.vssf_command_context_provider import CanonicalVSSFCommandContextProvider
    from contracts.types import BrokerOrderCommand

    cash = SyntheticCashBasketIdentity(
        instrument_id="SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET", symbol="SYNTHETIC_CASH_PROXY",
        unit_multiplier=Decimal("1"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    command = BrokerOrderCommand(
        client_order_id="A23-S3-CASH-ORDER", instrument_id=cash.instrument_id,
        side="BUY", quantity=1, order_type="LIMIT", broker_symbol=cash.symbol,
        instrument_identity=cash, asset_type="CASH_BASKET", requested_price=Decimal("100"),
        strategy_id="Strategy_3_StatArb", order_purpose="TRACK3_SYNTHETIC_VALIDATION_ONLY",
        track_id="Strategy_3_StatArb", tag_id="CASH_BASKET_HEDGE",
        group_id="A23-S3-CASH-IDENTITY", leg_id="CASH_BASKET_HEDGE",
    )
    canonical = CanonicalVSSFCommandContextProvider().build_command(command)
    assert canonical.asset_type.value == "CASH_BASKET"
    assert canonical.instrument_id == cash.instrument_id
    assert canonical.identity_source == "SYNTHETIC:DERIVED_SCENARIO"


def test_s5_user_approved_replacement_policy_emits_natural_option_entry_from_synthetic_gap():
    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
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
    snapshot = AnalyticsSnapshot(
        run_id="A23-STAGE9-S5-NATURAL-GAP", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=metrics,
    )
    execution_input = Track5ExecutionInput(
        expiry="20261105", atm_strike=Decimal("100"), selected_strike=Decimal("110"),
        option_type="CALL", strike_rank=2, liquidity_score=Decimal("1"),
        gap_anchor_provenance="ASSUMED_SYNTHETIC",
    )
    strategy = Track5GapDivergence(
        runtime_config_verified=True, risk_limits_available=True,
        validation_only_policy_approved=True,
    )
    signals = strategy.evaluate_gap(snapshot, execution_input)
    assert len(signals) == 1
    proposal = signals[0].execution_proposal
    assert proposal.asset_type == "OPTION" and proposal.side == "BUY"
    assert proposal.proposed_quantity == 1
    assert proposal.tag_id == "GAP_DIVERGENCE_ENTRY_OPTION"
    plan = strategy.build_execution_plan("A23-S5-APPROVED-SYNTHETIC", proposal=proposal)
    assert plan.purpose == "TRACK5_OPTION_ONLY_ENTRY"


def test_s3_synthetic_temporal_path_emits_entry_and_exit_signals_into_two_leg_runtime_plans():
    from core.strategy.track3_statistical_arbitrage import Track3MarketInput, Track3StatisticalArbitrage

    def snapshot(z_score, pnl, observed):
        values = {
            "spread.z_score": Decimal(str(z_score)), "spread.std": Decimal("1"),
            "volatility.ratio": Decimal("1"), "microstructure.spread": Decimal("0.1"),
            "price.change_rate": Decimal("0.01"), "market.gap_pct": Decimal("0.01"),
            "cost.fees": Decimal("0"), "portfolio.current_pnl": Decimal(str(pnl)),
            "portfolio.options_pnl": Decimal("0"), "portfolio.premium_spent": Decimal("10000"),
            "market.current_regime": "NORMAL",
        }
        metrics = {key: AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="ASSUMED_SYNTHETIC", as_of=observed,
            calculation_version="A23_STAGE9_S3_POLICY_V1", provenance=("ASSUMED_SYNTHETIC",),
        ) for key, value in values.items()}
        return AnalyticsSnapshot(
            run_id="A23-STAGE9-S3-NATURAL", instrument_identity=None, as_of=observed,
            timeframe="tick", window=1, analytics_version="A23_STAGE9_S3_POLICY_V1", metrics=metrics,
        )

    strategy = Track3StatisticalArbitrage(enabled=True, capital_gate_min=1, risk_limits_available=True)
    market_input = Track3MarketInput(
        spread_history=(0.1, 0.2, 0.3), active_vol=1, base_vol=1,
        price_change_rate=0.01, bid_ask_spread=0.1, gap_pct=0.01,
        time_str="09:10:00", market_stable=True, spread_normalizing=True,
        current_price=1081.05615793134986150, contract_multiplier=250000, regime="NORMAL", date_str="2026-11-02",
        spread_identity_verified=True, futures_identity_verified=True, cost_model_verified=True,
    )
    entry_at = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    entry = strategy.evaluate_input(market_input, snapshot(2.2, 0, entry_at))
    assert entry.status == "ENTER" and len(entry.signals) == 1
    assert entry.signals[0].execution_proposal.asset_type == "FUTURES"

    futures = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S3:FUTURES_PROXY", symbol="SYNTHETIC_FUTURES_PROXY",
        product_type=FuturesProductType.STANDARD, contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    cash = SyntheticCashBasketIdentity(
        instrument_id="SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET", symbol="SYNTHETIC_CASH_PROXY",
        unit_multiplier=Decimal("1"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    adapter = Track3MultiLegExecutionPlanAdapter()
    entry_plan = adapter.build_plan(
        strategy_id="Strategy_3_StatArb", group_id="A23-S3-NATURAL-ENTRY", side="SELL",
        quantity=1, identity=futures, cash_basket_identity=cash, futures_price=Decimal("100"),
        cash_price=Decimal("100"), cash_beta=Decimal("1"), validation_only_synthetic=True,
    )
    assert len(entry_plan.legs) == 2

    exit_at = datetime.fromisoformat("2026-11-02T09:25:00+09:00")
    exit_result = strategy.evaluate_input(market_input, snapshot(0.1, 50000, exit_at))
    assert exit_result.status == "CLOSED" and len(exit_result.signals) == 1
    exit_plan = adapter.build_plan(
        strategy_id="Strategy_3_StatArb", group_id="A23-S3-NATURAL-EXIT", side="BUY",
        quantity=1, identity=futures, cash_basket_identity=cash, futures_price=Decimal("100"),
        cash_price=Decimal("100"), cash_beta=Decimal("1"), validation_only_synthetic=True,
    )
    assert exit_plan.legs[0].side == "BUY" and exit_plan.legs[1].side == "SELL"


def test_s5_approved_synthetic_entry_can_reassess_and_emit_natural_option_exit():
    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    values = {
        "price.open": Decimal("101.2"), "price.gap": Decimal("1.2"),
        "price.last": Decimal("102.7"), "price.previous_close": Decimal("100"),
        "volatility.expected_move": Decimal("1.5"), "stats.z_score": Decimal("2.0"),
        "regime.market": "NORMAL",
    }
    metrics = {key: AnalyticsMetric(
        metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
        unit="ASSUMED_SYNTHETIC", as_of=observed, calculation_version="A23_STAGE9_S5_POLICY_V1",
        provenance=("ASSUMED_SYNTHETIC",),
    ) for key, value in values.items()}
    snapshot = AnalyticsSnapshot(
        run_id="A23-STAGE9-S5-NATURAL-GAP", instrument_identity=None, as_of=observed,
        timeframe="tick", window=1, analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=metrics,
    )
    strategy = Track5GapDivergence(
        runtime_config_verified=True, risk_limits_available=True, validation_only_policy_approved=True,
    )
    execution_input = Track5ExecutionInput(
        expiry="20261105", atm_strike=Decimal("100"), selected_strike=Decimal("110"),
        option_type="CALL", strike_rank=2, liquidity_score=Decimal("1"),
        gap_anchor_provenance="ASSUMED_SYNTHETIC",
    )
    entry = strategy.evaluate_gap(snapshot, execution_input)
    assert len(entry) == 1
    strategy.on_execution_result(
        "TRACK5_OPTION_ONLY_ENTRY",
        SimpleNamespace(
            reports=(SimpleNamespace(status="FILLED", filled_quantity=1, remaining_quantity=0,
                                     execution_id="S5-ENTRY-FILL", execution_timestamp=observed,
                                     execution_price=Decimal("11")),),
            group_complete=True, position_flat=False,
        ),
    )
    assert strategy.state.is_active
    assert strategy.evaluate_mean_reversion(Decimal("99.8")) == ()
    exit_signals = strategy.evaluate_mean_reversion(Decimal("99.8"))
    assert len(exit_signals) == 1
    assert exit_signals[0].execution_proposal.tag_id == "GAP_DIVERGENCE_OPTION_SECOND_EXIT"


def test_s3_synthetic_identity_requires_explicit_runtime_approval():
    from application.composition.track3_multi_leg_execution_plan_adapter import Track3MultiLegExecutionPlanAdapter
    import pytest

    futures = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S3:FUTURES_PROXY", symbol="SYNTHETIC_FUTURES_PROXY",
        product_type=FuturesProductType.STANDARD, contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    cash = SyntheticCashBasketIdentity(
        instrument_id="SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET", symbol="SYNTHETIC_CASH_PROXY",
        unit_multiplier=Decimal("1"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    with pytest.raises(ValueError, match="TRACK3_SYNTHETIC_RUNTIME_APPROVAL_REQUIRED"):
        Track3MultiLegExecutionPlanAdapter().build_plan(
            strategy_id="Strategy_3_StatArb", group_id="A23-S3-NOT-APPROVED", side="SELL",
            quantity=1, identity=futures, cash_basket_identity=cash,
            futures_price=Decimal("1081.05615793134986150"), cash_price=Decimal("50000"),
        )


def test_s5_approved_policy_still_blocks_unverified_anchor_and_subthreshold_gap():
    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    for gap, anchor, expected in (
        (Decimal("1.2"), None, "TRACK5_GAP_ANCHOR_UNVERIFIED"),
        (Decimal("0.9"), "ASSUMED_SYNTHETIC", "TRACK5_MIN_GAP_NOT_MET"),
    ):
        values = {
            "price.open": Decimal("101.2"), "price.gap": gap, "price.last": Decimal("102.7"),
            "price.previous_close": Decimal("100"), "volatility.expected_move": Decimal("1.5"),
            "stats.z_score": Decimal("2.0"), "regime.market": "NORMAL",
        }
        metrics = {key: AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="ASSUMED_SYNTHETIC", as_of=observed, calculation_version="A23_STAGE9_S5_POLICY_V1",
            provenance=("ASSUMED_SYNTHETIC",),
        ) for key, value in values.items()}
        snapshot = AnalyticsSnapshot(
            run_id="A23-STAGE9-S5-GATE", instrument_identity=None, as_of=observed,
            timeframe="tick", window=1, analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=metrics,
        )
        execution_input = Track5ExecutionInput(
            expiry="20261105", atm_strike=Decimal("100"), selected_strike=Decimal("110"),
            option_type="CALL", strike_rank=2, liquidity_score=Decimal("1"),
            gap_anchor_provenance=anchor,
        )
        strategy = Track5GapDivergence(
            runtime_config_verified=True, risk_limits_available=True, validation_only_policy_approved=True,
        )
        assert strategy.evaluate_gap(snapshot, execution_input) == ()
        assert strategy.last_block_reason == expected


def test_s3_runtime_input_provider_marks_identity_only_under_explicit_synthetic_approval():
    from application.composition.track3_runtime_input_provider import Track3RuntimeInputProvider
    from contracts.track3_runtime_input_source import Track3RuntimeInput

    observed = datetime.fromisoformat("2026-11-02T09:10:00+09:00")
    payload = Track3RuntimeInput(
        observed_at=observed, spread_history=tuple(0.001 * i for i in range(12)),
        active_vol=0.01, base_vol=0.009, price_change_rate=0.01, bid_ask_spread=0.1,
        gap_pct=0.01, is_gap=True, market_stable=True, spread_normalizing=True,
        allow_size_up=True, total_fees=0.0, premium_spent=0.0,
        options_legs=({"instrument_id": "SYNTHETIC_OPTION", "qty": 1},),
        contract_multiplier=250000.0, source="SYNTHETIC:DERIVED_SCENARIO",
    )
    class Source:
        def get_input(self, symbol, observed_at):
            return payload if symbol == "KOSPI200" else None

    market_state = SimpleNamespace(
        as_of=observed, ticks={"KOSPI200": SimpleNamespace(price=1081.056)},
    )
    blocked = Track3RuntimeInputProvider(Source()).build(market_state)
    approved = Track3RuntimeInputProvider(Source(), validation_only_synthetic=True).build(market_state)
    assert blocked.input.payload.spread_identity_verified is False
    assert blocked.input.payload.futures_identity_verified is False
    assert approved.input.payload.spread_identity_verified is True
    assert approved.input.payload.futures_identity_verified is True
    assert approved.input.data_status["authoritative_futures_identity"] == "SYNTHETIC_VALIDATION_ONLY"
    assert approved.input.data_status["validation_only"] is True
    assert approved.input.data_status["production_runtime_eligible"] is False


def test_s5_resets_opening_window_anchor_on_each_new_trading_day():
    def make_snapshot(observed, *, last, gap):
        values = {
            "price.open": last,
            "price.gap": gap,
            "price.last": last,
            "price.previous_close": last - gap,
            "volatility.expected_move": Decimal("2.0"),
            "stats.z_score": Decimal("0.5"),
            "regime.market": "NORMAL",
        }
        metrics = {key: AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="ASSUMED_SYNTHETIC", as_of=observed,
            calculation_version="A23_STAGE9_S5_POLICY_V1",
            provenance=("ASSUMED_SYNTHETIC",),
        ) for key, value in values.items()}
        return AnalyticsSnapshot(
            run_id="A23-STAGE9-S5-SESSION-RESET", instrument_identity=None,
            as_of=observed, timeframe="tick", window=1,
            analytics_version="A23_STAGE9_S5_POLICY_V1", metrics=metrics,
        )

    strategy = Track5GapDivergence(
        runtime_config_verified=True, risk_limits_available=True,
        validation_only_policy_approved=True,
    )
    execution_input = Track5ExecutionInput(
        expiry="20261105", atm_strike=Decimal("110"), selected_strike=Decimal("110"),
        option_type="CALL", strike_rank=0, liquidity_score=Decimal("1"),
        gap_anchor_provenance="ASSUMED_SYNTHETIC",
    )
    first_open = datetime.fromisoformat("2026-11-03T09:00:00+09:00")
    second_open = datetime.fromisoformat("2026-12-18T09:00:00+09:00")
    same_day_later = datetime.fromisoformat("2026-12-18T09:10:00+09:00")

    assert strategy.evaluate_gap(
        make_snapshot(first_open, last=Decimal("1109.3093"), gap=Decimal("1.183")),
        execution_input,
    ) == ()
    assert strategy.state.session_start_at == first_open
    assert strategy.state.session_start_price == Decimal("1109.3093")

    assert strategy.evaluate_gap(
        make_snapshot(second_open, last=Decimal("1110.2"), gap=Decimal("1.2")),
        execution_input,
    ) == ()
    assert strategy.state.session_start_at == second_open
    assert strategy.state.session_start_price == Decimal("1110.2")

    assert strategy.evaluate_gap(
        make_snapshot(same_day_later, last=Decimal("1111.0"), gap=Decimal("1.2")),
        execution_input,
    ) == ()
    assert strategy.state.session_start_at == second_open
    assert strategy.state.session_start_price == Decimal("1110.2")
