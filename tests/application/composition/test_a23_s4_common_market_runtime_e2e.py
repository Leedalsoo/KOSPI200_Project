from pathlib import Path
import hashlib
import json

from environments.high_speed import virtual_runtime_replay
from environments.high_speed.virtual_runtime_replay import HighSpeedVirtualRuntimeReplayRunner
from environments.high_speed.a23_s4_terminal_quote_sidecar_generator import generate_s4_terminal_quote_sidecar


def test_s4_common_market_standard_runtime_entry_hedge_and_terminal_close(monkeypatch, tmp_path):
    dataset = (
        Path(__file__).resolve().parents[3]
        / "data"
        / "derived_scenario"
        / "a23_portfolio_common_market_3m_trend_up_seed20261026"
    )
    manifest = dataset / "manifest.json"
    assert dataset.is_dir()
    assert manifest.is_file()
    sidecar_manifest = generate_s4_terminal_quote_sidecar(dataset, tmp_path / "s4_terminal_quote_sidecar")

    captured = {}
    original_attach = virtual_runtime_replay.attach_standard_automated_loop

    def capture_loop(*args, **kwargs):
        loop = original_attach(*args, **kwargs)
        captured["loop"] = loop
        return loop

    monkeypatch.setattr(virtual_runtime_replay, "attach_standard_automated_loop", capture_loop)
    runner = HighSpeedVirtualRuntimeReplayRunner(
        dataset,
        run_id="A23-S4-COMMON-MARKET-STANDARD-RUNTIME-E2E",
        strategy_keys=(("track4_gamma_scalping", "1.0"),),
        initial_capital=1_000_000_000.0,
        validation_only_synthetic=True,
        validation_only_synthetic_manifest=manifest,
        validation_only_s4_quote_sidecar_manifest=sidecar_manifest,
    )
    report = runner.run()

    loop = captured["loop"]
    bridge = loop.multi_leg_bridge
    execution_reports = tuple(
        item for group_reports in bridge.groups.values() for item in group_reports
    )
    vssf_runtime = bridge.bundle.execution._authoritative_execute.__self__.vssf_runtime
    open_lots = tuple(bridge.position_lot_store.open_lots())

    assert report.exhausted is True
    assert report.events > 0
    assert report.signals > 0
    assert report.approved == report.signals
    assert report.rejected == 0
    assert report.routed == report.filled
    assert report.filled > 0
    assert execution_reports
    assert all(item.status == "FILLED" for item in execution_reports)
    assert bridge.pending_legs == {}
    assert open_lots == ()
    assert vssf_runtime.account.positions == {}

    status = next(item for item in report.strategy_status if item.strategy_id == "track4_gamma_scalping")
    assert status.runtime_failures == 0
    assert status.risk_rejected == 0

    sidecar_payload = json.loads(sidecar_manifest.read_text(encoding="utf-8"))
    sidecar_output = sidecar_manifest.parent / sidecar_payload["output_files"][0]["path"]
    result_evidence = {
        "run_id": report.run_id,
        "verdict": "S4_COMMON_MARKET_STANDARD_RUNTIME_E2E_PASS_SYNTHETIC_ONLY",
        "dataset": str(dataset),
        "source_manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "sidecar_manifest_sha256": hashlib.sha256(sidecar_manifest.read_bytes()).hexdigest(),
        "sidecar_dataset_sha256": hashlib.sha256(sidecar_output.read_bytes()).hexdigest(),
        "sidecar_rows": sidecar_payload["rows"],
        "selected_entry_pair_count": sidecar_payload["selected_entry_pair_count"],
        "terminal_pair_already_complete_count": sidecar_payload["terminal_pair_already_complete_count"],
        "terminal_pair_supplemented_count": sidecar_payload["terminal_pair_supplemented_count"],
        "events": report.events,
        "signals": report.signals,
        "approved": report.approved,
        "routed": report.routed,
        "filled": report.filled,
        "rejected": report.rejected,
        "multi_leg_decisions": report.multi_leg_decisions,
        "execution_group_count": len(bridge.groups),
        "execution_report_count": len(execution_reports),
        "execution_status_counts": {
            state: sum(item.status == state for item in execution_reports)
            for state in sorted({item.status for item in execution_reports})
        },
        "strategy_status": {
            "strategy_id": status.strategy_id,
            "runtime_failures": status.runtime_failures,
            "risk_rejected": status.risk_rejected,
            "reaction_signals": status.reaction_signals,
            "execution_signals": status.execution_signals,
            "non_execution_signals": status.non_execution_signals,
            "unavailable": status.unavailable,
            "decision_rejected": status.decision_rejected,
            "approved": status.approved,
            "routed": status.routed,
            "filled_quantity": status.filled_quantity,
        },
        "execution_leg_counts": {
            leg_id: sum(item.leg_id == leg_id for item in execution_reports)
            for leg_id in sorted({item.leg_id for item in execution_reports})
        },
        "realized_pnl_krw": report.realized_pnl,
        "unrealized_pnl_krw": report.unrealized_pnl,
        "net_pnl_krw": report.net_pnl,
        "initial_capital_krw": runner.initial_capital,
        "final_open_lots": len(open_lots),
        "final_account_positions": len(vssf_runtime.account.positions),
        "pending_legs": len(bridge.pending_legs),
        "validation_only": True,
        "real_account_orders_allowed": False,
    }
    result_path = tmp_path / "s4_runtime_result.json"
    result_path.write_text(json.dumps(result_evidence, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")

