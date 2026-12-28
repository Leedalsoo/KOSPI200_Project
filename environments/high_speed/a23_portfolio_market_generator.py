"""Derive a validation-only common market dataset from a prohibited-use P5 source."""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from environments.high_speed.synthetic_replay_adapter import (
    EXPECTED_IDENTITY_STATUS,
    EXPECTED_PROVENANCE,
    EXPECTED_SCHEMA,
    SYNTHETIC_ID_PREFIX,
    SyntheticReplayAdapter,
)

GENERATOR_VERSION = "a23-portfolio-common-market-derivation-v1"
SECONDS_PER_YEAR = 365.0 * 24.0 * 60.0 * 60.0


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def black_scholes_greeks(*, spot: float, strike: float, volatility: float,
                         time_to_expiry_seconds: int, option_type: str) -> tuple[float, float]:
    """Return zero-rate/zero-dividend European delta and gamma."""
    if spot <= 0 or strike <= 0 or volatility <= 0 or time_to_expiry_seconds < 0:
        raise ValueError("A23_PORTFOLIO_GREEKS_INPUT_INVALID")
    option = str(option_type).upper()
    if option not in {"CALL", "PUT"}:
        raise ValueError("A23_PORTFOLIO_GREEKS_OPTION_TYPE_INVALID")
    years = time_to_expiry_seconds / SECONDS_PER_YEAR
    if years == 0:
        if option == "CALL":
            return (1.0 if spot > strike else 0.0), 0.0
        return (-1.0 if spot < strike else 0.0), 0.0
    root_t = math.sqrt(years)
    d1 = (math.log(spot / strike) + 0.5 * volatility * volatility * years) / (volatility * root_t)
    cdf = 0.5 * (1.0 + math.erf(d1 / math.sqrt(2.0)))
    pdf = math.exp(-0.5 * d1 * d1) / math.sqrt(2.0 * math.pi)
    delta = cdf if option == "CALL" else cdf - 1.0
    gamma = pdf / (spot * volatility * root_t)
    return delta, gamma


def _load_source_manifest(source_root: Path) -> tuple[dict[str, Any], str, tuple[dict[str, Any], ...], tuple[dict[str, Any], ...]]:
    manifest_path = source_root / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError("A23_PORTFOLIO_SOURCE_MANIFEST_REQUIRED")
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8-sig"))
    policy = manifest.get("identity_policy") or {}
    if (manifest.get("validation_only") is not True or manifest.get("synthetic") is not True
            or manifest.get("production_runtime_eligible") is not False
            or manifest.get("provenance") != EXPECTED_PROVENANCE
            or policy.get("runtime_use") != "PROHIBITED"):
        raise ValueError("A23_PORTFOLIO_SOURCE_MUST_REMAIN_RUNTIME_PROHIBITED")
    if manifest.get("identity_source_status") != EXPECTED_IDENTITY_STATUS:
        raise ValueError("A23_PORTFOLIO_SOURCE_IDENTITY_STATUS_INVALID")
    output_files = manifest.get("output_files")
    if not isinstance(output_files, list) or not output_files:
        raise ValueError("A23_PORTFOLIO_SOURCE_OUTPUT_FILES_REQUIRED")
    total_rows = 0
    verified = []
    for entry in output_files:
        relative = str(entry.get("path") or "")
        path = (source_root / relative).resolve()
        if path.parent != source_root or not path.is_file():
            raise ValueError("A23_PORTFOLIO_SOURCE_FILE_PATH_INVALID")
        if path.stat().st_size != entry.get("bytes") or _sha256(path) != str(entry.get("sha256", "")).lower():
            raise ValueError("A23_PORTFOLIO_SOURCE_FILE_HASH_MISMATCH")
        with path.open("rb") as handle:
            rows = sum(1 for line in handle if line.strip())
        if rows != entry.get("rows"):
            raise ValueError("A23_PORTFOLIO_SOURCE_FILE_ROW_COUNT_MISMATCH")
        total_rows += rows
        verified.append({"path": relative, "sha256": entry["sha256"], "bytes": entry["bytes"], "rows": rows})
    daily_names = {str(item.get("file") or "") for item in manifest.get("days", [])}
    if not daily_names or "" in daily_names:
        raise ValueError("A23_PORTFOLIO_SOURCE_DAILY_PARTITIONS_REQUIRED")
    daily_files = tuple(item for item in verified if item["path"] in daily_names)
    if len(daily_files) != len(daily_names):
        raise ValueError("A23_PORTFOLIO_SOURCE_DAILY_PARTITION_MANIFEST_MISMATCH")
    daily_rows = sum(item["rows"] for item in daily_files)
    expected_rows = manifest.get("event_rows", daily_rows)
    declared_daily_rows = sum(int(item.get("events", 0)) for item in manifest.get("days", []))
    if daily_rows != expected_rows or declared_daily_rows != expected_rows:
        raise ValueError("A23_PORTFOLIO_SOURCE_TOTAL_ROW_COUNT_MISMATCH")
    return manifest, hashlib.sha256(manifest_bytes).hexdigest(), daily_files, tuple(verified)


