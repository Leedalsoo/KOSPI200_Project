from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest

from contracts.position_provenance import PositionLotProvenance, PositionRole
from contracts.types import OptionInstrumentIdentity
from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
from environments.high_speed.synthetic_portfolio_terminal_liquidation import (
    SyntheticPortfolioTerminalLiquidator,
    liquidate_strategy_expiry_snapshot,
    publish_s4_futures_quotes_for_batch,
)


def _lot(run_id: str, strategy_id: str, group_id: str, instrument_id: str, expiry: str = "20261119"):
    identity = OptionInstrumentIdentity(
        instrument_id=instrument_id,
        symbol=instrument_id,
        expiry=expiry,
        option_type="PUT",
        strike=Decimal("1135"),
        contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC_OPTION_MASTER",
    )
    return PositionLotProvenance(
        run_id=run_id,
        instrument_id=instrument_id,
        strategy_id=strategy_id,
        group_id=group_id,
        leg_id="put",
        client_order_id=f"{group_id}-ENTRY",
        execution_id=f"{group_id}-FILL",
        side="BUY",
        opened_quantity=1,
        remaining_quantity=1,
        execution_timestamp=datetime(2026, 11, 19, 9, 0, tzinfo=timezone.utc),
        instrument_identity=identity,
        contract_multiplier=Decimal("250000"),
        identity_source="SYNTHETIC_OPTION_MASTER",
        position_role=PositionRole.NONE,
    )


class _LotStore:
    def __init__(self, lots):
        self.lots = list(lots)

    def open_lots(self):
        return tuple(self.lots)


class _ExecutionOwner:
    def __init__(self):
        self.vssf_runtime = SimpleNamespace(account=SimpleNamespace(positions={}))

    def execute(self):
        return None


class _Bridge:
    def __init__(self, lots, *, make_progress=True):
        owner = _ExecutionOwner()
        self.bundle = SimpleNamespace(
            execution=SimpleNamespace(_authoritative_execute=owner.execute),
        )
        self.position_lot_store = _LotStore(lots)
        self.pending_legs = {}
        self.make_progress = make_progress
        self.close_calls = []
        self.groups = {}
        self.executed_plans = []

    def build_close_plan_from_open_lots(self, *, strategy_id, purpose, group_id):
        self.close_calls.append((strategy_id, purpose, group_id))
        return SimpleNamespace(group_id=group_id, purpose=purpose, legs=(object(),))

    def execute(self, plan, *, group_plan=None):
        self.executed_plans.append(plan)
        if self.make_progress:
            self.position_lot_store.lots = [lot for lot in self.position_lot_store.lots if lot.group_id != plan.group_id]
        report = SimpleNamespace(client_order_id=f"{plan.group_id}-{plan.attempt_id}")
        self.groups.setdefault(plan.group_id, []).append(report)
        return SimpleNamespace(group_id=plan.group_id, position_flat=self.make_progress)

    def process_pending_quotes(self):
        return ()


def test_terminal_liquidator_closes_each_strategy_group_independently():
    lots = (
        _lot("RUN", "S2", "G2", "I2"),
        _lot("RUN", "S2", "G1", "I1"),
        _lot("RUN", "S4", "G3", "I3"),
    )
    bridge = _Bridge(lots)

    results = SyntheticPortfolioTerminalLiquidator(bridge).liquidate()

    assert [(item.strategy_id, item.group_id, item.closed_quantity) for item in results] == [
        ("S2", "G1", 1), ("S2", "G2", 1), ("S4", "G3", 1),
    ]
    assert all(purpose == "STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION" for _, purpose, _ in bridge.close_calls)
    assert bridge.position_lot_store.open_lots() == ()


def test_terminal_liquidator_uses_s9_strategy_owned_close_purpose():
    strategy_id = "track9_event_overnight_insurance"
    group_id = "S9-TERMINAL-GROUP"
    bridge = _Bridge((_lot("RUN", strategy_id, group_id, "S9-OPTION"),))

    SyntheticPortfolioTerminalLiquidator(bridge).liquidate()

    assert bridge.close_calls == [(strategy_id, "OVERNIGHT_INSURANCE_CLOSE", group_id)]
    assert bridge.position_lot_store.open_lots() == ()


def test_bridge_builds_close_plan_for_only_requested_position_group():
    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "RUN"
    bridge.position_lot_store = _LotStore((
        _lot("RUN", "S2", "G1", "I1"),
        _lot("RUN", "S2", "G2", "I2"),
    ))
    bridge.pending_legs = {}
    bridge.groups = {}

    plan = bridge.build_close_plan_from_open_lots(
        strategy_id="S2",
        purpose="STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION",
        group_id="G1",
    )

    assert plan.group_id == "G1"
    assert len(plan.legs) == 1
    assert plan.legs[0].instrument_identity.instrument_id == "I1"


def test_terminal_liquidator_uses_new_attempt_identity_after_prior_rejected_close():
    lot = _lot("RUN", "S4", "G1", "I1")
    bridge = _Bridge((lot,))
    bridge.groups["G1"] = [SimpleNamespace(client_order_id="G1-close-old-rejected")]

    SyntheticPortfolioTerminalLiquidator(bridge).liquidate()

    assert len(bridge.executed_plans) == 1
    assert bridge.executed_plans[0].attempt_id == "STAGE13-TERMINAL-LIQUIDATION-0002"


