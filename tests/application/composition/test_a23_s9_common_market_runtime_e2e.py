from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from application.composition.track9_validation_only_runtime_adapter import Track9ValidationOnlyRuntimeAdapter
from application.composition.virtual_multi_leg_execution import VirtualMultiLegExecutionBridge
from environments.high_speed.a23_s9_common_market_sidecar_generator import derive_s9_common_market_sidecar
from environments.high_speed.synthetic_portfolio_timeline import (
    SyntheticPortfolioReplaySource,
    SyntheticPortfolioReplayTimeline,
)
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import build_synthetic_option_master_from_sources
from environments.high_speed.virtual_runtime_replay import HighSpeedVirtualRuntimeReplayRunner

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"
CONTRACT = ROOT / "config/validation_only/track9_independent_synthetic_contract_profile.json"
RISK = ROOT / "config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json"
STRATEGY_ID = "track9_event_overnight_insurance"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def s9_common_dataset(tmp_path_factory):
    base_manifest = BASE / "manifest.json"
    base_hash = _sha256(base_manifest)
    output = tmp_path_factory.mktemp("a23_s9_common_market") / "dataset"
    summary = derive_s9_common_market_sidecar(
        source_root=BASE,
        output_root=output,
        repo_root=ROOT,
    )
    assert _sha256(base_manifest) == base_hash
    return output, summary


def test_s9_common_market_sidecar_is_derived_from_shared_spot_path(s9_common_dataset):
    dataset, summary = s9_common_dataset
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf-8"))
    base_manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))

    assert summary["market_days"] == 62
    assert summary["market_timestamps"] == 5193
    assert summary["expected_natural_entry_days"] == 60
    assert manifest["synthetic_opening_move_policy_outcome_counts"] == {
        "STOP_LOSS": 60, "CLOSE_INSURANCE": 0,
    }
    assert len(manifest["output_files"]) == 62
    assert manifest["dataset_rows"] == summary["rows"]
    assert manifest["source_manifest_sha256"] == _sha256(BASE / "manifest.json")
    assert manifest["source_market_scenario_id"] == base_manifest["scenario_id"]
    assert manifest["entry_disabled_dates"] == [manifest["date_start"], manifest["date_end"]]
    assert len(manifest["contract_universe_by_date"][manifest["date_end"]]) == 10
    assert manifest["official_data_status"]
    assert set(manifest["official_data_status"].values()) == {"MISSING"}
    assert manifest["production_runtime_eligible"] is False
    assert manifest["orders_allowed"] is False
    assert manifest["pricing_assumptions"]["implied_volatility"] == 0.07

    sample_day = manifest["output_files"][1]["path"][:8]
    sample_file = dataset / f"{sample_day}.jsonl"
    sample_rows = [json.loads(line) for line in sample_file.read_text(encoding="utf-8").splitlines()]
    assert sample_rows
    assert all(row["tick"]["quote_only"] is True for row in sample_rows)
    assert all(row["tick"]["volume"] == 1 for row in sample_rows)
    assert all(row["tick"]["instrument_id"].startswith("SYNTHETIC_CONTRACT:S9-") for row in sample_rows)

    base_rows_by_timestamp = {}
    base_file = BASE / f"{sample_day}.jsonl"
    for line in base_file.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        base_rows_by_timestamp.setdefault(row["tick"]["timestamp"], row["tick"]["underlying_price"])
    for row in sample_rows:
        tick = row["tick"]
        assert tick["underlying_price"] == base_rows_by_timestamp[tick["timestamp"]]

    first_lineage = manifest["session_open_close_lineage"][manifest["date_start"]]
    second_lineage = manifest["session_open_close_lineage"][sample_day]
    assert first_lineage["previous_official_close"] is None
    assert second_lineage["previous_official_close"]["provenance"].startswith("ASSUMED_SYNTHETIC_")
    assert second_lineage["next_session_official_open"]["timestamp"].endswith("08:45:00+09:00")


