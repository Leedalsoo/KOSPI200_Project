from __future__ import annotations

from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any

from contracts.types import (
    BrokerOrderCommand,
    DataQuality,
    ExecutionFill,
    ExecutionLeg,
    ExecutionReport,
    MultiLegExecutionPlan,
    OptionInstrumentIdentity,
)
from core.oms.position_group import (
    LegStatus,
    PositionGroup,
    PositionGroupLeg,
    PositionGroupLegPnL,
    PositionGroupSnapshot,
)


class S9ValidationOnlyProjectionCodec:
    """Typed JSON codec for S9 validation-only execution and group projections."""

    @classmethod
    def encode(cls, value: Any) -> Any:
        if isinstance(value, Decimal):
            return str(value)
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, Enum):
            return value.value
        if is_dataclass(value):
            return cls.encode(asdict(value))
        if isinstance(value, dict):
            return {str(key): cls.encode(item) for key, item in value.items()}
        if isinstance(value, (tuple, list)):
            return [cls.encode(item) for item in value]
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        raise TypeError(f"S9_VALIDATION_PROJECTION_TYPE_UNSUPPORTED:{type(value).__name__}")

    @staticmethod
    def _datetime(value: Any) -> datetime | None:
        return datetime.fromisoformat(value) if isinstance(value, str) and value else None

    @staticmethod
    def identity(value: dict[str, Any] | None) -> OptionInstrumentIdentity | None:
        if not value:
            return None
        return OptionInstrumentIdentity(
            instrument_id=str(value["instrument_id"]),
            symbol=str(value["symbol"]),
            expiry=value.get("expiry"),
            option_type=value.get("option_type"),
            strike=Decimal(str(value["strike"])) if value.get("strike") is not None else None,
            contract_multiplier=Decimal(str(value["contract_multiplier"]))
            if value.get("contract_multiplier") is not None else None,
            identity_source=value.get("identity_source"),
        )

    @classmethod
    def plan(cls, value: dict[str, Any]) -> MultiLegExecutionPlan:
        legs = tuple(ExecutionLeg(
            leg_id=str(item["leg_id"]),
            side=str(item["side"]),
            quantity=int(item["quantity"]),
            option_type=item.get("option_type"),
            strike=Decimal(str(item["strike"])) if item.get("strike") is not None else None,
            requested_price=Decimal(str(item["requested_price"]))
            if item.get("requested_price") is not None else None,
            position_role=str(item.get("position_role") or "NONE"),
            instrument_identity=cls.identity(item.get("instrument_identity")),
        ) for item in value["legs"])
        return MultiLegExecutionPlan(
            group_id=str(value["group_id"]),
            strategy_id=str(value["strategy_id"]),
            legs=legs,
            purpose=value.get("purpose"),
            strategy_code_version=value.get("strategy_code_version"),
            strategy_config_version=value.get("strategy_config_version"),
            strategy_config_hash=value.get("strategy_config_hash"),
            attempt_id=value.get("attempt_id"),
        )

    @classmethod
    def command(cls, value: dict[str, Any]) -> BrokerOrderCommand:
        return BrokerOrderCommand(
            client_order_id=str(value["client_order_id"]),
            instrument_id=str(value["instrument_id"]),
            side=str(value["side"]),
            quantity=int(value["quantity"]),
            order_type=str(value["order_type"]),
            broker_symbol=value.get("broker_symbol"),
            session_id=value.get("session_id"),
            instrument_identity=cls.identity(value.get("instrument_identity")),
            asset_type=value.get("asset_type"),
            requested_price=Decimal(str(value["requested_price"]))
            if value.get("requested_price") is not None else None,
            strategy_id=value.get("strategy_id"),
            order_purpose=value.get("order_purpose"),
            track_id=value.get("track_id"),
            tag_id=value.get("tag_id"),
            group_id=value.get("group_id"),
            leg_id=value.get("leg_id"),
            position_role=str(value.get("position_role") or "NONE"),
            allow_quantity_split=bool(value.get("allow_quantity_split", False)),
        )

    @classmethod
    def report(cls, value: dict[str, Any]) -> ExecutionReport:
        fills = tuple(ExecutionFill(
            execution_id=str(item["execution_id"]),
            filled_quantity=int(item["filled_quantity"]),
            execution_price=Decimal(str(item["execution_price"])),
            execution_timestamp=cls._datetime(item["execution_timestamp"]),
            fee=Decimal(str(item["fee"])),
        ) for item in value.get("execution_fills", ()))
        freshness_data = value.get("source_freshness")
        freshness = DataQuality(**freshness_data) if freshness_data else None
        return ExecutionReport(
            client_order_id=str(value["client_order_id"]),
            broker_order_id=value.get("broker_order_id"),
            execution_id=value.get("execution_id"),
            status=str(value["status"]),
            filled_quantity=int(value["filled_quantity"]),
            remaining_quantity=int(value["remaining_quantity"]),
            execution_price=Decimal(str(value["execution_price"]))
            if value.get("execution_price") is not None else None,
            execution_timestamp=cls._datetime(value.get("execution_timestamp")),
            fee=Decimal(str(value["fee"])) if value.get("fee") is not None else None,
            source_freshness=freshness,
            rejected_reason=value.get("rejected_reason"),
            group_id=value.get("group_id"),
            leg_id=value.get("leg_id"),
            submitted_at=cls._datetime(value.get("submitted_at")),
            lifecycle_reason=value.get("lifecycle_reason"),
            execution_fills=fills,
        )

    @staticmethod
    def group(value: dict[str, Any]) -> PositionGroup:
        legs = tuple(PositionGroupLeg(
            leg_id=str(item["leg_id"]),
            group_id=str(item["group_id"]),
            instrument_id=str(item["instrument_id"]),
            side=str(item["side"]),
            quantity=int(item["quantity"]),
            contract_multiplier=Decimal(str(item["contract_multiplier"])),
            identity_source=str(item["identity_source"]),
            status=LegStatus(str(item["status"])),
        ) for item in value["legs"])
        return PositionGroup(
            group_id=str(value["group_id"]),
            strategy_id=str(value["strategy_id"]),
            direction=str(value["direction"]),
            legs=legs,
        )

    @classmethod
    def snapshot(cls, value: dict[str, Any]) -> PositionGroupSnapshot:
        legs = tuple(PositionGroupLegPnL(
            leg_id=str(item["leg_id"]),
            group_id=str(item["group_id"]),
            instrument_id=str(item["instrument_id"]),
            quantity=int(item["quantity"]),
            contract_multiplier=Decimal(str(item["contract_multiplier"])),
            identity_source=str(item["identity_source"]),
            avg_price=float(item["avg_price"]),
            current_price=float(item["current_price"]),
            unrealized_pnl=float(item["unrealized_pnl"]),
            run_id=str(item["run_id"]),
            client_order_id=str(item["client_order_id"]),
            execution_id=str(item["execution_id"]),
            execution_ids=tuple(item.get("execution_ids", ())),
            mark_source=item.get("mark_source"),
            quote_bid=float(item["quote_bid"]) if item.get("quote_bid") is not None else None,
            quote_ask=float(item["quote_ask"]) if item.get("quote_ask") is not None else None,
            quote_observed_at=cls._datetime(item.get("quote_observed_at")),
        ) for item in value["legs"])
        return PositionGroupSnapshot(
            group_id=str(value["group_id"]),
            strategy_id=str(value["strategy_id"]),
            complete=bool(value["complete"]),
            legs=legs,
            realized_pnl=float(value["realized_pnl"]),
            unrealized_pnl=float(value["unrealized_pnl"]),
            total_pnl=float(value["total_pnl"]),
            fees=float(value["fees"]) if value.get("fees") is not None else None,
            slippage=float(value["slippage"]) if value.get("slippage") is not None else None,
            net_pnl=float(value["net_pnl"]) if value.get("net_pnl") is not None else None,
            initial_net_premium_received=float(value["initial_net_premium_received"])
            if value.get("initial_net_premium_received") is not None else None,
            quote_freshness_verified=False,
        )
