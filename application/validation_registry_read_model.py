"""Read-only application projection of the machine-readable validation registry."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import yaml


class ValidationRegistryReadModel:
    def __init__(self, repo_root: Path | None = None) -> None:
        self._root = (repo_root or Path(__file__).resolve().parents[1]).resolve()
        self._registry_path = self._root / "status" / "validation_registry.v1.json"

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def _flatten_parameter_values(value: Any, prefix: str = "") -> dict[str, str]:
        flattened: dict[str, str] = {}
        if isinstance(value, dict):
            for key, child in value.items():
                next_prefix = f"{prefix}.{key}" if prefix else str(key)
                flattened.update(ValidationRegistryReadModel._flatten_parameter_values(child, next_prefix))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                flattened.update(ValidationRegistryReadModel._flatten_parameter_values(child, f"{prefix}[{index}]"))
        else:
            flattened[prefix] = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
        return flattened

    def _current_head(self) -> str | None:
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=self._root,
                text=True,
                capture_output=True,
                timeout=3,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        return result.stdout.strip() if result.returncode == 0 else None

    def build(self) -> dict[str, Any]:
        if not self._registry_path.is_file():
            return {
                "status": "NOT_PROVIDED",
                "source_label": "NOT_PROVIDED",
                "overall_verdict": "NOT_READY_FOR_LIVE",
                "stale": True,
                "registry_integrity": "NOT_PROVIDED",
                "current_head": self._current_head(),
                "strategies": {},
                "defects": [],
                "open_mismatches": [],
                "gates": {},
                "global_facts": {},
            }

        registry = json.loads(self._registry_path.read_text(encoding="utf-8"))
        current_head = self._current_head()
        generated_head = registry.get("generated_head")
        head_mismatch = not current_head or not generated_head or current_head != generated_head
        pytest_metadata = registry.get("global_facts", {}).get("last_full_pytest", {})
        code_overlay_files = pytest_metadata.get("code_overlay_files", [])
        code_overlay_verified = bool(code_overlay_files) and all(
            (self._root / item.get("path", "")).is_file()
            and self._sha256(self._root / item.get("path", "")) == item.get("sha256")
            for item in code_overlay_files
        )
        stale = head_mismatch and not code_overlay_verified

        sidecar = self._registry_path.with_suffix(self._registry_path.suffix + ".sha256")
        expected_hash = sidecar.read_text(encoding="ascii").split()[0] if sidecar.is_file() else None
        actual_hash = self._sha256(self._registry_path)
        integrity = "PASS" if expected_hash == actual_hash else "STALE"
        parameter_path = self._root / "config" / "USER_PARAMETERS.yaml"
        parameter_schema_path = self._root / "config" / "user_parameters.schema.yaml"
        current_parameter_hash = self._sha256(parameter_path) if parameter_path.is_file() else None
        current_schema_hash = self._sha256(parameter_schema_path) if parameter_schema_path.is_file() else None
        parameter_hash_changed = current_parameter_hash != registry.get("parameter_file_sha256")
        parameter_schema_changed = current_schema_hash != registry.get("parameter_schema_sha256")
        changed_parameter_paths: list[str] = []
        try:
            current_values = self._flatten_parameter_values(yaml.safe_load(parameter_path.read_text(encoding="utf-8")))
            previous_values = registry.get("parameter_snapshot", {})
            changed_parameter_paths = sorted(
                key for key in set(current_values) | set(previous_values)
                if current_values.get(key) != previous_values.get(key)
            )
        except (OSError, yaml.YAMLError, TypeError):
            changed_parameter_paths = ["UNVERIFIED_PARAMETER_SNAPSHOT"]
        all_strategy_ids = list(registry.get("strategies", {}).keys())
        affected_strategies: set[str] = set()
        if parameter_schema_changed or "UNVERIFIED_PARAMETER_SNAPSHOT" in changed_parameter_paths:
            affected_strategies.update(all_strategy_ids)
        else:
            for changed_path in changed_parameter_paths:
                matches = [sid for sid in all_strategy_ids if changed_path.startswith(sid + ".") or f".{sid}." in changed_path]
                if matches:
                    affected_strategies.update(matches)
                elif "GLOBAL" in changed_path:
                    affected_strategies.update(all_strategy_ids)
                else:
                    affected_strategies.update(all_strategy_ids)
        parameter_stale_strategies = sorted(affected_strategies)

        evidence_stale = 0
        for group in [*registry.get("strategies", {}).values(), *registry.get("defects", [])]:
            for item in group.get("evidence", []):
                path = self._root / item.get("path", "")
                if not path.is_file() or not item.get("sha256") or self._sha256(path) != item["sha256"]:
                    item["verification"] = "STALE"
                    evidence_stale += 1
                elif stale:
                    item["verification"] = "STALE"
                    evidence_stale += 1

        strategies = registry.get("strategies", {})
        for sid in parameter_stale_strategies:
            strategies[sid]["parameter_revalidation_status"] = "RE-VERIFY_REQUIRED"
        return {
            **registry,
            "strategies": strategies,
            "status": "STALE" if stale or integrity != "PASS" or evidence_stale or parameter_hash_changed or parameter_schema_changed else "CURRENT",
            "source_label": "SYNTHETIC",
            "current_head": current_head,
            "head_relation": "MATCH" if not head_mismatch else ("CODE_OVERLAY_VERIFIED" if code_overlay_verified else "STALE"),
            "code_overlay_verified": code_overlay_verified,
            "code_overlay_file_count": len(code_overlay_files),
            "registry_integrity": integrity,
            "stale": stale or integrity != "PASS" or evidence_stale > 0 or parameter_hash_changed or parameter_schema_changed,
            "stale_evidence_count": evidence_stale,
            "parameter_file_sha256": current_parameter_hash,
            "parameter_hash_changed": parameter_hash_changed,
            "parameter_schema_changed": parameter_schema_changed,
            "parameter_changed_paths": changed_parameter_paths,
            "parameter_revalidation_status": "RE-VERIFY_REQUIRED" if parameter_stale_strategies else ("PARAMETER_FILE_CHANGED_NO_VALUE_DIFF" if parameter_hash_changed else "CURRENT"),
            "parameter_stale_strategies": parameter_stale_strategies,
            "read_only": True,
        }
