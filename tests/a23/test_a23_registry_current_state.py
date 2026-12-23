from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]


def test_registry_reflects_a23_decisions_and_exact_b81_membership() -> None:
    registry=json.loads((ROOT/'status/validation_registry.v1.json').read_text(encoding='utf-8'))
    facts=registry['global_facts']
    decisions=facts['a22_user_decision_application']
    assert decisions['total_cards']==25
    assert decisions['responded_cards']==24
    assert decisions['pending_cards']==0
    assert decisions['applied_decisions']==4
    assert decisions['blocked_decisions']==0
    assert decisions['unresolved_mismatches']==1
    assert registry['open_mismatches'][0]['id']=='OM-03'
    assert 'OM-04' in {item['id'] for item in registry['resolved_mismatches']}
    b81=facts['a23_b81']
    assert (b81['B_total'],b81['B_connected'],b81['B_file_only'])==(81,21,60)
    triage=facts['a23_file_only_triage']
    assert triage['total']==195
    assert triage['requires_new_user_input']==['S3.base_round_trip_cost','S6.margin_included']


def test_registry_reports_selected_runtime_limits_and_read_only_ui_evidence() -> None:
    registry=json.loads((ROOT/'status/validation_registry.v1.json').read_text(encoding='utf-8'))
    limits=registry['global_facts']['a23_runtime_limits']
    assert limits['status']=='APPLIED'
    assert limits['max_order_qty']==1
    assert limits['max_margin_utilization_ratio']==0.5
    assert limits['margin_aliases_match'] is True
    assert limits['s8_strategy_local_margin_threshold']==0.85
    assert limits['a17_documentation_only_margin_policy']==0.30
    assert limits['read_only_ui'] is True
    assert len(limits['ui_evidence'])==3


def test_registry_records_stage11_s4_synthetic_option_lifecycle_without_live_approval() -> None:
    registry=json.loads((ROOT/'status/validation_registry.v1.json').read_text(encoding='utf-8'))
    fact=registry['global_facts']['a23_stage11_s4_option_lifecycle']
    assert fact['verdict']=='SYNTHETIC_SHARED_RUNTIME_S4_OPTION_LIFECYCLE_PASS'
    assert fact['scope']=='SYNTHETIC_VALIDATION_ONLY'
    assert fact['option_structure']=='LONG_ATM_STRADDLE'
    assert fact['option_legs']=={'CALL':'BUY 1','PUT':'BUY 1'}
    assert fact['terminal_exit'].startswith('15:10:00')
    assert fact['partial_fill_policy'].startswith('NOT_APPROVED')
    assert fact['attempt_id_policy'].startswith('UNCHANGED')
    assert fact['production_runtime_eligible'] is False
    assert fact['real_vts_enabled'] is False
    assert fact['live_enabled'] is False
    assert fact['real_broker_order_submission_enabled'] is False
    assert registry['overall_verdict']=='NOT_READY_FOR_LIVE'
    assert registry['strategies']['S4']['synthetic_stage11']['production_ready'] is False
