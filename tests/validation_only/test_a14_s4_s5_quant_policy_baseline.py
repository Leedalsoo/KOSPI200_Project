import json
import runpy
from pathlib import Path


def _policy() -> dict:
    path = Path(__file__).resolve().parents[2] / "config" / "validation_only" / "A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_s4_is_enabled_only_inside_isolated_synthetic_validation() -> None:
    policy = _policy()
    s4 = policy["s4"]
    assert s4["enabled"] is True
    assert s4["scope"] == "ISOLATED_SYNTHETIC_VALIDATION"
    assert s4["shared_runtime_enabled"] is False
    assert s4["production_runtime_enabled"] is False
    assert s4["real_vts_enabled"] is False
    assert s4["live_enabled"] is False
    assert s4["orders_enabled"] is False


def test_s5_d2_d8_quant_baseline_and_fail_closed_boundaries() -> None:
    policy = _policy()
    s5 = policy["s5"]
    assert s5["policy_state"] == "APPROVED_FOR_SYNTHETIC_VALIDATION_ONLY"
    assert s5["production_entry_approved"] is False
    assert s5["D2"]["min_gap_points"] == 1.0
    assert s5["D3"]["adverse_reversal_points"] == 0.5
    assert s5["D3"]["consecutive_confirmations"] == 2
    assert s5["D3"]["advance_points"] == 1.0
    assert s5["D4"]["stop_loss_from_entry_premium_pct"] == 25
    assert s5["D4"]["take_profit_from_entry_premium_pct"] == 50
    assert s5["D4"]["trailing_activation_profit_pct"] == 30
    assert s5["D4"]["trailing_drawdown_from_peak_pct"] == 20
    assert s5["D5"]["daily_whipsaw_limit"] == 2
    assert s5["D5"]["same_gap_episode_reentry"] is False
    assert s5["D6"]["session_end_action"] == "CLOSE_ALL"
    assert s5["D6"]["overnight_carry"] is False
    assert s5["D7"]["quote_max_age_seconds"] == 2
    assert s5["D7"]["max_spread_to_mid_pct"] == 10
    assert s5["D7"]["midpoint_fill_allowed"] is False
    assert s5["D8"]["blind_retry"] is False
    assert s5["D8"]["new_entry_before_reconciliation"] is False
    assert policy["global_risk_overlay"]["account_capital_krw"] is None
    assert policy["global_risk_overlay"]["account_risk_limits_krw"] is None
    assert policy["global_risk_overlay"]["new_pairs_allowed"] == 0
    assert policy["global_risk_overlay"]["operational_config_mutated"] is False


def test_s5_runner_uses_approved_policy_file_not_superseded_assumptions() -> None:
    root = Path(__file__).resolve().parents[2]
    namespace = runpy.run_path(str(root / "verification" / "run_a14_s5_d2_d8_assumed_boundary_20261207.py"))
    assumptions = namespace["ASSUMPTIONS"]
    assert assumptions["D4"]["stop_loss_from_entry_premium_pct"] == 25
    assert assumptions["D4"]["take_profit_from_entry_premium_pct"] == 50
    assert assumptions["D4"]["trailing_activation_profit_pct"] == 30
    assert assumptions["D4"]["trailing_drawdown_from_peak_pct"] == 20
    assert assumptions["D7"]["max_spread_to_mid_pct"] == 10
    assert assumptions["D7"]["buy_price_basis"] == "ASK"
    assert assumptions["D7"]["sell_price_basis"] == "BID"
    assert assumptions["D7"]["midpoint_fill_allowed"] is False


def test_s4_isolated_activation_keeps_account_gates_closed() -> None:
    from core.strategy.track4_gamma_scalping import Track4GammaScalping

    strategy = Track4GammaScalping(enabled=True, capital_gate_min=None, risk_limits_available=False)
    assert strategy.enabled is True
    assert strategy.capital_gate_min is None
    assert strategy.risk_limits_available is False