def _trading_calendar(source_manifest: dict[str, Any], repo_root: Path, max_expiry: date) -> tuple[str, ...]:
    source_days = [date.fromisoformat(str(item["date"])) for item in source_manifest.get("days", [])]
    if not source_days or source_days != sorted(set(source_days)):
        raise ValueError("A23_PORTFOLIO_SOURCE_TRADING_DAYS_INVALID")
    holidays: set[date] = set()
    for year in range(source_days[0].year, max_expiry.year + 1):
        path = repo_root / "data" / "calendar" / "krx" / f"{year}.json"
        if not path.is_file():
            raise ValueError("A23_PORTFOLIO_KRX_HOLIDAY_SOURCE_REQUIRED")
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        holidays.update(date(int(item[:4]), int(item[4:6]), int(item[6:8])) for item in payload.get("holidays", []))
    days = set(source_days)
    cursor = source_days[-1] + timedelta(days=1)
    while cursor <= max_expiry:
        if cursor.weekday() < 5 and cursor not in holidays:
            days.add(cursor)
        cursor += timedelta(days=1)
    ordered = tuple(sorted(days))
    if max_expiry not in days:
        raise ValueError("A23_PORTFOLIO_EXPIRY_MISSING_FROM_SYNTHETIC_CALENDAR")
    return tuple(item.strftime("%Y%m%d") for item in ordered)


def _transform_record(record: dict[str, Any], *, dataset_name: str, run_id: str,
                      scenario_id: str, seed: int, calendar_index: dict[str, int],
                      source_manifest_sha256: str, source_file: str) -> dict[str, Any]:
    if (record.get("schema") != EXPECTED_SCHEMA or record.get("synthetic") is not True
            or record.get("provenance") != EXPECTED_PROVENANCE):
        raise ValueError("A23_PORTFOLIO_SOURCE_RECORD_INVALID")
    tick = dict(record.get("tick") or {})
    synthetic_id = str(tick.get("synthetic_contract_id") or "")
    source_code = str(tick.get("source_instrument_code") or "")
    if not synthetic_id.startswith(SYNTHETIC_ID_PREFIX) or not source_code:
        raise ValueError("A23_PORTFOLIO_SOURCE_SYNTHETIC_IDENTITY_REQUIRED")
    if tick.get("instrument_identity_status") != EXPECTED_IDENTITY_STATUS:
        raise ValueError("A23_PORTFOLIO_SOURCE_IDENTITY_STATUS_INVALID")
    timestamp = str(tick.get("timestamp") or "")
    observed_date = timestamp[:10].replace("-", "")
    expiry = str(tick.get("expiry") or "")
    if observed_date not in calendar_index or expiry not in calendar_index:
        raise ValueError("A23_PORTFOLIO_DTE_CALENDAR_COVERAGE_MISSING")
    dte = calendar_index[expiry] - calendar_index[observed_date]
    if dte < 0:
        raise ValueError("A23_PORTFOLIO_DTE_NEGATIVE")
    spot = float(tick.get("underlying_price") or 0)
    strike = float(tick.get("strike_price") or 0)
    volatility = float(tick.get("implied_volatility") or 0)
    tte = int(tick.get("time_to_expiry_seconds") or 0)
    option_type = str(tick.get("option_type") or "").upper()
    delta, gamma = black_scholes_greeks(
        spot=spot, strike=strike, volatility=volatility,
        time_to_expiry_seconds=tte, option_type=option_type,
    )
    bid = float(tick.get("bid_price") or 0)
    ask = float(tick.get("ask_price") or 0)
    if spot <= 0 or strike <= 0 or bid <= 0 or ask < bid:
        raise ValueError("A23_PORTFOLIO_SOURCE_QUOTE_INVALID")
    group_id = f"{timestamp}|{expiry}|{strike:.8f}"
    tick.update({
        "instrument_id": synthetic_id,
        "symbol": synthetic_id,
        "validation_only": True,
        "scenario_id": scenario_id,
        "scenario_group_id": group_id,
        "scenario_regime": "NORMAL",
        "dte_trading_days": dte,
        "delta": delta,
        "gamma": gamma,
        "bid_quantity": 1,
        "ask_quantity": 1,
    })
    metadata = {
        "validation_only": True,
        "scenario_id": scenario_id,
        "group_id": group_id,
        "regime": "NORMAL",
        "regime_provenance": "ASSUMED_SYNTHETIC_BASE_SCENARIO",
        "dte_trading_days": dte,
        "dte_provenance": "DERIVED_SYNTHETIC_KRX_HOLIDAY_CALENDAR",
        "contract_identity_authority": "SYNTHETIC_ONLY",
        "identity_source_status": EXPECTED_IDENTITY_STATUS,
        "instrument_family": "STANDARD",
        "product_series": f"{tick.get('contract_class', 'monthly')}:{tick.get('contract_month', '')}",
    }
    source_event_id = str(record.get("event_id") or "")
    event_id = hashlib.sha256(
        f"{run_id}|{source_event_id}|{GENERATOR_VERSION}".encode("utf-8")
    ).hexdigest()
    return {
        "dataset": dataset_name,
        "event_id": event_id,
        "source_event_id": source_event_id,
        "source_lineage": {
            "source_dataset": record.get("dataset"),
            "source_file": source_file,
            "source_manifest_sha256": source_manifest_sha256,
            "source_identity_status": EXPECTED_IDENTITY_STATUS,
        },
        "generator_version": GENERATOR_VERSION,
        "identity_status": EXPECTED_IDENTITY_STATUS,
        "provenance": EXPECTED_PROVENANCE,
        "provider": "A23_PORTFOLIO_VALIDATION_DERIVATION",
        "run_id": run_id,
        "scenario_id": scenario_id,
        "schema": EXPECTED_SCHEMA,
        "seed": seed,
        "source": "SYNTHETIC:DERIVED_SCENARIO",
        "synthetic": True,
        "validation_only": True,
        "scenario_metadata": metadata,
        "tick": tick,
    }


