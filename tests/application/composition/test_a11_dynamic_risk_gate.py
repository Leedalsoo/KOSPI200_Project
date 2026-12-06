from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from application.composition.automated_virtual_runtime_factory import (
    attach_a11_s6_fail_closed_validation_runtime,
    attach_standard_automated_loop,
)
from application.composition.validation_only_dynamic_risk_gate_adapter import (
    ValidationOnlyDynamicRiskGateAdapter,
    build_a11_fail_closed_dynamic_risk_gate_adapter,
    build_a12_validation_dynamic_risk_gate_adapter,
)
from contracts.risk import RiskApprovalToken, RiskEvaluationResult
from core.risk.risk_engine import RiskGate
from core.risk.risk_input import RiskAccountInput, RiskPositionInput
from environments.high_speed.validation_only_dynamic_risk_engine import (
    AccountRiskSnapshot,
    ContractRiskInput,
    DataProvenance,
    DynamicRiskPolicy,
    MarketRiskSnapshot,
    _snapshot_content_sha256,
    evaluate_dynamic_risk,
)


class _OpenRiskGuard:
    def snapshot(self):
        return SimpleNamespace(admission_allowed=True, reason="SYNTHETIC_GUARD_OPEN")


class _RiskEngineSpy:
    def __init__(self):
        self.calls = 0

    def evaluate_order(self, command, account, positions, sensor_snapshot=None, allow_reduction=False):
        self.calls += 1
        token = RiskApprovalToken(uuid4(), 1, "VALIDATION_ONLY_TEST_TOKEN")
        return RiskEvaluationResult(True, "ALLOW", command.qty, command.qty, token=token)


@pytest.mark.parametrize(
    "strategy_id",
    ("track6_daily_tail_insurance", "track9_event_overnight_insurance"),
)
def test_s6_s9_buy_entry_is_denied_when_account_risk_policy_is_null(strategy_id):
    engine = _RiskEngineSpy()
    gate = RiskGate(
        engine,
        risk_guard_status_source=_OpenRiskGuard(),
        validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
    )
    command = SimpleNamespace(track_id=strategy_id, side="BUY", qty=1)
    account = RiskAccountInput(Decimal(10000000), Decimal(0), Decimal(0), Decimal(10000000))
    positions = RiskPositionInput({})

    admitted, token, reason = gate.admit_order(command, account, positions)

    assert admitted is False
    assert token is None
    assert "APPROVED_ACCOUNT_RISK_POLICY_REQUIRED" in str(reason)
    assert gate.last_evaluation_result is not None
    assert gate.last_evaluation_result.decision == "DENY"
    assert gate.last_evaluation_result.approved_qty == 0
    assert gate.last_dynamic_risk_result is not None
    assert gate.last_dynamic_risk_result.verdict == "VALIDATION_ONLY_POLICY_UNSET"
    assert gate.last_dynamic_risk_result.computed_contracts == 0
    assert engine.calls == 0


def test_sell_close_bypasses_dynamic_entry_gate_and_keeps_existing_risk_path():
    engine = _RiskEngineSpy()
    gate = RiskGate(
        engine,
        risk_guard_status_source=_OpenRiskGuard(),
        validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
    )
    command = SimpleNamespace(track_id="track6_daily_tail_insurance", side="SELL", qty=1)
    account = RiskAccountInput(Decimal(10000000), Decimal(0), Decimal(0), Decimal(10000000))
    positions = RiskPositionInput({})

    admitted, token, reason = gate.admit_order(command, account, positions, allow_reduction=True)

    assert admitted is True
    assert token is not None
    assert reason is None
    assert gate.last_dynamic_risk_result is None
    assert engine.calls == 1
@dataclass(frozen=True)
class _OrderCommand:
    track_id: str
    side: str
    qty: int


class _QuantityRecordingRiskEngine(_RiskEngineSpy):
    def __init__(self):
        super().__init__()
        self.seen_qty = None

    def evaluate_order(self, command, account, positions, sensor_snapshot=None, allow_reduction=False):
        self.seen_qty = command.qty
        return super().evaluate_order(command, account, positions, sensor_snapshot, allow_reduction)


