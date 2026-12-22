from __future__ import annotations
import hashlib, json
from pathlib import Path
from types import SimpleNamespace

from core.strategy.track4_gamma_scalping import Track4GammaScalping
from core.strategy.track5_gap_divergence import Track5GapDivergence

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'config/synthetic/a23_stage5_scope_seed_20261222.json'
MANIFEST = ROOT / 'config/synthetic/a23_stage5_scope_seed_20261222.manifest.json'

def _load():
    raw = DATA.read_bytes()
    payload = json.loads(raw)
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    assert hashlib.sha256(raw).hexdigest() == manifest['dataset_sha256']
    assert manifest['row_count'] == len(payload['rows'])
    for row in payload['rows']:
        digest = row.pop('sha256')
        canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
        row['sha256'] = digest
        assert hashlib.sha256(canonical).hexdigest() == digest
    return payload

def test_stage5_dataset_provenance_and_hashes_are_complete():
    payload = _load()
    assert payload['provenance'] == 'ASSUMED_SYNTHETIC'
    assert payload['seed'] == 20261222
    assert payload['generator_version'] == 'A23_SYNTHETIC_GENERATOR_V1'
    assert len(payload['rows']) == 7
    assert all(r['provenance'] == 'ASSUMED_SYNTHETIC' and r['seed'] == 20261222 and r['generator_version'] == payload['generator_version'] for r in payload['rows'])
    assert payload['runtime_eligible'] is False
    assert payload['orders_allowed'] is False
    assert payload['real_data_evidence'] is False
    assert payload['synthetic_pnl_performance_evidence'] is False

def test_stage5_m07_gap_loss_is_not_misrepresented_as_hard_stop_cap():
    row = next(r for r in _load()['rows'] if r['case_id'] == 'M07_DISCRETE_GAP_OVERSHOOT')
    assert row['input']['prior_recorded_synthetic_close_loss_krw'] == '-3575000'
    assert row['expected']['loss_can_exceed_trigger'] if 'loss_can_exceed_trigger' in row['expected'] else row['expected']['decision'] == 'LOSS_CAN_EXCEED_TRIGGER'
    assert row['expected']['stop_is_hard_loss_cap'] is False
    assert row['expected']['classification'] == 'SYNTHETIC_OBSERVATION_NOT_PRODUCTION_DEFECT'

def test_stage5_s3_time_models_remain_separate():
    rows = _load()['rows']
    runtime = next(r for r in rows if r['case_id'] == 'S3_RUNTIME_TICK_MODEL')
    validation = next(r for r in rows if r['case_id'] == 'S3_VALIDATION_MINUTE_MODEL')
    assert runtime['input'] == {'z_exit_threshold': '0.2', 'max_holding_ticks': 300, 'time_basis': 'TICKS'}
    assert validation['input'] == {'convergence_exit_abs_z': '0.5', 'max_hold_minutes': 60, 'time_basis': 'ELAPSED_MINUTES'}
    assert runtime['expected']['merge_with_validation_model'] is False
    assert validation['expected']['merge_with_runtime_model'] is False

def test_stage5_s4_default_strategy_stays_disabled_and_risk_closed():
    strategy = Track4GammaScalping()
    row = next(r for r in _load()['rows'] if r['case_id'] == 'S4_ISOLATED_MULTIPLIER_GREEKS_HEDGE')
    assert strategy.enabled is False
    assert strategy.capital_gate_min is None
    assert strategy.risk_limits_available is False
    assert row['input']['standard_multiplier_krw'] == 250000
    assert row['input']['mini_multiplier_krw'] == 50000
    assert row['input']['s9_fixture_multiplier_krw'] == 100000
    assert row['expected']['orders_enabled'] is False
    assert row['expected']['shared_runtime_enabled'] is False
    assert row['input']['hedge_validation_steps'] == [2, 4]

def test_stage5_s5_natural_entry_remains_blocked_without_policy_promotion():
    strategy = Track5GapDivergence(runtime_config_verified=True, risk_limits_available=True)
    row = next(r for r in _load()['rows'] if r['case_id'] == 'S5_NATURAL_SIGNAL_GATE_REPLAY')
    assert strategy.CURRENT_EXECUTION_POLICY_APPROVED is False
    assert strategy.evaluate_gap(SimpleNamespace(), None) == ()
    assert strategy.last_block_reason == 'TRACK5_CURRENT_EXECUTION_POLICY_UNAPPROVED'
    assert row['expected']['natural_entry_signals'] == 0
    assert row['expected']['entry_blocked'] is True
    assert row['expected']['orders_allowed'] is False
    assert row['expected']['D2_D8_promoted'] is False
