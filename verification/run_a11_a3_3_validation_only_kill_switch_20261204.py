from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports/synth/A11_A3_3_VALIDATION_ONLY_KILL_SWITCH_20261204.json"
TESTS = [
    "tests/application/composition/test_validation_only_runtime_auto_stop_switch.py",
    "tests/application/composition/test_validation_only_runtime_x2_virtual_admission.py",
]
SOURCE_FILES = [
    "application/composition/validation_only_runtime_auto_stop_switch.py",
    "tests/application/composition/test_validation_only_runtime_auto_stop_switch.py",
    "tests/application/composition/test_validation_only_runtime_x2_virtual_admission.py",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    sidecar = OUTPUT.with_suffix(OUTPUT.suffix + ".sha256")
    refresh = "--refresh" in sys.argv[1:]
    if (OUTPUT.exists() or sidecar.exists()) and not refresh:
        raise RuntimeError("REFUSE_OVERWRITE_A11_A3_3_EVIDENCE")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", *TESTS],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    summary = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or "48 passed" not in summary or " skipped" in summary:
        raise RuntimeError(f"A11_X2_KILL_SWITCH_TESTS_FAILED:{summary}")
    full_log = ROOT / "reports/synth/A11_A3_3_FULL_PYTEST_20261204.log"
    full_summary = full_log.read_text(encoding="utf-8").strip().splitlines()[-1] if full_log.exists() else "NOT_RUN"
    payload = {
        "schema_version": "a11-a3-3-validation-only-kill-switch-v1",
        "verdict": "VALIDATION_ONLY_X2_KILL_SWITCH_AND_ALERT_SIMULATION_PASS",
        "manual_stop": "SUPPORTED_DURABLE_LATCH",
        "automatic_x2_triggers": ["market_data_freshness_failure", "risk_guard_block", "invariant_failure", "recovery_failure"],
        "new_entry_admission": "BLOCKED_AFTER_TRIP",
        "notification_delivery": "IN_MEMORY_VALIDATION_ONLY_NO_EXTERNAL_PUSH",
        "notification_deduplication": "ONCE_PER_UNIQUE_REASON_PER_PROCESS",
        "notification_failure": "DOES_NOT_UNLATCH_STOP",
        "automatic_cancel": False,
        "automatic_flatten": False,
        "automatic_reset": False,
        "focused_test_summary": summary,
        "full_regression_summary": full_summary,
        "live_readiness": "NOT_READY_FOR_LIVE",
        "source_sha256": {name: sha(ROOT / name) for name in SOURCE_FILES},
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    digest = sha(OUTPUT)
    sidecar.write_text(f"{digest}  {OUTPUT.name}\n", encoding="ascii")
    print(json.dumps({"verdict": payload["verdict"], "summary": summary, "evidence_sha256": digest}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