def _bind_synthetic_provenance(snapshot):
    provenance = DataProvenance(
        source_kind="SYNTHETIC_SUPPLEMENT",
        source_ref=f"A11-A3-2-{type(snapshot).__name__}",
        sha256="0" * 64,
    )
    bound = replace(snapshot, provenance=provenance)
    return replace(bound, provenance=replace(provenance, sha256=_snapshot_content_sha256(bound)))


def test_dynamic_risk_quantity_cap_reduces_runtime_order_before_existing_risk_engine():
    policy = DynamicRiskPolicy(
        daily_loss_limit_krw=200_000,
        base_risk_fraction=Decimal("0.02"),
        strategy_allocation_weight=Decimal("0.50"),
        baseline_volatility=Decimal(20),
        max_spread_ratio=Decimal("0.20"),
        required_depth_contracts=2,
        minimum_days_to_expiry=4,
        max_quote_age_seconds=5,
        max_account_age_seconds=10,
        max_margin_utilization_ratio=Decimal("0.50"),
        max_drawdown_ratio=Decimal("0.20"),
        max_contracts_per_order=1,
    )
    account_snapshot = _bind_synthetic_provenance(AccountRiskSnapshot(
        equity_krw=10_000_000,
        peak_equity_krw=10_000_000,
        daily_realized_loss_krw=0,
        open_risk_total_krw=0,
        open_risk_by_strategy_krw={},
        available_cash_krw=2_000_000,
        available_margin_krw=2_000_000,
        open_position_count=0,
        active_strategy_id=None,
        observed_age_seconds=1,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "placeholder-account", "0" * 64),
    ))
    market_snapshot = _bind_synthetic_provenance(MarketRiskSnapshot(
        current_volatility=Decimal(20),
        spread_ratio=Decimal("0.10"),
        available_depth_contracts=4,
        days_to_expiry=8,
        quote_age_seconds=1,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "placeholder-market", "0" * 64),
    ))
    contract_input = _bind_synthetic_provenance(ContractRiskInput(
        stress_loss_per_contract_krw=60_000,
        premium_per_contract_krw=100_000,
        margin_per_contract_krw=50_000,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "placeholder-contract", "0" * 64),
    ))
    adapter = ValidationOnlyDynamicRiskGateAdapter(
        {"track6_daily_tail_insurance": policy},
        input_provider=lambda command, account, positions: {
            "account": account_snapshot,
            "market": market_snapshot,
            "contract": contract_input,
        },
    )
    engine = _QuantityRecordingRiskEngine()
    gate = RiskGate(
        engine,
        risk_guard_status_source=_OpenRiskGuard(),
        validation_only_dynamic_risk_gate_adapter=adapter,
    )
    command = _OrderCommand("track6_daily_tail_insurance", "BUY", 2)
    account = RiskAccountInput(Decimal(10000000), Decimal(0), Decimal(0), Decimal(10000000))

    admitted, token, reason = gate.admit_order(command, account, RiskPositionInput({}))

    assert admitted is True
    assert token is not None
    assert reason is None
    assert gate.last_dynamic_risk_result.verdict == "VALIDATION_ONLY_ALLOW"
    assert gate.last_dynamic_risk_result.computed_contracts == 1
    assert engine.seen_qty == 1
    assert gate.last_evaluation_result.decision == "REDUCE"
    assert gate.last_evaluation_result.original_qty == 2
    assert gate.last_evaluation_result.approved_qty == 1
    assert gate.last_evaluation_result.reduced_command.qty == 1

def test_a11_dynamic_risk_gate_fails_closed_for_unconfigured_strategy():
    engine = _RiskEngineSpy()
    gate = RiskGate(
        engine,
        risk_guard_status_source=_OpenRiskGuard(),
        validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
    )
    command = _OrderCommand("track5_gap_divergence", "BUY", 1)
    account = RiskAccountInput(Decimal(10_000_000), Decimal(0), Decimal(0), Decimal(10_000_000))

    admitted, token, reason = gate.admit_order(command, account, RiskPositionInput({}))

    assert admitted is False
    assert token is None
    assert reason is not None
    assert "DYNAMIC_RISK_ADAPTER_FAILED:ValueError" in reason
    assert gate.last_evaluation_result.decision == "DENY"
    assert engine.calls == 0

