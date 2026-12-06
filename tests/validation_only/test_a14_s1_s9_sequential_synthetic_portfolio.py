from __future__ import annotations
from verification.run_a14_s1_s9_sequential_synthetic_portfolio_20261207 import run


def test_s1_s9_shared_portfolio_sequentially_opens_and_closes_with_s4_disabled():
    report=run()
    p=report['portfolio']
    assert p['active_strategies']==8
    assert p['disabled_strategies']==1
    assert report['s4_operational_status'] == 'ISOLATED_SYNTHETIC_VALIDATION_ONLY_NOT_SHARED_RUNTIME'
    assert report['s5_d2_d8_status'] == 'USER_APPROVED_SYNTHETIC_VALIDATION_ONLY'
    assert any(a['path'].endswith('A14_S5_D2_D8_POLICY_BASELINE_20261207.json') for a in report['source_anchors'])
    assert p['open_positions_after_close']==0
    assert p['unique_execution_ids']==42

def test_s1_s9_risk_budget_and_shared_instrument_exposure_aggregate_conservatively():
    p=run()['portfolio']
    assert p['peak_reserved_risk_krw']==3_997_766
    assert p['risk_budget_headroom_krw']==1_002_234
    assert p['shared_instrument_exposure']['SYNTHETIC_CONTRACT:PORTFOLIO:SHARED_CALL']==2

def test_s1_s9_synthetic_costs_and_net_pnl_reconcile():
    p=run()['portfolio']
    assert p['total_gross_pnl_krw']==330_000
    assert p['total_execution_cost_krw']==15_750
    assert p['total_net_pnl_krw']==314_250
    assert p['ending_equity_assumed_krw']==100_314_250

def test_s1_s9_portfolio_remains_validation_only_and_does_not_mutate_account():
    report=run()
    assert report['validation_only'] is True
    assert report['runtime_eligible'] is False
    assert report['production_runtime_eligible'] is False
    assert report['account_capital_operational'] is None
    assert report['account_risk_operational'] is None
    assert report['operational_config_mutated'] is False
    assert report['kis_api_calls']==0
    assert report['real_vts_enabled'] is False
    assert report['live_enabled'] is False
    assert report['real_account_enabled'] is False
    assert report['order_submission_enabled'] is False
