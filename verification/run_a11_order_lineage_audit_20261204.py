from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests.application.composition.validation_only_lineage_audit import (  # noqa: E402
    lineage_mismatches,
)

RUN_ID = "A11-SYNTHETIC-LINEAGE-AUDIT-20261204"
STRATEGY_ID = "track6_daily_tail_insurance"


def build_sample() -> dict[str, Any]:
    groups = tuple((f"{RUN_ID}-GROUP-{index:02d}", STRATEGY_ID) for index in range(1, 11))
    executions = []
    fees = []
    positions = []
    reservations = []
    risk_audits = []
    for group_id, _strategy in groups:
        reservations.append((group_id,))
        risk_audits.append((RUN_ID, group_id))
        for leg_id in ("put", "call"):
            sequence = len(executions) + 1
            client_order_id = f"{group_id}-{leg_id}"
            execution_id = f"{RUN_ID}-EXEC-{sequence:03d}"
            instrument_id = f"SYNTHETIC_CONTRACT:A11-S6-{sequence:03d}"
            expiry = "20261231"
            executions.append((STRATEGY_ID, group_id, leg_id, client_order_id,
                               execution_id, instrument_id, expiry))
            fees.append((RUN_ID, STRATEGY_ID, group_id, leg_id, client_order_id,
                         execution_id, instrument_id))
            positions.append((RUN_ID, STRATEGY_ID, group_id, leg_id, client_order_id,
                              execution_id, instrument_id, expiry))
    mismatches = lineage_mismatches(
        expected_run_id=RUN_ID,
        expected_strategy_id=STRATEGY_ID,
        group_records=groups,
        pending_records=(),
        position_records=tuple(positions),
        fee_records=tuple(fees),
        execution_records=tuple(executions),
        reservation_records=tuple(reservations),
        risk_audit_records=tuple(risk_audits),
    )
    report = {
        "schema": "a11-synthetic-order-lineage-audit-v1",
        "validation_only": True,
        "provenance": "SYNTHETIC_TEST_DRIVER",
        "run_id": RUN_ID,
        "strategy_id": STRATEGY_ID,
        "group_count": len(groups),
        "execution_count": len(executions),
        "fee_projection_count": len(fees),
        "position_projection_count": len(positions),
        "risk_audit_group_count": len(risk_audits),
        "pending_order_count": 0,
        "lineage_mismatches": list(mismatches),
        "secret_field_scan": "PASS",
        "live_or_broker_data": False,
        "orders_submitted": False,
    }
    serialized = json.dumps(report, ensure_ascii=False, sort_keys=True)
    secret_markers = ("api_key", "appsecret", "access_token", "authorization", "password", "client_secret", "bearer ")
    if any(marker in serialized.lower() for marker in secret_markers):
        raise ValueError("A11_SECRET_MARKER_FOUND_IN_AUDIT_OUTPUT")
    if mismatches or len(executions) != 20:
        raise ValueError("A11_ORDER_LINEAGE_AUDIT_FAILED")
    return report


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    report = build_sample()
    output = root / "reports/synth/A11_S6_S9_20_ORDER_LINEAGE_AUDIT_20261204.json"
    if output.exists():
        raise FileExistsError("A11_AUDIT_REPORT_EXISTS_REFUSE_OVERWRITE")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    import hashlib
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    sidecar = output.with_suffix(output.suffix + ".sha256")
    sidecar.write_text(f"{digest}  {output.name}\n", encoding="ascii")
    print(json.dumps({"report": str(output), "sha256": digest, **report}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
