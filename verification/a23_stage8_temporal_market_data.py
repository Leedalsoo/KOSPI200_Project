from __future__ import annotations

import argparse
import hashlib
import json
import random
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

KST = timezone(timedelta(hours=9), name="KST")


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _timestamp(anchor: date, strategy: dict[str, Any], index: int, interval: int) -> datetime:
    profile = strategy["time_profile"]
    if profile == "OVERNIGHT_NEXT_TRADING_DAY":
        base = datetime.combine(anchor, time(15, 0), tzinfo=KST)
        offsets = (0, 1, 5, 1080, 1439, 1440)
    elif profile == "WEEKLY":
        base = datetime.combine(anchor, time(9, 0), tzinfo=KST)
        offsets = (0, 5, 10, 15, 20, 25)
    elif profile == "MONTHLY":
        base = datetime.combine(anchor, time(9, 0), tzinfo=KST)
        offsets = (0, 60, 1440, 1500, 2880, 2940)
    elif profile == "INTRADAY_0900_1510":
        base = datetime.combine(anchor, time(9, 0), tzinfo=KST)
        offsets = (0, 5, 10, 30, 360, 370)
    elif profile == "INTRADAY_GAP":
        base = datetime.combine(anchor, time(9, 0), tzinfo=KST)
        offsets = (0, 1, 5, 10, 30, 60)
    else:
        base = datetime.combine(anchor, time(9, 0), tzinfo=KST)
        offsets = tuple(i * interval for i in range(6))
    return base + timedelta(minutes=offsets[index])


def build_rows(config: dict[str, Any]) -> list[dict[str, Any]]:
    if config.get("classification") != "ASSUMED_SYNTHETIC":
        raise ValueError("SYNTHETIC_CLASSIFICATION_REQUIRED")
    seed = int(config["seed"])
    rng = random.Random(seed)
    anchor = date.fromisoformat(config["anchor_date"])
    rows: list[dict[str, Any]] = []
    for strategy in config["strategies"]:
        strategy_id = strategy["strategy_id"]
        for index, phase in enumerate(config["event_phases"]):
            market = {key: values[index] for key, values in config["market_path"].items()}
            # Seeded micro-variation makes reproducibility testable without changing the
            # declared scenario trajectory or implying calibrated market noise.
            market["quote_spread"] = round(0.10 + rng.random() * 0.02, 6)
            market["trade_count_delta"] = int(market["volume"] * (0.08 + rng.random() * 0.04))
            timestamp = _timestamp(anchor, strategy, index, int(config["event_interval_minutes"]))
            row = {
                "classification": "ASSUMED_SYNTHETIC",
                "scenario_id": f"A23_STAGE8_{strategy['name']}_TEMPORAL_V1",
                "strategy_id": strategy_id,
                "strategy_name": strategy["name"],
                "seed": seed,
                "generator_version": config["generator_version"],
                "event_id": f"{strategy['name']}-T{index + 1}",
                "event_index": index + 1,
                "phase": phase,
                "event_time": timestamp.isoformat(),
                "timezone": "Asia/Seoul",
                "market": market,
                "strategy_focus": strategy["focus"],
                "policy_reference": strategy.get("policy_reference"),
                "gate_note": strategy["gate"],
            }
            row["row_sha256"] = hashlib.sha256(_canonical(row)).hexdigest()
            rows.append(row)
    return rows


def generate(config_path: Path, output_path: Path) -> dict[str, Any]:
    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    rows = build_rows(config)
    payload = {
        "classification": "ASSUMED_SYNTHETIC",
        "schema_version": config["schema_version"],
        "generator_version": config["generator_version"],
        "seed": int(config["seed"]),
        "row_count": len(rows),
        "strategy_count": len(config["strategies"]),
        "rows": rows,
    }
    payload["dataset_sha256"] = hashlib.sha256(_canonical(payload)).hexdigest()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate deterministic A23 Stage 8 temporal synthetic market inputs.")
    parser.add_argument("--config", type=Path, default=Path("config/synthetic/a23_stage8_temporal_strategy_scenarios_v1.json"))
    parser.add_argument("--output", type=Path, default=Path("reports/evidence/A23/stage8_20261222/temporal_market_data.json"))
    args = parser.parse_args()
    payload = generate(args.config, args.output)
    print(json.dumps({k: payload[k] for k in ("classification", "seed", "strategy_count", "row_count", "dataset_sha256")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
