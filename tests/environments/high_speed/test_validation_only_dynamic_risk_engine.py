from __future__ import annotations

import hashlib
import json
from datetime import date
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


def provenance(label: str, source_kind: str = "SYNTHETIC_SUPPLEMENT") -> DataProvenance:
    return DataProvenance(
        source_kind=source_kind,
        source_ref=label,
        sha256=hashlib.sha256(label.encode("utf-8")).hexdigest(),
    )


def _bind_provenance(snapshot_type: str, values: dict) -> DataProvenance:
    supplied = values.get("provenance")
    if supplied is not None and supplied.sha256 != hashlib.sha256(supplied.source_ref.encode("utf-8")).hexdigest():
        return supplied
    source_kind = supplied.source_kind if supplied is not None else "SYNTHETIC_SUPPLEMENT"
    source_ref = supplied.source_ref if supplied is not None else snapshot_type.lower()
    payload = {key: value for key, value in values.items() if key != "provenance" and not (key == "weekly_realized_loss_krw" and value == 0)}
    canonical = json.dumps(
        {"type": snapshot_type, "values": payload},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=str,
    ).encode("utf-8")
    return DataProvenance(source_kind, source_ref, hashlib.sha256(canonical).hexdigest())

def policy(**overrides) -> DynamicRiskPolicy:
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

def account(**overrides) -> AccountRiskSnapshot:
    values = {
        "equity_krw": 10_000_000,
        "peak_equity_krw": 10_000_000,
        "daily_realized_loss_krw": 0,
        "weekly_realized_loss_krw": 0,
        "open_risk_total_krw": 0,
        "open_risk_by_strategy_krw": {},
        "available_cash_krw": 2_000_000,
        "available_margin_krw": 2_000_000,
        "open_position_count": 0,
        "active_strategy_id": None,
        "observed_age_seconds": 1,
        "provenance": provenance("account-snapshot"),
    }
    values.update(overrides)
    values["provenance"] = _bind_provenance("AccountRiskSnapshot", values)
    return AccountRiskSnapshot(**values)

def market(**overrides) -> MarketRiskSnapshot:
    values = {
        "current_volatility": Decimal(20),
        "spread_ratio": Decimal("0.10"),
        "available_depth_contracts": 4,
        "days_to_expiry": 8,
        "quote_age_seconds": 1,
        "provenance": provenance("market-snapshot"),
    }
    values.update(overrides)
    values["provenance"] = _bind_provenance("MarketRiskSnapshot", values)
    return MarketRiskSnapshot(**values)

def contract(**overrides) -> ContractRiskInput:
    values = {
        "stress_loss_per_contract_krw": 60_000,
        "premium_per_contract_krw": 100_000,
        "margin_per_contract_krw": 50_000,
        "provenance": provenance("contract-risk"),
    }
    values.update(overrides)
    values["provenance"] = _bind_provenance("ContractRiskInput", values)
    return ContractRiskInput(**values)

def test_baseline_dynamic_budget_sizes_one_contract_but_never_enables_orders():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.computed_contracts == 1
    assert result.base_daily_risk_budget_krw == 200_000
    assert result.strategy_risk_budget_krw == 100_000
    assert result.market_risk_multiplier == Decimal(1)
    assert result.estimated_stress_loss_krw == 60_000
    assert result.validation_only is True
    assert result.order_submission_enabled is False

@pytest.mark.parametrize(
    ("market_changes", "expected_factor"),
    [
        ({"current_volatility": Decimal(40)}, Decimal("0.5")),
        ({"spread_ratio": Decimal("0.40")}, Decimal("0.5")),
        ({"available_depth_contracts": 1}, Decimal("0.5")),
        ({"days_to_expiry": 2}, Decimal("0.5")),
    ],
)
def test_market_stress_reduces_available_risk_and_can_reduce_quantity_to_zero(
    market_changes, expected_factor
):
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=market(**market_changes),
        contract=contract(),
        policy=policy(),
    )

    assert result.market_risk_multiplier == expected_factor
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False

