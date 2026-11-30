from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from types import SimpleNamespace

import pytest

from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4MarketInput


def _market_input() -> Track4MarketInput:
    return Track4MarketInput(
        observed_at=datetime(2026, 11, 25, 10, 0),
        current_price=Decimal("880"),
        active_vol=Decimal("20"),
        base_vol=Decimal("15"),
        time_str="10:00:00",
        current_delta=Decimal("1000000"),
        current_gamma=Decimal("1"),
        current_pnl=Decimal("0"),
        current_equity=Decimal("1000000"),
        price_history=(Decimal("879"), Decimal("880")),
    )


def test_track4_strategy_state_records_hedge_target_before_any_fill() -> None:
    """Characterize target-vs-actual state; this is not a Production approval."""
    strategy = Track4GammaScalping(
        enabled=True,
        capital_gate_min=Decimal("1"),
        risk_limits_available=True,
    )

    signals = strategy.evaluate_delta_hedge(
        _market_input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=2,
        actual_hedge_qty=0,
        pending_hedge_qty=0,
    )

    assert len(signals) == 1
    proposal = signals[0].execution_proposal
    assert proposal is not None
    assert proposal.tag_id == "GAMMA_REBALANCE"
    assert proposal.side == "SELL"
    assert proposal.proposed_quantity == 2

    # The strategy records the target as active before an execution result exists.
    assert strategy.state.active_hedge_qty == -2

    # A synthetic partial/pending result is not consumed by the entry callback.
    strategy.on_execution_result(
        "GAMMA_REBALANCE",
        SimpleNamespace(
            group_complete=False,
            position_flat=False,
            filled_quantity=1,
            remaining_quantity=1,
            pending_legs=1,
        ),
    )
    assert strategy.state.active_hedge_qty == -2

    # A synthetic rejected/no-fill result also leaves the target recorded as active.
    strategy.on_execution_result(
        "GAMMA_REBALANCE",
        SimpleNamespace(
            group_complete=False,
            position_flat=True,
            filled_quantity=0,
            remaining_quantity=2,
            pending_legs=0,
        ),
    )
    assert strategy.state.active_hedge_qty == -2

def test_s4_group_callback_exposes_fill_events_but_not_order_side_or_instrument() -> None:
    """Characterize the group callback payload without inventing S4 fill ownership policy."""
    from application.composition.virtual_multi_leg_execution import (
        MultiLegExecutionResult,
        VirtualMultiLegExecutionBridge,
    )
    from contracts.types import ExecutionFill, ExecutionReport

    strategy = Track4GammaScalping(
        enabled=True,
        capital_gate_min=Decimal("1"),
        risk_limits_available=True,
    )
    strategy.evaluate_delta_hedge(
        _market_input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=2,
        actual_hedge_qty=0,
        pending_hedge_qty=0,
    )
    assert strategy.state.active_hedge_qty == -2

    observed_at = datetime(2026, 11, 25, 10, 1)
    fills = (
        ExecutionFill("SYNTH-FILL-001", 1, Decimal("1000"), observed_at, Decimal("0.1")),
        ExecutionFill("SYNTH-FILL-002", 1, Decimal("1001"), observed_at, Decimal("0.1")),
    )
    report = ExecutionReport(
        client_order_id="SYNTH-S4-ORDER-001",
        broker_order_id="SYNTH-BROKER-001",
        execution_id=None,
        status="PARTIALLY_FILLED",
        filled_quantity=2,
        remaining_quantity=1,
        execution_price=Decimal("1000.5"),
        execution_timestamp=observed_at,
        fee=Decimal("0.2"),
        group_id="SYNTH-S4-GROUP-001",
        leg_id="SYNTH-S4-HEDGE-LEG",
        execution_fills=fills,
    )
    result = MultiLegExecutionResult(
        group_id="SYNTH-S4-GROUP-001",
        strategy_id=strategy.strategy_id,
        planned_legs=1,
        approved_legs=1,
        routed_legs=1,
        # Current implementation accumulates contract quantity in this field.
        filled_legs=2,
        reports=(report,),
        group_complete=False,
        pending_legs=1,
        position_flat=False,
    )

    # The bridge expands one report into the individual fill rows for ledger work.
    expanded = VirtualMultiLegExecutionBridge._execution_fill_reports(report)
    assert [item.execution_id for item in expanded] == [
        "SYNTH-FILL-001",
        "SYNTH-FILL-002",
    ]
    assert [item.filled_quantity for item in expanded] == [1, 1]

    # The strategy callback receives one group result containing one order report.
    assert len(result.reports) == 1
    assert result.reports[0].filled_quantity == 2
    assert len(result.reports[0].execution_fills) == 2
    assert result.filled_legs == 2
    assert result.pending_legs == 1
    assert not hasattr(result.reports[0], "side")
    assert not hasattr(result.reports[0], "instrument_id")
    assert not hasattr(result, "plan")

    # GAMMA_REBALANCE is currently ignored by Track4; this is characterization only.
    strategy.on_execution_result("GAMMA_REBALANCE", result)
    assert strategy.state.active_hedge_qty == -2

def test_s4_hedge_target_is_distinct_from_owned_lot_and_virtual_position_quantity() -> None:
    """Trace synthetic hedge fills through the existing lot and position materializer."""
    from datetime import timezone

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore

    source = "SYNTHETIC:DERIVED_SCENARIO"
    run_id = "S4-SYNTHETIC-POSITION-LINEAGE-1825"
    group_id = "S4-SYNTHETIC-HEDGE-GROUP-1825"
    instrument = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S4-MINI-HEDGE-1825",
        symbol="SYNTHETIC-S4-MINI-1825",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal("50000"),
        identity_source=source,
    )
    strategy = Track4GammaScalping(
        enabled=True,
        capital_gate_min=Decimal("1"),
        risk_limits_available=True,
    )
    signals = strategy.evaluate_delta_hedge(
        _market_input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=2,
        actual_hedge_qty=0,
        pending_hedge_qty=0,
    )
    assert len(signals) == 1
    proposal = signals[0].execution_proposal
    assert proposal is not None and proposal.proposed_quantity == 2
    assert strategy.state.active_hedge_qty == -2  # target, before any fill

    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    def apply_fill(*, execution_id: str, side: str, quantity: int, minute: int) -> None:
        timestamp = datetime(2026, 11, 25, 10, minute, tzinfo=timezone.utc)
        leg = ExecutionLeg(
            leg_id="S4-MINI-HEDGE-LEG",
            side=side,
            quantity=quantity,
        )
        plan = MultiLegExecutionPlan(
            group_id=group_id,
            strategy_id=strategy.strategy_id,
            purpose="GAMMA_REBALANCE",
            legs=(leg,),
        )
        client_order_id = f"SYNTHETIC-ORDER-{execution_id}"
        command = BrokerOrderCommand(
            client_order_id=client_order_id,
            instrument_id=instrument.instrument_id,
            side=side,
            quantity=quantity,
            order_type="LIMIT",
            instrument_identity=instrument,
            asset_type="FUTURES",
            strategy_id=strategy.strategy_id,
            group_id=group_id,
            leg_id=leg.leg_id,
        )
        report = ExecutionReport(
            client_order_id=client_order_id,
            broker_order_id=f"SYNTHETIC-BROKER-{execution_id}",
            execution_id=execution_id,
            status="FILLED",
            filled_quantity=quantity,
            remaining_quantity=0,
            execution_price=Decimal("350"),
            execution_timestamp=timestamp,
            fee=Decimal("0.1"),
            group_id=group_id,
            leg_id=leg.leg_id,
        )
        bridge._apply_reconciled_execution(
            plan=plan,
            leg=leg,
            identity=instrument,
            broker_command=command,
            report=report,
        )
        return plan, leg, command, report

    def signed_from_lots() -> int:
        lots = [
            lot for lot in bridge.position_lot_store.open_lots()
            if lot.run_id == run_id
            and lot.strategy_id == strategy.strategy_id
            and lot.group_id == group_id
            and lot.instrument_id == instrument.instrument_id
        ]
        return sum(lot.remaining_quantity if lot.side == "BUY" else -lot.remaining_quantity for lot in lots)

    def signed_from_aggregate() -> int:
        position = bridge.leg_positions[instrument.instrument_id]
        return position.qty if position.side == "BUY" else -position.qty

    # One of two proposed contracts fills: target and actual projection diverge.
    apply_fill(execution_id="SYNTH-S4-SELL-001", side="SELL", quantity=1, minute=1)
    assert strategy.state.active_hedge_qty == -2
    assert signed_from_lots() == -1
    assert signed_from_aggregate() == -1
    assert bridge.leg_positions[instrument.instrument_id].side == "SELL"
    assert bridge.leg_positions[instrument.instrument_id].qty == 1

    # Second independent fill brings both existing projections to -2.
    first = apply_fill(execution_id="SYNTH-S4-SELL-002", side="SELL", quantity=1, minute=2)
    assert signed_from_lots() == -2
    assert signed_from_aggregate() == -2

    # Exact replay does not double-count either projection.
    plan, leg, command, report = first
    bridge._apply_reconciled_execution(
        plan=plan, leg=leg, identity=instrument, broker_command=command, report=report,
    )
    assert signed_from_lots() == -2
    assert signed_from_aggregate() == -2

    # One synthetic BUY close reduces the same owned run/strategy/group by one.
    apply_fill(execution_id="SYNTH-S4-BUY-CLOSE-001", side="BUY", quantity=1, minute=3)
    assert signed_from_lots() == -1
    assert signed_from_aggregate() == -1
    assert strategy.state.active_hedge_qty == -2  # target state is not auto-reconciled

