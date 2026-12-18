from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
from contracts.broker import BrokerAdapter
from contracts.types import BrokerOrderCommand, ExecutionReport
from contracts.order_quantity_limit import (
    OrderQuantityLimitError, effective_max_order_qty, enforce_order_quantity_limit,
    rejected_execution_report,
)
from environments.virtual.execution.virtual_execution import VirtualExecutionEngine


class VirtualBroker(BrokerAdapter):
    """KIS-like broker boundary fed by the Virtual Exchange market source."""

    def __init__(self, execution_engine: VirtualExecutionEngine, *, market_data_handler=None, max_order_qty: int | None = None):
        self.execution_engine = execution_engine
        self.max_order_qty = effective_max_order_qty(max_order_qty)
        self._market_data_handler = market_data_handler
        self._last_market_tick = None
        self._option_quotes = {}

    def process_market_data(self, tick, *, option_quotes=None) -> None:
        handler = self._market_data_handler
        if not callable(handler):
            raise RuntimeError("VIRTUAL_BROKER_MARKET_DATA_HANDLER_REQUIRED")
        self._last_market_tick = tick
        self._option_quotes = dict(option_quotes or {})
        handler(tick)

    def get_market_snapshot(self) -> dict:
        if self._last_market_tick is None:
            raise RuntimeError("VIRTUAL_BROKER_MARKET_DATA_UNAVAILABLE")
        return {
            "source": "VirtualBroker",
            "tick": self._last_market_tick,
            "option_quotes": dict(self._option_quotes),
        }

    def get_option_quote(self, *, option_type: str, strike: float, expiry: str) -> dict | None:
        try:
            expiry = require_exact_option_expiry(expiry)
        except CanonicalOptionExpiryError as exc:
            raise ValueError("OPTION_EXPIRY_EXACT_DATE_REQUIRED") from exc
        return self._option_quotes.get((option_type.upper(), float(strike), expiry))

    def submit(self, command: BrokerOrderCommand) -> ExecutionReport:
        try:
            enforce_order_quantity_limit(command, self.max_order_qty, boundary="VirtualBroker.submit")
        except OrderQuantityLimitError as exc:
            return rejected_execution_report(command, str(exc))
        return self.execution_engine.execute(command)

    def cancel(self, order_id: str, *, lifecycle_reason: str = "MANUAL") -> ExecutionReport:
        return self.execution_engine.cancel(order_id, lifecycle_reason=lifecycle_reason)

    def query(self, order_id: str) -> ExecutionReport | None:
        return self.execution_engine.query(order_id)
