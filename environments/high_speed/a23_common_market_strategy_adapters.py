from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.validation_only_s8_runtime_adapter import S8ValidationOnlyRuntimeAdapter
from environments.high_speed.validation_only_track6_execution import Track6SyntheticExecutionGate


@dataclass(frozen=True)
class A23CommonMarketSourceEvidence:
    manifest_path: str
    manifest_sha256: str
    dataset_sha256: str
    rows: int
    trading_days: int
    scenario_id: str
    s6_pair_observations: int = 0
    s8_pair_observations: int = 0
    base_manifest_sha256: str | None = None
    sidecar_rows: int = 0
    sidecar_timestamp_count: int = 0
    sidecar_identity_count: int = 0
    risk_budget_breach_days: tuple[str, ...] = ()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _aggregate_dataset_sha256(output_files: list[dict[str, Any]]) -> str:
    lines = [
        f"{item['path']}|{item['sha256']}|{int(item['bytes'])}|{int(item['rows'])}"
        for item in sorted(output_files, key=lambda value: str(value["path"]))
    ]
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def _load_base_market(dataset: str | Path) -> tuple[Path, dict[str, Any], str, str]:
    base_dir = Path(dataset).resolve()
    base_manifest_path = base_dir / "manifest.json"
    replay = SyntheticReplayAdapter(base_dir)
    base = replay.manifest
    output_files = list(base.get("output_files") or ())
    if (
        base.get("schema_version") != "a23-portfolio-common-market-v1"
        or base.get("validation_only") is not True
        or base.get("production_runtime_eligible") is not False
        or base.get("source_runtime_use_prohibited") is not True
        or base.get("identity_source_status") != "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
        or base.get("identity_policy", {}).get("mode") != "SYNTHETIC_ONLY"
        or base.get("identity_policy", {}).get("runtime_use") != "SYNTHETIC_VALIDATION_ONLY"
        or len(output_files) != 62
        or int(base.get("trading_days") or 0) != 62
        or int(base.get("rows") or 0) != 53550
    ):
        raise ValueError("A23_COMMON_MARKET_BASE_MANIFEST_INVALID")
    return base_dir, base, _sha256(base_manifest_path), _aggregate_dataset_sha256(output_files)


