from pathlib import Path

from environments.high_speed.validation_only_s2_common_market_adapter import Track2CommonMarketValidationAdapter

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026'
S2 = ROOT / 'data/derived_scenario/a23_s2_common_market_3m_trend_up_seed20261026_v3'
PROFILE = ROOT / 'config/validation_only/track2/synthetic_scenario_profile.v1.json'


class _Market:
    def __init__(self):
        self.rows = []

    def register_replay_option_quote(self, **kwargs):
        self.rows.append(kwargs)


class _RuntimeSources:
    def __init__(self):
        self.rows = []

    def prime_option_quote(self, tick):
        self.rows.append(tick)


def test_stage13_s2_terminal_quotes_prime_all_expiry_and_horizon_snapshots():
    adapter = Track2CommonMarketValidationAdapter(
        base_dataset=BASE,
        sidecar_manifest_path=S2 / 'manifest.json',
        profile_path=PROFILE,
    )
    market = _Market()
    runtime_sources = _RuntimeSources()
    rows = 0
    for snapshot in sorted(adapter.terminal_quote_snapshots.values(), key=lambda item: item['timestamp']):
        rows += adapter.prime_terminal_quotes(
            market=market,
            runtime_sources=runtime_sources,
            timestamp=snapshot['timestamp'],
            expiry_scope=snapshot.get('expiry_scope'),
        )

    assert len(adapter.terminal_quote_snapshots) == 4
    assert rows == 848
    assert len(market.rows) == 848
    assert len(runtime_sources.rows) == 848