def derive_p5_portfolio_dataset(*, source_root: str | Path, output_root: str | Path,
                                repo_root: str | Path | None = None) -> dict[str, Any]:
    source = Path(source_root).resolve()
    output = Path(output_root).resolve()
    repository = Path(repo_root).resolve() if repo_root is not None else Path.cwd().resolve()
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("A23_PORTFOLIO_SOURCE_OUTPUT_PATH_OVERLAP")
    if output.exists():
        raise FileExistsError("A23_PORTFOLIO_OUTPUT_DATASET_ALREADY_EXISTS")
    source_manifest, source_manifest_sha, source_files, all_source_files = _load_source_manifest(source)
    max_expiry: date | None = None
    for source_file in source_files:
        path = source / source_file["path"]
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                record = json.loads(line)
                tick = record.get("tick") or {}
                expiry_text = str(tick.get("expiry") or "")
                expiry_date = date(int(expiry_text[:4]), int(expiry_text[4:6]), int(expiry_text[6:8]))
                max_expiry = max(max_expiry, expiry_date) if max_expiry else expiry_date
    if max_expiry is None:
        raise ValueError("A23_PORTFOLIO_SOURCE_DATASET_EMPTY")
    trading_days = _trading_calendar(source_manifest, repository, max_expiry)
    calendar_index = {day: index for index, day in enumerate(trading_days)}
    scenario_id = "A23_PORTFOLIO_TREND_UP_SEED20261026"
    run_id = "A23-PORTFOLIO-BASE-3M-SEED20261026"
    dataset_name = output.name
    temp_output = output.with_name(output.name + ".tmp")
    if temp_output.exists():
        raise FileExistsError("A23_PORTFOLIO_TEMP_DATASET_ALREADY_EXISTS")
    temp_output.mkdir(parents=True)
    output_files = []
    total_rows = 0
    try:
        for source_file in source_files:
            source_path = source / source_file["path"]
            target_path = temp_output / source_path.name
            rows = 0
            with source_path.open(encoding="utf-8") as source_handle, target_path.open("w", encoding="utf-8", newline="\n") as target_handle:
                for line in source_handle:
                    if not line.strip():
                        continue
                    transformed = _transform_record(
                        json.loads(line), dataset_name=dataset_name, run_id=run_id,
                        scenario_id=scenario_id, seed=int(source_manifest["seed"]),
                        calendar_index=calendar_index, source_manifest_sha256=source_manifest_sha,
                        source_file=source_path.name,
                    )
                    target_handle.write(json.dumps(transformed, ensure_ascii=False, separators=(",", ":")) + "\n")
                    rows += 1
            total_rows += rows
            output_files.append({
                "path": target_path.name,
                "rows": rows,
                "bytes": target_path.stat().st_size,
                "sha256": _sha256(target_path),
            })
        manifest = {
            "schema": EXPECTED_SCHEMA,
            "schema_version": "a23-portfolio-common-market-v1",
            "dataset": dataset_name,
            "run_id": run_id,
            "generator_version": GENERATOR_VERSION,
            "scenario_id": scenario_id,
            "scenario_ids": [scenario_id],
            "scenario_count": 1,
            "scenario_regimes": {scenario_id: "NORMAL"},
            "seed": int(source_manifest["seed"]),
            "pattern": source_manifest.get("pattern"),
            "provenance": EXPECTED_PROVENANCE,
            "source_type": EXPECTED_PROVENANCE,
            "source": "SYNTHETIC:DERIVED_SCENARIO",
            "synthetic": True,
            "validation_only": True,
            "production_runtime_eligible": False,
            "identity_source_status": EXPECTED_IDENTITY_STATUS,
            "validation_identity_namespace": SYNTHETIC_ID_PREFIX,
            "identity_policy": {
                "mode": "SYNTHETIC_ONLY",
                "synthetic_contract_id_namespace": SYNTHETIC_ID_PREFIX,
                "production_standard_instrument_id_assigned": False,
                "runtime_use": "SYNTHETIC_VALIDATION_ONLY",
                "source_runtime_use": "PROHIBITED",
            },
            "source_dataset": source.name,
            "source_manifest_sha256": source_manifest_sha,
            "source_runtime_use_prohibited": True,
            "source_identity_policy": source_manifest.get("identity_policy"),
            "source_output_files": list(all_source_files),
            "source_replay_partitions": list(source_files),
            "date_start": source_manifest.get("date_start"),
            "date_end": source_manifest.get("date_end"),
            "horizon_months": source_manifest.get("horizon_months"),
            "trading_days": len(source_manifest.get("days", [])),
            "rows": total_rows,
            "output_files": output_files,
            "trading_calendar": {
                "source_type": "SYNTHETIC",
                "authoritative": False,
                "timezone": "Asia/Seoul",
                "trading_days": list(trading_days),
                "lineage": "P5 manifest trading days plus KRX holiday-file exclusions; validation-only calendar",
            },
            "pricing_assumptions": source_manifest.get("pricing_assumptions"),
            "greeks_derivation": {
                "model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_GREEKS_V1",
                "risk_free_rate": 0.0,
                "dividend_yield": 0.0,
                "time_basis": "source time_to_expiry_seconds / ACT_365",
                "option_premiums": "preserved from source scenario; not repriced",
                "delta_gamma": "recomputed from source spot/strike/IV/TTE",
            },
            "contract_multiplier": source_manifest.get("contract_multiplier"),
            "contract_multiplier_source": "P5_SOURCE_LINEAGE_PRESERVED_SYNTHETIC_ONLY",
            "monthly_expiries": source_manifest.get("monthly_expiries"),
            "weekly_series_expiries": source_manifest.get("weekly_series_expiries"),
            "strategy_lifecycle_source": source_manifest.get("strategy_lifecycle"),
            "status": "DERIVED_SYNTHETIC_DATASET_NOT_YET_RUNTIME_ACCEPTED",
        }
        (temp_output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        adapter = SyntheticReplayAdapter(temp_output)
        from environments.high_speed.replay_runner import HighSpeedReplayRunner
        replay_rows = 0
        previous_timestamp = None
        for tick in HighSpeedReplayRunner(temp_output, synthetic_adapter=adapter).events():
            if previous_timestamp is not None and tick.timestamp < previous_timestamp:
                raise ValueError("A23_PORTFOLIO_DERIVED_TIMELINE_ORDER_INVALID")
            previous_timestamp = tick.timestamp
            replay_rows += 1
        if replay_rows != total_rows:
            raise ValueError("A23_PORTFOLIO_DERIVED_REPLAY_ROW_COUNT_MISMATCH")
        os.replace(temp_output, output)
        return {
            "dataset": str(output),
            "rows": total_rows,
            "files": len(output_files),
            "first_date": manifest["date_start"],
            "last_date": manifest["date_end"],
            "trading_days": manifest["trading_days"],
            "scenario_id": scenario_id,
            "source_manifest_sha256": source_manifest_sha,
            "manifest_sha256": _sha256(output / "manifest.json"),
            "status": manifest["status"],
        }
    except Exception:
        shutil.rmtree(temp_output, ignore_errors=True)
        raise
