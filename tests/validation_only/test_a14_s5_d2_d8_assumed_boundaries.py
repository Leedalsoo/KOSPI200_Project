from __future__ import annotations
import json
from pathlib import Path
import pytest
from verification.run_a14_s5_d2_d8_assumed_boundary_20261207 import run

@pytest.fixture(scope='module')
def evidence():
    return run()

def test_s5_d2_gap_direction_and_inclusive_boundary_are_explicit(evidence):
    rows = {r['gap_points']: r for r in evidence['d2_gap_direction_matrix']}
    assert rows['1']['primary_option_buy'] == 'CALL'
    assert rows['-1']['primary_option_buy'] == 'PUT'
    assert rows['0']['primary_option_buy'] is None
    assert rows['1']['eligible_at_min_gap'] is True
    missing_anchor = next(r for r in evidence['d2_gap_direction_matrix'] if r.get('anchor_verified') is False)
    assert missing_anchor['eligible_at_min_gap'] is False
    assert missing_anchor['reason'] == 'MISSING_OR_UNVERIFIED_ANCHOR'

def test_s5_d3_requires_confirmed_adverse_move_before_advance(evidence):
    cases = evidence['d3_hedge_boundary_cases']
    assert cases[0]['hedge'] is True
    assert cases[0]['reason'] == 'PRE_ADVANCE_ADVERSE_CONFIRMED'
    assert cases[2]['hedge'] is False
    assert cases[2]['reason'] == 'ADVANCE_REACHED_FIRST'

def test_s5_d4_d7_cost_sensitivity_includes_positive_and_negative_net_pnl(evidence):
    cases = evidence['d4_d7_option_pnl_cost_sensitivity']
    assert len(cases) == 108
    assert any(float(c['net_pnl_krw']) > 0 for c in cases)
    assert any(float(c['net_pnl_krw']) < 0 for c in cases)
    zero_edge = [c for c in cases if c['exit_premium_points']=='10.0']
    assert all(float(c['net_pnl_krw']) <= 0 for c in zero_edge)

def test_s5_d5_d8_idempotency_and_restart_are_fail_closed(evidence):
    events = evidence['d5_whipsaw_idempotency']
    assert events[0]['unique_count'] == events[1]['unique_count'] == 1
    assert events[2]['new_entry_allowed'] is False
    assert evidence['d8_restart_reconciliation']['remaining_close_quantity'] == 2
    assert evidence['d8_restart_reconciliation']['restart_allows_blind_retry'] is False
    assert evidence['d8_restart_reconciliation']['restart_allows_new_entry_before_reconciliation'] is False

def test_s5_assumptions_do_not_enable_production_entry_or_ordering(evidence):
    assert evidence['assumptions_status'] == 'USER_APPROVED_SYNTHETIC_VALIDATION_ONLY'
    assert evidence['production_s5_entry_policy_approved'] is False
    assert evidence['runtime_eligible'] is False
    assert evidence['kis_api_calls'] == 0
    assert evidence['real_vts_enabled'] is False
    assert evidence['live_enabled'] is False
    assert evidence['order_submission_enabled'] is False