def test_terminal_liquidator_fails_closed_when_a_group_does_not_reduce():
    bridge = _Bridge((_lot("RUN", "S2", "G1", "I1"),), make_progress=False)

    with pytest.raises(RuntimeError, match="STAGE13_TERMINAL_LIQUIDATION_NO_PROGRESS"):
        SyntheticPortfolioTerminalLiquidator(bridge).liquidate()


def test_bridge_terminal_classifier_accepts_stage13_generic_liquidation():
    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    plan = SimpleNamespace(
        strategy_id="track2_asymmetric_trap",
        purpose="STAGE13_PORTFOLIO_TERMINAL_LIQUIDATION",
    )

    assert bridge._is_terminal_execution_plan(plan) is True

class _ExpiryBridge:
    def __init__(self, lots):
        self.position_lot_store = _LotStore(lots)
        self.close_calls = []

    def build_close_plan_from_open_lots(self, *, strategy_id, purpose, asset_type, expiry, leg_id_prefix):
        self.close_calls.append((strategy_id, purpose, asset_type, expiry, leg_id_prefix))
        return SimpleNamespace(strategy_id=strategy_id, purpose=purpose, expiry=expiry, group_id=f"{strategy_id}-{expiry}", legs=(object(),))


def test_expiry_snapshot_liquidation_closes_only_due_strategy_lots_and_notifies_hub():
    bridge = _ExpiryBridge((
        _lot("RUN", "track2_asymmetric_trap", "G1", "I1", "20261008"),
        _lot("RUN", "track2_asymmetric_trap", "G2", "I2", "20261112"),
        _lot("RUN", "track2_asymmetric_trap", "G3", "I3", "20270114"),
        _lot("RUN", "track4_gamma_scalping", "G4", "I4", "20261008"),
    ))
    callbacks = []

    def execute(plan):
        bridge.position_lot_store.lots = [
            lot for lot in bridge.position_lot_store.lots
            if not (lot.strategy_id == plan.strategy_id and lot.instrument_identity.expiry == plan.expiry)
        ]
        return SimpleNamespace(reports=(SimpleNamespace(filled_quantity=1),), group_id=plan.group_id)

    result = liquidate_strategy_expiry_snapshot(
        bridge, strategy_id="track2_asymmetric_trap", expiry_scope="20261008", horizon_day="20261008",
        execute_plan=execute, on_execution_result=lambda *args: callbacks.append(args),
    )

    assert [(item["expiry"], item["closed_quantity"], item["filled_quantity"]) for item in result] == [("20261008", 1, 1)]
    assert bridge.close_calls == [("track2_asymmetric_trap", "TRAP_CLOSE", "OPTION", "20261008", "close")]
    assert len(callbacks) == 1 and callbacks[0][0:2] == ("track2_asymmetric_trap", "TRAP_CLOSE")
    assert [(lot.strategy_id, lot.instrument_identity.expiry) for lot in bridge.position_lot_store.open_lots()] == [
        ("track2_asymmetric_trap", "20261112"), ("track2_asymmetric_trap", "20270114"), ("track4_gamma_scalping", "20261008"),
    ]


def test_horizon_snapshot_liquidation_closes_only_nonexpired_strategy_lots():
    bridge = _ExpiryBridge((
        _lot("RUN", "track2_asymmetric_trap", "G1", "I1", "20261008"),
        _lot("RUN", "track2_asymmetric_trap", "G2", "I2", "20270114"),
    ))

    def execute(plan):
        bridge.position_lot_store.lots = [lot for lot in bridge.position_lot_store.lots if lot.instrument_identity.expiry != plan.expiry]
        return SimpleNamespace(reports=(SimpleNamespace(filled_quantity=1),), group_id=plan.group_id)

    result = liquidate_strategy_expiry_snapshot(
        bridge, strategy_id="track2_asymmetric_trap", expiry_scope=None, horizon_day="20270107", execute_plan=execute,
    )

    assert [item["expiry"] for item in result] == ["20270114"]
    assert [(lot.strategy_id, lot.instrument_identity.expiry) for lot in bridge.position_lot_store.open_lots()] == [
        ("track2_asymmetric_trap", "20261008"),
    ]



class _OrderBook:
    def __init__(self):
        self.quotes = []

    def update_bid_ask(self, bid, ask, *, instrument_id):
        self.quotes.append((bid, ask, instrument_id))


def test_s4_futures_quotes_use_current_underlying_ticks_and_skip_quote_only_rows():
    book = _OrderBook()
    market = SimpleNamespace(_futures_price=0.0)
    count = publish_s4_futures_quotes_for_batch(book, (
        SimpleNamespace(underlying_symbol="KOSPI200", underlying_price=351.25, quote_only=False),
        SimpleNamespace(underlying_symbol="KOSPI200", underlying_price=350.0, quote_only=True),
    ), market=market)
    assert count == 1
    assert book.quotes == [(351.25, 351.25, "KOSPI200_FUTURES")]
    assert market._futures_price == 351.25


def test_s4_futures_quote_publisher_fails_closed_without_underlying_identity():
    with pytest.raises(ValueError, match="STAGE13_S4_UNDERLYING_SYMBOL_REQUIRED"):
        publish_s4_futures_quotes_for_batch(_OrderBook(), (
            SimpleNamespace(underlying_symbol="", underlying_price=351.25, quote_only=False),
        ))


