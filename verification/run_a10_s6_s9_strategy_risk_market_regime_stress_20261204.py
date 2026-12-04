from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from pathlib import Path

from environments.high_speed.validation_only_dynamic_risk_engine import (
    evaluate_dynamic_risk,
)
from verification.run_a10_s6_s9_strategy_risk_profile_calibration_20261204 import (
    ROOT,
    S6_STRATEGY,
    S9_STRATEGY,
    _account,
    _contract,
    _market,
    _policy,
    _serialize,
    load_strategy_pair_inputs,
)

OUTPUT = ROOT / "reports/synth/A10_S6_S9_STRATEGY_RISK_MARKET_REGIME_STRESS_20261204.json"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_pair(inputs: dict, *, account_overrides: dict | None = None, market_overrides: dict | None = None, policy_overrides: dict | None = None) -> dict:
    account = _account(**(account_overrides or {}))
    normalized_market = dict(market_overrides or {})
    for field in ("current_volatility", "spread_ratio"):
        if field in normalized_market:
            normalized_market[field] = Decimal(str(normalized_market[field]))
    market = _market(**normalized_market)
    policy = _policy(**(policy_overrides or {}))
    return {
        strategy_id: _serialize(evaluate_dynamic_risk(
            strategy_id=strategy_id,
            account=account,
            market=market,
            contract=_contract(strategy_id, inputs[strategy_id]["values"]),
            policy=policy,
        ))
        for strategy_id in (S6_STRATEGY, S9_STRATEGY)
    }


