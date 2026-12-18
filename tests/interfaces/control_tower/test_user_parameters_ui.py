from __future__ import annotations

import hashlib
import json
import shutil
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

import yaml
import pytest

from interfaces.control_tower.server import ControlTowerRequestHandler
from interfaces.control_tower.user_parameters_service import (
    UserParametersService,
    UserParametersServiceError,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]


def make_service(tmp_path: Path) -> UserParametersService:
    config = tmp_path / "config"
    (config / "strategies").mkdir(parents=True)
    shutil.copy2(PROJECT_ROOT / "config" / "USER_PARAMETERS.yaml", config / "USER_PARAMETERS.yaml")
    shutil.copy2(PROJECT_ROOT / "config" / "user_parameters.schema.yaml", config / "user_parameters.schema.yaml")
    shutil.copy2(
        PROJECT_ROOT / "config" / "strategies" / "strategy-manifest.v1.json",
        config / "strategies" / "strategy-manifest.v1.json",
    )
    return UserParametersService(root=tmp_path)


def test_read_model_contains_all_parameters_and_fail_closed_state(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    model = service.get_read_model()

    assert model["label"] == "SYNTHETIC / NOT_READY_FOR_LIVE"
    assert model["parameter_count"] == 220
    assert model["c_reference_count"] == 164
    assert model["validation"]["valid"] is True
    assert model["capital_state"]["capital_krw"] is None
    assert model["capital_state"]["new_entries_allowed"] == 0
    assert model["risk_monotonicity"]["status"] == "PASS"
    assert all(row["editable"] is False for row in model["c_reference"])
    paths = {row["path"] for row in model["parameters"]}
    assert not any("enabled" in path.lower() or "real_vts" in path.lower() for path in paths)
    assert model["editable_count"] > 0
    assert model["blocked_count"] > 0


def test_draft_validation_and_sync_preview_are_read_only(tmp_path: Path) -> None:
    service = make_service(tmp_path)

    valid = service.validate_changes({"S3.z_entry_threshold": 2.1})
    assert valid["valid"] is True
    assert valid["sync_applied"] is False
    assert valid["git_action"] is False
    assert valid["sync_preview"]["diff_count"] == 1
    assert valid["sync_preview"]["rows"][0]["status"] == "WOULD_UPDATE"
    assert valid["sync_preview"]["rows"][0]["target_key"].endswith("z_entry_threshold")

    invalid = service.validate_changes({"S3.z_entry_threshold": 100})
    assert invalid["valid"] is False
    assert any("전략 상호 제약" in error for error in invalid["errors"])

    blocked = service.validate_changes({"S1.max_hedge_allowed": 21})
    assert blocked["valid"] is False
    assert any("READ_ONLY_PARAMETER" in error for error in blocked["errors"])

    operational = service.validate_changes({"공통_실행.GLOBAL.max_order_qty": 51})
    assert operational["valid"] is False
    assert any("READ_ONLY_PARAMETER" in error for error in operational["errors"])
    assert service._is_forbidden_path("S1.enabled") is True
    assert service._is_forbidden_path("S1.entry_enabled") is True
    assert service._is_forbidden_path("S1.real_vts_enabled") is True


def test_save_changes_writes_only_yaml_and_preserves_comments(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    user_path = tmp_path / "config" / "USER_PARAMETERS.yaml"
    manifest_path = tmp_path / "config" / "strategies" / "strategy-manifest.v1.json"
    before_manifest = manifest_path.read_bytes()
    before_text = user_path.read_text(encoding="utf-8")
    before_sha = hashlib.sha256(user_path.read_bytes()).hexdigest()

    result = service.save_changes({"S3.z_entry_threshold": 2.1}, before_sha)

    after_text = user_path.read_text(encoding="utf-8")
    parsed = yaml.safe_load(after_text)
    assert result["success"] is True
    assert result["written_file"] == "config/USER_PARAMETERS.yaml"
    assert result["sync_applied"] is False
    assert result["git_committed"] is False
    assert result["git_pushed"] is False
    assert parsed["S3"]["z_entry_threshold"] == 2.1
    assert "# [의미]" in after_text
    assert "# [연결]" in after_text
    assert before_text.count("#") == after_text.count("#")
    assert manifest_path.read_bytes() == before_manifest
    assert not user_path.with_name(user_path.name + ".a19tmp").exists()


def test_stale_file_hash_prevents_overwrite(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    with pytest.raises(UserParametersServiceError) as exc:
        service.save_changes({"S3.z_entry_threshold": 2.1}, "0" * 64)
    assert exc.value.code == "STALE_USER_PARAMETERS"
    assert exc.value.status == 409


class _ModalParser:
    """Tiny HTML parser wrapper used by the static rendering contract test."""

    def __init__(self, source: str):
        from html.parser import HTMLParser

        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.in_dialog = False
                self.ids = set()
                self.dialog_inputs = []

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == "dialog" and values.get("id") == "user-parameters-dialog":
                    self.in_dialog = True
                if self.in_dialog:
                    if values.get("id"):
                        self.ids.add(values["id"])
                    if tag == "input":
                        self.dialog_inputs.append(values)

            def handle_endtag(self, tag):
                if tag == "dialog":
                    self.in_dialog = False

        self.parser = Parser()
        self.parser.feed(source)


def test_user_parameters_modal_render_contract_and_no_safety_controls() -> None:
    html = (PROJECT_ROOT / "interfaces" / "control_tower" / "web" / "index.html").read_text(encoding="utf-8")
    js = (PROJECT_ROOT / "interfaces" / "control_tower" / "web" / "user_parameters.js").read_text(encoding="utf-8")
    parser = _ModalParser(html).parser

    assert "up-parameters-body" in parser.ids
    assert "up-c-reference-body" in parser.ids
    assert "up-save" in parser.ids
    assert "up-capital-status" in parser.ids
    assert 'SYNTHETIC / NOT_READY_FOR_LIVE' in html
    assert 'src="user_parameters.js"' in html
    assert "/api/user-parameters/validate" in js
    assert "/api/user-parameters/save" in js
    assert "No sync apply, manifest update, commit or push" in js
    assert "connected_parameter_ids" in js
    assert "connectedParameterIds.has(item.path)" in js
    assert "sensitivity_test_mappings" in js
    assert "Sensitivity: " in js
    assert "total_cards" in js and "pending_cards" in js and "blocked_decisions" in js and "open_mismatches" in js
    assert "Cards 25" in html and "4 applied / 0 pending / 0 blocked / 1 unresolved mismatch" in html
    assert "CONNECTED 25" in html and "FILE_ONLY 195" in html
    assert all(not any(token in str(attrs).lower() for token in ("live", "real_vts", "scheduler", "auth", "entry_enabled", "exit_enabled")) for attrs in parser.dialog_inputs)
    assert 'id="btn-panic-halt"' in html and 'disabled aria-disabled="true"' in html
    app_js = (PROJECT_ROOT / "interfaces" / "control_tower" / "web" / "app.js").read_text(encoding="utf-8")
    assert "/api/strategy/control" not in app_js
    assert "/api/command" not in app_js
    assert 'type="checkbox" data-strategy-id' not in app_js
    assert "Synthetic P/L distribution" in app_js
    assert "30 completed round trips: NOT VERIFIED" in app_js
    assert "Risk Budget" in app_js and "Stop Reason" in app_js


def test_user_parameters_http_api_get_and_validate(tmp_path: Path) -> None:
    service = make_service(tmp_path)
    handler = type(
        "TestControlTowerHandler",
        (ControlTowerRequestHandler,),
        {"_skip_bootstrap": True, "user_parameters_service": service},
    )
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        with urlopen(base + "/api/user-parameters", timeout=5) as response:
            model = json.loads(response.read().decode("utf-8"))
        assert model["parameter_count"] == 220
        assert model["capital_state"]["new_entries_allowed"] == 0

        request = Request(
            base + "/api/user-parameters/validate",
            data=json.dumps({"changes": {"S3.z_entry_threshold": 2.1}}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        assert payload["success"] is True
        assert payload["result"]["valid"] is True
        assert payload["result"]["sync_applied"] is False
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
