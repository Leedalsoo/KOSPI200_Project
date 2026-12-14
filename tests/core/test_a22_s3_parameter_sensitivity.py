import json
from pathlib import Path
from types import SimpleNamespace

from core.strategy.standard_registry import _instantiate_strategy, build_standard_strategy_registry
from core.strategy.definition import load_strategy_manifest
from core.strategy.track3_statistical_arbitrage import Track3StatisticalArbitrage


def _strategy_with_manifest_values(tmp_path: Path, normal: int, stop: int) -> Track3StatisticalArbitrage:
    source = Path(__file__).resolve().parents[2] / "config" / "strategies" / "strategy-manifest.v1.json"
    manifest = json.loads(source.read_text(encoding="utf-8"))
    row = next(item for item in manifest["strategies"] if item["strategy_id"] == "Strategy_3_StatArb")
    row["parameters"]["s3_cooldown_normal_exit"] = str(normal)
    row["parameters"]["s3_cooldown_stop_exit"] = str(stop)
    target = tmp_path / "s3-cooldown-manifest.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    definition = load_strategy_manifest(target).by_id()["Strategy_3_StatArb"]
    return _instantiate_strategy(Track3StatisticalArbitrage, definition)


def _complete_close(strategy: Track3StatisticalArbitrage, cooldown: int) -> int:
    strategy._close("CLOSED", 0.0, (), cooldown=cooldown)
    strategy.on_execution_result(
        "CLOSE_STAT_ARB",
        SimpleNamespace(group_complete=True, position_flat=True),
    )
    return strategy.cooldown_ticks


def test_s3_higher_normal_exit_cooldown_increases_post_close_cooldown_ticks(tmp_path):
    baseline = build_standard_strategy_registry(
        strategy_ids={"Strategy_3_StatArb"}
    ).get("Strategy_3_StatArb", "1.0")
    raised = _strategy_with_manifest_values(tmp_path, normal=21, stop=40)

    assert baseline.s3_cooldown_normal_exit == 20
    assert raised.s3_cooldown_normal_exit == 21
    assert _complete_close(baseline, baseline._normal_exit_cooldown()) == 20
    assert _complete_close(raised, raised._normal_exit_cooldown()) == 21


def test_s3_higher_stop_exit_cooldown_increases_post_close_cooldown_ticks(tmp_path):
    baseline = build_standard_strategy_registry(
        strategy_ids={"Strategy_3_StatArb"}
    ).get("Strategy_3_StatArb", "1.0")
    raised = _strategy_with_manifest_values(tmp_path, normal=20, stop=41)

    assert baseline.s3_cooldown_stop_exit == 40
    assert raised.s3_cooldown_stop_exit == 41
    assert _complete_close(baseline, baseline._stop_exit_cooldown()) == 40
    assert _complete_close(raised, raised._stop_exit_cooldown()) == 41
