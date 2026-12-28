from __future__ import annotations

import json
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen
from pathlib import Path

from interfaces.control_tower.server import ControlTowerRequestHandler


def _request(url: str):
    try:
        with urlopen(url, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        return error.code, json.loads(error.read().decode("utf-8"))


def _server(monkeypatch):
    monkeypatch.setattr(ControlTowerRequestHandler, "tower", object())
    monkeypatch.setattr(ControlTowerRequestHandler, "adapter", object())
    server = ThreadingHTTPServer(("127.0.0.1", 0), ControlTowerRequestHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def test_synthetic_preview_api_returns_deterministic_in_memory_manifest(monkeypatch):
    server, thread = _server(monkeypatch)
    try:
        url = f"http://127.0.0.1:{server.server_port}/api/synthetic/preview?scenario=baseline&seed=7319"
        status_a, first = _request(url)
        status_b, second = _request(url)
        assert status_a == status_b == 200
        assert first["provenance"] == "ASSUMED_SYNTHETIC"
        assert first["runtime_use"] == "SYNTHETIC_VALIDATION_ONLY"
        assert first["manifest"] == second["manifest"]
        assert first["events"] == second["events"]
        assert first["manifest"]["row_count"] == 13
        assert first["manifest"]["performance_evidence"] is False
        assert first["manifest"]["real_data_evidence"] is False
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=2)


def test_synthetic_preview_api_rejects_unknown_scenario_and_invalid_seed(monkeypatch):
    server, thread = _server(monkeypatch)
    try:
        root = f"http://127.0.0.1:{server.server_port}/api/synthetic/preview"
        status, body = _request(root + "?scenario=missing&seed=1")
        assert status == 400 and "A23_SYNTHETIC_UNKNOWN_SCENARIO" in body["error"]
        status, body = _request(root + "?scenario=baseline&seed=-1")
        assert status == 400 and "A23_SYNTHETIC_NONNEGATIVE_INTEGER_SEED_REQUIRED" in body["error"]
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=2)


def test_synthetic_preview_ui_is_explicitly_read_only_and_validation_only():
    root = Path(__file__).resolve().parents[3]
    html = (root / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    app = (root / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    assert 'id="synthetic-preview-title"' in html
    assert "ASSUMED_SYNTHETIC" in html and "READ ONLY" in html
    assert 'id="synthetic-refresh"' in html
    assert '/api/synthetic/preview?scenario=' in app
    assert 'in-memory only' in app


def test_synthetic_s4_lifecycle_ui_exposes_explicit_runtime_validation_action():
    root = Path(__file__).resolve().parents[3]
    html = (root / "interfaces/control_tower/web/index.html").read_text(encoding="utf-8")
    app = (root / "interfaces/control_tower/web/app.js").read_text(encoding="utf-8")
    server = (root / "interfaces/control_tower/server.py").read_text(encoding="utf-8")
    lifecycle_test = (root / "tests/validation_only/test_a23_stage11_s4_shared_runtime_lifecycle.py").read_text(encoding="utf-8")
    assert 'id="synthetic-s4-run"' in html
    assert 'id="synthetic-s4-steps"' in html
    assert '/api/synthetic/run-s4-lifecycle' in app
    assert 'test_s4_option_entry_hedge_and_terminal_close_run_through_shared_runtime' in server
    assert 'record_property("lifecycle_status", "PASS")' in lifecycle_test
    assert 'record_property("terminal_s4_open_lots", len(s4_open_lots))' in lifecycle_test


def test_control_tower_default_virtual_bootstrap_uses_empty_in_memory_option_master(monkeypatch):
    from core.option.option_master import InMemoryOptionContractMaster
    from interfaces.control_tower import server as control_server

    captured = {}
    def fake_bootstrap(**kwargs):
        captured.update(kwargs)
        return object()

    monkeypatch.setattr(control_server, "create_virtual_runtime_bootstrap", fake_bootstrap)
    monkeypatch.setattr(control_server, "_virtual_bootstrap", None)
    try:
        control_server._get_virtual_bootstrap()
        master = captured["option_master"]
        assert isinstance(master, InMemoryOptionContractMaster)
        assert master.total_contracts == 0
    finally:
        monkeypatch.setattr(control_server, "_virtual_bootstrap", None)
