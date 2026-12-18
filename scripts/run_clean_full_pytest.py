from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=False)


def disk_space_preflight(write_drive: str, *, min_write_bytes: int = 5 * 1024 * 1024 * 1024) -> list[str]:
    """Check only the D: volume that receives test writes and evidence."""
    free = shutil.disk_usage(write_drive).free
    if free < min_write_bytes:
        print(f"INSUFFICIENT_DISK_SPACE: {write_drive}, {free}")
        return [write_drive]
    return []


A20_OVERLAY_FILES = [
    "application/validation_registry_read_model.py",
    "scripts/build_validation_registry.py",
    "scripts/render_status_from_registry.py",
    "scripts/run_clean_full_pytest.py",
    "tests/application/test_validation_registry_read_model.py",
    "tests/interfaces/control_tower/test_validation_evidence_ui_contract.py",
    "status/validation_registry.v1.json",
    "status/validation_registry.v1.json.sha256",
    "status/validation_registry.v1.schema.json",
    "status/validation_registry.v1.schema.json.sha256",
    "docs/CURRENT_STATUS.md",
    "docs/archive/CURRENT_STATUS_HISTORY_20261209.md",
    "reports/validation/A20_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261209.md",
    "reports/validation/A20_U7_SINGLE_RUNTIME_NATURAL_SIGNAL_GAP_ANALYSIS_20261209.md",
    "reports/validation/A20_U4_U5_PARAMETER_CONNECTIVITY_20261209.md",
    "core/strategy/track6_daily_tail_insurance.py",
    "core/strategy/track2_asymmetric_trap.py",
    "core/strategy/track3_statistical_arbitrage.py",
    "core/strategy/track5_gap_divergence.py",
    "core/strategy/track7_volatility_skew_weekly_insurance.py",
    "core/strategy/track8_macro_regime_monthly_strangle.py",
    "config/USER_PARAMETERS.yaml",
    "config/user_parameters.schema.yaml",
    "config/parameter_register.v1.yaml",
    "config/strategies/strategy-manifest.v1.json",
    "tests/core/test_a22_s2_parameter_sensitivity.py",
    "tests/core/test_a22_s3_parameter_sensitivity.py",
    "tests/core/test_a22_s5_parameter_sensitivity.py",
    "tests/core/test_a22_s7_parameter_sensitivity.py",
    "tests/core/test_a22_s8_parameter_sensitivity.py",
    "tests/config/test_parameter_register_consistency.py",
    "config/USER_PARAMETERS.yaml",
    "config/parameter_register.v1.yaml",
    "config/parameter_register.v1.yaml.sha256",
    "config/user_parameters.schema.yaml",
    "config/strategies/strategy-manifest.v1.json",
    "config/USER_PARAMETERS.yaml.sha256",
    "config/user_parameters.schema.yaml.sha256",
    "config/strategies/strategy-manifest.v1.json.sha256",
    "tests/core/test_a21_s6_parameter_sensitivity.py",
    "tests/core/test_standard_strategy_registry_selection.py",
    "scripts/build_validation_registry.py",
    "scripts/run_clean_full_pytest.py",
    "interfaces/control_tower/web/user_parameters.js",
    "interfaces/control_tower/web/app.js",
    "interfaces/control_tower/web/index.html",
    "docs/USER_DECISION_CARDS_20261212.md",
    "reports/validation/A21_R1_STRUCTURE_BLOCKER_RECLASSIFICATION_20261212.md",
    "reports/validation/A21_U5_STRUCTURE_AUDIT_20261212.json",
    "reports/validation/A21_R2_S6_S9_PARAMETER_SENSITIVITY_20261212.md",
    "reports/validation/A21_U5_PARAMETER_CONNECTIVITY_20261212.md",
    "status/validation_registry.v1.json",
    "status/validation_registry.v1.json.sha256",
    "status/validation_registry.v1.schema.json",
    "status/validation_registry.v1.schema.json.sha256",
    "docs/CURRENT_STATUS.md",
    "README.md",
    "AGENTS.md",
]


