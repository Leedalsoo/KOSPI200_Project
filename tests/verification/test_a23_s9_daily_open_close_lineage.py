from pathlib import Path
from copy import deepcopy
import json

import pytest

from verification.a23_s9_daily_open_close_lineage import (
    CONFIG_RELATIVE,
    PROVENANCE,
    config_sha256,
    evaluate_open_close_scenario,
    load_lineage_config,
    validate_lineage_config,
)

ROOT = Path(__file__).resolve().parents[2]


def test_s9_open_close_lineage_is_synthetic_and_traceable():
    document = load_lineage_config(ROOT)
    assert document["provenance"] == PROVENANCE
    assert document["seed"] == 20261222
    assert document["official_values_available"] is False
    assert document["runtime_eligible"] is False
    assert document["orders_allowed"] is False
    assert len(document["scenarios"]) == 2
    for scenario in document["scenarios"]:
        for field in ("previous_close", "next_session_open"):
            value = scenario[field]
            assert value["provenance"] == PROVENANCE
            assert value["source_artifact"]
            assert len(value["source_artifact_sha256"]) == 64
            assert len(value["source_dataset_sha256"]) == 64
            assert value["event_time"].endswith("+09:00")
        assert scenario["provenance"] == PROVENANCE
        assert scenario["seed"] == document["seed"]
        assert scenario["generator_version"] == "A23_SYNTHETIC_GENERATOR_V1"
        assert len(scenario["sha256"]) == 64


def test_gap_up_branch_uses_absolute_opening_move():
    result = evaluate_open_close_scenario(load_lineage_config(ROOT), "gap_up_close_insurance")
    assert result["opening_move"] == "0.012"
    assert result["action"] == "CLOSE_INSURANCE"
    assert result["provenance"] == PROVENANCE
    assert result["seed"] == "20261222"
    assert result["generator_version"] == "A23_SYNTHETIC_GENERATOR_V1"
    assert len(result["result_sha256"]) == 64


def test_small_gap_branch_uses_stop_loss():
    result = evaluate_open_close_scenario(load_lineage_config(ROOT), "small_gap_stop_loss")
    assert result["opening_move"] == "0.005"
    assert result["action"] == "STOP_LOSS"


def test_unknown_or_duplicate_scenario_is_rejected():
    document = load_lineage_config(ROOT)
    with pytest.raises(ValueError, match="A23_S9_SCENARIO_MISSING_OR_DUPLICATED"):
        evaluate_open_close_scenario(document, "missing")
    duplicated = deepcopy(document)
    duplicated["scenarios"].append(deepcopy(duplicated["scenarios"][0]))
    with pytest.raises(ValueError, match="A23_S9_SCENARIO_MISSING_OR_DUPLICATED"):
        evaluate_open_close_scenario(duplicated, "gap_up_close_insurance")


def test_non_synthetic_or_missing_official_boundary_is_rejected():
    document = load_lineage_config(ROOT)
    bad = deepcopy(document)
    bad["scenarios"][0]["previous_close"]["provenance"] = "OFFICIAL"
    with pytest.raises(ValueError, match="A23_S9_PREVIOUS_CLOSE_PROVENANCE_INVALID"):
        evaluate_open_close_scenario(bad, "gap_up_close_insurance")
    bad_config = deepcopy(document)
    bad_config["official_values_available"] = True
    with pytest.raises(ValueError, match="A23_S9_OFFICIAL_VALUES_MUST_REMAIN_UNAVAILABLE"):
        validate_lineage_config(bad_config)
    bad_config = deepcopy(document)
    bad_config["orders_allowed"] = True
    with pytest.raises(ValueError, match="A23_S9_SYNTHETIC_INPUT_MUST_NOT_ENABLE_RUNTIME_OR_ORDERS"):
        validate_lineage_config(bad_config)


def test_naive_event_time_is_rejected():
    document = load_lineage_config(ROOT)
    bad = deepcopy(document)
    bad["scenarios"][0]["previous_close"]["event_time"] = "2026-11-06T15:45:00"
    with pytest.raises(ValueError, match="A23_S9_PREVIOUS_CLOSE_EVENT_TIME_MUST_BE_TIMEZONE_AWARE"):
        evaluate_open_close_scenario(bad, "gap_up_close_insurance")


def test_nonpositive_values_and_invalid_hashes_are_rejected():
    document = load_lineage_config(ROOT)
    bad = deepcopy(document)
    bad["scenarios"][0]["next_session_open"]["value"] = "0"
    with pytest.raises(ValueError, match="A23_S9_NEXT_SESSION_OPEN_VALUE_INVALID"):
        evaluate_open_close_scenario(bad, "gap_up_close_insurance")
    bad = deepcopy(document)
    bad["scenarios"][0]["previous_close"]["source_dataset_sha256"] = "not-a-hash"
    with pytest.raises(ValueError, match="A23_S9_PREVIOUS_CLOSE_SOURCE_DATASET_SHA256_INVALID"):
        evaluate_open_close_scenario(bad, "gap_up_close_insurance")


def test_config_hash_is_stable_and_uses_exact_file_bytes():
    first = config_sha256(ROOT)
    second = config_sha256(ROOT)
    assert first == second
    assert first == __import__("hashlib").sha256((ROOT / CONFIG_RELATIVE).read_bytes()).hexdigest()