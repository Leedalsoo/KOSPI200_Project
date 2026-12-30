"""Control Tower Web Server — local UI/API boundary.

Static assets and JSON API are served from the Control Tower web directory.
The server fails closed for unsupported commands and unsafe paths.
"""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, is_dataclass
import mimetypes
from decimal import Decimal
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from application.bootstrap import create_virtual_runtime_bootstrap
from contracts.types import BrokerOrderCommand, OptionInstrumentIdentity
from interfaces.control_tower.view_models import TabEnvironmentId
from interfaces.control_tower.user_parameters_service import UserParametersService, UserParametersServiceError
from application.validation_registry_read_model import ValidationRegistryReadModel
from application.a23_stage12_runtime_evidence_read_model import A23Stage12RuntimeEvidenceReadModel
from application.a23_stage13_portfolio_evidence_read_model import A23Stage13PortfolioEvidenceReadModel
from verification.a23_synthetic_data_generator import build_manifest, generate_rows, load_scenarios
from core.option.option_master import InMemoryOptionContractMaster

_user_parameters_service = UserParametersService()
_validation_registry_read_model = ValidationRegistryReadModel()
_stage12_runtime_evidence_read_model = A23Stage12RuntimeEvidenceReadModel()
_stage13_portfolio_evidence_read_model = A23Stage13PortfolioEvidenceReadModel()

_virtual_bootstrap = None
_s4_validation_lock = threading.Lock()


def _get_virtual_bootstrap():
    """Create the Virtual runtime only when a non-injected handler needs it."""
    global _virtual_bootstrap
    if _virtual_bootstrap is None:
        # The local Control Tower is synthetic-only; never initialize the KIS production master.
        bootstrap = create_virtual_runtime_bootstrap(
            option_master=InMemoryOptionContractMaster(auto_load_kis_source=False),
        )
        # No external market/API source is contacted during local UI startup.
        _virtual_bootstrap = bootstrap
    return _virtual_bootstrap


def reset_virtual_bootstrap_for_tests() -> None:
    """Clear the lazy Virtual runtime singleton between isolated tests."""
    global _virtual_bootstrap
    _virtual_bootstrap = None


class ControlTowerRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the Control Tower UI."""
    tower = None
    adapter = None
    web_dir = Path(__file__).resolve().parent / "web"
    _skip_bootstrap = False
    user_parameters_service = _user_parameters_service

    def __init__(self, *args, **kwargs):
        injected = type(self).tower is not None and type(self).adapter is not None
        if injected or type(self)._skip_bootstrap:
            self._virtual_bootstrap = _virtual_bootstrap
            self.tower = type(self).tower
            self.adapter = type(self).adapter
        else:
            bootstrap = _get_virtual_bootstrap()
            self._virtual_bootstrap = bootstrap
            if self.tower is None:
                self.tower = bootstrap.control_tower_hub
            if self.adapter is None:
                self.adapter = bootstrap.ui_adapter
        super().__init__(*args, **kwargs)

    def _send_json(self, data: dict, status: int = HTTPStatus.OK):
        payload = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.end_headers()
        self.wfile.write(payload)

    def _safe_static_path(self, request_path: str) -> Path | None:
        relative = request_path.lstrip("/") or "index.html"
        candidate = (self.web_dir / relative).resolve()
        try:
            candidate.relative_to(self.web_dir)
        except ValueError:
            return None
        return candidate

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/user-parameters":
            try:
                self._send_json(self.user_parameters_service.get_read_model())
            except UserParametersServiceError as exc:
                self._send_json({"success": False, "error": {"code": exc.code, "message": str(exc)}}, exc.status)
            return
        if path == "/api/status":
            self._send_json(self.tower.status())
            return
        if path == "/api/strategies":
            self._send_json(self.tower.strategy_read_model())
            return
        if path == "/api/scenarios":
            self._send_json(self.tower.scenario_read_model())
            return
        if path == "/api/run":
            self._send_json(self.tower.run_read_model())
            return
        if path == "/api/virtual-test":
            try:
                self._send_json(self.tower.virtual_test_read_model())
            except Exception as exc:
                self._send_json({"success": False, "error": str(exc)}, HTTPStatus.CONFLICT)
            return
        if path == "/api/validation/evidence":
            self._send_json(_validation_registry_read_model.build())
            return
        if path == "/api/validation/stage12-runtime":
            self._send_json(_stage12_runtime_evidence_read_model.build())
            return
        if path == "/api/validation/stage13-portfolio":
            self._send_json(_stage13_portfolio_evidence_read_model.build())
            return
        if path == "/api/synthetic/preview":
            query = parse_qs(urlparse(self.path).query, keep_blank_values=True)
            scenario = (query.get("scenario") or ["baseline"])[0]
            seed_text = (query.get("seed") or ["20261222"])[0]
            try:
                seed = int(seed_text)
                config = load_scenarios(Path(__file__).resolve().parents[2])
                rows = generate_rows(config, scenario, seed)
                manifest = build_manifest(rows, scenario, seed)
            except (ValueError, TypeError) as exc:
                self._send_json({"success": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return
            self._send_json({
                "success": True,
                "provenance": "ASSUMED_SYNTHETIC",
                "runtime_use": "SYNTHETIC_VALIDATION_ONLY",
                "manifest": manifest,
                "events": rows,
            })
            return
        if path == "/api/verification/current":
            verification_dir = Path(__file__).resolve().parents[2] / "verification"
            reports = []
            for report_path in sorted(verification_dir.glob("current_track*_5000.json")):
                try:
                    reports.append(json.loads(report_path.read_text(encoding="utf-8")))
                except (OSError, json.JSONDecodeError):
                    continue
            self._send_json({"scope": "CURRENT_BASELINE", "target_ticks": 5000, "reports": reports})
            return
        if path.startswith("/api/environment/"):
            tab_id = path.removeprefix("/api/environment/").strip("/")
            detail = self.tower.environment(tab_id)
            self._send_json(detail, HTTPStatus.OK if "error" not in detail else HTTPStatus.NOT_FOUND)
            return
        file_path = self._safe_static_path(path)
        if file_path is None or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        mime_type, _ = mimetypes.guess_type(str(file_path))
        content = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json({"success": False, "error": {"code": "INVALID_CONTENT_LENGTH", "message": "Content-Length must be a valid integer."}}, HTTPStatus.BAD_REQUEST)
            return
        if length > 64 * 1024:
            self._send_json({"success": False, "error": {"code": "REQUEST_TOO_LARGE", "message": "Request body exceeds the 64 KiB limit."}}, HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            return
        body = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            self._send_json({"success": False, "error": {"code": "INVALID_JSON", "message": "Request body is not valid JSON."}}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/synthetic/run-s4-lifecycle":
            if not isinstance(payload, dict) or payload:
                self._send_json({"success": False, "error": "EMPTY_JSON_OBJECT_REQUIRED"}, HTTPStatus.BAD_REQUEST)
                return
            if not _s4_validation_lock.acquire(blocking=False):
                self._send_json({"success": False, "error": "S4_SYNTHETIC_VALIDATION_ALREADY_RUNNING"}, HTTPStatus.CONFLICT)
                return
            try:
                repo_root = Path(__file__).resolve().parents[2]
                temp_root = repo_root.parent / "Temp"
                if not temp_root.is_dir():
                    self._send_json({"success": False, "error": "D_DRIVE_TEMP_DIRECTORY_REQUIRED"}, HTTPStatus.SERVICE_UNAVAILABLE)
                    return
                node_id = ("tests/validation_only/test_a23_stage11_s4_shared_runtime_lifecycle.py::"
                           "test_s4_option_entry_hedge_and_terminal_close_run_through_shared_runtime")
                with tempfile.TemporaryDirectory(prefix="control_tower_s4_", dir=str(temp_root)) as work:
                    junit_path = Path(work) / "result.xml"
                    started = time.monotonic()
                    try:
                        completed = subprocess.run(
                            [sys.executable, "-m", "pytest", "-q", "-o", "junit_family=legacy", "--junitxml", str(junit_path), node_id],
                            cwd=str(repo_root), capture_output=True, text=True, timeout=180, check=False,
                        )
                    except subprocess.TimeoutExpired:
                        self._send_json({"success": False, "status": "TIMEOUT",
                                         "error": "S4_SYNTHETIC_VALIDATION_TIMEOUT_180S"},
                                        HTTPStatus.GATEWAY_TIMEOUT)
                        return
                    duration = round(time.monotonic() - started, 2)
                    properties = {}
                    if junit_path.is_file():
                        try:
                            root = ET.parse(junit_path).getroot()
                            case = root.find(".//testcase")
                            if case is not None:
                                for prop in case.findall("./properties/property"):
                                    properties[prop.get("name", "")] = prop.get("value", "")
                        except ET.ParseError:
                            properties = {}
                    passed = completed.returncode == 0 and properties.get("lifecycle_status") == "PASS"
                    self._send_json({
                        "success": passed, "status": "PASS" if passed else "FAIL",
                        "scope": "SYNTHETIC_VALIDATION_ONLY", "runtime": "STANDARD_VIRTUAL_RUNTIME",
                        "live_orders": False, "duration_seconds": duration, "properties": properties,
                        "output": (completed.stdout + "\n" + completed.stderr)[-5000:],
                    }, HTTPStatus.OK if passed else HTTPStatus.BAD_REQUEST)
            finally:
                _s4_validation_lock.release()
            return
        if path == "/api/user-parameters/validate":
            if not isinstance(payload, dict):
                self._send_json({"success": False, "error": {"code": "INVALID_REQUEST", "message": "Request body must be a JSON object."}}, HTTPStatus.BAD_REQUEST)
                return
            try:
                result = self.user_parameters_service.validate_changes(payload.get("changes", {}))
                self._send_json({"success": True, "result": result})
            except UserParametersServiceError as exc:
                self._send_json({"success": False, "error": {"code": exc.code, "message": str(exc)}}, exc.status)
            return
        if path == "/api/user-parameters/save":
            if not isinstance(payload, dict):
                self._send_json({"success": False, "error": {"code": "INVALID_REQUEST", "message": "Request body must be a JSON object."}}, HTTPStatus.BAD_REQUEST)
                return
            try:
                result = self.user_parameters_service.save_changes(
                    payload.get("changes", {}),
                    payload.get("expected_sha256", ""),
                )
                self._send_json({"success": True, "result": result})
            except UserParametersServiceError as exc:
                self._send_json({"success": False, "error": {"code": exc.code, "message": str(exc)}}, exc.status)
            return
        if path == "/api/environment/virtual_broker/order":
            self._submit_virtual_order(payload)
            return
        if path == "/api/run" and payload.get("action") is None:
            try:
                replay_store = os.environ.get("PROJECT200_HISTORICAL_STORE", "").strip()
                if replay_store and not payload.get("historical_store_path"):
                    payload["historical_store_path"] = replay_store
                self._send_json({"success": True, "run": self.tower.create_run(payload)})
            except Exception as exc:
                self._send_json({"success": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        if path == "/api/run/action":
            try:
                result = self.tower.run_action(str(payload.get("action", "")))
                self._send_json({"success": True, "run": result})
            except Exception as exc:
                self._send_json({"success": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        if path == "/api/virtual-test/action":
            try:
                result = self.tower.virtual_test_action(
                    str(payload.get("action", "")),
                    scenario=payload.get("scenario"),
                    reason=payload.get("reason"),
                    count=payload.get("count", 1),
                )
                self._send_json({"success": True, "virtual_test": result})
            except Exception as exc:
                self._send_json({"success": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        if path == "/api/active_tab":
            tab_id = payload.get("tab_id", "")
            valid = tab_id in {tab.value for tab in TabEnvironmentId}
            if not valid:
                self._send_json({"success": False, "error": "UNKNOWN_TAB_ID"}, HTTPStatus.BAD_REQUEST)
                return
            self.adapter.set_active_tab(tab_id)
            self._send_json({"success": True, "active_tab": tab_id})
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Endpoint not found")

    def _submit_virtual_order(self, payload: dict) -> None:
        """Submit a contract-valid Virtual Broker order through the authoritative broker boundary."""
        if not isinstance(payload, dict):
            self._send_json({"success": False, "error": {"code": "INVALID_REQUEST", "message": "Request body must be a JSON object."}}, HTTPStatus.BAD_REQUEST)
            return
        allowed = {"side", "order_type", "quantity", "client_order_id"}
        unknown = sorted(set(payload) - allowed)
        if unknown:
            self._send_json({"success": False, "error": {"code": "UNKNOWN_FIELD", "message": f"Unknown field(s): {', '.join(unknown)}."}}, HTTPStatus.BAD_REQUEST)
            return
        required = {"side", "order_type", "quantity"}
        missing = sorted(required - payload.keys())
        if missing:
            self._send_json({"success": False, "error": {"code": "MISSING_REQUIRED_FIELD", "message": f"Missing required field(s): {', '.join(missing)}."}}, HTTPStatus.BAD_REQUEST)
            return
        side = str(payload["side"]).upper()
        order_type = str(payload["order_type"]).upper()
        quantity = payload["quantity"]
        if side != "BUY":
            self._send_json({"success": False, "error": {"code": "INVALID_SIDE", "message": "Only BUY is supported by the Virtual Broker order endpoint."}}, HTTPStatus.BAD_REQUEST)
            return
        if order_type != "LIMIT":
            self._send_json({"success": False, "error": {"code": "INVALID_ORDER_TYPE", "message": "Only LIMIT is supported by the Virtual Broker order endpoint."}}, HTTPStatus.BAD_REQUEST)
            return
        if quantity != 1 or isinstance(quantity, bool):
            self._send_json({"success": False, "error": {"code": "INVALID_QUANTITY", "message": "Virtual Broker order quantity must be exactly 1."}}, HTTPStatus.BAD_REQUEST)
            return
        if "client_order_id" in payload and (not isinstance(payload["client_order_id"], str) or not payload["client_order_id"].strip()):
            self._send_json({"success": False, "error": {"code": "INVALID_CLIENT_ORDER_ID", "message": "client_order_id must be a non-empty string when supplied."}}, HTTPStatus.BAD_REQUEST)
            return
        bootstrap = self._virtual_bootstrap
        if bootstrap is None:
            self._send_json(
                {
                    "success": False,
                    "error": {
                        "code": "VIRTUAL_RUNTIME_UNAVAILABLE",
                        "message": "Virtual runtime bootstrap is not available.",
                    },
                },
                HTTPStatus.SERVICE_UNAVAILABLE,
            )
            return
        market = bootstrap.bundle.market
        last_tick = getattr(market, "last_tick", None)
        if last_tick is None:
            self._send_json({"success": False, "error": "VIRTUAL_MARKET_TICK_REQUIRED"}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        ask_price = getattr(last_tick, "ask_price", None)
        if ask_price is None:
            self._send_json({"success": False, "error": "VIRTUAL_MARKET_ASK_REQUIRED"}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        client_order_id = str(payload.get("client_order_id", "HTTP-VIRTUAL-BUY-001"))
        option_master = getattr(bootstrap.bundle, "option_master", None)
        option_type = getattr(last_tick, "option_type", None)
        strike_price = getattr(last_tick, "strike_price", None)
        expiry = getattr(last_tick, "expiry", None)
        if option_master is None or not hasattr(option_master, "find_contract_identity"):
            self._send_json({"success": False, "error": {"code": "AUTHORITATIVE_OPTION_MASTER_REQUIRED", "message": "Authoritative Option Master is required for Virtual Broker test orders."}}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        if not option_type or strike_price is None or not expiry:
            self._send_json({"success": False, "error": {"code": "AUTHORITATIVE_OPTION_IDENTITY_REQUIRED", "message": "The current Virtual market tick must contain authoritative option identity fields."}}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        master_identity = option_master.find_contract_identity(
            str(expiry), str(option_type), Decimal(str(strike_price))
        )
        if master_identity is None or not master_identity.shrn_iscd:
            self._send_json({"success": False, "error": {"code": "OPTION_IDENTITY_UNRESOLVED", "message": "The current Virtual option contract is not present in the authoritative Option Master."}}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        if master_identity.option_type is None or master_identity.strike is None or master_identity.contract_multiplier is None:
            self._send_json({"success": False, "error": {"code": "OPTION_IDENTITY_INCOMPLETE", "message": "The authoritative Option Master identity is incomplete."}}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        identity = OptionInstrumentIdentity(
            instrument_id=master_identity.shrn_iscd,
            symbol=master_identity.shrn_iscd,
            expiry=master_identity.expiry,
            option_type=master_identity.option_type,
            strike=master_identity.strike,
            contract_multiplier=master_identity.contract_multiplier,
            identity_source="OPTION_MASTER",
        )
        command = BrokerOrderCommand(
            client_order_id=client_order_id,
            instrument_id=identity.instrument_id,
            side=side, quantity=quantity, order_type=order_type,
            broker_symbol=identity.symbol, instrument_identity=identity,
            asset_type="OPTION", requested_price=Decimal(str(ask_price)),
            order_purpose="CONTROL_TOWER_VIRTUAL_TEST", track_id="CT-NO471",
            tag_id="CONTROL_TOWER",
        )
        try:
            report = bootstrap.bundle.broker_api.submit_order(command)
        except Exception as exc:
            self._send_json({"success": False, "error": {"code": "VIRTUAL_ORDER_SUBMIT_FAILED", "message": "Virtual Broker order submission failed.", "detail": str(exc)}}, HTTPStatus.SERVICE_UNAVAILABLE)
            return
        execution_report = asdict(report) if is_dataclass(report) else report
        self._send_json({"success": True, "environment": "virtual", "execution_report": execution_report}, HTTPStatus.OK)


def run_server(port: int = 8080, host: str = "127.0.0.1"):
    server = HTTPServer((host, port), ControlTowerRequestHandler)
    print(f"Control Tower Server running at http://{host}:{port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