def test_a11_runtime_factory_keeps_s9_held_by_default():
    with pytest.raises(ValueError, match="A11_DEFAULT_RUNTIME_SCOPE_IS_S6_ONLY_S9_HELD"):
        attach_a11_s6_fail_closed_validation_runtime(
            None,
            strategy_keys=(("track9_event_overnight_insurance", "1.0"),),
            run_id="A11-S9-DEFAULT-HOLD",
        )

def test_legacy_risk_gate_without_dynamic_adapter_accepts_command_without_side():
    engine = _RiskEngineSpy()
    gate = RiskGate(engine, risk_guard_status_source=_OpenRiskGuard())
    command = SimpleNamespace(qty=1)
    account = RiskAccountInput(Decimal(10_000_000), Decimal(0), Decimal(0), Decimal(10_000_000))

    admitted, token, reason = gate.admit_order(command, account, RiskPositionInput({}))

    assert admitted is True
    assert token is not None
    assert reason is None
    assert engine.calls == 1


def test_a11_dynamic_risk_gate_fails_closed_when_order_side_is_missing():
    engine = _RiskEngineSpy()
    gate = RiskGate(
        engine,
        risk_guard_status_source=_OpenRiskGuard(),
        validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
    )
    command = SimpleNamespace(track_id="track6_daily_tail_insurance", qty=1)
    account = RiskAccountInput(Decimal(10_000_000), Decimal(0), Decimal(0), Decimal(10_000_000))

    admitted, token, reason = gate.admit_order(command, account, RiskPositionInput({}))

    assert admitted is False
    assert token is None
    assert reason == "DYNAMIC_RISK_ORDER_SIDE_REQUIRED"
    assert gate.last_evaluation_result.decision == "DENY"
    assert engine.calls == 0


def test_standard_factory_rejects_default_all_strategy_scope_when_a11_gate_is_attached():
    with pytest.raises(ValueError, match="A11_DYNAMIC_RISK_GATE_SCOPE_ONLY_S6_S9"):
        attach_standard_automated_loop(
            None,
            strategy_keys=None,
            run_id="A11-DEFAULT-ALL-STRATEGIES-REJECTED",
            validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
        )

def test_a12_approved_adapter_is_s6_only_and_keeps_s9_held():
    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a12_validation_dynamic_risk_gate_adapter,
    )

    adapter = build_a12_validation_dynamic_risk_gate_adapter()
    assert set(adapter.policies) == {"track6_daily_tail_insurance"}
    policy = adapter.policies["track6_daily_tail_insurance"]
    assert policy.per_trade_risk_ratio == Decimal("0.005")
    assert policy.daily_loss_limit_ratio == Decimal("0.02")
    assert policy.weekly_loss_limit_ratio == Decimal("0.05")
    assert policy.max_concurrent_risk_ratio == Decimal("0.01")
    assert policy.max_drawdown_ratio == Decimal("0.10")
    assert policy.strategy_allocation_weight == Decimal("1.0")
    assert policy.validation_only is True
    assert policy.runtime_eligible is False
    assert policy.allow_live_orders is False


def test_a12_adapter_blocks_after_restart_when_persisted_drawdown_latch_is_set(tmp_path):
    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a12_validation_dynamic_risk_gate_adapter,
    )
    from environments.high_speed.validation_only_dynamic_risk_state_store import (
        PersistedAccountRiskState,
        SqliteValidationOnlyAccountRiskStateStore,
    )

    path = tmp_path / "risk-state.sqlite3"
    first_process_store = SqliteValidationOnlyAccountRiskStateStore(path)
    first_process_store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=200_000, weekly_realized_loss_krw=500_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=True,
        stop_reason="MAX_DRAWDOWN_10_PERCENT",
    ))
    restarted_store = SqliteValidationOnlyAccountRiskStateStore(path)
    adapter = build_a12_validation_dynamic_risk_gate_adapter(
        risk_state_store=restarted_store,
    )
    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"),
        object(), object(),
    )
    assert result.verdict == "VALIDATION_ONLY_STOP_LATCHED"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False


