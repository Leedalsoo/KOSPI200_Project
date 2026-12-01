from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from support.data_registry import (
    DataRegistryError,
    cleanup_registered_inputs,
    materialize_registered_inputs,
)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _registry(tmp_path: Path, rel: str, source: Path) -> Path:
    registry = tmp_path / "registry.json"
    registry.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "entries": [{"path": rel, "sha256": _sha(source)}],
            }
        ),
        encoding="utf-8",
    )
    return registry


def test_registry_materializes_only_missing_sha_verified_files_and_cleans_them(tmp_path):
    source_root = tmp_path / "source"
    repo_root = tmp_path / "checkout"
    source = source_root / "data" / "sample.jsonl"
    source.parent.mkdir(parents=True)
    source.write_text('{"ok":true}\n', encoding="utf-8")
    repo_root.mkdir()
    marker = repo_root / ".pytest_cache" / "registry.json"

    created = materialize_registered_inputs(
        repo_root,
        [source_root],
        _registry(tmp_path, "data/sample.jsonl", source),
        marker_path=marker,
    )

    target = repo_root / "data" / "sample.jsonl"
    assert created == [{"path": "data/sample.jsonl", "sha256": _sha(source)}]
    assert _sha(target) == _sha(source)
    assert cleanup_registered_inputs(repo_root, marker) == []
    assert not target.exists()


def test_registry_preserves_existing_matching_file(tmp_path):
    source_root = tmp_path / "source"
    repo_root = tmp_path / "checkout"
    source = source_root / "data" / "sample.jsonl"
    target = repo_root / "data" / "sample.jsonl"
    source.parent.mkdir(parents=True)
    target.parent.mkdir(parents=True)
    source.write_text("same\n", encoding="utf-8")
    target.write_bytes(source.read_bytes())
    marker = repo_root / ".pytest_cache" / "registry.json"

    created = materialize_registered_inputs(
        repo_root,
        [source_root],
        _registry(tmp_path, "data/sample.jsonl", source),
        marker_path=marker,
    )

    assert created == []
    assert target.is_file()
    assert not marker.exists()


def test_registry_refuses_to_overwrite_mismatched_checkout_file(tmp_path):
    source_root = tmp_path / "source"
    repo_root = tmp_path / "checkout"
    source = source_root / "data" / "sample.jsonl"
    target = repo_root / "data" / "sample.jsonl"
    source.parent.mkdir(parents=True)
    target.parent.mkdir(parents=True)
    source.write_text("expected\n", encoding="utf-8")
    target.write_text("different\n", encoding="utf-8")

    with pytest.raises(DataRegistryError, match="refusing overwrite"):
        materialize_registered_inputs(
            repo_root,
            [source_root],
            _registry(tmp_path, "data/sample.jsonl", source),
        )
    assert target.read_text(encoding="utf-8") == "different\n"


def test_registry_rejects_unsafe_paths(tmp_path):
    source_root = tmp_path / "source"
    repo_root = tmp_path / "checkout"
    source = source_root / "sample.jsonl"
    source_root.mkdir()
    source.write_text("data\n", encoding="utf-8")
    registry = _registry(tmp_path, "../outside.jsonl", source)

    with pytest.raises(DataRegistryError, match="unsafe registry path"):
        materialize_registered_inputs(repo_root, [source_root], registry)
def test_registry_cleanup_removes_readonly_temporary_copy(tmp_path):
    source_root = tmp_path / "source"
    repo_root = tmp_path / "checkout"
    source = source_root / "data" / "sample.jsonl"
    source.parent.mkdir(parents=True)
    source.write_text("readonly\n", encoding="utf-8")
    marker = repo_root / ".pytest_cache" / "registry.json"

    materialize_registered_inputs(
        repo_root,
        [source_root],
        _registry(tmp_path, "data/sample.jsonl", source),
        marker_path=marker,
    )
    target = repo_root / "data" / "sample.jsonl"
    target.chmod(0o444)

    assert cleanup_registered_inputs(repo_root, marker) == []
    assert not target.exists()
def test_registry_preserves_modified_temp_copy_and_keeps_cleanup_marker(tmp_path):
    source_root = tmp_path / "source"
    repo_root = tmp_path / "checkout"
    source = source_root / "data" / "sample.jsonl"
    source.parent.mkdir(parents=True)
    source.write_text("original\n", encoding="utf-8")
    marker = repo_root / ".pytest_cache" / "registry.json"

    materialize_registered_inputs(
        repo_root,
        [source_root],
        _registry(tmp_path, "data/sample.jsonl", source),
        marker_path=marker,
    )
    target = repo_root / "data" / "sample.jsonl"
    target.write_text("modified by test\n", encoding="utf-8")

    preserved = cleanup_registered_inputs(repo_root, marker)

    assert preserved == ["data/sample.jsonl"]
    assert marker.is_file()
    assert target.read_text(encoding="utf-8") == "modified by test\n"
    with pytest.raises(DataRegistryError, match="modified and cannot be safely cleaned"):
        materialize_registered_inputs(
            repo_root,
            [source_root],
            _registry(tmp_path, "data/sample.jsonl", source),
            marker_path=marker,
        )
    assert target.read_text(encoding="utf-8") == "modified by test\n"
    assert marker.is_file()