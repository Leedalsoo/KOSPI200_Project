from __future__ import annotations

import logging
from pathlib import Path
from types import SimpleNamespace

import pytest

from application.composition.live_execution_runtime_composition_factory import OMSCommandRegisteringBroker
from contracts.order_quantity_limit import OrderQuantityLimitError, enforce_order_quantity_limit
from contracts.types import BrokerOrderCommand
from core.oms.order_router import OrderRouterError, StandardOrderRouter
from core.risk.risk_config import RiskConfig
from core.risk.risk_engine import RiskEngine
from environments.live.broker.kis_live_broker import LiveBrokerAdapter
from environments.live.broker.kis_order_transport import KISDomesticFuturesOrderTransport
from environments.live.contracts import LiveSafetyPolicy
from environments.virtual.broker.virtual_broker import VirtualBroker
from environments.virtual.execution.virtual_execution_position_bridge import VirtualExecutionPositionBridge


def command(quantity: int) -> BrokerOrderCommand:
    return BrokerOrderCommand(
        client_order_id=f"A23-{quantity}",
        instrument_id="SYNTHETIC-TEST-INSTRUMENT",
        side="BUY",
        quantity=quantity,
        order_type="LIMIT",
    )


def test_selected_quantity_limit_accepts_one_and_logs_rejection(caplog: pytest.LogCaptureFixture) -> None:
    assert enforce_order_quantity_limit(command(1), boundary="test") == 1
    with caplog.at_level(logging.WARNING):
        with pytest.raises(OrderQuantityLimitError, match="EXCEEDED_MAX_ORDER_QTY: 2 > 1"):
            enforce_order_quantity_limit(command(2), boundary="test")
    assert any(record.event == "ORDER_QTY_LIMIT_REJECTED" for record in caplog.records)


def test_risk_config_loads_user_selected_quantity_and_margin_values(tmp_path: Path) -> None:
    source = tmp_path / "USER_PARAMETERS.yaml"
    section = "\uacf5\ud1b5_\uc2e4\ud589"
    source.write_text(
        f"{section}:\n  GLOBAL:\n    max_order_qty: 1\n    max_margin_utilization_ratio__riskcfg: 0.50\n    max_margin_utilization_ratio__code: 0.50\n",
        encoding="utf-8",
    )
    config = RiskConfig.from_user_parameters(source)
    assert config.max_order_qty == 1
    assert config.max_margin_utilization_ratio == 0.5


def test_risk_engine_default_uses_the_selected_runtime_risk_config() -> None:
    engine = RiskEngine(margin_engine=SimpleNamespace(calculate_order_margin=lambda order: 0))
    assert engine.config.max_order_qty == 1
    assert engine.config.max_margin_utilization_ratio == 0.5


def test_explicit_risk_config_cannot_loosen_global_limits() -> None:
    engine = RiskEngine(
        config=RiskConfig(max_order_qty=50, max_margin_utilization_ratio=0.85),
        margin_engine=SimpleNamespace(calculate_order_margin=lambda order: 0),
    )
    assert engine.config.max_order_qty == 1
    assert engine.config.max_margin_utilization_ratio == 0.5


