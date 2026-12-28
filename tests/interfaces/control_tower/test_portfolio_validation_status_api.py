from __future__ import annotations

import json
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import urlopen
from urllib.error import HTTPError

from interfaces.control_tower.server import ControlTowerRequestHandler


def _server(monkeypatch):
    monkeypatch.setattr(ControlTowerRequestHandler, "tower", object())
    monkeypatch.setattr(ControlTowerRequestHandler, "adapter", object())
    server = ThreadingHTTPServer(("127.0.0.1", 0), ControlTowerRequestHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def _request(url: str):
    try:
        with urlopen(url, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        return error.code, json.loads(error.read().decode("utf-8"))


def test_portfolio_validation_status_api_returns_observed_s7_and_not_run_capital_matrix(monkeypatch):
    server, thread = _server(monkeypatch)
    try:
        status, data = _request(f"http://127.0.0.1:{server.server_port}/api/portfolio/validation-status")
        assert status == 200
        assert data["schema_version"] == "a23-portfolio-validation-status-v1"
        assert data["portfolio"]["strategy_count"] == 9
        assert data["portfolio"]["shared_standard_virtual_runtime_status"] == "NOT RUN"
        assert data["capital_sweep"]["completed_runs"] == 0
        assert data["capital_sweep"]["total_runs"] == 10
        assert len(data["capital_sweep"]["runs"]) == 10
        assert {item["status"] for item in data["capital_sweep"]["runs"]} == {"NOT RUN"}
        assert data["minimum_capital"]["status"] == "NOT RUN"
        assert data["strategy_ranking"]["status"] == "NOT RUN"
        s7 = data["standalone_strategy_evidence"]["S7"]
        assert s7["status"] == "PASS_WITH_2_POLICY_BLOCKED_GROUPS"
        assert s7["configured_expiry_groups"] == s7["risk_audited_expiry_groups"] == 22
        assert s7["completed_position_groups"] == 20
        assert s7["policy_blocked_groups"] == 2
        assert s7["final_open_lots"] == s7["final_pending_legs"] == 0
        assert data["live_orders"] is False
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_portfolio_validation_status_ui_is_read_only_and_shows_capital_sweep_matrix():
    root = Path(__file__).resolve().parents[3]
    html = (root / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    app = (root / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    server = (root / "interfaces/control_tower/server.py").read_text(encoding="utf-8")
    assert 'id="portfolio-simulation"' in html
    assert 'id="portfolio-capital-runs"' in html
    assert 'id="portfolio-blockers"' in html
    assert 'id="portfolio-s7-evidence"' in html
    assert 'apiFetch("/api/portfolio/validation-status")' in app
    assert 'if path == "/api/portfolio/validation-status":' in server
    assert 'Run all-nine portfolio' not in html