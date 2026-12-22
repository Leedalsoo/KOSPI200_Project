from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
USER = ROOT / "config" / "USER_PARAMETERS.yaml"
SCHEMA = ROOT / "config" / "user_parameters.schema.yaml"


def load_module(name: str, relpath: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relpath)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_schema_and_user_file_have_exact_key_coverage():
    validator = load_module("a18_validator", "scripts/validate_user_parameters.py")
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    assert validator.leaf_paths(user) == set(schema["parameters"]) | {"수정_불필요_참고.항목"}
    assert len(schema["parameters"]) == schema["editable_parameter_count"]


def test_every_editable_parameter_has_all_six_korean_comment_labels():
    text = USER.read_text(encoding="utf-8")
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    for tag in ("[의미]", "[올리면]", "[내리면]", "[단위/범위]", "[출처]", "[연결]"):
        assert text.count(tag) == len(schema["parameters"]), tag


def test_all_editable_parameters_have_machine_readable_type_unit_and_bounds():
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    for name, spec in schema["parameters"].items():
        assert spec.get("type"), name
        assert "unit" in spec, name
        assert "minimum" in spec and "maximum" in spec, name
        assert spec.get("item_ids"), name


def test_current_user_file_validates():
    env = dict(os.environ, PYTHONUTF8="1")
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_user_parameters.py")],
        cwd=ROOT, env=env, capture_output=True,
    )
    assert result.returncode == 0, result.stdout.decode("utf-8", "replace") + result.stderr.decode("utf-8", "replace")


def test_risk_monotonicity_accepts_baseline_and_rejects_violation():
    validator = load_module("a18_validator_risk", "scripts/validate_user_parameters.py")
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    risk = user["공통_계좌_위험"]
    assert validator.risk_chain_ok(risk)
    invalid = dict(risk)
    invalid["concurrent_total_risk_ratio"] = 0.001
    assert not validator.risk_chain_ok(invalid)


def test_strategy_dependencies_accept_baseline_and_reject_invalid_threshold_order():
    validator = load_module("a18_validator_dependencies", "scripts/validate_user_parameters.py")
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    assert validator.strategy_constraints_ok(user)
    invalid = yaml.safe_load(USER.read_text(encoding="utf-8"))
    invalid["S3"]["z_exit_threshold"] = 2.5
    assert not validator.strategy_constraints_ok(invalid)


def test_safety_switches_are_not_user_editable():
    validator = load_module("a18_validator_safety", "scripts/validate_user_parameters.py")
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    forbidden = {
        "live_api_enabled", "real_vts_api_enabled", "order_submission_enabled",
        "execution_enabled", "orders_allowed", "allow_live_orders", "kis_api_allowed",
        "real_vts_allowed", "live_enabled", "runtime_enabled",
        "production_runtime_enabled", "shared_runtime_enabled", "runtime_eligible",
        "production_runtime_eligible", "enabled", "operational_config_mutated",
        "fail_closed_on_missing_identity_quote_or_risk_calculation",
    }
    assert not (set(k.lower() for k in validator.walk_keys(user)) & forbidden)


def test_account_capital_is_null_and_fail_closed():
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    assert user["공통_계좌_위험"]["계좌자본_원"] is None
    assert user["공통_계좌_위험"]["pair_max_loss_ratio"] == 0.005


def test_c_reference_is_immutable_and_matches_schema():
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    rows = user["수정_불필요_참고"]["항목"]
    assert len(rows) == len(schema["c_reference"])
    by_id = {row["id"]: row for row in rows}
    assert len(by_id) == len(rows)
    for ref in schema["c_reference"]:
        row = by_id[ref["id"]]
        assert row["value"] == ref["value"]
        assert set(row) == {"id", "value", "unit", "source"}


def test_s5_approved_synthetic_entry_quantity_matches_fixed_code_baseline():
    import ast

    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    spec = schema["parameters"]["S5.ENTRY_QUANTITY__code"]
    assert user["S5"]["ENTRY_QUANTITY__code"] == 1
    assert spec["baseline_value"] == 1
    assert spec["sync_mode"] == "blocked"
    source = (ROOT / "core" / "strategy" / "track5_gap_divergence.py").read_text(encoding="utf-8")
    module = ast.parse(source)
    strategy = next(node for node in module.body if isinstance(node, ast.ClassDef) and node.name == "Track5GapDivergence")
    quantity = next(node.value for node in strategy.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ENTRY_QUANTITY" for t in node.targets))
    assert isinstance(quantity, ast.Constant) and quantity.value == 1
    assert spec["t4_status"] == "BLOCKED_BEHAVIOR_CHANGE"
    assert "synthetic validation only" in spec["t4_evidence"]


def test_initial_sync_dry_run_reports_zero_diff_without_source_mutation():
    env = dict(os.environ, PYTHONUTF8="1")
    manifest = ROOT / "config" / "strategies" / "strategy-manifest.v1.json"
    before = hashlib.sha256(manifest.read_bytes()).hexdigest()
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "sync_user_parameters.py"), "--dry-run"],
        cwd=ROOT, env=env, capture_output=True,
    )
    after = hashlib.sha256(manifest.read_bytes()).hexdigest()
    output = result.stdout.decode("utf-8", "replace") + result.stderr.decode("utf-8", "replace")
    assert result.returncode == 0, output
    assert "sync diff=0" in output
    assert before == after


