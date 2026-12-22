from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from verification.a23_synthetic_data_generator import (
    EVENT_TYPES,
    GENERATOR_VERSION,
    PROVENANCE,
    build_manifest,
    canonical_json,
    generate_rows,
    load_scenarios,
    resolve_synthetic_output_path,
    write_dataset,
)

ROOT = Path(__file__).resolve().parents[2]


def test_three_scenario_assumptions_are_separate_and_match_requested_values():
    scenarios = load_scenarios(ROOT)["scenarios"]
    assert scenarios["optimistic"] == {
        "order_ack_delay_ms": 100,
        "fill_notice_delay_ms": 200,
        "slippage_ticks": 0,
        "top_of_book_quantity_contracts": 20,
        "limit_fill_probability_pct": 80,
        "fee_multiplier": 1.0,
        "margin_multiplier": 1.0,
        "validation_capital_krw": 50_000_000,
    }
    assert scenarios["baseline"] == {
        "order_ack_delay_ms": 300,
        "fill_notice_delay_ms": 500,
        "slippage_ticks": 1,
        "top_of_book_quantity_contracts": 5,
        "limit_fill_probability_pct": 50,
        "fee_multiplier": 1.5,
        "margin_multiplier": 1.2,
        "validation_capital_krw": 50_000_000,
    }
    assert scenarios["stress"] == {
        "order_ack_delay_ms": 1000,
        "fill_notice_delay_ms": 3000,
        "slippage_ticks": 3,
        "top_of_book_quantity_contracts": 0,
        "limit_fill_probability_pct": 10,
        "fee_multiplier": 3.0,
        "margin_multiplier": 1.5,
        "validation_capital_krw": 25_000_000,
    }
    config = load_scenarios(ROOT)
    assert config["constraints"]["max_order_qty"] == 1
    assert config["constraints"]["global_margin_cap"] == 0.5


@pytest.mark.parametrize("scenario", ["optimistic", "baseline", "stress"])
def test_same_seed_produces_identical_rows_and_manifest(scenario):
    config = load_scenarios(ROOT)
    first = generate_rows(config, scenario, 7319)
    second = generate_rows(config, scenario, 7319)
    assert first == second
    assert build_manifest(first, scenario, 7319) == build_manifest(second, scenario, 7319)


def test_different_seed_changes_generated_values_without_strategy_signal_targeting():
    config = load_scenarios(ROOT)
    first = generate_rows(config, "baseline", 7319)
    second = generate_rows(config, "baseline", 7320)
    assert first != second
    assert all("signal" not in row and "strategy_signal" not in row for row in first)
    assert all("signal" not in row and "strategy_signal" not in row for row in second)


@pytest.mark.parametrize("scenario", ["optimistic", "baseline", "stress"])
def test_every_row_has_required_provenance_and_valid_sha256(scenario):
    rows = generate_rows(load_scenarios(ROOT), scenario, 20261222)
    assert {row["event_type"] for row in rows} == set(EVENT_TYPES)
    for row in rows:
        assert row["provenance"] == PROVENANCE
        assert row["scenario_name"] == scenario
        assert row["seed"] == 20261222
        assert row["generator_version"] == GENERATOR_VERSION
        material = {key: value for key, value in row.items() if key != "sha256"}
        assert row["sha256"] == hashlib.sha256(canonical_json(material).encode("utf-8")).hexdigest()
    fill_ids = [row["event_id"] for row in rows if row["event_type"] in {"FILL_NOTICE", "DUPLICATE_FILL_NOTICE"}]
    assert len(fill_ids) == 2 and fill_ids[0] == fill_ids[1]


def test_manifest_has_provenance_and_dataset_hash():
    rows = generate_rows(load_scenarios(ROOT), "baseline", 9)
    manifest = build_manifest(rows, "baseline", 9)
    assert manifest["provenance"] == PROVENANCE
    assert manifest["scenario_name"] == "baseline"
    assert manifest["seed"] == 9
    assert manifest["generator_version"] == GENERATOR_VERSION
    assert manifest["row_count"] == len(rows)
    assert manifest["performance_evidence"] is False
    assert manifest["real_data_evidence"] is False
    assert len(manifest["dataset_sha256"]) == 64
    assert len(manifest["sha256"]) == 64


def test_write_dataset_creates_only_config_synthetic_files(tmp_path):
    synthetic_dir = tmp_path / "config" / "synthetic"
    synthetic_dir.mkdir(parents=True)
    (synthetic_dir / "a23_synthetic_scenarios_v1.json").write_text(
        (ROOT / "config" / "synthetic" / "a23_synthetic_scenarios_v1.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    data_path, manifest_path, manifest = write_dataset(tmp_path, "stress", 88)
    assert data_path.is_relative_to(synthetic_dir)
    assert manifest_path.is_relative_to(synthetic_dir)
    assert data_path.exists() and manifest_path.exists()
    assert manifest["provenance"] == PROVENANCE
    rows = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == manifest["row_count"]
    assert all(row["provenance"] == PROVENANCE for row in rows)


@pytest.mark.parametrize(
    "destination",
    [
        Path("data/raw/should-not-write.jsonl"),
        Path("data/canonical/should-not-write.jsonl"),
        Path("data/manifests/should-not-write.jsonl"),
        Path("data/REAL_PRESERVED/should-not-write.jsonl"),
        Path("data/accepted_market_data/should-not-write.jsonl"),
        Path("config/synthetic/../../data/raw/escape.jsonl"),
        Path("reports/synth/should-not-write.jsonl"),
    ],
)
def test_real_or_non_synthetic_paths_are_rejected(destination):
    with pytest.raises(ValueError, match="A23_SYNTHETIC_OUTPUT_MUST_STAY_UNDER_CONFIG_SYNTHETIC"):
        resolve_synthetic_output_path(ROOT, destination)


def test_write_dataset_rejects_real_data_destination_before_creating_any_file():
    destination = Path("data/raw/a23_forbidden_write.jsonl")
    with pytest.raises(ValueError, match="A23_SYNTHETIC_OUTPUT_MUST_STAY_UNDER_CONFIG_SYNTHETIC"):
        write_dataset(ROOT, "baseline", 1, destination=destination)
    assert not (ROOT / destination).exists()


def test_symlink_escape_is_rejected_when_supported(tmp_path):
    allowed = tmp_path / "config" / "synthetic"
    outside = tmp_path / "data" / "raw"
    allowed.mkdir(parents=True)
    outside.mkdir(parents=True)
    link = allowed / "escape"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("directory symlinks are unavailable in this environment")
    with pytest.raises(ValueError, match="A23_SYNTHETIC_OUTPUT_MUST_STAY_UNDER_CONFIG_SYNTHETIC"):
        resolve_synthetic_output_path(tmp_path, Path("config/synthetic/escape/out.jsonl"))


def test_invalid_seed_and_unknown_scenario_are_rejected():
    config = load_scenarios(ROOT)
    with pytest.raises(ValueError, match="A23_SYNTHETIC_NONNEGATIVE_INTEGER_SEED_REQUIRED"):
        generate_rows(config, "baseline", -1)
    with pytest.raises(ValueError, match="A23_SYNTHETIC_UNKNOWN_SCENARIO"):
        generate_rows(config, "missing", 1)