def test_s4_vssf_account_matches_position_lot_and_virtual_aggregate_across_partial_fill_close_and_replay(monkeypatch) -> None:
    """Compare all three synthetic Virtual projections without defining Production ownership policy."""
    from hashlib import sha256
    from application.bootstrap import create_virtual_runtime_bootstrap
    from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
    from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
    from core.option.option_master import InMemoryOptionContractMaster
    from core.strategy.strategy_execution_proposal import StrategyExecutionProposal
    from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources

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
        strategy_keys=(("track4_gamma_scalping", "1.0"),),
        run_id="S4-VSSF-THREE-PROJECTION-1826",
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-11-25T10:00:00+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=2, asset_type="FUTURES", requested_price=None,
        side="SELL", track_id="track4_gamma_scalping", tag_id="GAMMA_REBALANCE",
        option_type=None, strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="SELL"), qty=2,
        tag_id="GAMMA_REBALANCE", track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    identity = plan.legs[0].instrument_identity
    assert identity.identity_source.startswith("SYNTHETIC:")
    assert identity.contract_multiplier == Decimal("50000")

    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    bridge.bundle.market._futures_price = Decimal("1000")
    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)

    def freshness(_plan, _leg, resolved_identity, command):
        observed_at = datetime.fromisoformat(tick.timestamp)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="S4_SYNTHETIC_DERIVED_SCENARIO",
            policy_version="S4-VSSF-THREE-PROJECTION-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{resolved_identity.instrument_id}|S4-1826".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness
    original_execute = vssf._execute
    first_entry_fill = {"done": False}

    def partial_entry(command, price, now, *, quantity=None):
        if not first_entry_fill["done"]:
            first_entry_fill["done"] = True
            return original_execute(command, price, now, quantity=1)
        return original_execute(command, price, now, quantity=quantity)

    monkeypatch.setattr(vssf, "_execute", partial_entry)
    partial_entry_result = bridge.execute(plan)
    assert partial_entry_result.reports[0].status == "PARTIALLY_FILLED"
    assert partial_entry_result.reports[0].filled_quantity == 1
    client_order_id = partial_entry_result.reports[0].client_order_id
    pending_plan, pending_leg, broker_command = bridge.pending_legs[client_order_id]

    def signed_projections() -> tuple[int, int, int]:
        account_position = vssf.account.positions[identity.instrument_id]
        account_signed = int(account_position["qty"]) * (
            1 if str(account_position["side"]).upper() == "BUY" else -1
        )
        lots = [
            lot for lot in bridge.position_lot_store.open_lots()
            if lot.run_id == bridge.run_id
            and lot.strategy_id == plan.strategy_id
            and lot.group_id == plan.group_id
            and lot.instrument_id == identity.instrument_id
        ]
        lot_signed = sum(
            lot.remaining_quantity if lot.side == "BUY" else -lot.remaining_quantity
            for lot in lots
        )
        aggregate = bridge.leg_positions[identity.instrument_id]
        aggregate_signed = aggregate.qty if aggregate.side == "BUY" else -aggregate.qty
        return account_signed, lot_signed, aggregate_signed

    assert signed_projections() == (-1, -1, -1)

    # Exact bridge replay must not reapply PositionLot/aggregate; VSSF account is unchanged.
    bridge._apply_reconciled_execution(
        plan=pending_plan, leg=pending_leg, identity=identity,
        broker_command=broker_command, report=partial_entry_result.reports[0],
    )
    assert signed_projections() == (-1, -1, -1)

    # Complete the second contract in the same synthetic VSSF order and reconcile both fills.
    canonical_command = bridge.command_context.build_command(broker_command)
    original_execute(canonical_command, Decimal("1000"), vssf._now(), quantity=1)
    latest_entry = bridge.ack.broker.query(client_order_id)
    assert latest_entry is not None and latest_entry.status == "FILLED"
    assert sorted(fill.filled_quantity for fill in latest_entry.execution_fills) == [1, 1]
    bridge.execute(
        plan, group_plan=pending_plan,
        reconciled_reports={client_order_id: latest_entry},
        reconciled_commands={client_order_id: broker_command},
    )
    assert signed_projections() == (-2, -2, -2)

    # Replay the cumulative two-fill report: the already-applied fill IDs remain idempotent.
    bridge._apply_reconciled_execution(
        plan=pending_plan, leg=pending_leg, identity=identity,
        broker_command=broker_command, report=latest_entry,
    )
    assert signed_projections() == (-2, -2, -2)

    # A one-contract BUY partial close leaves one SELL contract in every projection.
    close_plan = bridge.build_close_plan_from_open_lots(
        strategy_id=plan.strategy_id, purpose="S4_SYNTHETIC_PARTIAL_CLOSE_1826",
        asset_type="FUTURES",
    )
    assert close_plan.legs[0].side == "BUY" and close_plan.legs[0].quantity == 2
    partial_close_state = {"done": False}

    def partial_close(command, price, now, *, quantity=None):
        if not partial_close_state["done"]:
            partial_close_state["done"] = True
            return original_execute(command, price, now, quantity=1)
        return original_execute(command, price, now, quantity=quantity)

    monkeypatch.setattr(vssf, "_execute", partial_close)
    partial_close_result = bridge.execute(close_plan)
    assert partial_close_result.reports[0].status == "PARTIALLY_FILLED"
    assert partial_close_result.reports[0].filled_quantity == 1
    close_client_order_id = partial_close_result.reports[0].client_order_id
    close_pending_plan, close_pending_leg, close_command = bridge.pending_legs[close_client_order_id]
    assert signed_projections() == (-1, -1, -1)

    bridge._apply_reconciled_execution(
        plan=close_pending_plan, leg=close_pending_leg, identity=identity,
        broker_command=close_command, report=partial_close_result.reports[0],
    )
    assert signed_projections() == (-1, -1, -1)

    # The first close order still owns one pending contract. Confirm its terminal
    # cancellation before rebuilding a close plan for the unreserved open remainder.
    cancelled_close = bridge.cancel_pending_order(
        close_client_order_id, reason="SYNTHETIC_REMAINDER_REPLAN_1826",
    )
    assert any(report.status == "CANCELLED" for report in cancelled_close.reports)
    assert close_client_order_id not in bridge.pending_legs

    # Close the remaining contract; the three projections converge to flat.
    final_close_plan = bridge.build_close_plan_from_open_lots(
        strategy_id=plan.strategy_id, purpose="S4_SYNTHETIC_FINAL_CLOSE_1826",
        asset_type="FUTURES",
    )
    assert final_close_plan.legs[0].side == "BUY"
    assert final_close_plan.legs[0].quantity == 1
    final_close = bridge.execute(final_close_plan)
    assert final_close.group_complete is True
    assert bridge.position_lot_store.open_lots() == ()
    assert final_close.position_flat is True
    assert bridge.pending_legs == {}
    account_position = vssf.account.positions.get(identity.instrument_id)
    assert account_position is None or int(account_position.get("qty", 0)) == 0
    aggregate = bridge.leg_positions[identity.instrument_id]
    assert aggregate.qty == 0

def test_s4_vssf_restart_snapshot_restores_only_balance_and_positions_not_execution_state() -> None:
    """Characterize the current in-memory VSSF snapshot boundary; do not approve restart policy."""
    from datetime import timezone
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide

    stamp = datetime(2026, 11, 25, 1, 0, tzinfo=timezone.utc)
    instrument_id = "SYNTHETIC:MINI-RESTART-1827"

    def command(client_order_id: str, side: object) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id,
            track_id="track4_gamma_scalping",
            asset_type=CanonicalAssetType.FUTURES,
            side=side,
            symbol=instrument_id,
            instrument_id=instrument_id,
            contract_multiplier=Decimal("50000"),
            strategy_id="track4_gamma_scalping",
            group_id="SYNTHETIC:GROUP:1827",
            leg_id="mini",
            identity_source="SYNTHETIC:DERIVED_SCENARIO",
            option_type=None,
            strike=0,
            expiry="20261210",
        )

    first_runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id="SYNTHETIC:RUN:1827",
        validation_candidate_id="SYNTHETIC:CANDIDATE:S4",
    )
    first_fill = first_runtime.execution_engine.execute_order(
        command("SYNTHETIC:ENTRY:1827", CanonicalOrderSide.BUY),
        Decimal("1000"), 2, timestamp=stamp,
    )
    first_runtime.account.apply_execution(first_fill)
    close_fill = first_runtime.execution_engine.execute_order(
        command("SYNTHETIC:PARTIAL-CLOSE:1827", CanonicalOrderSide.SELL),
        Decimal("1002"), 1, timestamp=stamp,
    )
    first_runtime.account.apply_execution(close_fill)
    first_runtime.account.update_tick_price(Decimal("1003"), instrument_id)

    pending_command = command("SYNTHETIC:PENDING:1827", CanonicalOrderSide.BUY)
    first_runtime.order_book.add_pending_order(pending_command)
    first_runtime._submitted_at[pending_command.client_order_id] = stamp
    snapshot = first_runtime.recovery_engine.create_snapshot(
        "SYNTHETIC:CHECKPOINT:1827", metrics=first_runtime.metrics,
    )

    restarted_runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id="SYNTHETIC:RUN:1827",
        validation_candidate_id="SYNTHETIC:CANDIDATE:S4",
    )
    restored_metrics: dict[str, int] = {}
    assert restarted_runtime.recovery_engine.restore_from_snapshot(
        snapshot, target_metrics=restored_metrics,
    ) is True

    # The existing snapshot restores only balance and position dictionaries.
    assert restarted_runtime.account.balance == first_runtime.account.balance
    assert restarted_runtime.account.positions == first_runtime.account.positions
    assert restarted_runtime.account.realized_pnl == Decimal("0")
    assert restarted_runtime.account.realized_pnl != first_runtime.account.realized_pnl
    assert restarted_runtime.account.unrealized_pnl == Decimal("0")
    assert restarted_runtime.account.unrealized_pnl != first_runtime.account.unrealized_pnl
    assert restarted_runtime.account.used_margin == Decimal("0")
    assert restarted_runtime.account.used_margin != first_runtime.account.used_margin
    assert restarted_runtime.account.ledger_engine.transactions == []
    assert len(first_runtime.account.ledger_engine.transactions) == 2

    # Runtime-local execution IDs and pending-order state are not restored.
    assert len(first_runtime.execution_engine.reports) == 2
    assert restarted_runtime.execution_engine.reports == []
    assert restarted_runtime.execution_engine._seq == 0
    assert restarted_runtime.order_book.pending_orders() == ()
    assert pending_command.client_order_id not in restarted_runtime._submitted_at
    next_fill = restarted_runtime.execution_engine.execute_order(
        command("SYNTHETIC:AFTER-RESTART:1827", CanonicalOrderSide.BUY),
        Decimal("1000"), 1, timestamp=stamp,
    )
    assert next_fill.exec_id == first_fill.exec_id == "EXEC-000001"


