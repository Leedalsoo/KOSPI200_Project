from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
BASE = ROOT / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"
BASE_MANIFEST = BASE / "manifest.json"
OUTPUT_DIR = ROOT / "config/validation_only/a23_portfolio_common_market"
S6_POLICY_PROFILE = ROOT / "config/validation_only/q25_s6_v1/risk_profile.json"
S8_POLICY_PROFILE = ROOT / "config/validation_only/q25_s8_v3/normal/risk_profile.json"
S6_POLICY_MANIFEST = "reports/synth/Q25_A2_1_S6_SYN_EVT_MANIFEST_20261102.json"
SCHEMA = "q25-a2-1-s6-syn-evt-manifest-v1"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _aggregate_digest(files: list[dict[str, Any]]) -> str:
    lines = [
        f"{item['path']}|{item['sha256']}|{int(item['bytes'])}|{int(item['rows'])}"
        for item in sorted(files, key=lambda value: str(value["path"]))
    ]
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def _pair_coverage(base: Path, output_files: list[dict[str, Any]], *, monthly_only: bool) -> tuple[int, int]:
    days = 0
    pair_count = 0
    for item in output_files:
        path = base / str(item["path"])
        pairs: dict[tuple[str, str, str], set[str]] = defaultdict(set)
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            tick = row.get("tick")
            if not isinstance(tick, dict):
                raise ValueError(f"A23_COMMON_MARKET_TICK_REQUIRED:{path.name}")
            if monthly_only and tick.get("contract_class") != "monthly":
                continue
            key = (
                str(tick.get("timestamp") or ""),
                str(tick.get("expiry") or ""),
                str(Decimal(str(tick.get("strike_price")))),
            )
            option_type = str(tick.get("option_type") or "").upper()
            if option_type in {"CALL", "PUT"}:
                pairs[key].add(option_type)
        matched = sum(1 for values in pairs.values() if {"CALL", "PUT"}.issubset(values))
        if matched <= 0:
            raise ValueError(f"A23_COMMON_MARKET_PAIR_COVERAGE_MISSING:{path.name}")
        days += 1
        pair_count += matched
    return days, pair_count


def _load_and_validate_base() -> tuple[dict[str, Any], str, str, int, int]:
    from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter

    adapter = SyntheticReplayAdapter(BASE)
    manifest = adapter.manifest
    if (
        manifest.get("schema_version") != "a23-portfolio-common-market-v1"
        or manifest.get("validation_only") is not True
        or manifest.get("production_runtime_eligible") is not False
        or manifest.get("source_runtime_use_prohibited") is not True
        or manifest.get("identity_source_status") != "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
        or manifest.get("identity_policy", {}).get("mode") != "SYNTHETIC_ONLY"
        or manifest.get("identity_policy", {}).get("runtime_use") != "SYNTHETIC_VALIDATION_ONLY"
    ):
        raise ValueError("A23_COMMON_MARKET_BASE_MANIFEST_INVALID")
    output_files = list(manifest.get("output_files") or ())
    if len(output_files) != 62 or int(manifest.get("trading_days") or 0) != 62:
        raise ValueError("A23_COMMON_MARKET_EXPECTED_62_TRADING_DAY_PARTITIONS")
    if int(manifest.get("rows") or 0) != 53550:
        raise ValueError("A23_COMMON_MARKET_BASE_ROW_COUNT_MISMATCH")
    s6 = manifest.get("strategy_lifecycle_source", {}).get("strategy6_daily_tail_insurance", {})
    s8 = manifest.get("strategy_lifecycle_source", {}).get("strategy8_monthly_macro_strangle", {})
    if (
        s6.get("daily_pair_coverage_status") != "FULL"
        or int(s6.get("daily_pair_coverage_days") or 0) != 62
        or s6.get("daily_pair_uncovered_days") != []
    ):
        raise ValueError("A23_COMMON_MARKET_S6_DAILY_PAIR_COVERAGE_INCOMPLETE")
    if (
        s8.get("monthly_pair_coverage_status") != "FULL"
        or int(s8.get("monthly_pair_coverage_days") or 0) != 62
        or s8.get("monthly_pair_uncovered_days") != []
    ):
        raise ValueError("A23_COMMON_MARKET_S8_MONTHLY_PAIR_COVERAGE_INCOMPLETE")
    s6_days, s6_pairs = _pair_coverage(BASE, output_files, monthly_only=False)
    s8_days, s8_pairs = _pair_coverage(BASE, output_files, monthly_only=True)
    if s6_days != 62 or s8_days != 62:
        raise ValueError("A23_COMMON_MARKET_STRATEGY_PAIR_DAYS_INCOMPLETE")
    return (
        manifest,
        _sha256(BASE_MANIFEST),
        _aggregate_digest(output_files),
        s6_pairs,
        s8_pairs,
    )


