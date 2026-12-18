from dataclasses import dataclass
from decimal import Decimal

from contracts.trading_state import TradingHealthSnapshot
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.types import BrokerOrderCommand, BrokerOrderResponse
from contracts.order_quantity_limit import enforce_order_quantity_limit
from environments.live.contracts import LiveSafetyPolicy
from environments.live.futures_broker_command_adapter import KisFuturesBrokerCommandAdapter
from environments.live.idempotency import IdempotencyRegistry, OrderIdentity
from environments.live.broker.kis_order_payload import KisDomesticFuturesOrderPayloadAdapter
from environments.live.broker.kis_order_transport import KISDomesticFuturesOrderTransport


@dataclass
class LiveBrokerAdapter:
    transport: object
    gate: object
    policy: LiveSafetyPolicy
    idempotency: IdempotencyRegistry
    futures_command_adapter: KisFuturesBrokerCommandAdapter | None = None
    connected: bool = False

    def connect(self) -> bool:
        self.connected = bool(self.transport.authenticate())
        return self.connected

    def submit(self, command: BrokerOrderCommand, identity: OrderIdentity, account_age_seconds: float, *, health: TradingHealthSnapshot | None = None, daily_pnl: Decimal | None = None, current_position_quantity: int | None = None) -> BrokerOrderResponse:
        enforce_order_quantity_limit(command, boundary="LiveBrokerAdapter.submit")
        if not self.connected:
            raise RuntimeError("live broker is disconnected")
        if command.asset_type != "FUTURES":
            raise RuntimeError("LIVE_BROKER_FUTURES_ONLY")
        instrument_identity = command.instrument_identity
        if not isinstance(instrument_identity, FuturesInstrumentIdentity):
            raise RuntimeError("LIVE_BROKER_FUTURES_IDENTITY_REQUIRED")
        if instrument_identity.instrument_id != command.instrument_id:
            raise RuntimeError("LIVE_BROKER_FUTURES_IDENTITY_MISMATCH")
        identity_source = instrument_identity.identity_source.upper()
        if not identity_source.startswith("KIS_FUTURES_MASTER") or "KRX" in identity_source:
            raise RuntimeError("LIVE_BROKER_FUTURES_IDENTITY_NOT_AUTHORITATIVE")
        if not self.idempotency.reserve(identity):
            raise RuntimeError("duplicate client order identity")

        if hasattr(self.gate, "risk_guard"):
            gate = self.gate.evaluate(command.quantity, account_age_seconds, health=health, daily_pnl=daily_pnl, current_position_quantity=current_position_quantity, side=command.side, order_purpose=command.order_purpose, position_role=command.position_role)
        else:
            gate = self.gate.evaluate(command.quantity, account_age_seconds)
        if not gate.allowed:
            raise RuntimeError(gate.reason)

        broker_command = command
        if command.asset_type == "FUTURES":
            if self.futures_command_adapter is None:
                raise RuntimeError("FUTURES_COMMAND_ADAPTER_REQUIRED")
            broker_command = self.futures_command_adapter.to_broker_command(command)

        return self.transport.submit(broker_command)
