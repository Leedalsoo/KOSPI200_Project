from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import pytest
from hashlib import sha256
from types import SimpleNamespace

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import (
    attach_standard_automated_loop,
)
from contracts.futures_contract_spec import FuturesProductType
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
from core.option.option_master import InMemoryOptionContractMaster, KisOptionContractIdentity
from core.strategy.strategy_execution_proposal import StrategyExecutionProposal
from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4MarketInput
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources
from environments.high_speed.synthetic_portfolio_terminal_liquidation import publish_s4_futures_quotes_for_batch


def _loop(strategy_key: tuple[str, str], run_id: str):
    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=InMemoryOptionContractMaster(auto_load_kis_source=False),
        initial_capital=1_000_000_000.0,
        risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
    selected_keys = (
        strategy_key if strategy_key and isinstance(strategy_key[0], tuple)
        else (strategy_key,)
    )
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=selected_keys,
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    loop._s4_test_sources = sources
    return loop


def test_track4_virtual_runtime_binds_synthetic_mini_futures_identity() -> None:
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-MINI-FUTURES-IDENTITY-VALIDATION")
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="FUTURES",
        requested_price=None,
        side="SELL",
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="SELL"),
        qty=1,
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )

    plan = loop.multi_leg_plan_resolver(evaluation, canonical)

    assert plan is not None
    assert plan.strategy_id == "track4_gamma_scalping"
    assert len(plan.legs) == 1
    leg = plan.legs[0]
    assert leg.side == "SELL"
    assert leg.quantity == 1
    assert leg.instrument_identity.product_type is FuturesProductType.MINI
    assert leg.instrument_identity.contract_multiplier == Decimal(50000)
    assert leg.instrument_identity.identity_source.startswith("SYNTHETIC:")


def test_other_synthetic_futures_routes_keep_standard_contract_spec() -> None:
    loop = _loop(("TRACK1_TAIL_DEFENSE", "1.2.0"), "SYNTHETIC-STANDARD-FUTURES-IDENTITY")
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="FUTURES",
        requested_price=None,
        side="BUY",
        track_id="TRACK1_TAIL_DEFENSE",
        tag_id="FUTURES_HEDGE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(strategy_id="TRACK1_TAIL_DEFENSE"),
        result=SimpleNamespace(execution_proposal=proposal),
    )

    identity = loop.identity_provider(evaluation, tick, asset_type="FUTURES")

    assert identity.product_type is FuturesProductType.STANDARD
    assert identity.contract_multiplier == Decimal(250000)


def test_track4_mini_futures_runtime_routes_fills_and_closes_flat(monkeypatch) -> None:
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-MINI-FUTURES-RUNTIME-E2E")
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="FUTURES",
        requested_price=None,
        side="SELL",
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="SELL"),
        qty=1,
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    identity = plan.legs[0].instrument_identity
    assert identity.product_type is FuturesProductType.MINI
    assert identity.contract_multiplier == Decimal(50000)

    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    publish_s4_futures_quotes_for_batch(
        vssf.order_book,
        (SimpleNamespace(underlying_symbol="SYNTHETIC_KOSPI200", underlying_price=1000, quote_only=False),),
        market=bridge.bundle.market,
    )

    def freshness(_plan, _leg, resolved_identity, command):
        observed_at = datetime.fromisoformat(tick.timestamp)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="S4_SYNTHETIC_DERIVED_SCENARIO",
            policy_version="S4-MINI-RUNTIME-FAULT-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{resolved_identity.instrument_id}|S4".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness
    entry = bridge.execute(plan)
    assert entry.approved_legs == entry.routed_legs == 1
    assert entry.filled_legs == 1
    assert entry.group_complete is True
    assert entry.reports[0].status == "FILLED"
    assert entry.reports[0].filled_quantity == 1
    assert entry.reports[0].execution_id
    lots = bridge.position_lot_store.open_lots()
    assert len(lots) == 1
    assert lots[0].instrument_id == identity.instrument_id
    assert lots[0].contract_multiplier == Decimal(50000)
    assert lots[0].instrument_identity == identity
    assert vssf.account.positions[identity.instrument_id]["qty"] == 1

    close_plan = bridge.build_close_plan_from_open_lots(
        strategy_id="track4_gamma_scalping",
        purpose="S4_VALIDATION_CLOSE_PARTIAL",
        asset_type="FUTURES",
    )
    assert close_plan.legs[0].side == "BUY"
    assert close_plan.legs[0].quantity == 1
    closed = bridge.execute(close_plan)
    assert closed.routed_legs == closed.filled_legs == 1
    assert closed.group_complete is True
    assert closed.position_flat is True
    assert bridge.position_lot_store.open_lots() == ()
    assert identity.instrument_id not in vssf.account.positions


