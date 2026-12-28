from types import SimpleNamespace

from application.composition.track2_terminal_close_executor import execute_with_fresh_track2_close_marks


def test_track2_terminal_close_refreshes_group_marks_before_execution():
    calls = []
    bridge = SimpleNamespace(
        refresh_position_group_marks=lambda **kwargs: calls.append(("refresh", kwargs["strategy_id"])),
        execute=lambda plan: calls.append(("execute", plan.purpose)) or "executed",
    )
    plan = SimpleNamespace(strategy_id="track2_asymmetric_trap", purpose="TRAP_CLOSE")

    assert execute_with_fresh_track2_close_marks(bridge, plan) == "executed"
    assert calls == [("refresh", "track2_asymmetric_trap"), ("execute", "TRAP_CLOSE")]


def test_other_execution_plans_keep_existing_bridge_order():
    calls = []
    bridge = SimpleNamespace(
        refresh_position_group_marks=lambda **kwargs: calls.append(("refresh", kwargs["strategy_id"])),
        execute=lambda plan: calls.append(("execute", plan.purpose)) or "executed",
    )
    plan = SimpleNamespace(strategy_id="track7_volatility_skew_weekly_insurance", purpose="ENTRY")

    assert execute_with_fresh_track2_close_marks(bridge, plan) == "executed"
    assert calls == [("execute", "ENTRY")]
