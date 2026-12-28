"""A23 S7 weekly synthetic quote sidecar generator."""

import hashlib, json, math, shutil
from datetime import date, datetime, time
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from environments.high_speed.replay_runner import HighSpeedReplayRunner
from environments.high_speed.synthetic_replay_adapter import (
    SyntheticReplayAdapter,
    EXPECTED_SCHEMA,
    EXPECTED_PROVENANCE,
    EXPECTED_IDENTITY_STATUS,
    SYNTHETIC_ID_PREFIX,
)

VERSION = "a23-s7-weekly-sidecar-v1"
SCENARIO = "A23_S7_WEEKLY_COMMON_MARKET_SEED20261026"
MULT = Decimal("250000")
IV = 0.07
STEP = Decimal("2.5")
OFFSET = Decimal("12.5")
RISK = Path("config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json")


def _sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _strike(x):
    return (x / STEP).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * STEP


def _cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _quote(s, k, sec, kind):
    intrinsic = max(0, s - k) if kind == "CALL" else max(0, k - s)
    if sec <= 0:
        return (
            intrinsic,
            (1 if s > k else 0) if kind == "CALL" else (-1 if s < k else 0),
            0,
        )
    t = sec / 31536000
    root = math.sqrt(t)
    d1 = (math.log(s / k) + 0.5 * IV * IV * t) / (IV * root)
    d2 = d1 - IV * root
    if kind == "CALL":
        p = s * _cdf(d1) - k * _cdf(d2)
        d = _cdf(d1)
    else:
        p = k * _cdf(-d2) - s * _cdf(-d1)
        d = _cdf(d1) - 1
    g = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (s * IV * root)
    return max(0, p), d, g


def _build_weekly_groups(days, ticks, *, start, end):
    groups = []
    for entry in (day for day in days if day.weekday() == 0 and start <= day <= end):
        monday_expiry = next(
            (day for day in days if day > entry and day.weekday() == 0), None
        )
        thursday_entry = next(
            (day for day in days if day > entry and day.weekday() == 3), None
        )
        if monday_expiry is not None and monday_expiry <= end:
            references = [
                spot
                for timestamp, spot in ticks
                if timestamp.date() == entry
                and timestamp.hour == 10
                and timestamp.minute == 0
            ]
            if not references:
                raise ValueError(f"A23_S7_10AM_REFERENCE_MISSING:{entry}")
            groups.append(
                {
                    "id": f"S7_MON_{monday_expiry:%Y%m%d}",
                    "entry": entry,
                    "expiry": monday_expiry,
                    "series": "MONDAY_WEEKLY",
                    "put": _strike(references[0] - OFFSET),
                    "call": _strike(references[0] + OFFSET),
                }
            )
        if thursday_entry is None:
            continue
        thursday_expiry = next(
            (day for day in days if day > thursday_entry and day.weekday() == 3), None
        )
        if (
            thursday_expiry is None
            or thursday_expiry > end
            or (thursday_expiry - thursday_entry).days > 8
        ):
            continue
        references = [
            spot
            for timestamp, spot in ticks
            if timestamp.date() == thursday_entry
            and timestamp.hour == 10
            and timestamp.minute == 0
        ]
        if not references:
            raise ValueError(f"A23_S7_10AM_REFERENCE_MISSING:{thursday_entry}")
        groups.append(
            {
                "id": f"S7_THU_{thursday_expiry:%Y%m%d}",
                "entry": thursday_entry,
                "expiry": thursday_expiry,
                "series": "THURSDAY_WEEKLY",
                "put": _strike(references[0] - OFFSET),
                "call": _strike(references[0] + OFFSET),
            }
        )
    return groups


