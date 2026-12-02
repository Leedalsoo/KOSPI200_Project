from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REPORT_PATH = ROOT / "reports" / "synth" / "A10_S6_EXIT_SLIPPAGE_STRESS_VALIDATION_20261202.json"

from environments.high_speed.validation_only_option_fee_model import (
    MODEL_ID,
    SOURCE_URL,
    calculate_option_fee,
)

BASE_ENTRY_LEGS = (("PUT", Decimal("1.15")), ("CALL", Decimal("1.26")))
SYNTHETIC_MULTIPLIER_KRW = 250000
SYNTHETIC_QUANTITY = 1
EXIT_MARK_SCENARIOS = (
    ("deep_decay", "0.20", "0.20"),
    ("below_0_42_fee_tier", "0.41", "0.41"),
    ("mid_decay", "0.80", "0.80"),
    ("near_entry", "1.15", "1.26"),
    ("favorable", "1.50", "1.60"),
    ("above_2_47_fee_tier", "2.47", "2.47"),
)
EXIT_SLIPPAGE_BPS_SCENARIOS = (0, 25, 50, 100, 250, 300, 350, 500)
BPS_DENOMINATOR = Decimal("10000")


def _positive_decimal(value, error_code: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(error_code)
    try:
        result = Decimal(str(value))
    except Exception as exc:
        raise ValueError(error_code) from exc
    if not result.is_finite() or result <= 0:
        raise ValueError(error_code)
    return result


def calculate_s6_exit_slippage_case(
    scenario_name: str,
    put_exit_mark,
    call_exit_mark,
    slippage_bps: int,
) -> dict:
    """Apply synthetic adverse SELL-close slippage to assumed option marks."""
    if (not isinstance(slippage_bps, int) or isinstance(slippage_bps, bool)
            or slippage_bps < 0 or slippage_bps >= 10000):
        raise ValueError("S6_SYNTHETIC_EXIT_SLIPPAGE_BPS_INVALID")
    if not isinstance(scenario_name, str) or not scenario_name.strip():
        raise ValueError("S6_SYNTHETIC_EXIT_SCENARIO_NAME_REQUIRED")

    marks = {
        "PUT": _positive_decimal(put_exit_mark, "S6_SYNTHETIC_EXIT_MARK_MUST_BE_POSITIVE"),
        "CALL": _positive_decimal(call_exit_mark, "S6_SYNTHETIC_EXIT_MARK_MUST_BE_POSITIVE"),
    }
    adverse_factor = Decimal(1) - Decimal(slippage_bps) / BPS_DENOMINATOR
    gross_entry_cost = Decimal(0)
    gross_exit_mark_value = Decimal(0)
    gross_exit_proceeds = Decimal(0)
    entry_fee_krw = 0
    exit_fee_krw = 0
    legs = []

    for leg_name, entry_price in BASE_ENTRY_LEGS:
        mark_price = marks[leg_name]
        execution_price = mark_price * adverse_factor
        multiplier = SYNTHETIC_MULTIPLIER_KRW
        quantity = SYNTHETIC_QUANTITY
        entry_notional = entry_price * multiplier * quantity
        mark_notional = mark_price * multiplier * quantity
        exit_notional = execution_price * multiplier * quantity
        entry_fee = int(calculate_option_fee(entry_price, multiplier, quantity)["total_fee_krw"])
        exit_fee = int(calculate_option_fee(execution_price, multiplier, quantity)["total_fee_krw"])

        gross_entry_cost += entry_notional
        gross_exit_mark_value += mark_notional
        gross_exit_proceeds += exit_notional
        entry_fee_krw += entry_fee
        exit_fee_krw += exit_fee
        legs.append({
            "leg": leg_name,
            "entry_premium_points": str(entry_price),
            "assumed_exit_mark_points": str(mark_price),
            "synthetic_adverse_sell_execution_points": str(execution_price),
            "gross_exit_mark_value_krw": str(mark_notional.quantize(Decimal("0.01"))),
            "gross_exit_proceeds_krw": str(exit_notional.quantize(Decimal("0.01"))),
            "entry_fee_krw": entry_fee,
            "exit_fee_krw": exit_fee,
        })

    exit_slippage_cost = gross_exit_mark_value - gross_exit_proceeds
    total_fees = entry_fee_krw + exit_fee_krw
    net_pnl = gross_exit_proceeds - gross_entry_cost - Decimal(total_fees)
    return {
        "scenario": scenario_name,
        "exit_slippage_bps": slippage_bps,
        "slippage_semantics": "synthetic adverse SELL execution discount; bps of assumed exit mark, not ticks",
        "gross_entry_cost_krw": str(gross_entry_cost.quantize(Decimal("0.01"))),
        "gross_exit_mark_value_krw": str(gross_exit_mark_value.quantize(Decimal("0.01"))),
        "gross_exit_proceeds_krw": str(gross_exit_proceeds.quantize(Decimal("0.01"))),
        "exit_slippage_cost_krw": str(exit_slippage_cost.quantize(Decimal("0.01"))),
        "entry_fee_krw": entry_fee_krw,
        "exit_fee_krw": exit_fee_krw,
        "total_fee_krw": total_fees,
        "net_realized_pnl_krw": str(net_pnl.quantize(Decimal("0.01"))),
        "legs": legs,
    }


def build_s6_exit_slippage_stress_report() -> dict:
    cases = [
        calculate_s6_exit_slippage_case(name, put_mark, call_mark, bps)
        for name, put_mark, call_mark in EXIT_MARK_SCENARIOS
        for bps in EXIT_SLIPPAGE_BPS_SCENARIOS
    ]
    return {
        "schema_version": "a10-s6-exit-slippage-stress-validation-v1",
        "validation_only": True,
        "runtime_eligible": False,
        "allow_kis_api": False,
        "allow_live_orders": False,
        "fee_model_id": MODEL_ID,
        "fee_source_url": SOURCE_URL,
        "scenario_provenance": "synthetic assumed exit marks and synthetic adverse SELL execution discounts; no observed quote or fill samples",
        "synthetic_contract_multiplier_krw": SYNTHETIC_MULTIPLIER_KRW,
        "synthetic_quantity_per_leg": SYNTHETIC_QUANTITY,
        "entry_pair": [{"leg": name, "premium_points": str(price)} for name, price in BASE_ENTRY_LEGS],
        "model": {
            "side": "SELL close only",
            "unit": "relative basis points of assumed exit mark",
            "exit_mark_scenarios": [
                {"scenario": name, "put_mark_points": put_mark, "call_mark_points": call_mark}
                for name, put_mark, call_mark in EXIT_MARK_SCENARIOS
            ],
            "slippage_bps_scenarios": list(EXIT_SLIPPAGE_BPS_SCENARIOS),
            "not_a_tick_size_or_operational_threshold": True,
            "pnl_formula": "gross exit proceeds - gross entry cost - entry fees - exit fees",
        },
        "not_modeled": {
            "observed_bid_ask_spread": True,
            "observed_fill_slippage": True,
            "market_impact": True,
            "intraday_path_or_option_valuation": True,
            "authoritative_contract_multiplier": True,
            "account_specific_fee_tier": True,
            "broker_margin": True,
            "tax": True,
        },
        "cases": cases,
        "interpretation": [
            "Each exit mark is an explicit synthetic scenario input, not a forecast or observed market price.",
            "Adverse SELL slippage reduces gross exit proceeds; execution fees are recalculated at the stressed execution price.",
            "The results are realized-PnL sensitivity only and do not change the max-loss admission reserve or establish an operational slippage threshold.",
        ],
    }


def main() -> None:
    report = build_s6_exit_slippage_stress_report()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"REPORT={REPORT_PATH.relative_to(ROOT).as_posix()}")
    for case in report["cases"]:
        if case["exit_slippage_bps"] in (0, 250, 500):
            print(
                f"scenario={case['scenario']} bps={case['exit_slippage_bps']} "
                f"net_pnl={case['net_realized_pnl_krw']} "
                f"slippage_cost={case['exit_slippage_cost_krw']}"
            )


if __name__ == "__main__":
    main()




