from __future__ import annotations

from pathlib import Path

from verification.run_a10_s6_s9_strategy_risk_profile_calibration_20261204 import (
    S6_STRATEGY,
    S9_STRATEGY,
    build_evidence,
    load_strategy_pair_inputs,
)

ROOT = Path(__file__).resolve().parents[3]


def test_strategy_specific_pair_risk_inputs_reconcile_to_preserved_profiles():
    inputs = load_strategy_pair_inputs(ROOT)

    s6 = inputs[S6_STRATEGY]
    assert s6["gross_premium_krw"] == 602_500
    assert s6["entry_fee_reserve_krw"] == 2_383
    assert s6["exit_fee_reserve_krw"] == 2_383
    assert s6["max_loss_reserve_krw"] == 607_266
    assert s6["validation_max_loss_cap_krw"] == 622_500

    s9 = inputs[S9_STRATEGY]
    assert s9["put_entry_ask_points"] == "5.0"
    assert s9["call_entry_ask_points"] == "5.4"
    assert s9["synthetic_multiplier"] == 100_000
    assert s9["gross_premium_krw"] == 1_040_000
    assert s9["entry_fee_reserve_krw"] == 250
    assert s9["exit_fee_reserve_krw"] == 250
    assert s9["max_loss_reserve_krw"] == 1_040_500
    assert s9["validation_max_loss_cap_krw"] == 5_000_000


def test_strategy_calibrated_pair_risk_exceeds_generic_no2000_smoke_fixture():
    evidence = build_evidence(ROOT)
    generic = evidence["reconciliation"]["No2000_generic_fixture"]["stress_loss_krw"]

    assert evidence["strategy_pair_inputs"][S6_STRATEGY]["max_loss_reserve_krw"] > generic
    assert evidence["strategy_pair_inputs"][S9_STRATEGY]["max_loss_reserve_krw"] > generic
    assert evidence["reconciliation"]["No2000_generic_fixture"]["classification"] == (
        "GENERIC_ENGINE_SMOKE_TEST_ONLY_NOT_STRATEGY_CALIBRATED"
    )


def test_strategy_calibrated_s6_and_s9_have_zero_pair_capacity_under_current_synthetic_policy():
    evidence = build_evidence(ROOT)

    for strategy_id in (S6_STRATEGY, S9_STRATEGY):
        result = evidence["results"]["baseline"][strategy_id]
        assert result["verdict"] == "VALIDATION_ONLY_NO_CAPACITY"
        assert result["computed_contracts"] == 0
        assert result["strategy_risk_budget_krw"] == 100_000
        assert result["estimated_stress_loss_krw"] == 0
        assert result["order_submission_enabled"] is False


def test_strategy_calibrated_s9_respects_sequential_and_policy_unset_guards():
    evidence = build_evidence(ROOT)

    sequential = evidence["results"]["S9_while_S6_open"]
    assert sequential["verdict"] == "VALIDATION_ONLY_SEQUENTIAL_GUARD"
    assert sequential["computed_contracts"] == 0

    for strategy_id in (S6_STRATEGY, S9_STRATEGY):
        unset = evidence["results"]["approved_account_policy_missing"][strategy_id]
        assert unset["verdict"] == "VALIDATION_ONLY_POLICY_UNSET"
        assert unset["computed_contracts"] == 0


def test_strategy_calibration_records_source_hashes_and_non_live_safety():
    evidence = build_evidence(ROOT)

    assert len(evidence["source_sha256"]) == 11
    assert all(len(value) == 64 for value in evidence["source_sha256"].values())
    assert evidence["safety"]["final_readiness"] == "NOT_READY_FOR_LIVE"
    assert evidence["safety"]["order_submission_enabled"] is False
    assert evidence["safety"]["kis_api_allowed"] is False
