from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

GENERATOR_VERSION = "A23_SYNTHETIC_GENERATOR_V1"
PROVENANCE = "ASSUMED_SYNTHETIC"
SCENARIO_CONFIG_RELATIVE = Path("config/synthetic/a23_synthetic_scenarios_v1.json")
ALLOWED_OUTPUT_RELATIVE = Path("config/synthetic")
EVENT_TYPES = (
    "MARKET_TICK",
    "ORDER_SUBMITTED",
    "ORDER_ACK",
    "PARTIAL_FILL",
    "ORDER_REJECT",
    "FILL_NOTICE",
    "DUPLICATE_FILL_NOTICE",
    "OUT_OF_ORDER_EVENT",
    "WS_DISCONNECT",
    "WS_RECONNECT",
    "QUOTE_GAP",
    "PRICE_GAP",
    "VOLATILITY_SHOCK",
)


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def load_scenarios(root: Path) -> dict[str, Any]:
    path = root / SCENARIO_CONFIG_RELATIVE
    document = json.loads(path.read_text(encoding="utf-8-sig"))
    if document.get("classification") != PROVENANCE:
        raise ValueError("A23_SYNTHETIC_CONFIG_PROVENANCE_REQUIRED")
    if document.get("generator_version") != GENERATOR_VERSION:
        raise ValueError("A23_SYNTHETIC_GENERATOR_VERSION_MISMATCH")
    scenarios = document.get("scenarios")
    if not isinstance(scenarios, dict) or set(scenarios) != {"optimistic", "baseline", "stress"}:
        raise ValueError("A23_SYNTHETIC_THREE_SCENARIOS_REQUIRED")
    return document


def _row_digest(row: dict[str, Any]) -> str:
    material = {key: value for key, value in row.items() if key != "sha256"}
    return sha256_bytes(canonical_json(material).encode("utf-8"))


def generate_rows(config: dict[str, Any], scenario_name: str, seed: int) -> list[dict[str, Any]]:
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("A23_SYNTHETIC_NONNEGATIVE_INTEGER_SEED_REQUIRED")
    scenarios = config.get("scenarios", {})
    if scenario_name not in scenarios:
        raise ValueError("A23_SYNTHETIC_UNKNOWN_SCENARIO")
    if config.get("classification") != PROVENANCE or config.get("generator_version") != GENERATOR_VERSION:
        raise ValueError("A23_SYNTHETIC_CONFIG_PROVENANCE_OR_VERSION_INVALID")

    assumptions = dict(scenarios[scenario_name])
    rng = random.Random(seed)
    base_event_id = f"SYN-{scenario_name.upper()}-{seed:08d}-FILL-0001"
    source_order = (1, 2, 3, 4, 5, 6, 6, 8, 7, 9, 10, 11, 12)
    rows: list[dict[str, Any]] = []

    for index, event_type in enumerate(EVENT_TYPES):
        event_seq = source_order[index]
        event_id = base_event_id if event_type in {"FILL_NOTICE", "DUPLICATE_FILL_NOTICE"} else (
            f"SYN-{scenario_name.upper()}-{seed:08d}-{event_type}-{index + 1:04d}"
        )
        payload: dict[str, Any] = {
            "ack_delay_ms": assumptions["order_ack_delay_ms"] if event_type == "ORDER_ACK" else None,
            "fill_notice_delay_ms": assumptions["fill_notice_delay_ms"] if event_type in {"FILL_NOTICE", "DUPLICATE_FILL_NOTICE"} else None,
            "slippage_ticks": assumptions["slippage_ticks"] if event_type == "PARTIAL_FILL" else None,
            "top_of_book_quantity_contracts": assumptions["top_of_book_quantity_contracts"],
            "limit_fill_probability_pct": assumptions["limit_fill_probability_pct"] if event_type == "PARTIAL_FILL" else None,
            "fee_multiplier": assumptions["fee_multiplier"],
            "margin_multiplier": assumptions["margin_multiplier"],
            "validation_capital_krw": assumptions["validation_capital_krw"],
            "synthetic_price_delta": rng.randint(-30, 30) if event_type in {"MARKET_TICK", "PRICE_GAP", "VOLATILITY_SHOCK"} else None,
            "duplicate_of_event_id": base_event_id if event_type == "DUPLICATE_FILL_NOTICE" else None,
            "delivery_note": "OUT_OF_ORDER" if event_type == "OUT_OF_ORDER_EVENT" else None,
        }
        row = {
            "provenance": PROVENANCE,
            "scenario_name": scenario_name,
            "seed": seed,
            "generator_version": GENERATOR_VERSION,
            "event_id": event_id,
            "event_type": event_type,
            "event_sequence": event_seq,
            "delivery_sequence": index + 1,
            "event_time_ms": 1_000_000 + index * 100 + rng.randint(0, 9),
            "payload": payload,
        }
        row["sha256"] = _row_digest(row)
        rows.append(row)

    if not any(rows[i]["event_sequence"] > rows[i + 1]["event_sequence"] for i in range(len(rows) - 1)):
        raise RuntimeError("A23_SYNTHETIC_OUT_OF_ORDER_CASE_MISSING")
    return rows