def test_s4_vssf_restart_late_fill_reconciles_account_but_not_prior_lot_fee_history() -> None:
    """Characterize restart projections and late-fill replay using synthetic VSSF events only."""
    from datetime import timezone

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide

    stamp = datetime(2026, 11, 25, 1, 0, tzinfo=timezone.utc)
    source = "SYNTHETIC:DERIVED_SCENARIO"
    run_id = "SYNTHETIC:S4:RUN:1828"
    candidate_id = "SYNTHETIC:S4:CANDIDATE:1828"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:1828"
    leg_id = "mini"
    instrument_id = "SYNTHETIC:MINI:RESTART:1828"
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id,
        symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal("50000"),
        identity_source=source,
    )

    def vssf_command(client_order_id: str, side: str) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id,
            track_id=strategy_id,
            asset_type=CanonicalAssetType.FUTURES,
            side=CanonicalOrderSide(side),
            symbol=instrument_id,
            instrument_id=instrument_id,
            contract_multiplier=Decimal("50000"),
            strategy_id=strategy_id,
            group_id=group_id,
            leg_id=leg_id,
            identity_source=source,
            option_type=None,
            strike=0,
            expiry="20261210",
        )

    def signed_account(runtime: VirtualSecuritiesFirmRuntime) -> int:
        position = runtime.account.positions.get(instrument_id)
        if not position:
            return 0
        quantity = int(position["qty"])
        return quantity if str(position["side"]).upper() == "BUY" else -quantity

    def make_bridge() -> VirtualMultiLegExecutionBridge:
        bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
        bridge.run_id = run_id
        bridge.position_lot_store = VirtualPositionLotStore()
        bridge.fee_ledger = VirtualTrack9FeeLedger()
        bridge.leg_positions = {}
        bridge.execution_legs = {}
        bridge.provenance = {}
        bridge._applied_execution_fingerprints = {}
        return bridge

    def apply_bridge_event(
        bridge: VirtualMultiLegExecutionBridge, fill, side: str,
    ) -> tuple[MultiLegExecutionPlan, ExecutionLeg, BrokerOrderCommand, ExecutionReport]:
        client_order_id = fill.client_order_id
        quantity = int(fill.executed_qty)
        leg = ExecutionLeg(
            leg_id=leg_id, side=side, quantity=quantity,
            instrument_identity=identity,
        )
        plan = MultiLegExecutionPlan(
            group_id=group_id, strategy_id=strategy_id,
            purpose="S4_SYNTHETIC_GAMMA_REBALANCE_1828", legs=(leg,),
        )
        broker_command = BrokerOrderCommand(
            client_order_id=client_order_id,
            instrument_id=instrument_id,
            side=side,
            quantity=quantity,
            order_type="MARKET",
            instrument_identity=identity,
            asset_type="FUTURES",
            strategy_id=strategy_id,
            track_id=strategy_id,
            group_id=group_id,
            leg_id=leg_id,
        )
        report = ExecutionReport(
            client_order_id=client_order_id,
            broker_order_id=f"SYNTHETIC-BROKER:{fill.exec_id}",
            execution_id=fill.exec_id,
            status="FILLED",
            filled_quantity=quantity,
            remaining_quantity=0,
            execution_price=Decimal(str(fill.executed_price)),
            execution_timestamp=datetime.fromisoformat(fill.timestamp),
            fee=Decimal(str(fill.fee)),
            group_id=group_id,
            leg_id=leg_id,
        )
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity,
            broker_command=broker_command, report=report,
        )
        return plan, leg, broker_command, report

    first_runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    entry = first_runtime.execution_engine.execute_order(
        vssf_command("SYNTHETIC:S4:ENTRY:1828", "BUY"),
        Decimal("1000"), 2, timestamp=stamp,
    )
    first_runtime.account.apply_execution(entry)
    partial_close = first_runtime.execution_engine.execute_order(
        vssf_command("SYNTHETIC:S4:PARTIAL-CLOSE:1828", "SELL"),
        Decimal("1002"), 1, timestamp=stamp,
    )
    first_runtime.account.apply_execution(partial_close)

    pre_restart_bridge = make_bridge()
    apply_bridge_event(pre_restart_bridge, entry, "BUY")
    apply_bridge_event(pre_restart_bridge, partial_close, "SELL")
    assert signed_account(first_runtime) == 1
    assert len(first_runtime.account.ledger_engine.transactions) == 2
    assert len(pre_restart_bridge.position_lot_store.open_lots()) == 1
    assert pre_restart_bridge.position_lot_store.open_lots()[0].remaining_quantity == 1
    assert len(pre_restart_bridge.fee_ledger.snapshot(run_id=run_id)) == 2
    assert pre_restart_bridge.leg_positions[instrument_id].side == "BUY"
    assert pre_restart_bridge.leg_positions[instrument_id].qty == 1

    snapshot = first_runtime.recovery_engine.create_snapshot(
        "SYNTHETIC:S4:CHECKPOINT:1828", metrics=first_runtime.metrics,
    )

    # A late fill is generated after the checkpoint by the original synthetic runtime.
    late_close = first_runtime.execution_engine.execute_order(
        vssf_command("SYNTHETIC:S4:LATE-CLOSE:1828", "SELL"),
        Decimal("1003"), 1, timestamp=stamp,
    )
    first_runtime.account.apply_execution(late_close)
    assert late_close.exec_id == "EXEC-000003"
    assert signed_account(first_runtime) == 0

    restarted_runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    assert restarted_runtime.recovery_engine.restore_from_snapshot(snapshot) is True
    assert signed_account(restarted_runtime) == 1
    assert restarted_runtime.account.ledger_engine.transactions == []
    assert restarted_runtime.execution_engine.reports == []
    assert restarted_runtime.execution_engine._seq == 0

    # Deliver the late event to the restored account and a fresh bridge projection.
    restarted_runtime.account.apply_execution(late_close)
    post_restart_bridge = make_bridge()
    late_event = apply_bridge_event(post_restart_bridge, late_close, "SELL")
    assert signed_account(restarted_runtime) == 0
    assert len(restarted_runtime.account.ledger_engine.transactions) == 1
    assert restarted_runtime.execution_engine.reports == []

    # The account restores its pre-checkpoint net position, but the new bridge has
    # no pre-checkpoint PositionLot/Fee history: only the late SELL event is present.
    assert len(post_restart_bridge.position_lot_store.open_lots()) == 1
    late_lot = post_restart_bridge.position_lot_store.open_lots()[0]
    assert late_lot.execution_id == late_close.exec_id
    assert late_lot.side == "SELL" and late_lot.remaining_quantity == 1
    assert len(post_restart_bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert post_restart_bridge.leg_positions[instrument_id].side == "SELL"
    assert post_restart_bridge.leg_positions[instrument_id].qty == 1
    assert (signed_account(restarted_runtime), -1, -1) == (0, -1, -1)

    # Exact redelivery is deduplicated only inside this fresh bridge's in-memory state.
    plan, leg, broker_command, report = late_event
    post_restart_bridge._apply_reconciled_execution(
        plan=plan, leg=leg, identity=identity,
        broker_command=broker_command, report=report,
    )
    assert len(post_restart_bridge.position_lot_store.open_lots()) == 1
    assert len(post_restart_bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert post_restart_bridge.leg_positions[instrument_id].qty == 1


def test_s4_vssf_restored_account_deduplicates_exact_late_fill_redelivery() -> None:
    """Characterize duplicate late-fill delivery to a restored synthetic VSSF account."""
    from datetime import timezone

    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide

    stamp = datetime(2026, 11, 25, 2, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:1829"
    candidate_id = "SYNTHETIC:S4:CANDIDATE:1829"
    instrument_id = "SYNTHETIC:MINI:DUPLICATE:1829"

    def command(client_order_id: str, side: CanonicalOrderSide) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id,
            track_id="track4_gamma_scalping",
            asset_type=CanonicalAssetType.FUTURES,
            side=side,
            symbol=instrument_id,
            instrument_id=instrument_id,
            contract_multiplier=Decimal("50000"),
            strategy_id="track4_gamma_scalping",
            group_id="SYNTHETIC:S4:GROUP:1829",
            leg_id="mini",
            identity_source="SYNTHETIC:DERIVED_SCENARIO",
            option_type=None,
            strike=0,
            expiry="20261210",
        )

    def signed_position(runtime: VirtualSecuritiesFirmRuntime) -> int:
        position = runtime.account.positions.get(instrument_id)
        if not position:
            return 0
        qty = int(position["qty"])
        return qty if str(position["side"]).upper() == "BUY" else -qty

    original = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    entry = original.execution_engine.execute_order(
        command("SYNTHETIC:S4:ENTRY:1829", CanonicalOrderSide.BUY),
        Decimal("1000"), 1, timestamp=stamp,
    )
    original.account.apply_execution(entry)
    snapshot = original.recovery_engine.create_snapshot(
        "SYNTHETIC:S4:CHECKPOINT:1829", metrics=original.metrics,
    )
    late_fill = original.execution_engine.execute_order(
        command("SYNTHETIC:S4:LATE-EXIT:1829", CanonicalOrderSide.SELL),
        Decimal("1001"), 1, timestamp=stamp,
    )

    restored = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    assert restored.recovery_engine.restore_from_snapshot(snapshot) is True
    assert signed_position(restored) == 1
    assert restored.account.ledger_engine.transactions == []

    # First delivery closes the restored BUY position.
    restored.account.apply_execution(late_fill)
    assert signed_position(restored) == 0
    assert [row["exec_id"] for row in restored.account.ledger_engine.transactions] == [late_fill.exec_id]

    # Exact redelivery is ignored after the first application.
    first_balance = restored.account.balance
    first_realized = restored.account.realized_pnl
    restored.account.apply_execution(late_fill)
    assert signed_position(restored) == 0
    assert instrument_id not in restored.account.positions
    assert len(restored.account.ledger_engine.transactions) == 1
    assert restored.account.balance == first_balance
    assert restored.account.realized_pnl == first_realized == Decimal("50000.0")
    assert restored.execution_engine.reports == []

def test_s4_vssf_same_execution_id_changed_payload_fails_closed_in_account_and_bridge() -> None:
    """Characterize changed-payload reuse of one synthetic execution ID after restart."""
    from dataclasses import replace
    from datetime import datetime, timezone

    import pytest

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide

    stamp = datetime(2026, 11, 25, 3, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:1830"
    candidate_id = "SYNTHETIC:S4:CANDIDATE:1830"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:1830"
    leg_id = "mini"
    instrument_id = "SYNTHETIC:MINI:EXECUTION-ID-REUSE:1830"
    source = "SYNTHETIC:DERIVED_SCENARIO"
    multiplier = Decimal("50000")
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id, symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=multiplier, identity_source=source,
    )

    def account_command(client_order_id: str, side: CanonicalOrderSide) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id, track_id=strategy_id,
            asset_type=CanonicalAssetType.FUTURES, side=side,
            symbol=instrument_id, instrument_id=instrument_id,
            contract_multiplier=multiplier, strategy_id=strategy_id,
            group_id=group_id, leg_id=leg_id, identity_source=source,
            option_type=None, strike=0, expiry="20261210",
        )

    def signed_position(runtime: VirtualSecuritiesFirmRuntime) -> int:
        position = runtime.account.positions.get(instrument_id)
        if not position:
            return 0
        quantity = int(position["qty"])
        return quantity if str(position["side"]).upper() == "BUY" else -quantity

    original = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    entry = original.execution_engine.execute_order(
        account_command("SYNTHETIC:S4:ENTRY:1830", CanonicalOrderSide.BUY),
        Decimal("1000"), 3, timestamp=stamp,
    )
    original.account.apply_execution(replace(entry, fee=0.05))
    snapshot = original.recovery_engine.create_snapshot(
        "SYNTHETIC:S4:CHECKPOINT:1830", metrics=original.metrics,
    )
    late_fill = original.execution_engine.execute_order(
        account_command("SYNTHETIC:S4:LATE-SELL:1830", CanonicalOrderSide.SELL),
        Decimal("1001"), 1, timestamp=stamp,
    )
    late_fill = replace(late_fill, fee=0.10)

    restored = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    assert restored.recovery_engine.restore_from_snapshot(snapshot) is True
    assert signed_position(restored) == 3

    # The first report partially reduces the restored long position.
    restored.account.apply_execution(late_fill)
    assert signed_position(restored) == 2
    first_balance = restored.account.balance
    first_realized = restored.account.realized_pnl
    assert [row["exec_id"] for row in restored.account.ledger_engine.transactions] == [late_fill.exec_id]

    # Same execution ID, but changed client order, quantity, price and fee.
    changed_payload = replace(
        late_fill,
        client_order_id="SYNTHETIC:S4:ALTERED-ORDER:1830",
        executed_qty=2,
        executed_price=1002.0,
        fee=0.25,
    )
    with pytest.raises(ValueError, match="VSSF_ACCOUNT_EXECUTION_ID_PAYLOAD_CONFLICT"):
        restored.account.apply_execution(changed_payload)
    assert signed_position(restored) == 2
    assert [row["exec_id"] for row in restored.account.ledger_engine.transactions] == [late_fill.exec_id]
    assert restored.account.balance == first_balance
    assert restored.account.realized_pnl == first_realized
    assert restored.account.used_margin > 0

    # The Bridge has a different in-memory fingerprint boundary: same ID with
    # changed payload raises before a second lot/fee/aggregate publication.
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    def bridge_apply(client_order_id: str, quantity: int, price: str, fee: str) -> None:
        leg = ExecutionLeg(
            leg_id=leg_id, side="SELL", quantity=quantity,
            instrument_identity=identity,
        )
        plan = MultiLegExecutionPlan(
            group_id=group_id, strategy_id=strategy_id,
            purpose="S4_SYNTHETIC_EXECUTION_ID_REUSE_1830", legs=(leg,),
        )
        command = BrokerOrderCommand(
            client_order_id=client_order_id, instrument_id=instrument_id,
            side="SELL", quantity=quantity, order_type="MARKET",
            instrument_identity=identity, asset_type="FUTURES",
            strategy_id=strategy_id, track_id=strategy_id,
            group_id=group_id, leg_id=leg_id,
        )
        report = ExecutionReport(
            client_order_id=client_order_id,
            broker_order_id="SYNTHETIC-BROKER:1830",
            execution_id=late_fill.exec_id, status="FILLED",
            filled_quantity=quantity, remaining_quantity=0,
            execution_price=Decimal(price), execution_timestamp=stamp,
            fee=Decimal(fee), group_id=group_id, leg_id=leg_id,
        )
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity,
            broker_command=command, report=report,
        )

    bridge_apply("SYNTHETIC:S4:LATE-SELL:1830", 1, "1001", "0.10")
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert bridge.leg_positions[instrument_id].qty == 1
    with pytest.raises(RuntimeError, match="MULTI_LEG_EXECUTION_ID_CONFLICT_RECONCILIATION_REQUIRED"):
        bridge_apply("SYNTHETIC:S4:ALTERED-ORDER:1830", 2, "1002", "0.25")
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert bridge.fee_ledger.total(run_id=run_id) == Decimal("0.10")
    assert bridge.leg_positions[instrument_id].qty == 1

