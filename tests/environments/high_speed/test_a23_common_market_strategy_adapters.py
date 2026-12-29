from __future__ import annotations

import json
from pathlib import Path

import pytest

from environments.high_speed.a23_common_market_strategy_adapters import (
    A23S8CommonMarketRuntimeAdapter,
    A23Track6CommonMarketExecutionGate,
    validate_a23_common_market_manifest,
    validate_a23_s6_common_market_sidecar,
)
from environments.high_speed.validation_only_s8_runtime_adapter import S8ValidationOnlyRuntimeAdapter
from environments.high_speed.validation_only_track6_execution import Track6SyntheticExecutionGate

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"
CONFIG = ROOT / "config/validation_only/a23_portfolio_common_market"
S6_SIDE_CAR = ROOT / "data/derived_scenario/a23_s6_common_market_weekly_sidecar_3m_trend_up_seed20261026"
S6_MANIFEST = CONFIG / "s6_sidecar_manifest.json"
S6_PROFILE = CONFIG / "s6_common_market_risk_profile.json"
S8_MANIFEST = CONFIG / "s8_common_market_manifest.json"
S8_PROFILE = CONFIG / "s8_common_market_risk_profile.json"


def test_s6_common_market_gate_binds_all_62_days_and_preserves_approved_limits():
    gate = A23Track6CommonMarketExecutionGate(
        base_dataset=BASE, sidecar_dataset=S6_SIDE_CAR,
        manifest_path=S6_MANIFEST, risk_profile_path=S6_PROFILE,
    )

    assert isinstance(gate, Track6SyntheticExecutionGate)
    assert gate.common_market_evidence.trading_days == 62
    assert gate.common_market_evidence.rows == 105480
    assert gate.common_market_evidence.sidecar_rows == 51930
    assert gate.common_market_evidence.sidecar_timestamp_count == 5193
    assert gate.common_market_evidence.sidecar_identity_count == 620
    assert gate.common_market_evidence.s6_pair_observations == 25965
    assert gate.common_market_evidence.risk_budget_breach_days == ("20261228",)
    assert gate.evidence.dataset_sha256 == gate.common_market_evidence.dataset_sha256
    assert gate.evidence.dataset_rows == 105480
    assert gate.evidence.max_premium_krw == 622500
    assert gate.evidence.max_loss_krw == 622500
    assert gate.evidence.max_concurrent_positions == 1


def test_s8_common_market_adapter_binds_monthly_pairs_and_preserves_no1169_dte():
    adapter = A23S8CommonMarketRuntimeAdapter(
        dataset=BASE, manifest_path=S8_MANIFEST, risk_profile_path=S8_PROFILE,
    )

    assert isinstance(adapter, S8ValidationOnlyRuntimeAdapter)
    assert adapter.common_market_evidence.trading_days == 62
    assert adapter.common_market_evidence.rows == 53550
    assert adapter.common_market_evidence.s8_pair_observations == 25965
    assert adapter.evidence.dataset_sha256 == adapter.common_market_evidence.dataset_sha256
    assert adapter.manifest["strategy_policy_inputs"]["strategy8_min_entry_dte_trading_days"] == 10
    assert adapter.entry_quantity_per_leg == 1
    assert adapter.evidence.max_gross_premium_krw == 2300000
    assert adapter.evidence.max_loss_krw == 2300000


def test_common_market_adapter_rejects_changed_base_manifest_binding(tmp_path):
    wrapper = json.loads(S6_MANIFEST.read_text(encoding="utf-8"))
    wrapper["source_base_manifest_sha256"] = "0" * 64
    altered = tmp_path / "altered_s6_manifest.json"
    altered.write_text(json.dumps(wrapper), encoding="utf-8")

    with pytest.raises(ValueError, match="A23_COMMON_MARKET_BASE_MANIFEST_HASH_MISMATCH"):
        validate_a23_s6_common_market_sidecar(
            manifest_path=altered, sidecar_dataset=S6_SIDE_CAR, base_dataset=BASE,
        )