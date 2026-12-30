from __future__ import annotations

from decimal import Decimal
from typing import Any

from contracts.option_expiry import require_exact_option_expiry
from contracts.types import ExecutionLeg, MultiLegExecutionPlan, OptionInstrumentIdentity


S4_STRATEGY_ID = "track4_gamma_scalping"
S4_GAMMA_GROUP_SUFFIX = "track4_gamma_scalping-FUTURES-HEDGE"


def build_s4_long_straddle_entry_plan(
    *, option_master: Any, run_id: str, expiry: str, strike: Decimal,
    anchor_instrument_id: str | None = None,
) -> MultiLegExecutionPlan:
    if option_master is None or not run_id:
        raise ValueError("S4_SYNTHETIC_OPTION_MASTER_AND_RUN_ID_REQUIRED")
    exact_expiry = require_exact_option_expiry(expiry)
    exact_strike = Decimal(str(strike))
    if exact_strike <= 0:
        raise ValueError("S4_OPTION_ENTRY_STRIKE_INVALID")
    anchor = None
    anchor_source_key = None
    if anchor_instrument_id is not None:
        anchor = option_master.get_contract_identity(str(anchor_instrument_id))
        anchor_id = str(getattr(anchor, "shrn_iscd", "") or "")
        if anchor is None or not anchor_id.startswith("SYNTHETIC_CONTRACT:") or getattr(anchor, "contract_multiplier", None) is None:
            raise ValueError("S4_SYNTHETIC_OPTION_MASTER_ANCHOR_IDENTITY_REQUIRED")
        suffix = anchor_id.removeprefix("SYNTHETIC_CONTRACT:")
        if len(suffix) == 24 and all(char in "0123456789abcdef" for char in suffix.lower()):
            anchor_source_key = "BASE"
        elif suffix.startswith("S2:"):
            anchor_source_key = "S2"
        elif suffix.startswith("SYNTH-S6-"):
            anchor_source_key = "S6"
        elif suffix.startswith("A23_S7_WEEKLY:"):
            anchor_source_key = "S7"
        elif suffix.startswith("S9-"):
            anchor_source_key = "S9"
        else:
            raise ValueError("S4_SYNTHETIC_OPTION_MASTER_ANCHOR_SOURCE_UNRECOGNIZED")

    legs = []
    for option_type in ("CALL", "PUT"):
        if anchor is None:
            identity = option_master.find_contract_identity(exact_expiry, option_type, exact_strike)
        else:
            scoped_matches = tuple(
                item for item in option_master.list_contract_identities(exact_expiry)
                if str(getattr(item, "option_type", "")).upper() == option_type
                and Decimal(str(getattr(item, "strike", 0))) == exact_strike
                and getattr(item, "contract_multiplier", None) == anchor.contract_multiplier
                and getattr(item, "instrument_family", None) == anchor.instrument_family
                and str(getattr(item, "shrn_iscd", "")).removeprefix("SYNTHETIC_CONTRACT:").startswith({
                    "BASE": "",
                    "S2": "S2:",
                    "S6": "SYNTH-S6-",
                    "S7": "A23_S7_WEEKLY:",
                    "S9": "S9-",
                }[anchor_source_key])
                and (
                    anchor_source_key != "BASE"
                    or (
                        len(str(getattr(item, "shrn_iscd", "")).removeprefix("SYNTHETIC_CONTRACT:")) == 24
                        and all(char in "0123456789abcdef" for char in str(getattr(item, "shrn_iscd", "")).removeprefix("SYNTHETIC_CONTRACT:").lower())
                    )
                )
            )
            identity = scoped_matches[0] if len(scoped_matches) == 1 else None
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
