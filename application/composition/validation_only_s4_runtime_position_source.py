from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from contracts.futures_contract_spec import FuturesProductType
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.types import OptionInstrumentIdentity


@dataclass(frozen=True)
class S4RuntimePositionSnapshot:
    owned_option_quantity: int
    actual_hedge_qty: int
    pending_hedge_qty: int


class ValidationOnlyS4RuntimePositionSource:
    """Run-scoped S4 position projection from the Virtual Bridge ledgers only."""

    validation_only = True
    production_runtime_eligible = False
    provenance = "SYNTHETIC:DERIVED_SCENARIO"

    def __init__(self, bridge: Any, *, run_id: str) -> None:
        if not run_id or bridge is None:
            raise ValueError("S4_VALIDATION_POSITION_SOURCE_ARGUMENTS_REQUIRED")
        self.bridge = bridge
        self.run_id = run_id

    def snapshot(self, *, option_instrument_id: str) -> S4RuntimePositionSnapshot:
        if not str(option_instrument_id).startswith("SYNTHETIC_CONTRACT:"):
            raise ValueError("S4_SYNTHETIC_OPTION_IDENTITY_REQUIRED")
        lots = tuple(self.bridge.position_lot_store.open_lots())
        owned_options = tuple(
            lot for lot in lots
            if lot.run_id == self.run_id
            and lot.strategy_id == "track4_gamma_scalping"
            and lot.instrument_id == option_instrument_id
            and isinstance(lot.instrument_identity, OptionInstrumentIdentity)
            and str(lot.identity_source).startswith("SYNTHETIC:")
        )
        all_s4_options = tuple(
            lot for lot in lots
            if lot.run_id == self.run_id
            and lot.strategy_id == "track4_gamma_scalping"
            and isinstance(lot.instrument_identity, OptionInstrumentIdentity)
            and lot.remaining_quantity > 0
        )
        if len({lot.instrument_id for lot in all_s4_options}) > 1:
            raise ValueError("S4_AGGREGATE_OPTION_GREEKS_NOT_AVAILABLE_FOR_MULTI_INSTRUMENT_POSITION")
        owned_option_quantity = sum(lot.remaining_quantity for lot in owned_options)
        futures_lots = tuple(
            lot for lot in lots
            if lot.run_id == self.run_id
            and lot.strategy_id == "track4_gamma_scalping"
            and isinstance(lot.instrument_identity, FuturesInstrumentIdentity)
            and lot.instrument_identity.product_type is FuturesProductType.MINI
            and str(lot.identity_source).startswith("SYNTHETIC:")
        )
        actual_hedge_qty = sum(
            lot.remaining_quantity if lot.side == "BUY" else -lot.remaining_quantity
            for lot in futures_lots
        )
        pending_hedge_qty = 0
        for client_order_id, (plan, leg, command) in tuple(self.bridge.pending_legs.items()):
            if plan.strategy_id != "track4_gamma_scalping" or not str(plan.group_id).startswith(self.run_id):
                continue
            identity = getattr(leg, "instrument_identity", None)
            if not isinstance(identity, FuturesInstrumentIdentity) or identity.product_type is not FuturesProductType.MINI:
                continue
            reports = tuple(
                report for report in self.bridge.groups.get(plan.group_id, ())
                if report.client_order_id == client_order_id
            )
            if not reports:
                raise ValueError("S4_PENDING_HEDGE_ORDER_REPORT_UNAVAILABLE")
            latest = reports[-1]
            status = str(getattr(latest, "status", "")).upper()
            if status in {"UNKNOWN", "RECONCILIATION_REQUIRED"}:
                raise ValueError("S4_PENDING_HEDGE_ORDER_RECONCILIATION_REQUIRED")
            if status not in {"NEW", "OPEN", "PENDING", "PARTIALLY_FILLED"}:
                continue
            quantity = int(getattr(latest, "remaining_quantity", 0) or 0)
            if quantity > 0:
                pending_hedge_qty += quantity if str(leg.side).upper() == "BUY" else -quantity
        return S4RuntimePositionSnapshot(
            owned_option_quantity=owned_option_quantity,
            actual_hedge_qty=actual_hedge_qty,
            pending_hedge_qty=pending_hedge_qty,
        )
