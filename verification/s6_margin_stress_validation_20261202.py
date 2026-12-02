from __future__ import annotations

import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REPORT_PATH = ROOT / "reports" / "synth" / "A10_S6_MARGIN_STRESS_VALIDATION_20261202.json"

from environments.high_speed.validation_only_option_fee_model import (
    MODEL_ID,
    SOURCE_URL,
    calculate_conservative_exit_fee_reserve_krw,
    calculate_option_fee,
)

BASE_ENTRY_LEGS = (("PUT", Decimal("1.15")), ("CALL", Decimal("1.26")))
SYNTHETIC_MULTIPLIER_KRW = 250000
SYNTHETIC_QUANTITY = 1
MARGIN_OVERLAY_RATES = tuple(Decimal(value) for value in ("0", "0.10", "0.25", "0.50", "0.75", "1.00", "2.00"))


def _nonnegative_decimal(value) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError("S6_SYNTHETIC_MARGIN_OVERLAY_RATE_REQUIRED")
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("S6_SYNTHETIC_MARGIN_OVERLAY_RATE_INVALID") from exc
    if not result.is_finite() or result < 0:
        raise ValueError("S6_SYNTHETIC_MARGIN_OVERLAY_RATE_NONNEGATIVE_FINITE_REQUIRED")
    return result


def calculate_s6_margin_stress_case(additional_margin_rate) -> dict:
    """Model an explicitly hypothetical add-on over premium-and-fee funding.

    This is not an exchange/broker margin formula. The overlay is a sensitivity
    input only; it is never used to approve an account or an order.
    """
    rate = _nonnegative_decimal(additional_margin_rate)
    gross_premium = sum(
        (price * SYNTHETIC_MULTIPLIER_KRW * SYNTHETIC_QUANTITY for _leg, price in BASE_ENTRY_LEGS),
        Decimal("0"),
    )
    entry_fee_reserve = sum(
        int(calculate_option_fee(price, SYNTHETIC_MULTIPLIER_KRW, SYNTHETIC_QUANTITY)["total_fee_krw"])
        for _leg, price in BASE_ENTRY_LEGS
    )
    exit_fee_reserve = sum(
        calculate_conservative_exit_fee_reserve_krw(
            price, SYNTHETIC_MULTIPLIER_KRW, SYNTHETIC_QUANTITY,
        )
        for _leg, price in BASE_ENTRY_LEGS
    )
    fee_inclusive_funding_floor = gross_premium + Decimal(entry_fee_reserve + exit_fee_reserve)
    hypothetical_addon = gross_premium * rate
    hypothetical_total = fee_inclusive_funding_floor + hypothetical_addon
    return {
        "hypothetical_additional_margin_rate_of_gross_premium": str(rate),
        "gross_premium_krw": str(gross_premium.quantize(Decimal("0.01"))),
        "entry_fee_reserve_krw": entry_fee_reserve,
        "conservative_exit_fee_reserve_krw": exit_fee_reserve,
        "premium_and_fee_funding_floor_krw": str(fee_inclusive_funding_floor.quantize(Decimal("0.01"))),
        "hypothetical_additional_margin_krw": str(hypothetical_addon.quantize(Decimal("0.01"))),
        "hypothetical_total_funding_sensitivity_krw": str(hypothetical_total.quantize(Decimal("0.01"))),
        "operational_admission": "NOT_EVALUATED",
    }


def build_s6_margin_stress_report() -> dict:
    cases = [calculate_s6_margin_stress_case(rate) for rate in MARGIN_OVERLAY_RATES]
    return {
        "schema_version": "a10-s6-margin-stress-validation-v1",
        "date_kst": "2026-12-02",
        "base_project200_head": "e2f8920ae94316034cfdd9e54d325be62969f5b0",
        "work_branch": "work/a10-s6-margin-stress-20261202",
        "scope": "A10 Stage 6-8 S6 validation-only margin sensitivity",
        "validation_only": True,
        "runtime_eligible": False,
        "allow_kis_api": False,
        "allow_live_orders": False,
        "allow_real_account": False,
        "margin_model_status": "SYNTHETIC_ASSUMPTION_ONLY",
        "account_specific_margin_required_krw": None,
        "broker_margin_schedule_verified": False,
        "fee_model_id": MODEL_ID,
        "fee_source_url": SOURCE_URL,
        "synthetic_contract_multiplier_krw": SYNTHETIC_MULTIPLIER_KRW,
        "synthetic_quantity_per_leg": SYNTHETIC_QUANTITY,
        "entry_pair": [{"leg": leg, "premium_points": str(price)} for leg, price in BASE_ENTRY_LEGS],
        "model": {
            "funding_floor_formula": "gross option premium + public-reference entry fee + conservative exit-fee reserve",
            "hypothetical_overlay_formula": "gross option premium * user-independent synthetic add-on rate",
            "total_sensitivity_formula": "funding floor + hypothetical additional margin overlay",
            "overlay_rates": [str(rate) for rate in MARGIN_OVERLAY_RATES],
            "overlay_semantics": "hypothetical collateral add-on only; not an exchange or broker margin rate",
            "currency": "KRW",
        },
        "not_used_as_authority": {
            "virtual_futures_margin_engine": True,
            "broker_margin_schedule_or_account_snapshot": True,
            "account_capital_or_available_cash": True,
            "operational_risk_profile": True,
        },
        "not_modeled": {
            "actual_option_buyer_margin_or_premium_settlement_rule": True,
            "broker_account_specific_initial_or_maintenance_margin": True,
            "portfolio_offset_or_spread_margin_benefit": True,
            "intraday_margin_change_or_margin_call": True,
            "tax": True,
            "actual_contract_multiplier_and_tradability": True,
        },
        "cases": cases,
        "interpretation": [
            "The premium-and-fee funding floor is a synthetic calculation using the existing validation-only public fee reference and synthetic multiplier.",
            "The add-on rates are stress assumptions only; they are not observed, official, or recommended operating margin rates.",
            "No account capital, free cash, broker margin requirement, or operational admission decision is inferred or evaluated.",
            "The generic Virtual futures MarginEngine is deliberately not reused as an option margin authority.",
            "Actual broker margin and option premium settlement remain OPEN; null is not treated as zero.",
        ],
        "final_status": "VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE",
    }


def main() -> None:
    report = build_s6_margin_stress_report()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"REPORT={REPORT_PATH.relative_to(ROOT).as_posix()}")
    for case in report["cases"]:
        print(
            f"overlay={case['hypothetical_additional_margin_rate_of_gross_premium']} "
            f"addon_krw={case['hypothetical_additional_margin_krw']} "
            f"total_funding_krw={case['hypothetical_total_funding_sensitivity_krw']}"
        )


if __name__ == "__main__":
    main()