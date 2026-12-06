from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from typing import Any, Mapping, Sequence


def _aware_time(value: Any) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("RECEIVED_AT_REQUIRED")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("RECEIVED_AT_INVALID") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("RECEIVED_AT_TIMEZONE_REQUIRED")
    return parsed


def _decimal(value: str) -> Decimal:
    try:
        parsed = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("ORDERBOOK_PRICE_INVALID") from exc
    if not parsed.is_finite() or parsed < 0:
        raise ValueError("ORDERBOOK_PRICE_INVALID")
    return parsed


def parse_orderbook_raw_line(line: str | Mapping[str, Any]) -> dict[str, Any]:
    record = json.loads(line) if isinstance(line, str) else dict(line)
    if record.get("tr_id") != "H0IOASP0":
        raise ValueError("H0IOASP0_REQUIRED")
    fields = str(record.get("payload", "")).split("|")[-1].split("^")
    if len(fields) < 22:
        raise ValueError("H0IOASP0_DEPTH_FIELDS_INCOMPLETE")
    symbol = str(record.get("instrument") or fields[0])
    if not symbol or fields[0] != symbol:
        raise ValueError("ORDERBOOK_SYMBOL_MISMATCH")
    prices = [_decimal(x) for x in fields[2:12]]
    quantities = [int(x) for x in fields[12:22]]
    if any(x < 0 for x in quantities):
        raise ValueError("ORDERBOOK_QUANTITY_INVALID")
    asks, bids = prices[:5], prices[5:]
    if asks[0] <= 0 or bids[0] <= 0 or bids[0] > asks[0]:
        raise ValueError("TOP_OF_BOOK_CROSSED_OR_EMPTY")
    return {
        "symbol": symbol,
        "trading_date": str(record.get("trading_date") or ""),
        "source_time_candidate_raw": fields[1],
        "source_time_semantics": "RAW_HHMMSS_CANDIDATE_ONLY",
        "received_at": str(record.get("received_at") or ""),
        "received_dt": _aware_time(record.get("received_at")),
        "ask_prices": asks,
        "bid_prices": bids,
        "ask_quantities": quantities[:5],
        "bid_quantities": quantities[5:],
        "payload_sha256": str(record.get("payload_sha256") or ""),
        "sequence": record.get("sequence"),
    }


