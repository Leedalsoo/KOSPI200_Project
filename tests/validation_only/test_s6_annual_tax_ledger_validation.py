
import pytest

from verification.s6_annual_tax_ledger_validation_20261202 import (
    build_annual_tax_ledger,
)


def _fill(execution_id, side, qty, price, executed_at, settlement_date, fee="10", **extra):
    return {
        "execution_id": execution_id,
        "contract_identity": "KOSPI200-OPT:202612:CALL:450.0:STD",
        "side": side,
        "quantity": qty,
        "price": price,
        "contract_multiplier": "250000",
        "executed_at": executed_at,
        "settlement_date": settlement_date,
        "fee_krw": fee,
        "fee_tax_treatment": "CONFIRMED_DEDUCTIBLE",
        **extra,
    }


def test_fifo_partial_close_allocates_opening_and_closing_fees_to_settlement_year():
    rows = [
        _fill("b1", "BUY", 2, "1.00", "2026-12-30T10:00:00+09:00", "2027-01-04", "20"),
        _fill("b2", "BUY", 1, "1.20", "2026-12-30T10:01:00+09:00", "2027-01-04", "15"),
        _fill("s1", "SELL", 2, "1.50", "2027-01-04T10:00:00+09:00", "2027-01-06", "30"),
    ]
    result = build_annual_tax_ledger(rows, validation_only=True)
    assert result["status"] == "VALIDATION_ONLY_ANNUAL_TAX_LEDGER_RECONCILED"
    year = result["annual"][0]
    assert year["tax_year"] == 2027
    assert year["realized_gross_pnl_krw"] == "250000.00"
    assert year["allocated_opening_fees_krw"] == "20.00"
    assert year["allocated_closing_fees_krw"] == "30.00"
    assert year["deductible_expenses_krw"] == "50.00"
    assert year["net_gain_after_confirmed_expenses_krw"] == "249950.00"
    assert result["remaining_open_lots"][0]["quantity"] == 1


def test_settlement_date_not_execution_date_controls_tax_year():
    rows = [
        _fill("b", "BUY", 1, "1.00", "2026-12-31T15:00:00+09:00", "2027-01-04"),
        _fill("s", "SELL", 1, "1.10", "2027-01-04T09:01:00+09:00", "2027-01-05"),
    ]
    result = build_annual_tax_ledger(rows, validation_only=True)
    assert [row["tax_year"] for row in result["annual"]] == [2027]


