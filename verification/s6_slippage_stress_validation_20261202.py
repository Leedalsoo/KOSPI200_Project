from __future__ import annotations

import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from environments.high_speed.validation_only_option_fee_model import (
    MODEL_ID,
    SOURCE_URL,
    calculate_conservative_exit_fee_reserve_krw,
    calculate_option_fee,
)

REPORT_PATH = ROOT / "reports" / "synth" / "A10_S6_SLIPPAGE_STRESS_VALIDATION_20261202.json"
BASE_LEGS = (("PUT", Decimal("1.15")), ("CALL", Decimal("1.26")))
SYNTHETIC_MULTIPLIER_KRW = 250000
SYNTHETIC_QUANTITY = 1
VALIDATION_MAX_LOSS_CAP_KRW = Decimal("622500")
SLIPPAGE_BPS_SCENARIOS = (0, 25, 50, 100, 250, 300, 350, 500)
BPS_DENOMINATOR = Decimal("10000")


def calculate_s6_slippage_stress_case(slippage_bps: int) -> dict:
    """Stress BUY entry premiums by a synthetic relative-bps uplift; never a live estimate."""
    if isinstance(slippage_bps, bool) or not isinstance(slippage_bps, int) or slippage_bps < 0:
        raise ValueError("S6_SYNTHETIC_SLIPPAGE_BPS_MUST_BE_NON_NEGATIVE_INTEGER")

    factor = Decimal(1) + Decimal(slippage_bps) / BPS_DENOMINATOR
    gross_premium = Decimal(0)
    base_gross_premium = Decimal(0)
    entry_fee_reserve = 0
    exit_fee_reserve = 0
    legs = []

    for leg_name, base_price in BASE_LEGS:
        adjusted_price = base_price * factor
        base_notional = base_price * SYNTHETIC_MULTIPLIER_KRW * SYNTHETIC_QUANTITY
        adjusted_notional = adjusted_price * SYNTHETIC_MULTIPLIER_KRW * SYNTHETIC_QUANTITY
        entry_fee = int(calculate_option_fee(
            adjusted_price, SYNTHETIC_MULTIPLIER_KRW, SYNTHETIC_QUANTITY,
        )["total_fee_krw"])
        exit_fee = calculate_conservative_exit_fee_reserve_krw(
            adjusted_price, SYNTHETIC_MULTIPLIER_KRW, SYNTHETIC_QUANTITY,
        )
        base_gross_premium += base_notional
        gross_premium += adjusted_notional
        entry_fee_reserve += entry_fee
        exit_fee_reserve += exit_fee
        legs.append({
            "leg": leg_name,
            "base_premium_points": str(base_price),
            "synthetic_adverse_entry_premium_points": str(adjusted_price),
            "gross_premium_krw": str(adjusted_notional.quantize(Decimal("0.01"))),
            "entry_fee_krw": entry_fee,
            "conservative_exit_fee_reserve_krw": exit_fee,
        })

    entry_slippage_cost = gross_premium - base_gross_premium
    max_loss_reserve = gross_premium + entry_fee_reserve + exit_fee_reserve
    headroom = VALIDATION_MAX_LOSS_CAP_KRW - max_loss_reserve
    return {
        "slippage_bps": slippage_bps,
        "slippage_semantics": "synthetic BUY entry premium uplift; bps of premium, not ticks",
        "gross_premium_krw": str(gross_premium.quantize(Decimal("0.01"))),
        "entry_slippage_cost_krw": str(entry_slippage_cost.quantize(Decimal("0.01"))),
        "entry_fee_reserve_krw": entry_fee_reserve,
        "conservative_exit_fee_reserve_krw": exit_fee_reserve,
        "max_loss_reserve_krw": str(max_loss_reserve.quantize(Decimal("0.01"))),
        "validation_max_loss_cap_krw": str(VALIDATION_MAX_LOSS_CAP_KRW),
        "headroom_krw": str(headroom.quantize(Decimal("0.01"))),
        "cap_overage_krw": str(max(Decimal(0), -headroom).quantize(Decimal("0.01"))),
        "within_validation_cap": max_loss_reserve <= VALIDATION_MAX_LOSS_CAP_KRW,
        "legs": legs,
    }


def build_s6_slippage_stress_report() -> dict:
    cases = [calculate_s6_slippage_stress_case(value) for value in SLIPPAGE_BPS_SCENARIOS]
    return {
        "schema_version": "a10-s6-slippage-stress-validation-v1",
        "validation_only": True,
        "runtime_eligible": False,
        "allow_kis_api": False,
        "allow_live_orders": False,
        "fee_model_id": MODEL_ID,
        "fee_source_url": SOURCE_URL,
        "scenario_provenance": "synthetic sensitivity grid; no observed spread, fills, or slippage samples",
        "synthetic_contract_multiplier_krw": SYNTHETIC_MULTIPLIER_KRW,
        "synthetic_quantity_per_leg": SYNTHETIC_QUANTITY,
        "base_pair": [{"leg": name, "premium_points": str(price)} for name, price in BASE_LEGS],
        "slippage_model": {
            "side": "BUY entry only",
            "unit": "relative basis points of option premium",
            "scenarios_bps": list(SLIPPAGE_BPS_SCENARIOS),
            "not_a_tick_size_or_operational_threshold": True,
        },
        "not_modeled": {
            "observed_bid_ask_spread": True,
            "exit_slippage": True,
            "market_impact": True,
            "account_specific_fee_tier": True,
            "authoritative_contract_multiplier": True,
            "broker_margin": True,
            "tax": True,
        },
        "cases": cases,
        "interpretation": [
            "At 250 bps, the synthetic fee-inclusive reserve remains within the validation cap by KRW 51.50.",
            "At 300 bps, the synthetic fee-inclusive reserve exceeds the validation cap by KRW 2,983.00.",
            "These results are sensitivity evidence only; they do not establish actual slippage, tick validity, margin, account fee tier, or live eligibility.",
        ],
    }


def main() -> None:
    report = build_s6_slippage_stress_report()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"REPORT={REPORT_PATH.relative_to(ROOT).as_posix()}")
    for case in report["cases"]:
        print(
            f"bps={case['slippage_bps']} max_loss={case['max_loss_reserve_krw']} "
            f"headroom={case['headroom_krw']} within_cap={case['within_validation_cap']}"
        )


if __name__ == "__main__":
    main()