def test_track4_mini_single_contract_fill_u19_restart_reconciles_exactly_once(monkeypatch, tmp_path) -> None:
    import json
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-MINI-SINGLE-LOT-U19")
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200", symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200", timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1, asset_type="FUTURES", requested_price=None, side="SELL",
        track_id="track4_gamma_scalping", tag_id="GAMMA_REBALANCE",
        option_type=None, strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(strategy_id="track4_gamma_scalping",
                                market_state=SimpleNamespace(ticks={"synthetic": tick})),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(side=SimpleNamespace(value="SELL"), qty=1,
                                tag_id="GAMMA_REBALANCE", track_id="track4_gamma_scalping")
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None and plan.legs[0].quantity == 1
    identity = plan.legs[0].instrument_identity
    assert identity.product_type is FuturesProductType.MINI

    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    bridge.bundle.market._futures_price = Decimal("1000")
    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)

    def freshness(_plan, _leg, resolved_identity, command):
        observed_at = datetime.fromisoformat(tick.timestamp)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH, reason="S4_SYNTHETIC_DERIVED_SCENARIO",
            policy_version="S4-MINI-SINGLE-LOT-U19-v1", source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL", environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id, symbol=command.broker_symbol,
            source_instant=observed_at, received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{resolved_identity.instrument_id}|SINGLE-LOT".encode()
            ).hexdigest(),
        )
    bridge.freshness_verdict_provider = freshness
    entry = bridge.execute(plan)
    assert entry.routed_legs == entry.filled_legs == 1
    assert entry.group_complete is True
    latest = entry.reports[0]
    assert latest.status == "FILLED" and latest.filled_quantity == 1 and latest.remaining_quantity == 0
    lots = bridge.position_lot_store.open_lots()
    assert sum(lot.remaining_quantity for lot in lots) == 1

    from collections import defaultdict
    from application.composition.track2_u19_recovery import ValidationOnlyTrack2U19RecoveryCoordinator
    from core.oms.track2_u19_recovery import (
        U19BrokerPositionSnapshot, U19ExecutionEvent, U19ExecutionLedgerSnapshot, U19Position,
    )
    from environments.virtual.position.track2_u19_recovery_store import SqliteTrack2U19RecoveryStore

    account_position = vssf.account.positions[identity.instrument_id]
    account_quantity = Decimal(str(account_position["qty"]))
    account_signed = account_quantity if str(account_position["side"]).upper() == "BUY" else -account_quantity
    broker_positions = (U19Position(identity.instrument_id, account_signed),)
    signed_by_instrument = defaultdict(Decimal)
    for lot in lots:
        signed_by_instrument[lot.instrument_id] += (
            Decimal(lot.remaining_quantity) if str(lot.side).upper() == "BUY"
            else -Decimal(lot.remaining_quantity)
        )
    ledger_positions = tuple(U19Position(key, value) for key, value in sorted(signed_by_instrument.items()))
    assert broker_positions == ledger_positions == (U19Position(identity.instrument_id, Decimal("-1")),)
    execution_events = tuple(
        U19ExecutionEvent(
            fill.execution_id,
            sha256(f"{fill.execution_id}|{fill.filled_quantity}|{fill.execution_price}|{fill.execution_timestamp}".encode()).hexdigest(),
        ) for fill in latest.execution_fills
    )
    as_of = max(fill.execution_timestamp for fill in latest.execution_fills).replace(
        tzinfo=timezone(timedelta(hours=9))
    ) + timedelta(seconds=1)
    broker_payload = {"group_id": plan.group_id, "positions": [(x.instrument_id, str(x.signed_quantity)) for x in broker_positions]}
    ledger_payload = {"group_id": plan.group_id, "positions": [(x.instrument_id, str(x.signed_quantity)) for x in ledger_positions],
                      "execution_events": [(x.execution_id, x.fingerprint) for x in execution_events]}
    digest = lambda value: sha256(json.dumps(value, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    checkpoint = tmp_path / "s4-mini-single-lot-u19.sqlite3"
    coordinator = ValidationOnlyTrack2U19RecoveryCoordinator(SqliteTrack2U19RecoveryStore(checkpoint))
    first_decision = coordinator.recover(
        group_id=plan.group_id,
        broker_snapshot=U19BrokerPositionSnapshot(
            group_id=plan.group_id, snapshot_id="S4-U19-BROKER-INITIAL", as_of=as_of,
            source="VALIDATION_ONLY:BROKER_EXCHANGE", positions=broker_positions,
            complete=True, capability_verified=True, payload_sha256=digest(broker_payload),
        ),
        ledger_snapshot=U19ExecutionLedgerSnapshot(
            group_id=plan.group_id, snapshot_id="S4-U19-LEDGER-INITIAL", as_of=as_of,
            source="VALIDATION_ONLY:EXECUTION_LEDGER", positions=ledger_positions,
            complete=True, payload_sha256=digest(ledger_payload), execution_events=execution_events,
        ),
    )
    assert first_decision.restore_allowed is True
    assert first_decision.new_entry_enabled is False and first_decision.order_submission_enabled is False
    persisted = SqliteTrack2U19RecoveryStore(checkpoint).load_latest(plan.group_id)
    assert persisted is not None and len(persisted["execution_events"]) == 1
    before_lots = bridge.position_lot_store.history()
    before_fees = bridge.fee_ledger.snapshot(run_id=bridge.run_id)
    reopened = ValidationOnlyTrack2U19RecoveryCoordinator(SqliteTrack2U19RecoveryStore(checkpoint)).recover(
        group_id=plan.group_id,
        broker_snapshot=U19BrokerPositionSnapshot(
            group_id=plan.group_id, snapshot_id="S4-U19-BROKER-REOPEN", as_of=as_of + timedelta(seconds=1),
            source="VALIDATION_ONLY:BROKER_EXCHANGE", positions=broker_positions,
            complete=True, capability_verified=True, payload_sha256=digest(broker_payload),
        ),
        ledger_snapshot=U19ExecutionLedgerSnapshot(
            group_id=plan.group_id, snapshot_id="S4-U19-LEDGER-REOPEN", as_of=as_of + timedelta(seconds=1),
            source="VALIDATION_ONLY:EXECUTION_LEDGER", positions=ledger_positions, complete=True,
            payload_sha256=digest(ledger_payload), execution_events=execution_events + execution_events,
        ),
    )
    assert reopened.restore_allowed is True and len(reopened.execution_events) == 1
    assert bridge.position_lot_store.history() == before_lots
    assert bridge.fee_ledger.snapshot(run_id=bridge.run_id) == before_fees

    close_plan = bridge.build_close_plan_from_open_lots(
        strategy_id="track4_gamma_scalping", purpose="S4_VALIDATION_SINGLE_LOT_CLOSE", asset_type="FUTURES",
    )
    assert len(close_plan.legs) == 1 and close_plan.legs[0].quantity == 1
    assert close_plan.legs[0].side == "BUY"
    closed = bridge.execute(close_plan)
    assert closed.filled_legs == 1 and closed.group_complete is True and closed.position_flat is True
    assert bridge.position_lot_store.open_lots() == ()
    assert identity.instrument_id not in vssf.account.positions

@pytest.mark.parametrize(
    ("freshness_status", "symbol_mismatch"),
    [
        (FreshnessStatus.STALE, False),
        (FreshnessStatus.UNKNOWN, False),
        (FreshnessStatus.CAPABILITY_CONFLICT, False),
        (FreshnessStatus.FRESH, True),
    ],
)
def test_track4_mini_futures_rejects_stale_unknown_conflicting_or_mismatched_freshness_before_route(
    freshness_status, symbol_mismatch
) -> None:
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-MINI-FRESHNESS-FAULT")
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="FUTURES",
        requested_price=None,
        side="SELL",
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="SELL"),
        qty=1,
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    identity = plan.legs[0].instrument_identity
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    bridge.bundle.market._futures_price = Decimal("1000")
    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)
    observed_at = datetime.fromisoformat(tick.timestamp)

    def fault_freshness(_plan, _leg, _identity, command):
        return FreshnessVerdict(
            status=freshness_status,
            reason=f"S4_SYNTHETIC_FRESHNESS_{freshness_status.value}",
            policy_version="S4-MINI-FRESHNESS-FAULT-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=(
                "SYNTHETIC_CONTRACT:INTENTIONALLY_MISMATCHED"
                if symbol_mismatch else command.broker_symbol
            ),
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{freshness_status.value}|{command.instrument_id}|{symbol_mismatch}".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = fault_freshness
    before_commands = vssf.metrics["order_commands"]
    result = bridge.execute(plan)

    assert result.routed_legs == 0
    assert result.filled_legs == 0
    assert result.reports[0].status == "REJECTED"
    assert "MARKET_DATA_FRESHNESS" in (result.reports[0].rejected_reason or "")
    assert vssf.metrics["order_commands"] == before_commands == 0
    assert bridge.position_lot_store.open_lots() == ()
    assert identity.instrument_id not in vssf.account.positions


