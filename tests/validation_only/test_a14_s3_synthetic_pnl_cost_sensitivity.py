from __future__ import annotations
import pytest
from verification.run_a14_s3_synthetic_pnl_sensitivity_20261207 import run

@pytest.fixture(scope='module')
def evidence():
    return run()

def test_s3_pnl_sensitivity_covers_both_basis_directions(evidence):
    cases = evidence['scenario_cases']
    assert {c['direction'] for c in cases} == {'SHORT_BASIS', 'LONG_BASIS'}
    assert evidence['scenario_count'] == 486
    assert len(cases) == 486

def test_s3_zero_cost_base_cases_preserve_gross_pnl(evidence):
    cases = [c for c in evidence['scenario_cases'] if c['fee_per_fill_krw']=='0' and c['slippage_per_fill_krw']=='0' and c['half_spread_cost_per_fill_krw']=='0' and c['cash_borrow_rate_annual']=='0' and c['adverse_cash_proxy_tracking_error_bps']=='0']
    assert len(cases) == 2
    assert all(c['net_pnl_krw'] == c['gross_pnl_krw'] for c in cases)
    assert all(float(c['net_pnl_krw']) > 0 for c in cases)

def test_s3_adverse_cost_tracking_and_borrow_can_reverse_net_edge(evidence):
    cases = [c for c in evidence['scenario_cases'] if c['fee_per_fill_krw']=='1000' and c['slippage_per_fill_krw']=='1000' and c['half_spread_cost_per_fill_krw']=='500' and c['cash_borrow_rate_annual']=='0.05' and c['adverse_cash_proxy_tracking_error_bps']=='10']
    assert len(cases) == 2
    assert all(float(c['net_pnl_krw']) < 0 for c in cases)

def test_s3_evidence_is_strictly_validation_only(evidence):
    assert evidence['validation_only'] is True
    assert evidence['runtime_eligible'] is False
    assert evidence['production_runtime_eligible'] is False
    assert evidence['kis_api_calls'] == 0
    assert evidence['real_vts_enabled'] is False
    assert evidence['live_enabled'] is False
    assert evidence['order_submission_enabled'] is False