def test_risk_config_rejects_divergent_global_margin_aliases(tmp_path: Path) -> None:
    source = tmp_path / "USER_PARAMETERS.yaml"
    section = "\uacf5\ud1b5_\uc2e4\ud589"
    source.write_text(
        f"{section}:\n  GLOBAL:\n    max_order_qty: 1\n    max_margin_utilization_ratio__riskcfg: 0.50\n    max_margin_utilization_ratio__code: 0.85\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="USER_PARAMETERS_MARGIN_SOURCE_MISMATCH"):
        RiskConfig.from_user_parameters(source)


def test_risk_config_fails_closed_when_user_parameters_are_missing(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="USER_PARAMETERS_RISK_LIMITS_UNAVAILABLE"):
        RiskConfig.from_user_parameters(tmp_path / "missing.yaml")


def test_virtual_broker_cannot_be_configured_above_the_user_selected_limit() -> None:
    engine = SimpleNamespace(execute=lambda order: pytest.fail("execution must not be called"))
    broker = VirtualBroker(engine, max_order_qty=50)
    report = broker.submit(command(2))
    assert report.status == "REJECTED"
    assert report.rejected_reason == "EXCEEDED_MAX_ORDER_QTY: 2 > 1"


def test_virtual_broker_rejects_before_execution_and_returns_auditable_report() -> None:
    class Engine:
        called = False

        def execute(self, order):
            self.called = True
            raise AssertionError("execution must not be called")

    engine = Engine()
    report = VirtualBroker(engine).submit(command(2))
    assert not engine.called
    assert report.status == "REJECTED"
    assert report.filled_quantity == 0
    assert report.remaining_quantity == 2
    assert report.rejected_reason == "EXCEEDED_MAX_ORDER_QTY: 2 > 1"


def test_virtual_execution_bridge_rejects_without_calling_broker() -> None:
    class Broker:
        called = False

        def submit(self, order):
            self.called = True
            raise AssertionError("broker must not be called")

    broker = Broker()
    bridge = VirtualExecutionPositionBridge(broker, SimpleNamespace(accept=lambda report: True), SimpleNamespace(apply=lambda *args: None))
    report = bridge.submit(command(2))
    assert not broker.called
    assert report.status == "REJECTED"
    assert report.rejected_reason == "EXCEEDED_MAX_ORDER_QTY: 2 > 1"


def test_standard_order_router_rejects_before_state_or_broker_side_effects() -> None:
    class StateMachine:
        called = False

        def get(self, order_id):
            self.called = True
            return None

    class Broker:
        called = False

        def submit(self, order):
            self.called = True

    state = StateMachine()
    broker = Broker()
    router = StandardOrderRouter(order_state_machine=state, broker_adapter=broker)
    with pytest.raises(OrderRouterError, match="EXCEEDED_MAX_ORDER_QTY"):
        router.register_and_route(command(2), token=object())
    assert not state.called
    assert not broker.called


def test_oms_wrapper_rejects_before_registering_or_sending() -> None:
    class StateMachine:
        called = False

        def register_broker_order_command(self, order):
            self.called = True

    class Broker:
        called = False

        def submit(self, order):
            self.called = True

    state = StateMachine()
    broker = Broker()
    wrapper = OMSCommandRegisteringBroker(broker=broker, order_state_machine=state)
    with pytest.raises(OrderQuantityLimitError, match="EXCEEDED_MAX_ORDER_QTY"):
        wrapper.submit(command(2))
    assert not state.called
    assert not broker.called


def test_live_broker_adapter_rejects_before_connection_or_transport() -> None:
    adapter = LiveBrokerAdapter(
        transport=SimpleNamespace(submit=lambda order: pytest.fail("transport must not be called")),
        gate=SimpleNamespace(evaluate=lambda *args, **kwargs: pytest.fail("gate must not be called")),
        policy=LiveSafetyPolicy(),
        idempotency=SimpleNamespace(reserve=lambda identity: pytest.fail("identity must not be reserved")),
    )
    with pytest.raises(OrderQuantityLimitError, match="EXCEEDED_MAX_ORDER_QTY"):
        adapter.submit(command(2), identity=None, account_age_seconds=0)


def test_kis_transport_rejects_before_payload_auth_or_network() -> None:
    transport = KISDomesticFuturesOrderTransport(
        auth=SimpleNamespace(get_auth_headers=lambda **kwargs: pytest.fail("auth must not be read")),
        payload_adapter=SimpleNamespace(to_payload=lambda order: pytest.fail("payload must not be built")),
        urlopen=lambda *args, **kwargs: pytest.fail("network must not be called"),
    )
    with pytest.raises(OrderQuantityLimitError, match="EXCEEDED_MAX_ORDER_QTY"):
        transport.submit(command(2))
