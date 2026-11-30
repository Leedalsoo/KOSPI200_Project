from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from environments.high_speed.replay_trace import ReplayLogMode
from core.strategy.track1_tail_defense import Track1TailDefense
from verification.run_q25_a8_r2_s1_base_strangle_e2e_20261117 import (
    GROUP_ID,
    STRATEGY_ID,
    build_strategy_context,
    load_fixture,
    run_mode,
)


def _strategy():
    strategy = Track1TailDefense()
    strategy.runtime_config_verified = True
    strategy.risk_limits_available = True
    return strategy


def _value(value):
    return str(getattr(value, "value", value)).upper()


def test_r2_fixture_preserves_source_lineage_and_no_future_observations():
    manifest, quotes, manifest_sha = load_fixture()
    assert manifest["validation_only"] is True
    assert manifest["runtime_eligible"] is False
    assert manifest["production_runtime_eligible"] is False
    assert manifest["orders_allowed"] is False
    assert manifest["future_observation_count"] == 0
    assert len(quotes) == 6
    assert {row["event"] for row in quotes} == {"ENTRY", "EXIT_DTE4"}
    assert {row["role"] for row in quotes} == {"base_call", "base_put", "short_call"}
    assert all(row["source"].startswith("SYNTHETIC:") for row in quotes)
    assert all(row["instrument_id"].startswith("SYNTHETIC_CONTRACT:A8R2:S1:") for row in quotes)
    assert all(row["future_observation_used"] is False for row in quotes)
    assert max(float(row["source_anchor_age_seconds"]) for row in quotes) <= 893
    assert manifest["exit_event"]["draft_calendar_session_count"] == 4
    assert manifest["synthetic_identity_policy"]["expiry_crosswalk_is_contract_specific_for_all_legs"] is False
    assert manifest["fee_model"]["actual_kis_fee_schedule_verified"] is False
    assert len(manifest_sha) == 64


def test_track1_directional_short_proposals_and_dte4_entry_block():
    entry_time = datetime.fromisoformat("2026-10-21T00:01:32.411583+00:00")
    down_context = build_strategy_context(
        timestamp=entry_time,
        underlying_price=Decimal("875.32"),
        reference_point=Decimal("880.0"),
        days_to_expiry=22.0,
        open_short_quantity=0,
    )
    down_signals = _strategy().evaluate(down_context)
    assert len(down_signals) == 1
    down_proposal = down_signals[0].execution_proposal
    assert _value(down_proposal.side) == "SELL"
    assert _value(down_proposal.option_type) == "CALL"
    assert Decimal(str(down_proposal.strike)) == Decimal("887.5")
    assert int(down_proposal.proposed_quantity) == 1

    up_context = build_strategy_context(
        timestamp=entry_time,
        underlying_price=Decimal("884.75"),
        reference_point=Decimal("880.0"),
        days_to_expiry=22.0,
        open_short_quantity=0,
    )
    up_signals = _strategy().evaluate(up_context)
    assert len(up_signals) == 1
    up_proposal = up_signals[0].execution_proposal
    assert _value(up_proposal.side) == "SELL"
    assert _value(up_proposal.option_type) == "PUT"
    assert Decimal(str(up_proposal.strike)) == Decimal("872.5")

    exit_time = datetime.fromisoformat("2026-11-06T06:11:52.816072+00:00")
    dte4_context = build_strategy_context(
        timestamp=exit_time,
        underlying_price=Decimal("779.95"),
        reference_point=Decimal("880.0"),
        days_to_expiry=4.0,
        open_short_quantity=1,
    )
    dte4_signals = _strategy().evaluate(dte4_context)
    assert len(dte4_signals) == 0


def test_s1_base_strangle_multi_leg_dte4_close_fee_pnl_fast_detailed_parity(tmp_path):
    fast = run_mode(ReplayLogMode.FAST, None)
    trace_path = tmp_path / "r2_s1_detailed_trace.jsonl"
    detailed = run_mode(ReplayLogMode.DETAILED, trace_path)
    assert fast["semantic"] == detailed["semantic"]
    assert trace_path.is_file() and trace_path.stat().st_size > 0
    assert not fast["trace_write_errors"]
    assert not detailed["trace_write_errors"]

    result = fast["semantic"]
    assert result["strategy_id"] == STRATEGY_ID
    assert result["group_id"] == GROUP_ID
    assert result["entry_signal_count"] == 1
    assert result["entry_approved_count"] == 1
    assert result["entry_routed_count"] == 3
    assert result["entry_filled_count"] == 3
    assert result["entry_rejected_count"] == 0
    assert result["entry_leg_count"] == 3
    assert result["entry_filled_legs"] == 3
    assert result["close_leg_count"] == 3
    assert result["close_filled_legs"] == 3
    assert result["dte4_new_short_signal_count"] == 0
    assert result["close_position_flat"] is True
    assert result["open_lot_count_after_close"] == 0
    assert result["nonzero_account_positions_after_close"] == {}
    assert Decimal(result["gross_pnl_krw"]) == Decimal("13537500")
    assert Decimal(result["fee_total_krw"]) == Decimal("6000")
    assert Decimal(result["net_pnl_krw"]) == Decimal("13531500")
    assert abs(Decimal(result["account_realized_pnl_krw"]) - Decimal(result["gross_pnl_krw"])) <= Decimal("0.01")
    assert abs(Decimal(result["account_equity_delta_krw"]) - Decimal(result["net_pnl_krw"])) <= Decimal("0.01")

    observer = result["observer_summary"]
    assert observer["status"] == "CONNECTED"
    assert observer["order_commands_observed"] == 6
    assert observer["execution_reports_observed"] == 6
    assert observer["fills_observed"] == 6
    assert observer["trace_write_errors"] == []

    snapshot = result["final_group_snapshot"]
    entry_leg_ids = {row["leg_id"] for row in result["entry_exit_reports"][:3]}
    snapshot_leg_ids = {leg["leg_id"] for leg in snapshot["legs"]}
    assert snapshot_leg_ids == entry_leg_ids
    assert snapshot["complete"] is True
    assert len(snapshot["legs"]) == 3
    assert all(int(leg["quantity"]) == 0 for leg in snapshot["legs"])
    assert abs(Decimal(str(snapshot["realized_pnl"])) - Decimal(result["gross_pnl_krw"])) <= Decimal("0.01")

    report_rows = result["entry_exit_reports"]
    assert len(report_rows) == 6
    assert all(row["status"] == "FILLED" for row in report_rows)
    assert all(row["instrument_id"].startswith("SYNTHETIC_CONTRACT:A8R2:S1:") for row in report_rows)
    assert all(row["identity_source"].startswith("SYNTHETIC:") for row in report_rows)
