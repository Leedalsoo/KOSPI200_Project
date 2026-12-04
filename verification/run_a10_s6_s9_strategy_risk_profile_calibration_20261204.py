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
OUTPUT = ROOT / "reports/synth/A10_S6_S9_STRATEGY_RISK_PROFILE_CALIBRATION_20261204.json"
S6_STRATEGY = "track6_daily_tail_insurance"
S9_STRATEGY = "track9_event_overnight_insurance"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _provenance(kind: str, source_ref: str, values: dict) -> DataProvenance:
    canonical = json.dumps(
        {"type": kind, "values": values}, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str,
    ).encode("utf-8")
    return DataProvenance(
        source_kind="SYNTHETIC_SUPPLEMENT",
        source_ref=source_ref,
        sha256=hashlib.sha256(canonical).hexdigest(),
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
    return AccountRiskSnapshot(**values, provenance=_provenance("AccountRiskSnapshot", "A10_CALIBRATION_ACCOUNT", values))


def _market(**overrides) -> MarketRiskSnapshot:
    values = {
        "current_volatility": Decimal(20),
        "spread_ratio": Decimal("0.10"),
        "available_depth_contracts": 4,
        "days_to_expiry": 8,
        "quote_age_seconds": 1,
    }
    values.update(overrides)
    return MarketRiskSnapshot(**values, provenance=_provenance("MarketRiskSnapshot", "A10_CALIBRATION_MARKET", values))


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


def load_strategy_pair_inputs(root: Path = ROOT) -> dict:
    s6_profile_path = root / "config/validation_only/q25_s6_v1/risk_profile.json"
    s6_reserve_path = root / "reports/synth/A10_S6_EXIT_FEE_RESERVE_VALIDATION_20261202.json"
    s6_margin_path = root / "reports/synth/A10_S6_MARGIN_STRESS_VALIDATION_20261202.json"
    s9_contract_path = root / "config/validation_only/track9_independent_synthetic_contract_profile.json"
    s9_risk_path = root / "config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json"
    s9_manifest_path = root / "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/manifest.json"
    s9_fee_path = root / "reports/synth/A10_S9_STAGE2_2_FEE_RECONCILIATION_20261202.json"
    s6_profile = json.loads(s6_profile_path.read_text(encoding="utf-8"))
    s6_reserve = json.loads(s6_reserve_path.read_text(encoding="utf-8"))
    s6_margin = json.loads(s6_margin_path.read_text(encoding="utf-8"))
    s9_contract = json.loads(s9_contract_path.read_text(encoding="utf-8"))
    s9_risk = json.loads(s9_risk_path.read_text(encoding="utf-8"))
    s9_manifest = json.loads(s9_manifest_path.read_text(encoding="utf-8"))
    s9_fee = json.loads(s9_fee_path.read_text(encoding="utf-8"))
    s9_dataset_path = s9_manifest_path.parent / s9_manifest["dataset_file"]
    rows = [json.loads(line) for line in s9_dataset_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert _sha(s9_dataset_path) == s9_manifest["dataset_sha256"]
    assert _sha(s9_contract_path) == s9_manifest["contract_profile_sha256"]
    assert _sha(s9_risk_path) == s9_manifest["risk_profile_sha256"]
    assert s9_fee["inputs"]["dataset_sha256"] == _sha(s9_dataset_path)
    assert s9_fee["inputs"]["contract_profile_sha256"] == _sha(s9_contract_path)
    assert s9_fee["inputs"]["risk_profile_sha256"] == _sha(s9_risk_path)

    s6_example = next(item for item in s6_reserve["examples"] if item["case"] == "1.15P + 1.26P pair")
    s6_limits = s6_profile["profiles"][S6_STRATEGY]
    s6_margin_floor = next(item for item in s6_margin["cases"] if item["hypothetical_additional_margin_rate_of_gross_premium"] == "0")
    s6_values = {
        "stress_loss_per_contract_krw": int(s6_example["max_loss_reserve_krw"]),
        "premium_per_contract_krw": int(s6_example["gross_premium_krw"]),
        # Fully funded premium + fee reserve proxy; not a broker margin quote.
        "margin_per_contract_krw": int(Decimal(str(s6_margin_floor["premium_and_fee_funding_floor_krw"]))),
    }
    assert s6_values["stress_loss_per_contract_krw"] == int(s6_example["gross_premium_krw"] + s6_example["entry_fee_reserve_krw"] + s6_example["exit_fee_reserve_krw"])
    assert s6_values["stress_loss_per_contract_krw"] <= int(s6_limits["max_loss_krw"])
    assert s6_values["premium_per_contract_krw"] <= int(s6_limits["max_gross_premium_outlay_krw"])

    entry_rows = [row["tick"] for row in rows if row["tick"]["timestamp"].startswith("2026-11-06")]
    put = next(item for item in entry_rows if item["option_type"] == "PUT")
    call = next(item for item in entry_rows if item["option_type"] == "CALL")
    multiplier = int(Decimal(str(s9_contract["contract_multiplier"])))
    s9_gross = int((Decimal(str(put["ask_price"])) + Decimal(str(call["ask_price"]))) * multiplier)
    fee_per_fill = int(Decimal(str(s9_fee["fee_assumption"]["amount_krw"])))
    entry_fee = 2 * fee_per_fill
    exit_fee_reserve = 2 * fee_per_fill
    s9_values = {
        "stress_loss_per_contract_krw": s9_gross + entry_fee + exit_fee_reserve,
        "premium_per_contract_krw": s9_gross,
        # Full premium + synthetic fee funding floor; not broker margin.
        "margin_per_contract_krw": s9_gross + entry_fee + exit_fee_reserve,
    }
    assert s9_values["stress_loss_per_contract_krw"] <= int(s9_risk["limits"]["max_loss_krw"])
    assert s9_values["premium_per_contract_krw"] <= int(s9_risk["limits"]["max_gross_premium_krw"])
    assert s9_fee["fee_assumption"]["type"] == "FIXED_SYNTHETIC_PER_EXECUTION_FILL"

    return {
        S6_STRATEGY: {
            "values": s6_values,
            "gross_premium_krw": int(s6_example["gross_premium_krw"]),
            "entry_fee_reserve_krw": int(s6_example["entry_fee_reserve_krw"]),
            "exit_fee_reserve_krw": int(s6_example["exit_fee_reserve_krw"]),
            "max_loss_reserve_krw": int(s6_example["max_loss_reserve_krw"]),
            "validation_premium_cap_krw": int(s6_limits["max_gross_premium_outlay_krw"]),
            "validation_max_loss_cap_krw": int(s6_limits["max_loss_krw"]),
            "funding_proxy_semantics": "GROSS_PREMIUM_PLUS_ENTRY_AND_CONSERVATIVE_EXIT_FEE_RESERVE_NOT_BROKER_MARGIN",
            "provenance": "SYNTHETIC_S6_PREMIUM_AND_PUBLIC_BRANCH_FEE_REFERENCE",
        },
        S9_STRATEGY: {
            "values": s9_values,
            "put_entry_ask_points": str(put["ask_price"]),
            "call_entry_ask_points": str(call["ask_price"]),
            "synthetic_multiplier": multiplier,
            "gross_premium_krw": s9_gross,
            "entry_fee_reserve_krw": entry_fee,
            "exit_fee_reserve_krw": exit_fee_reserve,
            "max_loss_reserve_krw": s9_values["stress_loss_per_contract_krw"],
            "validation_premium_cap_krw": int(s9_risk["limits"]["max_gross_premium_krw"]),
            "validation_max_loss_cap_krw": int(s9_risk["limits"]["max_loss_krw"]),
            "funding_proxy_semantics": "GROSS_PREMIUM_PLUS_SYNTHETIC_ENTRY_AND_EXIT_FEE_RESERVE_NOT_BROKER_MARGIN",
            "provenance": "DERIVED_S9_SCENARIO_PLUS_SYNTHETIC_125_KRW_PER_FILL_FEE_FIXTURE",
            "fee_profile_reconciliation": "S9 risk_profile declares a separate zero-fee synthetic assumption; this scenario uses the independently recorded 125 KRW/fill fee-plumbing fixture as a conservative sensitivity, not as a replacement profile value.",
        },
    }


def _contract(strategy_id: str, values: dict) -> ContractRiskInput:
    return ContractRiskInput(
        **values,
        provenance=_provenance("ContractRiskInput", f"A10_STRATEGY_PAIR:{strategy_id}", values),
    )


def _serialize(result) -> dict:
    values = asdict(result)
    return {
        key: [str(item) for item in value] if key == "reason_codes" else str(value) if isinstance(value, Decimal) else value
        for key, value in values.items()
    }


def build_evidence(root: Path = ROOT) -> dict:
    inputs = load_strategy_pair_inputs(root)
    account = _account()
    market = _market()
    policy = _policy()
    results = {}
    for strategy_id, data in inputs.items():
        results[strategy_id] = _serialize(evaluate_dynamic_risk(
            strategy_id=strategy_id,
            account=account,
            market=market,
            contract=_contract(strategy_id, data["values"]),
            policy=policy,
        ))
    s6_loss = inputs[S6_STRATEGY]["max_loss_reserve_krw"]
    sequential_s9 = _serialize(evaluate_dynamic_risk(
        strategy_id=S9_STRATEGY,
        account=_account(
            daily_realized_loss_krw=20_000,
            open_risk_total_krw=s6_loss,
            open_risk_by_strategy_krw={S6_STRATEGY: s6_loss},
            open_position_count=1,
            active_strategy_id=S6_STRATEGY,
        ),
        market=market,
        contract=_contract(S9_STRATEGY, inputs[S9_STRATEGY]["values"]),
        policy=policy,
    ))
    s9_after_s6_flat = _serialize(evaluate_dynamic_risk(
        strategy_id=S9_STRATEGY,
        account=_account(daily_realized_loss_krw=20_000),
        market=market,
        contract=_contract(S9_STRATEGY, inputs[S9_STRATEGY]["values"]),
        policy=policy,
    ))
    stress = {}
    for strategy_id, data in inputs.items():
        stress[strategy_id] = _serialize(evaluate_dynamic_risk(
            strategy_id=strategy_id,
            account=account,
            market=_market(current_volatility=Decimal(40)),
            contract=_contract(strategy_id, data["values"]),
            policy=policy,
        ))
    unset = _policy(daily_loss_limit_krw=None, base_risk_fraction=None)
    policy_unset = {
        strategy_id: _serialize(evaluate_dynamic_risk(
            strategy_id=strategy_id,
            account=account,
            market=market,
            contract=_contract(strategy_id, data["values"]),
            policy=unset,
        ))
        for strategy_id, data in inputs.items()
    }
    break_even = {
        strategy_id: {
            "minimum_base_daily_risk_budget_krw": int((Decimal(data["max_loss_reserve_krw"]) / Decimal("0.50")).to_integral_value(rounding="ROUND_CEILING")),
            "current_synthetic_daily_loss_limit_krw": policy.daily_loss_limit_krw,
            "current_synthetic_strategy_budget_krw": 100_000,
            "strategy_pair_stress_loss_krw": data["max_loss_reserve_krw"],
            "capacity_under_current_policy": False,
            "interpretation": "ARITHMETIC_BREAK_EVEN_ONLY_NOT_A_RECOMMENDED_OR_APPROVED_RISK_LIMIT",
        }
        for strategy_id, data in inputs.items()
    }
    paths = [
        "config/validation_only/q25_s6_v1/risk_profile.json",
        "reports/synth/A10_S6_EXIT_FEE_RESERVE_VALIDATION_20261202.json",
        "reports/synth/A10_S6_MARGIN_STRESS_VALIDATION_20261202.json",
        "config/validation_only/track9_independent_synthetic_contract_profile.json",
        "config/validation_only/q25_s9_independent_overnight_20261108/risk_profile.json",
        "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/manifest.json",
        "data/derived_scenario/q25_s9_independent_overnight_stop_loss_20261108/20261106.jsonl",
        "reports/synth/A10_S9_STAGE2_2_FEE_RECONCILIATION_20261202.json",
        "reports/synth/A10_S6_S9_DYNAMIC_RISK_SCENARIO_VALIDATION_20261204.json",
    ]
    source_hashes = {path: _sha(root / path) for path in paths}
    source_hashes["verification/run_a10_s6_s9_strategy_risk_profile_calibration_20261204.py"] = _sha(Path(__file__))
    source_hashes["tests/environments/high_speed/test_a10_s6_s9_strategy_risk_profile_calibration.py"] = _sha(
        root / "tests/environments/high_speed/test_a10_s6_s9_strategy_risk_profile_calibration.py"
    )
    return {
        "schema_version": "a10-s6-s9-strategy-risk-profile-calibration-v1",
        "task": "A10_S6_S9_STRATEGY_RISK_PROFILE_CALIBRATION_20261204",
        "verdict": "VALIDATION_ONLY_STRATEGY_PROFILE_CALIBRATION_PASS_NO_PAIR_CAPACITY_UNDER_SYNTHETIC_POLICY",
        "scope": {
            "strategy_order": ["S6", "S9"],
            "sequential_only": True,
            "risk_unit": "one PUT + one CALL pair, one contract per leg",
            "runtime_integration": False,
            "order_submission_enabled": False,
            "live_or_real_vts_enabled": False,
        },
        "policy": {
            "daily_loss_limit_krw": 200_000,
            "base_risk_fraction": "0.02",
            "strategy_allocation_weight": "0.50",
            "equity_krw": 10_000_000,
            "available_cash_krw": 2_000_000,
            "available_margin_krw": 2_000_000,
            "max_margin_utilization_ratio": "0.50",
            "max_contracts_per_order": 1,
            "status": "SYNTHETIC_SENSITIVITY_NOT_USER_APPROVED_ACCOUNT_POLICY",
        },
        "strategy_pair_inputs": inputs,
        "results": {
            "baseline": results,
            "S9_after_S6_flat_with_synthetic_20000_loss_sensitivity": s9_after_s6_flat,
            "S9_while_S6_open": sequential_s9,
            "twofold_volatility": stress,
            "approved_account_policy_missing": policy_unset,
        },
        "break_even_sensitivity": break_even,
        "reconciliation": {
            "No2000_generic_fixture": {
                "stress_loss_krw": 60_000,
                "premium_krw": 100_000,
                "margin_krw": 50_000,
                "classification": "GENERIC_ENGINE_SMOKE_TEST_ONLY_NOT_STRATEGY_CALIBRATED",
            },
            "S6": "Uses preserved S6 premium + public-reference entry/exit fee reserve example; 0% additional margin funding floor is a synthetic premium+fee cash proxy only.",
            "S9": "Uses preserved S9 scenario entry asks and synthetic multiplier plus separate 125 KRW/fill fee plumbing fixture; profile's zero-fee assumption remains unchanged and is disclosed as a separate profile.",
        },
        "source_sha256": source_hashes,
        "limitations": [
            "S6 premium, multiplier and public-branch fee estimate are validation-only inputs, not the user's account tier or official current broker fee.",
            "S9 multiplier, option prices, calendar and 125 KRW/fill fee are synthetic; no official identity, quotes or execution are established.",
            "Funding proxy is fully funded premium plus fee reserve, not official broker margin. No actual margin is inferred.",
            "Both strategies have zero pair capacity under the illustrative 200,000 KRW daily loss cap and 50% strategy allocation because their pair loss reserves exceed the 100,000 KRW strategy budget.",
            "The break-even budget figures are arithmetic sensitivities, not risk recommendations or approved account settings.",
            "No runtime adapter, production runtime, KIS API, REAL_VTS, real account or order/provider API was invoked.",
        ],
        "safety": {
            "approved_account_policy": False,
            "production_runtime_eligible": False,
            "kis_api_allowed": False,
            "real_vts_allowed": False,
            "real_account_allowed": False,
            "order_submission_enabled": False,
            "final_readiness": "NOT_READY_FOR_LIVE",
        },
    }


def main() -> None:
    payload = build_evidence()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    digest = _sha(OUTPUT)
    OUTPUT.with_suffix(OUTPUT.suffix + ".sha256").write_text(f"{digest}  {OUTPUT.name}\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "verdict": payload["verdict"], "sha256": digest}, ensure_ascii=False))


if __name__ == "__main__":
    main()
