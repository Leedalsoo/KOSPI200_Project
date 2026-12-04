from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SOURCE = ROOT / "application/composition/strategy_runtime_admission_lock.py"
TEST = ROOT / "tests/application/test_a11_strategy_runtime_admission_lock.py"
OUTPUT = ROOT / "reports/synth/A11_A3_1_GLOBAL_RUNTIME_ADMISSION_LOCK_20261204.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    refresh = "--refresh" in sys.argv[1:]
    if (OUTPUT.exists() or OUTPUT.with_suffix(OUTPUT.suffix + ".sha256").exists()) and not refresh:
        raise RuntimeError("REFUSE_OVERWRITE_A11_A3_1_EVIDENCE")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(TEST)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    summary = (result.stdout + result.stderr).strip()
    if result.returncode != 0 or "3 passed" not in summary:
        raise RuntimeError(f"GLOBAL_ADMISSION_LOCK_TESTS_FAILED:{summary}")
    full_log = ROOT / "reports/synth/A11_A3_1_FULL_PYTEST_20261204.log"
    full_summary = full_log.read_text(encoding="utf-8").strip().splitlines()[-1] if full_log.exists() else "NOT_RUN"
    payload = {
        "schema_version": "a11-a3-1-global-runtime-admission-lock-v1",
        "verdict": "VALIDATION_ONLY_GLOBAL_ADMISSION_LOCK_PASS_NOT_RUNTIME_INTEGRATED",
        "scope": "S6/S9 shared OS-backed process admission lock",
        "scenarios": [
            "S6 owner blocks S9 second process on the same canonical lock path",
            "explicit release permits sequential S9 acquisition",
            "owner process termination releases OS lock for next S6 process",
            "missing strategy identity fails closed",
        ],
        "test_summary": summary,
        "full_regression_summary": full_summary,
        "runtime_integration": "DEFERRED_TO_A3_2",
        "live_readiness": "NOT_READY_FOR_LIVE",
        "source_sha256": {
            str(SOURCE.relative_to(ROOT)).replace("\\", "/"): sha(SOURCE),
            str(TEST.relative_to(ROOT)).replace("\\", "/"): sha(TEST),
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    OUTPUT.write_text(encoded, encoding="utf-8")
    digest = sha(OUTPUT)
    sidecar = OUTPUT.with_suffix(OUTPUT.suffix + ".sha256")
    sidecar.write_text(f"{digest}  {OUTPUT.name}\n", encoding="ascii")
    print(json.dumps({"verdict": payload["verdict"], "summary": summary, "evidence_sha256": digest}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
