from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter


def _write_dataset(root: Path, *, relative_path="20261008.jsonl", content=None):
    root.mkdir(parents=True, exist_ok=True)
    output = root / relative_path
    output.write_text(content if content is not None else "{}\n{}\n", encoding="utf-8")
    raw = output.read_bytes()
    manifest = {
        "schema": "reference-canonical-market-tick-v1",
        "synthetic": True,
        "provenance": "DERIVED_SCENARIO",
        "validation_only": True,
        "production_runtime_eligible": False,
        "identity_source_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "identity_policy": {
            "mode": "SYNTHETIC_ONLY",
            "synthetic_contract_id_namespace": "SYNTHETIC_CONTRACT:",
            "production_standard_instrument_id_assigned": False,
        },
        "rows": 2,
        "output_files": [{
            "path": relative_path,
            "rows": 2,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }],
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return manifest


def test_adapter_validates_every_output_file_hash_and_row_count(tmp_path):
    root = tmp_path / "dataset"
    _write_dataset(root)

    adapter = SyntheticReplayAdapter(root)

    assert adapter.manifest["rows"] == 2


def test_adapter_rejects_output_file_hash_mismatch(tmp_path):
    root = tmp_path / "dataset"
    _write_dataset(root)
    (root / "20261008.jsonl").write_text("tampered\n", encoding="utf-8")

    with pytest.raises(ValueError, match="SYNTHETIC_REPLAY_OUTPUT_FILE_BYTES_MISMATCH|SYNTHETIC_REPLAY_OUTPUT_FILE_SHA256_MISMATCH"):
        SyntheticReplayAdapter(root)


def test_adapter_rejects_output_file_path_traversal(tmp_path):
    root = tmp_path / "dataset"
    manifest = _write_dataset(root)
    manifest["output_files"][0]["path"] = "../outside.jsonl"
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="SYNTHETIC_REPLAY_OUTPUT_FILE_PATH_INVALID"):
        SyntheticReplayAdapter(root)


def test_adapter_rejects_output_file_row_count_mismatch(tmp_path):
    root = tmp_path / "dataset"
    manifest = _write_dataset(root)
    manifest["output_files"][0]["rows"] = 1
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="SYNTHETIC_REPLAY_OUTPUT_FILE_ROWS_MISMATCH"):
        SyntheticReplayAdapter(root)
