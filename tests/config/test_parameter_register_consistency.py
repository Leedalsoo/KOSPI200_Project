from __future__ import annotations

import ast
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "config" / "parameter_register.v1.yaml"
MANIFEST = ROOT / "config" / "strategies" / "strategy-manifest.v1.json"
ASSUMPTIONS = ROOT / "config" / "validation_only" / "a13_assumptions_20261206.yaml"
SYNTHETIC_PROFILE_TEST = ROOT / "tests" / "validation_only" / "test_s3_synthetic_basis_spread_model.py"
S3_SPEC = ROOT / "docs" / "strategy_specifications" / "strategy_3_statistical_arbitrage_spec_v0.3.md"


def _register():
    return yaml.safe_load(REGISTER.read_text(encoding="utf-8"))


def _manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8-sig"))



def _resolve_config_key(document, key):
    import re

    current = document
    for name, index in re.findall(r"([^\.\[\]]+)|\[(\d+)\]", key):
        current = current[int(index)] if index else current[name]
    return current


def _normalized_source_value(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)

def test_every_manifest_parameter_is_registered_and_matches_source():
    data = _register()
    items = data["items"]
    by_source = {(item.get("source_path"), item.get("source_key")): item for item in items}
    manifest = _manifest()
    missing = []
    mismatched = []
    for strategy in manifest["strategies"]:
        sid = strategy["strategy_id"]
        for key, value in strategy.get("parameters", {}).items():
            source_key = f"strategies.{sid}.parameters.{key}"
            item = by_source.get(("config/strategies/strategy-manifest.v1.json", source_key))
            if item is None:
                missing.append(f"{sid}.{key}")
            elif str(item["current_value"]) != str(value):
                mismatched.append(f"{sid}.{key}: register={item['current_value']} manifest={value}")
    assert not missing, "UNREGISTERED_MANIFEST_PARAMETERS: " + ", ".join(missing)
    assert not mismatched, "REGISTER_MANIFEST_VALUE_MISMATCH: " + "; ".join(mismatched)

    loaded = {}
    config_mismatches = []
    missing_untracked_validation_sources = []
    for item in items:
        source_path = item.get("source_path", "")
        if source_path != "config/risk/option-hedge-risk.v1.json" and not source_path.startswith("config/validation_only/"):
            continue
        if source_path not in loaded:
            path = ROOT / source_path
            if not path.exists():
                # These generated A5 scenario profiles are intentionally local/untracked.
                # Do not copy or commit user data merely to make a clean checkout pass.
                if source_path.startswith("config/validation_only/"):
                    missing_untracked_validation_sources.append(source_path)
                    continue
                raise AssertionError(f"REGISTER_SOURCE_FILE_MISSING: {source_path}")
            loaded[source_path] = json.loads(path.read_text(encoding="utf-8-sig")) if path.suffix == ".json" else yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        actual = _normalized_source_value(_resolve_config_key(loaded[source_path], item["source_key"]))
        expected = item["current_value"]
        if actual != expected:
            config_mismatches.append(f"{source_path}:{item['source_key']}: register={expected} source={actual}")
    expected_untracked_sources = {
        "config/validation_only/q25_a5_s13_s1_scenarios/risk_profile.json",
        "config/validation_only/q25_a5_s17_s9_scenarios/risk_profile.json",
    }
    unexpected_missing_sources = set(missing_untracked_validation_sources) - expected_untracked_sources
    assert not unexpected_missing_sources, "UNEXPECTED_MISSING_VALIDATION_SOURCES: " + ", ".join(sorted(unexpected_missing_sources))
    assert not config_mismatches, "REGISTER_CONFIG_VALUE_MISMATCH: " + "; ".join(config_mismatches)
    pending = [item for item in items if item["classification"] in ("A", "B") and item["user_decision_required"]]
    assert pending and all(item.get("user_input") == "" for item in pending), "USER_DECISION_INPUT_MUST_REMAIN_BLANK"


