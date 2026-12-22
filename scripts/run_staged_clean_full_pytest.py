from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
import xml.etree.ElementTree as ET
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def disk_space_preflight(write_drive: str, *, min_write_bytes: int = 5 * 1024 * 1024 * 1024) -> list[str]:
    free = shutil.disk_usage(write_drive).free
    if free < min_write_bytes:
        print(f"INSUFFICIENT_DISK_SPACE: {write_drive}, {free}")
        return [write_drive]
    return []


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, env=env, text=True, capture_output=True, check=False)


def partition_nodeids(nodeids: list[str], *, max_nodes_per_stage: int = 10) -> list[tuple[str, list[str]]]:
    if max_nodes_per_stage < 1:
        raise ValueError("MAX_NODES_PER_STAGE_MUST_BE_POSITIVE")
    grouped: dict[str, list[str]] = {}
    for nodeid in nodeids:
        if not nodeid.startswith("tests/") or "::" not in nodeid:
            raise ValueError(f"UNSUPPORTED_NODEID: {nodeid}")
        path = nodeid.split("::", 1)[0]
        grouped.setdefault(path, []).append(nodeid)
    stages: list[tuple[str, list[str]]] = []
    for path in sorted(grouped):
        items = grouped[path]
        for offset in range(0, len(items), max_nodes_per_stage):
            chunk_number = offset // max_nodes_per_stage + 1
            label = f"{path}__chunk_{chunk_number:03d}"
            stages.append((label, items[offset:offset + max_nodes_per_stage]))
    return stages


def build_pytest_env(temp_root: Path) -> dict[str, str]:
    temp_root.mkdir(parents=True, exist_ok=True)
    pycache_root = temp_root / "PythonCache"
    pycache_root.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["TEMP"] = str(temp_root)
    env["TMP"] = str(temp_root)
    env["PYTHONPYCACHEPREFIX"] = str(pycache_root)
    return env


def terminate_process_tree(proc: subprocess.Popen[str]) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, text=True, check=False)
    else:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True, text=True, check=False)
        else:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        proc.kill()
        proc.wait()


A20_OVERLAY_FILES = [
    "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.json",
    "reports/validation/A23_B81_PARAMETER_DISPOSITION_20261216.md",
    "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.json",
    "reports/validation/A23_FILE_ONLY_195_USER_DECISION_TRIAGE_20261216.md",
    "contracts/order_quantity_limit.py",
    "scripts/run_staged_clean_full_pytest.py",
    "tests/a23/test_order_quantity_limit.py",
    "tests/a23/test_b81_parameter_disposition.py",
    "tests/a23/test_file_only_user_decision_triage.py",
    "tests/a23/test_applied_limits_ui_contract.py",
    "tests/a23/test_a23_registry_current_state.py",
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
    "config/synthetic/a23_stage8_temporal_strategy_scenarios_v1.json",
    "verification/a23_stage8_temporal_market_data.py",
    "tests/verification/test_a23_stage8_temporal_market_data.py",
    "tests/verification/test_a23_stage8_temporal_runtime_delivery.py",
    "reports/evidence/A23/stage8_20261222/temporal_market_data.json",
    "reports/validation/A23_STAGE8_TEMPORAL_NATURAL_SIGNAL_REPORT_20261222.md",
]