def validate_a23_common_market_manifest(
    *, manifest_path: str | Path, dataset: str | Path, strategy: str,
) -> A23CommonMarketSourceEvidence:
    """Validate S8's wrapper manifest and full 62-day monthly pair coverage."""
    if str(strategy).lower() != "s8":
        raise ValueError("A23_COMMON_MARKET_WRAPPER_VALIDATOR_IS_S8_ONLY")
    manifest_file = Path(manifest_path).resolve()
    dataset_dir = Path(dataset).resolve()
    wrapper = json.loads(manifest_file.read_text(encoding="utf-8"))
    if (
        wrapper.get("strategy_id") != "strategy8_monthly"
        or wrapper.get("schema_version") != "q25-a2-1-s6-syn-evt-manifest-v1"
        or wrapper.get("source_type") != "DERIVED_SCENARIO"
        or wrapper.get("provenance") != "DERIVED_SCENARIO"
        or wrapper.get("synthetic") is not True
        or wrapper.get("validation_only") is not True
        or wrapper.get("runtime_eligible") is not False
        or wrapper.get("production_runtime_eligible") is not False
        or wrapper.get("orders_allowed") is not False
        or wrapper.get("identity_source_status") != "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
        or wrapper.get("strategy_policy_inputs", {}).get("strategy8_min_entry_dte_trading_days") != 10
    ):
        raise ValueError("A23_COMMON_MARKET_S8_MANIFEST_INVALID")

    base_dir, base, base_sha, aggregate_sha = _load_base_market(dataset_dir)
    base_manifest_path = (Path.cwd() / str(wrapper.get("source_base_manifest_path") or "")).resolve()
    if base_manifest_path != base_dir / "manifest.json" or wrapper.get("source_base_manifest_sha256") != base_sha:
        raise ValueError("A23_COMMON_MARKET_BASE_MANIFEST_HASH_MISMATCH")
    output_files = list(base.get("output_files") or ())
    if (
        aggregate_sha != str(wrapper.get("source_base_dataset_sha256") or "").lower()
        or int(wrapper.get("source_base_rows") or 0) != int(base["rows"])
        or int(wrapper.get("source_base_trading_days") or 0) != int(base["trading_days"])
        or int(wrapper.get("source_base_output_file_count") or 0) != len(output_files)
        or wrapper.get("source_base_output_files") != output_files
        or wrapper.get("source_base_strategy_lifecycle") != base.get("strategy_lifecycle_source")
    ):
        raise ValueError("A23_COMMON_MARKET_S8_BASE_BINDING_MISMATCH")

    coverage = base.get("strategy_lifecycle_source", {}).get("strategy8_monthly_macro_strangle", {})
    if (
        coverage.get("monthly_pair_coverage_status") != "FULL"
        or int(coverage.get("monthly_pair_coverage_days") or 0) != 62
        or coverage.get("monthly_pair_uncovered_days") != []
    ):
        raise ValueError("A23_COMMON_MARKET_S8_MONTHLY_PAIR_COVERAGE_INCOMPLETE")

    pair_observations = 0
    covered_days = 0
    for item in output_files:
        by_contract_tick: dict[tuple[str, str, str], set[str]] = defaultdict(set)
        path = dataset_dir / str(item["path"])
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            tick = json.loads(line).get("tick", {})
            if tick.get("contract_class") != "monthly":
                continue
            key = (
                str(tick.get("timestamp") or ""),
                str(tick.get("expiry") or ""),
                str(Decimal(str(tick.get("strike_price")))),
            )
            side = str(tick.get("option_type") or "").upper()
            if side in {"CALL", "PUT"}:
                by_contract_tick[key].add(side)
        matched = sum(1 for sides in by_contract_tick.values() if {"CALL", "PUT"}.issubset(sides))
        if matched <= 0:
            raise ValueError(f"A23_COMMON_MARKET_S8_PAIR_COVERAGE_MISSING:{path.name}")
        covered_days += 1
        pair_observations += matched
    if covered_days != 62:
        raise ValueError("A23_COMMON_MARKET_S8_PAIR_DAYS_INCOMPLETE")

    first = sorted(output_files, key=lambda value: str(value["path"]))[0]
    expected_output = (dataset_dir / str(first["path"])).resolve()
    wrapper_output = (Path.cwd() / str(wrapper.get("output_path") or "")).resolve()
    if (
        wrapper_output != expected_output
        or str(wrapper.get("output_sha256") or "").lower() != str(first["sha256"]).lower()
        or str(wrapper.get("dataset_sha256") or "").lower() != str(first["sha256"]).lower()
        or int(wrapper.get("rows") or 0) != int(first["rows"])
        or int(wrapper.get("output_bytes") or 0) != int(first["bytes"])
        or wrapper.get("scenario_id") != base.get("scenario_id")
    ):
        raise ValueError("A23_COMMON_MARKET_S8_PARTITION_BINDING_MISMATCH")

    return A23CommonMarketSourceEvidence(
        manifest_path=str(manifest_file),
        manifest_sha256=_sha256(manifest_file),
        dataset_sha256=aggregate_sha,
        rows=int(base["rows"]),
        trading_days=int(base["trading_days"]),
        scenario_id=str(base["scenario_id"]),
        s8_pair_observations=pair_observations,
        base_manifest_sha256=base_sha,
    )