def test_s9_user_confirmed_entry_time_is_1500_in_manifest_and_register():
    from core.strategy.track9_independent_policy import ENTRY_EVALUATION_TIME

    manifest = _manifest()
    s9 = next(item for item in manifest["strategies"] if item["strategy_id"] == "track9_event_overnight_insurance")
    manifest_time = str(s9["parameters"]["ENTRY_TIME"])
    executable_time = ENTRY_EVALUATION_TIME.strftime("%H:%M:%S")
    assert manifest_time == "15:00"
    assert executable_time == "15:00:00"
    data = _register()
    row = next(item for item in data["items"] if item["id"] == "S9-ENTRY-TIME")
    assert row["current_value"] == "15:00"
    assert row["source"] == "USER" and row["user_decision_required"] is False
    assert row["user_input"] == "15:00 KST"
    mismatch = next(item for item in data["summary"]["known_mismatches"] if item["id"] == "S9-ENTRY-TIME")
    assert mismatch["status"] == "RESOLVED_BY_USER_DECISION"
    assert "15_00" in mismatch["resolution"]


def test_s3_runtime_and_synthetic_model_scope_difference_is_explicit_open_mismatch():
    from core.strategy.track3_statistical_arbitrage import Track3StatisticalArbitrage

    runtime = Track3StatisticalArbitrage()
    assumptions = yaml.safe_load(ASSUMPTIONS.read_text(encoding="utf-8"))
    profile_test = SYNTHETIC_PROFILE_TEST.read_text(encoding="utf-8")
    spec = S3_SPEC.read_text(encoding="utf-8")
    s3 = next(item for item in _manifest()["strategies"] if item["strategy_id"] == "Strategy_3_StatArb")
    assert s3["parameters"]["z_exit_threshold"] == runtime.z_exit_threshold == 0.2
    assert s3["parameters"]["max_holding_ticks"] == runtime.max_holding_ticks == 300
    assert assumptions["strategy_specific"]["S3"]["convergence_exit_abs_z"] == 0.5
    assert assumptions["strategy_specific"]["S3"]["max_hold_minutes"] == 60
    assert "abs(z_score) <= 0.5" in profile_test and "held_minutes >= 60" in profile_test
    assert "z-exit=0.2" in spec and "max holding=300 evaluate calls" in spec
    data = _register()
    mismatch = next(item for item in data["summary"]["known_mismatches"] if item["id"] == "S3-EXIT-PROFILE-SCOPE")
    assert mismatch["status"] == "SCOPE_DIFFERENT"
    assert "No.1764" in mismatch["evidence"]



def test_s2_manifest_policy_is_injected_while_bare_class_defaults_remain_fail_closed():
    from core.strategy.definition import load_strategy_manifest
    from core.strategy.standard_registry import _instantiate_strategy
    from core.strategy.track2_asymmetric_trap import Track2AsymmetricTrap

    definition = load_strategy_manifest(MANIFEST).by_id()["track2_asymmetric_trap"]
    configured = _instantiate_strategy(Track2AsymmetricTrap, definition)
    assert str(configured.STOP_LOSS_RATIO) == "-0.30"
    assert str(configured.TRAILING_ACTIVATION_RATIO) == "0.30"
    bare = Track2AsymmetricTrap()
    assert bare.STOP_LOSS_RATIO is None
    assert bare.TRAILING_ACTIVATION_RATIO is None

    from core.strategy.track7_volatility_skew_weekly_insurance import Track7VolatilitySkewWeeklyInsurance
    s7_definition = load_strategy_manifest(MANIFEST).by_id()["track7_volatility_skew_weekly_insurance"]
    configured_s7 = _instantiate_strategy(Track7VolatilitySkewWeeklyInsurance, s7_definition)
    assert str(configured_s7.TRAILING_DRAWDOWN) == "0.10"
    assert str(Track7VolatilitySkewWeeklyInsurance().TRAILING_DRAWDOWN) == "0.10"

    from core.strategy.track3_statistical_arbitrage import Track3StatisticalArbitrage
    s3_definition = load_strategy_manifest(MANIFEST).by_id()["Strategy_3_StatArb"]
    configured_s3 = _instantiate_strategy(Track3StatisticalArbitrage, s3_definition)
    assert configured_s3.z_entry_threshold == 2.0
    assert configured_s3.z_exit_threshold == 0.2
    assert configured_s3.z_stop_loss_threshold == 3.5
    assert configured_s3.max_holding_ticks == 300
    assert configured_s3.enabled is False and s3_definition.enabled is True