def test_account_drawdown_and_realized_loss_reduce_risk_budget():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(
            equity_krw=9_000_000,
            peak_equity_krw=10_000_000,
            daily_realized_loss_krw=100_000,
        ),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.account_drawdown_ratio == Decimal("0.1")
    assert result.account_risk_multiplier == Decimal("0.5")
    assert result.remaining_account_risk_budget_krw == 80_000
    assert result.strategy_risk_budget_krw == 40_000
    assert result.adjusted_risk_budget_krw == 20_000
    assert result.computed_contracts == 0

def test_strategy_allocation_weight_and_shared_risk_cap_are_respected():
    s6 = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=market(),
        contract=contract(),
        policy=policy(),
    )
    assert s6.computed_contracts == 1

    # S6 is flat before S9 is evaluated; realized loss is shared by the account.
    s9 = evaluate_dynamic_risk(
        strategy_id="track9_overnight_insurance",
        account=account(daily_realized_loss_krw=20_000),
        market=market(),
        contract=contract(),
        policy=policy(),
    )
    assert s9.computed_contracts == 1
    assert s9.remaining_account_risk_budget_krw == 180_000
    assert s9.strategy_risk_budget_krw == 90_000

def test_new_strategy_entry_is_not_allowed_while_another_position_is_open():
    result = evaluate_dynamic_risk(
        strategy_id="track9_overnight_insurance",
        account=account(
            open_risk_total_krw=60_000,
            open_risk_by_strategy_krw={"track6_daily_tail_insurance": 60_000},
            open_position_count=1,
            active_strategy_id="track6_daily_tail_insurance",
        ),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.verdict == "VALIDATION_ONLY_SEQUENTIAL_GUARD"
    assert result.computed_contracts == 0

def test_missing_approved_account_limit_is_not_inferred_from_synthetic_capital():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=market(),
        contract=contract(),
        policy=policy(daily_loss_limit_krw=None),
    )

    assert result.verdict == "VALIDATION_ONLY_POLICY_UNSET"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False

def test_stale_market_input_uses_hash_verified_synthetic_fallback_only_for_validation():
    stale = market(quote_age_seconds=30)
    fallback = market(
        current_volatility=Decimal(20),
        quote_age_seconds=0,
        provenance=provenance("synthetic-fallback", "SYNTHETIC_SUPPLEMENT"),
    )

    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=stale,
        contract=contract(),
        policy=policy(),
        synthetic_fallback_market=fallback,
    )

    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.synthetic_fallback_used is True
    assert result.computed_contracts == 1
    assert result.order_submission_enabled is False

def test_stale_market_without_fallback_is_incomplete_not_an_operational_approval():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=market(quote_age_seconds=30),
        contract=contract(),
        policy=policy(),
    )

    assert result.verdict == "VALIDATION_ONLY_INPUT_INCOMPLETE"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False

def test_invalid_provenance_is_rejected():
    bad = market(
        provenance=DataProvenance(
            source_kind="SYNTHETIC_SUPPLEMENT",
            source_ref="unhashed",
            sha256="not-a-sha",
        )
    )

    with pytest.raises(ValueError, match="RISK_DATA_PROVENANCE_SHA256_INVALID"):
        evaluate_dynamic_risk(
            strategy_id="track6_daily_tail_insurance",
            account=account(),
            market=bad,
            contract=contract(),
            policy=policy(),
        )

def test_margin_and_cash_capacity_cap_contract_quantity():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(
            available_cash_krw=50_000,
            available_margin_krw=10_000,
        ),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.computed_contracts == 0
    assert "PREMIUM_CAPACITY" in result.reason_codes
    assert "MARGIN_CAPACITY" in result.reason_codes

def test_policy_cannot_enable_live_or_more_than_one_contract_for_current_candidate():
    with pytest.raises(ValueError, match="DYNAMIC_RISK_VALIDATION_ONLY_REQUIRED"):
        policy(allow_live_orders=True)

    with pytest.raises(ValueError, match="DYNAMIC_RISK_ONE_CONTRACT_LIMIT_REQUIRED"):
        policy(max_contracts_per_order=2)

