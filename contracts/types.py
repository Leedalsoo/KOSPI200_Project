from dataclasses import dataclass
from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Mapping, Sequence

from contracts.futures_identity_source_port import FuturesInstrumentIdentity

@dataclass(frozen=True)
class CanonicalMarketTick:
    instrument_id: str
    observed_at: datetime
    price: Decimal
    volume: Decimal | None = None
    source_sequence: int | None = None
    seq_id: int | None = None
    underlying_price: Decimal | None = None
    underlying_symbol: str = ""
    underlying_observed_hour: str = ""
    underlying_source: str = ""


@dataclass(frozen=True)
class CanonicalFuturesQuote:
    """Environment-neutral authoritative futures quote for Virtual execution."""

    instrument_id: str
    observed_at: datetime
    bid_price: Decimal
    ask_price: Decimal
    last_price: Decimal | None = None
    source: str | None = None

    def __post_init__(self) -> None:
        if not self.instrument_id.strip():
            raise ValueError("FUTURES_QUOTE_INSTRUMENT_ID_REQUIRED")
        if self.bid_price <= 0 or self.ask_price <= 0:
            raise ValueError("FUTURES_QUOTE_BID_ASK_REQUIRED")
        if self.ask_price < self.bid_price:
            raise ValueError("FUTURES_QUOTE_CROSSED")


@dataclass(frozen=True)
class DataQuality:
    is_fresh: bool
    is_complete: bool
    source_available: bool
    reason: str | None = None


@dataclass(frozen=True)
class MarketState:
    as_of: datetime
    ticks: Mapping[str, CanonicalMarketTick]
    quality: Mapping[str, DataQuality]


class EnvironmentType(str, Enum):
    HIGH_SPEED = "high_speed"
    VIRTUAL = "virtual"
    PAPER = "paper"
    LIVE = "live"


@dataclass(frozen=True)
class OptionInstrumentIdentity:
    """Environment-neutral authoritative identity for an option instrument."""

    instrument_id: str
    symbol: str
    expiry: str | None = None
    option_type: str | None = None
    strike: Decimal | None = None
    contract_multiplier: Decimal | None = None
    identity_source: str | None = None

    def __post_init__(self) -> None:
        if self.expiry:
            try:
                object.__setattr__(self, "expiry", require_exact_option_expiry(self.expiry))
            except CanonicalOptionExpiryError as exc:
                raise ValueError("OPTION_EXPIRY_EXACT_DATE_REQUIRED") from exc


@dataclass(frozen=True)
class SyntheticCashBasketIdentity:
    """Explicit synthetic-only S3 cash-basket identity; never a KIS/ETF identity."""

    instrument_id: str
    symbol: str
    unit_multiplier: Decimal
    identity_source: str

    def __post_init__(self) -> None:
        if self.instrument_id != "SYNTHETIC_CONTRACT:KOSPI200_CASH_BASKET":
            raise ValueError("S3_SYNTHETIC_CASH_BASKET_NAMESPACE_REQUIRED")
        if not self.symbol.strip():
            raise ValueError("S3_SYNTHETIC_CASH_BASKET_SYMBOL_REQUIRED")
        if self.unit_multiplier <= 0:
            raise ValueError("S3_SYNTHETIC_CASH_BASKET_UNIT_MULTIPLIER_REQUIRED")
        if self.identity_source != "SYNTHETIC:DERIVED_SCENARIO":
            raise ValueError("S3_SYNTHETIC_CASH_BASKET_PROVENANCE_REQUIRED")

    @property
    def contract_multiplier(self) -> Decimal:
        return self.unit_multiplier


@dataclass(frozen=True)
class ExecutionLeg:
    """One typed leg of a strategy-owned multi-leg execution plan.

    Instrument identity resolution remains outside Strategy; strike/option_type are
    explicit strategy outputs and submission policy is intentionally not owned here.
    """

    leg_id: str
    side: str
    quantity: int
    option_type: str | None = None
    strike: Decimal | None = None
    requested_price: Decimal | None = None
    position_role: str = "NONE"
    # Optional authoritative identity for close legs built from open-position lots.
    # Entry plans continue to resolve identity through the existing master/source.
    instrument_identity: OptionInstrumentIdentity | FuturesInstrumentIdentity | SyntheticCashBasketIdentity | None = None


