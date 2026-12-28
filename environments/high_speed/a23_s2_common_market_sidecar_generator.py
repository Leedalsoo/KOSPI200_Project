"""Validation-only S2 quote and IV sidecar on the A23 common synthetic market."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
import hashlib, json, math, statistics
from pathlib import Path
from typing import Any
from environments.high_speed.replay_runner import HighSpeedReplayRunner
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter

VERSION = "a23-s2-common-market-sidecar-v1"
SCENARIO_ID = "A23_S2_COMMON_MARKET_SEED20261026"
S2_PREFIX = "SYNTHETIC_CONTRACT:S2:A23_COMMON:"
GENERIC_PREFIX = "SYNTHETIC_CONTRACT:"
MULTIPLIER = Decimal("250000")
STEP = Decimal("2.5")
QUOTE_SOURCE = "SYNTHETIC:DERIVED_SCENARIO"
IV_SOURCE = "SYNTHETIC:A23_S2_COMMON_MARKET_IV_SURFACE"
KIS_OPTION_PRODUCT_SPEC_URL = "https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp"
PROFILE_DEFAULT = Path("config/validation_only/track2/synthetic_scenario_profile.v1.json")
ANCHOR_DEFAULT = Path("data/derived_scenario/q25_a8_p2_recovered_track2_four_leg_quotes_v3_market_calibrated_r3_20261115")

class S2CommonMarketSidecarError(ValueError): pass

@dataclass(frozen=True)
class S2CommonMarketSidecarResult:
    output_dir: str
    manifest_path: str
    manifest_sha256: str
    quote_rows: int
    iv_rows: int
    contract_identities: int
    timestamps: int

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")

def _nearest_strike(spot: Decimal) -> Decimal:
    lower = (spot / STEP).to_integral_value(rounding=ROUND_FLOOR) * STEP
    upper = lower + STEP
    return lower if abs(spot - lower) <= abs(upper - spot) else upper

def _clamp(value: float, low: float, high: float) -> float:
    return min(high, max(low, value))

def _cdf(value: float) -> float:
    return 0.5 * (1.0 + math.erf(value / math.sqrt(2.0)))

def _bs_price(spot: float, strike: float, years: float, iv: float, kind: str) -> tuple[float, float, float]:
    intrinsic = max(spot - strike, 0.0) if kind == "CALL" else max(strike - spot, 0.0)
    if years <= 0:
        delta = (1.0 if spot > strike else 0.0) if kind == "CALL" else (-1.0 if spot < strike else 0.0)
        return intrinsic, delta, 0.0
    if spot <= 0 or strike <= 0 or iv <= 0: raise S2CommonMarketSidecarError("S2_BS_INPUT_INVALID")
    root = math.sqrt(years)
    d1 = (math.log(spot / strike) + 0.5 * iv * iv * years) / (iv * root)
    d2 = d1 - iv * root
    if kind == "CALL": price, delta = spot * _cdf(d1) - strike * _cdf(d2), _cdf(d1)
    elif kind == "PUT": price, delta = strike * _cdf(-d2) - spot * _cdf(-d1), _cdf(d1) - 1.0
    else: raise S2CommonMarketSidecarError("S2_OPTION_TYPE_INVALID")
    gamma = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (spot * iv * root)
    return max(intrinsic, price), delta, gamma

def _round_tick(value: float, up: bool) -> Decimal:
    raw = Decimal(str(value)) / Decimal("0.05")
    return raw.to_integral_value(rounding=ROUND_CEILING if up else ROUND_FLOOR) * Decimal("0.05")

def _expiry_time(expiry: str, tzinfo) -> datetime:
    day = date(int(expiry[:4]), int(expiry[4:6]), int(expiry[6:8]))
    return datetime.combine(day, time(15, 20), tzinfo=tzinfo)

def _monthly_expiries(manifest: dict[str, Any], first: date, last: date) -> tuple[str, ...]:
    values = manifest.get("monthly_expiries")
    if not isinstance(values, dict) or not values: raise S2CommonMarketSidecarError("S2_COMMON_MONTHLY_EXPIRY_MAP_REQUIRED")
    calendar_values = {str(item).replace("-", "") for item in manifest.get("trading_calendar", {}).get("trading_days", ())}
    all_values = sorted({str(v) for v in values.values() if len(str(v)) == 8 and str(v).isdigit()})
    result = tuple(v for v in all_values if first <= date(int(v[:4]), int(v[4:6]), int(v[6:8])) and v in calendar_values)
    if not result: raise S2CommonMarketSidecarError("S2_COMMON_MONTHLY_EXPIRY_NOT_FOUND")
    return result

def _nearest_expiry(expiries: tuple[str, ...], observed: date) -> str:
    candidates = [v for v in expiries if v >= observed.strftime("%Y%m%d")]
    if not candidates: raise S2CommonMarketSidecarError(f"S2_MONTHLY_EXPIRY_AFTER_HORIZON_MISSING:{observed}")
    return candidates[0]

def _anchor_iv_by_date(anchor_dir: Path) -> tuple[dict[str, float], str | None, dict[str, Any]]:
    manifest_path = anchor_dir / "manifest.json"
    if not manifest_path.is_file(): return {}, None, {"status": "NO_ANCHOR_MANIFEST"}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    item = manifest.get("quote_file") or {}
    name = str(item.get("path") or "")
    path = (anchor_dir / name).resolve()
    if not name or path.parent != anchor_dir.resolve() or not path.is_file(): return {}, _sha(manifest_path), {"status": "ANCHOR_QUOTE_FILE_UNAVAILABLE"}
    if _sha(path) != str(item.get("sha256") or "").lower(): raise S2CommonMarketSidecarError("S2_ANCHOR_QUOTE_FILE_HASH_MISMATCH")
    values: dict[str, list[float]] = defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        row = json.loads(line); stamp = datetime.fromisoformat(str(row["timestamp"]))
        iv = (row.get("market_calibration") or {}).get("implied_volatility")
        if iv is not None and math.isfinite(float(iv)) and float(iv) > 0: values[stamp.date().isoformat()].append(float(iv))
    medians = {day: statistics.median(items) for day, items in values.items() if items}
    audit = {"status": "SAME_DATE_ONLY_ANCHORS", "quote_file_sha256": _sha(path),
             "anchor_days": {day: {"count": len(items), "median_iv": statistics.median(items)} for day, items in values.items()},
             "future_observations_allowed": False}
    return medians, _sha(manifest_path), audit

def _iv_value(base_iv: float, momentum: float, spot: float, strike: float, kind: str) -> float:
    # Assumed synthetic skew follows recent price momentum; it never writes strategy signals.
    skew = _clamp(momentum * 0.20, -0.025, 0.025)
    smile = min(0.08, abs(strike - spot) / max(spot, 1.0) * 1.5)
    return _clamp(base_iv + smile + (skew if kind == "CALL" else -skew), 0.05, 1.25)

def generate_s2_common_market_sidecar(*, base_dataset: str | Path, output_dataset: str | Path,
        repo_root: str | Path | None = None, profile_path: str | Path = PROFILE_DEFAULT,
        anchor_dataset: str | Path = ANCHOR_DEFAULT) -> S2CommonMarketSidecarResult:
    repo = Path(repo_root or Path.cwd()).resolve(); base = Path(base_dataset).resolve(); out = Path(output_dataset).resolve()
    if out.exists() or out == base or out in base.parents or base in out.parents: raise S2CommonMarketSidecarError("S2_OUTPUT_MUST_BE_NEW_VERSIONED_DIRECTORY")
    base_adapter = SyntheticReplayAdapter(base); base_manifest = base_adapter.manifest
    if (base_manifest.get("schema_version") != "a23-portfolio-common-market-v1" or base_manifest.get("validation_only") is not True
        or base_manifest.get("synthetic") is not True or base_manifest.get("production_runtime_eligible") is not False
        or base_manifest.get("source_runtime_use_prohibited") is not True): raise S2CommonMarketSidecarError("S2_COMMON_BASE_IDENTITY_INVALID")
    profile_file = Path(profile_path).resolve(); profile = json.loads(profile_file.read_text(encoding="utf-8-sig"))
    if (profile.get("profile_type") != "SYNTHETIC_SCENARIO_ONLY" or profile.get("strategy_id") != "track2_asymmetric_trap"
        or profile.get("execution_enabled") is not False or profile.get("order_submission_enabled") is not False): raise S2CommonMarketSidecarError("S2_SYNTHETIC_PROFILE_NOT_FAIL_CLOSED")
    u21 = profile["U21_quote_policy"]; max_spread = Decimal(str(u21["max_spread"])); max_age = Decimal(str(u21["max_age_seconds"]))
    if max_spread != Decimal("0.20") or max_age != Decimal("5") or Decimal(str(u21["tick_size"])) != Decimal("0.05"):
        raise S2CommonMarketSidecarError("S2_U21_SYNTHETIC_POLICY_BASELINE_MISMATCH")
    base_manifest_sha = _sha(base / "manifest.json")
    base_ticks: dict[str, list[Any]] = defaultdict(list); spots: dict[datetime, Decimal] = {}
    for tick in HighSpeedReplayRunner(base, synthetic_adapter=base_adapter).events():
        stamp = datetime.fromisoformat(tick.timestamp); spot = Decimal(str(tick.underlying_price))
        if stamp.tzinfo is None or spot <= 0: raise S2CommonMarketSidecarError("S2_COMMON_BASE_TICK_INVALID")
        if stamp in spots and spots[stamp] != spot: raise S2CommonMarketSidecarError("S2_COMMON_BASE_SPOT_CONFLICT")
        spots[stamp] = spot; base_ticks[stamp.isoformat()].append(tick)
    ordered_spots = sorted(spots.items())
    if not ordered_spots: raise S2CommonMarketSidecarError("S2_COMMON_BASE_TICKS_REQUIRED")
    first_day, last_day = ordered_spots[0][0].date(), ordered_spots[-1][0].date()
    expiries = _monthly_expiries(base_manifest, first_day, last_day)
    calendar_days = tuple(date.fromisoformat(v) for v in base_manifest["trading_calendar"]["trading_days"])
    day_index = {day: i for i, day in enumerate(calendar_days)}
    anchor_iv, anchor_manifest_sha, anchor_audit = _anchor_iv_by_date(Path(anchor_dataset).resolve())
    returns: list[tuple[datetime, float, float]] = []; history: list[tuple[datetime, float]] = []
    iv_rows: dict[tuple[str, str, str, str], dict[str, Any]] = {}; quote_by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
    orderbook_rows: dict[tuple[str, str], dict[str, Any]] = {}
    iv_context_by_timestamp: dict[str, dict[str, float]] = {}
    contract_grid: set[tuple[str, str, str]] = set(); previous_spot = None
    for stamp, spot_d in ordered_spots:
        spot = float(spot_d)
        if previous_spot is not None:
            interval = max((stamp - history[-1][0]).total_seconds(), 1.0); returns.append((stamp, math.log(spot / previous_spot), interval))
        history.append((stamp, spot)); previous_spot = spot; window = returns[-20:]
        if window:
            mean = sum(x[1] for x in window) / len(window); var = sum((x[1] - mean) ** 2 for x in window) / len(window)
            avg_seconds = sum(x[2] for x in window) / len(window)
            realized = math.sqrt(max(var, 0.0)) * math.sqrt(252 * 6.5 * 3600 / max(avg_seconds, 1.0))
            momentum = spot / history[max(0, len(history) - 21)][1] - 1.0 if len(history) > 1 else 0.0
        else: realized, momentum = 0.0, 0.0
        day_key = stamp.date().isoformat()
        if day_key in anchor_iv: base_iv, iv_basis = anchor_iv[day_key], "SAME_DATE_ACCEPTED_S2_ANCHOR_MEDIAN"
        else: base_iv, iv_basis = _clamp(0.19 + min(0.06, realized * 0.75), 0.15, 0.30), "ASSUMED_SYNTHETIC_BASE_0_19_PLUS_ROLLING_REALIZED_VOL"
        iv_context_by_timestamp[stamp.isoformat()] = {"spot": spot, "base_iv": base_iv, "momentum": momentum, "realized": realized}
        expiry = _nearest_expiry(expiries, stamp.date()); atm = _nearest_strike(spot_d)
        structures = {
            "WIDE": {"inner_put": atm-Decimal("5"), "inner_call": atm+Decimal("5"), "outer_put": atm-Decimal("10"), "outer_call": atm+Decimal("10")},
            "NARROW": {"inner_put": atm-Decimal("2.5"), "inner_call": atm+Decimal("2.5"), "outer_put": atm-Decimal("7.5"), "outer_call": atm+Decimal("7.5")},
        }
        for structure, legs in structures.items():
            for role, strike_d in legs.items():
                kind = "PUT" if role.endswith("put") else "CALL"; strike = float(strike_d)
                iv = _iv_value(base_iv, momentum, spot, strike, kind); expiry_at = _expiry_time(expiry, stamp.tzinfo)
                years = max(0.0, (expiry_at-stamp).total_seconds()) / (365.0*24*3600)
                mid, delta, gamma = _bs_price(spot, strike, years, iv, kind)
                mid_d = max(Decimal("0.05"), _round_tick(mid, True)); bid = max(Decimal("0.05"), _round_tick(float(mid_d-Decimal("0.05")), False)); ask = _round_tick(float(mid_d+Decimal("0.05")), True)
                if ask-bid > max_spread: raise S2CommonMarketSidecarError("S2_GENERATED_QUOTE_SPREAD_EXCEEDS_U21")
                identity_key = (expiry, kind, format(strike_d,"f")); instrument_id = S2_PREFIX + hashlib.sha256((base_manifest["dataset"]+"|"+"|".join(identity_key)).encode()).hexdigest()[:32]
                contract_grid.add(identity_key)
                quote_by_day[stamp.strftime("%Y%m%d")].append({"timestamp":stamp.isoformat(),"underlying_price":format(spot_d,"f"),"expiry":expiry,"option_type":kind,
                    "strike":format(strike_d,"f"),"structure":structure,"leg_role":role,"instrument_id":instrument_id,
                    "contract_identity_authority":"SYNTHETIC_ONLY_NOT_KIS_MASTER","contract_product_family":"STANDARD","contract_cycle":"MONTHLY",
                    "contract_multiplier":str(MULTIPLIER),"contract_multiplier_provenance":"KIS_OFFICIAL_PRODUCT_SPEC","contract_multiplier_source":KIS_OPTION_PRODUCT_SPEC_URL,
                    "bid":format(bid,"f"),"ask":format(ask,"f"),"last":format(mid_d,"f"),"implied_volatility":round(iv,8),"delta":round(delta,10),"gamma":round(gamma,12),
                    "quote_age_seconds":0,"source":QUOTE_SOURCE,"provenance":"SYNTHETIC","model":"BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365",
                    "iv_basis":iv_basis,"base_iv":round(base_iv,8),"rolling_realized_volatility":round(realized,8),"momentum_20_observations":round(momentum,8),"assumption_scope":"VALIDATION_ONLY_NOT_OBSERVED_MARKET_QUOTE"})
        contracts=set()
        for tick in base_ticks[stamp.isoformat()]:
            strike_text=format(Decimal(str(tick.strike_price)),"f"); contracts.add((str(tick.expiry),"CALL",strike_text)); contracts.add((str(tick.expiry),"PUT",strike_text))
        for exp, kind, strike_text in contracts:
            iv=_iv_value(base_iv,momentum,spot,float(strike_text),kind); iv_rows[(stamp.isoformat(),exp,kind,strike_text)]={"timestamp":stamp.isoformat(),"expiry":exp,"option_type":kind,"strike":strike_text,
                "implied_volatility":round(iv,8),"source":IV_SOURCE,"provenance":"SYNTHETIC","base_iv":round(base_iv,8),"iv_basis":iv_basis,"rolling_realized_volatility":round(realized,8),"momentum_20_observations":round(momentum,8),"future_anchor_observations_used":False}
        # Order-book imbalance is a separate deterministic synthetic flow process. It is
        # not keyed to the strategy's seq_id trigger or any entry condition.
        for tick in base_ticks[stamp.isoformat()]:
            instrument_id = str(tick.instrument_id)
            phase = int(hashlib.sha256(instrument_id.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF * (2.0 * math.pi)
            flow = 0.80 * math.sin(len(history) * 0.31 + phase) + 0.12 * math.tanh(momentum * 20.0)
            imbalance = _clamp(flow, -0.90, 0.90)
            bid_quantity = max(10, round(100 * (1.0 + imbalance)))
            ask_quantity = max(10, round(100 * (1.0 - imbalance)))
            orderbook_key = (stamp.isoformat(), instrument_id)
            if orderbook_key in orderbook_rows:
                raise S2CommonMarketSidecarError("S2_ORDERBOOK_SURFACE_DUPLICATE_BASE_ID")
            orderbook_rows[orderbook_key] = {
                "timestamp": stamp.isoformat(), "instrument_id": instrument_id,
                "bid_quantity": bid_quantity, "ask_quantity": ask_quantity,
                "imbalance_parameter": round(imbalance, 8), "source": "SYNTHETIC:A23_S2_COMMON_MARKET_ORDERBOOK_SURFACE",
                "provenance": "SYNTHETIC", "model": "DETERMINISTIC_ARC_SINUSOIDAL_ORDERFLOW_V1",
                "strategy_signal_injection": False,
            }
    min_spot=min(v for _,v in ordered_spots); max_spot=max(v for _,v in ordered_spots)
    low=((min_spot-Decimal("15"))/STEP).to_integral_value(rounding=ROUND_FLOOR)*STEP
    high=((max_spot+Decimal("15"))/STEP).to_integral_value(rounding=ROUND_CEILING)*STEP
    for exp in expiries:
        strike=low
        while strike<=high:
            for kind in ("PUT","CALL"): contract_grid.add((exp,kind,format(strike,"f")))
            strike+=STEP
    if not quote_by_day or not iv_rows or not contract_grid: raise S2CommonMarketSidecarError("S2_COMMON_MARKET_SIDECAR_EMPTY")

    # Explicit validation-only terminal quote snapshots are separate from the
    # strategy event stream. They are primed only by the validation harness.
    terminal_snapshots = []
    expiry_dates = {date(int(value[:4]), int(value[4:6]), int(value[6:8])) for value in expiries}
    for expiry_date in sorted(expiry_dates):
        if not (first_day <= expiry_date <= last_day):
            continue
        candidates = [stamp for stamp, _ in ordered_spots if stamp.date() == expiry_date and stamp.time() <= time(15, 10)]
        if candidates:
            terminal_snapshots.append((max(candidates), "SYNTHETIC_EXPIRY_TERMINAL_CLOSE", expiry_date.strftime("%Y%m%d")))
    horizon_candidates = [stamp for stamp, _ in ordered_spots if stamp.date() == last_day and stamp.time() <= time(15, 10)]
    if horizon_candidates:
        horizon_stamp = max(horizon_candidates)
        if all(item[0] != horizon_stamp for item in terminal_snapshots):
            terminal_snapshots.append((horizon_stamp, "SYNTHETIC_HORIZON_TERMINAL_CLOSE", None))
    terminal_rows = []
    for terminal_stamp, reason, expiry_scope in terminal_snapshots:
        context = iv_context_by_timestamp[terminal_stamp.isoformat()]
        spot = context["spot"]
        for expiry_value, kind, strike_text in sorted(contract_grid):
            if expiry_scope is not None and expiry_value != expiry_scope:
                continue
            expiry_date = date(int(expiry_value[:4]), int(expiry_value[4:6]), int(expiry_value[6:8]))
            if expiry_date < terminal_stamp.date():
                continue
            strike = float(strike_text)
            iv = _iv_value(context["base_iv"], context["momentum"], spot, strike, kind)
            years = max(0.0, (_expiry_time(expiry_value, terminal_stamp.tzinfo) - terminal_stamp).total_seconds()) / (365.0 * 24 * 3600)
            mid, delta, gamma = _bs_price(spot, strike, years, iv, kind)
            mid_d = max(Decimal("0.05"), _round_tick(mid, True))
            bid = max(Decimal("0.05"), _round_tick(float(mid_d - Decimal("0.05")), False))
            ask = _round_tick(float(mid_d + Decimal("0.05")), True)
            identity = S2_PREFIX + hashlib.sha256((base_manifest["dataset"] + "|" + expiry_value + "|" + kind + "|" + strike_text).encode()).hexdigest()[:32]
            terminal_rows.append({"timestamp": terminal_stamp.isoformat(), "terminal_reason": reason, "expiry_scope": expiry_scope,
                "instrument_id": identity, "expiry": expiry_value, "option_type": kind, "strike": strike_text,
                "underlying_price": round(spot, 8), "contract_multiplier": str(MULTIPLIER),
                "bid": format(bid, "f"), "ask": format(ask, "f"), "last": format(mid_d, "f"),
                "implied_volatility": round(iv, 8), "delta": round(delta, 10), "gamma": round(gamma, 12),
                "bid_quantity": 100, "ask_quantity": 100, "source": QUOTE_SOURCE, "provenance": "SYNTHETIC",
                "model": "BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365", "validation_only_terminal_quote": True,
                "operational_policy_approved": False})
    out.mkdir(parents=True); output_files=[]; quote_total=0; seq=0
    for day, rows in sorted(quote_by_day.items()):
        path=out/f"{day}.jsonl"
        with path.open("w",encoding="utf-8",newline="\n") as handle:
            for row in rows:
                seq+=1; stamp=datetime.fromisoformat(row["timestamp"]); expiry_day=date(int(row["expiry"][:4]),int(row["expiry"][4:6]),int(row["expiry"][6:8]))
                if stamp.date() not in day_index or expiry_day not in day_index: raise S2CommonMarketSidecarError("S2_EXPIRY_OUTSIDE_COMMON_SYNTHETIC_CALENDAR")
                dte=day_index[expiry_day]-day_index[stamp.date()]
                if dte<0: raise S2CommonMarketSidecarError("S2_EXPIRY_BEFORE_OBSERVATION")
                s=float(row["underlying_price"]); k=float(row["strike"]); intrinsic=max(0.0,s-k) if row["option_type"]=="CALL" else max(0.0,k-s)
                tick={"timestamp":row["timestamp"],"underlying_price":s,"underlying_symbol":"KOSPI200","underlying_observed_hour":stamp.strftime("%Y%m%d%H"),"underlying_source":QUOTE_SOURCE,
                    "strike_price":k,"option_type":row["option_type"],"contract_multiplier":float(MULTIPLIER),"bid_price":float(row["bid"]),"ask_price":float(row["ask"]),"last_price":float(row["last"]),
                    "volume":None,"bid_quantity":100,"ask_quantity":100,"seq_id":seq,"expiry":row["expiry"],"symbol":row["instrument_id"],"option_observed_hour":stamp.strftime("%H:%M:%S"),
                    "option_source":QUOTE_SOURCE,"instrument_id":row["instrument_id"],"synthetic_contract_id":row["instrument_id"],"source_instrument_code":row["instrument_id"],
                    "instrument_identity_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED","contract_class":"monthly","contract_month":row["expiry"][:6],"theoretical_mid_price":float(row["last"]),
                    "intrinsic_value":intrinsic,"time_value":max(0.0,float(row["last"])-intrinsic),"time_to_expiry_seconds":max(0,int((_expiry_time(row["expiry"],stamp.tzinfo)-stamp).total_seconds())),
                    "implied_volatility":row["implied_volatility"],"delta":row["delta"],"gamma":row["gamma"],"validation_only":True,"scenario_id":SCENARIO_ID,
                    "scenario_group_id":row["timestamp"]+"|"+row["expiry"],"scenario_regime":"NORMAL","dte_trading_days":dte}
                meta={"validation_only":True,"scenario_id":SCENARIO_ID,"regime":"NORMAL","contract_identity_authority":"SYNTHETIC_ONLY","identity_source_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED",
                    "synthetic_identity_namespace":GENERIC_PREFIX,"instrument_family":"STANDARD","product_series":"MONTHLY","expiry_is_authoritative":False,"dte_trading_days":dte,"quote_only":True,
                    "structure":row["structure"],"leg_role":row["leg_role"],"iv_basis":row["iv_basis"],"assumption_scope":row["assumption_scope"]}
                rec={"schema":"reference-canonical-market-tick-v1","provenance":"DERIVED_SCENARIO","synthetic":True,"dataset":base_manifest["dataset"],"source":QUOTE_SOURCE,
                    "provider":"A23_S2_COMMON_MARKET_SIDECAR","generator_version":VERSION,"scenario_id":SCENARIO_ID,"event_id":hashlib.sha256(f"{SCENARIO_ID}|{row['timestamp']}|{row['instrument_id']}|{seq}".encode()).hexdigest(),
                    "seed":int(base_manifest.get("seed",20261026)),"tick":tick,"scenario_metadata":meta}
                handle.write(json.dumps(rec,separators=(",",":"),ensure_ascii=False)+"\n")
        output_files.append({"path":path.name,"sha256":_sha(path),"bytes":path.stat().st_size,"rows":len(rows)}); quote_total+=len(rows)
    contract_rows=[]
    for exp,kind,strike in sorted(contract_grid):
        iid=S2_PREFIX+hashlib.sha256((base_manifest["dataset"]+"|"+exp+"|"+kind+"|"+strike).encode()).hexdigest()[:32]
        contract_rows.append({"instrument_id":iid,"expiry":exp,"option_type":kind,"strike":strike,"contract_multiplier":str(MULTIPLIER),"instrument_family":"STANDARD","product_series":"MONTHLY","stnd_iscd":None,"contract_identity_authority":"SYNTHETIC_ONLY_NOT_KIS_MASTER"})
    contract_path=out/"contract_master.json"; _write_json(contract_path,contract_rows)
    iv_path=out/"iv_surface.jsonl"
    with iv_path.open("w",encoding="utf-8",newline="\n") as handle:
        for row in sorted(iv_rows.values(),key=lambda x:(x["timestamp"],x["expiry"],x["strike"],x["option_type"])): handle.write(json.dumps(row,separators=(",",":"),ensure_ascii=False)+"\n")
    orderbook_path=out/"orderbook_surface.jsonl"
    with orderbook_path.open("w",encoding="utf-8",newline="\n") as handle:
        for row in sorted(orderbook_rows.values(),key=lambda x:(x["timestamp"],x["instrument_id"])): handle.write(json.dumps(row,separators=(",",":"),ensure_ascii=False)+"\n")
    profile_sha=_sha(profile_file); contract_meta={"path":contract_path.name,"sha256":_sha(contract_path),"bytes":contract_path.stat().st_size,"rows":len(contract_rows)}
    iv_meta={"path":iv_path.name,"sha256":_sha(iv_path),"bytes":iv_path.stat().st_size,"rows":len(iv_rows)}
    orderbook_meta={"path":orderbook_path.name,"sha256":_sha(orderbook_path),"bytes":orderbook_path.stat().st_size,"rows":len(orderbook_rows)}
    terminal_path=out/"terminal_liquidation_quotes.jsonl"
    with terminal_path.open("w",encoding="utf-8",newline="\n") as handle:
        for row in terminal_rows: handle.write(json.dumps(row,separators=(",",":"),ensure_ascii=False)+"\n")
    terminal_meta={"path":terminal_path.name,"sha256":_sha(terminal_path),"bytes":terminal_path.stat().st_size,"rows":len(terminal_rows)}
    terminal_snapshot_manifest=[]
    for terminal_stamp, reason, expiry_scope in terminal_snapshots:
        terminal_snapshot_manifest.append({"timestamp":terminal_stamp.isoformat(),"reason":reason,"expiry_scope":expiry_scope,
            "rows":sum(1 for row in terminal_rows if row["timestamp"]==terminal_stamp.isoformat())})
    manifest={"schema":"reference-canonical-market-tick-v1","schema_version":"q25-a2-1-s6-syn-evt-manifest-v1","source_type":"DERIVED_SCENARIO","provenance":"DERIVED_SCENARIO","synthetic":True,"validation_only":True,
        "runtime_eligible":False,"production_runtime_eligible":False,"identity_source_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED","identity_policy":{"mode":"SYNTHETIC_ONLY","synthetic_contract_id_namespace":GENERIC_PREFIX,"production_standard_instrument_id_assigned":False,"runtime_use":"SYNTHETIC_VALIDATION_ONLY"},
        "validation_identity_namespace":GENERIC_PREFIX,"scenario_id":SCENARIO_ID,"scenario_ids":[SCENARIO_ID],"scenario_count":1,"scenario_regimes":{SCENARIO_ID:"NORMAL"},"seed":int(base_manifest.get("seed",20261026)),
        "dataset":out.name,"base_dataset":base.name,"base_registry_id":base_manifest["dataset"],"base_manifest_sha256":base_manifest_sha,"base_partitions":base_manifest.get("output_files",[]),
        "date_start":first_day.isoformat(),"date_end":last_day.isoformat(),"timestamps":len(spots),"rows":quote_total,"output_path":str((out/output_files[0]["path"]).relative_to(repo)).replace("\\","/"),
        "output_sha256":output_files[0]["sha256"],"output_bytes":output_files[0]["bytes"],"output_files":output_files,"monthly_expiries":list(expiries),"contract_master_file":contract_meta,"contract_identity_count":len(contract_rows),
        "iv_surface_file":iv_meta,"iv_surface_rows":len(iv_rows),"orderbook_surface_file":orderbook_meta,"orderbook_surface_rows":len(orderbook_rows),
        "orderbook_model":"DETERMINISTIC_ARC_SINUSOIDAL_ORDERFLOW_V1","orderbook_assumptions":{"flow_formula":"0.80*sin(timestamp_index*0.31 + stable_instrument_phase) + 0.12*tanh(20-observation momentum*20)","imbalance_clamp":[-0.90,0.90],"strategy_signal_injection":False},
        "terminal_liquidation_quotes_file":terminal_meta,"terminal_quote_snapshots":terminal_snapshot_manifest,
        "terminal_close_policy":"SYNTHETIC_VALIDATION_ONLY_EXPIRY_AND_HORIZON_CLOSE_V1",
        "terminal_close_assumptions":{"expiry_snapshot_time_kst":"15:10:00","horizon_snapshot_time_kst":"15:10:00","terminal_close_is_not_operational_strategy_policy":True},
        "quote_rows_per_timestamp":8,"structures":["WIDE","NARROW"],
        "contract_specification":{"product_family":"STANDARD","contract_cycle":"MONTHLY","multiplier":str(MULTIPLIER),"multiplier_provenance":"KIS_OFFICIAL_PRODUCT_SPEC","source_url":KIS_OPTION_PRODUCT_SPEC_URL},
        "profile_id":profile["profile_id"],"profile_sha256":profile_sha,"u21":{"max_age_seconds":str(max_age),"max_spread":str(max_spread),"tick_size":str(u21["tick_size"])},
        "pricing_model":"BLACK_SCHOLES_ZERO_RATE_ZERO_DIVIDEND_ACT365","iv_surface_model":"SAME_DATE_ACCEPTED_S2_ANCHOR_MEDIAN_OR_ASSUMED_SYNTHETIC_BASE_PLUS_ROLLING_REALIZED_VOL_AND_MOMENTUM_SKEW",
        "iv_anchor_manifest_sha256":anchor_manifest_sha,"iv_anchor_audit":anchor_audit,"iv_assumptions":{"fallback_base_iv":0.19,"realized_vol_window":20,"directional_skew_formula":"clamp(20-observation log-return momentum * 0.20, -0.025, +0.025)",
        "smile_formula":"min(0.08, abs(strike-spot)/spot * 1.5)","risk_free_rate":0.0,"dividend_yield":0.0,"day_count":"ACT_365","expiry_time_kst":"15:20:00","future_anchor_observations_allowed":False},
        "trading_calendar":base_manifest["trading_calendar"],"execution_enabled":False,"order_submission_enabled":False,"live_api_enabled":False,"real_vts_api_enabled":False,
        "limitations":["Validation-only synthetic quote sidecar; not observed market quotes or KIS contract identity.","Only exact same-date accepted S2 calibration anchors are used; other dates use explicit assumed synthetic IV.",
        "Order-book quantities are generated by a deterministic independent synthetic flow model; they are not observed depth or strategy signals.",
        "Expiry and horizon terminal quote snapshots are separate validation-only close fixtures; 15:10 KST is an assumed test time, not an approved operational close policy.",
        "Both WIDE and NARROW quote sets are supplied for Runtime preflight; no strategy signals are injected.","Quote ticks are quote-only events and do not enter strategy evaluation.","Operational U18 stop/trailing thresholds remain unapproved and unchanged."]}
    manifest_path=out/"manifest.json"; _write_json(manifest_path,manifest); SyntheticReplayAdapter(out)
    return S2CommonMarketSidecarResult(str(out),str(manifest_path),_sha(manifest_path),quote_total,len(iv_rows),len(contract_rows),len(spots))

__all__=["S2CommonMarketSidecarError","S2CommonMarketSidecarResult","generate_s2_common_market_sidecar"]