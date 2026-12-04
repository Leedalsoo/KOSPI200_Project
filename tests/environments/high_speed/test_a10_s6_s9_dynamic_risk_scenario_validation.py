from __future__ import annotations

import hashlib
import json
from decimal import Decimal

import pytest

from environments.high_speed.validation_only_dynamic_risk_engine import (
    AccountRiskSnapshot,
    ContractRiskInput,
    DataProvenance,
    DynamicRiskPolicy,
    MarketRiskSnapshot,
    evaluate_dynamic_risk,
)


def _provenance(snapshot_type: str, values: dict) -> DataProvenance:
    canonical = json.dumps(
        {
            "type": snapshot_type,
            "values": {
                key: str(value) if isinstance(value, Decimal) else value
                for key, value in values.items()
            },
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=str,
    ).encode("utf-8")
    return DataProvenance(
        source_kind="SYNTHETIC_SUPPLEMENT",
        source_ref=f"A10_S6_S9_PAIR_RISK:{snapshot_type}",
        sha256=hashlib.sha256(canonical).hexdigest(),
    )


def _account(**overrides) -> AccountRiskSnapshot:
    values = {
        "equity_krw": 10_000_000,
        "peak_equity_krw": 10_000_000,
        "daily_realized_loss_krw": 0,
        "open_risk_total_krw": 0,
        "open_risk_by_strategy_krw": {},
        "available_cash_krw": 2_000_000,
        "available_margin_krw": 2_000_000,
        "open_position_count": 0,
        "active_strategy_id": None,
        "observed_age_seconds": 1,
    }
    values.update(overrides)
    return AccountRiskSnapshot(**values, provenance=_provenance("AccountRiskSnapshot", values))


def _market(**overrides) -> MarketRiskSnapshot:
    values = {
        "current_volatility": Decimal(20),
        "spread_ratio": Decimal("0.10"),
        "available_depth_contracts": 4,
        "days_to_expiry": 8,
        "quote_age_seconds": 1,
    }
    values.update(overrides)
    return MarketRiskSnapshot(**values, provenance=_provenance("MarketRiskSnapshot", values))


def _pair_risk(**overrides) -> ContractRiskInput:
    # One sizing unit is the combined PUT 1 + CALL 1 strategy pair, not one leg.
    values = {
        "stress_loss_per_contract_krw": 60_000,
        "premium_per_contract_krw": 100_000,
        "margin_per_contract_krw": 50_000,
    }
    values.update(overrides)
    return ContractRiskInput(**values, provenance=_provenance("ContractRiskInput", values))


def _policy(**overrides) -> DynamicRiskPolicy:
    values = {
        "daily_loss_limit_krw": 200_000,
        "base_risk_fraction": Decimal("0.02"),
        "strategy_allocation_weight": Decimal("0.50"),
        "baseline_volatility": Decimal(20),
        "max_spread_ratio": Decimal("0.20"),
        "required_depth_contracts": 2,
        "minimum_days_to_expiry": 4,
        "max_quote_age_seconds": 5,
        "max_account_age_seconds": 10,
        "max_margin_utilization_ratio": Decimal("0.50"),
        "max_drawdown_ratio": Decimal("0.20"),
        "max_contracts_per_order": 1,
    }
    values.update(overrides)
    return DynamicRiskPolicy(**values)


def _evaluate(strategy_id: str, *, account=None, market=None, contract=None, policy=None):
    return evaluate_dynamic_risk(
        strategy_id=strategy_id,
        account=account if account is not None else _account(),
        market=market if market is not None else _market(),
        contract=contract if contract is not None else _pair_risk(),
        policy=policy if policy is not None else _policy(),
    )


@pytest.mark.parametrize(
    "strategy_id",
    ["track6_daily_tail_insurance", "track9_event_overnight_insurance"],
)
def test_a10_s6_s9_one_pair_is_sized_as_put_one_plus_call_one(strategy_id):
    result = _evaluate(strategy_id)

    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.computed_contracts == 1  # one strategy pair, two option legs
    assert result.estimated_stress_loss_krw == 60_000
    assert result.estimated_premium_outlay_krw == 100_000
    assert result.estimated_margin_krw == 50_000
    assert result.validation_only is True
    assert result.order_submission_enabled is False


def test_a10_s9_runs_after_s6_is_flat_and_carries_shared_realized_loss():
    # Synthetic sensitivity input only; not a claim about the observed S6 replay PnL.
    s6 = _evaluate("track6_daily_tail_insurance")
    assert s6.computed_contracts == 1

    s9 = _evaluate(
        "track9_event_overnight_insurance",
        account=_account(daily_realized_loss_krw=20_000),
    )

    assert s9.verdict == "VALIDATION_ONLY_ALLOW"
    assert s9.computed_contracts == 1
    assert s9.remaining_account_risk_budget_krw == 180_000
    assert s9.strategy_risk_budget_krw == 90_000
    assert s9.order_submission_enabled is False


def test_a10_s9_is_not_admitted_while_s6_pair_remains_open():
    result = _evaluate(
        "track9_event_overnight_insurance",
        account=_account(
            open_risk_total_krw=60_000,
            open_risk_by_strategy_krw={"track6_daily_tail_insurance": 60_000},
            open_position_count=1,
            active_strategy_id="track6_daily_tail_insurance",
        ),
    )

    assert result.verdict == "VALIDATION_ONLY_SEQUENTIAL_GUARD"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False


@pytest.mark.parametrize(
    "strategy_id",
    ["track6_daily_tail_insurance", "track9_event_overnight_insurance"],
)
def test_a10_s6_s9_pair_capacity_falls_to_zero_under_twofold_volatility(strategy_id):
    result = _evaluate(
        strategy_id,
        market=_market(current_volatility=Decimal(40)),
    )

    assert result.market_risk_multiplier == Decimal("0.5")
    assert result.computed_contracts == 0
    assert result.verdict == "VALIDATION_ONLY_NO_CAPACITY"
    assert result.order_submission_enabled is False


@pytest.mark.parametrize(
    "strategy_id",
    ["track6_daily_tail_insurance", "track9_event_overnight_insurance"],
)
def test_a10_s6_s9_missing_approved_account_policy_remains_fail_closed(strategy_id):
    result = _evaluate(
        strategy_id,
        policy=_policy(daily_loss_limit_krw=None, base_risk_fraction=None),
    )

    assert result.verdict == "VALIDATION_ONLY_POLICY_UNSET"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False
