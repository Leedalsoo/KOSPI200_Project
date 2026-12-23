from __future__ import annotations

from decimal import Decimal
from typing import Any

from contracts.option_expiry import require_exact_option_expiry
from contracts.types import ExecutionLeg, MultiLegExecutionPlan, OptionInstrumentIdentity


S4_STRATEGY_ID = "track4_gamma_scalping"
S4_GAMMA_GROUP_SUFFIX = "track4_gamma_scalping-FUTURES-HEDGE"


def build_s4_long_straddle_entry_plan(
    *, option_master: Any, run_id: str, expiry: str, strike: Decimal,
) -> MultiLegExecutionPlan:
    if option_master is None or not run_id:
        raise ValueError("S4_SYNTHETIC_OPTION_MASTER_AND_RUN_ID_REQUIRED")
    exact_expiry = require_exact_option_expiry(expiry)
    exact_strike = Decimal(str(strike))
    if exact_strike <= 0:
        raise ValueError("S4_OPTION_ENTRY_STRIKE_INVALID")
    legs = []
    for option_type in ("CALL", "PUT"):
        identity = option_master.find_contract_identity(exact_expiry, option_type, exact_strike)
        if (
            identity is None
            or not str(getattr(identity, "shrn_iscd", "")).startswith("SYNTHETIC_CONTRACT:")
            or str(getattr(identity, "option_type", "")).upper() != option_type
            or str(getattr(identity, "expiry", "")).replace("-", "")[:8] != exact_expiry
            or Decimal(str(getattr(identity, "strike", 0))) != exact_strike
            or identity.contract_multiplier is None
        ):
            raise ValueError(f"S4_SYNTHETIC_OPTION_MASTER_IDENTITY_REQUIRED:{option_type}")
        option_identity = OptionInstrumentIdentity(
            instrument_id=(identity.stnd_iscd or identity.shrn_iscd),
            symbol=identity.shrn_iscd,
            expiry=exact_expiry,
            option_type=option_type,
            strike=exact_strike,
            contract_multiplier=Decimal(str(identity.contract_multiplier)),
            identity_source="SYNTHETIC:DERIVED_SCENARIO",
        )
        legs.append(ExecutionLeg(
            leg_id=f"s4-long-{option_type.lower()}",
            side="BUY",
            quantity=1,
            option_type=option_type,
            strike=exact_strike,
            position_role="NONE",
            instrument_identity=option_identity,
        ))
    if len({leg.instrument_identity.contract_multiplier for leg in legs}) != 1:
        raise ValueError("S4_STRADDLE_MULTIPLIER_MISMATCH")
    return MultiLegExecutionPlan(
        group_id=f"{run_id}-{S4_GAMMA_GROUP_SUFFIX}",
        strategy_id=S4_STRATEGY_ID,
        purpose="S4_OPTION_ENTRY",
        legs=tuple(legs),
    )


def build_s4_terminal_exit_plan(*, multi_leg_bridge: Any) -> MultiLegExecutionPlan:
    if multi_leg_bridge is None:
        raise ValueError("S4_MULTI_LEG_BRIDGE_REQUIRED")
    return multi_leg_bridge.build_close_plan_from_open_lots(
        strategy_id=S4_STRATEGY_ID,
        purpose="S4_OPTION_TERMINAL_EXIT",
    )
