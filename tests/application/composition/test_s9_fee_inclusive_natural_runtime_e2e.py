import hashlib
import json
from decimal import Decimal
from pathlib import Path

from application.composition.virtual_multi_leg_execution import (
    VirtualMultiLegExecutionBridge,
)
from environments.high_speed.replay_trace import ReplayLogMode
from environments.high_speed.virtual_runtime_replay import (
    HighSpeedVirtualRuntimeReplayRunner,
)
from environments.virtual.authoritative_vssf.execution_engine import ExecutionEngine

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108"
MANIFEST = DATA / "manifest.json"
CONTRACT = ROOT / "config/validation_only/track9_independent_synthetic_contract_profile.json"
RISK = ROOT / "config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json"
REPORT = ROOT / "reports/synth/A10_S9_STAGE2_2_FEE_RECONCILIATION_20261202.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_s9_natural_runtime_fee_ledger_and_report_net_pnl_match_in_fast_and_detailed(monkeypatch, tmp_path):
    original_engine_init = ExecutionEngine.__init__
    original_bridge_init = VirtualMultiLegExecutionBridge.__init__
    bridges = []

    def engine_init_with_synthetic_fee(self, *, fee_calculator=None):
        original_engine_init(
            self,
            fee_calculator=lambda command, price, quantity: Decimal(125),
        )

    def capture_bridge(self, **kwargs):
        original_bridge_init(self, **kwargs)
        bridges.append(self)

    monkeypatch.setattr(ExecutionEngine, "__init__", engine_init_with_synthetic_fee)
    monkeypatch.setattr(VirtualMultiLegExecutionBridge, "__init__", capture_bridge)

    outcomes = []
    for mode in (ReplayLogMode.FAST, ReplayLogMode.DETAILED):
        run_id = f"A10-S9-STAGE2-2-FEE-{mode.value}"
        trace_path = tmp_path / "s9_fee_detailed.jsonl"
        runner = HighSpeedVirtualRuntimeReplayRunner(
            DATA,
            run_id=run_id,
            strategy_keys=(("track9_event_overnight_insurance", "3.0"),),
            validation_only_synthetic=True,
            validation_only_synthetic_manifest=MANIFEST,
            validation_only_s9_contract_profile=CONTRACT,
            validation_only_s9_risk_profile=RISK,
            log_mode=mode,
            trace_output=trace_path if mode is ReplayLogMode.DETAILED else None,
        )
        report = runner.run()
        bridge = next(item for item in reversed(bridges) if item.run_id == run_id)
        fee_rows = bridge.fee_ledger.snapshot(run_id=run_id)
        fee_total = sum((row.fee_amount for row in fee_rows), Decimal(0))
        gross_pnl = Decimal(str(report.realized_pnl)) + Decimal(str(report.unrealized_pnl))
        expected_net_pnl = gross_pnl - fee_total

        assert report.signals == 2
        assert report.routed == 4
        assert report.filled == 4
        assert report.rejected == 0
        assert runner.s9_strategy.state.state == "OVERNIGHT_INSURANCE_CLOSED"
        assert runner.s9_runtime_snapshot["open_lots"] == ()
        assert runner.s9_runtime_snapshot["account_positions"] == {}
        assert len(fee_rows) == 4
        assert {row.fee_amount for row in fee_rows} == {Decimal("125.0")}
        assert fee_total == Decimal("500.0")
        assert (Decimal(str(runner.s9_runtime_snapshot['account_balance'])) - Decimal(str(runner.initial_capital))) == -fee_total
        assert len({row.execution_id for row in fee_rows}) == 4
        assert all(row.source == "VSSF:CanonicalExecutionReport.fee" for row in fee_rows)
        assert report.net_pnl == float(expected_net_pnl), (
            f"reported net_pnl={report.net_pnl} must include fee_total={fee_total}; "
            f"gross_pnl={gross_pnl}, expected_net_pnl={expected_net_pnl}"
        )
        trace_sha256 = None
        if mode is ReplayLogMode.DETAILED:
            trace_rows = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
            finished = next(row for row in trace_rows if row["event_type"] == "replay_finished")
            assert Decimal(str(finished["payload"]["net_pnl"])) == expected_net_pnl
            trace_sha256 = _sha256(trace_path)
            assert report.trace_status == "CONNECTED"
        else:
            assert report.trace_status == "DISABLED_FAST_MODE"

        outcomes.append({
            "log_mode": mode.value,
            "run_id": run_id,
            "events": report.events,
            "signals": report.signals,
            "routed": report.routed,
            "filled": report.filled,
            "rejected": report.rejected,
            "strategy_state": runner.s9_strategy.state.state,
            "open_lots": len(runner.s9_runtime_snapshot["open_lots"]),
            "account_positions": runner.s9_runtime_snapshot["account_positions"],
            "gross_pnl_krw": str(gross_pnl),
            "fee_record_count": len(fee_rows),
            "fee_per_fill_krw": "125.0",
            "fee_total_krw": str(fee_total),
            "net_pnl_krw": str(expected_net_pnl),
            "trace_status": report.trace_status,
            "trace_sha256": trace_sha256,
        })

    comparable = ("events", "signals", "routed", "filled", "rejected", "strategy_state",
                  "open_lots", "account_positions", "gross_pnl_krw", "fee_record_count",
                  "fee_total_krw", "net_pnl_krw")
    assert tuple(outcomes[0][key] for key in comparable) == tuple(outcomes[1][key] for key in comparable)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    evidence = {
        "schema_version": "a10-s9-stage2-2-fee-reconciliation-v1",
        "status": "PSB_PASS(validation-only)",
        "validation_only": True,
        "provenance": "DERIVED_SCENARIO + SYNTHETIC_FEE_ASSUMPTION",
        "strategy_id": "track9_event_overnight_insurance",
        "strategy_policy": "No.1661 independent ATM PUT+CALL BUY/BUY; next-session stop-loss scenario",
        "fee_assumption": {
            "type": "FIXED_SYNTHETIC_PER_EXECUTION_FILL",
            "amount_krw": "125",
            "note": "Plumbing-only fee injection; not KIS/broker fee schedule or operating value",
        },
        "inputs": {
            "dataset_sha256": _sha256(DATA / manifest["dataset_file"]),
            "manifest_sha256": _sha256(MANIFEST),
            "contract_profile_sha256": _sha256(CONTRACT),
            "risk_profile_sha256": _sha256(RISK),
        },
        "official_data_status": manifest["official_data_status"],
        "runs": outcomes,
        "acceptance": {
            "natural_signal": "PASS",
            "fee_ledger_execution_lineage": "PASS",
            "fee_inclusive_net_pnl": "PASS",
            "fast_detailed_semantic_parity": "PASS",
            "final_flat": "PASS",
            "official_kis_identity_multiplier_tick_tradability_quotes_calendar": "NOT_VERIFIED",
            "account_specific_fee_margin_risk": "NOT_VERIFIED",
        },
        "production_runtime_eligible": False,
        "kis_api_allowed": False,
        "real_vts_allowed": False,
        "live_orders_allowed": False,
        "real_account_allowed": False,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (REPORT.with_suffix(REPORT.suffix + ".sha256")).write_text(
        f"{_sha256(REPORT)}  {REPORT.name}\n", encoding="utf-8",
    )