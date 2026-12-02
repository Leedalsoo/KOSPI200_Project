from __future__ import annotations

import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REPORT_PATH = ROOT / "reports" / "synth" / "A10_S6_TAX_BOUNDARY_VALIDATION_20261202.json"

ANNUAL_BASIC_DEDUCTION_KRW = Decimal(2500000)
CAPITAL_GAINS_TAX_RATE = Decimal("0.10")
LOCAL_INCOME_TAX_RATE = Decimal("0.01")


def _annual_net_gain(value) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError("S6_ANNUAL_DERIVATIVES_NET_GAIN_REQUIRED")
    try:
        amount = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("S6_ANNUAL_DERIVATIVES_NET_GAIN_INVALID") from exc
    if not amount.is_finite():
        raise ValueError("S6_ANNUAL_DERIVATIVES_NET_GAIN_FINITE_REQUIRED")
    return amount


def _tax_year(value) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1900 <= value <= 9999:
        raise ValueError("S6_TAX_YEAR_INVALID")
    return value


def _money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01")))


def calculate_annual_derivatives_tax_sensitivity(tax_year, annual_net_derivatives_gain_krw) -> dict:
    """Calculate a statutory-rate sensitivity from a precomputed annual net gain.

    Upstream trade classification, settlement-date attribution, FIFO matching,
    deductible direct expenses, and domestic/foreign netting are intentionally
    outside this validation-only calculator.
    """
    year = _tax_year(tax_year)
    annual_net_gain = _annual_net_gain(annual_net_derivatives_gain_krw)
    taxable_base = max(Decimal(0), annual_net_gain - ANNUAL_BASIC_DEDUCTION_KRW)
    capital_gains_tax = taxable_base * CAPITAL_GAINS_TAX_RATE
    local_income_tax = taxable_base * LOCAL_INCOME_TAX_RATE
    return {
        "tax_year": year,
        "annual_net_derivatives_gain_before_basic_deduction_krw": _money(annual_net_gain),
        "annual_basic_deduction_krw": _money(ANNUAL_BASIC_DEDUCTION_KRW),
        "taxable_base_krw": _money(taxable_base),
        "capital_gains_tax_rate": str(CAPITAL_GAINS_TAX_RATE),
        "capital_gains_tax_krw": _money(capital_gains_tax),
        "local_income_tax_rate": str(LOCAL_INCOME_TAX_RATE),
        "local_income_tax_krw": _money(local_income_tax),
        "combined_tax_sensitivity_krw": _money(capital_gains_tax + local_income_tax),
        "loss_carryforward_applied_krw": "0.00",
        "per_trade_tax_charge_krw": None,
        "tax_accounting_period": "ANNUAL",
        "operational_tax_liability": "NOT_EVALUATED",
    }


def build_s6_tax_boundary_report() -> dict:
    examples = (
        ("below_deduction", Decimal(2400000)),
        ("deduction_boundary", Decimal(2500000)),
        ("above_deduction", Decimal(4000000)),
        ("annual_loss", Decimal(-1000000)),
    )
    return {
        "schema_version": "a10-s6-tax-boundary-validation-v1",
        "date_kst": "2026-12-02",
        "base_project200_head": "4fbae6dcd312e98cd2c5d5f71fbb324cf96979af",
        "work_branch": "work/a10-s6-tax-boundary-20261202",
        "scope": "A10 Stage 6-8 S6 annual derivatives tax boundary; validation-only",
        "validation_only": True,
        "runtime_eligible": False,
        "allow_kis_api": False,
        "allow_live_orders": False,
        "allow_real_account": False,
        "tax_model_status": "STATUTORY_RATE_SENSITIVITY_ONLY",
        "account_specific_tax_liability_krw": None,
        "tax_accounting_period": "ANNUAL",
        "annual_netting": "DOMESTIC_AND_FOREIGN_DERIVATIVES_NETTED_UPSTREAM",
        "annual_basic_deduction_krw": str(ANNUAL_BASIC_DEDUCTION_KRW),
        "capital_gains_tax_rate": str(CAPITAL_GAINS_TAX_RATE),
        "local_income_tax_rate": str(LOCAL_INCOME_TAX_RATE),
        "execution_fee_integration": False,
        "per_trade_tax_charge_krw": None,
        "legal_references": {
            "income_tax_enforcement_decree_article_167_9": "https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lspttninfSeq=126601",
            "local_tax_enforcement_decree_article_100": "https://www.law.go.kr/LSW/lsPdfPrint.do?ancYnChk=0&bylChaChk=N&efGubun=Y&efYd=20261001&joAllCheck=Y&joEfOutPutYn=on&lsiSeq=290815&mokChaChk=N",
            "nts_derivatives_capital_gains_guide": "https://www.nts.go.kr/tax/sub/1.5.4.%ED%8C%8C%EC%83%9D%EC%83%81%ED%92%88%EC%97%90%20%EB%8C%80%ED%95%9C%20%EC%96%91%EB%8F%84%EC%86%8C%EB%93%9D%EC%84%B8%20%EC%8B%A0%EA%B3%A0%EB%82%A9%EB%B6%80%20%EC%95%88%EB%82%B4.html",
        },
        "model_boundary": {
            "input_definition": "precomputed annual net taxable derivatives gain before the annual basic deduction",
            "upstream_required": [
                "settlement-date tax-year attribution",
                "contract-level FIFO matching",
                "tax-eligible direct expense classification",
                "domestic and foreign derivatives annual netting",
                "taxpayer residency and product tax classification",
            ],
            "loss_carryforward": "NOT_APPLIED; annual derivative losses are not carried to a later year",
            "rounding": "Decimal arithmetic retained; statutory filing-rounding details not modeled",
            "execution_fee": "Deductible direct expenses belong in upstream annual taxable-gain computation; never add annual income tax to each fill fee",
        },
        "not_modeled": {
            "account_specific_tax_liability": True,
            "contract_level_fifo_or_settlement_date_reconstruction": True,
            "taxpayer_residency_or_personal_tax_status": True,
            "broker_tax_statement_reconciliation": True,
            "tax_filing_or_payment": True,
            "filing_rounding_and_adjustments": True,
        },
        "cases": [
            {
                "case": name,
                **calculate_annual_derivatives_tax_sensitivity(2026, gain),
            }
            for name, gain in examples
        ],
        "interpretation": [
            "The 10% national capital-gains rate and 1% local income-tax rate are separate statutory-rate inputs for the current legal references.",
            "The annual 2.5m KRW basic deduction is applied once to the annual net derivatives gain; domestic and foreign derivative gains are netted upstream.",
            "The calculation is an illustrative annual tax sensitivity, not per-trade withholding, an execution fee, a broker tax statement, or a personal tax assessment.",
            "No loss carryforward is applied. No account-specific tax liability or operational admission decision is inferred.",
        ],
        "final_status": "VALIDATION_ONLY_SCOPE_PARTIAL / NOT_READY_FOR_LIVE",
    }


def main() -> None:
    report = build_s6_tax_boundary_report()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"REPORT={REPORT_PATH.relative_to(ROOT).as_posix()}")
    for case in report["cases"]:
        print(
            f"case={case['case']} taxable_base_krw={case['taxable_base_krw']} "
            f"capital_gains_tax_krw={case['capital_gains_tax_krw']} "
            f"local_income_tax_krw={case['local_income_tax_krw']} "
            f"combined_krw={case['combined_tax_sensitivity_krw']}"
        )


if __name__ == "__main__":
    main()
