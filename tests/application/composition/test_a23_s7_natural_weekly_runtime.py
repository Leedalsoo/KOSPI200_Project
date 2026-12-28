from pathlib import Path
from hashlib import sha256
from decimal import Decimal

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from environments.high_speed.synthetic_portfolio_timeline import (
    SyntheticPortfolioReplaySource,
    SyntheticPortfolioReplayTimeline,
)
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import (
    SyntheticRuntimeSources,
    build_synthetic_option_master,
)
from environments.high_speed.validation_only_track7_execution import S7ValidationOnlyRuntimeAdapter

ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "data/derived_scenario/q25_s05_3_s7_concurrent"
MANIFEST = DATASET / "manifest.json"
RISK_PROFILE = ROOT / "config/validation_only/q25_s05_3_s7_concurrent/risk_profile.json"
STRATEGY_ID = "track7_volatility_skew_weekly_insurance"


def test_s7_natural_weekly_runtime_replays_two_expiries_and_closes_every_group():
    replay_adapter = SyntheticReplayAdapter(DATASET, manifest_path=MANIFEST)
    option_master = build_synthetic_option_master(DATASET, validation_only_adapter=replay_adapter)
    sources = SyntheticRuntimeSources(
        source_manifest_sha256=sha256(MANIFEST.read_bytes()).hexdigest(),
        scenario_id=replay_adapter.manifest["scenario_id"],
    )
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=250_000_000.0,
        risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)

    run_id = "A23-S7-NATURAL-WEEKLY-RUNTIME-E2E"
    adapter = S7ValidationOnlyRuntimeAdapter(
        dataset=DATASET, manifest_path=MANIFEST, risk_profile_path=RISK_PROFILE,
    )
    adapter.bind_run_id(run_id)
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=((STRATEGY_ID, "1.0"),),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
        validation_only_s7_runtime_adapter=adapter,
    )

    account_snapshots = []

    def capture_account_after_tick(_tick):
        account_snapshots.append(bootstrap.bundle.account.snapshot())

    bootstrap.bundle.market.subscribe(capture_account_after_tick)
    timeline = SyntheticPortfolioReplayTimeline((
        SyntheticPortfolioReplaySource(STRATEGY_ID, DATASET, replay_adapter),
    ))
    batches = tuple(timeline.batches())
    assert len(batches) == 54
    assert sum(len(batch.option_ticks) for batch in batches) == 216
    for batch in batches:
        timeline.publish_batch(
            batch, market=bootstrap.bundle.market, runtime_sources=sources,
        )

    bridge = loop.multi_leg_bridge
    fees = bridge.fee_ledger.snapshot(run_id=run_id)
    account = bootstrap.bundle.account.snapshot()
    assert len(account_snapshots) == 216
    peak_margin_used = max(row.balances["margin_used"] for row in account_snapshots)
    minimum_available_cash = min(row.balances["available_cash"] for row in account_snapshots)
    peak_capital_encumbered = Decimal("250000000") - minimum_available_cash
    assert peak_margin_used == Decimal("1210000.000")
    assert peak_capital_encumbered > Decimal("1540000")  # Non-zero execution fees debit available cash.
    assert len(fees) == 16
    assert len({row.group_id for row in fees}) == 4
    assert {row.executed_quantity for row in fees} == {1}
    assert len(bridge.position_lot_store.open_lots()) == 0
    assert len(bridge.pending_legs) == 0
    fee_total = sum((row.fee_amount for row in fees), Decimal("0"))
    assert fee_total > Decimal("0")
    assert all(row.fee_amount > Decimal("0") for row in fees)
    assert abs(account.balances["realized_pnl"] - Decimal("-872500")) < Decimal("0.01")
