import json
from decimal import Decimal
from pathlib import Path

from core.strategy.definition import load_strategy_manifest
from core.strategy.standard_registry import _instantiate_strategy, build_standard_strategy_registry
from core.strategy.track5_gap_divergence import Track5GapDivergence


def _strategy_with_manifest_override(tmp_path: Path, key: str, value) -> Track5GapDivergence:
    source = Path(__file__).resolve().parents[2] / "config" / "strategies" / "strategy-manifest.v1.json"
    manifest = json.loads(source.read_text(encoding="utf-8"))
    row = next(item for item in manifest["strategies"] if item["strategy_id"] == "track5_gap_divergence")
    row["parameters"][key] = value if isinstance(value, int) else str(value)
    target = tmp_path / f"s5-{key}-manifest.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    definition = load_strategy_manifest(target).by_id()["track5_gap_divergence"]
    return _instantiate_strategy(Track5GapDivergence, definition)


def _baseline() -> Track5GapDivergence:
    return build_standard_strategy_registry(
        strategy_ids={"track5_gap_divergence"}
    ).get("track5_gap_divergence", "2.0")


def test_s5_higher_trailing_target_floor_delays_trailing_activation(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_trailing_target_floor", "0.4")

    base_target = baseline._trailing_profile(Decimal("2"), Decimal("0"))[0]
    raised_target = raised._trailing_profile(Decimal("2"), Decimal("0"))[0]

    assert baseline.s5_trailing_target_floor == Decimal("0.3")
    assert raised.s5_trailing_target_floor == Decimal("0.4")
    assert base_target == Decimal("0.6")
    assert raised_target == Decimal("0.8")
    assert raised_target > base_target


def test_s5_higher_trailing_reversal_floor_delays_trailing_exit(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_trailing_reversal_floor", "0.2")

    base_reversal = baseline._trailing_profile(Decimal("2"), Decimal("0.5"))[3]
    raised_reversal = raised._trailing_profile(Decimal("2"), Decimal("0.5"))[3]

    assert baseline.s5_trailing_reversal_floor == Decimal("0.1")
    assert raised.s5_trailing_reversal_floor == Decimal("0.2")
    assert raised_reversal > base_reversal


def test_s5_higher_full_scale_profit_ratio_threshold_delays_full_scale_trailing(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_profit_ratio_full_scale", "1.1")

    base_reversal = baseline._trailing_profile(Decimal("2"), Decimal("1.05"))[3]
    raised_reversal = raised._trailing_profile(Decimal("2"), Decimal("1.05"))[3]

    assert baseline.s5_profit_ratio_full_scale == Decimal("1")
    assert raised.s5_profit_ratio_full_scale == Decimal("1.1")
    assert raised_reversal > base_reversal


def test_s5_higher_reduced_scale_profit_ratio_threshold_delays_reduced_scale_trailing(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_profit_ratio_reduced_scale", "0.4")

    base_reversal = baseline._trailing_profile(Decimal("2"), Decimal("0.35"))[3]
    raised_reversal = raised._trailing_profile(Decimal("2"), Decimal("0.35"))[3]

    assert baseline.s5_profit_ratio_reduced_scale == Decimal("0.3")
    assert raised.s5_profit_ratio_reduced_scale == Decimal("0.4")
    assert raised_reversal > base_reversal


def test_s5_higher_full_trailing_scale_increases_required_reversal(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_trailing_scale_full", "0.68")

    base_reversal = baseline._trailing_profile(Decimal("2"), Decimal("1.1"))[3]
    raised_reversal = raised._trailing_profile(Decimal("2"), Decimal("1.1"))[3]

    assert baseline.s5_trailing_scale_full == Decimal("0.67")
    assert raised.s5_trailing_scale_full == Decimal("0.68")
    assert raised_reversal > base_reversal


def test_s5_higher_reduced_trailing_scale_increases_required_reversal(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_trailing_scale_reduced", "0.81")

    base_reversal = baseline._trailing_profile(Decimal("2"), Decimal("0.5"))[3]
    raised_reversal = raised._trailing_profile(Decimal("2"), Decimal("0.5"))[3]

    assert baseline.s5_trailing_scale_reduced == Decimal("0.80")
    assert raised.s5_trailing_scale_reduced == Decimal("0.81")
    assert raised_reversal > base_reversal


def test_s5_higher_option_close_min_open_ticks_delays_option_close(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s5_option_close_min_open_ticks", 2)

    assert baseline.s5_option_close_min_open_ticks == 1
    assert raised.s5_option_close_min_open_ticks == 2
    assert baseline._option_close_min_open_ticks_met(2) is True
    assert raised._option_close_min_open_ticks_met(2) is False
