from contracts.types import BrokerOrderCommand, ExecutionReport
from contracts.order_quantity_limit import OrderQuantityLimitError, enforce_order_quantity_limit, rejected_execution_report
from environments.virtual.execution.execution_event_deduplicator import ExecutionEventDeduplicator
from environments.virtual.position.virtual_position_fill_adapter import VirtualPositionFillAdapter


class VirtualExecutionPositionBridge:
    """Environment-owned bridge from one broker execution to Position settlement."""

    def __init__(self, broker, deduplicator: ExecutionEventDeduplicator, fill_adapter: VirtualPositionFillAdapter):
        self.broker = broker
        self.deduplicator = deduplicator
        self.fill_adapter = fill_adapter

    def submit(self, command: BrokerOrderCommand) -> ExecutionReport:
        try:
            enforce_order_quantity_limit(command, boundary="VirtualExecutionPositionBridge.submit")
        except OrderQuantityLimitError as exc:
            return rejected_execution_report(command, str(exc))
        report = self.broker.submit(command)
        if self.deduplicator.accept(report):
            self.fill_adapter.apply(command, report)
        return report
