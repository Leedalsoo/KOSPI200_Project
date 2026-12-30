from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "a23-s4-terminal-quote-sidecar-v1"
SCHEMA = "reference-canonical-market-tick-v1"
GENERATOR_VERSION = "a23-s4-terminal-quote-sidecar-generator-v1"


def _intrinsic(spot: Decimal, strike: Decimal, option_type: str) -> Decimal:
    if option_type == "CALL":
        return max(Decimal(0), spot - strike)
    return max(Decimal(0), strike - spot)


def _pair_for_entry(rows: list[dict[str, Any]]) -> tuple[str, Decimal, dict[str, dict[str, Any]]]:
    if not rows:
        raise ValueError("S4_SIDECAR_ENTRY_TIMESTAMP_ROWS_REQUIRED")
    spot = Decimal(str(rows[0]["tick"]["underlying_price"]))
    grouped: dict[tuple[str, Decimal], dict[str, dict[str, Any]]] = {}
    for row in rows:
        tick = row["tick"]
        expiry = str(tick.get("expiry", "")).replace("-", "")[:8]
        strike = Decimal(str(tick.get("strike_price", 0)))
        option_type = str(tick.get("option_type", "")).upper()
        if len(expiry) != 8 or strike <= 0 or option_type not in {"CALL", "PUT"}:
            continue
        pair = grouped.setdefault((expiry, strike), {})
        if option_type in pair:
            pair[option_type] = {}
        else:
            pair[option_type] = row
    candidates = []
    for (expiry, strike), pair in grouped.items():
        if set(pair) != {"CALL", "PUT"} or not pair["CALL"] or not pair["PUT"]:
            continue
        call_tick, put_tick = pair["CALL"]["tick"], pair["PUT"]["tick"]
        call_dte, put_dte = call_tick.get("dte_trading_days"), put_tick.get("dte_trading_days")
        if call_dte is None and put_dte is None:
            dte = 999999
        elif call_dte is None or put_dte is None or int(call_dte) != int(put_dte) or int(call_dte) < 0:
            continue
        else:
            dte = int(call_dte)
        if (call_tick.get("scenario_id") != put_tick.get("scenario_id")
                or call_tick.get("scenario_group_id") != put_tick.get("scenario_group_id")
                or Decimal(str(call_tick.get("contract_multiplier", 0))) != Decimal(str(put_tick.get("contract_multiplier", 0)))):
            continue
        candidates.append((dte, abs(strike - spot), expiry, strike, pair))
    if not candidates:
        raise ValueError("S4_SIDECAR_COMPLETE_ENTRY_STRADDLE_NOT_FOUND")
    _dte, _distance, expiry, strike, pair = min(
        candidates, key=lambda item: (item[0], item[1], item[2], item[3])
    )
    return expiry, strike, pair