def test_s4_vssf_account_bridge_fee_pnl_margin_and_restart_projection_divergence() -> None:
    """Compare synthetic account and Bridge projections before and after VSSF snapshot restore."""
    from dataclasses import replace
    from datetime import datetime, timezone

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide

    stamp = datetime(2026, 11, 25, 5, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:1831"
    candidate_id = "SYNTHETIC:S4:CANDIDATE:1831"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:1831"
    leg_id = "mini"
    instrument_id = "SYNTHETIC:MINI:ACCOUNT-BRIDGE-1831"
    source = "SYNTHETIC:DERIVED_SCENARIO"
    multiplier = Decimal("50000")
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id, symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=multiplier, identity_source=source,
    )

    def command(client_order_id: str, side: CanonicalOrderSide) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id, track_id=strategy_id,
            asset_type=CanonicalAssetType.FUTURES, side=side,
            symbol=instrument_id, instrument_id=instrument_id,
            contract_multiplier=multiplier, strategy_id=strategy_id,
            group_id=group_id, leg_id=leg_id, identity_source=source,
            option_type=None, strike=0, expiry="20261210",
        )

    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    def apply_bridge(fill, side: str) -> None:
        leg = ExecutionLeg(leg_id=leg_id, side=side, quantity=fill.executed_qty,
                           instrument_identity=identity)
        plan = MultiLegExecutionPlan(
            group_id=group_id, strategy_id=strategy_id,
            purpose="S4_SYNTHETIC_ACCOUNT_BRIDGE_RECON_1831", legs=(leg,),
        )
        broker_command = BrokerOrderCommand(
            client_order_id=fill.client_order_id, instrument_id=instrument_id,
            side=side, quantity=fill.executed_qty, order_type="MARKET",
            instrument_identity=identity, asset_type="FUTURES",
            strategy_id=strategy_id, track_id=strategy_id,
            group_id=group_id, leg_id=leg_id,
        )
        report = ExecutionReport(
            client_order_id=fill.client_order_id,
            broker_order_id=f"SYNTHETIC-BROKER:{fill.exec_id}",
            execution_id=fill.exec_id, status="FILLED",
            filled_quantity=fill.executed_qty, remaining_quantity=0,
            execution_price=Decimal(str(fill.executed_price)),
            execution_timestamp=datetime.fromisoformat(fill.timestamp),
            fee=Decimal(str(fill.fee)), group_id=group_id, leg_id=leg_id,
        )
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity,
            broker_command=broker_command, report=report,
        )

    runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    entry = runtime.execution_engine.execute_order(
        command("SYNTHETIC:S4:ENTRY:1831", CanonicalOrderSide.BUY),
        Decimal("1000"), 2, timestamp=stamp,
    )
    entry = replace(entry, fee=Decimal("0.10"))
    runtime.account.apply_execution(entry)
    apply_bridge(entry, "BUY")

    partial_close = runtime.execution_engine.execute_order(
        command("SYNTHETIC:S4:PARTIAL-CLOSE:1831", CanonicalOrderSide.SELL),
        Decimal("1002"), 1, timestamp=stamp,
    )
    partial_close = replace(partial_close, fee=Decimal("0.20"))
    runtime.account.apply_execution(partial_close)
    apply_bridge(partial_close, "SELL")
    runtime.account.update_tick_price(Decimal("1003"), instrument_id)

    account = runtime.account
    assert account.balance == Decimal("999999999.70")
    assert account.realized_pnl == Decimal("100000.0")
    assert account.unrealized_pnl == Decimal("150000.0")
    assert account.used_margin == Decimal("50000000.0")
    assert account.free_margin == Decimal("950249999.70")
    assert account.positions[instrument_id]["qty"] == 1
    assert account.positions[instrument_id]["side"] == "BUY"
    assert [row["exec_id"] for row in account.ledger_engine.transactions] == [
        entry.exec_id, partial_close.exec_id,
    ]

    lots = bridge.position_lot_store.open_lots()
    assert len(lots) == 1
    assert lots[0].side == "BUY" and lots[0].remaining_quantity == 1
    assert bridge.fee_ledger.total(run_id=run_id) == Decimal("0.30")
    assert len(bridge.fee_ledger.snapshot(run_id=run_id)) == 2
    assert bridge.leg_positions[instrument_id].side == "BUY"
    assert bridge.leg_positions[instrument_id].qty == 1

    snapshot = runtime.recovery_engine.create_snapshot(
        "SYNTHETIC:S4:CHECKPOINT:1831", metrics=runtime.metrics,
    )
    restored = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    assert restored.recovery_engine.restore_from_snapshot(snapshot) is True
    assert restored.account.balance == account.balance
    assert restored.account.positions == account.positions
    assert restored.account.realized_pnl == Decimal("0")
    assert restored.account.unrealized_pnl == Decimal("0")
    assert restored.account.used_margin == Decimal("0")
    assert restored.account.free_margin == Decimal("1000000000")
    assert restored.account.ledger_engine.transactions == []
    assert restored.execution_engine.reports == []
    assert restored.execution_engine._seq == 0
    # The Bridge's pre-checkpoint lot and fee records are a separate in-memory
    # projection and are not part of the VSSF account snapshot.
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert bridge.fee_ledger.total(run_id=run_id) == Decimal("0.30")

def test_s4_vssf_and_bridge_have_no_shared_restart_checkpoint_contract() -> None:
    """Characterize separate account/fee snapshots and missing Bridge/lot restore APIs."""
    from datetime import datetime, timezone

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.position_provenance import PositionLotProvenance, PositionRole
    from contracts.track9_fee_ledger import Track9FeeRecord
    from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4State
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore

    stamp = datetime(2026, 11, 25, 6, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:1832"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:1832"
    instrument_id = "SYNTHETIC:MINI:COMBINED-CHECKPOINT:1832"
    source = "SYNTHETIC:DERIVED_SCENARIO"
    multiplier = Decimal("50000")
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id,
        symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=multiplier,
        identity_source=source,
    )

    lot_store = VirtualPositionLotStore()
    lot_store.apply_execution(PositionLotProvenance(
        run_id=run_id,
        instrument_id=instrument_id,
        strategy_id=strategy_id,
        group_id=group_id,
        leg_id="mini",
        client_order_id="SYNTHETIC:S4:ORDER:1832",
        execution_id="SYNTHETIC:S4:EXEC:1832",
        side="BUY",
        opened_quantity=1,
        remaining_quantity=1,
        execution_timestamp=stamp,
        instrument_identity=identity,
        contract_multiplier=multiplier,
        identity_source=source,
        position_role=PositionRole.NONE,
    ))
    fee_ledger = VirtualTrack9FeeLedger()
    fee_ledger.record(Track9FeeRecord(
        run_id=run_id,
        strategy_id=strategy_id,
        group_id=group_id,
        leg_id="mini",
        client_order_id="SYNTHETIC:S4:ORDER:1832",
        execution_id="SYNTHETIC:S4:EXEC:1832",
        instrument_id=instrument_id,
        fee_amount=Decimal("0.10"),
        executed_quantity=1,
        executed_price=Decimal("1000"),
        executed_at=stamp,
        source=source,
    ))

    # Fee Ledger exposes a read snapshot, but neither a restore API nor a
    # shared checkpoint envelope is defined by the current implementation.
    fee_snapshot = fee_ledger.snapshot(run_id=run_id)
    assert len(fee_snapshot) == 1
    assert fee_snapshot[0].fee_amount == Decimal("0.10")
    fresh_fee_ledger = VirtualTrack9FeeLedger()
    assert fresh_fee_ledger.snapshot(run_id=run_id) == ()

    # PositionLotStore retains lots, close history and execution fingerprints
    # only in instance memory; no public snapshot/restore pair is exposed.
    assert len(lot_store.open_lots()) == 1
    assert len(lot_store.history()) == 1
    assert len(lot_store.close_events()) == 0
    assert not callable(getattr(lot_store, "snapshot", None))
    assert not callable(getattr(lot_store, "restore", None))
    fresh_lot_store = VirtualPositionLotStore()
    assert fresh_lot_store.open_lots() == ()
    assert fresh_lot_store.history() == ()

    # Bridge-owned aggregates, reports, pending work and fingerprints also
    # have no bridge-level snapshot/restore API.
    assert not callable(getattr(VirtualMultiLegExecutionBridge, "snapshot", None))
    assert not callable(getattr(VirtualMultiLegExecutionBridge, "restore", None))
    assert not callable(getattr(Track4State, "snapshot", None))
    assert not callable(getattr(Track4State, "restore", None))
    assert not callable(getattr(Track4GammaScalping, "snapshot", None))
    assert not callable(getattr(Track4GammaScalping, "restore", None))
    assert not callable(getattr(VirtualSecuritiesFirmRuntime, "snapshot", None))
    assert not callable(getattr(VirtualSecuritiesFirmRuntime, "restore", None))
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = lot_store
    bridge.fee_ledger = fee_ledger
    bridge.leg_positions = {instrument_id: SimpleNamespace(side="BUY", qty=1)}
    bridge.execution_legs = {"SYNTHETIC:S4:EXEC:1832": {"quantity": 1}}
    bridge.provenance = {"SYNTHETIC:S4:EXEC:1832": {"source": source}}
    bridge._applied_execution_fingerprints = {"SYNTHETIC:S4:EXEC:1832": ("synthetic",)}
    fresh_bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    fresh_bridge.run_id = run_id
    fresh_bridge.position_lot_store = VirtualPositionLotStore()
    fresh_bridge.fee_ledger = VirtualTrack9FeeLedger()
    fresh_bridge.leg_positions = {}
    fresh_bridge.execution_legs = {}
    fresh_bridge.provenance = {}
    fresh_bridge._applied_execution_fingerprints = {}
    assert fresh_bridge.position_lot_store.open_lots() == ()
    assert fresh_bridge.fee_ledger.snapshot(run_id=run_id) == ()
    assert fresh_bridge.leg_positions == {}
    assert fresh_bridge.execution_legs == {}
    assert fresh_bridge.provenance == {}
    assert fresh_bridge._applied_execution_fingerprints == {}

    runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id="SYNTHETIC:S4:CANDIDATE:1832",
    )
    account_snapshot = runtime.recovery_engine.create_snapshot(
        "SYNTHETIC:S4:ACCOUNT-CHECKPOINT:1832",
    )
    assert set(account_snapshot) == {"sequence_id", "balance", "positions", "metrics"}
    assert "bridge" not in account_snapshot
    assert "fee_ledger" not in account_snapshot
    assert "position_lots" not in account_snapshot
    assert "execution_fingerprints" not in account_snapshot

