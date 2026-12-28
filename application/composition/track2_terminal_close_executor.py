"""Track2 validation-only close execution requires fresh marks before terminal routing."""
from __future__ import annotations
from typing import Any

TRACK2_STRATEGY_ID = "track2_asymmetric_trap"
TRACK2_TERMINAL_CLOSE_PURPOSE = "TRAP_CLOSE"


def execute_with_fresh_track2_close_marks(bridge: Any, plan: Any):
    if (getattr(plan, "strategy_id", None) == TRACK2_STRATEGY_ID
            and str(getattr(plan, "purpose", "")) == TRACK2_TERMINAL_CLOSE_PURPOSE):
        bridge.refresh_position_group_marks(strategy_id=TRACK2_STRATEGY_ID)
    return bridge.execute(plan)