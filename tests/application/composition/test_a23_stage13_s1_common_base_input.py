from datetime import datetime
from decimal import Decimal
from pathlib import Path
import shutil

from application.strategy_hub.hub import StrategyHub
from environments.virtual.market.reference_vms_market.canonical import ReferenceCanonicalMarketTick
from core.domain.market_models import MarketState
from core.strategy.contracts import StrategyContext, StrategyInput
from core.strategy.registry import StrategyRegistry
from core.strategy.track1_tail_defense import Track1TailDefense
from environments.high_speed.a23_stage13_s1_common_base_input import build_stage13_s1_common_base_input
from environments.high_speed.validation_only_track1_input import S1ValidationOnlyRuntimeInputAdapter

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026'
TEMPLATE_DIR = ROOT / 'config/validation_only/q25_a5_s15a_s1_runtime_input'
STRATEGY_ID = 'TRACK1_TAIL_DEFENSE'


def test_stage13_s1_common_base_sidecar_emits_capped_signal_only_events(tmp_path):
    for name in ('manifest.json', 'risk_profile.json'):
        target = tmp_path / 'config/validation_only/q25_a5_s15a_s1_runtime_input' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(TEMPLATE_DIR / name, target)

    evidence = build_stage13_s1_common_base_input(repo_root=tmp_path, base_root=BASE)
    adapter = S1ValidationOnlyRuntimeInputAdapter(
        manifest_path=tmp_path / 'config/validation_only/a23_stage13_s1_common_base_runtime_input/manifest.json',
        root=tmp_path,
    )

    assert evidence['event_count'] == 5193
    assert evidence['expected_signal_count_under_approved_cap'] == 10
    assert adapter.manifest['execution_enabled'] is False
    assert adapter.manifest['production_runtime_eligible'] is False
    assert max(row['pending_short_quantity'] for row in adapter.events.values()) <= 10

    registry = StrategyRegistry()
    strategy = Track1TailDefense()
    registry.register(strategy)
    adapter.apply_to_strategy(strategy)
    hub = StrategyHub(registry, ((STRATEGY_ID, '1.2.0'),))
    signals = []
    for row in sorted(adapter.events.values(), key=lambda item: item['event_index']):
        observed = datetime.fromisoformat(row['timestamp'])
        tick = ReferenceCanonicalMarketTick(
            timestamp=observed.isoformat(),
            underlying_price=float(row['underlying_price']),
            seq_id=int(row['event_index']),
            symbol='KOSPI200',
        )
        built = adapter.build(tick=tick, as_of=observed)
        assert built.payload is not None
        context = StrategyContext(
            market_state=MarketState(as_of=observed, ticks={'KOSPI200': tick}, quality={}),
            strategy_id=STRATEGY_ID,
            input=StrategyInput(payload=built.payload),
        )
        result = hub.run({STRATEGY_ID: context})
        assert not result.failures
        signals.extend(result.signals)

    assert len(signals) == 10
    assert all(signal.execution_proposal.side == 'SELL' for signal in signals)
