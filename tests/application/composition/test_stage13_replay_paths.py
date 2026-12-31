from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from application.composition.stage13_replay_paths import resolve_stage13_output_directory


def test_resolve_stage13_output_directory_uses_explicit_override(tmp_path: Path) -> None:
    override = tmp_path / "custom-run-output"
    actual = resolve_stage13_output_directory(tmp_path / "repo", "RUN-1", override)
    assert actual == override.resolve()


def test_resolve_stage13_output_directory_uses_canonical_default(tmp_path: Path) -> None:
    actual = resolve_stage13_output_directory(tmp_path, "RUN-1")
    assert actual == (tmp_path / "reports" / "validation" / "RUN_1").resolve()


@pytest.mark.skipif(os.name != "nt", reason="Stage13 supervisor is a Windows PowerShell script")
def test_stage13_supervisor_passes_output_directory_to_runner(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[3]
    supervisor = repo_root / "scripts" / "validation" / "stage13_replay_supervisor.ps1"
    runner_probe = tmp_path / "runner_probe.py"
    runner_probe.write_text(
        "import os\nfrom pathlib import Path\n"
        "output = Path(os.environ[\"A23_STAGE13_OUTPUT_DIRECTORY\"]).resolve()\n"
        "output.mkdir(parents=True, exist_ok=True)\n"
        "(output / \"runner_output_directory.txt\").write_text(str(output), encoding=\"utf-8\")\n",
        encoding="utf-8",
    )
    output_dir = tmp_path / "supervisor-output"
    result = subprocess.run(
        [
            "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(supervisor),
            "-RunId", "A23-STAGE13-OUTPUT-DIR-PROBE",
            "-RunnerPath", str(runner_probe),
            "-OutputDirectory", str(output_dir),
            "-IntervalSeconds", "1", "-StallSeconds", "5",
            "-MemoryLimitMB", "4096", "-MaxRestarts", "0", "-StopAfterBatches", "0",
        ],
        cwd=repo_root, capture_output=True, text=True, timeout=30, check=False,
    )
    assert result.returncode == 0, result.stdout + "\n" + result.stderr
    marker = output_dir / "runner_output_directory.txt"
    assert marker.exists()
    assert Path(marker.read_text(encoding="utf-8")) == output_dir.resolve()



def test_stage13_runner_periodic_progress_preserves_configuration_and_checkpoint_metadata() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    runner = repo_root / "scripts" / "validation" / "a23_stage13_portfolio_replay_runner.py"
    source = runner.read_text(encoding="utf-8")
    periodic = source.split("elif batches%25==0:", 1)[1].split("expected_s2_terminal_quote_rows", 1)[0]
    for field in (
        "initial_capital_krw",
        "option_master_contracts",
        "checkpoint_id",
        "checkpoint_sha256",
        "next_batch_index",
        "s1_event_count",
        "s1_dataset_sha256",
        "s2_terminal_quote_rows",
        "s4_terminal_quote_rows",
        "account_balances",
    ):
        assert field in periodic

def test_stage13_runner_final_progress_preserves_s1_and_checkpoint_metadata():
    source = Path("scripts/validation/a23_stage13_portfolio_replay_runner.py").read_text(encoding="utf-8")
    final_progress_writer = source.rsplit("dump('progress.json',{", 1)[1].split("\n except Exception:", 1)[0]

    assert "last_saved_checkpoint=checkpoint" in source
    assert "last_saved_checkpoint=saved" in source
    assert "'s1_input_evidence':s1_evidence" in source
    for field in (
        "'total_batches':5193",
        "'last_timestamp':batch.timestamp.isoformat()",
        "'checkpoint_id':",
        "'checkpoint_sha256':",
        "'next_batch_index':",
        "'s1_event_count':s1_evidence['event_count']",
        "'s1_dataset_sha256':s1_evidence['dataset_sha256']",
        "'option_master_contracts':",
        "'margin_cap':",
    ):
        assert field in final_progress_writer

def test_stage13_runner_supports_explicit_synthetic_initial_capital_for_matrix_runs():
    source = Path("scripts/validation/a23_stage13_portfolio_replay_runner.py").read_text(encoding="utf-8")

    assert "A23_STAGE13_INITIAL_CAPITAL_KRW" in source
    assert "STAGE13_INITIAL_CAPITAL_MUST_BE_POSITIVE_FINITE" in source
    assert "initial_capital=float(configured_initial_capital)" in source
    assert "capital_sweep_config" in source
    assert "margin_cap':'0.50'" in source