def test_a12_adapter_fails_closed_when_persisted_risk_state_is_missing(tmp_path):
    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a12_validation_dynamic_risk_gate_adapter,
    )
    from environments.high_speed.validation_only_dynamic_risk_state_store import (
        SqliteValidationOnlyAccountRiskStateStore,
    )

    adapter = build_a12_validation_dynamic_risk_gate_adapter(
        risk_state_store=SqliteValidationOnlyAccountRiskStateStore(tmp_path / "missing.sqlite3"),
    )
    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"),
        object(), object(),
    )
    assert result.verdict == "VALIDATION_ONLY_RISK_STATE_UNAVAILABLE"
    assert result.computed_contracts == 0


def test_a12_adapter_persists_drawdown_latch_when_threshold_is_reached(tmp_path):
    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a12_validation_dynamic_risk_gate_adapter,
    )
    from environments.high_speed.validation_only_dynamic_risk_state_store import (
        PersistedAccountRiskState,
        SqliteValidationOnlyAccountRiskStateStore,
    )

    path = tmp_path / "risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    account_snapshot = SimpleNamespace(
        equity_krw=90_000_000,
        peak_equity_krw=100_000_000,
        daily_realized_loss_krw=0,
        weekly_realized_loss_krw=0,
    )
    adapter = build_a12_validation_dynamic_risk_gate_adapter(
        risk_state_store=SqliteValidationOnlyAccountRiskStateStore(path),
    )
    adapter.input_provider = lambda command, account, positions: {"account": account_snapshot}
    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"),
        object(), object(),
    )
    assert result.verdict == "VALIDATION_ONLY_STOP_LATCHED"
    restored = SqliteValidationOnlyAccountRiskStateStore(path).load()
    assert restored is not None and restored.drawdown_stop_latched is True
    assert restored.stop_reason == "MAX_DRAWDOWN_10_PERCENT"


def test_a12_adapter_fails_closed_when_persisted_risk_checksum_is_corrupt(tmp_path):
    import sqlite3

    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a12_validation_dynamic_risk_gate_adapter,
    )
    from environments.high_speed.validation_only_dynamic_risk_state_store import (
        PersistedAccountRiskState,
        SqliteValidationOnlyAccountRiskStateStore,
    )

    path = tmp_path / "risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    with sqlite3.connect(path) as db:
        db.execute(
            f"UPDATE {store.TABLE} SET payload_sha256=? WHERE singleton=1",
            ("0" * 64,),
        )
    adapter = build_a12_validation_dynamic_risk_gate_adapter(risk_state_store=store)
    adapter.input_provider = lambda command, account, positions: {
        "account": SimpleNamespace(
            equity_krw=100_000_000, peak_equity_krw=100_000_000,
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        )
    }
    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"), object(), object(),
    )
    assert result.verdict == "VALIDATION_ONLY_RISK_STATE_CORRUPT"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False


def _a12_s6_boundary_inputs(
    *, daily_loss=0, weekly_loss=0, equity=100_000_000, peak=100_000_000,
    account_age=1, quote_age=0, current_volatility=Decimal(20),
    spread_ratio=Decimal(0), depth=2, days_to_expiry=4,
):
    account = _bind_synthetic_provenance(AccountRiskSnapshot(
        equity_krw=equity,
        peak_equity_krw=peak,
        daily_realized_loss_krw=daily_loss,
        open_risk_total_krw=0,
        open_risk_by_strategy_krw={},
        available_cash_krw=2_000_000,
        available_margin_krw=2_000_000,
        open_position_count=0,
        active_strategy_id=None,
        observed_age_seconds=account_age,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "a12-boundary-account", "0" * 64),
        weekly_realized_loss_krw=weekly_loss,
    ))
    market = _bind_synthetic_provenance(MarketRiskSnapshot(
        current_volatility=Decimal(current_volatility),
        spread_ratio=Decimal(spread_ratio),
        available_depth_contracts=depth,
        days_to_expiry=days_to_expiry,
        quote_age_seconds=quote_age,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "a12-boundary-market", "0" * 64),
    ))
    contract = _bind_synthetic_provenance(ContractRiskInput(
        stress_loss_per_contract_krw=500_000,
        premium_per_contract_krw=100_000,
        margin_per_contract_krw=100_000,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "a12-boundary-contract", "0" * 64),
    ))
    policy = build_a12_validation_dynamic_risk_gate_adapter().policies["track6_daily_tail_insurance"]
    return account, market, contract, policy