def test_track4_mini_futures_rejects_missing_freshness_verdict_before_route() -> None:
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-MINI-MISSING-FRESHNESS")
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="FUTURES",
        requested_price=None,
        side="SELL",
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="SELL"),
        qty=1,
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    identity = plan.legs[0].instrument_identity
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    bridge.bundle.market._futures_price = Decimal("1000")
    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)
    bridge.freshness_verdict_provider = None
    result = bridge.execute(plan)
    assert result.routed_legs == 0
    assert result.filled_legs == 0
    assert result.reports[0].status == "REJECTED"
    assert result.reports[0].rejected_reason == "MARKET_DATA_FRESHNESS_VERDICT_REQUIRED"
    assert vssf.metrics["order_commands"] == 0
    assert bridge.position_lot_store.open_lots() == ()
    assert identity.instrument_id not in vssf.account.positions

@pytest.mark.parametrize(
    ("free_margin", "used_margin", "max_position", "max_daily_loss", "realized_pnl", "unrealized_pnl", "expected_rejection"),
    [
        (Decimal("49999999"), Decimal("0"), 100, Decimal("10000000"), Decimal("0"), Decimal("0"), "INSUFFICIENT_FREE_MARGIN"),
        (Decimal("50000000"), Decimal("0"), 100, Decimal("10000000"), Decimal("0"), Decimal("0"), None),
        (Decimal("250000000"), Decimal("450000000"), 100, Decimal("10000000"), Decimal("0"), Decimal("0"), None),
        (Decimal("250000000"), Decimal("450000001"), 100, Decimal("10000000"), Decimal("0"), Decimal("0"), "MAX_MARGIN_UTILIZATION"),
        (Decimal("250000000"), Decimal("0"), 1, Decimal("10000000"), Decimal("0"), Decimal("0"), None),
        (Decimal("250000000"), Decimal("0"), 100, Decimal("1000"), Decimal("-999"), Decimal("0"), None),
        (Decimal("250000000"), Decimal("0"), 100, Decimal("1000"), Decimal("-1000"), Decimal("0"), "MAX_DAILY_LOSS"),
        (Decimal("250000000"), Decimal("0"), 100, Decimal("1000"), Decimal("0"), Decimal("-1000"), None),
        (Decimal("250000000"), Decimal("0"), 100, Decimal("1000"), Decimal("0"), Decimal("-1001"), None),
    ],
    ids=(
        "one-krw-below-required-margin",
        "exact-required-margin-boundary",
        "exact-configured-utilization-boundary",
        "one-krw-over-configured-utilization-boundary",
        "exact-synthetic-position-limit-boundary",
        "one-krw-below-synthetic-daily-loss-cap",
        "exact-synthetic-daily-loss-cap-boundary",
        "unrealized-loss-at-synthetic-daily-loss-cap-not-in-realized-preflight",
        "unrealized-loss-over-synthetic-daily-loss-cap-not-in-realized-preflight",
    ),
)
def test_track4_mini_futures_risk_preflight_boundaries(
    free_margin: Decimal, used_margin: Decimal, max_position: int,
    max_daily_loss: Decimal, realized_pnl: Decimal, unrealized_pnl: Decimal,
    expected_rejection: str | None,
) -> None:
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-MINI-MARGIN-PREFLIGHT-FAULT")
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="FUTURES",
        requested_price=None,
        side="SELL",
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="SELL"),
        qty=1,
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    identity = plan.legs[0].instrument_identity
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    bridge.bundle.market._futures_price = Decimal("1000")
    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)
    vssf.account.free_margin = free_margin
    vssf.account.used_margin = used_margin
    vssf.account.realized_pnl = realized_pnl
    vssf.account.unrealized_pnl = unrealized_pnl
    risk_engine = bridge.risk_gate.engine
    risk_config = type(risk_engine.config)(
        max_position_per_instrument=max_position,
        max_daily_loss_krw=max_daily_loss,
    )
    bridge.risk_gate.engine = type(risk_engine)(risk_config, margin_engine=risk_engine.margin_engine)
    observed_at = datetime.fromisoformat(tick.timestamp)

    def fresh_synthetic_evidence(_plan, _leg, _identity, command):
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="S4_SYNTHETIC_FRESHNESS_PASS",
            policy_version="S4-MINI-MARGIN-FAULT-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{command.instrument_id}|MARGIN".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = fresh_synthetic_evidence
    result = bridge.execute(plan)

    if expected_rejection is not None:
        assert result.routed_legs == 0
        assert result.filled_legs == 0
        assert result.reports[0].status == "REJECTED"
        rejection_text = (result.reports[0].rejected_reason or "").upper()
        if expected_rejection == "EXCEEDED_INSTRUMENT_LIMIT":
            assert "EXCEEDED_INSTRUMENT_LIMIT" in rejection_text
        elif expected_rejection == "MAX_MARGIN_UTILIZATION":
            assert "MARGIN_UTILIZATION" in rejection_text
        elif expected_rejection == "MAX_DAILY_LOSS":
            assert "MAX_DAILY_LOSS" in rejection_text
        else:
            assert expected_rejection in rejection_text
        assert vssf.metrics["order_commands"] == 0
        assert bridge.position_lot_store.open_lots() == ()
        assert identity.instrument_id not in vssf.account.positions
    else:
        assert result.routed_legs == 1
        assert result.filled_legs == 1
        assert result.reports[0].status == "FILLED"
        assert result.reports[0].filled_quantity == 1
        assert vssf.metrics["order_commands"] == 1
        assert sum(lot.remaining_quantity for lot in bridge.position_lot_store.open_lots()) == 1
        assert int(vssf.account.positions[identity.instrument_id]["qty"]) == 1


