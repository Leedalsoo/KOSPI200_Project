from __future__ import annotations

import sys
from collections import defaultdict, deque
from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def _decimal(value: Any, field: str, *, positive: bool = False, nonnegative: bool = False) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError(f"S6_ANNUAL_TAX_LEDGER_{field}_INVALID")
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"S6_ANNUAL_TAX_LEDGER_{field}_INVALID") from exc
    if not result.is_finite() or (positive and result <= 0) or (nonnegative and result < 0):
        raise ValueError(f"S6_ANNUAL_TAX_LEDGER_{field}_INVALID")
    return result


def _timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("S6_ANNUAL_TAX_LEDGER_EXECUTED_AT_INVALID") from exc
    else:
        raise TypeError("S6_ANNUAL_TAX_LEDGER_EXECUTED_AT_INVALID")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("S6_ANNUAL_TAX_LEDGER_EXECUTED_AT_TIMEZONE_REQUIRED")
    return parsed


def _settlement_date(value: Any) -> date:
    if isinstance(value, datetime):
        raise TypeError("S6_ANNUAL_TAX_LEDGER_SETTLEMENT_DATE_INVALID")
    try:
        return value if isinstance(value, date) else date.fromisoformat(str(value))
    except (TypeError, ValueError) as exc:
        raise ValueError("S6_ANNUAL_TAX_LEDGER_SETTLEMENT_DATE_INVALID") from exc


def _money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01")))