def validate_a23_s6_common_market_sidecar(
    *, manifest_path: str | Path, sidecar_dataset: str | Path, base_dataset: str | Path,
) -> A23CommonMarketSourceEvidence:
    """Validate S6's daily scoped identities and quote sidecar against the shared spot path."""
    manifest_file = Path(manifest_path).resolve()
    sidecar_dir = Path(sidecar_dataset).resolve()
    base_dir, base, base_sha, base_aggregate_sha = _load_base_market(base_dataset)
    sidecar_adapter = SyntheticReplayAdapter(sidecar_dir, manifest_path=manifest_file)
    sidecar = sidecar_adapter.manifest
    if (
        sidecar.get("source_base_manifest_path") != (base_dir / "manifest.json").relative_to(Path.cwd()).as_posix()
        or sidecar.get("source_base_manifest_sha256") != base_sha
    ):
        raise ValueError("A23_COMMON_MARKET_BASE_MANIFEST_HASH_MISMATCH")
    if (
        sidecar.get("strategy_id") != "strategy6_daily_tail_insurance"
        or sidecar.get("source_base_dataset_sha256") != base_aggregate_sha
        or int(sidecar.get("source_base_rows") or 0) != int(base["rows"])
        or int(sidecar.get("source_base_trading_days") or 0) != 62
        or sidecar.get("source_base_output_files") != base.get("output_files")
        or sidecar.get("base_underlying_path_preserved") is not True
        or int(sidecar.get("timestamp_count") or 0) != 5193
        or int(sidecar.get("trading_days") or 0) != 62
        or int(sidecar.get("contract_identity_count") or 0) != 620
        or int(sidecar.get("quote_rows_per_timestamp") or 0) != 10
    ):
        raise ValueError("A23_S6_SIDECAR_BASE_BINDING_MISMATCH")

    output_path = (Path.cwd() / str(sidecar.get("output_path") or "")).resolve()
    if output_path.parent != sidecar_dir:
        raise ValueError("A23_S6_SIDECAR_OUTPUT_PATH_INVALID")

    base_spots: dict[str, Decimal] = {}
    for item in base["output_files"]:
        path = base_dir / str(item["path"])
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            tick = json.loads(line).get("tick", {})
            timestamp = str(tick.get("timestamp") or "")
            spot = Decimal(str(tick.get("underlying_price")))
            if timestamp in base_spots and base_spots[timestamp] != spot:
                raise ValueError("A23_S6_BASE_SPOT_CONFLICT")
            base_spots[timestamp] = spot
    if len(base_spots) != 5193:
        raise ValueError("A23_S6_BASE_TIMESTAMP_COVERAGE_MISMATCH")

    by_timestamp: dict[str, list[dict[str, Any]]] = defaultdict(list)
    daily_premium: dict[str, Decimal] = {}
    identities: set[str] = set()
    for line in output_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        tick = record.get("tick", {})
        timestamp = str(tick.get("timestamp") or "")
        if timestamp not in base_spots or Decimal(str(tick.get("underlying_price"))) != base_spots[timestamp]:
            raise ValueError("A23_S6_SIDECAR_UNDERLYING_PATH_MISMATCH")
        day_text = timestamp[:10].replace("-", "")
        instrument_id = str(tick.get("instrument_id") or "")
        expected_prefix = f"SYNTHETIC_CONTRACT:SYNTH-S6-1-{day_text}-"
        if not instrument_id.startswith(expected_prefix):
            raise ValueError("A23_S6_SYNTHETIC_IDENTITY_PREFIX_INVALID")
        if str(tick.get("option_source")) != "SYNTHETIC:DERIVED_SCENARIO":
            raise ValueError("A23_S6_SIDECAR_QUOTE_SOURCE_INVALID")
        bid = Decimal(str(tick.get("bid_price")))
        ask = Decimal(str(tick.get("ask_price")))
        if bid <= 0 or ask < bid:
            raise ValueError("A23_S6_SIDECAR_QUOTE_INVALID")
        identities.add(instrument_id)
        by_timestamp[timestamp].append(record)

    if len(by_timestamp) != 5193 or len(identities) != 620:
        raise ValueError("A23_S6_SIDECAR_IDENTITY_OR_TIMESTAMP_COUNT_MISMATCH")

    pair_observations = 0
    for timestamp, records in by_timestamp.items():
        if len(records) != 10:
            raise ValueError(f"A23_S6_SIDECAR_ROWS_PER_TIMESTAMP_INVALID:{timestamp}")
        expiry_values = {str(row["tick"].get("expiry")) for row in records}
        centers = {Decimal(str(row.get("scenario_metadata", {}).get("ranked_pair_center"))) for row in records}
        if len(expiry_values) != 1 or len(centers) != 1:
            raise ValueError("A23_S6_SIDECAR_EXPIRY_OR_CENTER_CONFLICT")
        expiry = next(iter(expiry_values))
        if expiry <= timestamp[:10].replace("-", ""):
            raise ValueError("A23_S6_SIDECAR_EXPIRY_NOT_FUTURE")
        center = next(iter(centers))
        quotes: dict[tuple[Decimal, str], Decimal] = {}
        for row in records:
            tick = row["tick"]
            key = (Decimal(str(tick["strike_price"])), str(tick["option_type"]).upper())
            if key in quotes:
                raise ValueError("A23_S6_SIDECAR_DUPLICATE_CONTRACT_QUOTE")
            quotes[key] = Decimal(str(tick["ask_price"]))
        expected_strikes = {
            center - Decimal("15.0"),
            center - Decimal("12.5"),
            center,
            center + Decimal("12.5"),
            center + Decimal("15.0"),
        }
        if {strike for strike, _ in quotes} != expected_strikes:
            raise ValueError("A23_S6_SIDECAR_RANK_STRIKE_GRID_INVALID")
        for strike in expected_strikes:
            if (strike, "CALL") not in quotes or (strike, "PUT") not in quotes:
                raise ValueError("A23_S6_SIDECAR_CALL_PUT_PAIR_MISSING")
            pair_observations += 1
        if timestamp[11:16] == "10:00":
            day_text = timestamp[:10].replace("-", "")
            daily_premium[day_text] = (
                quotes[(center - Decimal("12.5"), "PUT")]
                + quotes[(center + Decimal("12.5"), "CALL")]
            ) * Decimal("250000")

    if len(daily_premium) != 62:
        raise ValueError("A23_S6_SIDECAR_DAILY_ENTRY_PREMIUM_COVERAGE_MISSING")
    premium_limit = Decimal(str(sidecar.get("risk_budget_policy_limit_krw") or "0"))
    if premium_limit != Decimal("622500"):
        raise ValueError("A23_S6_SIDECAR_RISK_LIMIT_MISMATCH")
    breach_days = sorted(day for day, value in daily_premium.items() if value > premium_limit)
    declared_breaches = sorted(str(value) for value in sidecar.get("risk_budget_breach_days", []))
    if breach_days != declared_breaches:
        raise ValueError("A23_S6_SIDECAR_RISK_BREACH_EVIDENCE_MISMATCH")
    maximum = max(daily_premium.values())
    if Decimal(str(sidecar.get("max_rank5_entry_premium_krw"))) != maximum:
        raise ValueError("A23_S6_SIDECAR_MAX_PREMIUM_EVIDENCE_MISMATCH")
    declared_daily = sidecar.get("rank5_entry_premium_by_day_krw", {})
    if any(Decimal(str(declared_daily.get(day, "-1"))) != value for day, value in daily_premium.items()):
        raise ValueError("A23_S6_SIDECAR_DAILY_PREMIUM_EVIDENCE_MISMATCH")

    sidecar_output_sha = str(sidecar.get("output_sha256") or "").lower()
    sidecar_manifest_sha = _sha256(manifest_file)
    combined_sha = hashlib.sha256(
        f"{base_aggregate_sha}|{sidecar_output_sha}|{sidecar_manifest_sha}".encode("utf-8")
    ).hexdigest()
    return A23CommonMarketSourceEvidence(
        manifest_path=str(manifest_file),
        manifest_sha256=sidecar_manifest_sha,
        dataset_sha256=combined_sha,
        rows=int(base["rows"]) + int(sidecar["rows"]),
        trading_days=62,
        scenario_id=str(base["scenario_id"]),
        s6_pair_observations=pair_observations,
        base_manifest_sha256=base_sha,
        sidecar_rows=int(sidecar["rows"]),
        sidecar_timestamp_count=int(sidecar["timestamp_count"]),
        sidecar_identity_count=int(sidecar["contract_identity_count"]),
        risk_budget_breach_days=tuple(breach_days),
    )


