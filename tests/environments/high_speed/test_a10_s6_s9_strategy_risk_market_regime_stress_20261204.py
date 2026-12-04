from pathlib import Path

from verification.run_a10_s6_s9_strategy_risk_market_regime_stress_20261204 import (
    S6_STRATEGY,
    S9_STRATEGY,
    build_evidence,
)

ROOT = Path(__file__).resolve().parents[3]


def test_strategy_market_regime_matrix_has_baseline_and_independent_shocks():
    evidence = build_evidence(ROOT)
    assert len(evidence["scenarios"]) == 12
    assert evidence["scope"]["strategy_order"] == ["S6", "S9"]
    assert evidence["scope"]["risk_unit"] == "one PUT + one CALL pair, one contract per leg"
    assert evidence["scope"]["runtime_integration"] is False


def test_baseline_synthetic_stress_policy_can_fit_both_strategy_pairs():
    evidence = build_evidence(ROOT)
    baseline = evidence["scenarios"]["baseline"]
    assert baseline[S6_STRATEGY]["verdict"] == "VALIDATION_ONLY_ALLOW"
    assert baseline[S6_STRATEGY]["computed_contracts"] == 1
    assert baseline[S9_STRATEGY]["verdict"] == "VALIDATION_ONLY_ALLOW"
    assert baseline[S9_STRATEGY]["computed_contracts"] == 1


def test_single_market_shocks_reduce_or_remove_capacity_by_strategy():
    evidence = build_evidence(ROOT)
    for scenario in ("volatility_2x", "spread_2x", "depth_half", "days_to_expiry_half", "account_drawdown_10pct"):
        results = evidence["scenarios"][scenario]
        assert results[S6_STRATEGY]["computed_contracts"] == 1
        assert results[S9_STRATEGY]["computed_contracts"] == 0
        assert results[S9_STRATEGY]["verdict"] == "VALIDATION_ONLY_NO_CAPACITY"


def test_combined_market_shock_and_drawdown_exhaust_capacity():
    evidence = build_evidence(ROOT)
    for scenario in ("combined_market_shock", "account_drawdown_20pct"):
        for strategy_id in (S6_STRATEGY, S9_STRATEGY):
            result = evidence["scenarios"][scenario][strategy_id]
            assert result["computed_contracts"] == 0
            assert result["verdict"] == "VALIDATION_ONLY_NO_CAPACITY"


def test_cash_margin_depth_and_quote_freshness_boundaries_are_explicit():
    evidence = build_evidence(ROOT)
    for strategy_id in (S6_STRATEGY, S9_STRATEGY):
        assert evidence["scenarios"]["cash_one_krw_below"][strategy_id]["reason_codes"] == ["PREMIUM_CAPACITY"]
        assert evidence["scenarios"]["margin_one_krw_below"][strategy_id]["reason_codes"] == ["MARGIN_CAPACITY"]
        assert evidence["scenarios"]["zero_depth"][strategy_id]["reason_codes"] == [
            "RISK_BUDGET_CAPACITY", "LIQUIDITY_CAPACITY", "MARKET_RISK_LIMIT"
        ]
        assert evidence["scenarios"]["stale_quote"][strategy_id]["verdict"] == "VALIDATION_ONLY_INPUT_INCOMPLETE"


def test_market_regime_evidence_is_hash_bound_and_never_live_eligible():
    evidence = build_evidence(ROOT)
    assert len(evidence["source_sha256"]) >= 12
    assert all(len(value) == 64 for value in evidence["source_sha256"].values())
    assert evidence["safety"]["final_readiness"] == "NOT_READY_FOR_LIVE"
    assert evidence["safety"]["order_submission_enabled"] is False
    assert evidence["safety"]["kis_api_allowed"] is False
    assert evidence["safety"]["runtime_integration"] is False
