from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
HEAD = __import__("subprocess").run(
    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=True
).stdout.strip()
STAGE_REPORT = ROOT / "reports/synth/A19_STAGE2_4_SYNTHETIC_GAP_CLOSURE_20261208.json"
PARAMETERS = ROOT / "config/USER_PARAMETERS.yaml"
PARAMETER_SCHEMA = ROOT / "config/user_parameters.schema.yaml"
AUDIT_REPORT = ROOT / "reports/synth/A19_HARDCODED_PARAMETER_INJECTION_AUDIT_20261208.json"
OUT = ROOT / "status/validation_registry.v1.json"
PYTEST_RESULT = ROOT / "reports/evidence/A23/full_pytest_A23_single_lot_20261217_v2/result.json"
A21_AUDIT_REPORT = ROOT / "reports/validation/A21_U5_STRUCTURE_AUDIT_20261212.json"
A23_B81_REPORT = ROOT / "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.json"
A23_FILE_ONLY_TRIAGE = ROOT / "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence(test_paths: list[str], report_paths: list[str], result: dict, run_metadata: dict, junit_modules: set[str]) -> list[dict]:
    rows = []
    for raw in [*test_paths, *report_paths]:
        path = ROOT / raw
        exists = path.is_file()
        is_test = raw.startswith("tests/")
        rows.append({
            "path": raw,
            "kind": "test" if is_test else "report",
            "exists": exists,
            "sha256": sha256(path) if exists else None,
            "run_head": run_metadata.get("head") if is_test and run_metadata else "UNVERIFIED",
            "environment": run_metadata.get("environment") if is_test and run_metadata else "UNVERIFIED",
            "results": result,
            "verification": "VERIFIED" if exists and is_test and run_metadata.get("pytest_exit_code") == 0 and raw[:-3].replace("/", ".") in junit_modules else ("FILE_HASH_ONLY" if exists else "STALE"),
        })
    return rows


def flatten_parameter_values(document: dict) -> dict[str, str]:
    flattened: dict[str, str] = {}

    def walk(value, prefix: str) -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                walk(child, f"{prefix}.{key}" if prefix else str(key))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{prefix}[{index}]")
        else:
            flattened[prefix] = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)

    walk(document, "")
    return flattened


def flatten_parameter_ids(document: dict) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {f"S{i}": [] for i in range(1, 10)}
    for section, values in document.items():
        if not isinstance(values, dict):
            continue
        for key, children in values.items():
            if key in result and isinstance(children, dict):
                result[key].extend(f"{key}.{name}" for name in children)
            elif key == "GLOBAL" and isinstance(children, dict):
                for strategy in result:
                    result[strategy].extend(f"GLOBAL.{name}" for name in children)
            elif isinstance(children, dict):
                for strategy in result:
                    if key.startswith(strategy) or strategy in key:
                        result[strategy].extend(f"{key}.{name}" for name in children)
    return {key: sorted(set(value)) for key, value in result.items()}


