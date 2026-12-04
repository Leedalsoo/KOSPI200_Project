from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports/synth/A11_A3_2_DYNAMIC_RISK_RUNTIME_INTEGRATION_20261204.json"
TESTS = [
    "tests/application/composition/test_a11_dynamic_risk_gate.py",
    "tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py::test_a11_s6_pair_is_denied_by_dynamic_risk_before_virtual_oms_when_account_policy_is_null",
]
SOURCE_FILES = [
    "core/risk/risk_engine.py",
    "application/composition/validation_only_dynamic_risk_gate_adapter.py",
    "application/composition/automated_virtual_trading_loop.py",
    "application/composition/virtual_multi_leg_execution.py",
    "application/composition/automated_virtual_runtime_factory.py",
    "tests/application/composition/test_a11_dynamic_risk_gate.py",
    "tests/application/composition/test_q25_a8_r9_strategyhub_shared_runtime_e2e.py",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    sidecar = OUTPUT.with_suffix(OUTPUT.suffix + ".sha256")
    refresh = "--refresh" in sys.argv[1:]
    if (OUTPUT.exists() or sidecar.exists()) and not refresh:
        raise RuntimeError("REFUSE_OVERWRITE_A11_A3_2_EVIDENCE")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", *TESTS],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    summary = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or "10 passed" not in summary:
        raise RuntimeError(f"A11_DYNAMIC_RISK_RUNTIME_TESTS_FAILED:{summary}")
    full_log = ROOT / "reports/synth/A11_A3_2_FULL_PYTEST_FINAL_20261204.log"
    full_summary = full_log.read_text(encoding="utf-8").strip().splitlines()[-1] if full_log.exists() else "NOT_RUN"
    first_log = ROOT / "reports/synth/A11_A3_2_FULL_PYTEST_20261204.log"
    first_summary = first_log.read_text(encoding="utf-8").strip().splitlines()[-1] if first_log.exists() else "NOT_RUN"
    payload = {
        "schema_version": "a11-a3-2-dynamic-risk-runtime-integration-v1",
        "verdict": "VALIDATION_ONLY_RUNTIME_RISK_GATE_PASS_NULL_POLICY_ZERO_PAIRS",
        "runtime_path": "StrategyHub -> AutomatedVirtualTradingLoop -> VirtualMultiLegExecutionBridge -> RiskGate -> virtual OMS",
        "default_strategy_scope": ["track6_daily_tail_insurance"],
        "s9_status": "HELD_BY_DEFAULT_SPEC_NOT_APPROVED_FOR_RUNTIME",
        "account_risk_policy": {
            "daily_loss_limit_krw": None,
            "base_risk_fraction": None,
            "entry_capacity": 0,
            "fail_closed": True,
        },
        "e2e_result": {
            "strategy_signal_count": 1,
            "strategy_decision_approved": 1,
            "dynamic_risk_verdict": "VALIDATION_ONLY_POLICY_UNSET",
            "computed_contracts": 0,
            "risk_gate_decision": "DENY",
            "routed_orders": 0,
            "rejected_groups": 1,
            "order_submission_enabled": False,
        },
        "synthetic_quantity_cap": "2 requested -> 1 computed -> 1 passed to existing RiskEngine; RiskEvaluationResult=REDUCE",
        "close_path": "SELL/allow_reduction bypasses entry dynamic-risk gate and retains existing RiskEngine path",
        "test_summary": summary,
        "first_full_regression_attempt": first_summary,
        "full_regression_summary": full_summary,
        "live_readiness": "NOT_READY_FOR_LIVE",
        "source_sha256": {
            name: sha(ROOT / name) for name in SOURCE_FILES
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    digest = sha(OUTPUT)
    sidecar.write_text(f"{digest}  {OUTPUT.name}\n", encoding="ascii")
    print(json.dumps({"verdict": payload["verdict"], "summary": summary, "evidence_sha256": digest}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