def build_pair_diagnostics(
    records: Sequence[Mapping[str, Any]], contracts: Sequence[Mapping[str, Any]]
) -> list[dict[str, Any]]:
    by_symbol: dict[str, list[Mapping[str, Any]]] = {}
    for record in records:
        by_symbol.setdefault(str(record["symbol"]), []).append(record)
    for rows in by_symbol.values():
        rows.sort(key=lambda row: row["received_dt"])

    groups: dict[tuple[str, str], dict[str, str]] = {}
    for contract in contracts:
        side = str(contract.get("side", "")).upper()
        if side not in {"CALL", "PUT"}:
            continue
        key = (str(contract.get("month", "")), str(contract.get("strike", "")))
        groups.setdefault(key, {})[side] = str(contract["symbol"])

    results: list[dict[str, Any]] = []
    for (month, strike), sides in sorted(groups.items()):
        if "CALL" not in sides or "PUT" not in sides:
            continue
        calls, puts = by_symbol.get(sides["CALL"], []), by_symbol.get(sides["PUT"], [])
        if not calls or not puts:
            continue
        gap, call, put = min(
            (
                (abs((c["received_dt"] - p["received_dt"]).total_seconds()), c, p)
                for c in calls
                for p in puts
            ),
            key=lambda item: item[0],
        )
        call_ask, call_bid = call["ask_prices"][0], call["bid_prices"][0]
        put_ask, put_bid = put["ask_prices"][0], put["bid_prices"][0]
        entry = call_ask + put_ask
        exit_bid = call_bid + put_bid
        results.append({
            "expiry_month": month,
            "strike": strike,
            "call_symbol": sides["CALL"],
            "put_symbol": sides["PUT"],
            "call_received_at": call["received_at"],
            "put_received_at": put["received_at"],
            "receive_gap_seconds": round(gap, 6),
            "source_time_semantics": "RAW_HHMMSS_CANDIDATE_ONLY",
            "call_ask": str(call_ask),
            "call_bid": str(call_bid),
            "call_ask_qty": call["ask_quantities"][0],
            "call_bid_qty": call["bid_quantities"][0],
            "put_ask": str(put_ask),
            "put_bid": str(put_bid),
            "put_ask_qty": put["ask_quantities"][0],
            "put_bid_qty": put["bid_quantities"][0],
            "long_pair_entry_ask_points": str(entry),
            "immediate_exit_bid_points": str(exit_bid),
            "cross_spread_cost_points": str(entry - exit_bid),
            "top_level_qty_sufficient_for_1_each": all((
                call["ask_quantities"][0] >= 1,
                call["bid_quantities"][0] >= 1,
                put["ask_quantities"][0] >= 1,
                put["bid_quantities"][0] >= 1,
            )),
            "call_payload_sha256": call["payload_sha256"],
            "put_payload_sha256": put["payload_sha256"],
        })
    return results


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_report(raw_path: Path, crosswalk_path: Path) -> dict[str, Any]:
    crosswalk = json.loads(crosswalk_path.read_text(encoding="utf-8"))
    contracts = crosswalk["websocket_orderbook_crosswalk"]["symbols"]
    records = []
    for line in raw_path.open(encoding="utf-8"):
        if not line.strip():
            continue
        raw_record = json.loads(line)
        if raw_record.get("tr_id") == "H0IOASP0":
            records.append(parse_orderbook_raw_line(raw_record))
    pairs = build_pair_diagnostics(records, contracts)
    spreads = sorted(Decimal(row["cross_spread_cost_points"]) for row in pairs)
    gaps = sorted(row["receive_gap_seconds"] for row in pairs)
    return {
        "schema_version": 1,
        "report_id": "A14_S6_S9_PRESERVED_ORDERBOOK_PAIR_DIAGNOSTIC_20261207",
        "data_provenance": "REAL_PRESERVED",
        "source_environment": "KIS_VTS_UNVERIFIED_MARKET_ENVIRONMENT",
        "derived_analysis_label": "REAL_PRESERVED_INPUT_NO_SYNTHETIC_MARKET_VALUES",
        "scope": "S6/S9-relevant CALL-PUT same-strike snapshot diagnostics only; not strategy signal replay",
        "source": {
            "raw_orderbook_path": str(raw_path),
            "raw_orderbook_sha256": _sha256(raw_path),
            "raw_orderbook_tr_id": "H0IOASP0",
            "raw_orderbook_records": len(records),
            "unique_contracts": len({row["symbol"] for row in records}),
            "crosswalk_path": str(crosswalk_path),
            "crosswalk_sha256": _sha256(crosswalk_path),
        },
        "method": {
            "pairing": "same month and strike; nearest absolute received_at gap",
            "time_basis": "received_at only; raw HHMMSS retained as candidate and not promoted to event time",
            "freshness_cutoff": None,
            "price_basis": "long CALL+PUT entry at observed ask1; immediate liquidation at observed bid1",
            "quantity_rule": "one contract per leg; both ask1 and bid1 quantities must be at least one",
            "multiplier_applied": False,
            "broker_execution_created": False,
        },
        "summary": {
            "matched_pairs": len(pairs),
            "top_level_qty_sufficient_pairs": sum(row["top_level_qty_sufficient_for_1_each"] for row in pairs),
            "cross_spread_cost_points_min": str(spreads[0]) if spreads else None,
            "cross_spread_cost_points_median": str(median(spreads)) if spreads else None,
            "cross_spread_cost_points_max": str(spreads[-1]) if spreads else None,
            "pair_receive_gap_seconds_min": gaps[0] if gaps else None,
            "pair_receive_gap_seconds_max": gaps[-1] if gaps else None,
        },
        "pairs": pairs,
        "limitations": [
            "Preserved payloads are from a KIS VTS path; market-environment provenance is not certified as live exchange data.",
            "This is a one-date snapshot diagnostic, not continuous orderbook coverage.",
            "CALL and PUT snapshots are paired by receive time; no official event-time semantics are claimed.",
            "Top-level quantity at one snapshot does not prove queue priority, fill probability, or actual execution.",
            "No strategy signal, trade count, PnL, drawdown, fee, tax, margin, or multiplier is inferred.",
        ],
        "authority_claimed": False,
        "gate_release_permitted": False,
        "mutation_applied": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only preserved H0IOASP0 CALL/PUT snapshot diagnostic")
    parser.add_argument("--raw-orderbook", required=True, type=Path)
    parser.add_argument("--crosswalk", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = build_report(args.raw_orderbook, args.crosswalk)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
