from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

import pytest

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from environments.high_speed.a23_s8_common_market_adapter import A23S8CommonMarketValidationAdapter
from environments.high_speed.a23_s8_common_market_evidence import build_a23_s8_common_market_evidence
from environments.high_speed.synthetic_portfolio_timeline import (
    SyntheticPortfolioReplaySource,
    SyntheticPortfolioReplayTimeline,
)
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import (
    SyntheticRuntimeSources,
    build_synthetic_option_master,
)

ROOT = Path(r"D:\A23\repo")
BASE = ROOT / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"
SIDE = ROOT / "data/derived_scenario/a23_s8_common_market_3m_trend_up_seed20261026_v3"
RISK_PROFILE_SOURCE = ROOT / "config/validation_only/q25_s8_v3/normal/risk_profile.json"
STRATEGY_ID = "track8_macro_regime_monthly_strangle"


def test_a23_s8_common_market_natural_signal_is_blocked_by_existing_premium_cap(monkeypatch):
    monkeypatch.chdir(ROOT)
    if not BASE.is_dir():
        pytest.skip("A23 shared common-market base has not been generated")
    if not SIDE.is_dir():
        build_a23_s8_common_market_evidence(
            base_dataset=BASE,
            output_dataset=SIDE,
            risk_profile_source=RISK_PROFILE_SOURCE,
            repo_root=ROOT,
        )

    run_id = "A23-S8-COMMON-MARKET-RISK-GATE-20261229"
    base_adapter = SyntheticReplayAdapter(BASE)
    option_master = build_synthetic_option_master(
        BASE, validation_only_adapter=base_adapter
    )
    adapter = A23S8CommonMarketValidationAdapter(
        base_dataset=BASE,
        dataset=SIDE,
        manifest_path=SIDE / "manifest.json",
        risk_profile_path=SIDE / "risk_profile.json",
    )
    adapter.bind_run_id(run_id)
    base_manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))
    sources = SyntheticRuntimeSources(
        calendar=adapter.retry_calendar,
        source_manifest_sha256=adapter.base_manifest_sha256,
        scenario_id=str(base_manifest["scenario_id"]),
    )
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=250_000_000,
        risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=((STRATEGY_ID, "2.0"),),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
        validation_only_s8_runtime_adapter=adapter,
    )

    original_arbitrate = loop.strategy_to_decision.arbitrate
    signals = Counter()
    decision_count = 0

    def capture_arbitration(*args, **kwargs):
        nonlocal decision_count
        result = original_arbitrate(*args, **kwargs)
        decision_count += len(result.multi_leg_decisions)
        for signal in result.canonical_signals:
            signals[signal.track_id] += 1
        return result

    loop.strategy_to_decision.arbitrate = capture_arbitration
    timeline = SyntheticPortfolioReplayTimeline((
        SyntheticPortfolioReplaySource("a23-common-base", BASE, base_adapter),
    ))

    batches = 0
    first_audit_timestamp = None
    for batch in timeline.batches():
        batches += 1
        timeline.publish_batch(
            batch,
            market=bootstrap.bundle.market,
            runtime_sources=sources,
        )
        if adapter.risk_audit_records:
            first_audit_timestamp = batch.timestamp.isoformat()
            break

    assert batches == 80
    assert first_audit_timestamp == "2026-10-12T08:45:00+09:00"
    assert signals[STRATEGY_ID] == 1
    assert decision_count == 1
    assert len(adapter.risk_audit_records) == 1
    audit = adapter.risk_audit_records[0]
    assert audit["status"] == "BLOCKED_VALIDATION_PREMIUM_LIMIT"
    assert audit["computed_gross_premium_krw"] == "4225000.00"
    assert audit["validation_budget_overage_krw"] == "1925000.00"
    assert audit["scenario_id"] == "A23_S8_COMMON_MARKET_A23_PORTFOLIO_TREND_UP_SEED20261026"
    assert adapter._reserved == {}

    bridge = loop.multi_leg_bridge
    assert len(bridge.position_lot_store._executions) == 0
    assert not [
        lot for lot in bridge.position_lot_store.open_lots()
        if lot.run_id == run_id
        and lot.strategy_id == STRATEGY_ID
        and lot.remaining_quantity > 0
    ]
    assert not [
        key for key, value in bridge.pending_legs.items()
        if value[0].strategy_id == STRATEGY_ID
    ]
    assert not bridge.position_groups.all()
    assert not bridge.fee_ledger.snapshot(run_id=run_id)