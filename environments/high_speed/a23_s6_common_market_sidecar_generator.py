"""S6 strategy-scoped weekly quote sidecar on the A23 shared synthetic timeline."""
from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from environments.high_speed.replay_runner import HighSpeedReplayRunner
from environments.high_speed.synthetic_replay_adapter import (
    EXPECTED_IDENTITY_STATUS,
    EXPECTED_PROVENANCE,
    EXPECTED_SCHEMA,
    SYNTHETIC_ID_PREFIX,
    SyntheticReplayAdapter,
)

VERSION = "a23-s6-common-market-weekly-sidecar-v1"
SCENARIO = "A23_S6_COMMON_MARKET_TREND_UP_SEED20261026"
MULTIPLIER = Decimal("250000")
IV = 0.07
STRIKE_STEP = Decimal("2.5")
RANK5_OFFSET = Decimal("12.5")
RANK6_OFFSET = Decimal("15.0")
QUOTE_FLOOR = Decimal("0.05")
SPREAD = Decimal("0.02")
ENTRY_PREMIUM_LIMIT_KRW = Decimal("622500")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _strike(value: Decimal) -> Decimal:
    return (value / STRIKE_STEP).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * STRIKE_STEP


def _cdf(value: float) -> float:
    return 0.5 * (1.0 + math.erf(value / math.sqrt(2.0)))


def _bs_quote(spot: float, strike: float, seconds: int, kind: str) -> tuple[float, float, float]:
    intrinsic = max(0.0, spot - strike) if kind == "CALL" else max(0.0, strike - spot)
    if seconds <= 0:
        delta = (1.0 if spot > strike else 0.0) if kind == "CALL" else (-1.0 if spot < strike else 0.0)
        return intrinsic, delta, 0.0
    years = seconds / 31536000.0
    root = math.sqrt(years)
    d1 = (math.log(spot / strike) + 0.5 * IV * IV * years) / (IV * root)
    d2 = d1 - IV * root
    if kind == "CALL":
        premium = spot * _cdf(d1) - strike * _cdf(d2)
        delta = _cdf(d1)
    else:
        premium = strike * _cdf(-d2) - spot * _cdf(-d1)
        delta = _cdf(d1) - 1.0
    gamma = math.exp(-0.5 * d1 * d1) / math.sqrt(2.0 * math.pi) / (spot * IV * root)
    return max(0.0, premium), delta, gamma


def _next_weekly_expiry(day: date, weekly_days: list[date]) -> date:
    future = [candidate for candidate in weekly_days if candidate > day]
    if future:
        return min(future)
    candidate = day + timedelta(days=1)
    while candidate.weekday() not in (0, 3):
        candidate += timedelta(days=1)
    return candidate