def test_s9_adapter_accepts_shared_market_ticks_filters_foreign_contracts_and_carries_open_quotes(s9_common_dataset, tmp_path):
    dataset, _ = s9_common_dataset
    manifest_path = dataset / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    replay_adapter = SyntheticReplayAdapter(dataset, manifest_path=manifest_path)
    s9_master = build_synthetic_option_master_from_sources(((dataset, replay_adapter),))
    foreign_identity = SimpleNamespace(shrn_iscd="SYNTHETIC_CONTRACT:BASE-250K-CALL")

    class SharedOptionMaster:
        def list_contract_identities(self):
            return (*s9_master.list_contract_identities(), foreign_identity)

    run_scoped_state_path = tmp_path / "run-scoped-s9-state.sqlite3"
    adapter = Track9ValidationOnlyRuntimeAdapter(
        dataset=dataset,
        manifest_path=manifest_path,
        contract_profile_path=CONTRACT,
        risk_profile_path=RISK,
        durable_state_store_path=run_scoped_state_path,
    )
    assert adapter.durable_state_store.path == run_scoped_state_path.resolve()
    adapter.bind_run_id("A23-S9-COMMON-MARKET-ADAPTER-TEST")
    market = SimpleNamespace(option_quotes_by_instrument_id={})
    base_scenario_id = manifest["source_market_scenario_id"]
    day = manifest["output_files"][-1]["path"][:8]
    entry_day = manifest["output_files"][-2]["path"][:8]
    entry_pair = manifest["entry_pair_by_date"][entry_day]
    assert entry_pair is not None

    # A shared base-market tick is accepted, while the runtime input remains S9-scoped.
    entry_tick = SimpleNamespace(
        validation_only=True,
        scenario_id=base_scenario_id,
        timestamp=f"{entry_day[:4]}-{entry_day[4:6]}-{entry_day[6:8]}T15:00:00+09:00",
        underlying_price=float(entry_pair["underlying_price"]),
    )
    entry_input = adapter.build_runtime_input(
        tick=entry_tick, data=None, market=market,
        option_master=SharedOptionMaster(), position_lot_store=None,
    )
    assert entry_input.scenario_id == manifest["scenario_id"]
    assert len(entry_input.contract_candidates) == 10
    assert all(item.symbol.startswith("SYNTHETIC_CONTRACT:S9-") for item in entry_input.contract_candidates)
    expected_lineage = manifest["session_open_close_lineage"][entry_day]
    assert entry_input.previous_official_close == Decimal(expected_lineage["previous_official_close"]["value"])
    assert entry_input.next_session_official_open == Decimal(expected_lineage["next_session_official_open"]["value"])

    # The final-session 08:45 event can close the prior pair; 15:00 re-entry is disabled.
    final_pair = entry_pair
    identities = {item.shrn_iscd: item for item in s9_master.list_contract_identities()}
    lots = []
    quote_map = {}
    final_file = dataset / f"{day}.jsonl"
    final_rows = [json.loads(line) for line in final_file.read_text(encoding="utf-8").splitlines()]
    for symbol, side in ((final_pair["put_symbol"], "PUT"), (final_pair["call_symbol"], "CALL")):
        identity = identities[symbol]
        lots.append(SimpleNamespace(
            run_id=adapter.run_id, strategy_id=STRATEGY_ID, side="BUY",
            remaining_quantity=1, instrument_id=symbol, instrument_identity=identity,
            contract_multiplier=Decimal("100000"),
            execution_timestamp=datetime.fromisoformat("2027-01-06T15:00:00+09:00"),
        ))
        quote_row = next(
            row for row in final_rows
            if row["tick"]["timestamp"].endswith("08:45:00+09:00")
            and row["tick"]["instrument_id"] == symbol
        )
        tick = quote_row["tick"]
        quote_map[symbol] = {
            "timestamp": tick["timestamp"], "instrument_id": symbol,
            "option_type": side, "strike": tick["strike_price"],
            "expiry": identity.expiry, "bid": tick["bid_price"],
            "ask": tick["ask_price"], "last": tick["last_price"],
            "source": "SYNTHETIC:DERIVED_SCENARIO", "contract_multiplier": 100000,
        }
    market.option_quotes_by_instrument_id = quote_map
    position_store = SimpleNamespace(open_lots=lambda: lots)
    open_tick = SimpleNamespace(
        validation_only=True, scenario_id=base_scenario_id,
        timestamp=f"{day[:4]}-{day[4:6]}-{day[6:8]}T08:45:00+09:00",
        underlying_price=float(manifest["session_open_close_lineage"][day]["next_session_official_open"]["value"]),
    )
    open_input = adapter.build_runtime_input(
        tick=open_tick, data=None, market=market,
        option_master=SharedOptionMaster(), position_lot_store=position_store,
    )
    assert len(open_input.open_lots) == 2
    assert {item.instrument_id for item in open_input.option_quotes} == {final_pair["put_symbol"], final_pair["call_symbol"]}
    assert len(open_input.contract_candidates) == 10

    final_entry_tick = SimpleNamespace(
        validation_only=True, scenario_id=base_scenario_id,
        timestamp=f"{day[:4]}-{day[4:6]}-{day[6:8]}T15:00:00+09:00",
        underlying_price=float(final_rows[-1]["tick"]["underlying_price"]),
    )
    final_entry_input = adapter.build_runtime_input(
        tick=final_entry_tick, data=None, market=market,
        option_master=SharedOptionMaster(), position_lot_store=None,
    )
    assert final_entry_input.contract_candidates == ()
    assert adapter.durable_state_store.active_reservations() == {}


