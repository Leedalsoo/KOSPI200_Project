import json
from pathlib import Path

from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4MarketInput


def test_a23_stage10_s4_shared_runtime_approval_is_synthetic_only():
    approval = json.loads(
        Path("config/validation_only/A23_STAGE10_S4_SHARED_RUNTIME_APPROVAL_20261223.json").read_text(encoding="utf-8")
    )
    policy = approval["s4"]
    assert approval["approval_scope"] == "SHARED_RUNTIME_SYNTHETIC_VALIDATION_ONLY"
    assert approval["decision_source"] == "EXPLICIT_USER_APPROVAL_IN_CHAT"
    assert policy["virtual_runtime_eligible"] is True
    assert policy["shared_runtime_enabled"] is True
    assert policy["virtual_runtime_order_execution_enabled"] is True
    assert policy["production_runtime_eligible"] is False
    assert policy["real_vts_enabled"] is False
    assert policy["live_enabled"] is False
    assert policy["real_broker_order_submission_enabled"] is False
    assert policy["co_selection_supported"] is True
    assert policy["shared_runtime_strategy_selection"] == "ALLOW_OTHER_APPROVED_STRATEGIES"
    assert policy["max_hedge_quantity"] == 1
    assert policy["owned_option_lot_required"] is True
    assert policy["greeks_identity_must_match_owned_option_lot"] is True
    assert policy["aggregate_multi_option_greeks_supported"] is False
    assert policy["option_entry_policy_approved"] is False
    assert policy["option_terminal_exit_policy_approved"] is False


def test_s4_delta_inside_deadband_emits_filled_lot_close_intent():
    strategy = Track4GammaScalping(enabled=True, capital_gate_min=1, risk_limits_available=True)
    data = Track4MarketInput(
        observed_at=None,
        current_price=350,
        active_vol=0.01,
        base_vol=0.01,
        time_str="09:01:00",
        current_delta=0.0,
        current_gamma=0.01,
        current_pnl=0,
        current_equity=100000,
        price_history=(349, 350),
        max_hedge_qty=1,
        actual_hedge_qty=-1,
        pending_hedge_qty=0,
        owned_option_quantity=1,
    )
    signals = strategy.evaluate_delta_hedge(
        data, delta=0.0, deadband=0.2, equity=100000,
        max_hedge_qty=1, actual_hedge_qty=-1, pending_hedge_qty=0,
    )
    assert len(signals) == 1
    assert signals[0].execution_proposal.side == "BUY"
    assert signals[0].execution_proposal.tag_id == "GAMMA_REBALANCE_CLOSE"
    assert signals[0].execution_proposal.proposed_quantity == 1