def test_all_registered_hardcoded_code_defaults_match_ast_source():
    data = _register()
    failures = []
    for item in data["items"]:
        location = item.get("location", "")
        if "HARDCODED" not in location:
            continue
        relative, suffix = location.split(":", 1)
        line = int(suffix.split()[0])
        name = item["source_key"]
        source = ROOT / relative
        tree = ast.parse(source.read_text(encoding="utf-8-sig"))
        values = []
        if "HARDCODED_LITERAL" in location:
            for candidate in ast.walk(tree):
                if getattr(candidate, "lineno", None) != line:
                    continue
                if isinstance(candidate, (ast.Constant, ast.Call, ast.BinOp, ast.List, ast.Tuple, ast.UnaryOp)):
                    values.append(ast.unparse(candidate))
                    if isinstance(candidate, ast.Constant):
                        values.append(str(candidate.value))
                    if isinstance(candidate, ast.Call) and isinstance(candidate.func, ast.Name) and candidate.func.id == "Decimal" and candidate.args and isinstance(candidate.args[0], ast.Constant):
                        values.append(str(candidate.args[0].value))
        else:
            for node in ast.walk(tree):
                if getattr(node, "lineno", None) != line:
                    continue
                if isinstance(node, (ast.Assign, ast.AnnAssign)):
                    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                    if any(isinstance(target, ast.Name) and target.id == name for target in targets):
                        values.append("None" if node.value is None else ast.unparse(node.value))
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    defaults = node.args.defaults
                    args = node.args.args[-len(defaults):] if defaults else []
                    values.extend(ast.unparse(value) for arg, value in zip(args, defaults) if arg.arg == name)
        expected = str(item["current_value"])
        def numeric_form(value):
            import re
            from decimal import Decimal, InvalidOperation
            value = value.strip()
            match = re.fullmatch(r"Decimal\(['\"]([-+]?\d+(?:\.\d+)?)['\"]\)", value)
            if match:
                value = match.group(1)
            try:
                return str(Decimal(value).normalize())
            except (InvalidOperation, ValueError):
                return None
        matched = expected in values or any(numeric_form(expected) is not None and numeric_form(candidate) == numeric_form(expected) for candidate in values)
        if not matched:
            failures.append(f"{relative}:{line}:{name}: register={expected} source={values}")
    assert not failures, "HARDCODED_CODE_REGISTER_MISMATCH: " + "; ".join(failures)

def test_null_account_risk_and_fail_closed_are_preserved_read_only():
    assumptions = yaml.safe_load(ASSUMPTIONS.read_text(encoding="utf-8"))
    assert assumptions["operational_config_mutated"] is False
    assert assumptions["account_risk"]["capital_krw"] is None
    assert assumptions["account_risk"]["max_loss_krw"] is None
    assert assumptions["account_risk"]["daily_risk_krw"] is None
    assert assumptions["account_risk"]["weekly_risk_krw"] is None
    assert assumptions["account_risk"]["concurrent_risk_krw"] is None
    policy = json.loads((ROOT / "config/validation_only/A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json").read_text(encoding="utf-8"))
    assert policy["global_risk_overlay"]["account_capital_krw"] is None
    assert policy["global_risk_overlay"]["account_risk_limits_krw"] is None
    assert policy["global_risk_overlay"]["new_pairs_allowed"] == 0
    assert policy["global_risk_overlay"]["operational_config_mutated"] is False
    assert _register()["operational_config_mutated"] is False


