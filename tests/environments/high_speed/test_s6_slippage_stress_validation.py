import pytest

from verification.s6_slippage_stress_validation_20261202 import (
    build_s6_slippage_stress_report,
    calculate_s6_slippage_stress_case,
)


def test_zero_slippage_matches_fee_inclusive_s6_baseline():
    case = calculate_s6_slippage_stress_case(0)
    assert case["gross_premium_krw"] == "602500.00"
    assert case["entry_fee_reserve_krw"] == 2383
    assert case["conservative_exit_fee_reserve_krw"] == 2383
    assert case["max_loss_reserve_krw"] == "607266.00"
    assert case["headroom_krw"] == "15234.00"


def test_250_bps_synthetic_entry_slippage_is_within_cap_by_small_headroom():
    case = calculate_s6_slippage_stress_case(250)
    assert case["entry_slippage_cost_krw"] == "15062.50"
    assert case["max_loss_reserve_krw"] == "622448.50"
    assert case["headroom_krw"] == "51.50"
    assert case["within_validation_cap"] is True


def test_300_bps_synthetic_entry_slippage_exceeds_validation_cap():
    case = calculate_s6_slippage_stress_case(300)
    assert case["max_loss_reserve_krw"] == "625483.00"
    assert case["cap_overage_krw"] == "2983.00"
    assert case["within_validation_cap"] is False


@pytest.mark.parametrize("invalid", [-1, 1.5, True])
def test_slippage_stress_rejects_invalid_bps(invalid):
    with pytest.raises(ValueError, match="S6_SYNTHETIC_SLIPPAGE_BPS_MUST_BE_NON_NEGATIVE_INTEGER"):
        calculate_s6_slippage_stress_case(invalid)


def test_report_is_validation_only_and_explicitly_leaves_actual_costs_open():
    report = build_s6_slippage_stress_report()
    assert report["validation_only"] is True
    assert report["runtime_eligible"] is False
    assert report["allow_kis_api"] is False
    assert report["allow_live_orders"] is False
    assert report["not_modeled"]["exit_slippage"] is True
    assert report["not_modeled"]["broker_margin"] is True
    assert report["not_modeled"]["tax"] is True
