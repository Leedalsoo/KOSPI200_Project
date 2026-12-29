from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path

import pytest

from environments.high_speed.a23_s8_common_market_evidence import (
    build_a23_s8_common_market_evidence,
)
from tests.environments.high_speed.a23_s8_common_market_fixtures import (
    create_s8_common_base_fixture,
)


def test_s8_common_market_evidence_binds_monthly_quotes_and_identity_pairs(tmp_path: Path):
    base, profile_source, _ = create_s8_common_base_fixture(tmp_path)
    output = tmp_path / "data" / "s8_common"
    result = build_a23_s8_common_market_evidence(
        base_dataset=base,
        output_dataset=output,
        risk_profile_source=profile_source,
        repo_root=tmp_path,
    )

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    evidence = output / "s8_monthly_option_quote_evidence.jsonl"
    profile = json.loads((output / "risk_profile.json").read_text(encoding="utf-8"))

    assert result["rows"] == 8
    assert result["identities"] == 8
    assert result["monthly_expiries"] == ["20261112", "20261210"]
    assert result["pair_centers"] == {
        "20261112": ["515.0"],
        "20261210": ["515.0"],
    }
    assert manifest["source_manifest_sha256"] == sha256(
        (base / "manifest.json").read_bytes()
    ).hexdigest()
    assert manifest["source_dataset_sha256"] == result["base_dataset_sha256"]
    assert manifest["fee_model_status"] == "NOT_CONFIGURED"
    policy = manifest["strategy_policy_inputs"]
    assert policy["strategy8_min_entry_dte_trading_days"] == 10
    assert policy["strategy8_order_timeout_seconds"] == 600
    assert policy["strategy8_retry_timeout_reason"] == "TIMEOUT_10M"
    assert policy["strategy8_retry_terminal_status_required"] == "CANCELLED"
    assert policy["strategy8_max_retries_per_leg"] == 3
    assert policy["strategy8_retry_window_includes_submission_day"] is True
    assert policy["strategy8_retry_cutoff_time_kst"] == "15:00:00"
    assert "strategy8_retry_interval_minutes" not in policy
    assert manifest["retry_calendar_policy"]["policy_source"] == "No.1397"
    assert manifest["trading_calendar"]["authoritative"] is False
    assert manifest["runtime_eligible"] is False
    assert manifest["production_runtime_eligible"] is False
    assert manifest["identity_source_status"] == "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
    assert sha256(evidence.read_bytes()).hexdigest() == manifest["dataset_sha256"]
    assert profile["profiles"]["track8_monthly_strangle"]["dataset_manifest"] == (
        "data/s8_common/manifest.json"
    )
    assert result["manifest_sha256"] == sha256(
        (output / "manifest.json").read_bytes()
    ).hexdigest()

    with pytest.raises(FileExistsError):
        build_a23_s8_common_market_evidence(
            base_dataset=base,
            output_dataset=output,
            risk_profile_source=profile_source,
            repo_root=tmp_path,
        )