def test_s9_sidecar_merges_with_common_market_as_quote_only_source(s9_common_dataset):
    dataset, summary = s9_common_dataset
    sources = (
        SyntheticPortfolioReplaySource(
            "common_market", BASE,
            SyntheticReplayAdapter(BASE, manifest_path=BASE / "manifest.json"),
        ),
        SyntheticPortfolioReplaySource(
            STRATEGY_ID, dataset,
            SyntheticReplayAdapter(dataset, manifest_path=dataset / "manifest.json"),
        ),
    )
    timeline = SyntheticPortfolioReplayTimeline(sources)
    batches = tuple(timeline.batches())
    assert len(batches) == summary["market_timestamps"]
    source_counts = Counter(strategy_id for batch in batches for strategy_id in batch.source_strategy_ids)
    assert source_counts == Counter({"common_market": len(batches), STRATEGY_ID: len(batches)})
    assert all(len({tick.underlying_price for tick in batch.option_ticks}) == 1 for batch in batches)

    class FakeMarket:
        def __init__(self):
            self.registered = []
            self.published = []

        def register_replay_option_quote(self, **kwargs):
            self.registered.append(kwargs)

        def publish_replay_tick(self, tick):
            self.published.append(tick)

    class FakeRuntimeSources:
        source_name = "SYNTHETIC:DERIVED_SCENARIO"

        def __init__(self):
            self.primed = []

        def prime_option_quote(self, tick):
            self.primed.append(tick)

        def set_tick(self, tick):
            return None

    market = FakeMarket()
    runtime_sources = FakeRuntimeSources()
    first = batches[0]
    timeline.publish_batch(first, market=market, runtime_sources=runtime_sources)
    assert len(runtime_sources.primed) == len(first.option_ticks)
    assert len(market.registered) == len(first.option_ticks)
    assert all(getattr(tick, "quote_only", False) is not True for tick in market.published)
    assert any(getattr(tick, "quote_only", False) is True for tick in first.option_ticks)


