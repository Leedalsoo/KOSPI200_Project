from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest

from contracts.position_provenance import PositionLotProvenance, PositionRole
from contracts.types import OptionInstrumentIdentity
from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
from environments.high_speed.synthetic_portfolio_terminal_liquidation import SyntheticPortfolioTerminalLiquidator


def _lot(run_id: str, strategy_id: str, group_id: str, instrument_id: str):
    identity = OptionInstrumentIdentity(
        instrument_id=instrument_id,
        symbol=instrument_id,
        expiry="20261119",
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

    def build_close_plan_from_open_lots(self, *, strategy_id, purpose, group_id):
        self.close_calls.append((strategy_id, purpose, group_id))
        return SimpleNamespace(group_id=group_id, purpose=purpose, legs=(object(),))

    def execute(self, plan, *, group_plan=None):
        if self.make_progress:
            self.position_lot_store.lots = [lot for lot in self.position_lot_store.lots if lot.group_id != plan.group_id]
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
