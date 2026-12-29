from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition import automated_virtual_runtime_factory as runtime_factory_module
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from core.strategy.track6_order_lifecycle import Track6LifecycleConfig
from environments.high_speed.a23_common_market_strategy_adapters import A23Track6CommonMarketExecutionGate
from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioReplaySource, SyntheticPortfolioReplayTimeline
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources, build_synthetic_option_master_from_sources
from environments.high_speed.track6_validation_outbox_store import Track6ValidationOutboxStore
from environments.high_speed.track6_validation_state_store import Track6ValidationStateStore
from environments.high_speed.validation_only_trading_calendar import load_validation_only_trading_calendar

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"
SIDE = ROOT / "data/derived_scenario/a23_s6_common_market_weekly_sidecar_3m_trend_up_seed20261026"
MANIFEST = ROOT / "config/validation_only/a23_portfolio_common_market/s6_sidecar_manifest.json"
PROFILE = ROOT / "config/validation_only/a23_portfolio_common_market/s6_common_market_risk_profile.json"
STRATEGY = "track6_daily_tail_insurance"


def test_s6_common_market_standard_runtime_natural_lifecycle_fee_and_flatness(monkeypatch, tmp_path):
    base_adapter = SyntheticReplayAdapter(BASE)
    side_adapter = SyntheticReplayAdapter(SIDE, manifest_path=MANIFEST)
    master = build_synthetic_option_master_from_sources(((BASE, base_adapter), (SIDE, side_adapter)))
    calendar = load_validation_only_trading_calendar(MANIFEST, SIDE)
    sources = SyntheticRuntimeSources(
        source_manifest_sha256=sha256(MANIFEST.read_bytes()).hexdigest(),
        scenario_id=side_adapter.manifest["scenario_id"],
        calendar=calendar,
    )
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=master,
        initial_capital=250_000_000.0,
        risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)

    monkeypatch.setattr(
        runtime_factory_module,
        "Track6ValidationOutboxStore",
        lambda root, run_id: Track6ValidationOutboxStore(tmp_path / "outbox", run_id=run_id),
    )
    monkeypatch.setattr(
        runtime_factory_module,
        "Track6ValidationStateStore",
        lambda root, run_id: Track6ValidationStateStore(tmp_path / "state", run_id=run_id),
    )

    run_id = "A23-S6-COMMON-MARKET-FEE-E2E"
    gate = A23Track6CommonMarketExecutionGate(
        base_dataset=BASE,
        sidecar_dataset=SIDE,
        manifest_path=MANIFEST,
        risk_profile_path=PROFILE,
    )
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=((STRATEGY, "1.0"),),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
        validation_only_track6_execution_gate=gate,
        validation_only_track6_lifecycle_config=Track6LifecycleConfig(first_rank=5, timeout_split="per_order"),
    )
    timeline = SyntheticPortfolioReplayTimeline((
        SyntheticPortfolioReplaySource("a23_portfolio_common_market", BASE, base_adapter),
        SyntheticPortfolioReplaySource(STRATEGY, SIDE, side_adapter),
    ))

    batches = events = 0
    for batch in timeline.batches():
        batches += 1
        events += len(batch.option_ticks)
        timeline.publish_batch(batch, market=bootstrap.bundle.market, runtime_sources=sources)

    bridge = loop.multi_leg_bridge
    fees = bridge.fee_ledger.snapshot(run_id=run_id)
    fee_sum = sum((row.fee_amount or Decimal("0") for row in fees), Decimal("0"))
    account = bootstrap.bundle.account.snapshot()
    groups = bridge.position_groups.all()
    fee_rows_by_group = Counter(row.group_id for row in fees)
    partial_fee_groups = {key: count for key, count in fee_rows_by_group.items() if count != 4}
    blocked_budget_audits = [
        row
        for row in gate.risk_audit_records
        if Decimal(row.get("validation_budget_overage_krw", "0")) > 0
        or Decimal(row.get("validation_max_loss_overage_krw", "0")) > 0
    ]
    blocked_budget_group_ids = sorted({row["group_id"] for row in blocked_budget_audits})
    cash_delta = account.balances["cash"] - Decimal("250000000")
    fee_inclusive_net_pnl = account.balances["realized_pnl"] - fee_sum
    result = {
        "batches": batches,
        "events": events,
        "fill_rows": len(fees),
        "position_groups": len(groups),
        "fee_rows_per_group_counts": dict(Counter(fee_rows_by_group.values())),
        "partial_fee_groups": partial_fee_groups,
        "blocked_budget_audit_count": len(blocked_budget_audits),
        "blocked_budget_group_ids": blocked_budget_group_ids,
        "risk_audits": len(gate.risk_audit_records),
        "risk_budget_breach_days": list(gate.common_market_evidence.risk_budget_breach_days),
        "open_lots": len(bridge.position_lot_store.open_lots()),
        "pending_legs": len(bridge.pending_legs),
        "realized_pnl": str(account.balances["realized_pnl"]),
        "fee_amount_sum": str(fee_sum),
        "fee_inclusive_net_pnl": str(fee_inclusive_net_pnl),
        "account_cash_delta": str(cash_delta),
        "account_balances": {key: str(value) for key, value in account.balances.items()},
    }
    print("S6_COMMON_MARKET_FEE_RESULT=" + json.dumps(result, ensure_ascii=False, default=str), flush=True)

    assert batches == 5193
    assert events == 53550 + side_adapter.manifest["rows"]
    assert len(gate.common_market_evidence.risk_budget_breach_days) == 1
    assert len(gate.risk_audit_records) > 0
    assert len(groups) == 62
    assert Counter(fee_rows_by_group.values()) == Counter({4: 61, 2: 1})
    assert len(partial_fee_groups) == 1
    assert len(blocked_budget_group_ids) == 1
    assert blocked_budget_group_ids[0].endswith("20261228")
    assert len(fees) > 0
    assert fee_sum > 0
    assert all(row.fee_amount > 0 for row in fees)
    assert abs(cash_delta - fee_inclusive_net_pnl) < Decimal("0.01")
    assert account.balances["margin_used"] == Decimal("0")
    assert account.balances["unrealized_pnl"] == Decimal("0")
    assert len(bridge.position_lot_store.open_lots()) == 0
    assert len(bridge.pending_legs) == 0