def main() -> None:
    stage = json.loads(STAGE_REPORT.read_text(encoding="utf-8"))
    audit = json.loads(AUDIT_REPORT.read_text(encoding="utf-8"))
    a21_audit = json.loads(A21_AUDIT_REPORT.read_text(encoding="utf-8")) if A21_AUDIT_REPORT.is_file() else {}
    run_metadata = json.loads(PYTEST_RESULT.read_text(encoding="utf-8")) if PYTEST_RESULT.is_file() else {}
    a23_b81 = json.loads(A23_B81_REPORT.read_text(encoding="utf-8")) if A23_B81_REPORT.is_file() else {}
    a23_file_only = json.loads(A23_FILE_ONLY_TRIAGE.read_text(encoding="utf-8")) if A23_FILE_ONLY_TRIAGE.is_file() else {}
    if a21_audit:
        counts = a21_audit.get("classification_counts", {})
        resolved = int(counts.get("A", 0))
        audit["total_blockers"] = int(audit.get("total_blockers", 0)) - resolved
        audit["classification"] = {
            "safe_injection_possible": int(audit.get("classification", {}).get("safe_injection_possible", 0)),
            "structure_change_required": int(counts.get("B", 0)),
            "behavior_change_required_hold": int(audit.get("classification", {}).get("behavior_change_required_hold", 23)),
        }
        audit["completed_count"] = int(audit.get("completed_count", 0)) + resolved
        audit["blocked_count"] = int(audit.get("blocked_count", 0)) - resolved
        audit["a21_followup"] = {
            "structure_change_total": int(a21_audit.get("total", 0)),
            "classification_counts": counts,
            "connected_parameter_ids": a21_audit.get("connected_parameter_ids", []),
            "connected_sensitivity_tests": a21_audit.get("connected_sensitivity_tests", []),
            "s6_file_only_items": a21_audit.get("s6_file_only_items", {}),
            "s9_structure_change_items": a21_audit.get("s9_structure_change_items", 0),
            "values_changed": False,
            "operational_config_mutated": False,
        }
    summary = run_metadata.get("pytest_summary", "")
    match = re.search(r"(?:(\d+)\s+failed,\s*)?(\d+)\s+passed(?:,\s*(\d+)\s+skipped)?", summary)
    junit_path = Path(run_metadata.get("junit_report_path", ""))
    junit_modules = set()
    if junit_path.is_file():
        try:
            junit_modules = {case.attrib.get("classname", "") for case in ET.parse(junit_path).iter("testcase")}
        except ET.ParseError:
            junit_modules = set()
    pytest_counts = {
        "passed": int(match.group(2)) if match else None,
        "failed": int(match.group(1) or 0) if match else None,
        "skipped": int(match.group(3) or 0) if match else None,
    }
    if audit.get("validation", {}).get("user_parameter_validation") == "PASS":
        audit["validation"]["user_parameter_validation"] = "VALIDATION_ONLY_PASS(scope=A19-user-parameter-validation)"
    params = yaml.safe_load(PARAMETERS.read_text(encoding="utf-8"))
    global_values = next(value["GLOBAL"] for value in params.values() if isinstance(value, dict) and isinstance(value.get("GLOBAL"), dict))
    s8_values = params.get("S8", {})
    parameter_ids = flatten_parameter_ids(params)
    connected_parameter_ids = sorted(set(
        a21_audit.get("connected_parameter_ids", [])
        + [
            "S6.insurance_qty", "S2.s2_volume_zscore_max", "S3.s3_cooldown_normal_exit", "S3.s3_cooldown_stop_exit",
            "S5.s5_trailing_target_floor", "S5.s5_trailing_reversal_floor",
            "S5.s5_profit_ratio_full_scale", "S5.s5_profit_ratio_reduced_scale",
            "S5.s5_trailing_scale_full", "S5.s5_trailing_scale_reduced",
            "S5.s5_option_close_min_open_ticks",
            "S7.PER_LEG_STOP_MULTIPLE", "S7.PER_LEG_TRAILING_ACTIVATION_MULTIPLE",
            "S7.s7_call_followup_timeout_minutes", "S7.s7_entry_cutoff_time",
            "S7.s7_entry_cutoff_time_second", "S7.s7_expiry_close_time",
            "S7.s7_volatility_entry_multiplier", "S7.TRAILING_DRAWDOWN__manifest",
            "S8.s8_per_leg_stop_ratio", "S8.s8_trailing_activation_multiple",
            "S8.s8_retry_limit", "S8.s8_retry_confirmation_timeout",
        ]
    ))
    b81_ids = {item["id"] for item in a21_audit.get("items", []) if item.get("classification") == "B"}
    b81_connected_ids = sorted(b81_ids.intersection(connected_parameter_ids))
    b81_file_only_ids = sorted(b81_ids.difference(connected_parameter_ids))
    connected_sensitivity_tests = sorted(set(
        a21_audit.get("connected_sensitivity_tests", [])
        + [
            "tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_higher_insurance_qty_increases_entry_proposal_quantity",
            "tests/core/test_a22_s2_parameter_sensitivity.py::test_s2_higher_volume_zscore_threshold_reduces_entry_admission",
            "tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_normal_exit_cooldown_increases_post_close_cooldown_ticks",
            "tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_stop_exit_cooldown_increases_post_close_cooldown_ticks",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_trailing_target_floor_delays_trailing_activation",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_trailing_reversal_floor_delays_trailing_exit",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_full_scale_profit_ratio_threshold_delays_full_scale_trailing",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_reduced_scale_profit_ratio_threshold_delays_reduced_scale_trailing",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_full_trailing_scale_increases_required_reversal",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_reduced_trailing_scale_increases_required_reversal",
            "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_option_close_min_open_ticks_delays_option_close",
            "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_per_leg_stop_ratio_triggers_stop_at_higher_mark",
            "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_trailing_activation_multiple_delays_trailing_arm",
            "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_retry_limit_allows_one_more_retry",
            "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_retry_confirmation_timeout_delays_retry_eligibility",
        ]
    ))

    stage2_tests = {
        "S1": ["tests/verification/test_q25_a8_r2_s1_base_strangle_e2e.py"],
        "S2": ["tests/verification/test_q25_a8_r9_s2_u18_stop_close_runtime_e2e.py", "tests/application/composition/test_validation_only_s2_quote_only_replay.py"],
        "S3": ["tests/validation_only/test_s3_synthetic_basis_spread_model.py"],
        "S4": ["tests/validation_only/test_a14_s4_greeks_hedge_pnl_sensitivity.py"],
        "S5": ["tests/validation_only/test_a14_s5_d2_d8_assumed_boundaries.py"],
        "S6": ["tests/environments/high_speed/test_a10_s6_s9_strategy_risk_profile_calibration.py"],
        "S7": ["tests/environments/high_speed/test_s7_validation_only_runtime_adapter.py"],
        "S8": ["tests/environments/high_speed/test_validation_only_s8_runtime_adapter.py"],
        "S9": ["tests/application/composition/test_s9_fee_inclusive_natural_runtime_e2e.py"],
    }
    stage2_status = {
        "S1": "VALIDATION_ONLY_PASS(scope=S1-bounded-existing-replay)",
        "S2": "BLOCKED_U17",
        "S3": "OPEN_MISMATCH",
        "S4": "PLUMBING_ONLY",
        "S5": "PLUMBING_ONLY",
        "S6": "VALIDATION_ONLY_PASS(scope=S6-bounded-replay)",
        "S7": "VALIDATION_ONLY_PASS(scope=S7-bounded-natural-signal-replay)",
        "S8": "VALIDATION_ONLY_PASS(scope=S8-bounded-natural-signal-replay)",
        "S9": "VALIDATION_ONLY_PASS(scope=S9-bounded-branch-replay)",
    }
    stage3_scope = {
        "S1": "S1-relative-cost-sensitivity",
        "S2": "S2-relative-cost-sensitivity",
        "S3": "S3-basis-and-cost-proxy-sensitivity",
        "S4": "S4-isolated-Greeks-hedge-sensitivity",
        "S5": "S5-user-approved-synthetic-policy-cost-boundaries",
        "S6": "S6-risk-regime-and-reserve-sensitivity",
        "S7": "S7-relative-cost-sensitivity",
        "S8": "S8-relative-cost-sensitivity",
        "S9": "S9-risk-regime-and-reserve-sensitivity",
    }
    stage3_tests = {
        "S1": ["tests/validation_only/test_a14_s1_s2_s7_s8_cost_slippage_sensitivity.py"],
        "S2": ["tests/validation_only/test_a14_s1_s2_s7_s8_cost_slippage_sensitivity.py"],
        "S3": ["tests/validation_only/test_a14_s3_synthetic_pnl_cost_sensitivity.py"],
        "S4": ["tests/validation_only/test_a14_s4_greeks_hedge_pnl_sensitivity.py"],
        "S5": ["tests/validation_only/test_a14_s5_d2_d8_assumed_boundaries.py"],
        "S6": ["tests/environments/high_speed/test_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py"],
        "S7": ["tests/validation_only/test_a14_s1_s2_s7_s8_cost_slippage_sensitivity.py"],
        "S8": ["tests/validation_only/test_a14_s1_s2_s7_s8_cost_slippage_sensitivity.py"],
        "S9": ["tests/environments/high_speed/test_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py"],
    }
    strategies = {}
    report_paths = [
        "reports/synth/A19_STAGE2_4_SYNTHETIC_GAP_CLOSURE_20261208.json",
        "reports/synth/A19_STAGE2_4_SYNTHETIC_GAP_CLOSURE_20261208.md",
        "reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md",
        "reports/validation/A20_U4_U5_PARAMETER_CONNECTIVITY_20261209.md",
        "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md",
        "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.md",
        "reports/evidence/A23/full_pytest_A23_single_lot_20261217_v2/result.json",
    ]
    for sid in [f"S{i}" for i in range(1, 10)]:
        stage2_value = stage["stage2"][sid]
        stage4 = stage["stage4"]["status"] if sid != "S4" else "PLUMBING_ONLY"
        if sid == "S3":
            real = "OPEN_MISMATCH"
        elif sid == "S2":
            real = "BLOCKED_U17"
        else:
            real = "BLOCKED_DATA_INSUFFICIENT"
        completed_rt = 1 if sid == "S2" else None
        strategies[sid] = {
            "synthetic_stage2": {"verdict": stage2_status[sid], "source_status": stage2_value, "scope": stage2_status[sid].partition("(scope=")[2].rstrip(")") if "(scope=" in stage2_status[sid] else None},
            "synthetic_stage3": {"verdict": f"VALIDATION_ONLY_PASS(scope={stage3_scope[sid]})", "limitations": ["BLOCKED_PARAMETER_STEP_UNDEFINED", "MEASURE_LATER absolute fee/slippage/margin sensitivity"]},
            "synthetic_stage4": {"verdict": stage4, "source_label": "SYNTHETIC_ACCOUNT", "scope": "shared-ledger" if sid != "S4" else "isolated-only"},
            "real_preserved": {"verdict": real, "source_label": "REAL_PRESERVED", "evidence_status": "UNVERIFIED"},
            "pnl_sample": {"source_label": "SYNTHETIC", "completed_round_trips": completed_rt, "target_round_trips": 30, "verdict": "PSB_UNVERIFIED", "profitability_claim": False},
            "user_decision_status": {"S4": "ISOLATED_SYNTHETIC_VALIDATION_ONLY", "S5": "RECOMMENDED_VALUE_ACCEPTED_ENTRY_POLICY_DISABLED", "S7": "USER_RECOMMENDED_TRAILING_DRAWDOWN_0.10_APPLIED", "S9": "USER_CONFIRMED_ENTRY_TIME_15_00"}.get(sid, "NO_NEW_DECISION_RECORDED"),
            "parameter_ids": parameter_ids.get(sid, []),
            "evidence": evidence(stage2_tests[sid] + stage3_tests[sid], report_paths, {"stage2": stage2_value, "stage3": stage["stage3"], "stage4": stage["stage4"]}, run_metadata, junit_modules),
            "parameter_revalidation": ("RE-VERIFY_PASSED: user-selected S7 manifest TRAILING_DRAWDOWN=0.10; full T1-T8 regression completed." if sid == "S7" and run_metadata.get("pytest_exit_code") == 0 else ("RE-VERIFY_REQUIRED: S7 user-selected manifest value changed; full regression not passed." if sid == "S7" else "No parameter change for this strategy in this user-response pass.")),
        }

    defect_rows = []
    descriptions = {
        "H-01": ("High", "실제 broker order/fill/execution identity 증거 0", ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"], "OPEN"),
        "H-02": ("High", "실제 연속 depth·queue·fillability 미확인", ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"], "OPEN"),
        "H-03": ("High", "KIS option WS mock capability 미확인", ["S2", "S6", "S9"], "OPEN"),
        "H-04": ("High", "S2 REST/WS chain·Master·underlying·IV 연결 미완료", ["S2"], "OPEN"),
        "H-05": ("High", "S9 공식 일별 시가·종가 lineage 미확인", ["S9"], "OPEN"),
        "M-01": ("Medium", "IV 단위·timezone·event-time·CALL/PUT skew 미확인", ["S2"], "OPEN"),
        "M-02": ("Medium", "계좌별 비용·증거금·slippage·queue·ACK/fill latency 미확인", ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"], "OPEN"),
        "M-03": ("Medium", "2026-10-01 WS sidecar 원본 provenance 결손", ["S2", "S6", "S9"], "PARTIAL_OPEN"),
        "M-04": ("Medium", "S4 Greeks/hedge identity·multiplier·lot은 fixture assumption", ["S4"], "OPEN"),
        "M-05": ("Medium", "A19 defect ledger에 현행 항목 확인되지 않음", [], "UNVERIFIED"),
        "M-06": ("Medium", "2026-10-12/13 REST manifest와 raw row 수 불일치", ["S2"], "OPEN"),
        "M-07": ("Medium", "S2 U18 synthetic stress loss test-only observation", ["S2"], "OPEN"),
        "L-01": ("Low", "No.1534 대비 54 files / 144,971,797 bytes 차이; 과거 path-level baseline 없음", [], "OPEN_INDETERMINATE"),
    }
    for defect_id, (severity, description, affected, state) in descriptions.items():
        defect_rows.append({"id": defect_id, "severity": severity, "description": description, "affected_strategies": affected, "status": state, "evidence": evidence([], ["docs/A19_PRELIVE_FINAL_PREPARATION_REPORT_20261208.md"], {"status": state}, run_metadata, junit_modules)})

    resolved_mismatches = [
        {"id": "OM-01", "strategy": "S9", "field": "ENTRY_TIME", "observed_values": ["15:00", "15:00"], "selected_value": "15:00 KST", "locations": ["manifest ENTRY_TIME", "Track9EventOvernightInsurance ENTRY_EVALUATION_TIME"], "decision_status": "RESOLVED_BY_USER_DECISION", "decision_date": "2026-12-13", "decision_source": "USER_EXPLICIT_DECISION", "behavior_preserving": True},
        {"id": "OM-02", "strategy": "S7", "field": "TRAILING_DRAWDOWN", "observed_values": ["0.20", "0.10"], "selected_value": "0.10", "locations": ["manifest injection", "direct class default"], "decision_status": "RESOLVED_BY_USER_DECISION", "decision_date": "2026-12-15", "decision_source": "USER_RECOMMENDED", "behavior_preserving": False, "revalidation": "S7 regression 104 passed; A23 full regression recorded separately"},
        {"id": "OM-04", "strategy": "GLOBAL/S8", "field": "MARGIN_UTILIZATION_CAP", "observed_values": ["0.50 global risk-config", "0.50 RiskConfig runtime default and both USER_PARAMETERS aliases", "0.85 S8 strategy-local candidate threshold", "0.30 A17 documentation-only policy"], "selected_value": "0.50 global runtime cap", "locations": ["config/risk/option-hedge-risk.v1.json", "config/USER_PARAMETERS.yaml", "core/risk/risk_config.py", "core/strategy/track8_macro_regime_monthly_strangle.py", "A17 delegated policy"], "decision_status": "RESOLVED_BY_A23_GLOBAL_02_RUNTIME_MAPPING", "decision_date": "2026-12-16", "decision_source": "A22 GLOBAL-02 user response + A23 implementation", "effective_limit": "RiskEngine global cap 0.50; S8 0.85 remains a local signal threshold and cannot authorize an order above the global cap", "a17_policy": "0.30 documentation-only; not applied to runtime"},
    ]
    open_mismatches = [
        {"id": "OM-03", "strategy": "S3", "field": "TIMESTAMP_SOURCE", "observed_values": ["conflicting timestamps"], "locations": ["preserved dataset / source replay"], "recommendation": "Do not infer source priority; reconcile only with matching provenance", "decision_status": "ACKNOWLEDGED_PRESERVED_BY_USER"},
    ]

    result = {
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "generated_head": HEAD,
        "current_head": HEAD,
        "authority": "origin/Project200",
        "parameter_file_sha256": sha256(PARAMETERS),
        "parameter_schema_sha256": sha256(PARAMETER_SCHEMA),
        "parameter_snapshot": flatten_parameter_values(params),
        "overall_verdict": "NOT_READY_FOR_LIVE",
        "source_labels": ["REAL_PRESERVED", "SYNTHETIC", "SYNTHETIC_ACCOUNT", "NOT_PROVIDED", "MEASURE_LATER"],
        "strategies": strategies,
        "defects": defect_rows,
        "open_mismatches": open_mismatches,
        "resolved_mismatches": resolved_mismatches,
        "gates": {
            "stage5": {"status": "DRAFT", "execution_authorized": False, "source_label": "NOT_PROVIDED"},
            "stage7": {"status": "WRITTEN_APPROVAL_PENDING", "execution_authorized": False},
            "independent_review": {"status": "DEFERRED_BY_USER", "completed": False, "zone_r_precondition": True},
        },
        "global_facts": {
            "account_capital_krw": None,
            "operational_risk_values": "max_order_qty=1; max_margin_utilization_ratio=0.50; capital_and_loss_amounts=null_fail_closed",
            "new_entries_allowed": 0,
            "operational_config_mutated": True,
            "parameter_connectivity_report": {
                "path": "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md",
                "sha256": sha256(ROOT / "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md"),
            },
            "parameter_register": {
                "path": "config/parameter_register.v1.yaml",
                "sha256": sha256(ROOT / "config/parameter_register.v1.yaml"),
            },
            "a22_user_decision_application": {
                "total_cards": 25,
                "responded_cards": 24,
                "pending_cards": 0,
                "applied_decisions": 4,
                "blocked_decisions": 0,
                "unresolved_mismatches": 1,
                "blocked_items": [],
                "applied_items": [
                    {"card": 1, "parameter": "GLOBAL.max_order_qty", "previous_value": 50, "new_value": 1, "status": "APPLIED_A23_T1"},
                    {"card": 2, "parameter": "GLOBAL.max_margin_utilization_ratio", "previous_code_value": 0.85, "new_runtime_value": 0.50, "status": "APPLIED_A23_T2"},
                    {"card": 19, "parameter": "S7.TRAILING_DRAWDOWN__manifest", "previous_value": 0.20, "new_value": 0.10},
                    {"card": 22, "parameter": "S9.ENTRY_TIME", "new_value": "15:00 KST"},
                ],
                "preserved_items": ["OM-03: timestamp provenance mismatch preserved", "S5 entry: manifest 1 retained; retired code fallback 2 unchanged", "S8 local candidate threshold 0.85 remains subordinate to global 0.50", "A17 0.30 margin policy remains documentation-only"],
            },
            "a22_p2": {
                "B_total": 81,
                "B_connected": 23,
                "B_file_only": 58,
                "strategy_counts": {
                    "S6": {"CONNECTED": 3, "FILE_ONLY": 2},
                    "S1": {"CONNECTED": 0, "FILE_ONLY": 0},
                    "S2": {"CONNECTED": 1, "FILE_ONLY": 2},
                    "S3": {"CONNECTED": 2, "FILE_ONLY": 23},
                    "S5": {"CONNECTED": 7, "FILE_ONLY": 4},
                    "S7": {"CONNECTED": 7, "FILE_ONLY": 0},
                    "S8": {"CONNECTED": 4, "FILE_ONLY": 0},
                    "S9": {"CONNECTED": 0, "FILE_ONLY": 0},
                    "COMMON_EXECUTION": {"CONNECTED": 0, "FILE_ONLY": 20},
                    "S4_OUTSIDE_ORDER": {"CONNECTED": 0, "FILE_ONLY": 9},
                },
                "report": "reports/validation/A22_P2_PARAMETER_CONNECTIVITY_DISPOSITION_20261213.md",
                "report_sha256": sha256(ROOT / "reports/validation/A22_P2_PARAMETER_CONNECTIVITY_DISPOSITION_20261213.md"),
            },
            "a23_b81": {
                "B_total": len(b81_ids),
                "B_connected": len(b81_connected_ids),
                "B_file_only": len(b81_file_only_ids),
                "connected_ids": b81_connected_ids,
                "file_only_ids": b81_file_only_ids,
                "report_path": "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md",
                "report_sha256": sha256(ROOT / "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md"),
                "reconciliation": a23_b81.get("a22_reconciliation", {}),
                "s6_nodeid_reconstruction": a23_b81.get("s6_nodeid_reconstruction", {}),
                "evidence": evidence(["tests/a23/test_b81_parameter_disposition.py"], ["reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md"], {"B81": "81 total; 21 CONNECTED / 60 FILE_ONLY"}, run_metadata, junit_modules),
            },
            "a23_file_only_triage": {
                "total": a23_file_only.get("file_only_total", 0),
                "requires_new_user_input": a23_file_only.get("requires_new_user_input", []),
                "requires_new_user_input_count": a23_file_only.get("requires_new_user_input_count", 0),
                "s3_priority": a23_file_only.get("s3_priority", {}),
                "report_path": "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.md",
                "report_sha256": sha256(ROOT / "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.md"),
                "evidence": evidence(["tests/a23/test_file_only_user_decision_triage.py"], ["reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.md"], {"FILE_ONLY": "195 total; 2 pending facts"}, run_metadata, junit_modules),
            },
            "a23_runtime_limits": {
                "status": "APPLIED" if global_values.get("max_order_qty") == 1 and float(global_values.get("max_margin_utilization_ratio__riskcfg", -1)) == 0.50 and float(global_values.get("max_margin_utilization_ratio__code", -1)) == 0.50 else "MISMATCH",
                "max_order_qty": global_values.get("max_order_qty"),
                "max_margin_utilization_ratio": global_values.get("max_margin_utilization_ratio__riskcfg"),
                "margin_aliases_match": global_values.get("max_margin_utilization_ratio__riskcfg") == global_values.get("max_margin_utilization_ratio__code"),
                "s8_strategy_local_margin_threshold": s8_values.get("MACRO_HEDGE_MARGIN_LIMIT"),
                "a17_documentation_only_margin_policy": 0.30,
                "source_path": "config/USER_PARAMETERS.yaml",
                "read_only_ui": True,
                "live_orders_enabled": False,
                "new_entries_allowed": 0,
                "evidence": evidence(["tests/a23/test_order_quantity_limit.py"], ["reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md", "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.md"], {"limits": "max_order_qty=1; margin=0.50"}, run_metadata, junit_modules),
                "ui_evidence": evidence([], ["reports/validation/A23_T5_UI_APPLIED_LIMITS_EVIDENCE_20261216.md", "reports/evidence/A23/T5_applied_limits_20261216.png", "reports/evidence/A23/T5_browser_console_20261216.json"], {"http_status": 200, "console_errors": 0, "page_errors": 0, "request_failures": 0, "read_only": True}, run_metadata, junit_modules),
                "ui_screenshot_sha256": sha256(ROOT / "reports/evidence/A23/T5_applied_limits_20261216.png"),
                "ui_console_log_sha256": sha256(ROOT / "reports/evidence/A23/T5_browser_console_20261216.json"),
            },
            "a21_u5": {
                "structure_audit_report": "reports/validation/A21_R1_STRUCTURE_BLOCKER_RECLASSIFICATION_20261212.md",
                "structure_audit_sha256": sha256(ROOT / "reports/validation/A21_R1_STRUCTURE_BLOCKER_RECLASSIFICATION_20261212.md"),
                "sensitivity_report": "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md",
                "sensitivity_report_sha256": sha256(ROOT / "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md"),
                "decision_cards": "docs/USER_DECISION_CARDS_20261212.md",
                "decision_cards_sha256": sha256(ROOT / "docs/USER_DECISION_CARDS_20261212.md"),
                "behavior_change_items": 23,
                "open_mismatches": 1,
                "unique_decision_cards": 25,
                "applied_decisions": 4,
                "pending_decisions": 0,
                "unresolved_mismatches": 1,
                "responded_decisions": 24,
                "blocked_decisions": 0,
                "s6_nodeid_reconstruction_status": "UNVERIFIED_NO_RETRY",
            },
            "single_runtime_natural_signal": {
                "verdict": "PLUMBING_ONLY",
                "completed_shared_strategies": 0,
                "target_shared_strategies": 8,
                "market_day_soak": "BLOCKED_DATA_INSUFFICIENT",
                "report_path": "reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md",
                "report_sha256": sha256(ROOT / "reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md"),
            },
            "safety_controls": "READ_ONLY_NO_UI_ACTION_PATH",
            "shared_stage4": {"source_label": "SYNTHETIC_ACCOUNT", "strategies": 8, "execution_ids": 42, "peak_reserve_krw": 3997766, "assumed_budget_krw": 5000000, "net_pnl_krw": 314250, "max_drawdown_krw": 303000, "final_flat": True},
            "last_full_pytest": {
                "head": run_metadata.get("head", "UNVERIFIED"),
                "environment": run_metadata.get("environment", "UNVERIFIED"),
                **pytest_counts,
                "fixture_expected": run_metadata.get("fixtures_expected"),
                "fixture_copied": run_metadata.get("fixtures_copied"),
                "fixture_absent": run_metadata.get("fixture_absent", []),
                "fixture_sha_mismatch": run_metadata.get("fixture_sha_mismatch", []),
                "summary": summary or "NOT_PROVIDED",
                "report_path": PYTEST_RESULT.relative_to(ROOT).as_posix() if PYTEST_RESULT.is_file() else None,
                "report_sha256": sha256(PYTEST_RESULT) if PYTEST_RESULT.is_file() else None,
                "skip_audit_report": str(run_metadata.get("skip_audit_report") or "").replace("\\", "/") or None,
                "skip_audit_sha256": run_metadata.get("skip_audit_sha256"),
                "skip_details": run_metadata.get("pytest_skips", []),
                "overlay_file_count": len(run_metadata.get("working_tree_overlay_files", [])),
                "overlay_sha256": run_metadata.get("working_tree_overlay_sha256"),
                "code_overlay_files": run_metadata.get("code_overlay_files", []),
                "code_overlay_sha256": run_metadata.get("code_overlay_sha256"),
                "status": "PASSED" if run_metadata.get("pytest_exit_code") == 0 and pytest_counts.get("failed") == 0 else ("FAILED" if run_metadata.get("pytest_exit_code") not in (None, 0) or pytest_counts.get("failed", 0) > 0 else "UNVERIFIED"),
            },
        },
        "parameter_connectivity": {
            "parameter_count": 220,
             "CONNECTED": len(connected_parameter_ids),
            "FILE_ONLY": 220 - len(connected_parameter_ids),
            "LOCAL_ONLY": 0,
             "sync_groups": {"mapped": 61, "blocked": 150, "local_only": 9},
             "code_usage_traced_without_sensitivity_test": max(0, 45 - len(connected_parameter_ids)),
            "code_impact_unverified": 171,
            "blocked_behavior_change": int(audit.get("total_blockers", 114)),
             "structure_change_required": len(b81_file_only_ids),
            "behavior_change_user_decision": int(audit.get("classification", {}).get("behavior_change_required_hold", 23)),
             "connected_parameter_ids": connected_parameter_ids,
            "connected_sensitivity_test_count": 25,
            "connected_sensitivity_tests": connected_sensitivity_tests,
            "outside_scope_reason": "A23 T4 classifies all 195 FILE_ONLY parameters; only S3.base_round_trip_cost and S6.margin_included require new factual input. Other values remain delegated, preserved, documentation-only, or structural/runtime mapping work.",
            "file_only_reason_source": "A23 B81 exact A21 classification-B membership report plus A23 FILE_ONLY-195 user-decision triage; item-specific reasons retained.",
            "sensitivity_test_mappings": [
                {"parameter": "S6.s6_take_profit_activation_multiple", "test": "tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_higher_take_profit_activation_multiple_delays_trailing_activation", "expected_direction": "higher multiple delays trailing activation"},
                {"parameter": "S6.s6_trailing_retain_ratio", "test": "tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_higher_trailing_retain_ratio_triggers_close_at_a_smaller_pullback", "expected_direction": "higher retain ratio closes after a smaller pullback"},
                {"parameter": "S6.insurance_qty", "test": "tests/core/test_a21_s6_parameter_sensitivity.py::test_s6_higher_insurance_qty_increases_entry_proposal_quantity", "expected_direction": "higher insurance quantity increases entry proposal quantity"},
                {"parameter": "S2.s2_volume_zscore_max", "test": "tests/core/test_a22_s2_parameter_sensitivity.py::test_s2_higher_volume_zscore_threshold_reduces_entry_admission", "expected_direction": "higher volume Z-score entry threshold reduces admission"},
                {"parameter": "S3.s3_cooldown_normal_exit", "test": "tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_normal_exit_cooldown_increases_post_close_cooldown_ticks", "expected_direction": "higher normal-exit cooldown increases post-close cooldown ticks"},
                {"parameter": "S3.s3_cooldown_stop_exit", "test": "tests/core/test_a22_s3_parameter_sensitivity.py::test_s3_higher_stop_exit_cooldown_increases_post_close_cooldown_ticks", "expected_direction": "higher stop-exit cooldown increases post-close cooldown ticks"},
                {"parameter": "S5.s5_trailing_target_floor", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_trailing_target_floor_delays_trailing_activation", "expected_direction": "higher target floor raises trailing activation threshold and delays activation"},
                {"parameter": "S5.s5_trailing_reversal_floor", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_trailing_reversal_floor_delays_trailing_exit", "expected_direction": "higher reversal floor increases required pullback and delays exit"},
                {"parameter": "S5.s5_profit_ratio_full_scale", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_full_scale_profit_ratio_threshold_delays_full_scale_trailing", "expected_direction": "higher profit ratio delays full-scale trailing activation"},
                {"parameter": "S5.s5_profit_ratio_reduced_scale", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_reduced_scale_profit_ratio_threshold_delays_reduced_scale_trailing", "expected_direction": "higher profit ratio delays reduced-scale trailing activation"},
                {"parameter": "S5.s5_trailing_scale_full", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_full_trailing_scale_increases_required_reversal", "expected_direction": "higher full trailing scale increases required reversal"},
                {"parameter": "S5.s5_trailing_scale_reduced", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_reduced_trailing_scale_increases_required_reversal", "expected_direction": "higher reduced trailing scale increases required reversal"},
                {"parameter": "S5.s5_option_close_min_open_ticks", "test": "tests/core/test_a22_s5_parameter_sensitivity.py::test_s5_higher_option_close_min_open_ticks_delays_option_close", "expected_direction": "higher minimum open ticks delays second-leg option close"},
            {"parameter": "S7.PER_LEG_STOP_MULTIPLE", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_per_leg_stop_multiple_triggers_stop_at_higher_mark", "expected_direction": "higher stop multiple raises stop trigger price and causes earlier stop"},
            {"parameter": "S7.PER_LEG_TRAILING_ACTIVATION_MULTIPLE", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_trailing_activation_multiple_delays_trailing_arm", "expected_direction": "higher multiple delays trailing activation"},
            {"parameter": "S7.s7_call_followup_timeout_minutes", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_call_followup_timeout_minutes_delays_timeout", "expected_direction": "higher timeout delays CALL follow-up timeout"},
            {"parameter": "S7.s7_entry_cutoff_time", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_entry_cutoff_time_delays_lifecycle_cutoff", "expected_direction": "later cutoff delays lifecycle entry cutoff"},
            {"parameter": "S7.s7_entry_cutoff_time_second", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_entry_cutoff_time_second_alias_delays_followup_entry", "expected_direction": "later canonical cutoff delays sequential CALL follow-up entry"},
            {"parameter": "S7.s7_expiry_close_time", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_expiry_close_time_delays_expiry_close", "expected_direction": "later HHMM value delays expiry close"},
            {"parameter": "S7.s7_volatility_entry_multiplier", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_volatility_entry_multiplier_reduces_entry_admission", "expected_direction": "higher volatility multiplier reduces entry admission"},
            {"parameter": "S7.TRAILING_DRAWDOWN__manifest", "test": "tests/core/test_a22_s7_parameter_sensitivity.py::test_s7_higher_manifest_trailing_drawdown_delays_trailing_exit", "expected_direction": "higher manifest trailing drawdown delays per-leg trailing exit; baseline manifest and code fallback both 0.10"},
            {"parameter": "S8.s8_per_leg_stop_ratio", "test": "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_per_leg_stop_ratio_triggers_stop_at_higher_mark", "expected_direction": "higher stop ratio raises the stop trigger mark and causes earlier stop"},
            {"parameter": "S8.s8_trailing_activation_multiple", "test": "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_trailing_activation_multiple_delays_trailing_arm", "expected_direction": "higher activation multiple delays trailing arm"},
            {"parameter": "S8.s8_retry_limit", "test": "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_retry_limit_allows_one_more_retry", "expected_direction": "higher retry limit permits one additional retry before blocking"},
            {"parameter": "S8.s8_retry_confirmation_timeout", "test": "tests/core/test_a22_s8_parameter_sensitivity.py::test_s8_higher_retry_confirmation_timeout_delays_retry_eligibility", "expected_direction": "higher confirmation timeout delays retry eligibility"},
            ],
            "note": "Only parameters with unchanged defaults and passing direction-of-change sensitivity tests are CONNECTED. Registry CONNECTED 25 / FILE_ONLY 195 remains sensitivity-based. The exact A21 B81 membership is 21 CONNECTED / 60 FILE_ONLY per A23; A22 aggregate totals were inconsistent and are superseded. A23 applies max_order_qty=1 and global margin utilization=0.50 at runtime. S8 local 0.85 is subordinate to the global cap; A17 0.30 is documentation-only. Account capital and loss amounts remain null/fail-closed; no live orders or new entries are enabled. Sync-group counts are separate from parameter counts.",
        },
        "parameter_injection_audit": audit,
        "safety": {"live": False, "real_vts": False, "orders": False, "authentication": False, "scheduler": False, "strategy_activation_controls": False, "panic_controls": False},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    OUT.write_bytes(payload.encode("utf-8"))
    (OUT.with_suffix(OUT.suffix + ".sha256")).write_bytes((sha256(OUT) + "  " + OUT.name + "\n").encode("ascii"))
    verdict_pattern = r"^(VALIDATION_ONLY_PASS\\(scope=.+\\)|PLUMBING_ONLY|PSB_UNVERIFIED|BLOCKED_[A-Z0-9_]+|OPEN_MISMATCH|NOT_READY_FOR_LIVE|UNVERIFIED)$"
    evidence_schema = {
        "type": "object",
        "required": ["path", "kind", "exists", "sha256", "run_head", "environment", "results", "verification"],
        "properties": {
            "path": {"type": "string", "minLength": 1},
            "kind": {"enum": ["test", "report"]},
            "exists": {"type": "boolean"},
            "sha256": {"type": ["string", "null"], "pattern": "^[a-f0-9]{64}$"},
            "run_head": {"type": "string"},
            "environment": {"type": "string"},
            "results": {"type": "object"},
            "verification": {"enum": ["VERIFIED", "FILE_HASH_ONLY", "FILE_HASH_VERIFIED_RUN_METADATA_UNVERIFIED", "STALE", "UNVERIFIED"]},
        },
        "additionalProperties": True,
    }
    strategy_schema = {
        "type": "object",
        "required": ["synthetic_stage2", "synthetic_stage3", "synthetic_stage4", "real_preserved", "pnl_sample", "user_decision_status", "parameter_ids", "evidence"],
        "properties": {
            "synthetic_stage2": {"type": "object", "required": ["verdict"], "properties": {"verdict": {"type": "string", "pattern": verdict_pattern}}},
            "synthetic_stage3": {"type": "object", "required": ["verdict"], "properties": {"verdict": {"type": "string", "pattern": verdict_pattern}}},
            "synthetic_stage4": {"type": "object", "required": ["verdict", "source_label"], "properties": {"verdict": {"type": "string", "pattern": verdict_pattern}, "source_label": {"const": "SYNTHETIC_ACCOUNT"}}},
            "real_preserved": {"type": "object", "required": ["verdict", "source_label"], "properties": {"verdict": {"type": "string", "pattern": verdict_pattern}, "source_label": {"const": "REAL_PRESERVED"}}},
            "pnl_sample": {"type": "object", "required": ["source_label", "target_round_trips", "verdict"], "properties": {"source_label": {"const": "SYNTHETIC"}, "target_round_trips": {"const": 30}, "verdict": {"const": "PSB_UNVERIFIED"}}},
            "parameter_ids": {"type": "array", "items": {"type": "string"}},
            "evidence": {"type": "array", "items": evidence_schema},
        },
        "additionalProperties": True,
    }
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Project200 Validation Registry v1",
        "type": "object",
        "required": ["schema_version", "generated_head", "overall_verdict", "strategies", "defects", "open_mismatches", "gates", "global_facts", "parameter_connectivity"],
        "properties": {
            "schema_version": {"const": "1.0.0"},
            "generated_head": {"type": "string", "pattern": "^[a-f0-9]{40}$"},
            "overall_verdict": {"const": "NOT_READY_FOR_LIVE"},
            "strategies": {"type": "object", "required": [f"S{i}" for i in range(1, 10)], "additionalProperties": strategy_schema},
            "defects": {"type": "array", "items": {"type": "object", "required": ["id", "severity", "status", "affected_strategies", "evidence"], "properties": {"status": {"type": "string"}, "evidence": {"type": "array", "items": evidence_schema}}}},
            "open_mismatches": {"type": "array", "items": {"type": "object", "required": ["id", "strategy", "field", "observed_values", "decision_status"]}},
            "gates": {"type": "object"},
            "global_facts": {"type": "object"},
            "parameter_connectivity": {"type": "object"},
        },
        "additionalProperties": True,
    }
    schema_path = OUT.parent / "validation_registry.v1.schema.json"
    schema_path.write_bytes((json.dumps(schema, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    schema_path.with_suffix(schema_path.suffix + ".sha256").write_bytes((sha256(schema_path) + "  " + schema_path.name + "\n").encode("ascii"))
    print(f"REGISTRY={OUT.relative_to(ROOT)}")
    print(f"SHA256={sha256(OUT)}")
    print(f"STRATEGIES={len(strategies)} DEFECTS={len(defect_rows)} MISMATCHES={len(open_mismatches)}")
    print("NOTE=Stage test-to-report run-head attribution remains partially UNVERIFIED where source reports do not embed exact test execution metadata.")


if __name__ == "__main__":
    main()