def test_s4_vssf_account_apply_and_bridge_publication_failure_are_separate_boundaries(monkeypatch) -> None:
    """Characterize account apply surviving a later Bridge store failure; no repair policy is implied."""
    from dataclasses import replace
    from datetime import datetime, timezone

    import pytest

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide

    stamp = datetime(2026, 11, 25, 7, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:1834"
    candidate_id = "SYNTHETIC:S4:CANDIDATE:1834"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:1834"
    leg_id = "mini"
    instrument_id = "SYNTHETIC:MINI:CROSS-STORE-1834"
    source = "SYNTHETIC:DERIVED_SCENARIO"
    multiplier = Decimal("50000")
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id,
        symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=multiplier,
        identity_source=source,
    )

    def command(client_order_id: str) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id,
            track_id=strategy_id,
            asset_type=CanonicalAssetType.FUTURES,
            side=CanonicalOrderSide.BUY,
            symbol=instrument_id,
            instrument_id=instrument_id,
            contract_multiplier=multiplier,
            strategy_id=strategy_id,
            group_id=group_id,
            leg_id=leg_id,
            identity_source=source,
            option_type=None,
            strike=0,
            expiry="20261210",
        )

    runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    fill = runtime.execution_engine.execute_order(
        command("SYNTHETIC:S4:ORDER:1834"),
        Decimal("1000"),
        1,
        timestamp=stamp,
    )
    fill = replace(fill, fee=Decimal("0.10"))

    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    leg = ExecutionLeg(
        leg_id=leg_id,
        side="BUY",
        quantity=1,
        instrument_identity=identity,
    )
    plan = MultiLegExecutionPlan(
        group_id=group_id,
        strategy_id=strategy_id,
        purpose="S4_SYNTHETIC_CROSS_STORE_BOUNDARY_1834",
        legs=(leg,),
    )
    broker_command = BrokerOrderCommand(
        client_order_id=fill.client_order_id,
        instrument_id=instrument_id,
        side="BUY",
        quantity=1,
        order_type="MARKET",
        instrument_identity=identity,
        asset_type="FUTURES",
        strategy_id=strategy_id,
        track_id=strategy_id,
        group_id=group_id,
        leg_id=leg_id,
    )
    report = ExecutionReport(
        client_order_id=fill.client_order_id,
        broker_order_id=f"SYNTHETIC-BROKER:{fill.exec_id}",
        execution_id=fill.exec_id,
        status="FILLED",
        filled_quantity=1,
        remaining_quantity=0,
        execution_price=Decimal("1000"),
        execution_timestamp=stamp,
        fee=Decimal("0.10"),
        group_id=group_id,
        leg_id=leg_id,
    )

    # The VSSF account applies the execution before the separate Bridge projection call.
    runtime.account.apply_execution(fill)
    account_balance_after_apply = runtime.account.balance
    account_position_after_apply = dict(runtime.account.positions[instrument_id])
    assert len(runtime.account.ledger_engine.transactions) == 1

    original_record = bridge.fee_ledger.record

    def fail_before_fee_record(_record) -> None:
        raise RuntimeError("SYNTHETIC_BRIDGE_FEE_STORE_FAILURE_1834")

    monkeypatch.setattr(bridge.fee_ledger, "record", fail_before_fee_record)
    with pytest.raises(RuntimeError, match="SYNTHETIC_BRIDGE_FEE_STORE_FAILURE_1834"):
        bridge._apply_reconciled_execution(
            plan=plan,
            leg=leg,
            identity=identity,
            broker_command=broker_command,
            report=report,
        )

    # Account apply is not rolled back when the later Bridge call raises.
    assert runtime.account.balance == account_balance_after_apply
    assert runtime.account.positions[instrument_id] == account_position_after_apply
    assert len(runtime.account.ledger_engine.transactions) == 1
    # Bridge-local projections are rolled back even though the prior VSSF account apply remains.
    assert bridge.position_lot_store.history() == ()
    assert bridge.fee_ledger.snapshot(run_id=run_id) == ()
    assert bridge.leg_positions == {}
    assert bridge._applied_execution_fingerprints == {}

    # A Bridge-only replay repairs the remaining Bridge projections in this in-memory fixture.
    monkeypatch.setattr(bridge.fee_ledger, "record", original_record)
    bridge._apply_reconciled_execution(
        plan=plan,
        leg=leg,
        identity=identity,
        broker_command=broker_command,
        report=report,
    )
    assert len(bridge.position_lot_store.history()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert bridge.fee_ledger.total(run_id=run_id) == Decimal("0.10")
    assert bridge.leg_positions[instrument_id].qty == 1
    assert bridge._applied_execution_fingerprints[fill.exec_id]
    # Bridge replay did not reapply the already-applied account execution.
    assert runtime.account.balance == account_balance_after_apply
    assert runtime.account.positions[instrument_id] == account_position_after_apply
    assert len(runtime.account.ledger_engine.transactions) == 1

    # A whole-flow retry is idempotent at the account and Bridge projection owners.
    runtime.account.apply_execution(fill)
    bridge._apply_reconciled_execution(
        plan=plan,
        leg=leg,
        identity=identity,
        broker_command=broker_command,
        report=report,
    )
    assert runtime.account.balance == account_balance_after_apply
    assert runtime.account.positions[instrument_id] == account_position_after_apply
    assert len(runtime.account.ledger_engine.transactions) == 1
    # Bridge fingerprint dedupe keeps the one original lot/fee/aggregate.
    assert len(bridge.position_lot_store.history()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert bridge.fee_ledger.total(run_id=run_id) == Decimal("0.10")
    assert bridge.leg_positions[instrument_id].qty == 1
    assert len(bridge._applied_execution_fingerprints) == 1
@pytest.mark.parametrize(
    "failure_stage",
    (
        "position_lot_after_write",
        "fee_ledger_after_write",
        "aggregate_candidate_after_apply",
        "leg_positions_after_write",
        "fingerprint_after_write",
        "execution_legs_after_write",
        "provenance_after_write",
    ),
)
def test_s4_filled_account_apply_then_each_bridge_stage_failure_is_bridge_replayable(
    monkeypatch, failure_stage: str,
) -> None:
    """Characterize each in-memory Bridge failure boundary after one synthetic VSSF apply."""
    from dataclasses import replace
    from datetime import datetime
    from decimal import Decimal
    from types import SimpleNamespace

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from environments.virtual.position.virtual_position_fill_adapter import VirtualPositionFillAdapter
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide


    import json
    from pathlib import Path
    manifest_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_bridge_post_filled_stage_failure_v1.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["validation_only"] is True
    assert manifest["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    assert failure_stage in manifest["failure_stages"]
    scenario = manifest["scenario"]
    stamp = datetime.fromisoformat(scenario["execution_timestamp"])
    suffix = failure_stage.upper()
    run_id = f"SYNTHETIC:S4:RUN:1842:{suffix}"
    candidate_id = f"SYNTHETIC:S4:CANDIDATE:1842:{suffix}"
    strategy_id = "track4_gamma_scalping"
    group_id = f"SYNTHETIC:S4:GROUP:1842:{suffix}"
    leg_id = "mini"
    instrument_id = f"SYNTHETIC:MINI:CROSS-STORE:1842:{suffix}"
    source = manifest["provenance"]
    multiplier = Decimal(scenario["contract_multiplier"])
    identity = FuturesInstrumentIdentity(
        instrument_id=instrument_id,
        symbol=instrument_id,
        product_type=FuturesProductType.MINI,
        contract_multiplier=multiplier,
        identity_source=source,
    )

    def command(client_order_id: str) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id,
            track_id=strategy_id,
            asset_type=CanonicalAssetType.FUTURES,
            side=CanonicalOrderSide.BUY,
            symbol=instrument_id,
            instrument_id=instrument_id,
            contract_multiplier=multiplier,
            strategy_id=strategy_id,
            group_id=group_id,
            leg_id=leg_id,
            identity_source=source,
            option_type=None,
            strike=0,
            expiry=scenario["expiry"],
        )

    runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=1_000_000_000,
        validation_run_id=run_id,
        validation_candidate_id=candidate_id,
    )
    fill = runtime.execution_engine.execute_order(
        command(f"SYNTHETIC:S4:ORDER:1842:{suffix}"),
        Decimal("1000"),
        1,
        timestamp=stamp,
    )
    fill = replace(fill, fee=Decimal(scenario["fee"]))

    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    leg = ExecutionLeg(
        leg_id=leg_id,
        side=scenario["side"],
        quantity=int(scenario["quantity"]),
        instrument_identity=identity,
    )
    plan = MultiLegExecutionPlan(
        group_id=group_id,
        strategy_id=strategy_id,
        purpose="S4_SYNTHETIC_BRIDGE_STAGE_FAILURE_1842",
        legs=(leg,),
    )
    broker_command = BrokerOrderCommand(
        client_order_id=fill.client_order_id,
        instrument_id=instrument_id,
        side=scenario["side"],
        quantity=int(scenario["quantity"]),
        order_type="MARKET",
        instrument_identity=identity,
        asset_type="FUTURES",
        strategy_id=strategy_id,
        track_id=strategy_id,
        group_id=group_id,
        leg_id=leg_id,
    )
    report = ExecutionReport(
        client_order_id=fill.client_order_id,
        broker_order_id=f"SYNTHETIC-BROKER:{fill.exec_id}",
        execution_id=fill.exec_id,
        status="FILLED",
        filled_quantity=int(scenario["quantity"]),
        remaining_quantity=0,
        execution_price=Decimal(scenario["execution_price"]),
        execution_timestamp=stamp,
        fee=Decimal(scenario["fee"]),
        group_id=group_id,
        leg_id=leg_id,
    )

    # Model the source-confirmed order: account apply occurs once before Bridge publication.
    runtime.account.apply_execution(fill)
    account_after_apply = runtime.account.balance
    position_after_apply = dict(runtime.account.positions[instrument_id])
    assert len(runtime.account.ledger_engine.transactions) == 1

    failure_marker = f"SYNTHETIC_S4_BRIDGE_STAGE_FAILURE:{failure_stage}"
    if failure_stage == "position_lot_after_write":
        original_apply = bridge.position_lot_store.apply_execution

        def fail_after_lot_write(lot) -> None:
            original_apply(lot)
            raise RuntimeError(failure_marker)

        monkeypatch.setattr(bridge.position_lot_store, "apply_execution", fail_after_lot_write)
    elif failure_stage == "fee_ledger_after_write":
        original_record = bridge.fee_ledger.record

        def fail_after_fee_write(record) -> None:
            original_record(record)
            raise RuntimeError(failure_marker)

        monkeypatch.setattr(bridge.fee_ledger, "record", fail_after_fee_write)
    elif failure_stage == "aggregate_candidate_after_apply":
        original_candidate_apply = VirtualPositionFillAdapter.apply

        def fail_after_candidate_apply(adapter, order, execution) -> None:
            original_candidate_apply(adapter, order, execution)
            raise RuntimeError(failure_marker)

        monkeypatch.setattr(VirtualPositionFillAdapter, "apply", fail_after_candidate_apply)
    else:
        mapping_name, key = {
            "leg_positions_after_write": ("leg_positions", instrument_id),
            "fingerprint_after_write": ("_applied_execution_fingerprints", fill.exec_id),
            "execution_legs_after_write": ("execution_legs", fill.exec_id),
            "provenance_after_write": ("provenance", fill.exec_id),
        }[failure_stage]

        class FailOnceAfterWriteDict(dict):
            failed = False

            def __setitem__(self, item_key, value) -> None:
                super().__setitem__(item_key, value)
                if item_key == key and not self.failed:
                    self.failed = True
                    raise RuntimeError(failure_marker)

        setattr(bridge, mapping_name, FailOnceAfterWriteDict())

    with pytest.raises(RuntimeError, match=failure_marker):
        bridge._apply_reconciled_execution(
            plan=plan,
            leg=leg,
            identity=identity,
            broker_command=broker_command,
            report=report,
        )

    # Failure never rolls back the already-applied VSSF account event.
    assert runtime.account.balance == account_after_apply
    assert runtime.account.positions[instrument_id] == position_after_apply
    assert len(runtime.account.ledger_engine.transactions) == 1
    assert bridge.leg_positions == {}
    assert bridge._applied_execution_fingerprints == {}
    assert bridge.execution_legs == {}
    assert bridge.provenance == {}

    # Every injected Bridge-local failure restores both stores, even after a write mutated.
    assert bridge.position_lot_store.history() == ()
    assert bridge.fee_ledger.snapshot(run_id=run_id) == ()

    # Explicit Bridge-only replay: no second account apply. Existing lot/fee idempotency
    # and guarded projection publication must converge the in-memory Bridge views.
    monkeypatch.undo()
    bridge._apply_reconciled_execution(
        plan=plan,
        leg=leg,
        identity=identity,
        broker_command=broker_command,
        report=report,
    )

    assert len(bridge.position_lot_store.history()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=run_id)) == 1
    assert bridge.fee_ledger.total(run_id=run_id) == Decimal(scenario["fee"])
    assert bridge.leg_positions[instrument_id].qty == 1
    assert len(bridge._applied_execution_fingerprints) == 1
    assert len(bridge.execution_legs) == 1
    assert len(bridge.provenance) == 1
    assert runtime.account.balance == account_after_apply
    assert runtime.account.positions[instrument_id] == position_after_apply
    assert len(runtime.account.ledger_engine.transactions) == 1
def test_s4_execution_identity_and_client_order_query_are_runtime_local_across_restart() -> None:
    """Characterize process-local execution IDs and client-order lookup loss after account restore."""
    import json
    from datetime import datetime
    from decimal import Decimal
    from pathlib import Path
    from types import SimpleNamespace

    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.clock import VirtualClock
    from environments.virtual.execution.vssf_execution_adapter import VSSFExecutionAdapter
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide
    from core.runtime.runtime_execution_context import RuntimeExecutionContext



    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_execution_identity_restart_query_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]
    stamp = datetime.fromisoformat(scenario["timestamp"])
    generated_client_order_id = RuntimeExecutionContext(
        tick_sequence=int(scenario["tick_sequence"]),
        local_sequence=int(scenario["local_sequence"]),
    ).client_order_id(scenario["strategy_id"])
    assert generated_client_order_id == scenario["first_client_order_id"] == scenario["second_client_order_id"]

    class CommandContext:
        def build_command(self, order):
            return order

    def command(client_order_id: str, instrument_id: str) -> SimpleNamespace:
        return SimpleNamespace(
            client_order_id=client_order_id,
            track_id=scenario["strategy_id"],
            asset_type=CanonicalAssetType.FUTURES,
            side=CanonicalOrderSide.BUY,
            qty=int(scenario["quantity"]),
            price=Decimal(scenario["price"]),
            requested_price=Decimal(scenario["price"]),
            symbol=instrument_id,
            instrument_id=instrument_id,
            contract_multiplier=Decimal(scenario["contract_multiplier"]),
            strategy_id=scenario["strategy_id"],
            group_id=scenario["group_id"],
            leg_id=scenario["leg_id"],
            identity_source=scenario["identity_source"],
            option_type=None,
            strike=0,
            expiry=scenario["expiry"],
        )

    def filled_runtime(client_order_id: str, instrument_id: str):
        clock = VirtualClock(stamp)
        runtime = VirtualSecuritiesFirmRuntime(
            initial_capital=Decimal(scenario["initial_capital"]),
            clock=clock,
            validation_run_id="SYNTHETIC:S4:RUN:1843",
            validation_candidate_id="SYNTHETIC:S4:CANDIDATE:1843",
        )
        runtime.order_book.update_bid_ask(
            Decimal(scenario["price"]), Decimal(scenario["price"]),
            instrument_id=instrument_id,
        )
        result = runtime.process_order(command(client_order_id, instrument_id))
        assert result.executed_qty == int(scenario["quantity"])
        return runtime, result

    first, first_result = filled_runtime(
        scenario["first_client_order_id"], scenario["first_instrument_id"],
    )
    first_query = first.query_order(scenario["first_client_order_id"])
    first_adapter_query = VSSFExecutionAdapter(CommandContext(), first).query(
        scenario["first_client_order_id"],
    )
    assert first_query is not None and first_query.status == fixture["expected_observations"]["pre_restart_query"]
    assert first_query.exec_id == first_result.exec_id == "EXEC-000001"
    assert first_adapter_query is not None and first_adapter_query.execution_id == first_result.exec_id
    assert len(first.execution_engine.reports) == 1
    assert first.execution_engine._seq == 1
    assert first.account.positions[scenario["first_instrument_id"]]["qty"] == 1

    snapshot = first.recovery_engine.create_snapshot(
        "SYNTHETIC:S4:CHECKPOINT:1843", metrics=first.metrics,
    )
    restarted_clock = VirtualClock(stamp)
    restarted = VirtualSecuritiesFirmRuntime(
        initial_capital=Decimal(scenario["initial_capital"]),
        clock=restarted_clock,
        validation_run_id="SYNTHETIC:S4:RUN:1843",
        validation_candidate_id="SYNTHETIC:S4:CANDIDATE:1843",
    )
    assert restarted.recovery_engine.restore_from_snapshot(snapshot) is True
    assert restarted.account.positions == first.account.positions
    assert restarted.query_order(scenario["first_client_order_id"]) is fixture["expected_observations"]["post_restart_query_before_new_order"]
    assert VSSFExecutionAdapter(CommandContext(), restarted).query(
        scenario["first_client_order_id"],
    ) is None
    assert restarted.execution_engine.reports == []
    assert restarted.execution_engine._seq == fixture["expected_observations"]["restored_execution_sequence"]
    assert scenario["first_client_order_id"] not in restarted._submitted_at
    assert scenario["first_client_order_id"] not in restarted._lifecycle_results
    assert restarted._execution_snapshot(scenario["first_client_order_id"]) == (
        0, None, None, None, None, None, (),
    )

    # Reusing the same runtime tick/local sequence recreates the same client order ID.
    # The fresh VSSF execution counter also reuses EXEC-000001; query now resolves to
    # the new post-restart order, not the pre-restart order represented in the account snapshot.
    restarted.order_book.update_bid_ask(
        Decimal(scenario["price"]), Decimal(scenario["price"]),
        instrument_id=scenario["second_instrument_id"],
    )
    second_result = restarted.process_order(
        command(scenario["second_client_order_id"], scenario["second_instrument_id"]),
    )
    assert second_result.exec_id == first_result.exec_id == "EXEC-000001"
    assert scenario["second_client_order_id"] == scenario["first_client_order_id"]
    assert fixture["expected_observations"]["same_runtime_context_client_order_id"] is True
    assert fixture["expected_observations"]["new_runtime_execution_id_reuse"] is True
    reused_query = restarted.query_order(scenario["first_client_order_id"])
    assert reused_query is not None
    assert reused_query.status == fixture["expected_observations"]["post_restart_query_after_reuse"]
    assert reused_query.exec_id == first_result.exec_id
    assert reused_query.symbol == scenario["second_instrument_id"]
    assert restarted.account.positions[scenario["first_instrument_id"]]["qty"] == 1
    assert restarted.account.positions[scenario["second_instrument_id"]]["qty"] == 1
    assert fixture["expected_observations"]["automatic_repair_policy"] == "NOT_DEFINED"