def test_a17_delegated_decisions_cover_remaining_260_items_after_s5_approval():
    data = _register()
    pending = [item for item in data["items"] if item.get("user_decision_required")]
    allowed = {"DECIDE_NOW", "KEEP_CURRENT", "MEASURE_LATER", "NO_CONVENTION_KEEP_SPEC", "NEEDS_USER_FACT"}
    assert len(pending) == 260
    assert all(item.get("delegated_decision") in allowed for item in pending)
    assert all(item.get("user_input") == "" for item in pending)
    assert all(item.get("decision_rationale_ko") and item.get("decision_limitation_ko") for item in pending)
    assert all("adopted_value_delegated" in item for item in pending)
    counts = {name: sum(item["delegated_decision"] == name for item in pending) for name in allowed}
    assert counts == {"DECIDE_NOW": 39, "KEEP_CURRENT": 131, "MEASURE_LATER": 0, "NO_CONVENTION_KEEP_SPEC": 84, "NEEDS_USER_FACT": 6}
    assert sum(item.get("classification") == "C" for item in data["items"]) == 200
    for item in pending:
        category = item["delegated_decision"]
        if category == "NEEDS_USER_FACT":
            assert item["decision_source_label"] == "NEEDS_USER_FACT"
            assert item["current_vs_adopted"] == "UNRESOLVED_USER_FACT"
        elif item.get("adopted_value_delegated") == "UNDECIDED":
            assert category == "NO_CONVENTION_KEEP_SPEC"
            assert item["decision_source_label"] == "UNDECIDED_NO_CONVENTION"
        elif item["id"] == "S6-TIMEOUT-SPLIT":
            assert item["decision_source_label"] == "USER_DIRECT_DECISION"
            assert item["adopted_value_delegated"] == "per_order"
        else:
            assert item["decision_source_label"] == "USER_DELEGATED_QUANT_CONVENTION"


def test_s5_replacement_policy_approval_is_validation_only_and_recorded():
    items = _register()["items"]
    item = next(x for x in items if x["id"] == "S5-ENTRY-QUANTITY-TRACK5-GAP-DIVERGENCE-995")
    assert item["delegated_decision"] == "APPROVED_SYNTHETIC_VALIDATION_ONLY"
    assert item["user_decision_required"] is False
    assert item["current_vs_adopted"] == "SAME"
    assert item["adopted_value_delegated"] == 1
    assert "2026-12-23" in item["notes"]


def test_a17_delegated_risk_policy_is_monotonic_and_documentation_only():
    data = _register()
    policy = data["delegated_risk_policy"]
    ratios = [
        policy["pair_max_loss_ratio"],
        policy["concurrent_total_risk_ratio"],
        policy["daily_loss_limit_ratio"],
        policy["weekly_loss_limit_ratio"],
        policy["max_drawdown_stop_ratio"],
    ]
    assert ratios == [0.005, 0.01, 0.015, 0.03, 0.10]
    assert ratios == sorted(ratios)
    assert policy["margin_utilization_cap_ratio"] == 0.30
    assert policy["option_premium_budget_per_strategy_ratio"] == 0.005
    assert policy["aggregate_option_premium_budget_ratio"] == 0.01
    assert policy["synthetic_account_reference_capital_krw"] == 5_000_000
    assert policy["synthetic_account_reference_only"] is True
    assert policy["actual_account_capital_krw"] is None
    assert policy["operational_config_mutated"] is False
    assert data["operational_config_mutated"] is False
    checks = {x["name"]: x for x in data["reserve_concurrency_checks"]}
    assert checks["S6+S9 hypothetical concurrent"]["simultaneous_approval"] is False
    assert checks["A14 synthetic portfolio peak"]["exceeds"] is True
    capital = {x["name"]: x["capital_required_by_ratio_krw"] for x in data["risk_budget_conversion_table"]}
    assert capital["S6 pair reserve"]["0.5%"] == 121_453_200
    assert capital["S9 pair reserve"]["0.5%"] == 208_100_000
    assert capital["S6+S9 hypothetical concurrent reserve"]["1.0%"] == 164_776_600
    assert capital["A14 synthetic portfolio peak reserve"]["1.0%"] == 399_776_600


def test_a17_validation_only_candidate_registry_is_not_applied():
    path = ROOT / "config" / "validation_only" / "A17_QUANT_CONVENTION_CANDIDATES_20261207.yaml"
    candidate = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert candidate["status"] == "PENDING_USER_CONFIRMATION"
    assert candidate["scope"] == "VALIDATION_ONLY_CANDIDATES_NOT_APPLIED"
    assert candidate.get("apply_to_runtime", False) is False
    assert candidate["operational_config_mutated"] is False
    assert candidate["actual_account_capital_krw"] is None
    assert candidate["changed_candidate_count"] == 41
    assert len(candidate["manifest_change_candidates"]) == 5
    assert all(row["apply_to_runtime"] is False for row in candidate["candidates"])
    assert all(row["revalidation_status"] == "NOT_RUN_CANDIDATE_ONLY" for row in candidate["candidates"])