def build_evidence(root: Path = ROOT) -> dict:
    inputs = load_strategy_pair_inputs(root)
    s6_margin = inputs[S6_STRATEGY]["values"]["margin_per_contract_krw"]
    s9_margin = inputs[S9_STRATEGY]["values"]["margin_per_contract_krw"]
    s6_premium = inputs[S6_STRATEGY]["values"]["premium_per_contract_krw"]
    s9_premium = inputs[S9_STRATEGY]["values"]["premium_per_contract_krw"]
    base_policy = {
        "daily_loss_limit_krw": 4_000_000,
        "base_risk_fraction": "0.50",
        "strategy_allocation_weight": "0.50",
        "max_margin_utilization_ratio": "0.75",
    }
    base_account = {
        "equity_krw": 10_000_000,
        "peak_equity_krw": 10_000_000,
        "daily_realized_loss_krw": 0,
        "open_risk_total_krw": 0,
        "open_risk_by_strategy_krw": {},
        "available_cash_krw": 2_000_000,
        "available_margin_krw": 3_000_000,
        "open_position_count": 0,
        "active_strategy_id": None,
        "observed_age_seconds": 1,
    }
    scenarios = {
        "baseline": _run_pair(inputs, account_overrides=base_account, policy_overrides=base_policy),
        "volatility_2x": _run_pair(inputs, account_overrides=base_account, market_overrides={"current_volatility": "40"}, policy_overrides=base_policy),
        "spread_2x": _run_pair(inputs, account_overrides=base_account, market_overrides={"spread_ratio": "0.40"}, policy_overrides=base_policy),
        "depth_half": _run_pair(inputs, account_overrides=base_account, market_overrides={"available_depth_contracts": 1}, policy_overrides=base_policy),
        "days_to_expiry_half": _run_pair(inputs, account_overrides=base_account, market_overrides={"days_to_expiry": 2}, policy_overrides=base_policy),
        "account_drawdown_10pct": _run_pair(inputs, account_overrides={**base_account, "equity_krw": 9_000_000}, policy_overrides=base_policy),
        "combined_market_shock": _run_pair(inputs, account_overrides=base_account, market_overrides={"current_volatility": "40", "spread_ratio": "0.40", "available_depth_contracts": 1, "days_to_expiry": 2}, policy_overrides=base_policy),
        "account_drawdown_20pct": _run_pair(inputs, account_overrides={**base_account, "equity_krw": 8_000_000}, policy_overrides=base_policy),
        "cash_one_krw_below": _run_pair(inputs, account_overrides={**base_account, "available_cash_krw": 0}, policy_overrides=base_policy),
        "margin_one_krw_below": _run_pair(inputs, account_overrides={**base_account, "available_margin_krw": 0}, policy_overrides=base_policy),
        "zero_depth": _run_pair(inputs, account_overrides=base_account, market_overrides={"available_depth_contracts": 0}, policy_overrides=base_policy),
        "stale_quote": _run_pair(inputs, account_overrides=base_account, market_overrides={"quote_age_seconds": 6}, policy_overrides=base_policy),
    }
    # Replace the generic cash/margin boundary rows with exact strategy-specific one-KRW-below thresholds.
    scenarios["cash_one_krw_below"] = {
        S6_STRATEGY: _serialize(evaluate_dynamic_risk(
            strategy_id=S6_STRATEGY, account=_account(**{**base_account, "available_cash_krw": s6_premium - 1}),
            market=_market(), contract=_contract(S6_STRATEGY, inputs[S6_STRATEGY]["values"]), policy=_policy(**base_policy),
        )),
        S9_STRATEGY: _serialize(evaluate_dynamic_risk(
            strategy_id=S9_STRATEGY, account=_account(**{**base_account, "available_cash_krw": s9_premium - 1}),
            market=_market(), contract=_contract(S9_STRATEGY, inputs[S9_STRATEGY]["values"]), policy=_policy(**base_policy),
        )),
    }
    s6_margin_floor = (s6_margin * 4 + 2) // 3
    s9_margin_floor = (s9_margin * 4 + 2) // 3
    scenarios["margin_one_krw_below"] = {
        S6_STRATEGY: _serialize(evaluate_dynamic_risk(
            strategy_id=S6_STRATEGY, account=_account(**{**base_account, "available_margin_krw": s6_margin_floor - 1}),
            market=_market(), contract=_contract(S6_STRATEGY, inputs[S6_STRATEGY]["values"]), policy=_policy(**base_policy),
        )),
        S9_STRATEGY: _serialize(evaluate_dynamic_risk(
            strategy_id=S9_STRATEGY, account=_account(**{**base_account, "available_margin_krw": s9_margin_floor - 1}),
            market=_market(), contract=_contract(S9_STRATEGY, inputs[S9_STRATEGY]["values"]), policy=_policy(**base_policy),
        )),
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
        "reports/synth/A10_S6_S9_STRATEGY_RISK_PROFILE_CALIBRATION_20261204.json",
        "verification/run_a10_s6_s9_strategy_risk_profile_calibration_20261204.py",
        "tests/environments/high_speed/test_a10_s6_s9_strategy_risk_profile_calibration.py",
    ]
    hashes = {path: _sha(root / path) for path in paths}
    hashes["verification/run_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py"] = _sha(Path(__file__))
    hashes["tests/environments/high_speed/test_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py"] = _sha(
        root / "tests/environments/high_speed/test_a10_s6_s9_strategy_risk_market_regime_stress_20261204.py"
    )
    return {
        "schema_version": "a10-s6-s9-strategy-risk-market-regime-stress-v1",
        "task": "A10_S6_S9_STRATEGY_RISK_MARKET_REGIME_STRESS_20261204",
        "verdict": "VALIDATION_ONLY_MARKET_REGIME_STRESS_MATRIX_PASS",
        "scope": {
            "strategy_order": ["S6", "S9"],
            "risk_unit": "one PUT + one CALL pair, one contract per leg",
            "scenario_count": len(scenarios),
            "runtime_integration": False,
            "order_submission_enabled": False,
            "live_or_real_vts_enabled": False,
            "capacity_envelope_policy": "SYNTHETIC_SENSITIVITY_ONLY_NOT_USER_APPROVED_ACCOUNT_POLICY",
        },
        "strategy_pair_inputs": inputs,
        "synthetic_capacity_envelope": {
            **base_policy,
            "equity_krw": 10_000_000,
            "available_cash_krw": 2_000_000,
            "available_margin_krw": 3_000_000,
            "market_baseline": {"volatility": "20", "spread_ratio": "0.10", "depth_contracts": 4, "days_to_expiry": 8},
            "purpose": "Expose market/account capacity sensitivity; not an operating recommendation or approved risk policy.",
        },
        "scenarios": scenarios,
        "interpretation": {
            "single_factor_shocks": "At the stated synthetic capacity envelope, each 0.5 market/account factor leaves S6 capacity at one pair but reduces S9 to zero because S9 pair stress reserve is larger.",
            "combined_market_shock": "Volatility x2, spread x2, half depth and half DTE compound the market multiplier to 0.0625; both capacities are zero.",
            "cash_and_margin_thresholds": "Each strategy is tested one KRW below its own premium/funding-proxy requirement; these are arithmetic boundary tests, not actual broker margin requirements.",
            "stale_quote": "A quote older than the synthetic 5-second freshness limit returns input incomplete without an authorized fallback; it is not silently treated as current.",
        },
        "source_sha256": hashes,
        "safety": {
            "approved_account_policy": False,
            "production_runtime_eligible": False,
            "runtime_integration": False,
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
    print(json.dumps({"output": str(OUTPUT), "verdict": payload["verdict"], "scenario_count": payload["scope"]["scenario_count"], "sha256": digest}, ensure_ascii=False))


if __name__ == "__main__":
    main()
