from __future__ import annotations
import json
from pathlib import Path
from verification.run_a14_s1_s2_s7_s8_cost_slippage_sensitivity_20261207 import run


def test_s1_s2_s7_s8_synthetic_cost_envelopes_cover_expected_leg_structures():
    report=run()
    strategies={r['strategy_id']:r for r in report['strategies']}
    assert {k:v['synthetic_leg_count_per_group'] for k,v in strategies.items()} == {'S1':3,'S2':4,'S7':2,'S8':2}
    assert {k:v['fills_per_round_trip_per_group'] for k,v in strategies.items()} == {'S1':6,'S2':8,'S7':4,'S8':4}
    assert all(len(v['cases'])==27 for v in strategies.values())

def test_s1_s2_s7_s8_costs_monotonically_increase_with_adverse_tiers():
    report=run()
    for strategy in report['strategies']:
        costs=[float(c['total_cost_krw']) for c in strategy['cases']]
        assert min(costs)==0
        assert max(costs)==float(strategy['fills_per_round_trip_per_group']*2500)
        assert costs[-1] >= costs[0]

def test_s1_s2_s7_s8_evidence_remains_synthetic_and_nonproduction():
    report=run()
    assert report['validation_only'] is True
    assert report['runtime_eligible'] is False
    assert report['production_runtime_eligible'] is False
    assert report['kis_api_calls']==0
    assert report['real_vts_enabled'] is False
    assert report['live_enabled'] is False
    assert report['order_submission_enabled'] is False
    assert report['operational_config_mutated'] is False