def test_track4_close_plan_scopes_open_lots_to_one_group_and_aggregates_actual_quantity() -> None:
    identity = FuturesInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S4-MINI-CLOSE",
        symbol="SYNTHETIC_KOSPI200",
        product_type=FuturesProductType.MINI,
        contract_multiplier=Decimal("50000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )

    def lot(*, run_id, strategy_id, group_id, quantity, side="SELL"):
        return SimpleNamespace(
            run_id=run_id, strategy_id=strategy_id, group_id=group_id,
            remaining_quantity=quantity, instrument_identity=identity,
            instrument_id=identity.instrument_id, position_role="NONE", side=side,
        )

    lots = [
        lot(run_id="S4-CLOSE-GROUP-SCOPE", strategy_id="track4_gamma_scalping",
            group_id="S4-GROUP-A", quantity=2),
        lot(run_id="S4-CLOSE-GROUP-SCOPE", strategy_id="track4_gamma_scalping",
            group_id="S4-GROUP-A", quantity=3),
        lot(run_id="OTHER-RUN", strategy_id="track4_gamma_scalping",
            group_id="OTHER-RUN-GROUP", quantity=100),
        lot(run_id="S4-CLOSE-GROUP-SCOPE", strategy_id="other_strategy",
            group_id="OTHER-STRATEGY-GROUP", quantity=100),
    ]
    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "S4-CLOSE-GROUP-SCOPE"
    bridge.position_lot_store = SimpleNamespace(open_lots=lambda: tuple(lots))

    plan = bridge.build_close_plan_from_open_lots(
        strategy_id="track4_gamma_scalping",
        purpose="S4_VALIDATION_CLOSE_GROUP_SCOPE",
        asset_type="FUTURES",
    )
    assert plan.group_id == "S4-GROUP-A"
    assert len(plan.legs) == 1
    assert plan.legs[0].side == "BUY"
    assert plan.legs[0].quantity == 5

    lots.append(lot(
        run_id="S4-CLOSE-GROUP-SCOPE", strategy_id="track4_gamma_scalping",
        group_id="S4-GROUP-B", quantity=1,
    ))
    with pytest.raises(ValueError, match="AMBIGUOUS_OPEN_POSITION_GROUPS"):
        bridge.build_close_plan_from_open_lots(
            strategy_id="track4_gamma_scalping",
            purpose="S4_VALIDATION_CLOSE_AMBIGUOUS_GROUPS",
            asset_type="FUTURES",
        )


def test_track4_option_proposal_rejects_unapproved_execution_tag():
    """Only the explicitly approved Stage 11 S4 option lifecycle tags are routable."""
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-SYNTHETIC-OPTION-ROUTE-BOUNDARY")
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1,
        asset_type="OPTION",
        requested_price=Decimal("100"),
        side="BUY",
        track_id="track4_gamma_scalping",
        tag_id="S4_SYNTHETIC_OPTION_ENTRY_PROBE",
        option_type="CALL",
        strike=Decimal("500"),
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="BUY"),
        qty=1,
        tag_id=proposal.tag_id,
        track_id="track4_gamma_scalping",
    )

    with pytest.raises(ValueError, match="S4_OPTION_EXECUTION_TAG_UNSUPPORTED"):
        loop.multi_leg_plan_resolver(evaluation, canonical)
    assert loop.multi_leg_bridge.position_lot_store.open_lots() == ()


def test_track4_stage11_approved_option_entry_plan_uses_authoritative_synthetic_straddle_pair():
    loop = _loop(("track4_gamma_scalping", "1.0"), "S4-STAGE11-OPTION-ENTRY-PLAN")
    master = loop.standard_runtime_input_provider.option_master
    expiry = "20261210"
    strike = Decimal("350")
    for option_type in ("CALL", "PUT"):
        master.register_contract_identity(KisOptionContractIdentity(
            shrn_iscd=f"SYNTHETIC_CONTRACT:S4-{option_type}-350-{expiry}",
            stnd_iscd=None,
            expiry=expiry,
            option_type=option_type,
            strike=strike,
            info_type="SYNTHETIC",
            contract_multiplier=Decimal("250000"),
        ))
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:49+09:00",
        expiry=expiry,
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=1, asset_type="OPTION", requested_price=None, side="BUY",
        track_id="track4_gamma_scalping", tag_id="S4_OPTION_ENTRY",
        option_type="CALL", strike=strike,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
            input=SimpleNamespace(payload=SimpleNamespace(option_expiry=expiry)),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        side=SimpleNamespace(value="BUY"), qty=1,
        tag_id="S4_OPTION_ENTRY", track_id="track4_gamma_scalping",
        symbol=f"SYNTHETIC_CONTRACT:S4-CALL-350-{expiry}",
    )

    plan = loop.multi_leg_plan_resolver(evaluation, canonical)

    assert plan is not None
    assert plan.purpose == "S4_OPTION_ENTRY"
    assert plan.group_id == "S4-STAGE11-OPTION-ENTRY-PLAN-track4_gamma_scalping-FUTURES-HEDGE"
    assert {(leg.option_type, leg.side, leg.quantity) for leg in plan.legs} == {
        ("CALL", "BUY", 1), ("PUT", "BUY", 1),
    }
    assert {leg.instrument_identity.option_type for leg in plan.legs} == {"CALL", "PUT"}
    assert all(leg.instrument_identity.identity_source == "SYNTHETIC:DERIVED_SCENARIO" for leg in plan.legs)
    assert len({leg.instrument_identity.contract_multiplier for leg in plan.legs}) == 1


def test_track4_strategy_emits_futures_hedge_without_owned_option_lot_evidence() -> None:
    strategy = Track4GammaScalping(enabled=True, capital_gate_min=Decimal("1"), risk_limits_available=True)
    data = Track4MarketInput(
        observed_at=datetime(2026, 11, 23, 9, 0, tzinfo=timezone(timedelta(hours=9))),
        current_price=Decimal("350"),
        active_vol=Decimal("0.20"),
        base_vol=Decimal("0.20"),
        time_str="09:00",
        current_delta=Decimal("0.8"),
        current_gamma=Decimal("0.1"),
        current_pnl=Decimal("0"),
        current_equity=Decimal("1000000"),
        price_history=(Decimal("350"), Decimal("351")),
        max_hedge_qty=1,
    )

    basecamp = strategy.evaluate_basecamp(
        data, active_vol=Decimal("0.10"), base_vol=Decimal("0.20")
    )
    assert len(basecamp) == 1
    assert basecamp[0].kind == "NON_EXECUTION"
    assert basecamp[0].execution_proposal is None
    assert basecamp[0].non_execution_event is not None

    # Track4MarketInput carries aggregate Greek values but no owned option lots,
    # Option Master identity, or fill lineage. This helper still emits a Futures
    # proposal; this is a validation finding, not an approved operating contract.
    hedge = strategy.evaluate_delta_hedge(
        data,
        delta=Decimal("0.8"),
        deadband=Decimal("0.1"),
        equity=Decimal("1000000"),
        max_hedge_qty=1,
        actual_hedge_qty=0,
        pending_hedge_qty=0,
    )
    assert len(hedge) == 1
    assert hedge[0].execution_proposal is not None
    assert hedge[0].execution_proposal.asset_type == "FUTURES"
    assert hedge[0].execution_proposal.proposed_quantity > 0

