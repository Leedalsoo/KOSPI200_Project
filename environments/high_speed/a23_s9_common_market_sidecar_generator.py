from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

GENERATOR_VERSION = "a23-s9-common-market-sidecar-v1"
SCHEMA = "reference-canonical-market-tick-v1"
MANIFEST_SCHEMA = "q25-a2-1-s6-syn-evt-manifest-v1"
IDENTITY_STATUS = "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
ID_PREFIX = "SYNTHETIC_CONTRACT:S9-"
STRATEGY_ID = "track9_event_overnight_insurance"
SCENARIO_ID = "A23_S9_COMMON_MARKET_3M_TREND_UP_SEED20261026"
CONTRACT_PROFILE = Path("config/validation_only/track9_independent_synthetic_contract_profile.json")
RISK_PROFILE = Path("config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json")
POLICY = {
    "entry_evaluation_time": "15:00:00",
    "entry_evaluation_timezone": "Asia/Seoul",
    "entry_instrument_selection": "NEAREST_EXPIRY_SAME_STRIKE_ATM_PUT_CALL",
    "pair_quantity_per_leg": 1,
    "opening_move_threshold": "0.01",
    "opening_move_metric": "ABS((next_session_open-previous_close)/previous_close)",
    "at_or_above_threshold_action": "CLOSE_INSURANCE",
    "below_threshold_action": "STOP_LOSS",
    "trailing_profit_exit": "NOT_USED",
}
_KST = ZoneInfo("Asia/Seoul")
_STEP = Decimal("2.5")
_IV = 0.07
_MULTIPLIER = Decimal("100000")


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _dataset_digest(entries: list[dict[str, Any]]) -> str:
    payload = "".join(
        f"{item['path']}|{item['sha256']}|{item['bytes']}|{item['rows']}\n"
        for item in sorted(entries, key=lambda value: value["path"])
    )
    return _sha256_bytes(payload.encode("utf-8"))


def _black_scholes(*, spot: float, strike: float, years: float, option_type: str) -> tuple[float, float, float]:
    if spot <= 0 or strike <= 0 or years <= 0:
        raise ValueError("A23_S9_COMMON_MARKET_PRICING_INPUT_INVALID")
    sigma = _IV
    root_t = math.sqrt(years)
    d1 = (math.log(spot / strike) + 0.5 * sigma * sigma * years) / (sigma * root_t)
    d2 = d1 - sigma * root_t
    cdf1 = 0.5 * (1.0 + math.erf(d1 / math.sqrt(2.0)))
    cdf2 = 0.5 * (1.0 + math.erf(d2 / math.sqrt(2.0)))
    pdf1 = math.exp(-0.5 * d1 * d1) / math.sqrt(2.0 * math.pi)
    if option_type == "CALL":
        price, delta = spot * cdf1 - strike * cdf2, cdf1
    else:
        price, delta = strike * (1.0 - cdf2) - spot * (1.0 - cdf1), cdf1 - 1.0
    gamma = pdf1 / (spot * sigma * root_t)
    return max(price, 0.05), delta, gamma


def _strike_ladder(spot: float) -> tuple[Decimal, ...]:
    value = Decimal(str(spot))
    center = (value / _STEP).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * _STEP
    return tuple(center + _STEP * offset for offset in (-2, -1, 0, 1, 2))


def _contract_id(expiry: str, strike: Decimal, option_type: str) -> str:
    strike_text = format(strike.normalize(), "f")
    return f"{ID_PREFIX}{expiry}-{strike_text}-{option_type}"


