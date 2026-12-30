import json
from pathlib import Path

from application.a23_stage13_portfolio_evidence_read_model import A23Stage13PortfolioEvidenceReadModel


def test_stage13_read_model_exposes_progress_strategy_and_terminal_checks(tmp_path):
    run_dir = tmp_path / 'reports/validation/A23_STAGE13_S1_S9_TEST'
    run_dir.mkdir(parents=True)
    (run_dir / 'progress.json').write_text(json.dumps({
        'status': 'REPLAY_RUNNING', 'run_id': 'S13-TEST', 'period_months': 3,
        'total_batches': 10, 'batches': 5, 'events': 100, 'published_ticks': 50,
        'decisions': 4, 'initial_capital_krw': '100', 'margin_cap': '0.50',
        'option_master_contracts': 100, 'peak_margin_krw': '40',
        'signals': {'TRACK1_TAIL_DEFENSE': 1, 'Strategy_3_StatArb': 1, 'track5_gap_divergence': 1},
    }), encoding='utf-8')
    (run_dir / 'result.json').write_text(json.dumps({
        'run_id': 'S13-TEST', 'open_lots': 0, 'pending_legs': 0,
        'cash_reconciliation_difference_krw': '0', 'peak_margin_krw': '40',
        'open_lots_before_terminal_liquidation': 3, 'terminal_liquidation_groups': [],
        'strategy_groups': {'Strategy_3_StatArb': {'groups': 1, 'net_pnl_krw': '25'}},
        'track5_daily_context_audit': [{'status': 'APPLIED'}],
    }), encoding='utf-8')

    model = A23Stage13PortfolioEvidenceReadModel(repo_root=tmp_path).build()

    assert model['status'] == 'COMPLETED'
    assert model['run_id'] == 'S13-TEST'
    assert model['progress']['percent'] == 50.0
    assert model['strategies'][0]['signal_count'] == 1
    assert model['strategies'][2]['signal_count'] == 1
    assert model['checks']['terminal_flat'] is True
    assert model['checks']['cash_reconciled_within_0_01_krw'] is True
    assert model['checks']['margin_within_cap'] is True
    assert model['checks']['s1_signal_seen'] is True
    assert model['checks']['s3_signal_seen'] is True
    assert model['checks']['s5_signal_seen'] is True


def test_stage13_read_model_reports_not_run_when_no_evidence_exists(tmp_path):
    model = A23Stage13PortfolioEvidenceReadModel(repo_root=tmp_path).build()
    assert model['status'] == 'NOT_RUN'
    assert model['run_id'] is None
    assert len(model['strategies']) == 9


def test_stage13_read_model_preserves_interrupted_status_with_error_artifact(tmp_path):
    run_dir = tmp_path / 'reports/validation/A23_STAGE13_S1_S9_INTERRUPTED'
    run_dir.mkdir(parents=True)
    (run_dir / 'progress.json').write_text(json.dumps({
        'status': 'INTERRUPTED_NO_FINAL_REPORT',
        'run_id': 'S13-INTERRUPTED',
        'total_batches': 5193,
        'batches': 3250,
        'signals': {'TRACK1_TAIL_DEFENSE': 10},
        'non_execution_signals': {'TRACK1_TAIL_DEFENSE': 10},
    }), encoding='utf-8')
    (run_dir / 'error.txt').write_text('process exited before result', encoding='utf-8')

    model = A23Stage13PortfolioEvidenceReadModel(repo_root=tmp_path).build()

    assert model['status'] == 'INTERRUPTED_NO_FINAL_REPORT'
    assert model['run_id'] == 'S13-INTERRUPTED'
    assert model['progress']['batches'] == 3250
    assert model['strategies'][0]['status'] == 'SIGNAL_ONLY'
    assert model['error'] == 'process exited before result'