def test_a12_s6_per_trade_budget_allows_exact_half_percent_stress_loss():
    account, market, contract, policy = _a12_s6_boundary_inputs()

    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account,
        market=market,
        contract=contract,
        policy=policy,
    )

    assert result.base_daily_risk_budget_krw == 500_000
    assert result.adjusted_risk_budget_krw == 500_000
    assert result.computed_contracts == 1
    assert result.estimated_stress_loss_krw == 500_000


@pytest.mark.parametrize(
    ("daily_loss", "weekly_loss", "expected_reason"),
    (
        (1_500_000, 0, None),
        (1_500_001, 0, "DAILY_LOSS_LIMIT"),
        (0, 4_500_000, None),
        (0, 4_500_001, "WEEKLY_LOSS_LIMIT"),
    ),
)
def test_a12_s6_daily_and_weekly_loss_budget_exact_boundary(
    daily_loss, weekly_loss, expected_reason,
):
    account, market, contract, policy = _a12_s6_boundary_inputs(
        daily_loss=daily_loss, weekly_loss=weekly_loss,
    )

    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account,
        market=market,
        contract=contract,
        policy=policy,
    )

    if expected_reason is None:
        assert result.verdict == "VALIDATION_ONLY_ALLOW"
        assert result.computed_contracts == 1
    else:
        assert result.verdict == "VALIDATION_ONLY_NO_CAPACITY"
        assert expected_reason in result.reason_codes
        assert result.computed_contracts == 0


def test_a12_s6_exact_ten_percent_drawdown_denies_new_contract():
    account, market, contract, policy = _a12_s6_boundary_inputs(
        equity=90_000_000, peak=100_000_000,
    )

    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account,
        market=market,
        contract=contract,
        policy=policy,
    )

    assert result.account_drawdown_ratio == Decimal("0.10")
    assert result.account_risk_multiplier == Decimal(0)
    assert result.verdict == "VALIDATION_ONLY_NO_CAPACITY"
    assert "ACCOUNT_DRAWDOWN_LIMIT" in result.reason_codes
    assert result.computed_contracts == 0


@pytest.mark.parametrize(
    ("current_volatility", "spread_ratio", "depth", "days_to_expiry"),
    (
        (Decimal(40), Decimal(0), 2, 4),
        (Decimal(20), Decimal("0.40"), 2, 4),
        (Decimal(20), Decimal(0), 1, 4),
        (Decimal(20), Decimal(0), 2, 2),
    ),
)
def test_a12_s6_market_risk_multiplier_halves_budget_at_each_half_factor(
    current_volatility, spread_ratio, depth, days_to_expiry,
):
    account, market, contract, policy = _a12_s6_boundary_inputs(
        current_volatility=current_volatility,
        spread_ratio=spread_ratio,
        depth=depth,
        days_to_expiry=days_to_expiry,
    )

    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account,
        market=market,
        contract=contract,
        policy=policy,
    )

    assert result.market_risk_multiplier == Decimal("0.5")
    assert result.adjusted_risk_budget_krw == 250_000
    assert result.computed_contracts == 0


