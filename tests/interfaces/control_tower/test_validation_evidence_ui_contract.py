from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def test_validation_evidence_panel_is_read_only_and_registry_backed() -> None:
    html = (ROOT / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    panel_start = html.index('<section id="panel-validation_evidence"')
    panel_end = html.index("</section>", panel_start)
    panel = html[panel_start:panel_end]
    assert "SYNTHETIC / NOT_READY_FOR_LIVE" in panel
    assert "ve-strategy-grid" in panel
    assert "ve-defect-list" in panel
    assert "ve-mismatch-list" in panel
    assert not any(tag in panel for tag in ("<button", "<input", "<select", "<textarea", "<form"))

    server = (ROOT / "interfaces/control_tower/server.py").read_text(encoding="utf-8")
    get_body = server.split("def do_GET(self):", 1)[1].split("def do_POST(self):", 1)[0]
    post_body = server.split("def do_POST(self):", 1)[1]
    assert 'if path == "/api/validation/evidence":' in get_body
    assert "_validation_registry_read_model.build()" in get_body
    assert 'if path == "/api/validation/evidence":' not in post_body
    assert 'if path == "/api/strategy/control":' not in post_body
    assert 'if path == "/api/command":' not in post_body
    assert "if path == \"/api/strategy/control\":" not in post_body
    assert 'data-tab="paper" id="tab-paper" disabled' in html
    assert 'data-tab="live" id="tab-live" disabled' in html
    app = (ROOT / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    assert 'new Set(["paper", "live"])' in app
    assert "btn-panic-halt" in html and 'disabled aria-disabled="true"' in html


def test_registry_verdicts_and_parameter_revalidation_are_rendered() -> None:
    app = (ROOT / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    params = (ROOT / "interfaces/control_tower/web/user_parameters.js").read_text(encoding="utf-8")
    assert 'apiFetch("/api/validation/evidence")' in app
    assert "renderValidationEvidence(data, userParameters)" in app
    assert "connected_sensitivity_test_count" in app
    assert "RE-VERIFY_REQUIRED" in params
    assert "Tests to rerun" in params
    assert "validationRegistry?.strategies?.[sid]?.evidence" in params


def test_registry_document_and_evidence_paths_are_consistent() -> None:
    import hashlib
    import json

    registry = json.loads((ROOT / "status/validation_registry.v1.json").read_text(encoding="utf-8"))
    document = (ROOT / "docs/CURRENT_STATUS.md").read_text(encoding="utf-8")
    for sid, strategy in registry["strategies"].items():
        for stage_key in ("synthetic_stage2", "synthetic_stage3", "synthetic_stage4", "real_preserved"):
            verdict = strategy[stage_key]["verdict"]
            assert verdict in document
        for evidence in strategy["evidence"]:
            evidence_path = ROOT / evidence["path"]
            assert evidence_path.is_file(), evidence["path"]
            digest = hashlib.sha256(evidence_path.read_bytes()).hexdigest()
            assert digest == evidence["sha256"], evidence["path"]
    assert "item.synthetic_stage2" in (ROOT / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    connectivity = registry["parameter_connectivity"]
    assert connectivity["parameter_count"] == 220
    assert connectivity["CONNECTED"] == 25
    assert connectivity["FILE_ONLY"] == 195
    assert connectivity["LOCAL_ONLY"] == 0
    assert connectivity["connected_sensitivity_test_count"] == 25
    assert len(connectivity["connected_parameter_ids"]) == 25
    assert len(connectivity["sensitivity_test_mappings"]) == 25
    assert all((ROOT / path.split("::", 1)[0]).is_file() for path in connectivity["connected_sensitivity_tests"])
    assert "CONNECTED 25 / FILE_ONLY 195" in document
    assert "A21 R1 structure baseline: A 2 / B 81 / C 0" in document
    assert "25 unique / 4 applied / 0 pending / 0 blocked / 1 unresolved mismatches" in document



def test_generated_summary_uses_verified_code_overlay_instead_of_false_stale() -> None:
    renderer = (ROOT / "scripts/render_status_from_registry.py").read_text(encoding="utf-8")
    assert "CODE_OVERLAY_VERIFIED" in renderer
    assert "렌더링 시점 HEAD" in renderer
    assert "현재 HEAD:" not in renderer
    assert "HEAD 관계: {head_relation}" in renderer