def _wrapper(
    base: dict[str, Any],
    base_manifest_sha256: str,
    aggregate_sha256: str,
    *,
    strategy_id: str,
) -> dict[str, Any]:
    first = sorted(base["output_files"], key=lambda value: str(value["path"]))[0]
    common = {
        "schema_version": SCHEMA,
        "source_type": "DERIVED_SCENARIO",
        "provenance": "DERIVED_SCENARIO",
        "synthetic": True,
        "validation_only": True,
        "runtime_eligible": False,
        "production_runtime_eligible": False,
        "orders_allowed": False,
        "expiry_is_authoritative": False,
        "identity_source_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "source": "SYNTHETIC:DERIVED_SCENARIO",
        "strategy_id": strategy_id,
        "scenario_id": base["scenario_id"],
        "scenario_ids": list(base.get("scenario_ids") or [base["scenario_id"]]),
        "dataset_id": base["dataset"],
        "date_start": base["date_start"],
        "date_end": base["date_end"],
        "contract_multiplier": int(base.get("contract_multiplier") or 250000),
        "monthly_expiries": base.get("monthly_expiries", {}),
        "source_base_manifest_path": BASE_MANIFEST.relative_to(ROOT).as_posix(),
        "source_base_manifest_sha256": base_manifest_sha256,
        "source_base_dataset_sha256": aggregate_sha256,
        "source_base_rows": int(base["rows"]),
        "source_base_trading_days": int(base["trading_days"]),
        "source_base_output_file_count": len(base["output_files"]),
        "source_base_output_files": list(base["output_files"]),
        "source_base_strategy_lifecycle": base["strategy_lifecycle_source"],
        "output_path": (BASE / str(first["path"])).relative_to(ROOT).as_posix(),
        "output_sha256": str(first["sha256"]),
        "dataset_sha256": str(first["sha256"]),
        "output_bytes": int(first["bytes"]),
        "rows": int(first["rows"]),
        "generator_version": "a23-common-market-strategy-adapter-manifest-v1",
        "validation_scope": "S1_S9_COMMON_MARKET_SHARED_TIMELINE_INPUT",
    }
    if strategy_id == "strategy8_monthly":
        common["strategy_policy_inputs"] = {
            "strategy8_min_entry_dte_trading_days": 10,
        }
    return common


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    path.write_text(content, encoding="utf-8", newline="\n")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(
        f"{digest}  {path.name}\n", encoding="utf-8", newline="\n"
    )


def main() -> None:
    from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter

    base, base_sha, aggregate_sha, _s6_base_pairs, s8_pairs = _load_and_validate_base()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    s6_manifest_path = OUTPUT_DIR / "s6_sidecar_manifest.json"
    s6_dataset = ROOT / "data/derived_scenario/a23_s6_common_market_weekly_sidecar_3m_trend_up_seed20261026"
    s8_manifest_path = OUTPUT_DIR / "s8_common_market_manifest.json"
    s8_manifest_rel = s8_manifest_path.relative_to(ROOT).as_posix()
    s6_manifest_rel = s6_manifest_path.relative_to(ROOT).as_posix()
    if not s6_manifest_path.is_file():
        raise FileNotFoundError("A23_S6_COMMON_MARKET_SIDECAR_MANIFEST_MISSING")
    s6_adapter = SyntheticReplayAdapter(s6_dataset, manifest_path=s6_manifest_path)
    s6_manifest = s6_adapter.manifest
    if (
        s6_manifest.get("source_base_manifest_sha256") != base_sha
        or s6_manifest.get("source_base_dataset_sha256") != aggregate_sha
        or int(s6_manifest.get("source_base_rows") or 0) != int(base["rows"])
        or int(s6_manifest.get("source_base_trading_days") or 0) != 62
        or int(s6_manifest.get("rows") or 0) != 51930
        or int(s6_manifest.get("timestamp_count") or 0) != 5193
        or int(s6_manifest.get("trading_days") or 0) != 62
        or int(s6_manifest.get("contract_identity_count") or 0) != 620
    ):
        raise ValueError("A23_S6_SIDECAR_BASE_MARKET_BINDING_MISMATCH")

    _write_json(
        s8_manifest_path,
        _wrapper(
            base, base_sha, aggregate_sha,
            strategy_id="strategy8_monthly",
        ),
    )

    s6_profile = json.loads(S6_POLICY_PROFILE.read_text(encoding="utf-8"))
    s6_policy = s6_profile["profiles"]["track6_daily_tail_insurance"]
    allowed = list(s6_policy.get("dataset_manifests") or ())
    if S6_POLICY_MANIFEST not in allowed:
        raise ValueError("A23_S6_ORIGINAL_POLICY_MANIFEST_BINDING_MISSING")
    if s6_manifest_rel not in allowed:
        allowed.append(s6_manifest_rel)
    s6_policy["dataset_manifests"] = allowed
    _write_json(OUTPUT_DIR / "s6_common_market_risk_profile.json", s6_profile)

    s8_profile = json.loads(S8_POLICY_PROFILE.read_text(encoding="utf-8"))
    s8_policy = s8_profile["profiles"]["track8_monthly_strangle"]
    s8_policy["dataset_manifest"] = s8_manifest_rel
    _write_json(OUTPUT_DIR / "s8_common_market_risk_profile.json", s8_profile)

    print(json.dumps({
        "status": "GENERATED_VALIDATION_ONLY_MANIFESTS",
        "base_manifest_sha256": base_sha,
        "base_dataset_sha256": aggregate_sha,
        "base_rows": int(base["rows"]),
        "base_trading_days": int(base["trading_days"]),
        "s6_sidecar_rows": int(s6_manifest["rows"]),
        "s6_sidecar_timestamps": int(s6_manifest["timestamp_count"]),
        "s6_sidecar_pair_observations": int(s6_manifest["timestamp_count"]) * 5,
        "s6_max_rank5_entry_premium_krw": s6_manifest["max_rank5_entry_premium_krw"],
        "s6_risk_budget_breach_days": s6_manifest["risk_budget_breach_days"],
        "s8_monthly_pair_days": 62,
        "s8_matched_pair_observations": s8_pairs,
        "s6_manifest": s6_manifest_rel,
        "s8_manifest": s8_manifest_rel,
        "risk_profiles": [
            "config/validation_only/a23_portfolio_common_market/s6_common_market_risk_profile.json",
            "config/validation_only/a23_portfolio_common_market/s8_common_market_risk_profile.json",
        ],
        "policy_limits_changed": False,
        "base_dataset_modified": False,
        "live_or_broker_accessed": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