def _make_sidecar_record(
    *, date_key: str, timestamp: str, target_row: dict[str, Any], source_row: dict[str, Any],
    base_manifest_sha256: str, sequence: int,
) -> dict[str, Any]:
    target = target_row["tick"]
    source = source_row["tick"]
    option_type = str(target["option_type"]).upper()
    target_strike = Decimal(str(target["strike_price"]))
    source_strike = Decimal(str(source["strike_price"]))
    spot = Decimal(str(source["underlying_price"]))
    source_bid = Decimal(str(source["bid_price"]))
    source_ask = Decimal(str(source["ask_price"]))
    source_last = Decimal(str(source["last_price"]))
    source_gamma = Decimal(str(source.get("gamma") or 0))
    if source_bid < 0 or source_ask <= source_bid or source_last <= 0:
        raise ValueError("S4_SIDECAR_SOURCE_QUOTE_INVALID")
    intrinsic_delta = _intrinsic(spot, target_strike, option_type) - _intrinsic(spot, source_strike, option_type)
    spread = max(Decimal("0.01"), source_ask - source_bid)
    adjusted_mid = max(Decimal("0.01"), (source_bid + source_ask) / Decimal(2) + intrinsic_delta)
    bid = max(Decimal("0.01"), adjusted_mid - spread / Decimal(2))
    ask = max(bid + Decimal("0.01"), adjusted_mid + spread / Decimal(2))
    last = max(bid, min(ask, source_last + intrinsic_delta))
    delta = Decimal(str(source.get("delta") or 0)) + source_gamma * (source_strike - target_strike)
    delta = max(Decimal(0), min(Decimal(1), delta)) if option_type == "CALL" else max(Decimal(-1), min(Decimal(0), delta))
    expiry = str(target["expiry"]).replace("-", "")[:8]
    instrument_id = str(target["instrument_id"])
    scenario_id = str(source.get("scenario_id") or target.get("scenario_id") or "")
    group_id = f"{timestamp}|{expiry}|{target_strike:.8f}"
    source_event_id = str(source_row.get("event_id") or "")
    identity_event_id = str(target_row.get("event_id") or "")
    event_id = hashlib.sha256(
        f"{base_manifest_sha256}|{date_key}|{timestamp}|{instrument_id}|{option_type}|{target_strike}".encode()
    ).hexdigest()
    tick = dict(source)
    tick.update({
        "timestamp": timestamp,
        "instrument_id": instrument_id,
        "symbol": instrument_id,
        "synthetic_contract_id": instrument_id,
        "source_instrument_code": str(target.get("source_instrument_code") or instrument_id),
        "instrument_identity_status": str(target.get("instrument_identity_status") or "BLOCKED_IDENTITY_OWNER_UNRESOLVED"),
        "option_type": option_type,
        "strike_price": float(target_strike),
        "expiry": expiry,
        "contract_multiplier": float(Decimal(str(target["contract_multiplier"]))),
        "bid_price": float(bid),
        "ask_price": float(ask),
        "last_price": float(last),
        "theoretical_mid_price": float(adjusted_mid),
        "intrinsic_value": float(_intrinsic(spot, target_strike, option_type)),
        "time_value": float(max(Decimal(0), adjusted_mid - _intrinsic(spot, target_strike, option_type))),
        "implied_volatility": float(Decimal(str(source.get("implied_volatility") or target.get("implied_volatility") or "0.19"))),
        "delta": float(delta),
        "gamma": float(source_gamma),
        "option_source": "SYNTHETIC:A23_S4_TERMINAL_QUOTE_SIDECAR",
        "scenario_id": scenario_id,
        "scenario_group_id": group_id,
        "validation_only": True,
        "quote_only": True,
        "dte_trading_days": source.get("dte_trading_days", target.get("dte_trading_days")),
        "seq_id": sequence,
    })
    metadata = dict(source_row.get("scenario_metadata") or {})
    metadata.update({"validation_only": True, "scenario_id": scenario_id, "group_id": group_id,
                     "contract_identity_authority": "SYNTHETIC_ONLY"})
    return {
        "schema": SCHEMA,
        "dataset": str(source_row.get("dataset") or "a23_portfolio_common_market"),
        "event_id": event_id,
        "source_event_id": source_event_id,
        "source_lineage": {
            "source_dataset": str(source_row.get("dataset") or "a23_portfolio_common_market"),
            "source_file": date_key + ".jsonl",
            "source_manifest_sha256": base_manifest_sha256,
            "source_event_id": source_event_id,
            "target_identity_event_id": identity_event_id,
            "source_instrument_id": str(source.get("instrument_id") or ""),
            "source_strike": str(source_strike),
            "target_instrument_id": instrument_id,
            "target_strike": str(target_strike),
            "generator_version": GENERATOR_VERSION,
            "price_adjustment": "SAME_EXPIRY_TYPE_SOURCE_15_10_QUOTE_PLUS_INTRINSIC_DIFFERENCE",
        },
        "generator_version": GENERATOR_VERSION,
        "identity_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "provenance": "DERIVED_SCENARIO",
        "provider": "A23_S4_TERMINAL_QUOTE_SIDECAR",
        "run_id": "A23-S4-TERMINAL-QUOTE-SIDECAR",
        "scenario_id": scenario_id,
        "seed": source_row.get("seed"),
        "source": "SYNTHETIC:DERIVED_SCENARIO",
        "synthetic": True,
        "validation_only": True,
        "scenario_metadata": metadata,
        "tick": tick,
    }


