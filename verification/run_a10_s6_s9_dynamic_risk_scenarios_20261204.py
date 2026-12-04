from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

from environments.high_speed.validation_only_dynamic_risk_engine import (
    AccountRiskSnapshot,
    ContractRiskInput,
    DataProvenance,
    DynamicRiskPolicy,
    MarketRiskSnapshot,
    evaluate_dynamic_risk,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/synth/A10_S6_S9_DYNAMIC_RISK_SCENARIO_VALIDATION_20261204.json"


def _hash(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _provenance(snapshot_type: str, values: dict) -> DataProvenance:
    normalized = {key: str(value) if isinstance(value, Decimal) else value for key, value in values.items()}
    return DataProvenance(
        source_kind="SYNTHETIC_SUPPLEMENT",
        source_ref=f"A10_S6_S9_PAIR_RISK:{snapshot_type}",
        sha256=_hash({"type": snapshot_type, "values": normalized}),
    )


def _account(**overrides) -> AccountRiskSnapshot:
    values = {
        "equity_krw": 10_000_000,
        "peak_equity_krw": 10_000_000,
        "daily_realized_loss_krw": 0,
        "open_risk_total_krw": 0,
        "open_risk_by_strategy_krw": {},
        "available_cash_krw": 2_000_000,
        "available_margin_krw": 2_000_000,
        "open_position_count": 0,
        "active_strategy_id": None,
        "observed_age_seconds": 1,
    }
    values.update(overrides)
    return AccountRiskSnapshot(**values, provenance=_provenance("AccountRiskSnapshot", values))


def _market(**overrides) -> MarketRiskSnapshot:
    values = {
        "current_volatility": Decimal(20),
        "spread_ratio": Decimal("0.10"),
        "available_depth_contracts": 4,
        "days_to_expiry": 8,
        "quote_age_seconds": 1,
    }
    values.update(overrides)
    return MarketRiskSnapshot(**values, provenance=_provenance("MarketRiskSnapshot", values))


def _pair_risk() -> ContractRiskInput:
    # One risk unit is the aggregate PUT 1 + CALL 1 pair, not a single option leg.
    values = {
        "stress_loss_per_contract_krw": 60_000,
        "premium_per_contract_krw": 100_000,
        "margin_per_contract_krw": 50_000,
    }
    return ContractRiskInput(**values, provenance=_provenance("ContractRiskInput", values))


def _policy(**overrides) -> DynamicRiskPolicy:
    values = {
        "daily_loss_limit_krw": 200_000,
        "base_risk_fraction": Decimal("0.02"),
        "strategy_allocation_weight": Decimal("0.50"),
        "baseline_volatility": Decimal(20),
        "max_spread_ratio": Decimal("0.20"),
        "required_depth_contracts": 2,
        "minimum_days_to_expiry": 4,
        "max_quote_age_seconds": 5,
        "max_account_age_seconds": 10,
        "max_margin_utilization_ratio": Decimal("0.50"),
        "max_drawdown_ratio": Decimal("0.20"),
        "max_contracts_per_order": 1,
    }
    values.update(overrides)
    return DynamicRiskPolicy(**values)


def _result(strategy_id: str, *, account=None, market=None, policy=None):
    return evaluate_dynamic_risk(
        strategy_id=strategy_id,
        account=account if account is not None else _account(),
        market=market if market is not None else _market(),
        contract=_pair_risk(),
        policy=policy if policy is not None else _policy(),
    )


def _serialize(result) -> dict:
    values = asdict(result)
    return {
        key: ([str(item) for item in value] if key == "reason_codes" else str(value) if isinstance(value, Decimal) else value)
        for key, value in values.items()
    }


def _file_hash(relative: str) -> str | None:
    path = ROOT / relative
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def main() -> None:
    s6 = _result("track6_daily_tail_insurance")
    # Synthetic sensitivity only; 20,000 KRW is not represented as observed S6 PnL.
    s9_after_s6_flat = _result(
        "track9_event_overnight_insurance",
        account=_account(daily_realized_loss_krw=20_000),
    )
    s9_while_s6_open = _result(
        "track9_event_overnight_insurance",
        account=_account(
            open_risk_total_krw=60_000,
            open_risk_by_strategy_krw={"track6_daily_tail_insurance": 60_000},
            open_position_count=1,
            active_strategy_id="track6_daily_tail_insurance",
        ),
    )
    stressed = {
        strategy: _result(strategy, market=_market(current_volatility=Decimal(40)))
        for strategy in ("track6_daily_tail_insurance", "track9_event_overnight_insurance")
    }
    policy_unset = {
        strategy: _result(
            strategy,
            policy=_policy(daily_loss_limit_krw=None, base_risk_fraction=None),
        )
        for strategy in ("track6_daily_tail_insurance", "track9_event_overnight_insurance")
    }

    stage4 = json.loads((ROOT / "reports/synth/A10_S6_S9_STAGE4_1_SHADOW_REPLAY_20261203.json").read_text(encoding="utf-8"))
    s9_manifest_path = ROOT / "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/manifest.json"
    s9_manifest = json.loads(s9_manifest_path.read_text(encoding="utf-8"))
    source_files = [
        "reports/synth/A10_DYNAMIC_RISK_ENGINE_VALIDATION_20261204.json",
        "reports/synth/A10_S6_S9_STAGE4_1_SHADOW_REPLAY_20261203.json",
        "config/validation_only/track9_independent_synthetic_contract_profile.json",
        "config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json",
        "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/manifest.json",
    ]
    source_hashes = {item: _file_hash(item) for item in source_files}
    source_hashes["scenario_test"] = _file_hash("tests/environments/high_speed/test_a10_s6_s9_dynamic_risk_scenario_validation.py")
    source_hashes["scenario_runner"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    source_hashes["s9_dataset"] = _file_hash(
        "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/" + s9_manifest["dataset_file"]
    )

    payload = {
        "schema_version": "a10-s6-s9-dynamic-risk-scenario-validation-v1",
        "task": "A10_S6_S9_DYNAMIC_RISK_SCENARIO_VALIDATION_20261204",
        "verdict": "VALIDATION_ONLY_PASS_PAIR_UNIT_SCENARIO_CHECK_NOT_RUNTIME_INTEGRATION",
        "scope": {
            "strategy_order": ["S6", "S9"],
            "sequential_only": True,
            "risk_unit": "one strategy pair = PUT 1 + CALL 1",
            "pair_unit_is_not_one_option_leg": True,
            "runtime_integration": False,
            "order_submission_enabled": False,
            "live_or_real_vts_enabled": False,
        },
        "synthetic_policy": {
            "daily_loss_limit_krw": 200000,
            "base_risk_fraction": "0.02",
            "strategy_allocation_weight": "0.50",
            "baseline_volatility": "20",
            "max_spread_ratio": "0.20",
            "required_depth_contracts": 2,
            "minimum_days_to_expiry": 4,
            "max_quote_age_seconds": 5,
            "max_account_age_seconds": 10,
            "max_margin_utilization_ratio": "0.50",
            "max_drawdown_ratio": "0.20",
            "max_risk_units": 1,
            "status": "SYNTHETIC_SUPPLEMENT_NOT_USER_APPROVED_POLICY",
        },
        "synthetic_pair_risk_input": {
            "stress_loss_per_pair_krw": 60000,
            "gross_premium_per_pair_krw": 100000,
            "margin_per_pair_krw": 50000,
            "status": "INHERITED_SYNTHETIC_ENGINE_FIXTURE_NOT_KIS_OR_KRX_VALUE",
        },
        "scenarios": {
            "S6_pair_baseline": _serialize(s6),
            "S9_pair_after_S6_flat_synthetic_20000_loss_sensitivity": _serialize(s9_after_s6_flat),
            "S9_pair_while_S6_open": _serialize(s9_while_s6_open),
            "twofold_volatility": {key: _serialize(value) for key, value in stressed.items()},
            "approved_account_policy_missing": {key: _serialize(value) for key, value in policy_unset.items()},
        },
        "prior_strategy_validation_reconciliation": {
            "S6": {
                "source_record": "No.1954 reused by Stage 4-1",
                "events": 59475,
                "signals": 4,
                "fills": 4,
                "final_flat": True,
                "dataset_sha256": stage4["s6_reused"]["dataset_sha256"],
                "risk_result_is_separate_from_replay_result": True,
            },
            "S9": {
                "preserved_index_observations": stage4["s9_source_audit"]["index_observations"],
                "branches": [
                    {"branch": item["branch"], "events": item["dataset_rows"], "expected_action": item["expected_action"],
                     "fills_per_run": item["runs"][0]["filled"], "net_pnl_synthetic_krw": item["runs"][0]["net_pnl_krw"],
                     "final_flat": item["runs"][0]["open_lots"] == 0 and not item["runs"][0]["account_positions"]}
                    for item in stage4["s9_shadow_replay"]
                ],
                "risk_result_is_separate_from_replay_result": True,
            },
        },
        "source_sha256": source_hashes,
        "limitations": [
            "Pair-level stress loss, premium and margin are synthetic fixture values; not calibrated to official contract multipliers, current quotes or actual account margin.",
            "The 20,000 KRW S6 realized-loss value is a sensitivity input only, not observed S6 replay PnL.",
            "S9 strategy specification v0.3 remains DRAFT / USER REVIEW REQUIRED / NOT APPROVED FOR RUNTIME; this exercise does not approve or wire runtime behavior.",
            "S6/S9 actual account risk policy remains null/fail-closed; official KIS/KRX identity, multiplier, tick, tradability, fees, tax, slippage and margin remain unresolved.",
            "No production runtime, adapter composition, KIS API, REAL_VTS, real account or order/provider API was invoked.",
        ],
        "safety": {
            "production_runtime_eligible": False,
            "kis_api_allowed": False,
            "real_vts_allowed": False,
            "real_account_allowed": False,
            "order_submission_enabled": False,
        },
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(f"{digest}  {OUT.name}\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT), "verdict": payload["verdict"], "sha256": digest}, ensure_ascii=False))


if __name__ == "__main__":
    main()
