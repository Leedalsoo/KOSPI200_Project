from decimal import Decimal

import pytest

from verification.s6_tax_boundary_validation_20261202 import (
    build_s6_tax_boundary_report,
    calculate_annual_derivatives_tax_sensitivity,
)


def test_annual_taxable_gain_below_basic_deduction_has_no_tax():
    result = calculate_annual_derivatives_tax_sensitivity(2026, Decimal(2400000))
    assert result["annual_basic_deduction_krw"] == "2500000.00"
    assert result["taxable_base_krw"] == "0.00"
    assert result["capital_gains_tax_krw"] == "0.00"
    assert result["local_income_tax_krw"] == "0.00"
    assert result["combined_tax_sensitivity_krw"] == "0.00"


def test_annual_tax_uses_2500000_deduction_and_separate_10_plus_1_percent():
    result = calculate_annual_derivatives_tax_sensitivity(2026, Decimal(4000000))
    assert result["taxable_base_krw"] == "1500000.00"
    assert result["capital_gains_tax_krw"] == "150000.00"
    assert result["local_income_tax_krw"] == "15000.00"
    assert result["combined_tax_sensitivity_krw"] == "165000.00"


def test_annual_derivatives_loss_is_not_carried_into_next_tax_year():
    loss = calculate_annual_derivatives_tax_sensitivity(2026, Decimal(-1000000))
    next_year = calculate_annual_derivatives_tax_sensitivity(2027, Decimal(4000000))
    assert loss["taxable_base_krw"] == "0.00"
    assert next_year["taxable_base_krw"] == "1500000.00"
    assert next_year["loss_carryforward_applied_krw"] == "0.00"


def test_tax_is_annual_not_added_to_execution_fee_or_realized_fill_pnl():
    report = build_s6_tax_boundary_report()
    assert report["tax_accounting_period"] == "ANNUAL"
    assert report["execution_fee_integration"] is False
    assert report["per_trade_tax_charge_krw"] is None
    assert report["runtime_eligible"] is False
    assert report["allow_live_orders"] is False


def test_annual_tax_report_labels_synthetic_examples_as_non_authoritative():
    report = build_s6_tax_boundary_report()
    assert report["validation_only"] is True
    assert report["tax_model_status"] == "STATUTORY_RATE_SENSITIVITY_ONLY"
    assert report["account_specific_tax_liability_krw"] is None
    assert len(report["cases"]) == 4


@pytest.mark.parametrize("value", [None, True, "NaN", "Infinity", "not-a-number"])
def test_tax_model_rejects_missing_or_nonfinite_annual_gain(value):
    with pytest.raises(ValueError):
        calculate_annual_derivatives_tax_sensitivity(2026, value)


@pytest.mark.parametrize("tax_year", [None, True, 0, 20260, "2026"])
def test_tax_model_rejects_invalid_tax_year(tax_year):
    with pytest.raises(ValueError):
        calculate_annual_derivatives_tax_sensitivity(tax_year, Decimal(4000000))