@pytest.mark.parametrize(
    ("account_age", "quote_age", "expected_verdict", "expected_reason"),
    (
        (10, 5, "VALIDATION_ONLY_ALLOW", None),
        (11, 5, "VALIDATION_ONLY_INPUT_INCOMPLETE", "ACCOUNT_SNAPSHOT_STALE"),
        (10, 6, "VALIDATION_ONLY_INPUT_INCOMPLETE", "MARKET_QUOTE_STALE"),
    ),
)
def test_a12_s6_account_and_quote_freshness_exact_boundary(
    account_age, quote_age, expected_verdict, expected_reason,
):
    account, market, contract, policy = _a12_s6_boundary_inputs(
        account_age=account_age, quote_age=quote_age,
    )

    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account,
        market=market,
        contract=contract,
        policy=policy,
    )

    assert result.verdict == expected_verdict
    if expected_reason is None:
        assert result.computed_contracts == 1
    else:
        assert expected_reason in result.reason_codes
        assert result.computed_contracts == 0


def test_a12_repeated_pair_leg_evaluation_is_idempotent_after_persisting_new_peak(tmp_path):
    from environments.high_speed.validation_only_dynamic_risk_state_store import (
        PersistedAccountRiskState,
        SqliteValidationOnlyAccountRiskStateStore,
    )

    path = tmp_path / "risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06",
        period_week="2026-W49",
        daily_realized_loss_krw=0,
        weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000,
        drawdown_stop_latched=False,
        stop_reason=None,
    ))
    account_snapshot = _bind_synthetic_provenance(AccountRiskSnapshot(
        equity_krw=110_000_000,
        peak_equity_krw=100_000_000,
        daily_realized_loss_krw=0,
        open_risk_total_krw=0,
        open_risk_by_strategy_krw={},
        available_cash_krw=110_000_000,
        available_margin_krw=110_000_000,
        open_position_count=0,
        active_strategy_id=None,
        observed_age_seconds=1,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "A12-pair-new-peak-account", "0" * 64),
        weekly_realized_loss_krw=0,
    ))
    market_snapshot = _bind_synthetic_provenance(MarketRiskSnapshot(
        current_volatility=Decimal(20),
        spread_ratio=Decimal("0.10"),
        available_depth_contracts=4,
        days_to_expiry=8,
        quote_age_seconds=1,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "A12-pair-new-peak-market", "0" * 64),
    ))
    contract_input = _bind_synthetic_provenance(ContractRiskInput(
        stress_loss_per_contract_krw=500_000,
        premium_per_contract_krw=100_000,
        margin_per_contract_krw=50_000,
        provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "A12-pair-new-peak-contract", "0" * 64),
    ))
    adapter = build_a12_validation_dynamic_risk_gate_adapter(risk_state_store=store)
    adapter.input_provider = lambda command, account, positions: {
        "account": account_snapshot,
        "market": market_snapshot,
        "contract": contract_input,
    }

    command = SimpleNamespace(track_id="track6_daily_tail_insurance")
    first_leg = adapter.evaluate(command, object(), object())
    second_leg = adapter.evaluate(command, object(), object())

    assert first_leg.verdict == "VALIDATION_ONLY_ALLOW"
    assert second_leg.verdict == "VALIDATION_ONLY_ALLOW"
    assert first_leg.computed_contracts == second_leg.computed_contracts == 1
    persisted = SqliteValidationOnlyAccountRiskStateStore(path).load()
    assert persisted is not None
    assert persisted.peak_equity_krw == 110_000_000


def test_a12_stale_peak_snapshot_cannot_hide_persisted_drawdown(tmp_path):
    from environments.high_speed.validation_only_dynamic_risk_state_store import (
        PersistedAccountRiskState,
        SqliteValidationOnlyAccountRiskStateStore,
    )

    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "risk-state.sqlite3")
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06",
        period_week="2026-W49",
        daily_realized_loss_krw=0,
        weekly_realized_loss_krw=0,
        peak_equity_krw=110_000_000,
        drawdown_stop_latched=False,
        stop_reason=None,
    ))
    adapter = build_a12_validation_dynamic_risk_gate_adapter(risk_state_store=store)
    adapter.input_provider = lambda command, account, positions: {
        "account": SimpleNamespace(
            equity_krw=100_000_000,
            peak_equity_krw=100_000_000,
            daily_realized_loss_krw=0,
            weekly_realized_loss_krw=0,
        )
    }

    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"), object(), object(),
    )

    assert result.verdict == "VALIDATION_ONLY_RISK_STATE_MISMATCH"
    assert result.computed_contracts == 0