def build_annual_tax_ledger(
    executions: list[Mapping[str, Any]], *, validation_only: bool
) -> dict[str, Any]:
    """Build a synthetic FIFO realized-gain ledger grouped by closing settlement year.

    This does not infer actual tax eligibility. Fee deduction is calculated only
    when both the opening and closing fee rows explicitly declare
    CONFIRMED_DEDUCTIBLE; otherwise the annual net taxable gain remains null.
    """
    if validation_only is not True:
        raise ValueError("S6_ANNUAL_TAX_LEDGER_VALIDATION_ONLY_OPT_IN_REQUIRED")

    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    for source in executions:
        row = dict(source)
        execution_id = str(row.get("execution_id") or "").strip()
        contract = str(row.get("contract_identity") or "").strip()
        if not execution_id or execution_id in seen:
            raise ValueError("S6_ANNUAL_TAX_LEDGER_EXECUTION_ID_MISSING_OR_DUPLICATE")
        if not contract:
            raise ValueError("S6_ANNUAL_TAX_LEDGER_CONTRACT_IDENTITY_REQUIRED")
        seen.add(execution_id)

        side = str(row.get("side") or "").upper()
        if side not in {"BUY", "SELL"}:
            raise ValueError("S6_ANNUAL_TAX_LEDGER_SIDE_INVALID")
        quantity = row.get("quantity")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("S6_ANNUAL_TAX_LEDGER_QUANTITY_INVALID")
        price = _decimal(row.get("price"), "PRICE", positive=True)
        multiplier = _decimal(row.get("contract_multiplier"), "MULTIPLIER", positive=True)
        fee = _decimal(row.get("fee_krw"), "FEE", nonnegative=True)
        fee_treatment = str(row.get("fee_tax_treatment") or "NOT_CONFIRMED").upper()
        if fee_treatment not in {"CONFIRMED_DEDUCTIBLE", "NOT_CONFIRMED"}:
            raise ValueError("S6_ANNUAL_TAX_LEDGER_FEE_TAX_TREATMENT_INVALID")
        executed_at = _timestamp(row.get("executed_at"))
        settlement = _settlement_date(row.get("settlement_date"))
        if settlement < executed_at.date():
            raise ValueError("S6_ANNUAL_TAX_LEDGER_SETTLEMENT_BEFORE_EXECUTION")
        normalized.append({
            "execution_id": execution_id,
            "contract_identity": contract,
            "side": side,
            "quantity": quantity,
            "price": price,
            "multiplier": multiplier,
            "fee": fee,
            "fee_tax_treatment": fee_treatment,
            "executed_at": executed_at,
            "settlement_date": settlement,
        })

    normalized.sort(key=lambda row: (row["executed_at"], row["execution_id"]))
    queues: dict[str, deque] = defaultdict(deque)
    annual: dict[int, dict[str, Any]] = {}
    matches: list[dict[str, Any]] = []

    def annual_row(year: int) -> dict[str, Any]:
        return annual.setdefault(year, {
            "tax_year": year,
            "realized_gross_pnl_krw": Decimal(0),
            "allocated_opening_fees_krw": Decimal(0),
            "allocated_closing_fees_krw": Decimal(0),
            "deductible_expenses_krw": Decimal(0),
            "expense_tax_treatment_confirmed": True,
            "match_count": 0,
        })

    for execution in normalized:
        queue = queues[execution["contract_identity"]]
        remaining = execution["quantity"]
        closing_fee_remaining = execution["fee"]
        opposing = [lot for lot in queue if lot["side"] != execution["side"]]
        for lot in opposing:
            if remaining <= 0:
                break
            if lot["multiplier"] != execution["multiplier"]:
                raise ValueError("S6_ANNUAL_TAX_LEDGER_MULTIPLIER_MISMATCH")
            matched = min(remaining, lot["quantity"])
            close_fee_piece = execution["fee"] * Decimal(matched) / Decimal(execution["quantity"])
            open_fee_piece = lot["remaining_fee"] * Decimal(matched) / Decimal(lot["quantity"])
            if lot["side"] == "BUY":
                gross = (execution["price"] - lot["price"]) * Decimal(matched) * execution["multiplier"]
            else:
                gross = (lot["price"] - execution["price"]) * Decimal(matched) * execution["multiplier"]

            year = execution["settlement_date"].year
            annual_totals = annual_row(year)
            annual_totals["realized_gross_pnl_krw"] += gross
            annual_totals["allocated_opening_fees_krw"] += open_fee_piece
            annual_totals["allocated_closing_fees_krw"] += close_fee_piece
            annual_totals["match_count"] += 1
            fees_confirmed = (
                lot["fee_tax_treatment"] == "CONFIRMED_DEDUCTIBLE"
                and execution["fee_tax_treatment"] == "CONFIRMED_DEDUCTIBLE"
            )
            if fees_confirmed:
                annual_totals["deductible_expenses_krw"] += open_fee_piece + close_fee_piece
            else:
                annual_totals["expense_tax_treatment_confirmed"] = False

            matches.append({
                "contract_identity": execution["contract_identity"],
                "opening_execution_id": lot["execution_id"],
                "closing_execution_id": execution["execution_id"],
                "quantity": matched,
                "tax_year": year,
                "settlement_date": execution["settlement_date"].isoformat(),
                "realized_gross_pnl_krw": _money(gross),
                "allocated_opening_fee_krw": _money(open_fee_piece),
                "allocated_closing_fee_krw": _money(close_fee_piece),
                "fee_deduction_status": "CONFIRMED_DEDUCTIBLE" if fees_confirmed else "NOT_CONFIRMED",
            })
            lot["quantity"] -= matched
            lot["remaining_fee"] -= open_fee_piece
            remaining -= matched
            closing_fee_remaining -= close_fee_piece
            if lot["quantity"] == 0:
                queue.remove(lot)

        if remaining:
            queue.append({
                "execution_id": execution["execution_id"],
                "side": execution["side"],
                "quantity": remaining,
                "price": execution["price"],
                "multiplier": execution["multiplier"],
                "remaining_fee": closing_fee_remaining,
                "fee_tax_treatment": execution["fee_tax_treatment"],
                "executed_at": execution["executed_at"].isoformat(),
            })

    annual_rows = []
    for year, totals in sorted(annual.items()):
        fees_confirmed = totals["expense_tax_treatment_confirmed"]
        gross = totals["realized_gross_pnl_krw"]
        expenses = totals["deductible_expenses_krw"] if fees_confirmed else None
        net = gross - expenses if fees_confirmed else None
        annual_rows.append({
            "tax_year": year,
            "realized_gross_pnl_krw": _money(gross),
            "allocated_opening_fees_krw": _money(totals["allocated_opening_fees_krw"]),
            "allocated_closing_fees_krw": _money(totals["allocated_closing_fees_krw"]),
            "deductible_expenses_krw": _money(expenses) if expenses is not None else None,
            "net_gain_after_confirmed_expenses_krw": _money(net) if net is not None else None,
            "taxable_gain_status": "READY_FOR_RATE_SENSITIVITY_ONLY" if net is not None else "EXPENSE_TAX_TREATMENT_UNCONFIRMED",
            "match_count": totals["match_count"],
            "annual_tax_applied": False,
            "per_trade_tax_charge_krw": None,
        })

    remaining_lots = []
    for contract, queue in sorted(queues.items()):
        for lot in queue:
            remaining_lots.append({
                "contract_identity": contract,
                "execution_id": lot["execution_id"],
                "side": lot["side"],
                "quantity": lot["quantity"],
                "unit_price": str(lot["price"]),
                "contract_multiplier": str(lot["multiplier"]),
                "remaining_opening_fee_krw": _money(lot["remaining_fee"]),
                "executed_at": lot["executed_at"],
            })

    return {
        "schema_version": "a10-s6-annual-tax-ledger-validation-v1",
        "status": "VALIDATION_ONLY_ANNUAL_TAX_LEDGER_RECONCILED",
        "validation_only": True,
        "runtime_eligible": False,
        "allow_kis_api": False,
        "allow_live_orders": False,
        "allow_real_account": False,
        "tax_year_attribution": "CLOSING_EXECUTION_SETTLEMENT_DATE",
        "matching_method": "FIFO_BY_CONTRACT_IDENTITY_AND_EXECUTION_TIME",
        "fee_deduction_policy": "ONLY_EXPLICIT_CONFIRMED_DEDUCTIBLE; OTHERWISE_ANNUAL_NET_GAIN_NULL",
        "annual": annual_rows,
        "matches": matches,
        "remaining_open_lots": remaining_lots,
        "limitations": [
            "Synthetic validation data only; not an authoritative KIS or tax-accounting ledger.",
            "Tax-year attribution uses the supplied closing settlement date; settlement dates are not independently sourced.",
            "Fee deductibility is not inferred; unconfirmed fee treatment keeps annual net taxable gain null.",
            "Domestic/foreign netting, product tax classification, taxpayer status, broker tax statements, filing rounding and tax filing are outside scope.",
            "Annual tax is not applied per execution and is not added to FeeLedger.",
        ],
    }
