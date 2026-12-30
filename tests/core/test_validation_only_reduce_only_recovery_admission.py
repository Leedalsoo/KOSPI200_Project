from dataclasses import dataclass
from decimal import Decimal
from types import SimpleNamespace

from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import (
    RiskEngine,
    RiskGate,
    ValidationOnlyReduceOnlyRecoveryAdmission,
)
from core.risk.risk_input import RiskAccountInput, RiskPosition, RiskPositionInput
from core.runtime.reference_execution_pipeline import CanonicalRiskCommandAdapter


@dataclass
class _Command:
    client_order_id: str
    track_id: str
    qty: int
    price: float
    side: str
    tag_id: str
    group_id: str
    instrument_id: str

    def get_instrument_key(self) -> str:
        return self.instrument_id


class _BlockedGuard:
    def snapshot(self):
        return SimpleNamespace(admission_allowed=False, reason="X2_ACTIVE_RUN_RECOVERY")


def _account():
    return RiskAccountInput(
        total_balance=Decimal("250000000"),
        realized_pnl=Decimal("0"),
        used_margin=Decimal("0"),
        free_margin=Decimal("250000000"),
    )


def _positions():
    return RiskPositionInput({"SYNTH-S6-PUT": RiskPosition(side="BUY", qty=1)})


def _close_command(**overrides):
    values = {
        "client_order_id": "S6-RECOVERY-CLOSE-PUT",
        "track_id": "track6_daily_tail_insurance",
        "qty": 1,
        "price": 1.0,
        "side": "SELL",
        "tag_id": "close-put",
        "group_id": "S6-ACTIVE-GROUP",
        "instrument_id": "SYNTH-S6-PUT",
    }
    values.update(overrides)
    return _Command(**values)


def test_kill_switch_allows_only_exact_synthetic_group_position_reduction():
    engine = RiskEngine(RiskConfig(), margin_engine=object())
    engine.trigger_kill_switch("X2_ACTIVE_RUN_RECOVERY")
    admission = ValidationOnlyReduceOnlyRecoveryAdmission(
        group_id="S6-ACTIVE-GROUP",
        strategy_id="track6_daily_tail_insurance",
        allowed_positions={"SYNTH-S6-PUT": ("BUY", 1)},
    )
    gate = RiskGate(
        engine,
        risk_guard_status_source=_BlockedGuard(),
        validation_only_reduce_only_recovery_admission=admission,
    )

    allowed, token, reason = gate.admit_order(_close_command(), _account(), _positions())

    assert allowed is True
    assert token is not None
    assert reason is None


def test_kill_switch_recovery_rejects_wrong_group_instrument_side_and_oversize():
    engine = RiskEngine(RiskConfig(), margin_engine=object())
    engine.trigger_kill_switch("X2_ACTIVE_RUN_RECOVERY")
    admission = ValidationOnlyReduceOnlyRecoveryAdmission(
        group_id="S6-ACTIVE-GROUP",
        strategy_id="track6_daily_tail_insurance",
        allowed_positions={"SYNTH-S6-PUT": ("BUY", 1)},
    )
    gate = RiskGate(
        engine,
        risk_guard_status_source=_BlockedGuard(),
        validation_only_reduce_only_recovery_admission=admission,
    )
    commands = (
        _close_command(group_id="OTHER-GROUP"),
        _close_command(instrument_id="OTHER-INSTRUMENT"),
        _close_command(side="BUY"),
        _close_command(qty=2),
    )

    for command in commands:
        allowed, token, reason = gate.admit_order(command, _account(), _positions())
        assert allowed is False
        assert token is None
        assert reason.startswith("RISK_GUARD_BLOCKED:")


def test_risk_engine_recovery_flag_does_not_allow_new_exposure_under_kill_switch():
    engine = RiskEngine(RiskConfig(), margin_engine=object())
    engine.trigger_kill_switch("X2_ACTIVE_RUN_RECOVERY")
    result = engine.evaluate_order(
        _close_command(side="BUY"), _account(), _positions(),
        allow_reduction=True, allow_kill_switch_reduction=True,
    )

    assert result.is_approved is False
    assert result.rejection_reason == "REJECTED_BY_KILL_SWITCH"


def test_canonical_risk_adapter_preserves_group_and_instrument_identity():
    raw = SimpleNamespace(
        client_order_id="S6-RECOVERY-CLOSE-PUT",
        track_id="track6_daily_tail_insurance",
        asset_type="OPTION",
        side="SELL",
        qty=1,
        price=1.0,
        tag_id="close-put",
        option_type="PUT",
        strike=1135.0,
        symbol="SYNTH-S6-PUT",
        expiry="20261119",
        contract_multiplier=250000,
        identity_source="SYNTHETIC",
        allow_quantity_split=False,
        group_id="S6-ACTIVE-GROUP",
        leg_id="close-put",
        instrument_id="SYNTH-S6-PUT",
    )

    command = CanonicalRiskCommandAdapter.from_command(raw)

    assert command.group_id == "S6-ACTIVE-GROUP"
    assert command.instrument_id == "SYNTH-S6-PUT"
    assert command.get_instrument_key() == "SYNTH-S6-PUT"