def test_fifo_uses_oldest_opening_lot_before_newer_lot():
    rows = [
        _fill("b1", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03"),
        _fill("b2", "BUY", 1, "2.00", "2026-12-02T10:00:00+09:00", "2026-12-04"),
        _fill("s", "SELL", 1, "1.50", "2026-12-05T10:00:00+09:00", "2026-12-08"),
    ]
    result = build_annual_tax_ledger(rows, validation_only=True)
    match = result["matches"][0]
    assert match["opening_execution_id"] == "b1"
    assert match["realized_gross_pnl_krw"] == "125000.00"


def test_unconfirmed_fee_tax_treatment_keeps_taxable_net_gain_null():
    rows = [
        _fill("b", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03", "10",
              fee_tax_treatment="NOT_CONFIRMED"),
        _fill("s", "SELL", 1, "1.10", "2026-12-05T10:00:00+09:00", "2026-12-08", "10"),
    ]
    year = build_annual_tax_ledger(rows, validation_only=True)["annual"][0]
    assert year["net_gain_after_confirmed_expenses_krw"] is None
    assert year["taxable_gain_status"] == "EXPENSE_TAX_TREATMENT_UNCONFIRMED"


def test_open_position_is_not_realized_or_taxed():
    rows = [_fill("b", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03")]
    result = build_annual_tax_ledger(rows, validation_only=True)
    assert result["annual"] == []
    assert result["remaining_open_lots"][0]["quantity"] == 1


@pytest.mark.parametrize("bad_qty", [0, -1, 1.5, True, "1"])
def test_invalid_quantity_fails_closed(bad_qty):
    rows = [_fill("b", "BUY", bad_qty, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03")]
    with pytest.raises(ValueError, match="QUANTITY"):
        build_annual_tax_ledger(rows, validation_only=True)


def test_duplicate_execution_id_fails_closed():
    row = _fill("b", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03")
    with pytest.raises(ValueError, match="DUPLICATE"):
        build_annual_tax_ledger([row, dict(row)], validation_only=True)


def test_contract_identity_mismatch_does_not_cross_match():
    rows = [
        _fill("b", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03"),
        _fill("s", "SELL", 1, "1.10", "2026-12-05T10:00:00+09:00", "2026-12-08",
              contract_identity="KOSPI200-OPT:202612:PUT:450.0:STD"),
    ]
    result = build_annual_tax_ledger(rows, validation_only=True)
    assert result["annual"] == []
    assert len(result["remaining_open_lots"]) == 2


def test_short_opening_then_buy_close_calculates_short_fifo_gain():
    rows = [
        _fill("s", "SELL", 1, "1.50", "2026-12-01T10:00:00+09:00", "2026-12-03"),
        _fill("b", "BUY", 1, "1.20", "2026-12-05T10:00:00+09:00", "2026-12-08"),
    ]
    result = build_annual_tax_ledger(rows, validation_only=True)
    assert result["annual"][0]["realized_gross_pnl_krw"] == "75000.00"


def test_requires_validation_only_opt_in():
    with pytest.raises(ValueError, match="VALIDATION_ONLY"):
        build_annual_tax_ledger([], validation_only=False)


from verification.s6_annual_tax_ledger_validation_20261202 import (
    build_s6_annual_tax_ledger_report,
)


def test_report_connects_fifo_settlement_year_ledger_to_annual_tax_sensitivity():
    report = build_s6_annual_tax_ledger_report()
    assert report["validation_only"] is True
    assert report["runtime_eligible"] is False
    assert report["ledger"]["annual"][0]["tax_year"] == 2027
    assert report["ledger"]["annual"][0]["realized_gross_pnl_krw"] == "2750000.00"
    assert report["ledger"]["annual"][0]["net_gain_after_confirmed_expenses_krw"] == "2749800.00"
    assert report["annual_tax_sensitivities"][0]["taxable_base_krw"] == "249800.00"
    assert report["ledger"]["annual"][0]["per_trade_tax_charge_krw"] is None

def test_partial_close_prorates_opening_fee_and_preserves_remaining_fee_basis():
    rows = [
        _fill("b", "BUY", 2, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03", "20"),
        _fill("s", "SELL", 1, "1.10", "2026-12-05T10:00:00+09:00", "2026-12-08", "10"),
    ]
    result = build_annual_tax_ledger(rows, validation_only=True)
    assert result["matches"][0]["allocated_opening_fee_krw"] == "10.00"
    assert result["annual"][0]["allocated_opening_fees_krw"] == "10.00"
    assert result["remaining_open_lots"][0]["quantity"] == 1
    assert result["remaining_open_lots"][0]["remaining_opening_fee_krw"] == "10.00"


def test_multiplier_mismatch_on_fifo_match_fails_closed():
    rows = [
        _fill("b", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-12-03"),
        _fill("s", "SELL", 1, "1.10", "2026-12-05T10:00:00+09:00", "2026-12-08",
              contract_multiplier="500000"),
    ]
    with pytest.raises(ValueError, match="MULTIPLIER_MISMATCH"):
        build_annual_tax_ledger(rows, validation_only=True)


def test_settlement_date_before_execution_fails_closed():
    rows = [
        _fill("b", "BUY", 1, "1.00", "2026-12-01T10:00:00+09:00", "2026-11-30")
    ]
    with pytest.raises(ValueError, match="SETTLEMENT_BEFORE_EXECUTION"):
        build_annual_tax_ledger(rows, validation_only=True)