import hashlib
import json
from pathlib import Path

from verification.s6_tax_boundary_validation_20261202 import (
    calculate_annual_derivatives_tax_sensitivity,
)

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "reports" / "synth" / "A10_S6_ANNUAL_TAX_LEDGER_VALIDATION_20261202.json"


def build_s6_annual_tax_ledger_report() -> dict[str, Any]:
    synthetic_fills = [
        {
            "execution_id": "SYNTH-TAX-BUY-001",
            "contract_identity": "SYNTH-KOSPI200-OPT-202612-CALL-450-STD",
            "side": "BUY",
            "quantity": 1,
            "price": "1.00",
            "contract_multiplier": "250000",
            "executed_at": "2026-12-31T15:00:00+09:00",
            "settlement_date": "2027-01-04",
            "fee_krw": "100",
            "fee_tax_treatment": "CONFIRMED_DEDUCTIBLE",
        },
        {
            "execution_id": "SYNTH-TAX-SELL-001",
            "contract_identity": "SYNTH-KOSPI200-OPT-202612-CALL-450-STD",
            "side": "SELL",
            "quantity": 1,
            "price": "12.00",
            "contract_multiplier": "250000",
            "executed_at": "2027-01-04T09:01:00+09:00",
            "settlement_date": "2027-01-06",
            "fee_krw": "100",
            "fee_tax_treatment": "CONFIRMED_DEDUCTIBLE",
        },
    ]
    ledger = build_annual_tax_ledger(synthetic_fills, validation_only=True)
    annual = ledger["annual"]
    tax_sensitivities = []
    for row in annual:
        net_gain = row["net_gain_after_confirmed_expenses_krw"]
        tax_sensitivities.append(
            calculate_annual_derivatives_tax_sensitivity(row["tax_year"], Decimal(net_gain))
            if net_gain is not None else None
        )
    input_hash = hashlib.sha256(
        json.dumps(synthetic_fills, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return {
        "schema_version": "a10-s6-annual-tax-ledger-report-v1",
        "base_project200_head": "332331f8ea4b829bf9618ad418c64f63fd8cab86",
        "scope": "A10 Stage 6-8 S6 annual FIFO and settlement-date tax ledger; validation-only",
        "validation_only": True,
        "runtime_eligible": False,
        "allow_kis_api": False,
        "allow_live_orders": False,
        "allow_real_account": False,
        "source_data_classification": "SYNTHETIC_FIXTURE_ONLY",
        "synthetic_input_sha256": input_hash,
        "ledger": ledger,
        "annual_tax_sensitivities": tax_sensitivities,
        "interpretation": [
            "FIFO matching is grouped by exact supplied contract_identity and execution timestamp.",
            "Tax year is assigned from the closing execution settlement_date, not execution date.",
            "Fee deduction is an explicit synthetic assumption only; unconfirmed treatment keeps annual net gain null.",
            "No KIS contract identity, multiplier, settlement calendar, fee deductibility, taxpayer status, or actual taxable gain is established.",
            "Annual tax sensitivity is separate from per-execution FeeLedger; no per-trade tax is charged.",
        ],
        "final_status": "VALIDATION_ONLY_PASS(scope=synthetic_fifo_settlement_year_ledger) / NOT_READY_FOR_LIVE",
    }


def write_s6_annual_tax_ledger_report() -> dict[str, Any]:
    report = build_s6_annual_tax_ledger_report()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    from decimal import Decimal

    generated = write_s6_annual_tax_ledger_report()
    print(f"REPORT={REPORT_PATH.relative_to(ROOT).as_posix()}")
    print(f"ANNUAL_ROWS={len(generated['ledger']['annual'])}")
    print(f"MATCHES={len(generated['ledger']['matches'])}")

