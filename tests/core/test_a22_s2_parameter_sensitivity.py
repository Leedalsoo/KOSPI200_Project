import json
from pathlib import Path

from core.strategy.definition import load_strategy_manifest
from core.strategy.standard_registry import _instantiate_strategy, build_standard_strategy_registry
from core.strategy.track2_asymmetric_trap import Track2AsymmetricTrap


def _strategy_with_manifest_value(tmp_path: Path, value: str) -> Track2AsymmetricTrap:
    source = Path(__file__).resolve().parents[2] / "config" / "strategies" / "strategy-manifest.v1.json"
    manifest = json.loads(source.read_text(encoding="utf-8"))
    row = next(item for item in manifest["strategies"] if item["strategy_id"] == "track2_asymmetric_trap")
    row["parameters"]["s2_volume_zscore_max"] = value
    target = tmp_path / "s2-volume-zscore-manifest.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    definition = load_strategy_manifest(target).by_id()["track2_asymmetric_trap"]
    return _instantiate_strategy(Track2AsymmetricTrap, definition)


def test_s2_higher_volume_zscore_threshold_reduces_entry_admission(tmp_path):
    baseline = build_standard_strategy_registry(
        strategy_ids={"track2_asymmetric_trap"}
    ).get("track2_asymmetric_trap", "1.0")
    raised = _strategy_with_manifest_value(tmp_path, "4.0")

    assert baseline.s2_volume_zscore_max == 3.0
    assert raised.s2_volume_zscore_max == 4.0
    assert baseline._volume_zscore_is_sufficient(3.5) is True
    assert raised._volume_zscore_is_sufficient(3.5) is False