def generate_s6_common_market_sidecar(
    *,
    base_dataset: str | Path,
    output_dataset: str | Path,
    manifest_path: str | Path,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    repo = Path(repo_root or Path.cwd()).resolve()
    base = Path(base_dataset).resolve()
    output = Path(output_dataset).resolve()
    manifest_file = Path(manifest_path).resolve()
    if output.exists() or output == base or output in base.parents or base in output.parents:
        raise FileExistsError("A23_S6_OUTPUT_DATASET_INVALID")
    if manifest_file.exists():
        raise FileExistsError("A23_S6_OUTPUT_MANIFEST_ALREADY_EXISTS")
    base_adapter = SyntheticReplayAdapter(base)
    base_manifest = base_adapter.manifest
    if (
        base_manifest.get("schema_version") != "a23-portfolio-common-market-v1"
        or base_manifest.get("validation_only") is not True
        or base_manifest.get("production_runtime_eligible") is not False
        or base_manifest.get("source_runtime_use_prohibited") is not True
    ):
        raise ValueError("A23_S6_BASE_NOT_SYNTHETIC_COMMON_MARKET")
    base_manifest_path = base / "manifest.json"
    base_manifest_sha = _sha(base_manifest_path)
    output_files = list(base_manifest.get("output_files") or ())
    if len(output_files) != 62 or int(base_manifest.get("rows") or 0) != 53550:
        raise ValueError("A23_S6_BASE_COVERAGE_EXPECTED_62_DAYS_53550_ROWS")

    spots: dict[datetime, Decimal] = {}
    day_spots_10am: dict[date, Decimal] = {}
    for item in sorted(output_files, key=lambda value: str(value["path"])):
        path = base / str(item["path"])
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            tick = record.get("tick")
            if not isinstance(tick, dict):
                raise ValueError("A23_S6_BASE_TICK_REQUIRED")
            stamp = datetime.fromisoformat(str(tick["timestamp"]))
            spot = Decimal(str(tick["underlying_price"]))
            if stamp.tzinfo is None or spot <= 0:
                raise ValueError("A23_S6_BASE_TIMESTAMP_OR_SPOT_INVALID")
            if stamp in spots and spots[stamp] != spot:
                raise ValueError(f"A23_S6_BASE_SPOT_CONFLICT:{stamp.isoformat()}")
            spots[stamp] = spot
            if stamp.hour == 10 and stamp.minute == 0:
                if stamp.date() in day_spots_10am and day_spots_10am[stamp.date()] != spot:
                    raise ValueError("A23_S6_10AM_REFERENCE_CONFLICT")
                day_spots_10am[stamp.date()] = spot
    ordered_spots = sorted(spots.items())
    if len(ordered_spots) != 5193:
        raise ValueError(f"A23_S6_BASE_TIMESTAMP_COUNT_MISMATCH:{len(ordered_spots)}")
    trading_days = sorted({stamp.date() for stamp, _ in ordered_spots})
    if len(trading_days) != 62 or set(trading_days) != set(day_spots_10am):
        raise ValueError("A23_S6_BASE_DAILY_10AM_REFERENCE_COVERAGE_INCOMPLETE")

    weekly_days = [day for day in trading_days if day.weekday() in (0, 3)]
    next_weekly = trading_days[-1] + timedelta(days=1)
    while next_weekly.weekday() not in (0, 3):
        next_weekly += timedelta(days=1)
    weekly_days.append(next_weekly)
    calendar_days = sorted(set(trading_days) | set(weekly_days))
    expiry_by_day = {day: _next_weekly_expiry(day, weekly_days) for day in trading_days}
    grouped_reference: dict[date, list[Decimal]] = defaultdict(list)
    for day, expiry in expiry_by_day.items():
        grouped_reference[expiry].append(day_spots_10am[day])
    center_by_expiry = {
        expiry: _strike(sum(values, Decimal("0")) / Decimal(len(values)))
        for expiry, values in grouped_reference.items()
    }

    output.mkdir(parents=True)
    output_file = output / f"{trading_days[0]:%Y%m%d}.jsonl"
    rows = 0
    sequence = 0
    premium_by_day: dict[str, Decimal] = {}
    daily_expiry_map: dict[str, str] = {}
    daily_centers: dict[str, str] = {}
    with output_file.open("w", encoding="utf-8", newline="\n") as handle:
        for stamp, spot_decimal in ordered_spots:
            day = stamp.date()
            expiry = expiry_by_day[day]
            center = center_by_expiry[expiry]
            expiry_stamp = datetime.combine(expiry, time(15, 10), tzinfo=stamp.tzinfo)
            seconds = max(0, int((expiry_stamp - stamp).total_seconds()))
            expiry_text = expiry.strftime("%Y%m%d")
            day_text = day.strftime("%Y%m%d")
            daily_expiry_map[day_text] = expiry_text
            daily_centers[day_text] = format(center, "f")
            strikes = (
                center - RANK6_OFFSET,
                center - RANK5_OFFSET,
                center,
                center + RANK5_OFFSET,
                center + RANK6_OFFSET,
            )
            rank5_ask_sum = Decimal("0")
            for strike in strikes:
                for kind in ("PUT", "CALL"):
                    sequence += 1
                    spot = float(spot_decimal)
                    strike_value = float(strike)
                    theoretical, delta, gamma = _bs_quote(spot, strike_value, seconds, kind)
                    mid = max(float(QUOTE_FLOOR), theoretical)
                    spread = max(float(SPREAD), mid * 0.02)
                    bid = max(0.01, round(mid - spread / 2.0, 2))
                    ask = max(bid + 0.01, round(mid + spread / 2.0, 2))
                    symbol = f"SYNTH-S6-1-{day_text}-{kind}-{format(strike, 'f')}"
                    contract_id = f"{SYNTHETIC_ID_PREFIX}{symbol}"
                    if strike == center - RANK5_OFFSET and kind == "PUT":
                        rank5_ask_sum += Decimal(str(ask))
                    if strike == center + RANK5_OFFSET and kind == "CALL":
                        rank5_ask_sum += Decimal(str(ask))
                    tick = {
                        "timestamp": stamp.isoformat(),
                        "underlying_price": spot,
                        "underlying_symbol": "SYNTHETIC-KOSPI200",
                        "underlying_observed_hour": stamp.strftime("%Y%m%d%H"),
                        "underlying_source": "SYNTHETIC:DERIVED_SCENARIO",
                        "strike_price": strike_value,
                        "option_type": kind,
                        "contract_multiplier": float(MULTIPLIER),
                        "bid_price": bid,
                        "ask_price": ask,
                        "last_price": round(mid, 2),
                        "volume": 1,
                        "bid_quantity": 1,
                        "ask_quantity": 1,
                        "seq_id": sequence,
                        "expiry": expiry_text,
                        "symbol": symbol,
                        "option_observed_hour": stamp.strftime("%H:%M:%S"),
                        "option_source": "SYNTHETIC:DERIVED_SCENARIO",
                        "instrument_id": contract_id,
                        "synthetic_contract_id": contract_id,
                        "source_instrument_code": symbol,
                        "instrument_identity_status": EXPECTED_IDENTITY_STATUS,
                        "contract_class": "weekly",
                        "contract_month": expiry_text[:6],
                        "theoretical_mid_price": theoretical,
                        "intrinsic_value": max(0.0, spot - strike_value)
                        if kind == "CALL" else max(0.0, strike_value - spot),
                        "time_value": max(
                            0.0,
                            theoretical - (max(0.0, spot - strike_value)
                            if kind == "CALL" else max(0.0, strike_value - spot)),
                        ),
                        "time_to_expiry_seconds": seconds,
                        "implied_volatility": IV,
                        "delta": delta,
                        "gamma": gamma,
                        "underlying_sequence": sequence,
                    }
                    metadata = {
                        "validation_only": True,
                        "scenario_id": SCENARIO,
                        "trading_date": day_text,
                        "expiry": expiry_text,
                        "group_id": f"S6_{day_text}",
                        "leg_role": f"{kind}_{format(strike, 'f')}",
                        "rank5_offset": format(RANK5_OFFSET, "f"),
                        "rank6_offset": format(RANK6_OFFSET, "f"),
                        "ranked_pair_center": format(center, "f"),
                        "expiry_is_authoritative": False,
                        "runtime_eligible": False,
                        "source_type": EXPECTED_PROVENANCE,
                        "contract_identity_authority": "SYNTHETIC_ONLY",
                        "identity_source_status": EXPECTED_IDENTITY_STATUS,
                        "instrument_family": "STANDARD",
                        "product_series": "WEEKLY",
                        "pricing_model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365",
                        "implied_volatility_assumption": IV,
                        "risk_free_rate_assumption": 0,
                        "dividend_yield_assumption": 0,
                        "quote_floor_assumption": float(QUOTE_FLOOR),
                        "strategy_signal_injection": False,
                    }
                    record = {
                        "schema": EXPECTED_SCHEMA,
                        "provenance": EXPECTED_PROVENANCE,
                        "synthetic": True,
                        "source": "SYNTHETIC:DERIVED_SCENARIO",
                        "provider": "A23_S6_COMMON_MARKET_SIDECAR",
                        "generator_version": VERSION,
                        "scenario_id": SCENARIO,
                        "event_id": hashlib.sha256(
                            f"{SCENARIO}|{stamp.isoformat()}|{contract_id}|{sequence}".encode("utf-8")
                        ).hexdigest(),
                        "seed": int(base_manifest.get("seed", 20261026)),
                        "tick": tick,
                        "scenario_metadata": metadata,
                    }
                    handle.write(json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n")
                    rows += 1
            if stamp.hour == 10 and stamp.minute == 0:
                premium_by_day[day_text] = rank5_ask_sum * MULTIPLIER
    if rows != len(ordered_spots) * 10:
        raise ValueError("A23_S6_SIDECAR_ROW_COUNT_MISMATCH")
    if len(premium_by_day) != 62:
        raise ValueError("A23_S6_ENTRY_PREMIUM_DAILY_COVERAGE_INCOMPLETE")
    max_entry_premium = max(premium_by_day.values())
    premium_breach_days = sorted(
        day for day, value in premium_by_day.items()
        if value > ENTRY_PREMIUM_LIMIT_KRW
    )

    digest = _sha(output_file)
    output_rel = output_file.relative_to(repo).as_posix()
    manifest = {
        "schema_version": "q25-a2-1-s6-syn-evt-manifest-v1",
        "source_type": EXPECTED_PROVENANCE,
        "provenance": EXPECTED_PROVENANCE,
        "synthetic": True,
        "validation_only": True,
        "runtime_eligible": False,
        "production_runtime_eligible": False,
        "orders_allowed": False,
        "identity_source_status": EXPECTED_IDENTITY_STATUS,
        "contract_identity_authority": "SYNTHETIC_ONLY",
        "expiry_is_authoritative": False,
        "strategy_id": "strategy6_daily_tail_insurance",
        "scenario_id": SCENARIO,
        "scenario_ids": [SCENARIO],
        "scenario_count": 1,
        "scenario_regimes": {SCENARIO: "NORMAL"},
        "dataset": output.name,
        "dataset_path": output_rel,
        "dataset_sha256": digest,
        "output_path": output_rel,
        "output_sha256": digest,
        "output_bytes": output_file.stat().st_size,
        "rows": rows,
        "timestamp_count": len(ordered_spots),
        "trading_days": len(trading_days),
        "contract_identity_count": len(trading_days) * 10,
        "quote_rows_per_timestamp": 10,
        "groups": [f"S6_{day:%Y%m%d}" for day in trading_days],
        "strategy6_group_expiry_by_id": {
            f"S6_{day:%Y%m%d}": expiry_by_day[day].strftime("%Y%m%d") for day in trading_days
        },
        "strategy6_group_center_by_day": daily_centers,
        "strategy6_daily_expiry_by_day": daily_expiry_map,
        "strategy_policy_inputs": {
            "first_rank": 5,
            "fallback_rank": 6,
            "entry_start_time_kst": "09:00:00",
            "entry_cutoff_time_kst": "11:00:00",
            "terminal_close_time_kst": "15:10:00",
            "max_order_qty": 1,
            "synthetic_active_base_vol_ratio": 1.5,
            "strategy_signal_injection": False,
        },
        "trading_calendar": {
            "authoritative": False,
            "calendar_id": "A23_S6_COMMON_MARKET_SYNTHETIC_WEEKLY_CALENDAR_V1",
            "source_type": "SYNTHETIC",
            "timezone": "Asia/Seoul",
            "trading_days": [day.isoformat() for day in calendar_days],
            "weekly_expiry_dates": sorted({value.strftime("%Y-%m-%d") for value in expiry_by_day.values()}),
        },
        "pricing_assumptions": {
            "model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365",
            "iv": IV,
            "risk_free_rate": 0,
            "dividend_yield": 0,
            "day_count": "ACT_365",
            "expiry_time_kst": "15:10:00",
            "contract_multiplier": int(MULTIPLIER),
            "quote_floor": float(QUOTE_FLOOR),
            "spread": float(SPREAD),
            "source": "ASSUMED_SYNTHETIC_NOT_MARKET_CALIBRATED",
        },
        "base_underlying_path_preserved": True,
        "source_base_manifest_path": base_manifest_path.relative_to(repo).as_posix(),
        "source_base_manifest_sha256": base_manifest_sha,
        "source_base_dataset_sha256": hashlib.sha256(
            ("\n".join(
                f"{item['path']}|{item['sha256']}|{int(item['bytes'])}|{int(item['rows'])}"
                for item in sorted(output_files, key=lambda value: str(value['path']))
            ) + "\n").encode("utf-8")
        ).hexdigest(),
        "source_base_rows": int(base_manifest["rows"]),
        "source_base_trading_days": int(base_manifest["trading_days"]),
        "source_base_output_files": output_files,
        "source_base_scenario_id": base_manifest["scenario_id"],
        "generator": {
            "version": VERSION,
            "seed": int(base_manifest.get("seed", 20261026)),
            "base_dataset": base.name,
            "base_underlying_path_preserved": True,
            "timestamp_count": len(ordered_spots),
            "expiry_group_count": len(set(expiry_by_day.values())),
            "center_by_expiry": {expiry.strftime("%Y%m%d"): format(center, "f") for expiry, center in center_by_expiry.items()},
        },
        "max_rank5_entry_premium_krw": str(max_entry_premium),
        "risk_budget_policy_limit_krw": str(ENTRY_PREMIUM_LIMIT_KRW),
        "risk_budget_breach_days": premium_breach_days,
        "risk_budget_breach_count": len(premium_breach_days),
        "rank5_entry_premium_by_day_krw": {key: str(value) for key, value in premium_by_day.items()},
        "execution_enabled": False,
        "order_submission_enabled": False,
        "live_api_enabled": False,
        "real_vts_api_enabled": False,
    }
    manifest_file.parent.mkdir(parents=True, exist_ok=True)
    manifest_content = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    manifest_file.write_text(manifest_content, encoding="utf-8", newline="\n")
    manifest_sha = _sha(manifest_file)
    manifest_file.with_suffix(manifest_file.suffix + ".sha256").write_text(
        f"{manifest_sha}  {manifest_file.name}\n", encoding="utf-8", newline="\n"
    )
    sidecar_adapter = SyntheticReplayAdapter(output, manifest_path=manifest_file)
    replay_count = sum(1 for _ in HighSpeedReplayRunner(output, synthetic_adapter=sidecar_adapter).events())
    if replay_count != rows:
        raise ValueError("A23_S6_SIDECAR_REPLAY_COUNT_MISMATCH")
    return {
        "status": "SYNTHETIC_VALIDATION_ONLY_SIDECAR_GENERATED",
        "dataset": str(output),
        "manifest": str(manifest_file),
        "manifest_sha256": manifest_sha,
        "output_sha256": digest,
        "rows": rows,
        "timestamps": len(ordered_spots),
        "trading_days": len(trading_days),
        "contract_identities": len(trading_days) * 10,
        "expiry_groups": len(set(expiry_by_day.values())),
        "max_rank5_entry_premium_krw": str(max_entry_premium),
        "base_manifest_sha256": base_manifest_sha,
        "base_underlying_path_preserved": True,
    }