def test_json_value_replacement_preserves_structure_and_other_strategy_values():
    sync = load_module("a18_sync_json", "scripts/sync_user_parameters.py")
    source = '{\n  "strategies": [\n    {"strategy_id": "S1", "parameters": {"X": "2.5"}},\n    {"strategy_id": "S2", "parameters": {"X": "9.0"}}\n  ]\n}\n'
    updated = sync.replace_text_value(
        "sample.json", source, "strategies.S1.parameters.X", "3.0"
    )
    data = json.loads(updated)
    assert data["strategies"][0]["parameters"]["X"] == "3.0"
    assert data["strategies"][1]["parameters"]["X"] == "9.0"
    assert '"strategy_id": "S2"' in updated


def test_yaml_value_replacement_preserves_comment_and_indentation():
    sync = load_module("a18_sync_yaml", "scripts/sync_user_parameters.py")
    source = "root:\n  child: 2.5  # keep this comment\n"
    updated = sync.replace_text_value("sample.yaml", source, "root.child", 3.5)
    assert updated == "root:\n  child: 3.5  # keep this comment\n"


def test_sync_modes_block_unverified_runtime_paths_and_keep_capital_local_only():
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    assert schema["parameters"]["S1.SHORT_STEP_POINTS"]["sync_mode"] == "mapped"
    assert schema["parameters"]["S9.ENTRY_TIME"]["sync_mode"] == "blocked"
    assert schema["parameters"]["S6.insurance_qty"]["sync_mode"] == "mapped"
    assert schema["parameters"]["S6.insurance_qty"]["runtime_configurable"] is True
    assert schema["parameters"]["공통_계좌_위험.계좌자본_원"]["sync_mode"] == "local_only"
    assert schema["parameters"]["공통_계좌_위험.pair_max_loss_ratio"]["sync_mode"] == "local_only"


def test_schema_marks_hardcoded_and_operational_risk_paths_as_blocked():
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    entries = list(schema["parameters"].values())
    hardcoded = [entry for entry in entries if entry.get("hardcoded_locations")]
    assert len(hardcoded) == schema["t4_hardcoded_total_parameters"] == 131
    assert schema["t4_hardcoded_complete_count"] == 48
    assert schema["t4_hardcoded_blocked_count"] == 81
    assert sum(entry.get("t4_status") == "COMPLETED_EXISTING_MANIFEST_INJECTION" for entry in hardcoded) == 48
    assert sum(entry.get("t4_status") == "BLOCKED_BEHAVIOR_CHANGE" for entry in hardcoded) == 81
    assert all(entry.get("t4_status") in {"COMPLETED_EXISTING_MANIFEST_INJECTION", "BLOCKED_BEHAVIOR_CHANGE", "CONNECTED", "COMPLETED_A23_RUNTIME_MAPPING"} for entry in hardcoded)
    assert any(entry.get("blocked_targets") for entry in entries)
    for entry in entries:
        for target in entry.get("targets", []):
            assert target["path"] == "config/strategies/strategy-manifest.v1.json" or target["path"].startswith("config/validation_only/")


def test_a19_safe_manifest_injection_candidates_match_user_baselines():
    user = yaml.safe_load(USER.read_text(encoding="utf-8"))
    schema = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    candidates = (
        "S3.max_holding_ticks",
        "S3.min_required_profit",
        "S3.z_entry_threshold",
        "S3.z_exit_threshold",
        "S3.z_stop_loss_threshold",
        "S4.equity_threshold",
        "S5.z_threshold",
        "S6.insurance_qty",
    )
    for path in candidates:
        spec = schema["parameters"][path]
        assert spec["runtime_configurable"] is True
        assert spec["sync_mode"] == "mapped"
        assert spec["targets"]
        value = user[path.split(".")[0]][path.split(".")[1]]
        assert value == spec["baseline_value"]

    from core.strategy.standard_registry import (
        STANDARD_STRATEGY_TYPE_BY_ID,
        build_standard_strategy_registry,
    )

    registry = build_standard_strategy_registry()

    def strategy(strategy_id: str):
        strategy_type = STANDARD_STRATEGY_TYPE_BY_ID[strategy_id]
        return registry.get(strategy_id, strategy_type.version)

    s3 = strategy("Strategy_3_StatArb")
    assert s3.max_holding_ticks == 300
    assert s3.min_required_profit == 15000
    assert s3.z_entry_threshold == 2.0
    assert s3.z_exit_threshold == 0.2
    assert s3.z_stop_loss_threshold == 3.5
    assert s3.enabled is False

    s4 = strategy("track4_gamma_scalping")
    assert str(s4.equity_threshold) == "0"
    assert s4.enabled is False

    s5 = strategy("track5_gap_divergence")
    assert str(s5.z_threshold) == "1.5"
    assert s5.CURRENT_EXECUTION_POLICY_APPROVED is False

    s6 = strategy("track6_daily_tail_insurance")
    assert s6.insurance_qty == 1

    s7 = strategy("track7_volatility_skew_weekly_insurance")
    assert s7.insurance_qty == 1
    assert s7.runtime_config_verified is False
    assert schema["parameters"]["S7.INSURANCE_QTY"]["runtime_configurable"] is False
    assert schema["parameters"]["S7.INSURANCE_QTY"]["sync_mode"] == "blocked"