@dataclass(frozen=True)
class MultiLegExecutionPlan:
    """Lossless strategy plan for one logical multi-leg intent.

    This is additive to OrderIntent. It describes legs only; atomicity, ordering,
    partial-fill compensation and broker submission policy belong to OMS/Execution.
    """

    group_id: str
    strategy_id: str
    legs: Sequence[ExecutionLeg]
    purpose: str | None = None
    strategy_code_version: str | None = None
    strategy_config_version: str | None = None
    strategy_config_hash: str | None = None
    attempt_id: str | None = None

    def __post_init__(self) -> None:
        if self.strategy_config_version is not None and (
            self.strategy_code_version is None
            or self.strategy_config_hash is None
            or len(self.strategy_config_hash) != 64
        ):
            raise ValueError("MULTI_LEG_STRATEGY_CONFIG_PROVENANCE_INVALID")
        if self.strategy_config_hash is not None and self.strategy_config_version is None:
            raise ValueError("MULTI_LEG_STRATEGY_CONFIG_VERSION_REQUIRED")
        if not self.group_id:
            raise ValueError("group_id must be non-empty")
        if not self.legs:
            raise ValueError("MultiLegExecutionPlan requires at least one leg")
        leg_ids = [leg.leg_id for leg in self.legs]
        if len(set(leg_ids)) != len(leg_ids):
            raise ValueError("leg_id values must be unique within a plan")
        if any(leg.quantity <= 0 for leg in self.legs):
            raise ValueError("leg quantity must be positive")


@dataclass(frozen=True)
class MultiLegDecision:
    """Approved Decision transport for one strategy-owned multi-leg plan."""

    signal_id: str
    strategy_id: str
    plan: MultiLegExecutionPlan

    def __post_init__(self) -> None:
        if not self.signal_id:
            raise ValueError("MULTI_LEG_SIGNAL_ID_REQUIRED")
        if not self.strategy_id:
            raise ValueError("MULTI_LEG_STRATEGY_ID_REQUIRED")
        if self.plan.strategy_id != self.strategy_id:
            raise ValueError("MULTI_LEG_STRATEGY_ID_MISMATCH")


@dataclass(frozen=True)
class OrderIntent:
    """Environment-neutral instruction emitted by Core/OMS.

    instrument_identity preserves domain identity without introducing broker-specific fields.
    The additive execution/provenance fields preserve existing program semantics
    without moving broker-specific details into Core.
    """

    client_order_id: str
    instrument_id: str
    side: str
    quantity: int
    intent_type: str
    strategy_id: str | None = None
    risk_context: str | None = None
    instrument_identity: OptionInstrumentIdentity | FuturesInstrumentIdentity | SyntheticCashBasketIdentity | None = None
    asset_type: str | None = None
    requested_price: Decimal | None = None
    order_type: str | None = None
    order_purpose: str | None = None
    track_id: str | None = None
    tag_id: str | None = None
    group_id: str | None = None
    leg_id: str | None = None
    position_role: str = "NONE"


@dataclass(frozen=True)
class BrokerOrderCommand:
    """Environment-specific translation of an OrderIntent."""

    client_order_id: str
    instrument_id: str
    side: str
    quantity: int
    order_type: str
    broker_symbol: str | None = None
    session_id: str | None = None
    instrument_identity: OptionInstrumentIdentity | FuturesInstrumentIdentity | SyntheticCashBasketIdentity | None = None
    asset_type: str | None = None
    requested_price: Decimal | None = None
    strategy_id: str | None = None
    order_purpose: str | None = None
    track_id: str | None = None
    tag_id: str | None = None
    group_id: str | None = None
    leg_id: str | None = None
    position_role: str = "NONE"
    allow_quantity_split: bool = False


@dataclass(frozen=True)
class BrokerOrderResponse:
    """Transport-level broker ACK/result; not an execution or fill report."""

    client_order_id: str
    accepted: bool
    broker_order_id: str | None = None
    broker_code: str | None = None
    message: str | None = None
    raw_response: Mapping[str, object] | None = None


@dataclass(frozen=True)
class OrderAckEvent:
    """Canonical order acknowledgement event; never an execution/fill."""

    client_order_id: str
    accepted: bool
    broker_order_id: str | None = None
    broker_code: str | None = None
    message: str | None = None


@dataclass(frozen=True)
class ExecutionFill:
    """One immutable execution event belonging to an order lifecycle."""

    execution_id: str
    filled_quantity: int
    execution_price: Decimal
    execution_timestamp: datetime
    fee: Decimal

    def __post_init__(self) -> None:
        if not self.execution_id or not self.execution_id.strip():
            raise ValueError("EXECUTION_FILL_ID_REQUIRED")
        if self.filled_quantity <= 0:
            raise ValueError("EXECUTION_FILL_QUANTITY_INVALID")
        if self.execution_price <= 0 or self.fee < 0:
            raise ValueError("EXECUTION_FILL_VALUE_INVALID")
        if self.execution_timestamp is None:
            raise ValueError("EXECUTION_FILL_TIMESTAMP_REQUIRED")