def generate_s7_weekly_sidecar(*, base_dataset, output_dataset, repo_root=None):
    repo = Path(repo_root or Path.cwd()).resolve()
    base = Path(base_dataset).resolve()
    out = Path(output_dataset).resolve()
    if out.exists() or out == base or out in base.parents or base in out.parents:
        raise FileExistsError("A23_S7_OUTPUT_INVALID")
    adapter = SyntheticReplayAdapter(base)
    bm = adapter.manifest
    if (
        bm.get("validation_only") is not True
        or bm.get("synthetic") is not True
        or bm.get("production_runtime_eligible") is not False
    ):
        raise ValueError("A23_S7_BASE_NOT_SYNTHETIC_VALIDATION_ONLY")
    days = tuple(date.fromisoformat(x) for x in bm["trading_calendar"]["trading_days"])
    next_day = days[-1] + __import__("datetime").timedelta(days=1)
    while next_day.weekday() >= 5:
        next_day += __import__("datetime").timedelta(days=1)
    days = days + (
        next_day,
    )  # synthetic next-day calendar boundary; no market events are added
    ix = {d: i for i, d in enumerate(days)}
    timeline = {}
    for tick in HighSpeedReplayRunner(base, synthetic_adapter=adapter).events():
        ts = datetime.fromisoformat(tick.timestamp)
        spot = Decimal(str(tick.underlying_price))
        if ts.tzinfo is None or spot <= 0:
            raise ValueError("A23_S7_BASE_TICK_INVALID")
        if ts in timeline and timeline[ts] != spot:
            raise ValueError("A23_S7_SPOT_CONFLICT")
        timeline[ts] = spot
    ticks = tuple(sorted(timeline.items()))
    start, end = ticks[0][0].date(), ticks[-1][0].date()
    groups = _build_weekly_groups(days, ticks, start=start, end=end)
    if not groups:
        raise ValueError("A23_S7_GROUPS_EMPTY")
    out.mkdir(parents=True)
    file = out / f"{min(g['entry'] for g in groups):%Y%m%d}.jsonl"
    premiums = {}
    rows = seq = 0
    try:
        with file.open("w", encoding="utf-8", newline="\n") as h:
            for ts, spot_d in ticks:
                for g in groups:
                    if not g["entry"] <= ts.date() <= g["expiry"]:
                        continue
                    end_ts = datetime.combine(
                        g["expiry"], time(15, 10), tzinfo=ts.tzinfo
                    )
                    if ts > end_ts:
                        continue
                    exp = g["expiry"].strftime("%Y%m%d")
                    dte = ix[g["expiry"]] - ix[ts.date()]
                    for kind, kd in (("PUT", g["put"]), ("CALL", g["call"])):
                        seq += 1
                        s = float(spot_d)
                        k = float(kd)
                        sec = max(0, int((end_ts - ts).total_seconds()))
                        theo, delta, gamma = _quote(s, k, sec, kind)
                        mid = max(0.05, theo)
                        spread = max(0.02, mid * 0.02)
                        bid = max(0.01, round(mid - spread / 2, 2))
                        ask = max(bid + 0.01, round(mid + spread / 2, 2))
                        last = round(mid, 2)
                        cid = f"{SYNTHETIC_ID_PREFIX}A23_S7_WEEKLY:{exp}:{kind}:{kd.normalize()}"
                        stamp = ts.isoformat()
                        tick = {
                            "timestamp": stamp,
                            "underlying_price": s,
                            "underlying_symbol": "KOSPI200",
                            "underlying_observed_hour": ts.strftime("%Y%m%d%H"),
                            "underlying_source": "SYNTHETIC:DERIVED_SCENARIO",
                            "strike_price": k,
                            "option_type": kind,
                            "contract_multiplier": float(MULT),
                            "bid_price": bid,
                            "ask_price": ask,
                            "last_price": last,
                            "volume": 1,
                            "bid_quantity": 1,
                            "ask_quantity": 1,
                            "seq_id": seq,
                            "expiry": exp,
                            "symbol": cid,
                            "option_observed_hour": ts.strftime("%H:%M"),
                            "option_source": "SYNTHETIC:ASSUMED_BLACK_SCHOLES_WEEKLY",
                            "instrument_id": cid,
                            "synthetic_contract_id": cid,
                            "source_instrument_code": cid,
                            "instrument_identity_status": EXPECTED_IDENTITY_STATUS,
                            "contract_class": "weekly",
                            "contract_month": "",
                            "theoretical_mid_price": theo,
                            "intrinsic_value": max(0, s - k)
                            if kind == "CALL"
                            else max(0, k - s),
                            "time_value": max(
                                0,
                                theo
                                - (max(0, s - k) if kind == "CALL" else max(0, k - s)),
                            ),
                            "time_to_expiry_seconds": sec,
                            "implied_volatility": IV,
                            "delta": delta,
                            "gamma": gamma,
                        }
                        meta = {
                            "validation_only": True,
                            "scenario_id": SCENARIO,
                            "group_id": g["id"],
                            "leg_id": kind.lower(),
                            "group_entry_date": g["entry"].isoformat(),
                            "expiry_is_authoritative": False,
                            "runtime_eligible": False,
                            "source_type": EXPECTED_PROVENANCE,
                            "contract_identity_authority": "SYNTHETIC_ONLY",
                            "instrument_family": "STANDARD",
                            "product_series": g["series"],
                            "regime": "NORMAL",
                            "dte_trading_days": dte,
                            "pricing_model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365",
                            "implied_volatility_assumption": IV,
                            "risk_free_rate_assumption": 0,
                            "dividend_yield_assumption": 0,
                            "quote_floor_assumption": 0.05,
                        }
                        rec = {
                            "schema": EXPECTED_SCHEMA,
                            "provenance": EXPECTED_PROVENANCE,
                            "synthetic": True,
                            "source": "SYNTHETIC:DERIVED_SCENARIO",
                            "provider": "A23_S7_WEEKLY_SIDECAR",
                            "generator_version": VERSION,
                            "scenario_id": SCENARIO,
                            "event_id": hashlib.sha256(
                                f"{SCENARIO}|{stamp}|{cid}|{seq}".encode()
                            ).hexdigest(),
                            "seed": int(bm.get("seed", 20261026)),
                            "tick": tick,
                            "scenario_metadata": meta,
                        }
                        h.write(json.dumps(rec, separators=(",", ":")) + "\n")
                        rows += 1
                        if ts.date() == g["entry"] and ts.hour == 10 and ts.minute == 0:
                            premiums[g["id"]] = premiums.get(g["id"], 0) + int(
                                Decimal(str(ask)) * MULT
                            )
        if (
            not premiums
            or max(premiums.values()) > 1312500
            or max(premiums.values()) * 2 > 3300000
        ):
            raise ValueError("A23_S7_PREMIUM_BUDGET_EXCEEDED")
        digest = _sha(file)
        rel = file.relative_to(repo).as_posix()
        mp = out / "manifest.json"
        manifest = {
            "schema_version": "q25-a2-1-s6-syn-evt-manifest-v1",
            "source_type": EXPECTED_PROVENANCE,
            "provenance": EXPECTED_PROVENANCE,
            "synthetic": True,
            "validation_only": True,
            "runtime_eligible": False,
            "production_runtime_eligible": False,
            "identity_source_status": EXPECTED_IDENTITY_STATUS,
            "contract_identity_authority": "SYNTHETIC_ONLY",
            "expiry_is_authoritative": False,
            "strategy_id": "strategy7_weekly",
            "scenario_id": SCENARIO,
            "dataset_path": rel,
            "dataset_sha256": digest,
            "output_path": rel,
            "output_sha256": digest,
            "output_bytes": file.stat().st_size,
            "rows": rows,
            "groups": [g["id"] for g in groups],
            "strategy7_group_expiry_by_id": {
                g["id"]: g["expiry"].strftime("%Y%m%d") for g in groups
            },
            "strategy_policy_inputs": {
                "strategy7_group_entry_dates": {
                    g["id"]: g["entry"].isoformat() for g in groups
                },
                "strategy8_dte_by_trading_day": None,
                "strategy8_retry_window_trading_days": None,
                "strategy8_third_day_cutoff_kst": None,
            },
            "trading_calendar": {
                "authoritative": False,
                "calendar_id": "A23_S7_COMMON_MARKET_SYNTHETIC_CALENDAR_V1",
                "provenance": "Base synthetic calendar only; not authoritative.",
                "source_type": "SYNTHETIC",
                "timezone": "Asia/Seoul",
                "trading_days": [d.isoformat() for d in days],
            },
            "session_times_kst": [
                "08:45:00",
                "09:00:00",
                "09:10:00",
                "10:00:00",
                "13:00:00",
                "15:10:00",
            ],
            "concurrent_groups_per_timestamp": 2,
            "generator": {
                "version": VERSION,
                "seed": int(bm.get("seed", 20261026)),
                "base_dataset": base.name,
                "base_manifest_sha256": _sha(base / "manifest.json"),
                "base_underlying_path_preserved": True,
                "timestamp_count": len(ticks),
            },
            "pricing_assumptions": {
                "model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365",
                "iv": IV,
                "risk_free_rate": 0,
                "dividend_yield": 0,
                "contract_multiplier": int(MULT),
                "quote_floor": 0.05,
                "source": "ASSUMED_SYNTHETIC_NOT_MARKET_CALIBRATED",
            },
        }
        mp.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        profile = json.loads((repo / RISK).read_text(encoding="utf-8"))
        profile.update(
            {
                "dataset_manifest": mp.relative_to(repo).as_posix(),
                "dataset_path": rel,
                "dataset_sha256": digest,
                "manifest_sha256": _sha(mp),
                "scenario_id": SCENARIO,
                "group_ids": [g["id"] for g in groups],
                "group_gross_premium_krw": premiums,
            }
        )
        (out / "risk_profile.json").write_text(
            json.dumps(profile, indent=2) + "\n", encoding="utf-8"
        )
        replay = SyntheticReplayAdapter(out, manifest_path=mp)
        if (
            sum(
                1 for _ in HighSpeedReplayRunner(out, synthetic_adapter=replay).events()
            )
            != rows
        ):
            raise ValueError("A23_S7_REPLAY_COUNT_MISMATCH")
        return {
            "dataset": str(out),
            "rows": rows,
            "groups": len(groups),
            "identities": 2 * len(groups),
            "timestamps": len(ticks),
            "output_sha256": digest,
            "manifest_sha256": _sha(mp),
            "max_group_entry_premium_krw": max(premiums.values()),
            "status": "SYNTHETIC_VALIDATION_ONLY_SIDECAR_GENERATED",
        }
    except Exception:
        shutil.rmtree(out, ignore_errors=True)
        raise