def generate_s4_terminal_quote_sidecar(dataset: str | Path, output_dir: str | Path) -> Path:
    root = Path(dataset).resolve()
    base_manifest_path = root / "manifest.json"
    if not base_manifest_path.is_file():
        raise ValueError("S4_SIDECAR_BASE_MANIFEST_REQUIRED")
    base_bytes = base_manifest_path.read_bytes()
    base_manifest = json.loads(base_bytes.decode("utf-8"))
    if (base_manifest.get("schema_version") != "a23-portfolio-common-market-v1"
            or base_manifest.get("synthetic") is not True
            or base_manifest.get("validation_only") is not True
            or base_manifest.get("production_runtime_eligible") is not False
            or base_manifest.get("source_runtime_use_prohibited") is not True):
        raise ValueError("S4_SIDECAR_BASE_MANIFEST_VALIDATION_ONLY_REQUIRED")
    base_hash = hashlib.sha256(base_bytes).hexdigest()
    base_outputs = base_manifest.get("output_files")
    if not isinstance(base_outputs, list) or not base_outputs:
        raise ValueError("S4_SIDECAR_BASE_OUTPUT_FILES_REQUIRED")
    for item in base_outputs:
        source_file = (root / str(item.get("path") or "")).resolve()
        if root not in source_file.parents or not source_file.is_file():
            raise ValueError("S4_SIDECAR_BASE_OUTPUT_PATH_INVALID")
        payload = source_file.read_bytes()
        if (len(payload) != int(item.get("bytes", -1))
                or hashlib.sha256(payload).hexdigest() != str(item.get("sha256") or "")):
            raise ValueError("S4_SIDECAR_BASE_OUTPUT_HASH_MISMATCH")
        row_count = sum(1 for line in payload.decode("utf-8").splitlines() if line.strip())
        if row_count != int(item.get("rows", -1)):
            raise ValueError("S4_SIDECAR_BASE_OUTPUT_ROWS_MISMATCH")
    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    selected_pairs = 0
    terminal_pairs_already_present = 0
    terminal_pairs_supplemented = 0
    sequence = 900000000

    source_rows_by_file: dict[Path, list[dict[str, Any]]] = {}
    global_terminal_timestamp = ""
    global_terminal_spot: Decimal | None = None
    for dataset_file in sorted(root.glob("*.jsonl")):
        source_rows = [
            json.loads(line)
            for line in dataset_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if not source_rows:
            continue
        source_rows_by_file[dataset_file] = source_rows
        for row in source_rows:
            timestamp = str(row["tick"]["timestamp"])
            if timestamp > global_terminal_timestamp:
                global_terminal_timestamp = timestamp
                global_terminal_spot = Decimal(str(row["tick"]["underlying_price"]))
    if not global_terminal_timestamp or global_terminal_spot is None or global_terminal_spot <= 0:
        raise ValueError("S4_SIDECAR_GLOBAL_TERMINAL_MARKET_TICK_REQUIRED")

    for dataset_file, source_rows in source_rows_by_file.items():
        entry_timestamp = min(str(row["tick"]["timestamp"]) for row in source_rows)
        entry_rows = [row for row in source_rows if str(row["tick"]["timestamp"]) == entry_timestamp]
        expiry, strike, pair = _pair_for_entry(entry_rows)
        selected_pairs += 1
        date_key = dataset_file.stem
        close_rows = [
            row for row in source_rows
            if str(row["tick"]["timestamp"]).endswith("15:10:00+09:00")
        ]
        if not close_rows:
            raise ValueError(f"S4_SIDECAR_TERMINAL_TIMESTAMP_MISSING:{date_key}")
        close_timestamp = str(close_rows[0]["tick"]["timestamp"])
        close_by_type = {
            option_type: next((row for row in close_rows
                               if str(row["tick"].get("expiry", "")).replace("-", "")[:8] == expiry
                               and Decimal(str(row["tick"].get("strike_price", 0))) == strike
                               and str(row["tick"].get("option_type", "")).upper() == option_type), None)
            for option_type in ("CALL", "PUT")
        }
        if all(close_by_type.values()):
            terminal_pairs_already_present += 1
            continue
        terminal_pairs_supplemented += 1
        for option_type in ("CALL", "PUT"):
            if close_by_type[option_type] is not None:
                continue
            target_row = pair[option_type]
            candidates = [row for row in close_rows
                          if str(row["tick"].get("expiry", "")).replace("-", "")[:8] == expiry
                          and str(row["tick"].get("option_type", "")).upper() == option_type]
            if not candidates:
                raise ValueError(f"S4_SIDECAR_SAME_EXPIRY_TERMINAL_QUOTE_SOURCE_MISSING:{date_key}:{option_type}")
            source_row = min(candidates, key=lambda row: abs(Decimal(str(row["tick"]["strike_price"])) - strike))
            sequence += 1
            records.append(_make_sidecar_record(
                date_key=date_key, timestamp=close_timestamp, target_row=target_row,
                source_row=source_row, base_manifest_sha256=base_hash, sequence=sequence,
            ))

    latest_quote_by_instrument: dict[str, tuple[str, str, dict[str, Any]]] = {}
    for dataset_file, source_rows in source_rows_by_file.items():
        for source_row in source_rows:
            source_tick = source_row["tick"]
            instrument_id = str(source_tick.get("instrument_id", ""))
            option_type = str(source_tick.get("option_type", "")).upper()
            if (not instrument_id.startswith("SYNTHETIC_CONTRACT:")
                    or option_type not in {"CALL", "PUT"}
                    or not source_tick.get("expiry")
                    or source_tick.get("strike_price") is None):
                continue
            timestamp = str(source_tick.get("timestamp", ""))
            prior = latest_quote_by_instrument.get(instrument_id)
            if prior is None or timestamp > prior[0]:
                latest_quote_by_instrument[instrument_id] = (timestamp, dataset_file.stem, source_row)

    global_terminal_records: dict[str, dict[str, Any]] = {}
    terminal_date = global_terminal_timestamp[:10].replace("-", "")
    for instrument_id, (_source_timestamp, date_key, source_row) in latest_quote_by_instrument.items():
        source_tick = source_row["tick"]
        option_type = str(source_tick["option_type"]).upper()
        strike = Decimal(str(source_tick["strike_price"]))
        source_spot = Decimal(str(source_tick["underlying_price"]))
        source_bid = Decimal(str(source_tick["bid_price"]))
        source_ask = Decimal(str(source_tick["ask_price"]))
        source_last = Decimal(str(source_tick["last_price"]))
        if source_bid < 0 or source_ask <= source_bid or source_last <= 0:
            continue
        expiry = str(source_tick["expiry"]).replace("-", "")[:8]
        terminal_intrinsic = _intrinsic(global_terminal_spot, strike, option_type)
        if expiry <= terminal_date:
            # Expired options settle at intrinsic value; avoid carrying stale time value.
            adjusted_mid = max(Decimal("0.01"), terminal_intrinsic)
            adjusted_bid = max(Decimal("0.01"), adjusted_mid - Decimal("0.01"))
            adjusted_ask = max(adjusted_bid + Decimal("0.01"), adjusted_mid + Decimal("0.01"))
            adjusted_last = max(adjusted_bid, min(adjusted_ask, adjusted_mid))
        else:
            intrinsic_delta = terminal_intrinsic - _intrinsic(source_spot, strike, option_type)
            spread = max(Decimal("0.01"), source_ask - source_bid)
            adjusted_mid = max(Decimal("0.01"), (source_bid + source_ask) / Decimal(2) + intrinsic_delta)
            adjusted_bid = max(Decimal("0.01"), adjusted_mid - spread / Decimal(2))
            adjusted_ask = max(adjusted_bid + Decimal("0.01"), adjusted_mid + spread / Decimal(2))
            adjusted_last = max(adjusted_bid, min(adjusted_ask, source_last + intrinsic_delta))
        terminal_source_row = dict(source_row)
        terminal_source_tick = dict(source_tick)
        terminal_source_tick.update({
            "timestamp": global_terminal_timestamp,
            "underlying_price": float(global_terminal_spot),
            "bid_price": float(adjusted_bid),
            "ask_price": float(adjusted_ask),
            "last_price": float(adjusted_last),
        })
        terminal_source_row["tick"] = terminal_source_tick
        sequence += 1
        global_terminal_records[instrument_id] = _make_sidecar_record(
            date_key=date_key,
            timestamp=global_terminal_timestamp,
            target_row=source_row,
            source_row=terminal_source_row,
            base_manifest_sha256=base_hash,
            sequence=sequence,
        )

    records.extend(global_terminal_records.values())
    output_file = output / "s4_terminal_quote_sidecar.jsonl"
    output_file.write_text("".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\r\n" for row in records),
                           encoding="utf-8", newline="\r\n")
    output_bytes = output_file.read_bytes()
    scenario_ids = base_manifest.get("scenario_ids") or [base_manifest.get("scenario_id")]
    scenario_ids = [str(item) for item in scenario_ids if item]
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "schema": SCHEMA,
        "source_type": "DERIVED_SCENARIO",
        "provenance": "DERIVED_SCENARIO",
        "synthetic": True,
        "validation_only": True,
        "production_runtime_eligible": False,
        "source_runtime_use_prohibited": True,
        "source_dataset": str(base_manifest.get("dataset_id") or base_manifest.get("dataset") or root.name),
        "source_manifest_sha256": base_hash,
        "scenario_ids": scenario_ids,
        "scenario_count": len(scenario_ids),
        "selected_entry_pair_count": selected_pairs,
        "terminal_pair_already_complete_count": terminal_pairs_already_present,
        "terminal_pair_supplemented_count": terminal_pairs_supplemented,
        "final_terminal_timestamp": global_terminal_timestamp,
        "final_terminal_quote_rows": len(global_terminal_records),
        "rows": len(records),
        "dataset_rows": len(records),
        "output_files": [{
            "path": output_file.name,
            "rows": len(records),
            "bytes": len(output_bytes),
            "sha256": hashlib.sha256(output_bytes).hexdigest(),
        }],
        "entry_selection_policy": "NEAREST_DTE_COMPLETE_SAME_EXPIRY_CALL_PUT_PAIR_THEN_NEAREST_STRIKE_TO_SPOT",
        "terminal_quote_policy": "PRESERVE_15_10_DAILY_EXACT_PAIR_QUOTES_AND_ADD_GLOBAL_FINAL_TIMELINE_TIMESTAMP_QUOTES_FOR_EVERY_UNIQUE_BASE_OPTION_CONTRACT; EXPIRED_CONTRACTS_SETTLE_AT_FINAL_INTRINSIC_VALUE; UNEXPIRED_CONTRACTS_ADJUSTED_BY_INTRINSIC_DIFFERENCE; QUOTE_ONLY_NO_STRATEGY_TICK",
        "generator_version": GENERATOR_VERSION,
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\r\n", encoding="utf-8", newline="\r\n")
    return manifest_path