def test_missing_account_market_and_contract_use_only_hash_verified_synthetic_fallbacks():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=None,
        market=None,
        contract=None,
        policy=policy(),
        synthetic_fallback_account=account(),
        synthetic_fallback_market=market(),
        synthetic_fallback_contract=contract(),
    )

    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.synthetic_fallback_used is True
    assert result.computed_contracts == 1
    assert result.order_submission_enabled is False

def test_fallback_cannot_be_mislabeled_as_preserved_authoritative_source():
    with pytest.raises(ValueError, match="RISK_DATA_PROVENANCE_SOURCE_KIND_INVALID"):
        evaluate_dynamic_risk(
            strategy_id="track6_daily_tail_insurance",
            account=None,
            market=market(),
            contract=contract(),
            policy=policy(),
            synthetic_fallback_account=account(
                provenance=provenance("pretend-real", "UNVERIFIED_REAL")
            ),
        )

def test_minimum_capital_is_derived_from_explicit_risk_and_funding_inputs():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.minimum_capital_for_one_contract_krw == 6_000_000

def test_inconsistent_account_open_risk_projection_is_rejected():
    with pytest.raises(ValueError, match="OPEN_RISK_TOTAL_BELOW_STRATEGY_SUM"):
        evaluate_dynamic_risk(
            strategy_id="track6_daily_tail_insurance",
            account=account(
                open_risk_total_krw=10_000,
                open_risk_by_strategy_krw={"track6_daily_tail_insurance": 20_000},
            ),
            market=market(),
            contract=contract(),
            policy=policy(),
        )

def test_synthetic_account_fallback_can_be_combined_with_preserved_market_data():
    preserved_market = market(
        provenance=provenance("preserved-market-observation", "PRESERVED_SOURCE")
    )
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=None,
        market=preserved_market,
        contract=contract(),
        policy=policy(),
        synthetic_fallback_account=account(),
    )

    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.synthetic_fallback_used is True
    assert result.computed_contracts == 1

def test_stale_account_snapshot_uses_synthetic_fallback_for_validation_only():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(observed_age_seconds=30),
        market=market(),
        contract=contract(),
        policy=policy(),
        synthetic_fallback_account=account(
            provenance=provenance("synthetic-account-fallback", "SYNTHETIC_SUPPLEMENT")
        ),
    )

    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.synthetic_fallback_used is True
    assert result.order_submission_enabled is False

def test_stale_account_without_fallback_is_input_incomplete():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(observed_age_seconds=30),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.verdict == "VALIDATION_ONLY_INPUT_INCOMPLETE"
    assert result.reason_codes == ("ACCOUNT_SNAPSHOT_STALE",)
    assert result.order_submission_enabled is False



def test_minimum_capital_is_unavailable_when_realized_loss_exhausts_the_approved_cap():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(daily_realized_loss_krw=100_000),
        market=market(),
        contract=contract(),
        policy=policy(),
    )

    assert result.computed_contracts == 0
    assert result.minimum_capital_for_one_contract_krw is None

def test_hash_valid_format_but_mismatched_account_payload_is_rejected():
    forged = account(
        provenance=DataProvenance(
            source_kind="SYNTHETIC_SUPPLEMENT",
            source_ref="synthetic-account-snapshot",
            sha256="a" * 64,
        )
    )

    with pytest.raises(ValueError, match="RISK_DATA_PROVENANCE_CONTENT_HASH_MISMATCH"):
        evaluate_dynamic_risk(
            strategy_id="track6_daily_tail_insurance",
            account=forged,
            market=market(),
            contract=contract(),
            policy=policy(),
        )

def test_stale_synthetic_account_fallback_is_not_accepted():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=None,
        market=market(),
        contract=contract(),
        policy=policy(),
        synthetic_fallback_account=account(
            observed_age_seconds=30,
            provenance=provenance("stale-synthetic-account", "SYNTHETIC_SUPPLEMENT"),
        ),
    )

    assert result.verdict == "VALIDATION_ONLY_INPUT_INCOMPLETE"
    assert result.reason_codes == ("SYNTHETIC_ACCOUNT_FALLBACK_STALE",)
    assert result.computed_contracts == 0