def _price_quote(*, spot: float, strike: Decimal, expiry: str, timestamp: str,
                 option_type: str) -> dict[str, float | int]:
    observed = datetime.fromisoformat(timestamp)
    expiry_at = datetime.combine(
        date(int(expiry[:4]), int(expiry[4:6]), int(expiry[6:8])), time(15, 20), tzinfo=_KST
    )
    tte = int((expiry_at - observed).total_seconds())
    if tte <= 0:
        raise ValueError("A23_S9_COMMON_MARKET_EXPIRY_NOT_AFTER_QUOTE")
    years = tte / (365.0 * 24.0 * 60.0 * 60.0)
    mid, delta, gamma = _black_scholes(
        spot=spot, strike=float(strike), years=years, option_type=option_type,
    )
    mid_decimal = Decimal(str(mid)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    bid = max(Decimal("0.05"), mid_decimal * Decimal("0.99")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    ask = max(bid + Decimal("0.01"), (mid_decimal * Decimal("1.01")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    intrinsic = max(0.0, spot - float(strike)) if option_type == "CALL" else max(0.0, float(strike) - spot)
    return {
        "bid": float(bid), "ask": float(ask), "last": float(mid_decimal),
        "mid": float(mid_decimal), "delta": delta, "gamma": gamma,
        "tte": tte, "intrinsic": intrinsic,
        "time_value": max(0.0, float(mid_decimal) - intrinsic),
    }


def derive_s9_common_market_sidecar(*, source_root: str | Path, output_root: str | Path,
                                    repo_root: str | Path | None = None,
                                    seed: int = 20261229) -> dict[str, Any]:
    source = Path(source_root).resolve()
    output = Path(output_root).resolve()
    repository = Path(repo_root).resolve() if repo_root is not None else Path.cwd().resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("A23_S9_COMMON_MARKET_SOURCE_OUTPUT_OVERLAP")
    if output.exists():
        raise FileExistsError("A23_S9_COMMON_MARKET_OUTPUT_ALREADY_EXISTS")
    source_manifest_path = source / "manifest.json"
    if not source_manifest_path.is_file():
        raise ValueError("A23_S9_COMMON_MARKET_SOURCE_MANIFEST_REQUIRED")
    source_manifest_bytes = source_manifest_path.read_bytes()
    source_manifest = json.loads(source_manifest_bytes.decode("utf-8-sig"))
    if (source_manifest.get("synthetic") is not True
            or source_manifest.get("validation_only") is not True
            or source_manifest.get("production_runtime_eligible") is not False
            or source_manifest.get("identity_source_status") != IDENTITY_STATUS):
        raise ValueError("A23_S9_COMMON_MARKET_SOURCE_NOT_VALIDATION_ONLY")
    source_entries = source_manifest.get("output_files")
    if not isinstance(source_entries, list) or not source_entries:
        raise ValueError("A23_S9_COMMON_MARKET_SOURCE_FILES_REQUIRED")

    batches: dict[str, dict[str, dict[str, Any]]] = {}
    verified_source_files: list[dict[str, Any]] = []
    source_rows = 0
    for entry in source_entries:
        relative = str(entry.get("path") or "")
        if not relative or Path(relative).name != relative:
            raise ValueError("A23_S9_COMMON_MARKET_SOURCE_FILE_PATH_INVALID")
        path = (source / relative).resolve()
        if path.parent != source or not path.is_file():
            raise ValueError("A23_S9_COMMON_MARKET_SOURCE_FILE_MISSING")
        digest = _sha256_file(path)
        rows = sum(1 for line in path.open(encoding="utf-8") if line.strip())
        if (digest != str(entry.get("sha256", "")).lower()
                or path.stat().st_size != entry.get("bytes") or rows != entry.get("rows")):
            raise ValueError("A23_S9_COMMON_MARKET_SOURCE_FILE_EVIDENCE_MISMATCH")
        verified_source_files.append({
            "path": relative, "sha256": digest, "bytes": path.stat().st_size, "rows": rows,
        })
        source_rows += rows
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                record = json.loads(line)
                tick = record.get("tick") or {}
                if (record.get("schema") != SCHEMA or record.get("provenance") != "DERIVED_SCENARIO"
                        or record.get("synthetic") is not True or record.get("validation_only") is not True
                        or tick.get("validation_only") is not True
                        or tick.get("instrument_identity_status") != IDENTITY_STATUS):
                    raise ValueError("A23_S9_COMMON_MARKET_SOURCE_RECORD_INVALID")
                timestamp = str(tick.get("timestamp") or "")
                observed = datetime.fromisoformat(timestamp)
                if observed.tzinfo is None:
                    raise ValueError("A23_S9_COMMON_MARKET_SOURCE_TIMESTAMP_INVALID")
                day = observed.strftime("%Y%m%d")
                spot = float(tick.get("underlying_price") or 0)
                if not math.isfinite(spot) or spot <= 0:
                    raise ValueError("A23_S9_COMMON_MARKET_SOURCE_SPOT_INVALID")
                batch = batches.setdefault(day, {}).setdefault(timestamp, {
                    "spot": spot, "source_file": relative,
                    "source_event_id": str(record.get("event_id") or ""),
                })
                if abs(float(batch["spot"]) - spot) > 1e-9:
                    raise ValueError("A23_S9_COMMON_MARKET_SOURCE_SPOT_CONFLICT")
    if source_rows != source_manifest.get("rows"):
        raise ValueError("A23_S9_COMMON_MARKET_SOURCE_TOTAL_ROWS_MISMATCH")

    days = sorted(batches)
    if len(days) < 3:
        raise ValueError("A23_S9_COMMON_MARKET_MINIMUM_THREE_SESSIONS_REQUIRED")
    for day in days:
        times = sorted(batches[day])
        if not times or not any(value[11:19] == "08:45:00" for value in times):
            raise ValueError("A23_S9_COMMON_MARKET_SESSION_OPEN_PROXY_MISSING")
        if not any(value[11:19] == "15:00:00" for value in times):
            raise ValueError("A23_S9_COMMON_MARKET_S9_ENTRY_TIME_MISSING")

    source_calendar = source_manifest.get("trading_calendar")
    if not isinstance(source_calendar, dict) or source_calendar.get("authoritative") is not False:
        raise ValueError("A23_S9_COMMON_MARKET_SYNTHETIC_CALENDAR_REQUIRED")
    calendar_days = [str(item).replace("-", "") for item in source_calendar.get("trading_days", [])]
    trading_calendar = {
        **source_calendar,
        "calendar_id": "A23_S9_COMMON_MARKET_SYNTHETIC_CALENDAR_V1",
        "trading_days": [f"{day[:4]}-{day[4:6]}-{day[6:8]}" for day in calendar_days],
    }
    calendar_index = {day: index for index, day in enumerate(calendar_days)}
    if not calendar_days or calendar_days != sorted(set(calendar_days)):
        raise ValueError("A23_S9_COMMON_MARKET_CALENDAR_INVALID")
    declared_monthly_expiries = sorted(set(
        str(value) for value in source_manifest.get("monthly_expiries", {}).values()
    ))
    monthly_expiries = [expiry for expiry in declared_monthly_expiries if expiry in calendar_index]
    if not monthly_expiries:
        raise ValueError("A23_S9_COMMON_MARKET_MONTHLY_EXPIRY_CALENDAR_INVALID")

    entry_pair_by_date: dict[str, dict[str, Any] | None] = {}
    contract_universe_by_date: dict[str, list[str]] = {}
    contract_details: dict[str, dict[str, Any]] = {}
    for index, day in enumerate(days):
        next_day = days[index + 1] if index + 1 < len(days) else None
        expiry_cutoff = next_day or day
        expiry = min((item for item in monthly_expiries if item > expiry_cutoff), default=None)
        if expiry is None:
            entry_pair_by_date[day] = None
            contract_universe_by_date[day] = []
            continue
        entry_timestamp = next(value for value in sorted(batches[day]) if value[11:19] == "15:00:00")
        entry_spot = float(batches[day][entry_timestamp]["spot"])
        strikes = _strike_ladder(entry_spot)
        center = strikes[2]
        distances = sorted(abs(Decimal(str(entry_spot)) - strike) for strike in strikes)
        tied = len(distances) > 1 and distances[0] == distances[1]
        symbols: list[str] = []
        for strike in strikes:
            for option_type in ("PUT", "CALL"):
                symbol = _contract_id(expiry, strike, option_type)
                symbols.append(symbol)
                contract_details[symbol] = {
                    "expiry": expiry, "strike": strike, "option_type": option_type,
                }
        contract_universe_by_date[day] = sorted(set(symbols))
        entry_pair_by_date[day] = None if tied else {
            "expiry": expiry,
            "strike": format(center.normalize(), "f"),
            "put_symbol": _contract_id(expiry, center, "PUT"),
            "call_symbol": _contract_id(expiry, center, "CALL"),
            "entry_timestamp": entry_timestamp,
            "underlying_price": str(entry_spot),
            "status": (
                "BLOCKED_ATM_STRIKE_TIE" if tied else
                "ENTRY_DISABLED_NO_NEXT_SESSION_IN_SOURCE_WINDOW" if next_day is None else
                "ENTRY_DISABLED_NO_PRIOR_CLOSE_IN_SOURCE_WINDOW" if index == 0 else
                "SYNTHETIC_CANDIDATE_PAIR"
            ),
        }

    session_lineage: dict[str, dict[str, Any]] = {}
    for index, day in enumerate(days):
        day_times = sorted(batches[day])
        open_timestamp = next(value for value in day_times if value[11:19] == "08:45:00")
        open_value = str(batches[day][open_timestamp]["spot"])
        previous_ref = None
        if index > 0:
            previous_day = days[index - 1]
            previous_timestamp = sorted(batches[previous_day])[-1]
            previous_ref = {
                "value": str(batches[previous_day][previous_timestamp]["spot"]),
                "timestamp": previous_timestamp,
                "source_file": batches[previous_day][previous_timestamp]["source_file"],
                "provenance": "ASSUMED_SYNTHETIC_COMMON_MARKET_LAST_TICK_CLOSE_PROXY",
            }
        session_lineage[day] = {
            "previous_official_close": previous_ref,
            "next_session_official_open": {
                "value": open_value, "timestamp": open_timestamp,
                "source_file": batches[day][open_timestamp]["source_file"],
                "provenance": "ASSUMED_SYNTHETIC_COMMON_MARKET_FIRST_TICK_OPEN_PROXY",
            },
        }

    opening_move_outcomes: dict[str, str] = {}
    opening_move_values: dict[str, str] = {}
    for day in days[1:-1]:
        previous_ref = session_lineage[day]["previous_official_close"]
        open_ref = session_lineage[day]["next_session_official_open"]
        previous_value = Decimal(str(previous_ref["value"]))
        open_value = Decimal(str(open_ref["value"]))
        absolute_move = abs((open_value - previous_value) / previous_value)
        opening_move_values[day] = str(absolute_move)
        opening_move_outcomes[day] = "CLOSE_INSURANCE" if absolute_move >= Decimal("0.01") else "STOP_LOSS"

    output.mkdir(parents=True, exist_ok=False)
    output_entries: list[dict[str, Any]] = []
    total_output_rows = 0
    previous_day_pair: dict[str, Any] | None = None
    sequence = 0
    for index, day in enumerate(days):
        day_rows: list[dict[str, Any]] = []
        current_symbols = contract_universe_by_date[day]
        current_pair = entry_pair_by_date[day]
        carry_pair = previous_day_pair
        current_pair_symbols = ({current_pair["put_symbol"], current_pair["call_symbol"]}
                                if current_pair else set())
        carry_pair_symbols = ({carry_pair["put_symbol"], carry_pair["call_symbol"]}
                              if carry_pair else set())
        for timestamp in sorted(batches[day]):
            spot = float(batches[day][timestamp]["spot"])
            symbols = set(current_symbols) | carry_pair_symbols
            if not symbols:
                continue
            if timestamp[11:19] == "08:45:00":
                priority = sorted(carry_pair_symbols)
            elif timestamp[11:19] == "15:00:00":
                priority = sorted(current_pair_symbols)
            else:
                priority = []
            ordered_symbols = priority + sorted(symbols.difference(priority))
            for symbol in ordered_symbols:
                details = contract_details[symbol]
                expiry = str(details["expiry"])
                strike = Decimal(details["strike"])
                option_type = str(details["option_type"])
                quote = _price_quote(
                    spot=spot, strike=strike, expiry=expiry,
                    timestamp=timestamp, option_type=option_type,
                )
                dte = calendar_index[expiry] - calendar_index[day]
                if dte < 0:
                    raise ValueError("A23_S9_COMMON_MARKET_NEGATIVE_DTE")
                sequence += 1
                group_id = f"{timestamp}|{expiry}|{format(strike.normalize(), 'f')}"
                source_event_id = str(batches[day][timestamp]["source_event_id"])
                event_id = _sha256_bytes(
                    f"{SCENARIO_ID}|{source_event_id}|{symbol}|{GENERATOR_VERSION}".encode("utf-8")
                )
                tick = {
                    "timestamp": timestamp,
                    "underlying_price": spot,
                    "underlying_symbol": "KOSPI200_SYNTHETIC_COMMON_MARKET",
                    "underlying_observed_hour": timestamp[11:13],
                    "underlying_source": "SYNTHETIC:DERIVED_SCENARIO",
                    "strike_price": float(strike),
                    "option_type": option_type,
                    "contract_multiplier": float(_MULTIPLIER),
                    "bid_price": quote["bid"], "ask_price": quote["ask"],
                    "last_price": quote["last"], "volume": 1, "quote_only": True,
                    "bid_quantity": 1, "ask_quantity": 1,
                    "seq_id": sequence, "expiry": expiry,
                    "symbol": symbol, "option_observed_hour": timestamp[11:13],
                    "option_source": "SYNTHETIC:DERIVED_SCENARIO",
                    "underlying_sequence": sequence,
                    "instrument_id": symbol, "synthetic_contract_id": symbol,
                    "source_instrument_code": "S9_SYNTHETIC_VALIDATION_ONLY",
                    "instrument_identity_status": IDENTITY_STATUS,
                    "contract_class": "monthly", "contract_month": expiry[:6],
                    "theoretical_mid_price": quote["mid"],
                    "intrinsic_value": quote["intrinsic"], "time_value": quote["time_value"],
                    "time_to_expiry_seconds": quote["tte"],
                    "implied_volatility": _IV, "delta": quote["delta"], "gamma": quote["gamma"],
                    "validation_only": True, "scenario_id": SCENARIO_ID,
                    "scenario_group_id": group_id, "scenario_regime": "NORMAL",
                    "dte_trading_days": dte,
                }
                day_rows.append({
                    "dataset": "A23_S9_COMMON_MARKET_3M_TREND_UP_SEED20261026",
                    "event_id": event_id, "source_event_id": source_event_id,
                    "source_lineage": {
                        "source_dataset": source_manifest.get("dataset"),
                        "source_file": batches[day][timestamp]["source_file"],
                        "source_manifest_sha256": _sha256_bytes(source_manifest_bytes),
                        "source_identity_status": IDENTITY_STATUS,
                        "source_timestamp": timestamp,
                        "source_underlying_price": str(spot),
                    },
                    "generator_version": GENERATOR_VERSION,
                    "identity_status": IDENTITY_STATUS,
                    "provenance": "DERIVED_SCENARIO",
                    "provider": "A23_S9_COMMON_MARKET_DERIVATION",
                    "run_id": f"A23-S9-COMMON-MARKET-{seed}",
                    "scenario_id": SCENARIO_ID, "schema": SCHEMA,
                    "seed": seed, "source": "SYNTHETIC:DERIVED_SCENARIO",
                    "synthetic": True, "validation_only": True,
                    "scenario_metadata": {
                        "validation_only": True, "scenario_id": SCENARIO_ID,
                        "group_id": group_id, "regime": "NORMAL",
                        "regime_provenance": "ASSUMED_SYNTHETIC_COMMON_MARKET_BASE",
                        "dte_trading_days": dte,
                        "dte_provenance": "DERIVED_SYNTHETIC_COMMON_MARKET_CALENDAR",
                        "contract_identity_authority": "SYNTHETIC_ONLY",
                        "identity_source_status": IDENTITY_STATUS,
                        "instrument_family": "STANDARD",
                        "product_series": f"S9_MONTHLY:{expiry[:6]}",
                    },
                    "tick": tick,
                })
        if not day_rows:
            raise ValueError("A23_S9_COMMON_MARKET_DAILY_QUOTE_ROWS_EMPTY")
        path = output / f"{day}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in day_rows:
                handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
        entry = {
            "path": path.name, "sha256": _sha256_file(path),
            "bytes": path.stat().st_size, "rows": len(day_rows),
        }
        output_entries.append(entry)
        total_output_rows += len(day_rows)
        previous_day_pair = current_pair

    source_manifest_sha = _sha256_bytes(source_manifest_bytes)
    first_entry = output_entries[0]
    first_valid_lineage = next(
        item for item in session_lineage.values()
        if item.get("previous_official_close") is not None
    )
    first_ref = first_valid_lineage["previous_official_close"]
    first_open = first_valid_lineage["next_session_official_open"]
    contract_profile_path = repository / CONTRACT_PROFILE
    risk_profile_path = repository / RISK_PROFILE
    if not contract_profile_path.is_file() or not risk_profile_path.is_file():
        raise ValueError("A23_S9_COMMON_MARKET_PROFILE_FILES_REQUIRED")
    primary_path = output / first_entry["path"]
    try:
        manifest_output_path = primary_path.relative_to(repository).as_posix()
    except ValueError:
        manifest_output_path = str(primary_path)
    manifest = {
        "schema": SCHEMA, "schema_version": MANIFEST_SCHEMA,
        "dataset": "A23_S9_COMMON_MARKET_3M_TREND_UP_SEED20261026",
        "dataset_id": "A23_S9_COMMON_MARKET_3M_TREND_UP_SEED20261026",
        "strategy_id": STRATEGY_ID, "strategy_code_version": "3.0",
        "run_id": f"A23-S9-COMMON-MARKET-{seed}",
        "generator_version": GENERATOR_VERSION, "seed": seed,
        "scenario_id": SCENARIO_ID, "scenario_ids": [SCENARIO_ID],
        "scenario_count": 1, "scenario_regimes": {SCENARIO_ID: "NORMAL"},
        "provenance": "DERIVED_SCENARIO", "source_type": "DERIVED_SCENARIO",
        "source": "SYNTHETIC:DERIVED_SCENARIO", "synthetic": True,
        "validation_only": True, "runtime_eligible": False,
        "production_runtime_eligible": False, "orders_allowed": False,
        "identity_source_status": IDENTITY_STATUS,
        "validation_identity_namespace": ID_PREFIX,
        "identity_policy": {
            "mode": "SYNTHETIC_ONLY", "synthetic_contract_id_namespace": "SYNTHETIC_CONTRACT:",
            "production_standard_instrument_id_assigned": False,
            "runtime_use": "VALIDATION_ONLY",
        },
        "expiry_is_authoritative": False,
        "contract_multiplier": str(_MULTIPLIER),
        "contract_multiplier_provenance": "SYNTHETIC_VALIDATION_PROFILE_ONLY",
        "contract_profile_path": CONTRACT_PROFILE.as_posix(),
        "contract_profile_sha256": _sha256_file(contract_profile_path),
        "risk_profile_path": RISK_PROFILE.as_posix(),
        "risk_profile_sha256": _sha256_file(risk_profile_path),
        "strategy_policy": POLICY,
        "official_data_status": {
            "kis_live_order_access": "MISSING",
            "official_contract_multiplier": "MISSING",
            "official_next_session_open": "MISSING",
            "official_option_quotes": "MISSING",
            "official_previous_close": "MISSING",
            "official_tradability": "MISSING",
            "official_trading_calendar": "MISSING",
            "official_virtual_account": "MISSING",
        },
        "synthetic_reference_inputs": {
            "previous_official_close": first_ref["value"],
            "previous_official_close_provenance": first_ref["provenance"],
            "next_session_official_open": first_open["value"],
            "next_session_official_open_provenance": first_open["provenance"],
        },
        "session_reference_semantics": (
            "For tick date D, previous_official_close is the prior session's last synthetic market mark; "
            "next_session_official_open is D's first 08:45 synthetic market mark. Both are proxies, not official values. "
            "The current-session open is unavailable to the adapter before its timestamp."
        ),
        "session_open_close_lineage": session_lineage,
        "contract_universe_by_date": contract_universe_by_date,
        "entry_pair_by_date": entry_pair_by_date,
        "accepted_market_scenario_ids": [SCENARIO_ID, str(source_manifest.get("scenario_id") or "")],
        "source_market_scenario_id": source_manifest.get("scenario_id"),
        "source_dataset": source_manifest.get("dataset"),
        "source_manifest_sha256": source_manifest_sha,
        "source_output_files": verified_source_files,
        "source_rows": source_rows,
        "source_timestamp_count": sum(len(value) for value in batches.values()),
        "date_start": days[0], "date_end": days[-1],
        "market_day_count": len(days),
        "market_timestamp_count": sum(len(value) for value in batches.values()),
        "candidate_entry_day_count": sum(bool(value) for value in entry_pair_by_date.values()),
        "entry_disabled_dates": [days[0], days[-1]],
        "entry_enabled_dates": [day for day in days[1:-1] if entry_pair_by_date[day] is not None],
        "entry_disabled_time": "15:00:00",
        "entry_disabled_reason_by_date": {
            days[0]: "NO_PRIOR_SESSION_CLOSE_PROXY_IN_SOURCE_WINDOW",
            days[-1]: "NO_NEXT_SESSION_IN_SOURCE_WINDOW",
        },
        "expected_natural_entry_day_count": sum(
            bool(entry_pair_by_date[day]) and day not in {days[0], days[-1]}
            and session_lineage[day]["previous_official_close"] is not None
            for day in days
        ),
        "synthetic_opening_move_by_date": opening_move_values,
        "synthetic_opening_move_policy_outcome_counts": {
            outcome: sum(value == outcome for value in opening_move_outcomes.values())
            for outcome in ("STOP_LOSS", "CLOSE_INSURANCE")
        },
        "quote_only": True, "volume_provenance": "SYNTHETIC_PLACEHOLDER_NON_TRADE",
        "declared_monthly_expiries_outside_calendar": [
            expiry for expiry in declared_monthly_expiries if expiry not in calendar_index
        ],
        "pricing_assumptions": {
            "model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND",
            "implied_volatility": _IV,
            "implied_volatility_provenance": "ASSUMED_SYNTHETIC_CONSTANT",
            "strike_step": str(_STEP), "strike_ladder_count": 5,
            "quote_spread_each_side_fraction": "0.01",
            "minimum_option_quote_price": "0.05",
            "time_basis": "ACT/365 seconds to 15:20 KST on synthetic expiry date",
            "contract_multiplier": str(_MULTIPLIER),
        },
        "trading_calendar": trading_calendar,
        "output_path": manifest_output_path,
        "output_sha256": first_entry["sha256"],
        "output_bytes": first_entry["bytes"],
        "rows": first_entry["rows"],
        "output_files": output_entries,
        "dataset_rows": total_output_rows,
        "dataset_sha256": _dataset_digest(output_entries),
        "dataset_file": first_entry["path"],
        "status": "DERIVED_SYNTHETIC_COMMON_MARKET_S9_SIDECAR_NOT_RUNTIME_ACCEPTED",
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {
        "output_root": str(output), "manifest_path": str(manifest_path),
        "manifest_sha256": _sha256_file(manifest_path),
        "dataset_sha256": manifest["dataset_sha256"],
        "rows": total_output_rows, "market_days": len(days),
        "market_timestamps": manifest["market_timestamp_count"],
        "candidate_entry_days": manifest["candidate_entry_day_count"],
        "expected_natural_entry_days": manifest["expected_natural_entry_day_count"],
        "output_files": len(output_entries),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate validation-only S9 quotes on the common market path")
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--seed", type=int, default=20261229)
    args = parser.parse_args()
    result = derive_s9_common_market_sidecar(
        source_root=args.source_root, output_root=args.output_root,
        repo_root=args.repo_root, seed=args.seed,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
