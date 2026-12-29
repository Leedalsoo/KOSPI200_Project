from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

S8_STRATEGY_ID = "track8_macro_regime_monthly_strangle"
S8_STRATEGY_POLICY_INPUTS = {
    "strategy8_min_entry_dte_trading_days": 10,
    "strategy8_order_timeout_seconds": 600,
    "strategy8_retry_timeout_reason": "TIMEOUT_10M",
    "strategy8_retry_terminal_status_required": "CANCELLED",
    "strategy8_max_retries_per_leg": 3,
    "strategy8_retry_window_trading_days": 3,
    "strategy8_retry_window_includes_submission_day": True,
    "strategy8_retry_cutoff_trading_day": 3,
    "strategy8_retry_cutoff_time_kst": "15:00:00",
    "strategy8_partial_fill_retry_allowed": False,
    "strategy8_general_cancel_retry_allowed": False,
    "strategy8_rejection_retry_allowed": False,
    "strategy8_unknown_terminal_state_retry_allowed": False,
}


def compute_manifest_dataset_sha256(
    dataset: str | Path, manifest: dict[str, Any], *, verify_files: bool = True
) -> str:
    root = Path(dataset).resolve()
    output_files = manifest.get("output_files")
    if not isinstance(output_files, list) or not output_files:
        raise ValueError("A23_S8_BASE_OUTPUT_FILES_REQUIRED")
    digest = sha256()
    for item in sorted(output_files, key=lambda value: str(value.get("path", ""))):
        relative = str(item.get("path", ""))
        path = (root / relative).resolve()
        if path.parent != root or not path.is_file():
            raise ValueError("A23_S8_BASE_OUTPUT_PATH_INVALID")
        expected_sha = str(item.get("sha256", "")).lower()
        expected_rows = int(item.get("rows", -1))
        expected_bytes = int(item.get("bytes", -1))
        if verify_files:
            raw = path.read_bytes()
            actual_sha = sha256(raw).hexdigest()
            if actual_sha != expected_sha or len(raw) != expected_bytes:
                raise ValueError("A23_S8_BASE_OUTPUT_HASH_OR_SIZE_MISMATCH")
            if len(raw.splitlines()) != expected_rows:
                raise ValueError("A23_S8_BASE_OUTPUT_ROW_COUNT_MISMATCH")
        else:
            actual_sha = expected_sha
        digest.update(
            f"{relative}|{actual_sha}|{expected_rows}|{expected_bytes}\n".encode("utf-8")
        )
    return digest.hexdigest()


