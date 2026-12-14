from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
import json

from core.strategy.definition import load_strategy_manifest
from core.strategy.standard_registry import _instantiate_strategy, build_standard_strategy_registry
from core.strategy.track7_volatility_skew_weekly_insurance import (
    Track7State,
    Track7VolatilitySkewWeeklyInsurance,
)


KST = ZoneInfo("Asia/Seoul")


def _strategy_with_manifest_override(tmp_path: Path, key: str, value) -> Track7VolatilitySkewWeeklyInsurance:
    source = Path(__file__).resolve().parents[2] / "config" / "strategies" / "strategy-manifest.v1.json"
    manifest = json.loads(source.read_text(encoding="utf-8"))
    row = next(item for item in manifest["strategies"] if item["strategy_id"] == "track7_volatility_skew_weekly_insurance")
    row["parameters"][key] = value if isinstance(value, (int, float)) else str(value)
    target = tmp_path / f"s7-{key}-manifest.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    definition = load_strategy_manifest(target).by_id()["track7_volatility_skew_weekly_insurance"]
    return _instantiate_strategy(Track7VolatilitySkewWeeklyInsurance, definition)


def _baseline() -> Track7VolatilitySkewWeeklyInsurance:
    return build_standard_strategy_registry(
        strategy_ids={"track7_volatility_skew_weekly_insurance"}
    ).get("track7_volatility_skew_weekly_insurance", "1.0")


def test_s7_higher_per_leg_stop_multiple_triggers_stop_at_higher_mark(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "PER_LEG_STOP_MULTIPLE", "0.51")

    assert baseline.PER_LEG_STOP_MULTIPLE == Decimal("0.50")
    assert raised.PER_LEG_STOP_MULTIPLE == Decimal("0.51")
    assert baseline._per_leg_stop_reached(Decimal("50.5"), Decimal("100")) is False
    assert raised._per_leg_stop_reached(Decimal("50.5"), Decimal("100")) is True


def test_s7_higher_trailing_activation_multiple_delays_trailing_arm(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "PER_LEG_TRAILING_ACTIVATION_MULTIPLE", "2.1")

    assert baseline.PER_LEG_TRAILING_ACTIVATION_MULTIPLE == Decimal("2.0")
    assert raised.PER_LEG_TRAILING_ACTIVATION_MULTIPLE == Decimal("2.1")
    assert baseline._per_leg_trailing_triggered(Decimal("100"), Decimal("205"), Decimal("160")) is True
    assert raised._per_leg_trailing_triggered(Decimal("100"), Decimal("205"), Decimal("160")) is False


def test_s7_higher_call_followup_timeout_minutes_delays_timeout(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s7_call_followup_timeout_minutes", 11)
    filled = datetime(2026, 12, 14, 14, 40, tzinfo=KST)
    now = datetime(2026, 12, 14, 14, 50, 30, tzinfo=KST)

    assert baseline.s7_call_followup_timeout_minutes == 10
    assert raised.s7_call_followup_timeout_minutes == 11
    assert baseline._call_followup_timeout_reached(filled, now) is True
    assert raised._call_followup_timeout_reached(filled, now) is False


def test_s7_higher_entry_cutoff_time_delays_lifecycle_cutoff(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s7_entry_cutoff_time", "15:01:00")
    now = datetime(2026, 12, 14, 15, 0, 30, tzinfo=KST)

    assert baseline.s7_entry_cutoff_time == "15:00:00"
    assert raised.s7_entry_cutoff_time == "15:01:00"
    assert baseline._entry_cutoff_reached(now) is True
    assert raised._entry_cutoff_reached(now) is False


def test_s7_higher_entry_cutoff_time_second_alias_delays_followup_entry(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s7_entry_cutoff_time", "15:01:00")
    now = datetime(2026, 12, 14, 15, 0, 30, tzinfo=KST)
    filled = datetime(2026, 12, 14, 14, 55, tzinfo=KST)
    baseline.state = Track7State(entry_stage="CALL_READY", put_entry_filled_at=filled, call_strike=Decimal("400"))
    raised.state = replace(baseline.state, entry_stage="CALL_READY")

    assert baseline._call_entry_signal(now) == ()
    assert baseline.state.entry_block_reason == "TRACK7_CALL_FOLLOWUP_AFTER_1500_CUTOFF_UNRESOLVED"
    assert len(raised._call_entry_signal(now)) == 1


def test_s7_higher_expiry_close_time_delays_expiry_close(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s7_expiry_close_time", 1511)
    now = datetime(2026, 12, 14, 15, 10, 30, tzinfo=KST)

    assert baseline.s7_expiry_close_time == 1510
    assert raised.s7_expiry_close_time == 1511
    assert baseline._expiry_close_reached(now) is True
    assert raised._expiry_close_reached(now) is False


def test_s7_higher_volatility_entry_multiplier_reduces_entry_admission(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s7_volatility_entry_multiplier", "1.4")

    assert baseline.s7_volatility_entry_multiplier == Decimal("1.3")
    assert raised.s7_volatility_entry_multiplier == Decimal("1.4")
    assert baseline._volatility_entry_allowed(Decimal("1.35"), Decimal("1")) is True
    assert raised._volatility_entry_allowed(Decimal("1.35"), Decimal("1")) is False


def test_s7_higher_manifest_trailing_drawdown_delays_trailing_exit(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "TRAILING_DRAWDOWN", "0.21")
    bare_default = Track7VolatilitySkewWeeklyInsurance()

    assert bare_default.TRAILING_DRAWDOWN == Decimal("0.10")
    assert baseline.TRAILING_DRAWDOWN == Decimal("0.20")
    assert raised.TRAILING_DRAWDOWN == Decimal("0.21")
    assert baseline._per_leg_trailing_triggered(Decimal("100"), Decimal("220"), Decimal("175")) is True
    assert raised._per_leg_trailing_triggered(Decimal("100"), Decimal("220"), Decimal("175")) is False
