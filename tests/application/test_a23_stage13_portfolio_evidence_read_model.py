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


def test_stage13_read_model_shows_interim_checkpoint_and_does_not_fail_terminal_checks(tmp_path):
    run_dir = tmp_path / 'reports/validation/A23_STAGE13_S1_S9_INTERIM'
    run_dir.mkdir(parents=True)
    (run_dir / 'progress.json').write_text(json.dumps({
        'status': 'REPLAY_PAUSED_AT_CHECKPOINT',
        'run_id': 'S13-INTERIM',
        'period_months': 3,
        'total_batches': 5193,
        'batches': 250,
        'next_batch_index': 251,
        'checkpoint_id': 'S13-INTERIM:B00000251:R0001',
        'checkpoint_sha256': 'a' * 64,
        'initial_capital_krw': '250000000',
        'margin_cap': '0.50',
        'option_master_contracts': 1984,
        's1_event_count': 5193,
        's1_dataset_sha256': 'b' * 64,
        's2_terminal_quote_rows': 100,
        's4_terminal_quote_rows': 344,
        'events': 12500,
        'published_ticks': 7500,
        'decisions': 2400,
        'peak_margin_krw': '1900000',
        'signals': {'track4_gamma_scalping': 200},
        'non_execution_signals': {},
        'source_batches': {'BASE': 250, 'S2': 250},
        'account_balances': {'cash': '249000000', 'realized_pnl': '-500000', 'unrealized_pnl': '-500000'},
        'account_cash_delta_krw': '-1000000',
        'account_realized_pnl_krw': '-500000',
        'account_unrealized_pnl_krw': '-500000',
        'account_net_pnl_krw': '-1000000',
        'elapsed_seconds': 84.0,
    }), encoding='utf-8')

    model = A23Stage13PortfolioEvidenceReadModel(repo_root=tmp_path).build()

    assert model['status'] == 'REPLAY_PAUSED_AT_CHECKPOINT'
    assert model['progress']['batches'] == 250
    assert model['progress']['total_batches'] == 5193
    assert model['progress']['percent'] > 4.8
    assert model['strategies'][3]['signal_count'] == 200
    assert model['strategies'][3]['order_legs'] is None
    assert model['strategies'][3]['filled_legs'] is None
    assert model['strategies'][3]['net_pnl_krw'] is None
    assert model['configuration']['initial_capital_krw'] == 250000000
    assert model['account']['snapshot_status'] == 'INTERIM_NOT_FINAL'
    assert model['account']['account_net_pnl_krw'] == -1000000
    assert model['terminal']['status'] == 'NOT_RUN_UNTIL_REPLAY_COMPLETES'
    assert model['checks']['terminal_flat'] is None
    assert model['checks']['cash_reconciled_within_0_01_krw'] is None
    assert model['evidence']['checkpoint_id'] == 'S13-INTERIM:B00000251:R0001'
    assert model['evidence']['s4_terminal_quote_rows'] == 344

def test_stage13_read_model_recovers_completed_evidence_from_result_when_progress_is_minimal(tmp_path):
    run_dir = tmp_path / 'reports/validation/A23_STAGE13_S1_S9_COMPLETED'
    run_dir.mkdir(parents=True)
    (run_dir / 'progress.json').write_text(json.dumps({
        'status': 'REPLAY_COMPLETED',
        'run_id': 'S13-COMPLETED',
        'total_batches': 5193,
        'batches': 5193,
        'events': 221842,
        'published_ticks': 126848,
        'signals': {},
        'non_execution_signals': {},
        'decisions': 2381,
        'open_lots': 0,
        'pending_legs': 0,
        'cash_reconciliation_difference_krw': '0',
    }), encoding='utf-8')
    (run_dir / 'result.json').write_text(json.dumps({
        'run_id': 'S13-COMPLETED',
        'verdict': 'STAGE13_3M_250M_RUNTIME_REPLAY_COMPLETED',
        'initial_capital_krw': '250000000',
        'margin_cap': '0.50',
        'option_master_contracts': 2284,
        's1_input_evidence': {
            'event_count': 5193,
            'dataset_sha256': 'c' * 64,
        },
        'last_checkpoint': {
            'checkpoint_id': 'S13-COMPLETED:B00005001:R0015',
            'batch_index': 5001,
            'payload_sha256': 'd' * 64,
        },
        's2_terminal_quote_rows': 848,
        's4_terminal_quote_rows': 344,
        'open_lots_before_terminal_liquidation': 2,
        'terminal_liquidation_groups': [
            {'strategy_id': 'track4_gamma_scalping', 'group_id': 'S4-GROUP', 'closed_quantity': 2},
        ],
        'open_lots': 0,
        'pending_legs': 0,
        'cash_reconciliation_difference_krw': '0',
        'account_balances': {'cash': '309856908', 'realized_pnl': '60027625', 'unrealized_pnl': '0'},
        'cash_delta_krw': '59856908',
        'realized_pnl_krw': '60027625',
        'unrealized_pnl_krw': '0',
        'account_net_pnl_krw': '59856908',
        'fee_total_krw': '170717',
        'fills_fee_rows': 422,
        'peak_margin_krw': '53687350',
        'min_cash_krw': '247677575',
        'max_drawdown_krw': '2322425',
        'margin_policy_id': 'A23_SYNTHETIC_PORTFOLIO_MARGIN_50_V1',
        'track5_daily_context_audit': [],
    }), encoding='utf-8')

    model = A23Stage13PortfolioEvidenceReadModel(repo_root=tmp_path).build()

    assert model['status'] == 'COMPLETED'
    assert model['evidence']['s1_event_count'] == 5193
    assert model['evidence']['s1_dataset_sha256'] == 'c' * 64
    assert model['evidence']['checkpoint_id'] == 'S13-COMPLETED:B00005001:R0015'
    assert model['evidence']['checkpoint_sha256'] == 'd' * 64
    assert model['evidence']['next_batch_index'] == 5001
    assert model['terminal']['status'] == 'FINAL'
    assert model['terminal']['open_lots_after_liquidation'] == 0
    assert model['terminal']['pending_legs'] == 0

