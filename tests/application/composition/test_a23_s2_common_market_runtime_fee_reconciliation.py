from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import pytest

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import attach_standard_automated_loop
from environments.high_speed.synthetic_portfolio_timeline import SyntheticPortfolioReplaySource, SyntheticPortfolioReplayTimeline
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources, build_synthetic_option_master
from environments.high_speed.validation_only_s2_common_market_adapter import Track2CommonMarketValidationAdapter

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"
SIDE = ROOT / "data/derived_scenario/a23_s2_common_market_3m_trend_up_seed20261026_v3"
PROFILE = ROOT / "config/validation_only/track2/synthetic_scenario_profile.v1.json"
STRATEGY = "track2_asymmetric_trap"
INITIAL_CAPITAL = Decimal("100000000")


def test_s2_common_market_standard_runtime_fee_and_flatness_reconciliation():
    if not BASE.is_dir() or not (SIDE / "manifest.json").is_file():
        pytest.skip("requires locally generated A23 common-market base and S2 sidecar datasets")
    base_adapter = SyntheticReplayAdapter(BASE)
    side_manifest = SIDE / "manifest.json"
    side_adapter = SyntheticReplayAdapter(SIDE)
    master = build_synthetic_option_master(BASE, validation_only_adapter=base_adapter)
    adapter = Track2CommonMarketValidationAdapter(
        base_dataset=BASE, sidecar_manifest_path=side_manifest, profile_path=PROFILE,
    )
    registered = adapter.register_quote_scenario_contracts(master)
    sources = SyntheticRuntimeSources(
        source_manifest_sha256=sha256(side_manifest.read_bytes()).hexdigest(),
        scenario_id=side_adapter.manifest["scenario_id"], calendar=adapter.calendar,
    )
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=master, initial_capital=float(INITIAL_CAPITAL), risk_guard_status_source=sources,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)
    run_id = "A23-S2-COMMON-MARKET-FEE-E2E-20261229"
    adapter.bind_run_id(run_id)
    loop = attach_standard_automated_loop(
        bootstrap, strategy_keys=((STRATEGY, "1.0"),), run_id=run_id,
        synthetic_runtime_sources=sources, track4_greeks_provider=sources,
        risk_guard_status_source=sources, validation_only_track2_runtime_adapter=adapter,
    )
    original_arbitrate = loop.strategy_to_decision.arbitrate
    signal_counts = Counter()
    decision_count = 0

    def capture_arbitration(*args, **kwargs):
        nonlocal decision_count
        result = original_arbitrate(*args, **kwargs)
        decision_count += len(result.multi_leg_decisions)
        for signal in result.canonical_signals:
            signal_counts[signal.track_id] += 1
        return result

    loop.strategy_to_decision.arbitrate = capture_arbitration
    timeline = SyntheticPortfolioReplayTimeline((
        SyntheticPortfolioReplaySource("a23_portfolio_common_market", BASE, base_adapter),
        SyntheticPortfolioReplaySource(STRATEGY, SIDE, side_adapter),
    ))
    batches = events = terminal_quotes_primed = 0
    terminal_closes = []
    expired_residuals = []
    last_timestamp = None
    bridge = loop.multi_leg_bridge

    for batch in timeline.batches():
        batches += 1
        events += len(batch.option_ticks)
        last_timestamp = batch.timestamp.isoformat()
        timeline.publish_batch(batch, market=bootstrap.bundle.market, runtime_sources=sources)
        terminal_meta = adapter.terminal_quote_snapshots.get(last_timestamp)
        if terminal_meta is None:
            continue
        expiry_scope = terminal_meta.get("expiry_scope")
        primed = adapter.prime_terminal_quotes(
            market=bootstrap.bundle.market, runtime_sources=sources,
            timestamp=last_timestamp, expiry_scope=expiry_scope,
        )
        terminal_quotes_primed += primed
        open_lots = [
            lot for lot in bridge.position_lot_store.open_lots()
            if lot.run_id == run_id and lot.strategy_id == STRATEGY and lot.remaining_quantity > 0
        ]
        if expiry_scope is not None:
            eligible = [lot for lot in open_lots if getattr(lot.instrument_identity, "expiry", None) == expiry_scope]
            expired_residuals.extend(
                {"timestamp": last_timestamp, "instrument_id": lot.instrument_id,
                 "expiry": getattr(lot.instrument_identity, "expiry", None),
                 "reason": "OPEN_POSITION_EXPIRY_SCOPE_MISMATCH"}
                for lot in open_lots if lot not in eligible
            )
            expiry_values = [expiry_scope] if eligible else []
        else:
            horizon_day = last_timestamp[:10].replace("-", "")
            eligible = [
                lot for lot in open_lots
                if str(getattr(lot.instrument_identity, "expiry", "")) >= horizon_day
            ]
            expired_residuals.extend(
                {"timestamp": last_timestamp, "instrument_id": lot.instrument_id,
                 "expiry": getattr(lot.instrument_identity, "expiry", None),
                 "reason": "EXPIRED_BEFORE_HORIZON_TERMINAL_QUOTE"}
                for lot in open_lots if lot not in eligible
            )
            expiry_values = sorted({str(lot.instrument_identity.expiry) for lot in eligible})
        for expiry_value in expiry_values:
            close_plan = bridge.build_close_plan_from_open_lots(
                strategy_id=STRATEGY, purpose="TRAP_CLOSE", asset_type="OPTION",
                expiry=expiry_value, leg_id_prefix="close",
            )
            close_result = loop.multi_leg_executor(close_plan)
            loop.strategy_hub.on_execution_result(STRATEGY, close_plan.purpose, close_result)
            reports = tuple(getattr(close_result, "reports", ()) or ())
            terminal_closes.append({
                "timestamp": last_timestamp, "expiry": expiry_value, "group_id": close_plan.group_id,
                "leg_count": len(close_plan.legs),
                "filled_quantity": sum(int(getattr(item, "filled_quantity", 0) or 0) for item in reports),
            })

    account = bootstrap.bundle.account.snapshot()
    groups = bridge.position_groups.all()
    group_rows = []
    for group_id, group in groups.items():
        group_rows.append({
            "group_id": group_id, "complete": group.is_complete,
            "snapshot": bridge.position_groups.snapshot(group_id),
        })
    open_lots = [
        lot for lot in bridge.position_lot_store.open_lots()
        if lot.run_id == run_id and lot.strategy_id == STRATEGY
    ]
    pending = len([item for item in bridge.pending_legs.values() if item[0].strategy_id == STRATEGY])
    fee_records = bridge.fee_ledger.snapshot(run_id=run_id)
    fee_total = sum((Decimal(str(item.fee_amount)) for item in fee_records), Decimal("0"))
    group_fees = sum(
        (Decimal(str(item["snapshot"].fees)) for item in group_rows
         if item["snapshot"] is not None and item["snapshot"].fees is not None), Decimal("0"),
    )
    group_slippage = sum(
        (Decimal(str(item["snapshot"].slippage)) for item in group_rows
         if item["snapshot"] is not None and item["snapshot"].slippage is not None), Decimal("0"),
    )
    group_net_pnl = sum(
        (Decimal(str(item["snapshot"].net_pnl)) for item in group_rows
         if item["snapshot"] is not None and item["snapshot"].net_pnl is not None), Decimal("0"),
    )
    group_realized_pnl = sum(
        (Decimal(str(item["snapshot"].realized_pnl)) for item in group_rows
         if item["snapshot"] is not None), Decimal("0"),
    )
    account_realized = Decimal(str(account.balances["realized_pnl"]))
    cash_delta = Decimal(str(account.balances["cash"])) - INITIAL_CAPITAL
    account_net_after_fees = account_realized - fee_total
    result = {
        "batches": batches, "events": events, "registered_s2_contracts": registered,
        "signals": dict(signal_counts), "multi_leg_decisions": decision_count,
        "preflight_checked": adapter.preflight_checked, "preflight_passed": adapter.preflight_passed,
        "terminal_quotes_primed": terminal_quotes_primed, "terminal_closes": terminal_closes,
        "expired_residuals": expired_residuals,
        "groups": [{
            "group_id": item["group_id"], "complete": item["complete"],
            "realized_pnl": item["snapshot"].realized_pnl, "fees": item["snapshot"].fees,
            "slippage": item["snapshot"].slippage, "net_pnl": item["snapshot"].net_pnl,
            "quote_freshness_verified": item["snapshot"].quote_freshness_verified,
        } for item in group_rows],
        "execution_projection_count": len(bridge.position_lot_store._executions),
        "fee_ledger_count": len(fee_records), "fee_ledger_total_krw": str(fee_total),
        "group_fee_total_krw": str(group_fees), "group_slippage_total_krw": str(group_slippage),
        "group_net_pnl_krw": str(group_net_pnl), "group_realized_pnl_krw": str(group_realized_pnl),
        "account_realized_pnl_krw": str(account_realized), "account_cash_delta_krw": str(cash_delta),
        "account_net_after_fees_krw": str(account_net_after_fees),
        "account_balances": {key: str(value) for key, value in account.balances.items()},
        "open_lots": len(open_lots), "pending_legs": pending,
        "full_flatness_pass": not open_lots and pending == 0,
        "execution_enabled": False, "order_submission_enabled": False, "live_api_enabled": False,
    }
    assert batches == 5193
    assert events == 95094
    assert registered == 848
    assert signal_counts[STRATEGY] == 3
    assert decision_count == 3
    assert adapter.preflight_checked == 2 and adapter.preflight_passed == 2
    assert len(groups) == 2 and all(item["complete"] for item in group_rows)
    assert all(item["snapshot"] is not None for item in group_rows)
    assert all(item["snapshot"].quote_freshness_verified is True for item in group_rows)
    assert len(bridge.position_lot_store._executions) == 16
    assert len(fee_records) == 16 and fee_total == Decimal("16000")
    assert group_fees == fee_total
    assert group_slippage == Decimal("200000")
    assert abs(group_realized_pnl - account_realized) <= Decimal("0.01")
    assert abs(group_net_pnl - (account_realized - fee_total - group_slippage)) <= Decimal("0.01")
    assert cash_delta == account_net_after_fees
    assert terminal_closes and sum(item["filled_quantity"] for item in terminal_closes) == 4
    assert not expired_residuals
    assert not open_lots and pending == 0
    assert account.balances["margin_used"] == Decimal("0")
    assert account.balances["unrealized_pnl"] == Decimal("0")
    assert not adapter.blocked_entries
    assert result["execution_enabled"] is False
    assert result["order_submission_enabled"] is False
    assert result["live_api_enabled"] is False