def test_stale_synthetic_market_fallback_is_not_accepted():
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(),
        market=None,
        contract=contract(),
        policy=policy(),
        synthetic_fallback_market=market(
            quote_age_seconds=30,
            provenance=provenance("stale-synthetic-market", "SYNTHETIC_SUPPLEMENT"),
        ),
    )

    assert result.verdict == "VALIDATION_ONLY_INPUT_INCOMPLETE"
    assert result.reason_codes == ("SYNTHETIC_MARKET_FALLBACK_STALE",)
    assert result.computed_contracts == 0

def test_a12_approved_ratio_policy_caps_trade_daily_weekly_and_drawdown_risk():
    approved = policy(
        daily_loss_limit_krw=None,
        base_risk_fraction=None,
        per_trade_risk_ratio=Decimal("0.005"),
        daily_loss_limit_ratio=Decimal("0.02"),
        weekly_loss_limit_ratio=Decimal("0.05"),
        max_concurrent_risk_ratio=Decimal("0.01"),
        strategy_allocation_weight=Decimal("1.0"),
        max_drawdown_ratio=Decimal("0.10"),
    )
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(equity_krw=100_000_000, peak_equity_krw=100_000_000),
        market=market(),
        contract=contract(stress_loss_per_contract_krw=400_000),
        policy=approved,
    )
    assert result.verdict == "VALIDATION_ONLY_ALLOW"
    assert result.adjusted_risk_budget_krw == 500_000
    assert result.computed_contracts == 1


@pytest.mark.parametrize(
    ("account_changes", "expected_reason"),
    [
        ({"daily_realized_loss_krw": 1_700_000}, "DAILY_LOSS_LIMIT"),
        ({"weekly_realized_loss_krw": 4_700_000}, "WEEKLY_LOSS_LIMIT"),
        ({"equity_krw": 90_000_000, "peak_equity_krw": 100_000_000}, "ACCOUNT_DRAWDOWN_LIMIT"),
    ],
)
def test_a12_approved_ratio_policy_blocks_daily_weekly_and_drawdown_limits(account_changes, expected_reason):
    approved = policy(
        daily_loss_limit_krw=None,
        base_risk_fraction=None,
        per_trade_risk_ratio=Decimal("0.005"),
        daily_loss_limit_ratio=Decimal("0.02"),
        weekly_loss_limit_ratio=Decimal("0.05"),
        max_concurrent_risk_ratio=Decimal("0.01"),
        strategy_allocation_weight=Decimal("1.0"),
        max_drawdown_ratio=Decimal("0.10"),
    )
    result = evaluate_dynamic_risk(
        strategy_id="track6_daily_tail_insurance",
        account=account(**({"equity_krw": 100_000_000, "peak_equity_krw": 100_000_000} | account_changes)),
        market=market(),
        contract=contract(stress_loss_per_contract_krw=400_000),
        policy=approved,
    )
    assert result.computed_contracts == 0
    assert expected_reason in result.reason_codes
from environments.high_speed.validation_only_dynamic_risk_state_store import (
    PersistedAccountRiskState,
    SqliteValidationOnlyAccountRiskStateStore,
)


def test_a12_risk_state_store_restores_daily_weekly_peak_and_stop_latch_after_restart(tmp_path):
    path = tmp_path / "account-risk.sqlite3"
    first = SqliteValidationOnlyAccountRiskStateStore(path)
    state = PersistedAccountRiskState(
        period_day="2026-12-06",
        period_week="2026-W49",
        daily_realized_loss_krw=1_250_000,
        weekly_realized_loss_krw=3_400_000,
        peak_equity_krw=100_000_000,
        drawdown_stop_latched=True,
        stop_reason="MAX_DRAWDOWN_10_PERCENT",
    )
    first.save(state)

    restarted = SqliteValidationOnlyAccountRiskStateStore(path)
    assert restarted.load() == state
    assert restarted.entry_blocked is True