def build_manifest(rows: list[dict[str, Any]], scenario_name: str, seed: int) -> dict[str, Any]:
    encoded = "".join(canonical_json(row) + "\n" for row in rows).encode("utf-8")
    manifest: dict[str, Any] = {
        "provenance": PROVENANCE,
        "scenario_name": scenario_name,
        "seed": seed,
        "generator_version": GENERATOR_VERSION,
        "row_count": len(rows),
        "dataset_sha256": sha256_bytes(encoded),
        "event_types": list(EVENT_TYPES),
        "performance_evidence": False,
        "real_data_evidence": False,
        "runtime_use": "SYNTHETIC_VALIDATION_ONLY",
    }
    manifest["sha256"] = sha256_bytes(canonical_json(manifest).encode("utf-8"))
    return manifest


def resolve_synthetic_output_path(root: Path, destination: Path) -> Path:
    root_resolved = root.resolve()
    allowed_root_declared = root_resolved / ALLOWED_OUTPUT_RELATIVE
    allowed_root = allowed_root_declared.resolve()
    if allowed_root != allowed_root_declared:
        raise ValueError("A23_SYNTHETIC_OUTPUT_MUST_STAY_UNDER_CONFIG_SYNTHETIC")
    candidate = destination if destination.is_absolute() else root_resolved / destination
    resolved = candidate.resolve()
    if not resolved.is_relative_to(allowed_root) or resolved == allowed_root:
        raise ValueError("A23_SYNTHETIC_OUTPUT_MUST_STAY_UNDER_CONFIG_SYNTHETIC")
    return resolved


def write_dataset(
    root: Path,
    scenario_name: str,
    seed: int,
    destination: Path | None = None,
) -> tuple[Path, Path, dict[str, Any]]:
    config = load_scenarios(root)
    rows = generate_rows(config, scenario_name, seed)
    manifest = build_manifest(rows, scenario_name, seed)
    target = destination or (ALLOWED_OUTPUT_RELATIVE / f"a23_{scenario_name}_seed_{seed}.jsonl")
    output_path = resolve_synthetic_output_path(root, Path(target))
    manifest_path = output_path.with_suffix(".manifest.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    encoded = "".join(canonical_json(row) + "\n" for row in rows)
    output_path.write_text(encoded, encoding="utf-8", newline="\n")
    manifest_path.write_text(canonical_json(manifest) + "\n", encoding="utf-8", newline="\n")
    return output_path, manifest_path, manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate isolated A23 synthetic validation data.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--scenario", choices=("optimistic", "baseline", "stress"), default="baseline")
    parser.add_argument("--seed", type=int, default=20261222)
    args = parser.parse_args()
    data_path, manifest_path, manifest = write_dataset(args.root, args.scenario, args.seed)
    print(canonical_json({
        "provenance": PROVENANCE,
        "scenario_name": args.scenario,
        "seed": args.seed,
        "generator_version": GENERATOR_VERSION,
        "dataset_path": str(data_path),
        "manifest_path": str(manifest_path),
        "row_count": manifest["row_count"],
        "dataset_sha256": manifest["dataset_sha256"],
        "manifest_sha256": manifest["sha256"],
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

