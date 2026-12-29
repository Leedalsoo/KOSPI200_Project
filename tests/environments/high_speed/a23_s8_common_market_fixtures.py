from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
RISK_PROFILE_SOURCE = REPO_ROOT / "config/validation_only/q25_s8_v3/normal/risk_profile.json"


def create_s8_common_base_fixture(root: Path) -> tuple[Path, Path, dict[str, str]]:
    base = root / "data" / "base"
    base.mkdir(parents=True)
    rows: list[dict[str, Any]] = []
    identities: dict[str, str] = {}
    contracts = (
        ("20261112", "202611", "CALL", "515"),
        ("20261112", "202611", "PUT", "515"),
        ("20261112", "202611", "PUT", "500"),
        ("20261112", "202611", "CALL", "530"),
        ("20261210", "202612", "CALL", "515"),
        ("20261210", "202612", "PUT", "515"),
        ("20261210", "202612", "PUT", "500"),
        ("20261210", "202612", "CALL", "530"),
    )
    for index, (expiry, month, option_type, strike) in enumerate(contracts):
        instrument_id = f"SYNTHETIC_CONTRACT:test-s8-{index:02d}"
        identities[f"{expiry}:{option_type}:{strike}"] = instrument_id
        rows.append({
            "event_id": f"event-{index:02d}",
            "source": "SYNTHETIC:DERIVED_SCENARIO",
            "provenance": "DERIVED_SCENARIO",
            "synthetic": True,
            "validation_only": True,
            "tick": {
                "timestamp": "2026-10-01T09:00:00+09:00",
                "instrument_id": instrument_id,
                "expiry": expiry,
                "option_type": option_type,
                "strike_price": float(strike),
                "contract_multiplier": 250000.0,
                "bid_price": 1.0,
                "ask_price": 1.1,
                "last_price": 1.05,
                "underlying_price": 515.0,
                "implied_volatility": 0.2,
                "contract_class": "monthly",
                "instrument_identity_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
            },
            "scenario_metadata": {
                "product_series": f"monthly:{month}",
                "instrument_family": "STANDARD",
            },
        })
    raw = (
        "\n".join(json.dumps(row, separators=(",", ":")) for row in rows) + "\n"
    ).encode("utf-8")
    data_path = base / "20261001.jsonl"
    data_path.write_bytes(raw)
    manifest = {
        "schema": "reference-canonical-market-tick-v1",
        "schema_version": "a23-portfolio-common-market-v1",
        "scenario_id": "TEST_A23_COMMON_BASE",
        "validation_only": True,
        "production_runtime_eligible": False,
        "source_runtime_use_prohibited": True,
        "identity_source_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "identity_policy": "SYNTHETIC_ONLY",
        "date_start": "20261001",
        "monthly_expiries": {"202611": "20261112", "202612": "20261210"},
        "rows": len(rows),
        "pricing_assumptions": {"model": "BLACK_SCHOLES", "rate": 0, "dividend": 0},
        "trading_calendar": {
            "calendar_id": "TEST_A23_S8_VALIDATION_CALENDAR",
            "source_type": "SYNTHETIC",
            "authoritative": False,
            "timezone": "Asia/Seoul",
            "trading_days": ["20261001", "20261002", "20261005"],
        },
        "output_files": [{
            "path": data_path.name,
            "rows": len(rows),
            "bytes": len(raw),
            "sha256": sha256(raw).hexdigest(),
        }],
    }
    (base / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return base, RISK_PROFILE_SOURCE, identities