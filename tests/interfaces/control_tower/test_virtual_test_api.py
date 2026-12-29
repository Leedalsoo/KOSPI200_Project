from __future__ import annotations

import json
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request, urlopen

from interfaces.control_tower.server import ControlTowerRequestHandler


class _FakeTower:
    def virtual_test_read_model(self):
        return {"state": "READY", "market_data_provenance": "ASSUMED_SYNTHETIC"}

    def virtual_test_action(self, action, *, scenario=None, reason=None, count=1):
        return {"state": "RUNNING", "action": action, "scenario": scenario, "count": count}


def _serve(monkeypatch):
    from interfaces.control_tower import server
    monkeypatch.setattr(ControlTowerRequestHandler, "tower", _FakeTower())
    monkeypatch.setattr(ControlTowerRequestHandler, "adapter", object())
    monkeypatch.setattr(server, "_stage12_runtime_evidence_read_model", type("Model", (), {"build": lambda self: {}})())
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), ControlTowerRequestHandler)
    thread = Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, thread


def test_virtual_test_read_model_api(monkeypatch):
    httpd, thread = _serve(monkeypatch)
    try:
        with urlopen(f"http://127.0.0.1:{httpd.server_port}/api/virtual-test", timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        assert response.status == 200
        assert payload["market_data_provenance"] == "ASSUMED_SYNTHETIC"
    finally:
        httpd.shutdown(); httpd.server_close(); thread.join(timeout=2)


def test_virtual_test_action_api(monkeypatch):
    httpd, thread = _serve(monkeypatch)
    try:
        request = Request(
            f"http://127.0.0.1:{httpd.server_port}/api/virtual-test/action",
            data=json.dumps({"action": "ADVANCE", "count": 10}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urlopen(request, timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        assert response.status == 200
        assert payload["success"] is True
        assert payload["virtual_test"]["count"] == 10
    finally:
        httpd.shutdown(); httpd.server_close(); thread.join(timeout=2)