class A23Track6CommonMarketExecutionGate(Track6SyntheticExecutionGate):
    """Track6 risk gate bound to the full shared spot path and S6 scoped quote sidecar."""

    def __init__(
        self, *, base_dataset: str | Path, sidecar_dataset: str | Path,
        manifest_path: str | Path, risk_profile_path: str | Path,
        config_path: str | Path | None = None,
    ) -> None:
        kwargs = {
            "dataset": sidecar_dataset,
            "manifest_path": manifest_path,
            "risk_profile_path": risk_profile_path,
        }
        if config_path is not None:
            kwargs["config_path"] = config_path
        super().__init__(**kwargs)
        evidence = validate_a23_s6_common_market_sidecar(
            manifest_path=manifest_path,
            sidecar_dataset=sidecar_dataset,
            base_dataset=base_dataset,
        )
        self.evidence = replace(
            self.evidence,
            manifest_path=evidence.manifest_path,
            manifest_sha256=evidence.manifest_sha256,
            dataset_sha256=evidence.dataset_sha256,
            dataset_rows=evidence.rows,
            scenario_id=evidence.scenario_id,
        )
        self.common_market_evidence = evidence


class A23S8CommonMarketRuntimeAdapter(S8ValidationOnlyRuntimeAdapter):
    """S8 validation adapter bound to full 62-day monthly-pair common-market data."""

    def __init__(
        self, *, dataset: str | Path, manifest_path: str | Path,
        risk_profile_path: str | Path,
    ) -> None:
        super().__init__(
            dataset=dataset,
            manifest_path=manifest_path,
            risk_profile_path=risk_profile_path,
        )
        evidence = validate_a23_common_market_manifest(
            manifest_path=manifest_path,
            dataset=dataset,
            strategy="s8",
        )
        self.evidence = replace(
            self.evidence,
            manifest_path=evidence.manifest_path,
            manifest_sha256=evidence.manifest_sha256,
            dataset_sha256=evidence.dataset_sha256,
            scenario_id=evidence.scenario_id,
        )
        self.common_market_evidence = evidence