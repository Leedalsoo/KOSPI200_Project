from __future__ import annotations

import json
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
from pathlib import Path

from application.a23_stage12_runtime_evidence_read_model import A23Stage12RuntimeEvidenceReadModel
from interfaces.control_tower.server import ControlTowerRequestHandler


def test_stage12_runtime_evidence_is_per_strategy_and_report_hash_verified():
    root = Path(__file__).resolve().parents[3]
    data = A23Stage12RuntimeEvidenceReadModel(root).build()
    assert data["overall_status"] == "SYNTHETIC / NOT_READY_FOR_LIVE"
    assert data["scope"] == "PER_STRATEGY_STANDALONE_EVIDENCE_ONLY"
    assert data["all_nine_portfolio"] == "NOT RUN"
    assert data["capital_sweep"] == data["minimum_capital"] == data["strategy_ranking"] == "NOT RUN"
    strategies = {item["strategy_id"]: item for item in data["strategies"]}
    assert set(strategies) == {f"S{i}" for i in range(1, 10)}
    assert strategies["S1"]["status"] == "SIGNAL_ONLY_EXECUTION_DISABLED"
    assert strategies["S3"]["stage"] == strategies["S5"]["stage"] == "STAGE9"
    assert strategies["S3"]["evidence"]["verification"] == "GIT_HEAD_MATCH"
    assert strategies["S5"]["evidence"]["verification"] == "GIT_HEAD_MATCH"
    assert strategies["S2"]["metrics"]["signals"] == 3
    assert strategies["S4"]["metrics"]["fills"] == 116
    assert strategies["S6"]["metrics"]["policy_blocked_groups"] == 1
    assert strategies["S7"]["metrics"]["fills"] == 88
    assert strategies["S8"]["metrics"]["orders"] == 0
    assert "BLOCKED" in strategies["S8"]["metrics"]["risk_status"]
    assert strategies["S9"]["metrics"]["fills"] == 240
    for sid in ("S2", "S4", "S6", "S7", "S8", "S9"):
        assert strategies[sid]["evidence"]["verification"] == "GIT_HEAD_MATCH"
        assert strategies[sid]["terminal"]["flat"] is True


def test_stage12_runtime_evidence_api_returns_read_only_strategy_rows(monkeypatch):
    from interfaces.control_tower import server as control_server

    monkeypatch.setattr(ControlTowerRequestHandler, "tower", object())
    monkeypatch.setattr(ControlTowerRequestHandler, "adapter", object())
    monkeypatch.setattr(
        control_server, "_stage12_runtime_evidence_read_model",
        A23Stage12RuntimeEvidenceReadModel(Path(__file__).resolve().parents[3]),
    )
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), ControlTowerRequestHandler)
    thread = Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        with urlopen(f"http://127.0.0.1:{httpd.server_port}/api/validation/stage12-runtime", timeout=5) as response:
            body = json.loads(response.read().decode("utf-8"))
        assert response.status == 200
        assert body["scope"] == "PER_STRATEGY_STANDALONE_EVIDENCE_ONLY"
        assert len(body["strategies"]) == 9
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=2)


def test_stage12_runtime_evidence_is_rendered_without_portfolio_dashboard_controls():
    root = Path(__file__).resolve().parents[3]
    html = (root / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    app = (root / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    assert 'id="ve-stage12-runtime-rows"' in html
    assert "A23 per-strategy Runtime evidence" in html
    assert '/api/validation/stage12-runtime' in app
    assert "renderStage12RuntimeEvidence(stage12Evidence)" in app
    assert "PER_STRATEGY_STANDALONE_EVIDENCE_ONLY" not in html
    assert 'id="portfolio-simulation"' not in html
    assert "portfolio-capital-runs" not in app


def test_virtual_synthetic_runtime_controls_are_explicit_single_strategy_actions():
    root = Path(__file__).resolve().parents[3]
    html = (root / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    app = (root / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    assert 'id="virtual-test-arm"' in html
    assert 'id="virtual-test-start"' in html
    assert 'id="virtual-test-advance"' in html
    assert 'id="virtual-test-halt"' in html
    assert "not the Stage12 three-month dataset" in html
    assert 'id="virtual-test-batch-size"' in html
    assert 'id="virtual-test-play"' in html
    assert 'id="virtual-test-speed"' in html
    assert '/api/virtual-test' in app
    assert '/api/virtual-test/action' in app
    assert "market_data_provenance" in app
    assert "feed_dataset_scope" in app
    assert "NO STRATEGY SELECTED" in app
    assert 'count: Number(virtualTestBatchSize?.value || 1)' in app
    assert 'function startAutoPlay()' in app
    assert 'function stopAutoPlay' in app
    assert 'RESET RUN' in html
    assert 'HISTORICAL NEXT' in html
