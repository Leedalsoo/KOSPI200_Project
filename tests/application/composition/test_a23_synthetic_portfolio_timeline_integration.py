from __future__ import annotations

from collections import Counter
from decimal import Decimal
from pathlib import Path

from application.composition.track7_option_contract_source import Track7OptionContractSource
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_portfolio_timeline import (
    SyntheticPortfolioReplaySource,
    SyntheticPortfolioReplayTimeline,
)
from environments.high_speed.synthetic_runtime_sources import build_synthetic_option_master_from_sources

ROOT = Path(__file__).resolve().parents[3]
DATASETS = {
    "track7_volatility_skew_weekly_insurance": ROOT / "data/derived_scenario/q25_s05_3_s7_concurrent",
    "track8_macro_regime_monthly_strangle": ROOT / "data/derived_scenario/q25_s8_v3/strategy8_monthly/normal",
    "track9_event_overnight_insurance": ROOT / "data/derived_scenario/q25_s9_independent_overnight_20261108",
}


def _sources():
    return tuple(
        SyntheticPortfolioReplaySource(
            strategy_id,
            dataset,
            SyntheticReplayAdapter(dataset, manifest_path=dataset / "manifest.json"),
        )
        for strategy_id, dataset in DATASETS.items()
    )


def test_s7_s8_s9_existing_fixtures_merge_to_one_greeks_rebased_timeline():
    sources = _sources()
    timeline = SyntheticPortfolioReplayTimeline(
        sources,
        anchor_strategy_id="track7_volatility_skew_weekly_insurance",
        rebase_to_anchor=True,
    )

    batches = tuple(timeline.batches())
    source_counts = Counter(strategy_id for batch in batches for strategy_id in batch.source_strategy_ids)
    assert len(batches) == 55
    assert sum(len(batch.option_ticks) for batch in batches) == 436
    assert source_counts == Counter({
        "track7_volatility_skew_weekly_insurance": 54,
        "track8_macro_regime_monthly_strangle": 54,
        "track9_event_overnight_insurance": 2,
    })
    assert all(len({tick.underlying_price for tick in batch.option_ticks}) == 1 for batch in batches)
    rebased = [batch for batch in batches if batch.rebase_audit]
    assert [(batch.timestamp.isoformat(), batch.rebase_audit) for batch in rebased] == [
        ("2026-11-09T09:00:00+09:00", (("track9_event_overnight_insurance", "-6.0"),)),
    ]
    fallback_batch = next(batch for batch in batches if batch.timestamp.isoformat() == "2026-11-06T15:00:00+09:00")
    assert fallback_batch.anchor_strategy_id == "track9_event_overnight_insurance"


def test_s7_s8_s9_existing_fixtures_merge_to_one_synthetic_option_master():
    sources = _sources()
    master = build_synthetic_option_master_from_sources(
        tuple((source.dataset, source.adapter) for source in sources)
    )
    identities = master.list_contract_identities()
    assert len(identities) == 10
    assert all(identity.stnd_iscd is None for identity in identities)
    assert {str(identity.contract_multiplier) for identity in identities} == {"100000.0", "250000.0"}
    weekly_pair = Track7OptionContractSource(master).select(
        expiry="20261109", reference_price=Decimal("500.0"),
    )
    assert weekly_pair.put.product_series == "MONDAY_WEEKLY"
    assert weekly_pair.call.product_series == "MONDAY_WEEKLY"
    assert weekly_pair.put.shrn_iscd.endswith("PUT:487.5")
    assert weekly_pair.call.shrn_iscd.endswith("CALL:512.5")