def test_s4_repeated_same_hedge_intent_reuses_bridge_client_order_id_across_ticks() -> None:
    """Characterize the existing Bridge ID scope; do not infer retry/attempt policy."""
    import json
    from pathlib import Path

    fixture_path = (
        Path(__file__).resolve().parents[2]
        / "fixtures"
        / "track4"
        / "synthetic_s4_repeated_hedge_intent_client_order_id_reuse_v1.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]

    loop = _loop(
        (scenario["strategy_id"], "1.0"),
        scenario["run_id"],
    )
    bridge = loop.multi_leg_bridge
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    bridge.bundle.market._futures_price = Decimal("1000")

    def build_request(timestamp: str):
        tick = SimpleNamespace(
            underlying_symbol="SYNTHETIC_KOSPI200",
            symbol="SYNTHETIC_KOSPI200",
            instrument_id="SYNTHETIC_KOSPI200",
            timestamp=timestamp,
        )
        proposal = StrategyExecutionProposal(
            proposed_quantity=int(scenario["quantity"]),
            asset_type="FUTURES",
            requested_price=None,
            side=scenario["side"],
            track_id=scenario["strategy_id"],
            tag_id=scenario["tag_id"],
            option_type=None,
            strike=None,
        )
        evaluation = SimpleNamespace(
            context=SimpleNamespace(
                strategy_id=scenario["strategy_id"],
                market_state=SimpleNamespace(ticks={"synthetic": tick}),
            ),
            result=SimpleNamespace(execution_proposal=proposal),
        )
        canonical = SimpleNamespace(
            side=SimpleNamespace(value=scenario["side"]),
            qty=int(scenario["quantity"]),
            tag_id=scenario["tag_id"],
            track_id=scenario["strategy_id"],
        )
        return tick, loop.multi_leg_plan_resolver(evaluation, canonical)

    first_tick, first_plan = build_request(scenario["first_tick_timestamp"])
    second_tick, second_plan = build_request(scenario["second_tick_timestamp"])
    assert first_plan is not None and second_plan is not None
    assert first_plan.group_id == second_plan.group_id == (
        f'{scenario["run_id"]}-{scenario["strategy_id"]}-FUTURES-HEDGE'
    )
    assert first_plan.legs[0].leg_id == second_plan.legs[0].leg_id == "futures-gamma_rebalance"
    assert first_plan.attempt_id is None
    assert second_plan.attempt_id is None

    identity = first_plan.legs[0].instrument_identity
    assert identity is not None
    assert identity.product_type is FuturesProductType.MINI
    assert identity.contract_multiplier == Decimal(scenario["contract_multiplier"])
    assert identity.identity_source == scenario["identity_source"]
    assert second_plan.legs[0].instrument_identity == identity

    vssf.order_book.update_bid_ask(1000, 1000, identity.instrument_id)

    def freshness(_plan, _leg, resolved_identity, command):
        observed_at = datetime.fromisoformat(first_tick.timestamp)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="S4_SYNTHETIC_REPEATED_HEDGE_INTENT",
            policy_version="S4-REPEATED-HEDGE-INTENT-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{resolved_identity.instrument_id}|S4-REPEAT".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness
    first = bridge.execute(first_plan)
    assert first.group_complete is True
    assert first.reports[0].status == "FILLED"
    first_report = first.reports[0]
    first_client_order_id = first_report.client_order_id
    assert first_report.group_id == first_plan.group_id
    assert first_report.leg_id == first_plan.legs[0].leg_id

    # The second tick differs, but the plan's stable fields and Bridge ID inputs do not.
    assert first_tick.timestamp != second_tick.timestamp
    before_second_submission = vssf.metrics["order_commands"]
    second = bridge.execute(second_plan)

    assert second.reports[0].client_order_id == first_client_order_id
    assert second.reports[0].execution_id == first_report.execution_id
    assert second.reports[0].status == "FILLED"
    assert vssf.metrics["order_commands"] == before_second_submission == 1
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert sum(lot.remaining_quantity for lot in bridge.position_lot_store.open_lots()) == int(scenario["quantity"])
    assert vssf.account.positions[identity.instrument_id]["qty"] == int(scenario["quantity"])
    assert fixture["expected_observations"]["same_intent_at_distinct_ticks_reuses_client_order_id"] is True
    assert fixture["expected_observations"]["no_attempt_identity_or_retry_policy_is_inferred"] is True

    # A caller-supplied non-empty attempt_id participates in the Bridge ID digest.
    # This pure probe does not execute another order or define who owns the ID.

    first_explicit_attempt = replace(
        first_plan, attempt_id=scenario["first_explicit_attempt_id"]
    )
    same_explicit_attempt_next_tick = replace(
        second_plan, attempt_id=scenario["first_explicit_attempt_id"]
    )
    second_explicit_attempt = replace(
        second_plan, attempt_id=scenario["second_explicit_attempt_id"]
    )
    first_attempt_id = bridge._client_order_id(
        first_explicit_attempt, first_explicit_attempt.legs[0], identity
    )
    same_attempt_next_tick_id = bridge._client_order_id(
        same_explicit_attempt_next_tick,
        same_explicit_attempt_next_tick.legs[0],
        identity,
    )
    second_attempt_id = bridge._client_order_id(
        second_explicit_attempt, second_explicit_attempt.legs[0], identity
    )
    assert first_attempt_id == same_attempt_next_tick_id
    assert first_attempt_id != first_client_order_id
    assert second_attempt_id != first_attempt_id
    assert vssf.metrics["order_commands"] == 1
    assert fixture["expected_observations"][
        "same_attempt_id_preserves_bridge_client_order_id_across_ticks"
    ] is True
    assert fixture["expected_observations"][
        "distinct_nonempty_attempt_ids_change_bridge_client_order_id"
    ] is True
    assert fixture["expected_observations"][
        "attempt_id_probe_is_pure_and_does_not_submit_orders"
    ] is True



def test_track4_filled_report_bridge_projection_failure_ack_boundary(monkeypatch) -> None:
    import json
    from pathlib import Path

    from environments.virtual.position.virtual_position_fill_adapter import VirtualPositionFillAdapter

    fixture_path = (
        Path(__file__).resolve().parents[2]
        / "fixtures" / "track4"
        / "synthetic_s4_bridge_projection_failure_ack_boundary_v1.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]

    loop = _loop(("track4_gamma_scalping", "1.0"), scenario["run_id"])
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp=scenario["timestamp"],
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=int(scenario["quantity"]),
        asset_type="FUTURES",
        requested_price=None,
        side=scenario["side"],
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        signal_id="SIG-1-track4_gamma_scalping-1",
        side=SimpleNamespace(value=scenario["side"]),
        qty=int(scenario["quantity"]),
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    assert plan.attempt_id is None
    assert plan.group_id == f"{bridge.run_id}-track4_gamma_scalping-FUTURES-HEDGE"

    # Runtime signal identity changes with tick sequence, but the current S4
    # resolver does not propagate it into attempt_id or the stable hedge group.
    next_tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:50+09:00",
    )
    next_evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": next_tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    next_canonical = SimpleNamespace(
        signal_id="SIG-2-track4_gamma_scalping-1",
        side=SimpleNamespace(value=scenario["side"]),
        qty=int(scenario["quantity"]),
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    next_plan = loop.multi_leg_plan_resolver(next_evaluation, next_canonical)
    assert next_plan is not None
    assert next_plan.attempt_id is None
    assert next_plan.group_id == plan.group_id
    identity = plan.legs[0].instrument_identity
    assert identity.product_type is FuturesProductType.MINI
    assert identity.contract_multiplier == Decimal(50000)

    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    price = Decimal(str(scenario["price"]))
    bridge.bundle.market._futures_price = price
    vssf.order_book.update_bid_ask(float(price), float(price), identity.instrument_id)

    def freshness(_plan, _leg, resolved_identity, command):
        observed_at = datetime.fromisoformat(scenario["timestamp"])
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="S4_SYNTHETIC_DERIVED_SCENARIO",
            policy_version="S4-BRIDGE-PROJECTION-ACK-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{resolved_identity.instrument_id}|ACK-BOUNDARY".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness
    callbacks = []
    bridge.execution_result_callback = lambda received_plan, result: callbacks.append(
        (received_plan, result)
    )

    def fail_bridge_aggregate_projection(_adapter, _command, _report):
        raise RuntimeError("S4_SYNTHETIC_BRIDGE_AGGREGATE_PROJECTION_FAILURE")

    monkeypatch.setattr(VirtualPositionFillAdapter, "apply", fail_bridge_aggregate_projection)
    with pytest.raises(RuntimeError, match="S4_SYNTHETIC_BRIDGE_AGGREGATE_PROJECTION_FAILURE"):
        bridge.execute(plan)

    client_order_id = bridge._client_order_id(plan, plan.legs[0], identity)
    broker_report = bridge.ack.broker.query(client_order_id)
    assert broker_report is not None
    assert broker_report.status == "FILLED"
    assert broker_report.execution_id

    # The VSSF account execution precedes Bridge processing, but the Bridge
    # rollback boundary preserves its own stores when aggregate construction fails.
    account_position = vssf.account.positions[identity.instrument_id]
    assert int(account_position["qty"]) == int(scenario["quantity"])
    assert str(account_position["side"]).upper() == scenario["side"]
    assert bridge.position_lot_store.history() == ()
    assert bridge.position_lot_store.open_lots() == ()
    assert bridge.fee_ledger.snapshot(run_id=bridge.run_id) == ()

    # The FILLED report was removed from pending before projection. The normal
    # callback/group publication and Bridge identity indexes were not reached.
    assert client_order_id not in bridge.pending_legs
    assert client_order_id not in bridge._pending_attempt_ids
    assert bridge.groups.get(plan.group_id) is None
    assert broker_report.execution_id not in bridge._applied_execution_fingerprints
    assert broker_report.execution_id not in bridge.execution_legs
    assert broker_report.execution_id not in bridge.provenance
    assert callbacks == []

    # A deliberate same-process whole-bridge re-entry is different from an
    # automatic retry owner. The VSSF duplicate submit raises after observing
    # zero remaining quantity; _AckAdapter then queries the prior FILLED report.
    # The Bridge observes the already-published fill without creating another.
    executions_before = vssf.metrics["executions_issued"]
    monkeypatch.undo()
    replay_result = bridge.execute(plan)

    assert replay_result.filled_legs == int(scenario["quantity"])
    assert replay_result.group_complete is True
    assert vssf.metrics["executions_issued"] == executions_before == 1
    assert int(vssf.account.positions[identity.instrument_id]["qty"]) == int(scenario["quantity"])
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=bridge.run_id)) == 1
    assert broker_report.execution_id in bridge._applied_execution_fingerprints
    assert broker_report.execution_id in bridge.execution_legs
    assert broker_report.execution_id in bridge.provenance
    assert len(callbacks) == 1




