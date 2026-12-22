from dataclasses import dataclass
from decimal import Decimal
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.types import BrokerOrderCommand, OptionInstrumentIdentity, SyntheticCashBasketIdentity
from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
from shared.contracts.canonical import CanonicalAssetType, CanonicalOptionType, CanonicalOrderCommand, CanonicalOrderSide

class VSSFCommandContextError(ValueError):
    pass

@dataclass(frozen=True)
class CanonicalVSSFCommandContextProvider:
    """Concrete Standard BrokerOrderCommand -> Reference CanonicalOrderCommand adapter."""

    def build_command(self, order: BrokerOrderCommand) -> CanonicalOrderCommand:
        identity = order.instrument_identity
        if not order.client_order_id: raise VSSFCommandContextError("CLIENT_ORDER_ID_REQUIRED")
        if not order.track_id: raise VSSFCommandContextError("TRACK_ID_REQUIRED")
        if order.quantity <= 0: raise VSSFCommandContextError("QUANTITY_REQUIRED")
        if order.requested_price is None: raise VSSFCommandContextError("REQUESTED_PRICE_REQUIRED")
        if order.side not in {CanonicalOrderSide.BUY.value, CanonicalOrderSide.SELL.value}: raise VSSFCommandContextError("CANONICAL_SIDE_REQUIRED")
        if not order.tag_id: raise VSSFCommandContextError("TAG_ID_REQUIRED")
        asset_type = order.asset_type
        if asset_type == CanonicalAssetType.OPTION.value:
            if not isinstance(identity, OptionInstrumentIdentity):
                raise VSSFCommandContextError("OPTION_IDENTITY_TYPE_REQUIRED")
            if identity.instrument_id != order.instrument_id: raise VSSFCommandContextError("INSTRUMENT_IDENTITY_MISMATCH")
            if not identity.symbol or not identity.expiry: raise VSSFCommandContextError("OPTION_IDENTITY_INCOMPLETE")
            try:
                exact_expiry = require_exact_option_expiry(identity.expiry)
            except CanonicalOptionExpiryError as exc:
                raise VSSFCommandContextError("OPTION_EXPIRY_EXACT_DATE_REQUIRED") from exc
            if identity.option_type not in {CanonicalOptionType.CALL.value, CanonicalOptionType.PUT.value}: raise VSSFCommandContextError("CANONICAL_OPTION_TYPE_REQUIRED")
            if identity.strike is None or identity.strike <= Decimal("0"): raise VSSFCommandContextError("OPTION_STRIKE_REQUIRED")
            option_type, strike, symbol, expiry = CanonicalOptionType(identity.option_type), float(identity.strike), identity.symbol, exact_expiry
        elif asset_type == CanonicalAssetType.FUTURES.value:
            if not isinstance(identity, FuturesInstrumentIdentity):
                raise VSSFCommandContextError("FUTURES_IDENTITY_TYPE_REQUIRED")
            if identity.instrument_id != order.instrument_id: raise VSSFCommandContextError("FUTURES_IDENTITY_REQUIRED")
            if identity.contract_multiplier is None or identity.contract_multiplier <= 0: raise VSSFCommandContextError("FUTURES_CONTRACT_MULTIPLIER_REQUIRED")
            option_type, strike, symbol, expiry = None, 0.0, order.broker_symbol or order.instrument_id, ""
        elif asset_type == CanonicalAssetType.CASH_BASKET.value:
            if (
                not isinstance(identity, SyntheticCashBasketIdentity)
                or order.strategy_id != "Strategy_3_StatArb"
                or order.order_purpose not in {"TRACK3_SYNTHETIC_VALIDATION_ONLY", "CLOSE_STAT_ARB"}
                or not str(identity.identity_source or "").startswith("SYNTHETIC:")
                or identity.instrument_id != order.instrument_id
            ):
                raise VSSFCommandContextError("S3_SYNTHETIC_CASH_BASKET_IDENTITY_REQUIRED")
            option_type, strike, symbol, expiry = None, 0.0, identity.symbol, ""
        else:
            raise VSSFCommandContextError("UNSUPPORTED_ASSET_TYPE")
        multiplier = getattr(identity, "contract_multiplier", None)
        return CanonicalOrderCommand(
            client_order_id=order.client_order_id, track_id=order.track_id, asset_type=CanonicalAssetType(order.asset_type),
            side=CanonicalOrderSide(order.side), qty=order.quantity, price=float(order.requested_price), option_type=option_type,
            strike=strike, symbol=symbol, expiry=expiry, tag_id=order.tag_id, strategy_id=order.strategy_id or "",
            group_id=order.group_id or "", leg_id=order.leg_id or "", instrument_id=order.instrument_id,
            contract_multiplier=float(multiplier) if multiplier is not None else None,
            identity_source=getattr(identity, "identity_source", "") or "",
        )