def build_a23_s8_common_market_evidence(
    *,
    base_dataset: str | Path,
    output_dataset: str | Path,
    risk_profile_source: str | Path,
    repo_root: str | Path | None = None,
) -> dict[str, Any]:
    base = Path(base_dataset).resolve()
    output = Path(output_dataset).resolve()
    root = Path(repo_root or Path.cwd()).resolve()
    profile_source = Path(risk_profile_source).resolve()
    if output.exists():
        raise FileExistsError(f"A23_S8_OUTPUT_DATASET_ALREADY_EXISTS:{output}")
    if not output.is_relative_to(root):
        raise ValueError("A23_S8_OUTPUT_DATASET_MUST_BE_UNDER_REPO_ROOT")
    base_manifest_path = base / "manifest.json"
    if not base_manifest_path.is_file() or not profile_source.is_file():
        raise FileNotFoundError("A23_S8_BASE_MANIFEST_OR_RISK_PROFILE_MISSING")
    base_manifest = json.loads(base_manifest_path.read_text(encoding="utf-8"))
    if (
        base_manifest.get("validation_only") is not True
        or base_manifest.get("production_runtime_eligible") is not False
        or base_manifest.get("source_runtime_use_prohibited") is not True
        or base_manifest.get("identity_source_status") != "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
    ):
        raise ValueError("A23_S8_BASE_VALIDATION_ONLY_LINEAGE_REQUIRED")
    base_manifest_sha256 = sha256(base_manifest_path.read_bytes()).hexdigest()
    base_dataset_sha256 = compute_manifest_dataset_sha256(base, base_manifest, verify_files=True)
    trading_calendar = base_manifest.get("trading_calendar")
    if (
        not isinstance(trading_calendar, dict)
        or trading_calendar.get("source_type") != "SYNTHETIC"
        or trading_calendar.get("authoritative") is not False
        or trading_calendar.get("timezone") != "Asia/Seoul"
        or not isinstance(trading_calendar.get("trading_days"), list)
        or len(trading_calendar["trading_days"]) < 3
    ):
        raise ValueError("A23_S8_SYNTHETIC_RETRY_CALENDAR_REQUIRED")
    calendar_days = [str(value) for value in trading_calendar["trading_days"]]
    if (
        calendar_days != sorted(set(calendar_days))
        or any(len(value) != 8 or not value.isdigit() for value in calendar_days)
    ):
        raise ValueError("A23_S8_SYNTHETIC_RETRY_CALENDAR_DATES_INVALID")
    declared_expiries = {
        str(value).replace("-", "")[:8]
        for value in (base_manifest.get("monthly_expiries") or {}).values()
    }
    if not declared_expiries:
        raise ValueError("A23_S8_MONTHLY_EXPIRY_CALENDAR_REQUIRED")

    identity_mapping: dict[str, dict[str, str]] = {}
    quote_rows: list[dict[str, str]] = []
    seen_event_keys: set[tuple[str, str]] = set()
    for file_entry in sorted(base_manifest["output_files"], key=lambda value: value["path"]):
        path = base / str(file_entry["path"])
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
                tick = event["tick"]
                metadata = event.get("scenario_metadata") or {}
                expiry = str(tick["expiry"]).replace("-", "")[:8]
                option_type = str(tick["option_type"]).upper()
                instrument_id = str(tick.get("instrument_id") or tick.get("symbol") or "")
                strike = Decimal(str(tick["strike_price"]))
                multiplier = Decimal(str(tick["contract_multiplier"]))
                bid = Decimal(str(tick["bid_price"]))
                ask = Decimal(str(tick["ask_price"]))
                last = Decimal(str(tick["last_price"]))
                timestamp = str(tick["timestamp"])
            except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                raise ValueError(f"A23_S8_BASE_EVENT_INVALID:{path.name}:{line_number}") from exc
            product_series = str(metadata.get("product_series") or "")
            if (
                expiry not in declared_expiries
                or str(tick.get("contract_class", "")).lower() != "monthly"
                or not product_series.startswith("monthly:")
            ):
                continue
            if (
                not instrument_id.startswith("SYNTHETIC_CONTRACT:")
                or option_type not in {"CALL", "PUT"}
                or multiplier != Decimal("250000")
                or bid <= 0 or ask <= bid or last <= 0
                or event.get("provenance") != "DERIVED_SCENARIO"
                or event.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                or event.get("synthetic") is not True
                or event.get("validation_only") is not True
            ):
                raise ValueError(f"A23_S8_MONTHLY_QUOTE_POLICY_INVALID:{path.name}:{line_number}")
            key = (timestamp, instrument_id)
            if key in seen_event_keys:
                raise ValueError("A23_S8_DUPLICATE_TIMESTAMP_INSTRUMENT_EVENT")
            seen_event_keys.add(key)
            identity = {
                "expiry": expiry,
                "option_type": option_type,
                "strike": str(strike),
                "contract_multiplier": str(multiplier),
                "product_series": product_series,
                "instrument_family": str(metadata.get("instrument_family") or "STANDARD"),
            }
            existing = identity_mapping.get(instrument_id)
            if existing is not None and existing != identity:
                raise ValueError("A23_S8_SYNTHETIC_IDENTITY_CONFLICT")
            identity_mapping[instrument_id] = identity
            quote_rows.append({
                "timestamp": timestamp,
                "instrument_id": instrument_id,
                "expiry": expiry,
                "option_type": option_type,
                "strike": str(strike),
                "contract_multiplier": str(multiplier),
                "bid": str(bid),
                "ask": str(ask),
                "last": str(last),
                "source": "SYNTHETIC:DERIVED_SCENARIO",
                "underlying_price": str(Decimal(str(tick["underlying_price"]))),
                "implied_volatility": str(Decimal(str(tick["implied_volatility"]))),
                "source_event_id": str(event.get("event_id", "")),
                "source_file": str(file_entry["path"]),
            })

    if not quote_rows or not identity_mapping:
        raise ValueError("A23_S8_MONTHLY_OPTION_QUOTE_EVIDENCE_EMPTY")
    pair_centers: dict[str, list[str]] = {}
    for expiry in sorted({value["expiry"] for value in identity_mapping.values()}):
        calls = {
            Decimal(value["strike"]) for value in identity_mapping.values()
            if value["expiry"] == expiry and value["option_type"] == "CALL"
        }
        puts = {
            Decimal(value["strike"]) for value in identity_mapping.values()
            if value["expiry"] == expiry and value["option_type"] == "PUT"
        }
        listed_strikes = calls & puts
        centers = sorted(
            center for center in listed_strikes
            if center - Decimal("15") in puts and center + Decimal("15") in calls
        )
        if not centers:
            raise ValueError(f"A23_S8_MONTHLY_CALL_PUT_PAIR_MISSING:{expiry}")
        pair_centers[expiry] = [str(value) for value in centers]
    active_expiries = sorted(pair_centers)

    output.mkdir(parents=True, exist_ok=False)
    evidence_name = "s8_monthly_option_quote_evidence.jsonl"
    evidence_path = output / evidence_name
    evidence_bytes = (
        "\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in quote_rows)
        + "\n"
    ).encode("utf-8")
    evidence_path.write_bytes(evidence_bytes)
    evidence_sha256 = sha256(evidence_bytes).hexdigest()
    output_relative = (output / evidence_name).relative_to(root).as_posix()
    manifest_relative = (output / "manifest.json").relative_to(root).as_posix()

    profile_payload = deepcopy(json.loads(profile_source.read_text(encoding="utf-8")))
    profile = profile_payload.get("profiles", {}).get("track8_monthly_strangle")
    if not isinstance(profile, dict):
        raise ValueError("A23_S8_RISK_PROFILE_TRACK8_SECTION_REQUIRED")
    profile["dataset_manifest"] = manifest_relative
    profile_bytes = (json.dumps(profile_payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    risk_profile_path = output / "risk_profile.json"
    risk_profile_path.write_bytes(profile_bytes)
    risk_profile_sha256 = sha256(profile_bytes).hexdigest()
    (output / "risk_profile.json.sha256").write_text(
        f"{risk_profile_sha256}  risk_profile.json\n", encoding="ascii"
    )

    manifest = {
        "schema": "a23-s8-common-market-validation-evidence-v1",
        "schema_version": "q25-a2-1-s6-syn-evt-manifest-v1",
        "generator_version": "a23-s8-common-market-evidence-v1",
        "dataset": output.name,
        "scenario_id": f"A23_S8_COMMON_MARKET_{base_manifest.get('scenario_id', 'BASE')}",
        "source_type": "DERIVED_SCENARIO",
        "provenance": "DERIVED_SCENARIO",
        "synthetic": True,
        "validation_only": True,
        "runtime_eligible": False,
        "production_runtime_eligible": False,
        "identity_source_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "expiry_is_authoritative": False,
        "strategy_id": "strategy8_monthly",
        "source_dataset": base.relative_to(root).as_posix(),
        "source_manifest_sha256": base_manifest_sha256,
        "source_dataset_sha256": base_dataset_sha256,
        "source_runtime_use_prohibited": True,
        "source_identity_policy": base_manifest.get("identity_policy"),
        "identity_policy": "SYNTHETIC_ONLY",
        "date_start": base_manifest.get("date_start"),
        "rows": len(quote_rows),
        "contract_multiplier": 250000,
        "scenario_reference_only": {
            "contract_multiplier": 250000,
            "identity_source_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
            "expiry_is_authoritative": False,
        },
        "monthly_expiries": active_expiries,
        "valid_centers_atm_offset_15": pair_centers,
        "identity_mapping": identity_mapping,
        "strategy_policy_inputs": dict(S8_STRATEGY_POLICY_INPUTS),
        "trading_calendar": trading_calendar,
        "retry_calendar_policy": {
            "source": "base_manifest.trading_calendar",
            "source_type": "SYNTHETIC",
            "authoritative": False,
            "timezone": "Asia/Seoul",
            "trading_day_count": len(calendar_days),
            "trading_days_sha256": sha256(
                json.dumps(calendar_days, separators=(",", ":")).encode("utf-8")
            ).hexdigest(),
            "policy_source": "No.1397",
        },
        "pricing_assumptions": base_manifest.get("pricing_assumptions"),
        "output_path": output_relative,
        "output_sha256": evidence_sha256,
        "dataset_sha256": evidence_sha256,
        "output_files": [{
            "path": evidence_name,
            "rows": len(quote_rows),
            "bytes": len(evidence_bytes),
            "sha256": evidence_sha256,
        }],
        "risk_profile_path": (output / "risk_profile.json").relative_to(root).as_posix(),
        "risk_profile_sha256": risk_profile_sha256,
        "fee_model_status": "NOT_CONFIGURED",
        "slippage_model_status": "NOT_CONFIGURED",
        "terminal_close_policy": "STRATEGY_DEFINED_EXPIRY_CUTOFF_ONLY",
        "allow_kis_api": False,
        "allow_real_vts": False,
        "allow_live_orders": False,
        "allow_real_account": False,
        "allow_external_orders": False,
        "execution_enabled": False,
        "order_submission_enabled": False,
        "live_api_enabled": False,
        "real_vts_api_enabled": False,
    }
    manifest_path = output / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return {
        "dataset": str(output),
        "manifest_path": str(manifest_path),
        "risk_profile_path": str(risk_profile_path),
        "base_manifest_sha256": base_manifest_sha256,
        "base_dataset_sha256": base_dataset_sha256,
        "manifest_sha256": sha256(manifest_path.read_bytes()).hexdigest(),
        "dataset_sha256": evidence_sha256,
        "rows": len(quote_rows),
        "identities": len(identity_mapping),
        "monthly_expiries": active_expiries,
        "pair_centers": pair_centers,
        "risk_profile_sha256": risk_profile_sha256,
    }