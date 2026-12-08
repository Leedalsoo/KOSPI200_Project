"""Local-only Control Tower service for USER_PARAMETERS.yaml.

The service reads all A/B and C reference values, validates drafts in memory,
and writes only config/USER_PARAMETERS.yaml after explicit confirmation.
It never applies sync, edits manifests, commits, or pushes.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

import yaml

from scripts.sync_user_parameters import (
    equivalent,
    get_path as get_source_path,
    parse_source,
    replace_text_value,
)
from scripts.validate_user_parameters import (
    FORBIDDEN_KEYS,
    get_path,
    risk_chain_ok,
    strategy_constraints_ok,
    type_ok,
)

ROOT = Path(__file__).resolve().parents[2]
USER_PATH = ROOT / "config" / "USER_PARAMETERS.yaml"
SCHEMA_PATH = ROOT / "config" / "user_parameters.schema.yaml"
MANIFEST_PATH = ROOT / "config" / "strategies" / "strategy-manifest.v1.json"
USER_RELATIVE_PATH = "config/USER_PARAMETERS.yaml"

_EXTRA_FORBIDDEN_PARTS = {
    "entry_enabled", "exit_enabled", "scheduler", "scheduler_enabled",
    "auth", "authentication", "token", "secret", "credential",
    "api_key", "password", "kill_switch", "panic_halt", "order_enabled",
    "live", "real_vts", "kis",
}
_OPERATIONAL_RISK_PARTS = {
    "max_order_qty", "max_margin_utilization_ratio", "max_loss_krw",
    "daily_risk_krw", "weekly_risk_krw", "concurrent_risk_krw",
    "capital_krw", "계좌자본_원",
}


class UserParametersServiceError(ValueError):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.status = status


class UserParametersService:
    """Read, validate, preview and explicitly save the one approved YAML file."""

    def __init__(
        self,
        root: Path = ROOT,
        user_path: Path | None = None,
        schema_path: Path | None = None,
    ):
        self.root = Path(root)
        self.user_path = Path(user_path) if user_path else self.root / USER_RELATIVE_PATH
        self.schema_path = Path(schema_path) if schema_path else self.root / "config" / "user_parameters.schema.yaml"
        self.manifest_path = self.root / "config" / "strategies" / "strategy-manifest.v1.json"

    def _load(self) -> tuple[str, dict[str, Any], dict[str, Any]]:
        try:
            raw = self.user_path.read_bytes().decode("utf-8")
            user = yaml.safe_load(raw)
            schema = yaml.safe_load(self.schema_path.read_bytes().decode("utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            raise UserParametersServiceError("USER_PARAMETERS_READ_FAILED", str(exc), 503) from exc
        if not isinstance(user, dict) or not isinstance(schema, dict):
            raise UserParametersServiceError("USER_PARAMETERS_SCHEMA_INVALID", "USER_PARAMETERS.yaml or schema is not a mapping.", 503)
        return raw, user, schema

    @staticmethod
    def _is_forbidden_path(path: str) -> bool:
        parts = [part.lower() for part in path.split(".")]
        if any(part in FORBIDDEN_KEYS or part in _EXTRA_FORBIDDEN_PARTS for part in parts):
            return True
        joined = ".".join(parts)
        return any(token in joined for token in ("real_vts", "live_api", "order_submission", "scheduler", "credential", "api_key"))

    @staticmethod
    def _is_operational_risk_path(path: str) -> bool:
        if path == "공통_계좌_위험.계좌자본_원":
            return True
        parts = [part.lower() for part in path.split(".")]
        if len(parts) >= 3 and parts[0] == "공통_실행" and parts[1] == "global":
            key = parts[-1]
            return (
                key in _OPERATIONAL_RISK_PARTS
                or "margin_utilization" in key
                or "loss_limit" in key
                or "risk_krw" in key
                or "capital" in key
            )
        return False

    def _editability(self, path: str, spec: dict[str, Any]) -> tuple[bool, str | None]:
        if spec.get("classification") not in {"A", "B"}:
            return False, "REFERENCE_ONLY"
        if self._is_forbidden_path(path):
            return False, "SAFETY_SWITCH_FORBIDDEN"
        if self._is_operational_risk_path(path):
            return False, "OPERATIONAL_CAPITAL_OR_RISK_READ_ONLY"
        sync_mode = spec.get("sync_mode", "blocked")
        if sync_mode == "local_only":
            return True, None
        if sync_mode == "mapped" and spec.get("runtime_configurable") is True and spec.get("targets"):
            return True, None
        return False, spec.get("blocked_reason") or "T4_INJECTION_PATH_NOT_CONFIRMED"

    @staticmethod
    def _set_path(obj: dict[str, Any], dotted: str, value: Any) -> None:
        parts = dotted.split(".")
        current = obj
        for part in parts[:-1]:
            current = current[part]
        current[parts[-1]] = value

    def _validate_document(self, user: dict[str, Any], schema: dict[str, Any]) -> tuple[list[str], list[str]]:
        errors: list[str] = []
        warnings: list[str] = []
        params = schema["parameters"]
        for path, spec in params.items():
            try:
                value = get_path(user, path)
            except (KeyError, TypeError):
                errors.append(f"필수 항목 누락: {path}")
                continue
            if not type_ok(value, spec):
                errors.append(f"자료형 오류: {path} expected={spec['type']}")
                continue
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                lo, hi = spec.get("minimum"), spec.get("maximum")
                if lo is not None and value < lo:
                    errors.append(f"허용 범위 미달: {path}={value} < {lo}")
                if hi is not None and value > hi:
                    errors.append(f"허용 범위 초과: {path}={value} > {hi}")
            if spec.get("enum") and value not in spec["enum"]:
                errors.append(f"허용되지 않은 선택값: {path}={value!r}")
        risk = user.get("공통_계좌_위험", {})
        if not risk_chain_ok(risk):
            errors.append("위험 한도 단조성 위반: pair ≤ concurrent ≤ daily ≤ weekly ≤ drawdown")
        if not strategy_constraints_ok(user):
            errors.append("전략 상호 제약 위반: S3 Z 관계 또는 S8 DTE 관계")
        for key, limit, label in (
            ("pair_max_loss_ratio", 0.01, "pair 최대 손실률 1%"),
            ("concurrent_total_risk_ratio", 0.02, "동시 총 위험률 2%"),
            ("daily_loss_limit_ratio", 0.02, "일 손실 한도 2%"),
            ("weekly_loss_limit_ratio", 0.05, "주 손실 한도 5%"),
        ):
            if isinstance(risk.get(key), (int, float)) and risk[key] > limit:
                warnings.append(f"주의: {label} 초과")
        c_rows = user.get("수정_불필요_참고", {}).get("항목", [])
        c_by_id = {row.get("id"): row for row in c_rows if isinstance(row, dict)}
        if len(c_by_id) != len(schema.get("c_reference", [])):
            errors.append("C 참고 항목 수/중복 오류")
        for ref in schema.get("c_reference", []):
            expected = {
                "id": ref["id"],
                "value": ref.get("value"),
                "unit": ref.get("unit") or "미확인",
                "source": ref.get("source", ""),
            }
            if c_by_id.get(ref["id"]) != expected:
                errors.append(f"C 읽기 전용 행 변경 또는 누락: {ref['id']}")
        return errors, warnings

    def _capital_state(self, user: dict[str, Any]) -> dict[str, Any]:
        capital = user.get("공통_계좌_위험", {}).get("계좌자본_원")
        return {
            "capital_krw": capital,
            "new_entries_allowed": 0,
            "status": "FAIL_CLOSED_CAPITAL_NULL" if capital is None else "VALIDATION_ONLY_NO_ENTRIES",
        }

    def _monotonicity(self, user: dict[str, Any]) -> dict[str, Any]:
        risk = user["공통_계좌_위험"]
        chain = [
            {"key": "pair_max_loss_ratio", "value": risk["pair_max_loss_ratio"]},
            {"key": "concurrent_total_risk_ratio", "value": risk["concurrent_total_risk_ratio"]},
            {"key": "daily_loss_limit_ratio", "value": risk["daily_loss_limit_ratio"]},
            {"key": "weekly_loss_limit_ratio", "value": risk["weekly_loss_limit_ratio"]},
            {"key": "max_drawdown_stop_ratio", "value": risk["max_drawdown_stop_ratio"]},
        ]
        return {"status": "PASS" if risk_chain_ok(risk) else "BLOCK", "chain": chain}

    @staticmethod
    def _get_target_value(target_obj: Any, dotted: str) -> Any:
        parts = dotted.split(".")
        current = target_obj
        if len(parts) >= 2 and parts[0] == "strategies" and isinstance(current.get("strategies"), list):
            strategy_id = parts[1]
            current = next(item for item in current["strategies"] if item.get("strategy_id") == strategy_id)
            parts = parts[2:]
        for part in parts:
            current = current[part]
        return current

    def _sync_preview(self, changes: dict[str, Any], user: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
        try:
            manifest = json.loads(self.manifest_path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            manifest = {}
        rows: list[dict[str, Any]] = []
        for path, desired in changes.items():
            spec = schema["parameters"][path]
            mode = spec.get("sync_mode", "blocked")
            if mode == "local_only":
                rows.append({"parameter": path, "status": "LOCAL_ONLY", "before": get_path(user, path), "after": desired})
                continue
            if mode != "mapped":
                rows.append({"parameter": path, "status": "BLOCKED_NO_SYNC_PATH", "before": get_path(user, path), "after": desired})
                continue
            for target in spec.get("targets", []):
                relpath = target["path"]
                if relpath != "config/strategies/strategy-manifest.v1.json" and not relpath.startswith("config/validation_only/"):
                    rows.append({"parameter": path, "status": "BLOCKED_UNSUPPORTED_TARGET", "target": relpath})
                    continue
                try:
                    target_obj = manifest if relpath == "config/strategies/strategy-manifest.v1.json" else parse_source(self.root / relpath)
                    before = self._get_target_value(target_obj, target["key"])
                    rows.append({
                        "parameter": path,
                        "status": "NO_DIFF" if equivalent(before, desired) else "WOULD_UPDATE",
                        "target": relpath,
                        "target_key": target["key"],
                        "before": before,
                        "after": desired,
                    })
                except (OSError, KeyError, TypeError, ValueError) as exc:
                    rows.append({"parameter": path, "status": "BLOCKED_TARGET_READ", "target": relpath, "detail": str(exc)})
        return {
            "label": "SYNC_DRY_RUN_PREVIEW_ONLY",
            "diff_count": sum(row.get("status") == "WOULD_UPDATE" for row in rows),
            "rows": rows,
            "sync_applied": False,
        }

    def _last_commit_impact(self, user: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
        try:
            head = subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"],
                cwd=self.root, capture_output=True, text=True, encoding="utf-8", check=True,
            ).stdout.strip()
            old_text = subprocess.run(
                ["git", "show", "HEAD:config/USER_PARAMETERS.yaml"],
                cwd=self.root, capture_output=True, text=True, encoding="utf-8", check=True,
            ).stdout
            old_user = yaml.safe_load(old_text)
        except (OSError, subprocess.CalledProcessError):
            return {"head": None, "status": "UNAVAILABLE", "changes": []}
        changes = []
        for path, spec in schema["parameters"].items():
            try:
                before, after = get_path(old_user, path), get_path(user, path)
            except (KeyError, TypeError):
                continue
            if before != after:
                changes.append({
                    "path": path, "before": before, "after": after,
                    "strategy": spec.get("strategy", path.split(".")[0]),
                    "revalidation_scope": spec.get("revalidation_scope", "영향 분석 필요"),
                })
        return {"head": head, "status": "CHANGES" if changes else "NO_PARAMETER_VALUE_CHANGES", "changes": changes}

    def _scalar(self, value: Any) -> str:
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return repr(value)
        if isinstance(value, str):
            return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        raise UserParametersServiceError("SCALAR_VALUE_REQUIRED", "Only scalar YAML values can be edited.")

    def get_read_model(self) -> dict[str, Any]:
        _, user, schema = self._load()
        errors, warnings = self._validate_document(user, schema)
        params = []
        for path, spec in schema["parameters"].items():
            value = get_path(user, path)
            editable, reason = self._editability(path, spec)
            params.append({
                "path": path,
                "strategy": spec.get("strategy", path.split(".")[0]),
                "key": spec.get("key", path.split(".")[-1]),
                "value": value,
                "type": spec.get("type"),
                "enum": spec.get("enum"),
                "unit": spec.get("unit"),
                "minimum": spec.get("minimum"),
                "maximum": spec.get("maximum"),
                "meaning": spec.get("meaning"),
                "impact_up": spec.get("impact_up"),
                "impact_down": spec.get("impact_down"),
                "source": spec.get("source_label"),
                "connection": spec.get("targets") or spec.get("hardcoded_locations") or [],
                "sync_mode": spec.get("sync_mode", "blocked"),
                "t4_status": spec.get("t4_status"),
                "editable": editable,
                "read_only_reason": reason,
                "validation_status": "BLOCK" if errors else ("WARN" if warnings else ("PASS" if editable and spec.get("sync_mode") == "mapped" else "INFO")),
            })
        c_reference = [
            {**row, "editable": False, "validation_status": "INFO"}
            for row in user.get("수정_불필요_참고", {}).get("항목", [])
        ]
        capital = self._capital_state(user)
        return {
            "label": "SYNTHETIC / NOT_READY_FOR_LIVE",
            "source_file": USER_RELATIVE_PATH,
            "sha256": hashlib.sha256(self.user_path.read_bytes()).hexdigest(),
            "parameter_count": len(params),
            "editable_count": sum(row["editable"] for row in params),
            "blocked_count": sum(not row["editable"] for row in params),
            "parameters": params,
            "c_reference_count": len(c_reference),
            "c_reference": c_reference,
            "validation": {"valid": not errors, "errors": errors, "warnings": warnings},
            "risk_monotonicity": self._monotonicity(user),
            "capital_state": capital,
            "last_commit_impact": self._last_commit_impact(user, schema),
        }

    def validate_changes(self, changes: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(changes, dict):
            raise UserParametersServiceError("CHANGES_OBJECT_REQUIRED", "changes must be an object.")
        if len(changes) > 220:
            raise UserParametersServiceError("TOO_MANY_CHANGES", "At most 220 parameter changes are accepted.")
        raw, user, schema = self._load()
        draft = yaml.safe_load(raw)
        errors: list[str] = []
        warnings: list[str] = []
        changed_rows = []
        for path, value in changes.items():
            if path not in schema["parameters"]:
                errors.append(f"UNKNOWN_PARAMETER: {path}")
                continue
            spec = schema["parameters"][path]
            editable, reason = self._editability(path, spec)
            if not editable:
                errors.append(f"READ_ONLY_PARAMETER: {path}: {reason}")
                continue
            if not type_ok(value, spec):
                errors.append(f"TYPE_INVALID: {path}: expected {spec['type']}")
                continue
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                lo, hi = spec.get("minimum"), spec.get("maximum")
                if lo is not None and value < lo:
                    errors.append(f"BELOW_MINIMUM: {path}: {value} < {lo}")
                if hi is not None and value > hi:
                    errors.append(f"ABOVE_MAXIMUM: {path}: {value} > {hi}")
            if spec.get("enum") and value not in spec["enum"]:
                errors.append(f"ENUM_INVALID: {path}")
            before = get_path(draft, path)
            if before != value:
                changed_rows.append({
                    "path": path,
                    "before": before,
                    "after": value,
                    "strategy": spec.get("strategy", path.split(".")[0]),
                    "impact_up": spec.get("impact_up"),
                    "impact_down": spec.get("impact_down"),
                    "revalidation_scope": spec.get("revalidation_scope", "영향 분석 필요"),
                    "sync_mode": spec.get("sync_mode", "blocked"),
                })
                self._set_path(draft, path, value)
        document_errors, document_warnings = self._validate_document(draft, schema)
        errors.extend(document_errors)
        warnings.extend(document_warnings)
        monotonicity = self._monotonicity(draft)
        capital_state = self._capital_state(draft)
        safe_changes = {row["path"]: row["after"] for row in changed_rows}
        preview = self._sync_preview(safe_changes, user, schema)
        return {
            "valid": not errors,
            "errors": sorted(set(errors)),
            "warnings": sorted(set(warnings)),
            "changed": changed_rows,
            "risk_monotonicity": monotonicity,
            "capital_state": capital_state,
            "sync_preview": preview,
            "save_target": USER_RELATIVE_PATH,
            "sync_applied": False,
            "git_action": False,
        }

    def save_changes(self, changes: dict[str, Any], expected_sha256: str) -> dict[str, Any]:
        if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
            raise UserParametersServiceError("EXPECTED_SHA256_REQUIRED", "expected_sha256 must be the current file SHA-256.")
        raw, _, _ = self._load()
        current_sha = hashlib.sha256(self.user_path.read_bytes()).hexdigest()
        if current_sha != expected_sha256:
            raise UserParametersServiceError("STALE_USER_PARAMETERS", "USER_PARAMETERS.yaml changed since it was loaded. Refresh before saving.", 409)
        validation = self.validate_changes(changes)
        if not validation["valid"]:
            raise UserParametersServiceError("VALIDATION_FAILED", "; ".join(validation["errors"]), 422)
        updated_text = raw
        for path, value in changes.items():
            updated_text = replace_text_value(USER_RELATIVE_PATH, updated_text, path, value)
        try:
            parsed = yaml.safe_load(updated_text)
        except yaml.YAMLError as exc:
            raise UserParametersServiceError("YAML_WRITE_VALIDATION_FAILED", str(exc), 422) from exc
        _, _, schema = self._load()
        final_errors, _ = self._validate_document(parsed, schema)
        if final_errors:
            raise UserParametersServiceError("YAML_WRITE_VALIDATION_FAILED", "; ".join(final_errors), 422)
        temp_path = self.user_path.with_name(self.user_path.name + ".a19tmp")
        try:
            temp_path.write_text(updated_text, encoding="utf-8", newline="")
            os.replace(temp_path, self.user_path)
        finally:
            if temp_path.exists():
                temp_path.unlink()
        new_sha = hashlib.sha256(self.user_path.read_bytes()).hexdigest()
        return {
            "success": True,
            "written_file": USER_RELATIVE_PATH,
            "sha256": new_sha,
            "changed": validation["changed"],
            "sync_applied": False,
            "git_committed": False,
            "git_pushed": False,
        }