@dataclass(frozen=True)
class ExecutionReport:
    """Canonical execution result returned by an Environment adapter."""

    client_order_id: str
    broker_order_id: str | None
    execution_id: str | None
    status: str
    filled_quantity: int
    remaining_quantity: int
    execution_price: Decimal | None
    execution_timestamp: datetime | None
    fee: Decimal | None = None
    source_freshness: DataQuality | None = None
    rejected_reason: str | None = None
    group_id: str | None = None
    leg_id: str | None = None
    submitted_at: datetime | None = None
    lifecycle_reason: str | None = None
    execution_fills: tuple[ExecutionFill, ...] = ()


@dataclass(frozen=True)
class AccountSnapshot:
    """Environment-neutral account read model."""

    as_of: datetime
    balances: Mapping[str, Decimal]
    freshness: DataQuality


@dataclass(frozen=True)
class PositionSnapshot:
    """Environment-neutral position read model."""

    as_of: datetime
    positions: Mapping[str, Decimal]
    freshness: DataQuality


@dataclass(frozen=True)
class ProviderHealth:
    """Environment-neutral provider health result."""

    available: bool
    as_of: datetime | None = None
    reason: str | None = None
    source: str | None = None
    observed_at: datetime | None = None
    freshness_seconds: float | None = None


__all__: Sequence[str] = (
    "AccountSnapshot",
    "BrokerOrderCommand",
    "BrokerOrderResponse",
    "CanonicalMarketTick",
    "DataQuality",
    "EnvironmentType",
    "ExecutionFill",
    "ExecutionReport",
    "ExecutionLeg",
    "MultiLegExecutionPlan",
    "MultiLegDecision",
    "OrderAckEvent",
    "MarketState",
    "OrderIntent",
    "OptionInstrumentIdentity",
    "PositionSnapshot",
    "ProviderHealth",
)



@dataclass(frozen=True)
class OrderBookLevel:
    level: int
    price: Decimal | None = None
    quantity: Decimal | None = None


@dataclass(frozen=True)
class MarketQuote:
    last: Decimal | None = None
    bid: Decimal | None = None
    ask: Decimal | None = None
    volume: Decimal | None = None


@dataclass(frozen=True)
class MarketOrderBook:
    bids: Sequence[OrderBookLevel] = ()
    asks: Sequence[OrderBookLevel] = ()
    total_bid_quantity: Decimal | None = None
    total_ask_quantity: Decimal | None = None


@dataclass(frozen=True)
class MarketAnalytics:
    implied_volatility: Decimal | None = None
    delta: Decimal | None = None
    gamma: Decimal | None = None
    theta: Decimal | None = None
    vega: Decimal | None = None


@dataclass(frozen=True)
class MarketDataProvenance:
    endpoints: Sequence[str] = ()
    tr_ids: Sequence[str] = ()
    source_timestamps: Sequence[str] = ()
    metadata: Sequence[tuple[str, str]] = ()


@dataclass(frozen=True)
class RawMarketDataReference:
    raw_id: str
    content_hash: str | None = None


@dataclass(frozen=True)
class MarketObservation:
    observation_id: str
    observed_at: datetime | None
    collected_at: datetime
    source: str
    provider: str
    schema_version: str
    run_id: str
    contract: OptionInstrumentIdentity
    quote: MarketQuote
    order_book: MarketOrderBook
    analytics: MarketAnalytics
    provenance: MarketDataProvenance
    raw_reference: RawMarketDataReference | None = None
    underlying_price: Decimal | None = None
    underlying_symbol: str = ""
    underlying_observed_hour: str = ""
    underlying_source: str = ""

    def __post_init__(self) -> None:
        if not self.observation_id:
            raise ValueError("MARKET_OBSERVATION_CONTRACT_ID_REQUIRED")
        if not self.contract.instrument_id or not self.contract.symbol:
            raise ValueError("MARKET_OBSERVATION_CONTRACT_ID_REQUIRED")
        if not self.source or not self.provider or not self.schema_version or not self.run_id:
            raise ValueError("MARKET_OBSERVATION_METADATA_REQUIRED")


__all__ += (
    "MarketAnalytics",
    "MarketDataProvenance",
    "MarketObservation",
    "MarketOrderBook",
    "MarketQuote",
    "OrderBookLevel",
    "RawMarketDataReference",
)
