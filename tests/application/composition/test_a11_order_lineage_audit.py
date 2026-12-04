from __future__ import annotations

from verification.run_a11_order_lineage_audit_20261204 import build_sample


def test_a11_twenty_synthetic_order_lineages_reconstruct_without_secret_fields():
    report = build_sample()
    assert report["validation_only"] is True
    assert report["live_or_broker_data"] is False
    assert report["orders_submitted"] is False
    assert report["execution_count"] == 20
    assert report["fee_projection_count"] == 20
    assert report["position_projection_count"] == 20
    assert report["lineage_mismatches"] == []
    assert report["secret_field_scan"] == "PASS"