def overlay_working_tree(repo: Path, clone_path: Path, output_dir: Path) -> list[dict[str, str]]:
    changed = run(["git", "diff", "--name-only", "HEAD"], repo)
    tracked_paths = {line.strip() for line in changed.stdout.splitlines() if line.strip()}
    untracked = run(["git", "ls-files", "--others", "--exclude-standard"], repo)
    tracked_paths.update(line.strip() for line in untracked.stdout.splitlines() if line.strip())
    allowed_roots = ("interfaces/control_tower/", "application/", "contracts/", "core/", "environments/", "shared/", "config/", "scripts/", "tests/", "docs/", "README.md", "AGENTS.md")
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
    parser.add_argument("--stage-timeout", type=int, default=180)
    parser.add_argument("--nodes-per-stage", type=int, default=10)
    args = parser.parse_args()
    if args.stage_timeout < 1 or args.nodes_per_stage < 1:
        parser.error("--stage-timeout and --nodes-per-stage must be positive")
    repo = args.repo.resolve()
    a23_root = Path(os.environ.get("PROJECT200_A23_ROOT", r"D:\A23")).resolve()
    temp_root = Path(os.environ.get("PROJECT200_TEMP_ROOT", str(a23_root / "Temp"))).resolve()
    output_dir = (args.output_dir or (repo / "reports" / "evidence" / "A23" / "staged_full_pytest")).resolve()
    if not a23_root.drive or not temp_root.drive or not output_dir.drive or temp_root.drive.casefold() != "d:" or output_dir.drive.casefold() != "d:":
        print(f"D_ONLY_PATH_PREFLIGHT_FAILED temp={temp_root} output={output_dir}")
        return 2
    if disk_space_preflight("D:\\"):
        print("D_ONLY_DISK_PREFLIGHT_FAILED")
        return 2
    temp_root.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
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
    code_overlay = [item for item in overlay if item["path"].startswith(("application/", "interfaces/", "scripts/", "tests/", "contracts/", "core/", "environments/", "shared/", "config/"))]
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
        "environment": "fresh local clone at recorded HEAD + SHA-verified working-tree source overlay + SHA-verified preserved fixture copies",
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
        env = build_pytest_env(temp_root)
        collect_command = [sys.executable, "-m", "pytest", "--collect-only", "-q"]
        collect_started = datetime.now(timezone.utc).isoformat()
        collected = run(collect_command, clone_path, env=env)
        collect_finished = datetime.now(timezone.utc).isoformat()
        (output_dir / "pytest_nodeids.txt").write_text(collected.stdout, encoding="utf-8")
        if collected.returncode:
            result["pytest_exit_code"] = collected.returncode
            result["pytest_summary"] = "NOT_RUN_NODEID_COLLECTION_FAILED"
        else:
            nodeids = [line.strip() for line in collected.stdout.splitlines() if line.strip().startswith("tests/") and "::" in line]
            groups = partition_nodeids(nodeids, max_nodes_per_stage=args.nodes_per_stage)
            if not nodeids or sum(len(expected) for _, expected in groups) != len(nodeids):
                raise RuntimeError(f"NODEID_PARTITION_MISMATCH: collected={len(nodeids)}")
            stages = []
            out_parts = []
            err_parts = []
            aggregate = ET.Element("testsuites")
            progress = output_dir / "stage_progress.json"
            for index, (group, expected) in enumerate(groups, 1):
                slug = group.replace("/", "_").replace("\\", "_").replace(":", "_")
                out_path = output_dir / f"stage_{index:02d}_{slug}.stdout.txt"
                err_path = output_dir / f"stage_{index:02d}_{slug}.stderr.txt"
                junit_path = output_dir / f"stage_{index:02d}_{slug}.junit.xml"
                base_temp = Path(tempfile.mkdtemp(prefix=f"p{index:03d}-", dir=temp_root))
                command = [sys.executable, "-m", "pytest", "-q", "-rs", "--basetemp", str(base_temp), "--junitxml", str(junit_path), *expected]
                started = datetime.now(timezone.utc).isoformat()
                tick = time.monotonic()
                timed_out = False
                with out_path.open("w", encoding="utf-8") as out, err_path.open("w", encoding="utf-8") as err:
                    proc = subprocess.Popen(
                        command, cwd=clone_path, env=env, text=True, stdout=out, stderr=err,
                        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
                        start_new_session=(os.name != "nt"),
                    )
                    while proc.poll() is None:
                        elapsed = time.monotonic() - tick
                        progress.write_text(json.dumps({"active_stage": group, "stage": index, "stages": len(groups), "elapsed_seconds": round(elapsed, 1), "timeout_seconds": args.stage_timeout, "completed": len(stages)}, indent=2) + "\n", encoding="utf-8")
                        if elapsed > args.stage_timeout:
                            timed_out = True
                            terminate_process_tree(proc)
                            break
                        time.sleep(0.5)
                    exit_code = proc.returncode if proc.returncode is not None else 124
                out_text = out_path.read_text(encoding="utf-8", errors="replace")
                err_text = err_path.read_text(encoding="utf-8", errors="replace")
                out_parts.append(f"===== STAGE {index}/{len(groups)} {group} exit={exit_code} timeout={timed_out} =====\n{out_text}")
                err_parts.append(f"===== STAGE {index}/{len(groups)} {group} =====\n{err_text}")
                counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
                if junit_path.is_file():
                    root = ET.parse(junit_path).getroot()
                    suites = list(root) if root.tag == "testsuites" else [root]
                    for suite in suites:
                        for key in counts:
                            counts[key] += int(suite.attrib.get(key, "0"))
                        aggregate.append(suite)
                record = {"stage": group, "index": index, "expected_nodeids": len(expected), "counts": counts, "exit_code": exit_code, "timed_out": timed_out, "duration_seconds": round(time.monotonic()-tick,2), "started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(), "command": command, "stdout": str(out_path), "stderr": str(err_path), "junit": str(junit_path)}
                stages.append(record)
                progress.write_text(json.dumps({"active_stage": None, "completed": len(stages), "stages": len(groups), "last_stage": record}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(f"STAGE {index}/{len(groups)} {group}: exit={exit_code}, tests={counts['tests']}, failures={counts['failures']}, errors={counts['errors']}, skipped={counts['skipped']}, timeout={timed_out}")
            totals = {key: sum(item["counts"][key] for item in stages) for key in ("tests", "failures", "errors", "skipped")}
            passed = totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"]
            count_mismatch = totals["tests"] != len(nodeids)
            failed_stage = any(item["exit_code"] != 0 or item["timed_out"] for item in stages)
            exit_code = 1 if count_mismatch or failed_stage else 0
            for key, value in totals.items(): aggregate.set(key, str(value))
            ET.ElementTree(aggregate).write(output_dir / "junit.xml", encoding="utf-8", xml_declaration=True)
            (output_dir / "pytest.stdout.txt").write_text("\n".join(out_parts), encoding="utf-8")
            (output_dir / "pytest.stderr.txt").write_text("\n".join(err_parts), encoding="utf-8")
            (output_dir / "stage_results.json").write_text(json.dumps(stages, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            result["pytest_exit_code"] = exit_code
            result["pytest_summary"] = f"{passed} passed / {totals['failures']+totals['errors']} failed-or-error / {totals['skipped']} skipped / {totals['tests']} total"
            result["pytest_counts"] = {"passed": passed, "failed": totals["failures"], "errors": totals["errors"], "skipped": totals["skipped"], "total": totals["tests"]}
            result["nodeid_collection"] = {"command": collect_command, "started_utc": collect_started, "finished_utc": collect_finished, "count": len(nodeids), "partitioned": sum(len(expected) for _, expected in groups), "stage_count": len(groups)}
            result["pytest_stages"] = stages
            result["stage_timeout_seconds"] = args.stage_timeout
            result["nodes_per_stage"] = args.nodes_per_stage
            result["count_mismatch"] = count_mismatch
            result["pytest_skips"] = [line.strip() for line in ("\n".join(out_parts+err_parts)).splitlines() if "SKIPPED" in line or "SKIP" in line]
            skip_rows = [f"| {line} | - | collected skip |" for line in result["pytest_skips"]]
            skip_report = output_dir / "skip_audit.md"
            skip_report.write_text("# Staged pytest skip audit\n\n| Test | Line | Reason |\n|---|---:|---|\n" + ("\n".join(skip_rows) if skip_rows else "| NONE | - | No skips |") + "\n", encoding="utf-8")
            result["junit_report_path"] = str(output_dir / "junit.xml")
            result["junit_report_sha256"] = sha256(output_dir / "junit.xml")
            result["skip_audit_report"] = str(skip_report)
            result["skip_audit_sha256"] = sha256(skip_report)
            result["stage_progress_path"] = str(progress)
            result["stage_results_path"] = str(output_dir / "stage_results.json")
            result["environment"] = f"D-drive clean clone; SHA-verified working-tree overlay and preserved fixtures; serial node-batched pytest subprocesses (max {args.nodes_per_stage} node IDs/stage); per-stage {args.stage_timeout}-second timeout; TEMP/TMP/PYTHONPYCACHEPREFIX/basetemp/output on D:"
    result["fixtures"] = copied
    (output_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"RESULT_FILE={output_dir / 'result.json'}")
    shutil.rmtree(clone, ignore_errors=True)
    print("CLEAN_CHECKOUT_CLEANED=True")
    return int(result["pytest_exit_code"] or 0)


if __name__ == "__main__":
    raise SystemExit(main())