def test_s4_tick_to_vssf_and_bridge_execution_identity_lineage() -> None:
    """Trace synthetic tick/order/fill IDs across the existing validation path."""
    import json
    from pathlib import Path
    from types import SimpleNamespace

    from application.composition.runtime_decision_command_adapter import RuntimeDecisionCommandAdapter
    from application.composition.runtime_strategy_result_collection_adapter import RuntimeStrategyResultCollectionAdapter
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from application.composition.vms_market_tick_projection_adapter import VMSMarketTickProjectionAdapter
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.position_provenance import PositionRole
    from contracts.types import BrokerOrderCommand, ExecutionLeg, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.clock import VirtualClock
    from environments.virtual.execution.vssf_command_context_provider import CanonicalVSSFCommandContextProvider
    from environments.virtual.execution.vssf_execution_adapter import VSSFExecutionAdapter
    from environments.virtual.market.canonical import ReferenceCanonicalMarketTick
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from shared.contracts.canonical import CanonicalAssetType, CanonicalOrderSide, CanonicalStrategySignal

    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_execution_identity_lineage_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8-sig"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]
    timestamp = datetime.fromisoformat(scenario["timestamp"])
    track_id = scenario["strategy_id"]

    source_tick = ReferenceCanonicalMarketTick(
        timestamp=scenario["timestamp"],
        last_price=float(scenario["price"]),
        volume=int(scenario["quantity"]),
        seq_id=int(scenario["tick_sequence"]),
    )
    canonical_tick = VMSMarketTickProjectionAdapter(scenario["instrument_id"]).project(source_tick)
    assert canonical_tick.source_sequence == scenario["tick_sequence"]

    evaluation = RuntimeStrategyResultCollectionAdapter().collect(
        tick_sequence=canonical_tick.source_sequence,
        context=SimpleNamespace(strategy_id=track_id),
        result=SimpleNamespace(signals=(SimpleNamespace(strategy_id=track_id),), config_provenance=()),
    )[0]
    assert evaluation.local_sequence == scenario["local_sequence"]
    assert evaluation.runtime_context.client_order_id(track_id) == scenario["expected_client_order_id"]

    signal = CanonicalStrategySignal(
        signal_id=evaluation.runtime_context.signal_id(track_id),
        track_id=track_id,
        asset_type=CanonicalAssetType.FUTURES,
        side=CanonicalOrderSide.BUY,
        qty=int(scenario["quantity"]),
        price=float(scenario["price"]),
        tag_id="GAMMA_REBALANCE",
        timestamp=scenario["timestamp"],
        symbol=scenario["symbol"],
        instrument_id=scenario["instrument_id"],
        contract_multiplier=float(scenario["contract_multiplier"]),
        identity_source=fixture["provenance"],
    )
    canonical_command = RuntimeDecisionCommandAdapter().build_commands((evaluation,), (signal,))[0]
    assert canonical_command.client_order_id == scenario["expected_client_order_id"]

    identity = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"],
        symbol=scenario["symbol"],
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal(scenario["contract_multiplier"]),
        identity_source=fixture["provenance"],
    )
    broker_command = BrokerOrderCommand(
        client_order_id=canonical_command.client_order_id,
        instrument_id=identity.instrument_id,
        side=canonical_command.side.value,
        quantity=canonical_command.qty,
        order_type="LIMIT",
        broker_symbol=identity.symbol,
        instrument_identity=identity,
        asset_type=canonical_command.asset_type.value,
        requested_price=Decimal(str(canonical_command.price)),
        strategy_id=track_id,
        track_id=track_id,
        tag_id=canonical_command.tag_id,
        group_id="SYNTHETIC:S4:GROUP:1844",
        leg_id="SYNTHETIC:S4:LEG:1844",
        position_role=PositionRole.NONE.value,
    )
    runtime = VirtualSecuritiesFirmRuntime(
        initial_capital=Decimal("250000000"),
        clock=VirtualClock(timestamp),
        validation_run_id="SYNTHETIC:S4:RUN:1844",
        validation_candidate_id="SYNTHETIC:S4:CANDIDATE:1844",
    )
    runtime.order_book.update_bid_ask(
        Decimal(scenario["price"]), Decimal(scenario["price"]), instrument_id=identity.instrument_id,
    )
    report = VSSFExecutionAdapter(CanonicalVSSFCommandContextProvider(), runtime).execute(broker_command)
    assert report.status == scenario["expected_status"]
    assert report.client_order_id == scenario["expected_client_order_id"]
    assert report.execution_id == scenario["expected_execution_id"]
    assert runtime.execution_engine.reports[0].exec_id == report.execution_id
    assert runtime.execution_engine.reports[0].client_order_id == report.client_order_id

    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "SYNTHETIC:S4:RUN:1844"
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}
    leg = ExecutionLeg(
        leg_id=broker_command.leg_id,
        side=broker_command.side,
        quantity=broker_command.quantity,
        position_role=PositionRole.NONE.value,
    )
    plan = MultiLegExecutionPlan(
        group_id=broker_command.group_id,
        strategy_id=track_id,
        purpose="GAMMA_REBALANCE",
        legs=(leg,),
    )
    bridge._apply_reconciled_execution(
        plan=plan,
        leg=leg,
        identity=identity,
        broker_command=broker_command,
        report=report,
    )

    lot = bridge.position_lot_store.history()[0]
    fee = bridge.fee_ledger.snapshot(run_id=bridge.run_id)[0]
    fingerprint = bridge._applied_execution_fingerprints[report.execution_id]
    provenance = bridge.provenance[report.execution_id]
    assert lot.client_order_id == fee.client_order_id == report.client_order_id
    assert lot.execution_id == fee.execution_id == report.execution_id
    assert fingerprint[0] == report.client_order_id
    assert provenance["client_order_id"] == report.client_order_id
    assert provenance["execution_id"] == report.execution_id
    assert bridge.execution_legs[report.execution_id]["strategy_id"] == track_id
    assert bridge.leg_positions[identity.instrument_id].qty == 1
    assert fixture["expected_observations"]["automatic_retry_or_durable_identity_policy"] == "NOT_DEFINED"


def test_s4_execution_id_collision_scope_across_vssf_and_ledgers() -> None:
    """Characterize VSSF order scope and reject PositionLot identity metadata collisions."""
    import json
    from datetime import UTC, datetime
    from pathlib import Path

    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.position_provenance import PositionLotProvenance, PositionRole
    from contracts.track9_fee_ledger import Track9FeeRecord
    from environments.virtual.authoritative_vssf.firm_runtime import VirtualSecuritiesFirmRuntime
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from shared.contracts.canonical import CanonicalAssetType, CanonicalExecutionReport, CanonicalOrderSide

    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_execution_id_collision_scope_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8-sig"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    execution_id = fixture["scenario"]["execution_id"]

    def report(client_order_id: str, *, quantity: int = 1, price: float = 1000.0):
        return CanonicalExecutionReport(
            exec_id=execution_id,
            client_order_id=client_order_id,
            track_id="track4_gamma_scalping",
            asset_type=CanonicalAssetType.FUTURES,
            side=CanonicalOrderSide.BUY,
            executed_qty=quantity,
            executed_price=price,
            fee=0.1,
            slippage=0.0,
            timestamp="2026-11-25T10:00:00+09:00",
            symbol="SYNTHETIC-S4-COLLISION",
            strategy_id="track4_gamma_scalping",
            group_id="SYNTHETIC-GROUP",
            leg_id="SYNTHETIC-LEG",
            instrument_id="SYNTHETIC_CONTRACT:S4-COLLISION",
            contract_multiplier=50000.0,
            identity_source="SYNTHETIC:DERIVED_SCENARIO",
        )

    runtime = VirtualSecuritiesFirmRuntime()
    runtime.execution_engine.reports.extend((
        report("SYNTH-ORDER-A"),
        report("SYNTH-ORDER-A"),
    ))
    snapshot = runtime._execution_snapshot("SYNTH-ORDER-A", expected_quantity=1)
    assert snapshot[0] == 1
    assert snapshot[5] is None
    assert len(snapshot[6]) == 1

    runtime.execution_engine.reports.append(report("SYNTH-ORDER-A", quantity=1, price=1001.0))
    conflicting = runtime._execution_snapshot("SYNTH-ORDER-A", expected_quantity=1)
    assert conflicting[5] == "RECONCILIATION_REQUIRED"

    cross_order_runtime = VirtualSecuritiesFirmRuntime()
    cross_order_runtime.execution_engine.reports.extend((
        report("SYNTH-ORDER-A"),
        report("SYNTH-ORDER-B"),
    ))
    order_a = cross_order_runtime._execution_snapshot("SYNTH-ORDER-A", expected_quantity=1)
    order_b = cross_order_runtime._execution_snapshot("SYNTH-ORDER-B", expected_quantity=1)
    assert order_a[0] == order_b[0] == 1
    assert order_a[6][0].exec_id == order_b[6][0].exec_id == execution_id

    def lot(multiplier: str, source: str) -> PositionLotProvenance:
        identity = FuturesInstrumentIdentity(
            instrument_id="SYNTHETIC_CONTRACT:S4-COLLISION",
            symbol="SYNTHETIC-S4-COLLISION",
            product_type=FuturesProductType.MINI,
            contract_multiplier=Decimal(multiplier),
            identity_source=source,
        )
        return PositionLotProvenance(
            run_id="SYNTHETIC-RUN", instrument_id=identity.instrument_id,
            strategy_id="track4_gamma_scalping", group_id="SYNTHETIC-GROUP",
            leg_id="SYNTHETIC-LEG", client_order_id="SYNTH-ORDER-A",
            execution_id=execution_id, side="BUY", opened_quantity=1,
            remaining_quantity=1, execution_timestamp=datetime(2026, 11, 25, 1, tzinfo=UTC),
            instrument_identity=identity, contract_multiplier=Decimal(multiplier),
            identity_source=source, position_role=PositionRole.NONE,
        )

    lot_store = VirtualPositionLotStore()
    lot_store.apply_execution(lot("25000", "SYNTHETIC:IDENTITY-A"))
    with pytest.raises(ValueError, match="POSITION_PROVENANCE_DUPLICATE_CONFLICT"):
        lot_store.apply_execution(lot("50000", "SYNTHETIC:IDENTITY-B"))
    assert len(lot_store.history()) == 1
    assert lot_store.history()[0].contract_multiplier == Decimal("25000")
    assert lot_store.history()[0].identity_source == "SYNTHETIC:IDENTITY-A"

    fee_ledger = VirtualTrack9FeeLedger()
    first_fee = Track9FeeRecord(
        run_id="SYNTHETIC-RUN", strategy_id="track4_gamma_scalping",
        group_id="SYNTHETIC-GROUP", leg_id="SYNTHETIC-LEG",
        client_order_id="SYNTH-ORDER-A", execution_id=execution_id,
        instrument_id="SYNTHETIC_CONTRACT:S4-COLLISION", fee_amount=Decimal("0.1"),
        executed_quantity=1, executed_price=Decimal("1000"),
        executed_at=datetime(2026, 11, 25, 1, tzinfo=UTC), source="SYNTHETIC:IDENTITY-A",
    )
    fee_ledger.record(first_fee)
    conflicting_fee = Track9FeeRecord(
        **{**first_fee.__dict__, "source": "SYNTHETIC:IDENTITY-B"}
    )
    with pytest.raises(ValueError, match="TRACK9_FEE_DUPLICATE_CONFLICT"):
        fee_ledger.record(conflicting_fee)
    assert len(fee_ledger.snapshot(run_id="SYNTHETIC-RUN")) == 1
    assert fixture["expected_observations"]["no_global_execution_identity_policy_is_inferred"] is True