def overlay_working_tree(repo: Path, clone_path: Path, output_dir: Path) -> list[dict[str, str]]:
    changed = run(["git", "diff", "--name-only", "HEAD"], repo)
    tracked_paths = {line.strip() for line in changed.stdout.splitlines() if line.strip()}
    allowed_roots = ("interfaces/control_tower/", "application/", "scripts/", "tests/", "docs/", "README.md", "AGENTS.md")
    paths = set(A20_OVERLAY_FILES)
    paths.update(path for path in tracked_paths if path.startswith(allowed_roots))
    registry_path = repo / "status" / "validation_registry.v1.json"
    evidence_hashes: dict[str, str] = {}
    if registry_path.is_file():
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        for group in [*registry.get("strategies", {}).values(), *registry.get("defects", [])]:
            for evidence in group.get("evidence", []):
                if evidence.get("path"):
                    evidence_path = evidence["path"]
                    evidence_hashes[evidence_path] = evidence["sha256"].lower()
                    paths.add(evidence_path)
    overlay = []
    for raw in sorted(paths):
        source = (repo / raw).resolve()
        target = (clone_path / raw).resolve()
        try:
            source.relative_to(repo.resolve())
            target.relative_to(clone_path.resolve())
        except ValueError:
            continue
        if not source.is_file():
            continue
        if raw in evidence_hashes and sha256(source) != evidence_hashes[raw]:
            if target.is_file() and sha256(target) == evidence_hashes[raw]:
                continue
            raise RuntimeError(f"EVIDENCE_OVERLAY_SHA_MISMATCH: {raw}; expected={evidence_hashes[raw]}; source={sha256(source)}; clean_checkout={sha256(target) if target.is_file() else 'MISSING'}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        target_sha = sha256(target)
        if raw in evidence_hashes and target_sha != evidence_hashes[raw]:
            raise RuntimeError(f"EVIDENCE_OVERLAY_COPY_SHA_MISMATCH: {raw}; expected={evidence_hashes[raw]}; actual={target_sha}")
        overlay.append({"path": raw, "sha256": target_sha})
    manifest = output_dir / "working_tree_overlay.json"
    manifest.write_text(json.dumps({"source_head": run(["git", "rev-parse", "HEAD"], repo).stdout.strip(), "files": overlay}, indent=2) + "\n", encoding="utf-8")
    print(f"WORKING_TREE_OVERLAY_FILES={len(overlay)}")
    print(f"WORKING_TREE_OVERLAY_SHA256={sha256(manifest)}")
    return overlay


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the authoritative full pytest suite in a fresh Project200 clone with SHA-pinned read-only fixtures.")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--fixture-source", type=Path, default=Path(r"C:\Users\white\Desktop\MovingProject\_A17_FINAL_20261207"))
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()
    repo = args.repo.resolve()
    a23_root = Path(os.environ.get("PROJECT200_A23_ROOT", "D:/A23")).resolve()
    temp_root = Path(os.environ.get("PROJECT200_TEMP_ROOT", str(a23_root / "Temp"))).resolve()
    output_dir = (args.output_dir or (repo / "reports" / "validation" / "a21_clean_full_pytest")).resolve()
    if output_dir.drive.upper() != "D:" or temp_root.drive.upper() != "D:":
        print(f"D_ONLY_PATH_PREFLIGHT_FAILED output={output_dir} temp={temp_root}")
        return 2
    temp_root.mkdir(parents=True, exist_ok=True)
    os.environ["TEMP"] = str(temp_root)
    os.environ["TMP"] = str(temp_root)
    os.environ["TMPDIR"] = str(temp_root)
    tempfile.tempdir = str(temp_root)
    if disk_space_preflight("D:" + "\\"):
        print("D_ONLY_DISK_PREFLIGHT_FAILED")
        return 2
    fixture_source = args.fixture_source.resolve()
    fixture_sources = [
        fixture_source,
        Path(r"C:\Users\white\Desktop\MovingProject\Q25_A12_STRATEGY_VALIDATION_20261205"),
        repo,
    ]

    local_head = run(["git", "rev-parse", "HEAD"], repo).stdout.strip()
    remote_head = run(["git", "rev-parse", "origin/Project200"], repo).stdout.strip()
    branch = run(["git", "branch", "--show-current"], repo).stdout.strip()
    if branch != "Project200" or not local_head or local_head != remote_head:
        print(f"BASELINE_REFUSED branch={branch} local={local_head} origin/Project200={remote_head}")
        return 2

    registry_path = repo / "tests" / "data_registry.json"
    if not registry_path.is_file():
        print("FIXTURE_ABSENT: tests/data_registry.json")
        return 2
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    entries = list(registry.get("entries", []))
    entries.extend({"path": path, "sha256": digest, "evidence": "pinned manifest"} for path, digest in registry.get("pinned_manifests", {}).items())
    output_dir.mkdir(parents=True, exist_ok=True)
    clone = Path(tempfile.mkdtemp(prefix="project200-clean-", dir=temp_root))
    clone_path = clone / "repo"
    print(f"CLEAN_CHECKOUT={clone_path}")
    print(f"BASE_HEAD={local_head}")
    print(f"FIXTURE_SOURCE={fixture_source}")

    cloned = run(["git", "clone", "--no-checkout", "--no-hardlinks", "--branch", "Project200", str(repo), str(clone_path)])
    if cloned.returncode:
        print(cloned.stderr)
        return cloned.returncode
    configured = run(["git", "config", "core.autocrlf", "false"], clone_path)
    if configured.returncode:
        print(configured.stderr)
        return configured.returncode
    checked_out = run(["git", "checkout", "Project200"], clone_path)
    if checked_out.returncode:
        print(checked_out.stderr)
        return checked_out.returncode
    checked_head = run(["git", "rev-parse", "HEAD"], clone_path).stdout.strip()
    if checked_head != local_head:
        print(f"CLEAN_HEAD_MISMATCH expected={local_head} actual={checked_head}")
        return 2

    overlay = overlay_working_tree(repo, clone_path, output_dir)
    code_overlay = [item for item in overlay if item["path"].startswith(("application/", "interfaces/", "scripts/", "tests/"))]
    code_overlay_sha256 = hashlib.sha256(json.dumps(code_overlay, sort_keys=True).encode("utf-8")).hexdigest()

    copied: list[dict[str, str]] = []
    absent: list[str] = []
    mismatched: list[str] = []
    source_root_copied: list[dict[str, str]] = []
    source_root = clone / "Q25_A8_R10"
    source_root_origin = fixture_source.parent / "Q25_A8_R10"
    registry_hashes = {item["path"]: item["sha256"].lower() for item in entries}
    source_root_paths = [
        "data/accepted_market_data/runtime_v2/manifest.json",
        "data/accepted_market_data/runtime_v2/20261012.jsonl",
        "data/accepted_market_data/runtime_v2/20261013.jsonl",
        "data/derived_scenario/q25_a8_p2_recovered_track2_four_leg_quotes_v3_market_calibrated_r3_20261115/manifest.json",
        "data/derived_scenario/q25_a8_p2_recovered_track2_four_leg_quotes_v3_market_calibrated_r3_20261115/four_leg_quotes.jsonl",
        "data/derived_scenario/q25_a8_p2_recovered_track2_four_leg_quotes_v3_market_calibrated_r3_20261115/candidate_inputs.json",
        "config/validation_only/track2/synthetic_scenario_profile.market_calibrated.v2.json",
    ]
    for relative_text in source_root_paths:
        relative = Path(relative_text)
        source = source_root_origin / relative
        target = source_root / relative
        if not source.is_file():
            absent.append(f"Q25_A8_R10/{relative_text}")
            print(f"FIXTURE_ABSENT: Q25_A8_R10/{relative_text}")
            continue
        actual = sha256(source)
        expected = registry_hashes.get(relative_text)
        if expected is None:
            project_copy = clone_path / relative
            expected = sha256(project_copy) if project_copy.is_file() else None
        if expected is None or actual != expected:
            mismatched.append(f"Q25_A8_R10/{relative_text}")
            print(f"FIXTURE_SHA_MISMATCH: Q25_A8_R10/{relative_text} expected={expected} actual={actual}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if sha256(target) != expected:
            mismatched.append(f"Q25_A8_R10/{relative_text}")
            print(f"FIXTURE_COPY_SHA_MISMATCH: Q25_A8_R10/{relative_text}")
            continue
        source_root_copied.append({"path": f"Q25_A8_R10/{relative_text}", "sha256": expected})
    for item in entries:
        relative = Path(item["path"])
        target = (clone_path / relative).resolve()
        expected = item["sha256"].lower()
        source = None
        observed_hashes = []
        for candidate_root in fixture_sources:
            candidate = (candidate_root / relative).resolve()
            if not candidate.is_file():
                continue
            actual = sha256(candidate)
            observed_hashes.append(f"{candidate}:{actual}")
            if actual == expected:
                source = candidate
                break
        if source is None:
            if observed_hashes:
                mismatched.append(item["path"])
                print(f"FIXTURE_SHA_MISMATCH: {item['path']} expected={expected} candidates={' | '.join(observed_hashes)}")
            else:
                absent.append(item["path"])
                print(f"FIXTURE_ABSENT: {item['path']}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            target.chmod(stat.S_IREAD | stat.S_IWRITE)
        shutil.copyfile(source, target)
        target.chmod(stat.S_IREAD | stat.S_IWRITE)
        if sha256(target) != expected:
            mismatched.append(item["path"])
            print(f"FIXTURE_COPY_SHA_MISMATCH: {item['path']}")
            continue
        copied.append({"path": item["path"], "sha256": expected})

    result: dict[str, object] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "head": checked_head,
        "branch": "Project200",
        "environment": "fresh local clone at recorded HEAD + SHA-verified A22 working-tree source overlay + SHA-verified preserved fixture copies",
        "fixture_source": str(fixture_source),
        "fixtures_expected": len(entries),
        "fixtures_copied": len(copied),
        "external_source_root_files_expected": len(source_root_paths),
        "fixture_absent": absent,
        "fixture_sha_mismatch": mismatched,
        "external_source_root": "Q25_A8_R10 sibling fixture; exact original inputs copied with SHA verification",
        "external_source_root_files": source_root_copied,
        "working_tree_overlay_files": overlay,
        "working_tree_overlay_sha256": sha256(output_dir / "working_tree_overlay.json"),
        "code_overlay_files": code_overlay,
        "code_overlay_sha256": code_overlay_sha256,
        "pytest_exit_code": None,
        "pytest_summary": None,
        "pytest_skips": [],
    }
    if absent or mismatched:
        result["pytest_exit_code"] = 2
        result["pytest_summary"] = "NOT_RUN_FIXTURE_PREFLIGHT_FAILED"
    else:
        proc = run([sys.executable, "-m", "pytest", "-q", "-rs", "--junitxml", str(output_dir / "junit.xml")], clone_path)
        (output_dir / "pytest.stdout.txt").write_text(proc.stdout, encoding="utf-8")
        (output_dir / "pytest.stderr.txt").write_text(proc.stderr, encoding="utf-8")
        result["pytest_exit_code"] = proc.returncode
        result["pytest_summary"] = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "NO_SUMMARY"
        result["pytest_skips"] = [line.strip() for line in (proc.stdout + "\n" + proc.stderr).splitlines() if "SKIPPED" in line or "SKIP" in line]
        skip_rows = []
        for line in result["pytest_skips"]:
            cleaned = line.replace("\\", "/")
            parts = cleaned.split(":", 2)
            test_name = parts[0].removeprefix("SKIPPED [1] ").strip()
            line_number = parts[1].strip() if len(parts) > 1 else "UNVERIFIED"
            reason = parts[2].strip() if len(parts) > 2 else "REASON_NOT_PROVIDED"
            skip_rows.append(f"| {test_name} | {line_number} | {reason} |")
        skip_report = output_dir / "skip_audit.md"
        skip_report.write_text(
            "# A20 U0 — pytest skip audit\n\n"
            "| Test | Line | Reason |\n|---|---:|---|\n"
            + ("\n".join(skip_rows) if skip_rows else "| NONE | — | No skips |")
            + chr(10),
            encoding="utf-8",
        )
        stable_skip_report = repo / "reports" / "validation" / "A21_U0_PYTEST_FIXTURE_AND_SKIP_AUDIT_20261212.md"
        stable_skip_report.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(skip_report, stable_skip_report)
        result["skip_audit_report"] = str(stable_skip_report.relative_to(repo))
        result["skip_audit_sha256"] = sha256(stable_skip_report)
        result["junit_report_path"] = str(output_dir / "junit.xml")
        result["junit_report_sha256"] = sha256(output_dir / "junit.xml") if (output_dir / "junit.xml").is_file() else None
        summary_match = __import__("re").search(r"(\d+) passed(?:,\s*(\d+) failed)?(?:,\s*(\d+) skipped)?", str(result["pytest_summary"]))
        result["pytest_counts"] = {
            "passed": int(summary_match.group(1)) if summary_match else None,
            "failed": int(summary_match.group(2) or 0) if summary_match else None,
            "skipped": int(summary_match.group(3) or 0) if summary_match else None,
        }
    result["fixtures"] = copied
    (output_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"RESULT_FILE={output_dir / 'result.json'}")
    shutil.rmtree(clone, ignore_errors=True)
    print("CLEAN_CHECKOUT_CLEANED=True")
    return int(result["pytest_exit_code"] or 0)


if __name__ == "__main__":
    raise SystemExit(main())