def test_track4_bridge_callback_exception_reentry_preserves_projection_and_redelivers_callback() -> None:
    import json
    from pathlib import Path

    fixture_path = (
        Path(__file__).resolve().parents[2]
        / "fixtures" / "track4"
        / "synthetic_s4_bridge_callback_delivery_failure_v1.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]

    loop = _loop(("track4_gamma_scalping", "1.0"), scenario["run_id"])
    bridge = loop.multi_leg_bridge
    tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp=scenario["timestamp"],
    )
    proposal = StrategyExecutionProposal(
        proposed_quantity=int(scenario["quantity"]),
        asset_type="FUTURES",
        requested_price=None,
        side=scenario["side"],
        track_id="track4_gamma_scalping",
        tag_id="GAMMA_REBALANCE",
        option_type=None,
        strike=None,
    )
    evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    canonical = SimpleNamespace(
        signal_id="SIG-1-track4_gamma_scalping-1",
        side=SimpleNamespace(value=scenario["side"]),
        qty=int(scenario["quantity"]),
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    plan = loop.multi_leg_plan_resolver(evaluation, canonical)
    assert plan is not None
    assert plan.attempt_id is None
    assert plan.group_id == f"{bridge.run_id}-track4_gamma_scalping-FUTURES-HEDGE"

    # Runtime signal identity changes with tick sequence, but the current S4
    # resolver does not propagate it into attempt_id or the stable hedge group.
    next_tick = SimpleNamespace(
        underlying_symbol="SYNTHETIC_KOSPI200",
        symbol="SYNTHETIC_KOSPI200",
        instrument_id="SYNTHETIC_KOSPI200",
        timestamp="2026-10-08T09:00:50+09:00",
    )
    next_evaluation = SimpleNamespace(
        context=SimpleNamespace(
            strategy_id="track4_gamma_scalping",
            market_state=SimpleNamespace(ticks={"synthetic": next_tick}),
        ),
        result=SimpleNamespace(execution_proposal=proposal),
    )
    next_canonical = SimpleNamespace(
        signal_id="SIG-2-track4_gamma_scalping-1",
        side=SimpleNamespace(value=scenario["side"]),
        qty=int(scenario["quantity"]),
        tag_id="GAMMA_REBALANCE",
        track_id="track4_gamma_scalping",
    )
    next_plan = loop.multi_leg_plan_resolver(next_evaluation, next_canonical)
    assert next_plan is not None
    assert next_plan.attempt_id is None
    assert next_plan.group_id == plan.group_id
    identity = plan.legs[0].instrument_identity
    assert identity.product_type is FuturesProductType.MINI
    assert identity.contract_multiplier == Decimal(50000)

    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    price = Decimal(str(scenario["price"]))
    bridge.bundle.market._futures_price = price
    vssf.order_book.update_bid_ask(float(price), float(price), identity.instrument_id)

    def freshness(_plan, _leg, resolved_identity, command):
        observed_at = datetime.fromisoformat(scenario["timestamp"])
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="S4_SYNTHETIC_DERIVED_SCENARIO",
            policy_version="S4-BRIDGE-PROJECTION-ACK-v1",
            source="SYNTHETIC:DERIVED_SCENARIO",
            tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{resolved_identity.instrument_id}|ACK-BOUNDARY".encode()
            ).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness
    callbacks = []
    def fail_first_callback(received_plan, result):
        callbacks.append((received_plan, result))
        if len(callbacks) == 1:
            raise RuntimeError("S4_SYNTHETIC_CALLBACK_DELIVERY_FAILURE")
    bridge.execution_result_callback = fail_first_callback

    with pytest.raises(RuntimeError, match="S4_SYNTHETIC_CALLBACK_DELIVERY_FAILURE"):
        bridge.execute(plan)

    client_order_id = bridge._client_order_id(plan, plan.legs[0], identity)
    broker_report = bridge.ack.broker.query(client_order_id)
    assert broker_report is not None
    assert broker_report.status == "FILLED"
    assert broker_report.execution_id

    # The VSSF account execution precedes Bridge processing, but the Bridge
    # rollback boundary preserves its own stores when aggregate construction fails.
    account_position = vssf.account.positions[identity.instrument_id]
    assert int(account_position["qty"]) == int(scenario["quantity"])
    assert str(account_position["side"]).upper() == scenario["side"]
    # The callback exception happens after all Bridge-local projections and group
    # snapshot publication. The order is no longer pending, but callback delivery
    # has not been acknowledged by a durable receipt/outbox.
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=bridge.run_id)) == 1
    assert client_order_id not in bridge.pending_legs
    assert client_order_id not in bridge._pending_attempt_ids
    assert bridge.groups.get(plan.group_id)
    assert broker_report.execution_id in bridge._applied_execution_fingerprints
    assert broker_report.execution_id in bridge.execution_legs
    assert broker_report.execution_id in bridge.provenance
    assert len(callbacks) == 1

    # A deliberate same-process whole-bridge re-entry is different from an
    # automatic retry owner. The VSSF duplicate submit raises after observing
    # zero remaining quantity; _AckAdapter then queries the prior FILLED report.
    # The Bridge observes the already-published fill without creating another.
    executions_before = vssf.metrics["executions_issued"]
    replay_result = bridge.execute(plan)

    # filled_legs counts fills newly processed in this invocation; the prior
    # FILLED report remains visible and the completed group is not counted twice.
    assert replay_result.filled_legs == 0
    assert replay_result.group_complete is True
    assert any(
        report.execution_id == broker_report.execution_id
        and report.filled_quantity == int(scenario["quantity"])
        for report in replay_result.reports
    )
    assert vssf.metrics["executions_issued"] == executions_before == 1
    assert int(vssf.account.positions[identity.instrument_id]["qty"]) == int(scenario["quantity"])
    assert len(bridge.position_lot_store.open_lots()) == 1
    assert len(bridge.fee_ledger.snapshot(run_id=bridge.run_id)) == 1
    assert broker_report.execution_id in bridge._applied_execution_fingerprints
    assert broker_report.execution_id in bridge.execution_legs
    assert broker_report.execution_id in bridge.provenance
    assert len(callbacks) == 2
    assert callbacks[-1][1].group_complete is True
    assert callbacks[-1][1].filled_legs == 0



