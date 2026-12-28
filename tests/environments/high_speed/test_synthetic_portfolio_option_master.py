from __future__ import annotations

import json
from pathlib import Path

import pytest

from environments.high_speed.synthetic_runtime_sources import build_synthetic_option_master_from_sources


class _Adapter:
    def __init__(self, root: Path, *, identity_overrides=None):
        self.root = root.resolve()
        self.identity_overrides = identity_overrides or {}

    def adapt_record(self, record):
        tick = dict(record["tick"])
        tick.update(self.identity_overrides)
        tick["validation_only"] = True
        return {**record, "tick": tick}


def _source(root: Path, *, contract_id: str, expiry: str, strike: str, option_type: str = "CALL"):
    root.mkdir(parents=True, exist_ok=True)
    record = {
        "provenance": "DERIVED_SCENARIO",
        "tick": {
            "synthetic_contract_id": contract_id,
            "expiry": expiry,
            "strike_price": strike,
            "option_type": option_type,
            "contract_multiplier": "250000",
        },
        "scenario_metadata": {"instrument_family": "STANDARD", "product_series": "SYNTHETIC"},
    }
    (root / "20261201.jsonl").write_text(json.dumps(record) + "\n", encoding="utf-8")
    return root, _Adapter(root)


def test_build_synthetic_portfolio_option_master_merges_manifest_adapted_sources(tmp_path):
    first = _source(tmp_path / "s7", contract_id="SYNTHETIC_CONTRACT:S7-CALL", expiry="20261210", strike="500")
    second = _source(tmp_path / "s8", contract_id="SYNTHETIC_CONTRACT:S8-PUT", expiry="20270114", strike="480", option_type="PUT")

    master = build_synthetic_option_master_from_sources((first, second))

    identities = {item.instrument_id if hasattr(item, "instrument_id") else item.shrn_iscd: item for item in master.list_contract_identities()}
    assert set(identities) == {"SYNTHETIC_CONTRACT:S7-CALL", "SYNTHETIC_CONTRACT:S8-PUT"}
    assert identities["SYNTHETIC_CONTRACT:S7-CALL"].stnd_iscd is None
    assert identities["SYNTHETIC_CONTRACT:S8-PUT"].stnd_iscd is None


def test_build_synthetic_portfolio_option_master_rejects_conflicting_identity(tmp_path):
    first = _source(tmp_path / "s7", contract_id="SYNTHETIC_CONTRACT:SHARED", expiry="20261210", strike="500")
    second = _source(tmp_path / "s8", contract_id="SYNTHETIC_CONTRACT:SHARED", expiry="20270114", strike="480", option_type="PUT")

    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_OPTION_IDENTITY_CONFLICT"):
        build_synthetic_option_master_from_sources((first, second))


def test_build_synthetic_portfolio_option_master_requires_manifest_adapter(tmp_path):
    root = tmp_path / "s7"
    root.mkdir()
    with pytest.raises(ValueError, match="SYNTHETIC_PORTFOLIO_SOURCE_ADAPTER_DATASET_MISMATCH"):
        build_synthetic_option_master_from_sources(((root, None),))
