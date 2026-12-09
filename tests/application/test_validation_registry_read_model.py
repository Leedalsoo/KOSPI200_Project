from __future__ import annotations

import hashlib
import json
from pathlib import Path

from application.validation_registry_read_model import ValidationRegistryReadModel


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _registry(root: Path, *, parameter_hash: str | None = None, evidence_hash: str | None = None) -> Path:
    evidence = root / "tests" / "sample_validation.py"
    evidence.parent.mkdir(parents=True, exist_ok=True)
    evidence.write_text("def test_sample():\n    assert True\n", encoding="utf-8")
    params = root / "config" / "USER_PARAMETERS.yaml"
    params.parent.mkdir(parents=True, exist_ok=True)
    params.write_text("S6:\n  threshold: 1\n", encoding="utf-8")
    evidence_row = {
        "path": "tests/sample_validation.py",
        "kind": "test",
        "exists": True,
        "sha256": evidence_hash or _sha(evidence),
        "run_head": "a" * 40,
        "environment": "clean checkout",
        "results": {"passed": 1},
        "verification": "VERIFIED",
    }
    payload = {
        "schema_version": "1.0.0",
        "generated_head": "a" * 40,
        "overall_verdict": "NOT_READY_FOR_LIVE",
        "parameter_file_sha256": parameter_hash or _sha(params),
        "strategies": {
            "S1": {"parameter_ids": ["S1.threshold"], "evidence": []},
            "S6": {
                "parameter_ids": ["S6.threshold"],
                "synthetic_stage2": {"verdict": "VALIDATION_ONLY_PASS(scope=S6-test)"},
                "evidence": [evidence_row],
            }
        },
        "defects": [],
        "open_mismatches": [],
        "gates": {},
        "global_facts": {"account_capital_krw": None, "new_entries_allowed": 0},
    }
    path = root / "status" / "validation_registry.v1.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")
    path.with_suffix(path.suffix + ".sha256").write_text(_sha(path) + "  validation_registry.v1.json\n", encoding="ascii")
    return path


def test_missing_registry_is_fail_closed(tmp_path: Path, monkeypatch) -> None:
    model = ValidationRegistryReadModel(tmp_path)
    monkeypatch.setattr(model, "_current_head", lambda: "a" * 40)
    result = model.build()
    assert result["status"] == "NOT_PROVIDED"
    assert result["overall_verdict"] == "NOT_READY_FOR_LIVE"
    assert result["stale"] is True


def test_registry_and_evidence_hashes_are_checked(tmp_path: Path, monkeypatch) -> None:
    _registry(tmp_path)
    model = ValidationRegistryReadModel(tmp_path)
    monkeypatch.setattr(model, "_current_head", lambda: "a" * 40)
    result = model.build()
    assert result["status"] == "CURRENT"
    assert result["registry_integrity"] == "PASS"
    assert result["strategies"]["S6"]["evidence"][0]["verification"] == "VERIFIED"


def test_changed_parameter_file_propagates_reverify_required(tmp_path: Path, monkeypatch) -> None:
    _registry(tmp_path)
    parameter_path = tmp_path / "config" / "USER_PARAMETERS.yaml"
    parameter_path.write_text("S6:\n  threshold: 2\n", encoding="utf-8")
    model = ValidationRegistryReadModel(tmp_path)
    monkeypatch.setattr(model, "_current_head", lambda: "a" * 40)
    result = model.build()
    assert result["parameter_revalidation_status"] == "RE-VERIFY_REQUIRED"
    assert result["strategies"]["S6"]["parameter_revalidation_status"] == "RE-VERIFY_REQUIRED"
    assert "S1" not in result["parameter_stale_strategies"]
    assert result["stale"] is True


def test_evidence_sha_mismatch_is_stale(tmp_path: Path, monkeypatch) -> None:
    _registry(tmp_path, evidence_hash="0" * 64)
    model = ValidationRegistryReadModel(tmp_path)
    monkeypatch.setattr(model, "_current_head", lambda: "a" * 40)
    result = model.build()
    assert result["status"] == "STALE"
    assert result["stale_evidence_count"] == 1


def test_head_mismatch_is_current_only_when_tested_code_overlay_hashes_match(tmp_path: Path, monkeypatch) -> None:
    registry_path = _registry(tmp_path)
    code_file = tmp_path / "application" / "runtime.py"
    code_file.parent.mkdir(parents=True, exist_ok=True)
    code_file.write_text("SAFE = True\\n", encoding="utf-8")
    payload = json.loads(registry_path.read_text(encoding="utf-8"))
    payload["global_facts"] = {
        "last_full_pytest": {
            "code_overlay_files": [{"path": "application/runtime.py", "sha256": _sha(code_file)}]
        }
    }
    registry_path.write_text(json.dumps(payload), encoding="utf-8")
    registry_path.with_suffix(registry_path.suffix + ".sha256").write_text(_sha(registry_path), encoding="ascii")
    model = ValidationRegistryReadModel(tmp_path)
    monkeypatch.setattr(model, "_current_head", lambda: "b" * 40)
    result = model.build()
    assert result["head_relation"] == "CODE_OVERLAY_VERIFIED"
    assert result["stale"] is False


def test_registry_and_current_status_lexical_lint() -> None:
    import re

    root = Path(__file__).resolve().parents[2]
    registry = json.loads((root / "status" / "validation_registry.v1.json").read_text(encoding="utf-8"))
    current = (root / "docs" / "CURRENT_STATUS.md").read_text(encoding="utf-8")
    for strategy in registry["strategies"].values():
        for stage_key in ("synthetic_stage2", "synthetic_stage3", "synthetic_stage4"):
            verdict = strategy[stage_key]["verdict"]
            if verdict.startswith("VALIDATION_ONLY_PASS"):
                assert "(scope=" in verdict
        assert strategy["pnl_sample"]["profitability_claim"] is False
    assert re.search(r"(?<![A-Z_])PASS(?![A-Z_])", current) is None
    assert re.search(r"(?<![A-Z_])PASS(?![A-Z_])", json.dumps(registry)) is None
    assert "검증 완료" not in current