def test_s9_common_market_standard_runtime_repeats_daily_overnight_round_trips_and_finishes_flat(
    s9_common_dataset, monkeypatch,
):
    dataset, summary = s9_common_dataset
    original_bridge_init = VirtualMultiLegExecutionBridge.__init__
    bridges = []

    def capture_bridge(self, **kwargs):
        original_bridge_init(self, **kwargs)
        bridges.append(self)

    monkeypatch.setattr(VirtualMultiLegExecutionBridge, "__init__", capture_bridge)
    run_id = "A23-S9-COMMON-MARKET-STANDARD-RUNTIME-E2E"
    runner = HighSpeedVirtualRuntimeReplayRunner(
        dataset,
        run_id=run_id,
        strategy_keys=((STRATEGY_ID, "3.0"),),
        validation_only_synthetic=True,
        validation_only_synthetic_manifest=dataset / "manifest.json",
        validation_only_s9_contract_profile=CONTRACT,
        validation_only_s9_risk_profile=RISK,
    )
    report = runner.run()
    adapter = runner.s9_validation_runtime_adapter
    snapshot = runner.s9_runtime_snapshot
    bridge = next(item for item in reversed(bridges) if item.run_id == run_id)
    fee_rows = bridge.fee_ledger.snapshot(run_id=run_id)
    fee_total = sum((row.fee_amount for row in fee_rows), Decimal(0))
    gross_pnl = Decimal(str(report.realized_pnl)) + Decimal(str(report.unrealized_pnl))
    max_group_gross = max(
        (Decimal(str(row["gross_premium_krw"])) for row in adapter.risk_audit_records),
        default=Decimal(0),
    )
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf-8"))
    result_evidence = {
        "run_id": run_id,
        "manifest_sha256": adapter.evidence.manifest_sha256,
        "dataset_sha256": adapter.evidence.dataset_sha256,
        "source_manifest_sha256": manifest["source_manifest_sha256"],
        "events": report.events,
        "signals": report.signals,
        "approved": report.approved,
        "routed": report.routed,
        "filled": report.filled,
        "rejected": report.rejected,
        "multi_leg_decisions": report.multi_leg_decisions,
        "strategy_signal_counts": dict(report.strategy_signal_counts),
        "strategy_state": runner.s9_strategy.state.state,
        "strategy_exit_reason": snapshot["strategy_exit_reason"],
        "open_lots": len(snapshot["open_lots"]),
        "account_positions": snapshot["account_positions"],
        "risk_audit_records": len(adapter.risk_audit_records),
        "risk_audit_status_counts": dict(Counter(row.get("status", "UNKNOWN") for row in adapter.risk_audit_records)),
        "active_reservations": adapter.durable_state_store.active_reservations(),
        "pending_retries": adapter.durable_state_store.pending_retries(),
        "recovery_required": adapter.durable_state_store.recovery_required,
        "initial_capital_krw": runner.initial_capital,
        "account_balance_krw": snapshot["account_balance"],
        "realized_pnl_krw": report.realized_pnl,
        "unrealized_pnl_krw": report.unrealized_pnl,
        "net_pnl_krw": report.net_pnl,
        "fee_record_count": len(fee_rows),
        "fee_total_krw": str(fee_total),
        "max_group_gross_premium_krw": str(max_group_gross),
        "synthetic_opening_move_policy_outcome_counts": manifest["synthetic_opening_move_policy_outcome_counts"],
        "trace_status": report.trace_status,
        "validation_only": True,
        "real_account_orders_allowed": False,
    }
    (dataset / "runtime_result.json").write_text(
        json.dumps(result_evidence, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )

    expected_signals = summary["expected_natural_entry_days"] * 2
    assert report.events == summary["rows"]
    assert report.signals == expected_signals
    assert report.routed == expected_signals * 2
    assert report.filled == expected_signals * 2
    assert report.rejected == 0
    assert report.realized_pnl < 0
    assert runner.s9_strategy.state.state == "OVERNIGHT_INSURANCE_CLOSED"
    assert snapshot["strategy_exit_reason"] == "OPENING_MOVE_BELOW_1PCT_STOP_LOSS"
    assert snapshot["open_lots"] == ()
    assert snapshot["account_positions"] == {}
    assert adapter.durable_state_store.active_reservations() == {}
    assert adapter.durable_state_store.pending_retries() == {}
    assert adapter.durable_state_store.recovery_required is False
    assert fee_total == Decimal(0)
    assert max_group_gross <= Decimal(5_000_000)
    assert report.net_pnl == float(gross_pnl - fee_total)
    assert (Decimal(str(snapshot["account_balance"])) - Decimal(str(runner.initial_capital))) == -fee_total
    assert report.trace_status == "DISABLED_FAST_MODE"
    assert adapter.risk_audit_records
    assert all(row.get("status") == "ALLOW_VIRTUAL_ONLY" for row in adapter.risk_audit_records)

