from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from contracts.futures_identity_source_port import FuturesIdentitySourcePort, FuturesInstrumentIdentity
from contracts.types import ExecutionLeg, MultiLegExecutionPlan, SyntheticCashBasketIdentity


class Track3MultiLegExecutionPlanAdapter:
    """Build the authoritative Track3 futures + hedge execution plan."""

    STRATEGY_ID = "Strategy_3_StatArb"

    def build_plan(
        self, *, strategy_id: str, group_id: str, side: str, quantity: int,
        identity: FuturesInstrumentIdentity | None,
        hedge_identity_source: FuturesIdentitySourcePort | None = None,
        cash_basket_identity: SyntheticCashBasketIdentity | None = None,
        futures_price: Decimal | None = None, cash_price: Decimal | None = None,
        cash_beta: Decimal = Decimal("1"), validation_only_synthetic: bool = False,
    ) -> MultiLegExecutionPlan:
        if strategy_id != self.STRATEGY_ID:
            raise ValueError("TRACK3_STRATEGY_REQUIRED")
        if not group_id.strip():
            raise ValueError("TRACK3_GROUP_ID_REQUIRED")
        if side not in {"BUY", "SELL"} or quantity <= 0:
            raise ValueError("TRACK3_EXECUTION_ORDER_REQUIRED")
        if identity is None or cash_basket_identity is None:
            raise ValueError("TRACK3_SPREAD_LEG_DEFINITION_UNRESOLVED")
        if not validation_only_synthetic:
            raise ValueError("TRACK3_SYNTHETIC_RUNTIME_APPROVAL_REQUIRED")
        if (
            not str(identity.identity_source).startswith("SYNTHETIC:")
            or not str(identity.instrument_id).strip()
        ):
            raise ValueError("TRACK3_SYNTHETIC_FUTURES_IDENTITY_REQUIRED")
        if futures_price is None or cash_price is None or futures_price <= 0 or cash_price <= 0 or cash_beta <= 0:
            raise ValueError("TRACK3_SYNTHETIC_NOTIONAL_INPUTS_REQUIRED")
        futures_notional = futures_price * identity.contract_multiplier * Decimal(quantity)
        cash_target = futures_notional / (cash_price * cash_beta * cash_basket_identity.unit_multiplier)
        cash_quantity = int(cash_target.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        if cash_quantity <= 0:
            raise ValueError("TRACK3_SYNTHETIC_CASH_HEDGE_QUANTITY_INVALID")
        cash_side = "BUY" if side == "SELL" else "SELL"
        return MultiLegExecutionPlan(
            group_id=group_id,
            strategy_id=strategy_id,
            purpose="TRACK3_SYNTHETIC_VALIDATION_ONLY",
            legs=(
                ExecutionLeg("FUTURES_SPREAD", side, quantity, instrument_identity=identity),
                ExecutionLeg("CASH_BASKET_HEDGE", cash_side, cash_quantity, instrument_identity=cash_basket_identity),
            ),
        )