def test_s4_bridge_execution_fingerprint_rejects_contract_multiplier_and_identity_source_changes() -> None:
    """Reject reuse of one execution ID when synthetic contract identity metadata changes."""
    import json
    from dataclasses import replace
    from datetime import datetime, timezone
    from pathlib import Path

    import pytest

    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_bridge_identity_fingerprint_omission_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8-sig"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]
    stamp = datetime(2026, 11, 25, 4, 0, tzinfo=timezone.utc)
    identity_a = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"], symbol="SYNTH-S4-BRIDGE",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal(scenario["identity_a"]["contract_multiplier"]),
        identity_source=scenario["identity_a"]["identity_source"],
    )
    identity_b = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"], symbol="SYNTH-S4-BRIDGE",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal(scenario["identity_b"]["contract_multiplier"]),
        identity_source=scenario["identity_b"]["identity_source"],
    )
    identity_multiplier_only = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"], symbol="SYNTH-S4-BRIDGE",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal(scenario["identity_b"]["contract_multiplier"]),
        identity_source=scenario["identity_a"]["identity_source"],
    )
    identity_source_only = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"], symbol="SYNTH-S4-BRIDGE",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal(scenario["identity_a"]["contract_multiplier"]),
        identity_source=scenario["identity_b"]["identity_source"],
    )

    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "SYNTHETIC:S4:BRIDGE-IDENTITY-FINGERPRINT"
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    def apply(identity: FuturesInstrumentIdentity) -> None:
        leg = ExecutionLeg(leg_id="mini", side="BUY", quantity=1, instrument_identity=identity)
        plan = MultiLegExecutionPlan(
            group_id="SYNTHETIC-GROUP:BRIDGE-IDENTITY", strategy_id="track4_gamma_scalping",
            purpose="S4_SYNTHETIC_IDENTITY_FINGERPRINT_CHARACTERIZATION", legs=(leg,),
        )
        command = BrokerOrderCommand(
            client_order_id=scenario["client_order_id"], instrument_id=identity.instrument_id,
            side="BUY", quantity=1, order_type="MARKET", instrument_identity=identity,
            asset_type="FUTURES", strategy_id="track4_gamma_scalping",
            track_id="track4_gamma_scalping", group_id=plan.group_id, leg_id="mini",
        )
        report = ExecutionReport(
            client_order_id=scenario["client_order_id"], broker_order_id="SYNTHETIC-BROKER:IDENTITY",
            execution_id=scenario["execution_id"], status="FILLED", filled_quantity=1,
            remaining_quantity=0, execution_price=Decimal("1000"), execution_timestamp=stamp,
            fee=Decimal("0.10"), group_id=plan.group_id, leg_id="mini",
        )
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity, broker_command=command, report=report,
        )

    apply(identity_a)
    first_lot = bridge.position_lot_store.history()[0]
    assert first_lot.contract_multiplier == Decimal("25000")
    assert first_lot.identity_source == "SYNTHETIC:IDENTITY-A"
    with pytest.raises(
        RuntimeError,
        match="MULTI_LEG_EXECUTION_ID_CONFLICT_RECONCILIATION_REQUIRED",
    ):
        apply(identity_b)
    for changed_identity in (identity_multiplier_only, identity_source_only):
        with pytest.raises(
            RuntimeError,
            match="MULTI_LEG_EXECUTION_ID_CONFLICT_RECONCILIATION_REQUIRED",
        ):
            apply(changed_identity)
    assert len(bridge.position_lot_store.history()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=bridge.run_id)) == 1
    retained_lot = bridge.position_lot_store.history()[0]
    assert retained_lot.contract_multiplier == Decimal("25000")
    assert retained_lot.identity_source == "SYNTHETIC:IDENTITY-A"
    assert bridge.leg_positions[identity_a.instrument_id].qty == 1
    assert bridge._applied_execution_fingerprints[scenario["execution_id"]] == (
        scenario["client_order_id"], identity_a.instrument_id, "BUY", 1,
        Decimal("1000"), stamp, Decimal("0.10"), "SYNTHETIC-GROUP:BRIDGE-IDENTITY", "mini",
        Decimal("25000"), "SYNTHETIC:IDENTITY-A",
    )

    # The underlying PositionLot store must independently detect the same
    # execution ID when only contract identity metadata changes.
    conflicting_lot = replace(
        first_lot,
        contract_multiplier=Decimal("50000"),
        instrument_identity=identity_b,
        identity_source="SYNTHETIC:IDENTITY-B",
    )
    with pytest.raises(ValueError, match="POSITION_PROVENANCE_DUPLICATE_CONFLICT"):
        bridge.position_lot_store.apply_execution(conflicting_lot)
    assert len(bridge.position_lot_store.history()) == 1
    for changed_identity in (identity_multiplier_only, identity_source_only):
        changed_lot = replace(
            first_lot,
            contract_multiplier=changed_identity.contract_multiplier,
            instrument_identity=changed_identity,
            identity_source=changed_identity.identity_source,
        )
        with pytest.raises(ValueError, match="POSITION_PROVENANCE_DUPLICATE_CONFLICT"):
            bridge.position_lot_store.apply_execution(changed_lot)
    assert len(bridge.position_lot_store.history()) == 1


def test_s4_bridge_duplicate_gate_precedes_projection_metadata_publication() -> None:
    """Reconcile the historical No.1813 metadata-order observation against current source."""
    import json
    from datetime import datetime, timezone
    from pathlib import Path

    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_bridge_duplicate_metadata_order_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8-sig"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]
    identity = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"], symbol="SYNTH-S4-METADATA-ORDER",
        product_type=FuturesProductType.MINI, contract_multiplier=Decimal("25000"),
        identity_source="SYNTHETIC:IDENTITY-METADATA-ORDER",
    )
    stamp = datetime(2026, 11, 25, 5, 0, tzinfo=timezone.utc)
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "SYNTHETIC:S4:METADATA-ORDER"
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    def apply(plan_data: dict[str, str]) -> None:
        leg = ExecutionLeg(leg_id="mini", side="BUY", quantity=1, instrument_identity=identity)
        plan = MultiLegExecutionPlan(
            group_id=plan_data["group_id"], strategy_id=plan_data["strategy_id"],
            purpose="S4_SYNTHETIC_DUPLICATE_METADATA_ORDER", legs=(leg,),
        )
        command = BrokerOrderCommand(
            client_order_id=scenario["client_order_id"], instrument_id=identity.instrument_id,
            side="BUY", quantity=1, order_type="MARKET", instrument_identity=identity,
            asset_type="FUTURES", strategy_id=plan.strategy_id, track_id=plan.strategy_id,
            group_id=plan.group_id, leg_id="mini",
        )
        report = ExecutionReport(
            client_order_id=scenario["client_order_id"], broker_order_id="SYNTHETIC-BROKER:METADATA-ORDER",
            execution_id=scenario["execution_id"], status="FILLED", filled_quantity=1,
            remaining_quantity=0, execution_price=Decimal("1000"), execution_timestamp=stamp,
            fee=Decimal("0.10"), group_id=None, leg_id=None,
        )
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity, broker_command=command, report=report,
        )

    apply(scenario["first_plan"])
    first_execution_metadata = dict(bridge.execution_legs[scenario["execution_id"]])
    first_provenance = dict(bridge.provenance[scenario["execution_id"]])
    first_fingerprint = bridge._applied_execution_fingerprints[scenario["execution_id"]]
    apply(scenario["second_plan"])

    assert bridge.execution_legs[scenario["execution_id"]] == first_execution_metadata
    assert bridge.provenance[scenario["execution_id"]] == first_provenance
    assert bridge._applied_execution_fingerprints[scenario["execution_id"]] == first_fingerprint
    assert first_provenance["group_id"] == scenario["first_plan"]["group_id"]
    assert first_provenance["strategy_id"] == scenario["first_plan"]["strategy_id"]
    assert len(bridge.position_lot_store.history()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=bridge.run_id)) == 1
    assert bridge.leg_positions[identity.instrument_id].qty == 1
    assert fixture["expected_observations"]["historical_no1813_metadata_overwrite_observation_is_not_reproduced_by_current_source"] is True


@pytest.mark.parametrize(
    ("command_group_id", "command_leg_id", "expected_error"),
    [
        ("SYNTH-COMMAND-GROUP-001", "SYNTH-PLAN-LEG-002", "MULTI_LEG_EXECUTION_COMMAND_GROUP_LINEAGE_MISMATCH"),
        ("SYNTH-PLAN-GROUP-002", "SYNTH-COMMAND-LEG-001", "MULTI_LEG_EXECUTION_COMMAND_LEG_LINEAGE_MISMATCH"),
    ],
)
def test_s4_bridge_first_delivery_rejects_command_plan_lineage_mismatch_when_report_lineage_is_missing(
    command_group_id: str, command_leg_id: str, expected_error: str,
) -> None:
    """A report without lineage must not hide a pre-submit command/plan mismatch."""
    import json
    from datetime import datetime, timezone
    from pathlib import Path

    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore
    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge

    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "track4" / "synthetic_s4_bridge_first_delivery_command_plan_lineage_gap_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8-sig"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]
    identity = FuturesInstrumentIdentity(
        instrument_id=scenario["instrument_id"], symbol="SYNTH-S4-LINEAGE-GAP",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal(scenario["contract_multiplier"]),
        identity_source=scenario["identity_source"],
    )
    leg = ExecutionLeg(
        leg_id=scenario["plan_leg_id"], side="BUY", quantity=int(scenario["filled_quantity"]),
        instrument_identity=identity,
    )
    plan = MultiLegExecutionPlan(
        group_id=scenario["plan_group_id"], strategy_id="track4_gamma_scalping",
        purpose="S4_SYNTHETIC_FIRST_DELIVERY_LINEAGE_GAP", legs=(leg,),
    )
    command = BrokerOrderCommand(
        client_order_id=scenario["client_order_id"], instrument_id=identity.instrument_id,
        side="BUY", quantity=int(scenario["filled_quantity"]), order_type="MARKET",
        instrument_identity=identity, asset_type="FUTURES", strategy_id="track4_gamma_scalping",
        track_id="track4_gamma_scalping", group_id=command_group_id, leg_id=command_leg_id,
    )
    report = ExecutionReport(
        client_order_id=scenario["client_order_id"], broker_order_id="SYNTHETIC-BROKER:LINEAGE-GAP",
        execution_id=scenario["execution_id"], status="FILLED",
        filled_quantity=int(scenario["filled_quantity"]), remaining_quantity=0,
        execution_price=Decimal(scenario["execution_price"]),
        execution_timestamp=datetime(2026, 11, 25, 6, 0, tzinfo=timezone.utc),
        fee=Decimal(scenario["fee"]), group_id=None, leg_id=None,
    )
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "SYNTHETIC:S4:FIRST-DELIVERY-LINEAGE-GAP"
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    with pytest.raises(RuntimeError, match=expected_error):
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity, broker_command=command, report=report,
        )

    assert report.group_id is None and report.leg_id is None
    assert (command.group_id, command.leg_id) != (plan.group_id, leg.leg_id)
    assert bridge.position_lot_store.history() == ()
    assert bridge.position_lot_store.open_lots() == ()
    assert bridge.fee_ledger.snapshot(run_id=bridge.run_id) == ()
    assert bridge.leg_positions == {}
    assert bridge.execution_legs == {}
    assert bridge.provenance == {}
    assert bridge._applied_execution_fingerprints == {}
    expected = fixture["expected_observations"]
    assert expected["report_missing_group_leg_does_not_bypass_command_plan_group_check"] is True
    assert expected["report_missing_group_leg_does_not_bypass_command_plan_leg_check"] is True
    assert expected["mismatch_is_rejected_before_position_fee_or_aggregate_projection"] is True


