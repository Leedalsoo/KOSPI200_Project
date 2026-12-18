from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports" / "validation" / "A23_B81_PARAMETER_DISPOSITION_20261216.json"


def test_b81_membership_and_status_aggregates_reconcile() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    items = report["items"]
    assert report["a21_classification_counts"] == {"A": 2, "B": 81, "C": 0}
    assert report["b81_total"] == 81
    assert len(items) == 81
    assert len({item["id"] for item in items}) == 81
    assert Counter(item["status"] for item in items) == {"CONNECTED": 21, "FILE_ONLY": 60}
    assert report["b81_status_counts"] == {"CONNECTED": 21, "FILE_ONLY": 60}
    assert sum(report["b81_strategy_counts"].values()) == 81
    assert report["registry_parameter_counts"] == {
        "total": 220, "CONNECTED": 25, "FILE_ONLY": 195, "LOCAL_ONLY": 0
    }
    assert report["a22_reconciliation"]["a23_exact_a21_b81"] == {
        "B_total": 81, "B_connected": 21, "B_file_only": 60, "sum": 81
    }
    assert report["s6_nodeid_reconstruction"]["status"] == "UNVERIFIED"
    assert report["s6_nodeid_reconstruction"]["retry_performed"] is False


def test_every_connected_b81_item_has_directional_sensitivity_evidence() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    for item in report["items"]:
        if item["status"] == "CONNECTED":
            assert item.get("sensitivity_test"), item["id"]
            assert item.get("expected_direction"), item["id"]
        else:
            assert item.get("disposition_reason") or item.get("reason"), item["id"]
