import pytest

from verification.s6_exit_slippage_stress_validation_20261202 import (
    EXIT_MARK_SCENARIOS,
    EXIT_SLIPPAGE_BPS_SCENARIOS,
    build_s6_exit_slippage_stress_report,
    calculate_s6_exit_slippage_case,
)


def test_zero_exit_slippage_uses_mark_proceeds_and_both_execution_fees():
    case = calculate_s6_exit_slippage_case("flat_pair", "1.15", "1.26", 0)
    assert case["gross_exit_mark_value_krw"] == "602500.00"
    assert case["gross_exit_proceeds_krw"] == "602500.00"
    assert case["exit_slippage_cost_krw"] == "0.00"
    assert case["entry_fee_krw"] == 2383
    assert case["exit_fee_krw"] == 2383
    assert case["net_realized_pnl_krw"] == "-4766.00"


def test_adverse_exit_slippage_reduces_net_realized_pnl():
    values = [
        calculate_s6_exit_slippage_case("flat_pair", "1.15", "1.26", bps)["net_realized_pnl_krw"]
        for bps in EXIT_SLIPPAGE_BPS_SCENARIOS
    ]
    assert values == sorted(values, key=lambda value: float(value), reverse=True)


@pytest.mark.parametrize("invalid", [-1, 1.5, True, 10000])
def test_exit_slippage_rejects_invalid_bps(invalid):
    with pytest.raises(ValueError, match="S6_SYNTHETIC_EXIT_SLIPPAGE_BPS_INVALID"):
        calculate_s6_exit_slippage_case("flat_pair", "1.15", "1.26", invalid)


@pytest.mark.parametrize(
    "put_mark,call_mark",
    [("0", "1.0"), ("-0.1", "1.0"), ("1.0", "0")],
)
def test_exit_slippage_rejects_non_positive_marks(put_mark, call_mark):
    with pytest.raises(ValueError, match="S6_SYNTHETIC_EXIT_MARK_MUST_BE_POSITIVE"):
        calculate_s6_exit_slippage_case("bad_mark", put_mark, call_mark, 0)


def test_report_is_validation_only_and_covers_every_mark_and_bps_pair():
    report = build_s6_exit_slippage_stress_report()
    assert report["validation_only"] is True
    assert report["runtime_eligible"] is False
    assert report["allow_kis_api"] is False
    assert report["allow_live_orders"] is False
    assert len(report["cases"]) == len(EXIT_MARK_SCENARIOS) * len(EXIT_SLIPPAGE_BPS_SCENARIOS)
    assert report["model"]["side"] == "SELL close only"
    assert report["not_modeled"]["observed_bid_ask_spread"] is True
    assert report["not_modeled"]["market_impact"] is True\n