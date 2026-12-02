from decimal import Decimal

import pytest

from verification.s6_margin_stress_validation_20261202 import (
    MARGIN_OVERLAY_RATES,
    build_s6_margin_stress_report,
    calculate_s6_margin_stress_case,
)


def test_margin_stress_grid_is_explicitly_synthetic_and_not_operational():
    report = build_s6_margin_stress_report()
    assert report["validation_only"] is True
    assert report["runtime_eligible"] is False
    assert report["allow_kis_api"] is False
    assert report["allow_live_orders"] is False
    assert report["margin_model_status"] == "SYNTHETIC_ASSUMPTION_ONLY"
    assert report["account_specific_margin_required_krw"] is None
    assert len(report["cases"]) == len(MARGIN_OVERLAY_RATES) == 7
    assert all(case["operational_admission"] == "NOT_EVALUATED" for case in report["cases"])


def test_s6_margin_base_pair_uses_premium_and_existing_fee_reserve():
    case = calculate_s6_margin_stress_case(Decimal("0"))
    assert case["gross_premium_krw"] == "602500.00"
    assert case["entry_fee_reserve_krw"] == 2383
    assert case["conservative_exit_fee_reserve_krw"] == 2383
    assert case["premium_and_fee_funding_floor_krw"] == "607266.00"
    assert case["hypothetical_additional_margin_krw"] == "0.00"
    assert case["hypothetical_total_funding_sensitivity_krw"] == "607266.00"


@pytest.mark.parametrize(
    ("rate", "expected_addon", "expected_total"),
    [
        ("0.25", "150625.00", "757891.00"),
        ("0.50", "301250.00", "908516.00"),
        ("1.00", "602500.00", "1209766.00"),
        ("2.00", "1205000.00", "1812266.00"),
    ],
)
def test_s6_margin_overlay_is_additive_and_monotonic(rate, expected_addon, expected_total):
    case = calculate_s6_margin_stress_case(Decimal(rate))
    assert case["hypothetical_additional_margin_krw"] == expected_addon
    assert case["hypothetical_total_funding_sensitivity_krw"] == expected_total


@pytest.mark.parametrize("rate", [None, True, -0.01, "NaN", "Infinity"])
def test_s6_margin_overlay_rejects_unknown_or_invalid_assumptions(rate):
    with pytest.raises(ValueError):
        calculate_s6_margin_stress_case(rate)


def test_s6_margin_report_does_not_substitute_virtual_futures_margin_engine():
    report = build_s6_margin_stress_report()
    assert report["not_used_as_authority"]["virtual_futures_margin_engine"] is True
    assert report["not_used_as_authority"]["broker_margin_schedule_or_account_snapshot"] is True
    assert report["not_modeled"]["actual_option_buyer_margin_or_premium_settlement_rule"] is True