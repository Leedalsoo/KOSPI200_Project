from decimal import Decimal
from pathlib import Path
import hashlib
import json

import pytest

from verification.a23_stage4_broker_execution_simulator import (
    STRATEGY_FAMILIES,
    build_stage4_matrix,
    classify_feed_capability,
    simulate_queue_fill,
    simulate_stage4_suite,
    simulate_strategy_case,
    write_stage4_suite,
)


def test_stage4_matrix_is_three_scenarios_by_nine_strategies_and_provenanced(tmp_path):
    matrix = build_stage4_matrix(tmp_path, seed=20261222)
    assert len(matrix) == 27
    assert {row["scenario_name"] for row in matrix} == {"optimistic", "baseline", "stress"}
    assert {row["strategy_id"] for row in matrix} == set(STRATEGY_FAMILIES)
    assert all(row["provenance"] == "ASSUMED_SYNTHETIC" for row in matrix)
    assert all(row["seed"] == 20261222 for row in matrix)
    assert all(row["sha256"] for row in matrix)
    for row in matrix:
        material = {key: value for key, value in row.items() if key != "sha256"}
        encoded = json.dumps(material, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        assert row["sha256"] == hashlib.sha256(encoded).hexdigest()
    assert all(row["runtime_eligible"] is False and row["orders_allowed"] is False for row in matrix)


@pytest.mark.parametrize("scenario", ["optimistic", "baseline", "stress"])
@pytest.mark.parametrize("strategy", STRATEGY_FAMILIES)
def test_logical_two_contract_parent_uses_one_lot_children_and_reconciles(strategy, scenario, tmp_path):
    result = simulate_strategy_case(tmp_path, scenario, strategy, seed=20261222)
    assert result["provenance"] == "ASSUMED_SYNTHETIC"
    assert result["parent_quantity"] == 2
    assert all(child["quantity"] == 1 for child in result["children"])
    assert result["filled_quantity"] + result["remaining_quantity"] == 2
    assert result["duplicate_fill_notifications_ignored"] == result["filled_quantity"]
    assert result["all_ids_synthetic"] is True
    assert result["live_or_real_evidence"] is False


def test_partial_parent_fill_is_not_misreported_as_complete():
    result = simulate_strategy_case(None, "optimistic", "S1", seed=20261222, case="partial_parent")
    assert result["filled_quantity"] == 1
    assert result["remaining_quantity"] == 1
    assert result["parent_status"] == "PARTIALLY_FILLED"


def test_rejection_preserves_zero_fill_and_full_residual():
    result = simulate_strategy_case(None, "optimistic", "S1", seed=20261222, case="reject")
    assert result["filled_quantity"] == 0
    assert result["remaining_quantity"] == 2
    assert result["parent_status"] == "REJECTED"


def test_depth_zero_blocks_fill_and_never_uses_midpoint():
    result = simulate_strategy_case(None, "stress", "S1", seed=20261222, case="depth")
    assert result["filled_quantity"] == 0
    assert result["fill_price_basis"] == "ASK_FOR_BUY_BID_FOR_SELL"
    assert result["depth_blocked"] is True


def test_out_of_order_duplicate_delivery_is_idempotent_and_disconnect_fails_closed():
    result = simulate_strategy_case(None, "baseline", "S1", seed=20261222, case="recovery")
    assert result["event_time_order_valid"] is True
    assert result["duplicate_fill_notifications_ignored"] == result["filled_quantity"]
    assert result["disconnect_entry_blocked"] is True
    assert result["blind_retry_count"] == 0


def test_feed_capabilities_are_environment_and_channel_specific():
    assert classify_feed_capability("VTS", "H0IOCNT0") == "UNSUPPORTED_BY_PUBLIC_SAMPLE"
    assert classify_feed_capability("VTS", "H0IOASP0") == "UNSUPPORTED_BY_PUBLIC_SAMPLE"
    assert classify_feed_capability("VTS", "H0IFCNI0") == "MOCK_ORDER_FILL_NOTICE_ONLY"
    assert classify_feed_capability("LIVE", "H0IOCNT0") == "LIVE_ONLY_PUBLIC_SAMPLE_NOT_ACCOUNT_VERIFIED"
    assert classify_feed_capability("UNKNOWN", "H0IOCNT0") == "BLOCKED_ENVIRONMENT_UNKNOWN"


def test_cost_and_margin_assumptions_are_relative_only_and_do_not_mutate_limits(tmp_path):
    matrix = build_stage4_matrix(tmp_path, seed=20261222)
    optimistic = next(x for x in matrix if x["scenario_name"] == "optimistic")
    baseline = next(x for x in matrix if x["scenario_name"] == "baseline")
    stress = next(x for x in matrix if x["scenario_name"] == "stress")
    assert Decimal(str(optimistic["fee_multiplier"])) < Decimal(str(baseline["fee_multiplier"])) < Decimal(str(stress["fee_multiplier"]))
    assert optimistic["margin_multiplier"] < baseline["margin_multiplier"] < stress["margin_multiplier"]
    assert all(x["max_order_qty"] == 1 and x["global_margin_cap"] == 0.5 for x in matrix)
    assert all(x["validation_capital_krw"] in (50000000, 25000000) for x in matrix)
    assert all(x["synthetic_pnl_is_performance_evidence"] is False for x in matrix)


def test_each_synthetic_child_and_event_has_complete_provenance_and_hash():
    result = simulate_strategy_case(None, "optimistic", "S1", seed=20261222)
    for row in [*result["children"], *result["events"]]:
        assert row["provenance"] == "ASSUMED_SYNTHETIC"
        assert row["scenario_name"] == "optimistic"
        assert row["seed"] == 20261222
        assert row["generator_version"] == "A23_SYNTHETIC_GENERATOR_V1"
        material = {key: value for key, value in row.items() if key != "sha256"}
        encoded = json.dumps(material, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        assert row["sha256"] == hashlib.sha256(encoded).hexdigest()


def test_queue_ahead_volume_is_consumed_before_fill():
    first = simulate_queue_fill(queue_ahead=1, traded_volume=1, remaining_quantity=1)
    assert first == {"queue_ahead_remaining": 0, "filled_quantity": 0, "remaining_quantity": 1}
    second = simulate_queue_fill(queue_ahead=first["queue_ahead_remaining"], traded_volume=1, remaining_quantity=first["remaining_quantity"])
    assert second == {"queue_ahead_remaining": 0, "filled_quantity": 1, "remaining_quantity": 0}


def test_recovery_marks_delivery_out_of_order_but_event_time_replay_ordered():
    result = simulate_strategy_case(None, "baseline", "S1", seed=20261222, case="recovery")
    assert result["source_event_order_monotonic"] is False
    assert result["event_time_order_valid"] is True
    assert {event["event_type"] for event in result["events"]} >= {"WS_DISCONNECT", "WS_RECONNECT", "OUT_OF_ORDER_EVENT"}
    assert result["identity_reconciled"] is True
    assert result["parent_child_quantity_reconciled"] is True


def test_full_stage4_suite_covers_135_strategy_scenario_case_rows(tmp_path):
    rows = simulate_stage4_suite(tmp_path, seed=20261222)
    assert len(rows) == 135
    assert {row["scenario_name"] for row in rows} == {"optimistic", "baseline", "stress"}
    assert {row["strategy_id"] for row in rows} == set(STRATEGY_FAMILIES)
    assert {row["case_name"] for row in rows} == {"matrix", "partial_parent", "reject", "depth", "recovery"}


def test_writer_creates_valid_jsonl_and_manifest_without_overwrite(tmp_path):
    synthetic_config = tmp_path / "config" / "synthetic"
    synthetic_config.mkdir(parents=True)
    source_config = Path(__file__).resolve().parents[2] / "config" / "synthetic" / "a23_synthetic_scenarios_v1.json"
    (synthetic_config / source_config.name).write_bytes(source_config.read_bytes())
    data, manifest_path, manifest = write_stage4_suite(tmp_path, seed=20261222)
    raw = data.read_bytes()
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
    loaded_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert len(rows) == 135
    assert manifest["row_count"] == 135
    assert loaded_manifest["dataset_sha256"] == hashlib.sha256(raw).hexdigest()
    assert loaded_manifest["provenance"] == "ASSUMED_SYNTHETIC"
    with pytest.raises(FileExistsError):
        write_stage4_suite(tmp_path, seed=20261222)