def test_a12_risk_state_store_rejects_loss_regression_and_cannot_clear_stop_latch(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "account-risk.sqlite3")
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=100_000, weekly_realized_loss_krw=200_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=True,
        stop_reason="MAX_DRAWDOWN_10_PERCENT",
    ))
    with pytest.raises(ValueError, match="A12_RISK_STATE_LOSS_REGRESSION"):
        store.save(PersistedAccountRiskState(
            period_day="2026-12-06", period_week="2026-W49",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_store_stop_latch_is_append_only(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "account-risk.sqlite3")
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=100_000, weekly_realized_loss_krw=200_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=True,
        stop_reason="MAX_DRAWDOWN_10_PERCENT",
    ))
    with pytest.raises(ValueError, match="A12_RISK_STATE_STOP_LATCH_CANNOT_CLEAR"):
        store.save(PersistedAccountRiskState(
            period_day="2026-12-06", period_week="2026-W49",
            daily_realized_loss_krw=100_000, weekly_realized_loss_krw=200_000,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_store_rejects_calendar_invalid_day_and_week_mismatch(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "risk-state.sqlite3")
    with pytest.raises(ValueError, match="A12_RISK_STATE_DAY_INVALID"):
        PersistedAccountRiskState(
            period_day="2026-02-30", period_week="2026-W09",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        )
    with pytest.raises(ValueError, match="A12_RISK_STATE_PERIOD_WEEK_MISMATCH"):
        PersistedAccountRiskState(
            period_day="2026-12-06", period_week="2026-W50",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        )


def test_a12_risk_state_store_rejects_day_and_week_period_regression(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(
        tmp_path / "risk-state.sqlite3", current_day_provider=lambda: date(2026, 12, 7),
    )
    store.save(PersistedAccountRiskState(
        period_day="2026-12-07", period_week="2026-W50",
        daily_realized_loss_krw=500_000, weekly_realized_loss_krw=900_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    with pytest.raises(ValueError, match="A12_RISK_STATE_PERIOD_REGRESSION"):
        store.save(PersistedAccountRiskState(
            period_day="2026-12-06", period_week="2026-W49",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_store_allows_only_forward_period_counter_resets(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(
        tmp_path / "risk-state.sqlite3", current_day_provider=lambda: date(2026, 12, 7),
    )
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=500_000, weekly_realized_loss_krw=900_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    next_day_same_week = PersistedAccountRiskState(
        period_day="2026-12-07", period_week="2026-W50",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    )
    assert store.save(next_day_same_week) == next_day_same_week


def test_a12_risk_state_store_preserves_weekly_loss_when_daily_period_rolls(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "risk-state.sqlite3")
    store.save(PersistedAccountRiskState(
        period_day="2026-12-01", period_week="2026-W49",
        daily_realized_loss_krw=300_000, weekly_realized_loss_krw=700_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    next_day = PersistedAccountRiskState(
        period_day="2026-12-02", period_week="2026-W49",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=700_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    )
    assert store.save(next_day) == next_day


def test_a12_risk_state_store_rejects_weekly_loss_reset_inside_same_week(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "risk-state.sqlite3")
    store.save(PersistedAccountRiskState(
        period_day="2026-12-01", period_week="2026-W49",
        daily_realized_loss_krw=300_000, weekly_realized_loss_krw=700_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    with pytest.raises(ValueError, match="A12_RISK_STATE_LOSS_REGRESSION"):
        store.save(PersistedAccountRiskState(
            period_day="2026-12-02", period_week="2026-W49",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_store_refuses_to_overwrite_corrupt_persisted_state(tmp_path):
    import sqlite3

    path = tmp_path / "risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(
        path, current_day_provider=lambda: date(2026, 12, 7),
    )
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=100_000, weekly_realized_loss_krw=200_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=True,
        stop_reason="MAX_DRAWDOWN_10_PERCENT",
    ))
    with sqlite3.connect(path) as db:
        db.execute(
            f"UPDATE {store.TABLE} SET payload_sha256=? WHERE singleton=1",
            ("0" * 64,),
        )
    with pytest.raises(RuntimeError, match="A12_RISK_STATE_CHECKSUM_MISMATCH"):
        store.save(PersistedAccountRiskState(
            period_day="2026-12-07", period_week="2026-W50",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_store_stop_latch_survives_daily_and_weekly_rollover(tmp_path):
    store = SqliteValidationOnlyAccountRiskStateStore(
        tmp_path / "risk-state.sqlite3", current_day_provider=lambda: date(2026, 12, 7),
    )
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=2_000_000, weekly_realized_loss_krw=5_000_000,
        peak_equity_krw=100_000_000, drawdown_stop_latched=True,
        stop_reason="MAX_DRAWDOWN_10_PERCENT",
    ))
    with pytest.raises(ValueError, match="A12_RISK_STATE_STOP_LATCH_CANNOT_CLEAR"):
        store.save(PersistedAccountRiskState(
            period_day="2026-12-07", period_week="2026-W50",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_store_rejects_future_period_before_counter_reset(tmp_path):
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    future_day = datetime.now(ZoneInfo("Asia/Seoul")).date() + timedelta(days=1)
    iso = future_day.isocalendar()
    store = SqliteValidationOnlyAccountRiskStateStore(tmp_path / "future-risk-state.sqlite3")
    with pytest.raises(ValueError, match="A12_RISK_STATE_PERIOD_IN_FUTURE"):
        store.save(PersistedAccountRiskState(
            period_day=future_day.isoformat(), period_week=f"{iso.year}-W{iso.week:02d}",
            daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000, drawdown_stop_latched=False,
            stop_reason=None,
        ))


def test_a12_risk_state_adapter_fails_closed_for_future_persisted_period(tmp_path):
    import hashlib
    import json
    import sqlite3
    from datetime import datetime, timedelta
    from types import SimpleNamespace
    from zoneinfo import ZoneInfo

    future_day = datetime.now(ZoneInfo("Asia/Seoul")).date() + timedelta(days=1)
    iso = future_day.isocalendar()

    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a12_validation_dynamic_risk_gate_adapter,
    )

    path = tmp_path / "future-risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    future = PersistedAccountRiskState(
        period_day=future_day.isoformat(), period_week=f"{iso.year}-W{iso.week:02d}",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    )
    payload = json.dumps(
        {
            "period_day": future.period_day,
            "period_week": future.period_week,
            "daily_realized_loss_krw": future.daily_realized_loss_krw,
            "weekly_realized_loss_krw": future.weekly_realized_loss_krw,
            "peak_equity_krw": future.peak_equity_krw,
            "drawdown_stop_latched": future.drawdown_stop_latched,
            "stop_reason": future.stop_reason,
        },
        sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    )
    with sqlite3.connect(path) as db:
        db.execute(
            f"INSERT INTO {store.TABLE}(singleton,payload,payload_sha256) VALUES(1,?,?)",
            (payload, hashlib.sha256(payload.encode("utf-8")).hexdigest()),
        )

    adapter = build_a12_validation_dynamic_risk_gate_adapter(risk_state_store=store)
    result = adapter.evaluate(SimpleNamespace(track_id="track6_daily_tail_insurance"), object(), object())

    assert result.verdict == "VALIDATION_ONLY_RISK_STATE_CORRUPT"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False


def test_a12_risk_state_load_invalidates_cached_entry_permission_when_row_disappears(tmp_path):
    import sqlite3

    path = tmp_path / "removed-risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    assert store.entry_blocked is False
    db = sqlite3.connect(path)
    try:
        db.execute(f"DELETE FROM {store.TABLE} WHERE singleton=1")
        db.commit()
    finally:
        db.close()

    assert store.load() is None
    assert store.entry_blocked is True


def test_a12_risk_state_load_invalidates_cached_entry_permission_on_checksum_error(tmp_path):
    import sqlite3

    path = tmp_path / "corrupt-risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(PersistedAccountRiskState(
        period_day="2026-12-06", period_week="2026-W49",
        daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
        peak_equity_krw=100_000_000, drawdown_stop_latched=False,
        stop_reason=None,
    ))
    assert store.entry_blocked is False
    db = sqlite3.connect(path)
    try:
        db.execute(f"UPDATE {store.TABLE} SET payload_sha256=? WHERE singleton=1", ("0" * 64,))
        db.commit()
    finally:
        db.close()

    with pytest.raises(RuntimeError, match="A12_RISK_STATE_CHECKSUM_MISMATCH"):
        store.load()
    assert store.entry_blocked is True
