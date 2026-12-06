from decimal import Decimal

from verification.run_a14_preserved_orderbook_pair_diagnostic_20261207 import (
    build_pair_diagnostics,
    parse_orderbook_raw_line,
)


def _record(symbol: str, received: str, payload: str) -> dict:
    return {
        "schema": "kis-realtime-raw-v1",
        "received_at": received,
        "trading_date": "2026-10-01",
        "instrument": symbol,
        "tr_id": "H0IOASP0",
        "payload_sha256": "a" * 64,
        "payload": payload,
        "sequence": 1,
    }


def test_parser_preserves_top_of_book_prices_and_quantities():
    line = _record(
        "B01610A31",
        "2026-10-01T04:35:07.000000+00:00",
        "0|H0IOASP0|001|B01610A31^133507^29.35^29.40^29.45^29.50^29.55^27.80^27.75^27.70^27.65^27.60^2^2^2^2^2^2^2^2^2^2^2^1^0",
    )
    parsed = parse_orderbook_raw_line(line)
    assert parsed["ask_prices"] == [Decimal("29.35"), Decimal("29.40"), Decimal("29.45"), Decimal("29.50"), Decimal("29.55")]
    assert parsed["bid_prices"][0] == Decimal("27.80")
    assert parsed["ask_quantities"][0] == 2
    assert parsed["bid_quantities"][0] == 2


def test_pair_diagnostic_uses_receive_time_and_reports_gap_not_event_time():
    call = parse_orderbook_raw_line(_record(
        "B01610A31", "2026-10-01T04:35:07.000000+00:00",
        "0|H0IOASP0|001|B01610A31^133507^29.35^29.40^29.45^29.50^29.55^27.80^27.75^27.70^27.65^27.60^2^2^2^2^2^2^2^2^2^2^2^1^0",
    ))
    put = parse_orderbook_raw_line(_record(
        "C01610A31", "2026-10-01T04:35:07.500000+00:00",
        "0|H0IOASP0|001|C01610A31^133507^16.55^16.60^16.65^16.70^16.75^15.60^15.55^15.50^15.45^15.40^1^1^1^1^1^1^1^1^1^1^1^1^0",
    ))
    result = build_pair_diagnostics([call, put], [
        {"symbol": "B01610A31", "side": "CALL", "strike": "1085", "month": "202610"},
        {"symbol": "C01610A31", "side": "PUT", "strike": "1085", "month": "202610"},
    ])[0]
    assert result["receive_gap_seconds"] == 0.5
    assert result["source_time_semantics"] == "RAW_HHMMSS_CANDIDATE_ONLY"
    assert result["cross_spread_cost_points"] == "2.50"
    assert result["top_level_qty_sufficient_for_1_each"] is True


def test_pair_diagnostic_marks_insufficient_top_level_quantity():
    call = parse_orderbook_raw_line(_record(
        "B01610A31", "2026-10-01T04:35:07+00:00",
        "0|H0IOASP0|001|B01610A31^133507^29.35^29.40^29.45^29.50^29.55^27.80^27.75^27.70^27.65^27.60^0^2^2^2^2^2^2^2^2^2^2^1^0",
    ))
    put = parse_orderbook_raw_line(_record(
        "C01610A31", "2026-10-01T04:35:07+00:00",
        "0|H0IOASP0|001|C01610A31^133507^16.55^16.60^16.65^16.70^16.75^15.60^15.55^15.50^15.45^15.40^1^1^1^1^1^1^1^1^1^1^1^1^0",
    ))
    result = build_pair_diagnostics([call, put], [
        {"symbol": "B01610A31", "side": "CALL", "strike": "1085", "month": "202610"},
        {"symbol": "C01610A31", "side": "PUT", "strike": "1085", "month": "202610"},
    ])[0]
    assert result["top_level_qty_sufficient_for_1_each"] is False
    assert result["cross_spread_cost_points"] == "2.50"


def test_parser_rejects_wrong_tr_id_or_malformed_depth():
    line = _record("B01610A31", "2026-10-01T04:35:07+00:00", "0|H0IOCNT0|001|bad")
    line["tr_id"] = "H0IOCNT0"
    try:
        parse_orderbook_raw_line(line)
    except ValueError as exc:
        assert str(exc) == "H0IOASP0_REQUIRED"
    else:
        raise AssertionError("wrong TR ID must be rejected")