def test_s4_same_run_restart_reuses_client_order_id_without_restored_vssf_report() -> None:
    import json
    from pathlib import Path

    fixture_path = (
        Path(__file__).resolve().parents[2]
        / "fixtures" / "track4"
        / "synthetic_s4_same_run_restart_order_identity_v1.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert fixture["validation_only"] is True
    assert fixture["runtime_use"] == "PROHIBITED_OUTSIDE_VALIDATION"
    scenario = fixture["scenario"]

    def build_plan(timestamp: str):
        loop = _loop(
            ("track4_gamma_scalping", "1.0"),
            scenario["same_run_id"],
        )
        tick = SimpleNamespace(
            underlying_symbol="SYNTHETIC_KOSPI200",
            symbol="SYNTHETIC_KOSPI200",
            instrument_id="SYNTHETIC_KOSPI200",
            timestamp=timestamp,
        )
        proposal = StrategyExecutionProposal(
            proposed_quantity=int(scenario["quantity"]),
            asset_type="FUTURES",
            requested_price=None,
            side=scenario["side"],
            track_id="track4_gamma_scalping",
            tag_id="GAMMA_REBALANCE",
            option_type=None,
            strike=None,
        )
        evaluation = SimpleNamespace(
            context=SimpleNamespace(
                strategy_id="track4_gamma_scalping",
                market_state=SimpleNamespace(ticks={"synthetic": tick}),
            ),
            result=SimpleNamespace(execution_proposal=proposal),
        )
        canonical = SimpleNamespace(
            signal_id=f"SIG-{timestamp}-track4_gamma_scalping-1",
            side=SimpleNamespace(value=scenario["side"]),
            qty=int(scenario["quantity"]),
            tag_id="GAMMA_REBALANCE",
            track_id="track4_gamma_scalping",
        )
        plan = loop.multi_leg_plan_resolver(evaluation, canonical)
        assert plan is not None
        assert plan.attempt_id is None
        return loop, plan

    first_loop, first_plan = build_plan(scenario["first_tick"])
    second_loop, second_plan = build_plan(scenario["restart_tick"])
    first_bridge = first_loop.multi_leg_bridge
    second_bridge = second_loop.multi_leg_bridge
    first_identity = first_plan.legs[0].instrument_identity
    second_identity = second_plan.legs[0].instrument_identity

    first_client_order_id = first_bridge._client_order_id(
        first_plan, first_plan.legs[0], first_identity
    )
    second_client_order_id = second_bridge._client_order_id(
        second_plan, second_plan.legs[0], second_identity
    )

    assert first_bridge.run_id == second_bridge.run_id == scenario["same_run_id"]
    assert first_plan.group_id == second_plan.group_id
    assert first_client_order_id == second_client_order_id

    first_vssf = first_bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    second_vssf = second_bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    assert first_vssf is not second_vssf
    assert first_vssf.query_order(first_client_order_id) is None
    assert second_vssf.query_order(second_client_order_id) is None
    assert first_vssf.execution_engine._seq == 0
    assert second_vssf.execution_engine._seq == 0
    assert first_vssf.execution_engine.reports == []
    assert second_vssf.execution_engine.reports == []



def test_s4_shared_runtime_natural_hedge_entry_and_deadband_close():
    from datetime import timedelta
    from contracts.position_provenance import PositionLotProvenance, PositionRole
    from contracts.types import CanonicalFuturesQuote, OptionInstrumentIdentity
    from environments.virtual.market.canonical import ReferenceCanonicalMarketTick

    run_id = "S4-SHARED-RUNTIME-NATURAL-ENTRY-CLOSE"
    loop = _loop((
        ("TRACK1_TAIL_DEFENSE", "1.0"),
        ("track4_gamma_scalping", "1.0"),
    ), run_id)
    sources = loop._s4_test_sources
    bridge = loop.multi_leg_bridge
    market = bridge.bundle.market
    vssf = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    strategy = loop.strategy_hub._orchestrator._registry.get("track4_gamma_scalping", "1.0")
    loop.standard_runtime_input_provider.track4_position_source.require_straddle_pair = False
    loop.standard_runtime_input_provider.track4_validation_only_straddle_greeks_provider = None
    loop.standard_runtime_input_provider.track4_option_entry_enabled = False
    assert loop.strategy_hub._orchestrator._registry.get("TRACK1_TAIL_DEFENSE", "1.2.0") is not None
    assert strategy.enabled is True
    assert strategy.capital_gate_min == Decimal("1")
    assert strategy.risk_limits_available is True

    option_id = "SYNTHETIC_CONTRACT:S4-CALL-350-20261210"
    option_identity = OptionInstrumentIdentity(
        instrument_id=option_id, symbol=option_id, expiry="20261210",
        option_type="CALL", strike=Decimal("350"),
        contract_multiplier=Decimal("250000"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    seed_at = datetime.fromisoformat("2026-12-23T09:00:00+09:00")
    bridge.position_lot_store.apply_execution(PositionLotProvenance(
        run_id=run_id, instrument_id=option_id, strategy_id="track4_gamma_scalping",
        group_id=f"{run_id}-SYNTHETIC-OWNED-OPTION", leg_id="synthetic-option-call",
        client_order_id="S4-SYNTHETIC-SEED-OPTION", execution_id="S4-SYNTHETIC-SEED-OPTION-FILL",
        side="BUY", opened_quantity=1, remaining_quantity=1, execution_timestamp=seed_at,
        instrument_identity=option_identity, contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO", position_role=PositionRole.NONE,
    ))
    market._futures_price = Decimal("352")
    vssf.order_book.update_bid_ask(10, 10, option_id)
    observed = {"at": datetime.fromisoformat("2026-12-23T09:00:00+09:00")}

    def freshness(_plan, _leg, resolved_identity, command):
        at = observed["at"]
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH, reason="S4_SYNTHETIC_DERIVED_SCENARIO",
            policy_version="A23-STAGE10-S4-SYNTHETIC-v1",
            source="SYNTHETIC:DERIVED_SCENARIO", tr_id="S4-SYNTHETIC-VIRTUAL",
            environment="VIRTUAL_VALIDATION_ONLY", instrument_id=command.instrument_id,
            symbol=command.broker_symbol, source_instant=at, received_at=at,
            evidence_sha256=sha256(f"{at.isoformat()}|{resolved_identity.instrument_id}|S4".encode()).hexdigest(),
        )

    bridge.freshness_verdict_provider = freshness
    market.begin_validation_only_replay_invocation("S4-SHARED-RUNTIME-NATURAL-001")
    ticks = (
        (1, "2026-12-23T09:00:01+09:00", 350.0, 10.0, 0.80),
        (2, "2026-12-23T09:00:02+09:00", 351.0, 10.1, 0.80),
        (3, "2026-12-23T09:00:03+09:00", 352.0, 10.2, 0.00),
        (4, "2026-12-23T09:00:04+09:00", 353.0, 10.3, 0.00),
    )
    for seq, timestamp, underlying, premium, delta in ticks:
        tick = ReferenceCanonicalMarketTick(
            timestamp=timestamp, underlying_price=underlying, underlying_symbol="SYNTHETIC_KOSPI200",
            strike_price=350.0, option_type="CALL", contract_multiplier=250000.0,
            bid_price=premium-0.05, ask_price=premium+0.05, last_price=premium,
            volume=100, seq_id=seq, expiry="20261210", symbol=option_id,
            instrument_id=option_id, delta=delta, gamma=0.01,
            validation_only=True, scenario_id="A23-STAGE10-S4", scenario_group_id="S4-GAMMA-HEDGE",
            scenario_regime="SYNTHETIC", dte_trading_days=10,
        )
        observed["at"] = datetime.fromisoformat(timestamp)
        market.publish_authoritative_futures_quote(CanonicalFuturesQuote(
            instrument_id="KOSPI200_FUTURES", observed_at=observed["at"],
            bid_price=Decimal("352"), ask_price=Decimal("352"),
            last_price=Decimal("352"), source="SYNTHETIC:DERIVED_SCENARIO",
        ))
        sources.set_tick(tick)
        market.publish_replay_tick(tick)
        for _client_id, (pending_plan, pending_leg, pending_command) in tuple(bridge.pending_legs.items()):
            pending_identity = pending_leg.instrument_identity
            if isinstance(pending_identity, FuturesInstrumentIdentity):
                quote_at = observed["at"] + timedelta(milliseconds=100)
                market.publish_authoritative_futures_quote(CanonicalFuturesQuote(
                    instrument_id=pending_identity.instrument_id, observed_at=quote_at,
                    bid_price=Decimal("352"), ask_price=Decimal("352"),
                    last_price=Decimal("352"), source="SYNTHETIC:DERIVED_SCENARIO",
                ))
                vssf.order_book.update_bid_ask(352, 352, pending_identity.instrument_id)
                for quote_key in (getattr(pending_command, "instrument_id", None), getattr(pending_command, "symbol", None)):
                    if quote_key:
                        vssf.order_book.update_bid_ask(352, 352, quote_key)
        bridge.process_pending_quotes()

    open_lots = bridge.position_lot_store.open_lots()
    futures_lots = tuple(lot for lot in open_lots if isinstance(lot.instrument_identity, FuturesInstrumentIdentity))
    option_lots = tuple(lot for lot in open_lots if isinstance(lot.instrument_identity, OptionInstrumentIdentity))
    assert len(futures_lots) == 0
    assert len(option_lots) == 1
    assert futures_lots == ()
    assert vssf.account.positions.get("SYNTHETIC_KOSPI200_FUTURES") is None
    assert strategy._exit_pending is False
    assert strategy.state.active_hedge_qty == 0
    filled_reports = tuple(
        report for group_reports in bridge.groups.values() for report in group_reports
        if report.status == "FILLED" and report.execution_id
    )
    assert len(filled_reports) == 2
    assert any(report.leg_id.startswith("futures-") for report in filled_reports)
    assert any(report.leg_id.startswith("close-") for report in filled_reports)
    assert all(report.filled_quantity == 1 for report in filled_reports)
    assert bridge.pending_legs == {}
    assert vssf.metrics["executions_issued"] == 2

    # The synthetic option lot is a pre-existing inventory precondition, not an S4 option-entry signal.
    bridge.position_lot_store.apply_execution(PositionLotProvenance(
        run_id=run_id, instrument_id=option_id, strategy_id="track4_gamma_scalping",
        group_id=f"{run_id}-SYNTHETIC-OWNED-OPTION", leg_id="synthetic-option-cleanup",
        client_order_id="S4-SYNTHETIC-SEED-CLEANUP", execution_id="S4-SYNTHETIC-SEED-CLEANUP-FILL",
        side="SELL", opened_quantity=1, remaining_quantity=1,
        execution_timestamp=datetime.fromisoformat("2026-12-23T09:00:05+09:00"),
        instrument_identity=option_identity, contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO", position_role=PositionRole.NONE,
    ))
    assert bridge.position_lot_store.open_lots() == ()
    assert vssf.account.positions == {}