@pytest.mark.parametrize(
    ("actual_hedge_qty", "pending_hedge_qty", "expected_side", "expected_quantity"),
    [
        (-1, -1, None, 0),
        (-1, 0, "SELL", 1),
        (-3, 0, "BUY", 1),
        (-1, 1, "SELL", 2),
        (0, -2, None, 0),
    ],
)
def test_s4_hedge_rebalance_uses_actual_and_pending_signed_quantity(
    actual_hedge_qty, pending_hedge_qty, expected_side, expected_quantity
) -> None:
    strategy = Track4GammaScalping(
        enabled=True,
        capital_gate_min=Decimal("1"),
        risk_limits_available=True,
    )

    signals = strategy.evaluate_delta_hedge(
        _market_input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=2,
        actual_hedge_qty=actual_hedge_qty,
        pending_hedge_qty=pending_hedge_qty,
    )

    assert strategy.state.active_hedge_qty == -2
    if expected_side is None:
        assert signals == ()
    else:
        assert len(signals) == 1
        proposal = signals[0].execution_proposal
        assert proposal is not None
        assert proposal.side == expected_side
        assert proposal.proposed_quantity == expected_quantity


def test_s4_hedge_rebalance_requires_actual_and_pending_position_snapshot() -> None:
    strategy = Track4GammaScalping(
        enabled=True,
        capital_gate_min=Decimal("1"),
        risk_limits_available=True,
    )

    signals = strategy.evaluate_delta_hedge(
        _market_input(),
        delta=Decimal("1000000"),
        deadband=Decimal("0"),
        equity=Decimal("1000000"),
        max_hedge_qty=2,
        actual_hedge_qty=None,
        pending_hedge_qty=0,
    )

    assert signals == ()
    assert strategy.state.active_hedge_qty == 0
def test_s4_track4_callback_state_is_idempotent_when_replayed_after_restart() -> None:
    """Synthetic crash-after-callback replay: strategy state is repeatable, external effects are out of scope."""
    durable_pre_callback_state = {
        "basecamp_active": True,
        "active_hedge_qty": -1,
        "scalp_high_pnl": Decimal("125.5"),
        "is_active": True,
    }
    result = SimpleNamespace(group_complete=True, position_flat=True)

    first_process_strategy = Track4GammaScalping(enabled=True)
    first_process_strategy.state.basecamp_active = durable_pre_callback_state["basecamp_active"]
    first_process_strategy.state.active_hedge_qty = durable_pre_callback_state["active_hedge_qty"]
    first_process_strategy.state.scalp_high_pnl = durable_pre_callback_state["scalp_high_pnl"]
    first_process_strategy.state.is_active = durable_pre_callback_state["is_active"]
    first_process_strategy._exit_pending = True
    first_process_strategy.on_execution_result("UNWIND_FUT_HEDGE", result)
    assert first_process_strategy.state.active_hedge_qty == 0
    assert first_process_strategy.state.scalp_high_pnl == Decimal("0")
    assert first_process_strategy.state.is_active is False
    assert first_process_strategy._exit_pending is False

    # A process crash before CALLBACK_APPLIED means restart restores the prior durable state.
    restarted_strategy = Track4GammaScalping(enabled=True)
    restarted_strategy.state.basecamp_active = durable_pre_callback_state["basecamp_active"]
    restarted_strategy.state.active_hedge_qty = durable_pre_callback_state["active_hedge_qty"]
    restarted_strategy.state.scalp_high_pnl = durable_pre_callback_state["scalp_high_pnl"]
    restarted_strategy.state.is_active = durable_pre_callback_state["is_active"]
    restarted_strategy._exit_pending = True
    restarted_strategy.on_execution_result("UNWIND_FUT_HEDGE", result)
    after_replay = (
        restarted_strategy.state.basecamp_active,
        restarted_strategy.state.active_hedge_qty,
        restarted_strategy.state.scalp_high_pnl,
        restarted_strategy.state.is_active,
        restarted_strategy._exit_pending,
    )
    restarted_strategy.on_execution_result("UNWIND_FUT_HEDGE", result)
    assert after_replay == (
        restarted_strategy.state.basecamp_active,
        restarted_strategy.state.active_hedge_qty,
        restarted_strategy.state.scalp_high_pnl,
        restarted_strategy.state.is_active,
        restarted_strategy._exit_pending,
    )
    assert after_replay == (True, 0, Decimal("0"), False, False)


@pytest.mark.parametrize(
    ("conflict_store", "expected_error"),
    [("fee", "TRACK9_FEE_DUPLICATE_CONFLICT"), ("position_lot", "POSITION_PROVENANCE_DUPLICATE_CONFLICT")],
)
def test_s4_bridge_execution_identity_conflict_does_not_partially_apply_sibling_projection(
    conflict_store: str, expected_error: str,
) -> None:
    """Either ledger conflict is rejected before the sibling projection mutates."""
    from datetime import timezone

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.position_provenance import PositionLotProvenance, PositionRole
    from contracts.track9_fee_ledger import Track9FeeRecord
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore

    stamp = datetime(2026, 11, 27, 1, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:FEE-CONFLICT"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:FEE-CONFLICT"
    execution_id = "SYNTHETIC:S4:EXEC:FEE-CONFLICT"
    client_order_id = "SYNTHETIC:S4:ORDER:FEE-CONFLICT"
    identity = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC:S4:INSTRUMENT:FEE-CONFLICT",
        symbol="SYNTHETIC:S4:SYMBOL:FEE-CONFLICT",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal("50000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    leg = ExecutionLeg(leg_id="mini", side="BUY", quantity=1, instrument_identity=identity)
    plan = MultiLegExecutionPlan(group_id=group_id, strategy_id=strategy_id, purpose="GAMMA_REBALANCE", legs=(leg,))
    command = BrokerOrderCommand(
        client_order_id=client_order_id, instrument_id=identity.instrument_id, side="BUY",
        quantity=1, order_type="MARKET", instrument_identity=identity, asset_type="FUTURES",
        strategy_id=strategy_id, group_id=group_id, leg_id=leg.leg_id,
    )
    report = ExecutionReport(
        client_order_id=client_order_id, broker_order_id="SYNTHETIC:BROKER:FEE-CONFLICT",
        execution_id=execution_id, status="FILLED", filled_quantity=1, remaining_quantity=0,
        execution_price=Decimal("1000"), execution_timestamp=stamp, fee=Decimal("1"),
        group_id=group_id, leg_id=leg.leg_id,
    )
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}
    if conflict_store == "fee":
        bridge.fee_ledger.record(Track9FeeRecord(
            run_id=run_id, strategy_id=strategy_id, group_id=group_id, leg_id=leg.leg_id,
            client_order_id=client_order_id, execution_id=execution_id,
            instrument_id=identity.instrument_id, fee_amount=Decimal("9"),
            executed_quantity=1, executed_price=Decimal("1000"), executed_at=stamp,
            source="SYNTHETIC:CONFLICTING_FEE_FIXTURE",
        ))
    else:
        bridge.position_lot_store.apply_execution(PositionLotProvenance(
            run_id=run_id, instrument_id=identity.instrument_id, strategy_id=strategy_id,
            group_id=group_id, leg_id=leg.leg_id, client_order_id=client_order_id,
            execution_id=execution_id, side="SELL", opened_quantity=1, remaining_quantity=1,
            execution_timestamp=stamp, instrument_identity=identity,
            contract_multiplier=identity.contract_multiplier, identity_source=identity.identity_source,
            position_role=PositionRole.NONE,
        ))
    before_lots = bridge.position_lot_store.history()
    before_fees = bridge.fee_ledger.snapshot(run_id=run_id)

    with pytest.raises(ValueError, match=expected_error):
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity, broker_command=command, report=report,
        )

    assert bridge.position_lot_store.history() == before_lots
    assert bridge.position_lot_store.open_lots() == before_lots
    assert bridge.fee_ledger.snapshot(run_id=run_id) == before_fees
    assert bridge._applied_execution_fingerprints == {}


@pytest.mark.parametrize("interrupt_after", ["position_lot", "fee_ledger"])
def test_s4_bridge_interruption_between_position_lot_and_fee_write_rolls_back_all_projections(monkeypatch, interrupt_after: str) -> None:
    """A failure after either store mutates must leave the execution unapplied."""
    from datetime import timezone

    from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
    from contracts.futures_contract_spec import FuturesProductType
    from contracts.futures_identity_source_port import FuturesInstrumentIdentity
    from contracts.types import BrokerOrderCommand, ExecutionLeg, ExecutionReport, MultiLegExecutionPlan
    from environments.virtual.authoritative_vssf.track9_fee_ledger import VirtualTrack9FeeLedger
    from environments.virtual.position.virtual_position_lot_store import VirtualPositionLotStore

    stamp = datetime(2026, 11, 27, 9, 0, tzinfo=timezone.utc)
    run_id = "SYNTHETIC:S4:RUN:PROJECTION-INTERRUPTION"
    strategy_id = "track4_gamma_scalping"
    group_id = "SYNTHETIC:S4:GROUP:PROJECTION-INTERRUPTION"
    identity = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC:S4:INSTRUMENT:PROJECTION-INTERRUPTION",
        symbol="SYNTHETIC:S4:SYMBOL:PROJECTION-INTERRUPTION",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal("50000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    leg = ExecutionLeg(leg_id="mini", side="BUY", quantity=1, instrument_identity=identity)
    plan = MultiLegExecutionPlan(group_id=group_id, strategy_id=strategy_id, purpose="GAMMA_REBALANCE", legs=(leg,))
    command = BrokerOrderCommand(
        client_order_id="SYNTHETIC:S4:ORDER:PROJECTION-INTERRUPTION",
        instrument_id=identity.instrument_id, side="BUY", quantity=1, order_type="MARKET",
        instrument_identity=identity, asset_type="FUTURES", strategy_id=strategy_id,
        group_id=group_id, leg_id=leg.leg_id,
    )
    report = ExecutionReport(
        client_order_id=command.client_order_id, broker_order_id="SYNTHETIC:S4:BROKER:PROJECTION-INTERRUPTION",
        execution_id="SYNTHETIC:S4:EXEC:PROJECTION-INTERRUPTION", status="FILLED",
        filled_quantity=1, remaining_quantity=0, execution_price=Decimal("1000"),
        execution_timestamp=stamp, fee=Decimal("1"), group_id=group_id, leg_id=leg.leg_id,
    )
    bridge = VirtualMultiLegExecutionBridge.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = run_id
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.leg_positions = {}
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge._applied_execution_fingerprints = {}

    def interrupt_after_lot_write(lot):
        original_apply(lot)
        raise RuntimeError("SYNTHETIC_INTERRUPTION_BETWEEN_PROJECTION_WRITES")

    def interrupt_after_fee_write(fee):
        original_record(fee)
        raise RuntimeError("SYNTHETIC_INTERRUPTION_BETWEEN_PROJECTION_WRITES")

    original_apply = bridge.position_lot_store.apply_execution
    original_record = bridge.fee_ledger.record
    if interrupt_after == "position_lot":
        monkeypatch.setattr(bridge.position_lot_store, "apply_execution", interrupt_after_lot_write)
    else:
        monkeypatch.setattr(bridge.fee_ledger, "record", interrupt_after_fee_write)
    with pytest.raises(RuntimeError, match="SYNTHETIC_INTERRUPTION_BETWEEN_PROJECTION_WRITES"):
        bridge._apply_reconciled_execution(
            plan=plan, leg=leg, identity=identity, broker_command=command, report=report,
        )

    assert bridge.position_lot_store.history() == ()
    assert bridge.position_lot_store.open_lots() == ()
    assert bridge.position_lot_store.close_events() == ()
    assert bridge.fee_ledger.snapshot(run_id=run_id) == ()
    assert bridge.leg_positions == {}
    assert bridge.execution_legs == {}
    assert bridge.provenance == {}
    assert bridge._applied_execution_fingerprints == {}
