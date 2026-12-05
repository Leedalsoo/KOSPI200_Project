"""Validation-only dynamic option risk sizing; never connected to order submission."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, fields
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, InvalidOperation

_ALLOWED_SOURCE_KINDS = {
    "PRESERVED_SOURCE",
    "DERIVED_VALIDATION",
    "SYNTHETIC_SUPPLEMENT",
}


def _decimal(value: object, field: str, *, allow_zero: bool = False) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError(f"{field}_DECIMAL_REQUIRED")
    try:
        parsed = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field}_DECIMAL_INVALID") from exc
    if not parsed.is_finite() or (parsed < 0 if allow_zero else parsed <= 0):
        raise ValueError(f"{field}_DECIMAL_OUT_OF_RANGE")
    return parsed


def _integer(value: object, field: str, *, allow_zero: bool = False) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field}_INTEGER_REQUIRED")
    if value < 0 if allow_zero else value <= 0:
        raise ValueError(f"{field}_INTEGER_OUT_OF_RANGE")
    return value


def _floor(value: Decimal) -> int:
    return int(value.to_integral_value(rounding=ROUND_FLOOR))


def _ceil(value: Decimal) -> int:
    return int(value.to_integral_value(rounding=ROUND_CEILING))


@dataclass(frozen=True)
class DataProvenance:
    source_kind: str
    source_ref: str
    sha256: str


def _json_safe(value: object) -> object:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, (tuple, list)):
        return [_json_safe(item) for item in value]
    return value


def _snapshot_content_sha256(snapshot: object) -> str:
    payload = {
        item.name: getattr(snapshot, item.name)
        for item in fields(snapshot)
        if item.name != "provenance" and not (item.name == "weekly_realized_loss_krw" and getattr(snapshot, item.name) == 0)
    }
    canonical = json.dumps(
        {"type": type(snapshot).__name__, "values": _json_safe(payload)},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _validate_provenance(
    value: DataProvenance,
    snapshot: object,
    *,
    synthetic_only: bool = False,
) -> None:
    if not isinstance(value, DataProvenance):
        raise TypeError("RISK_DATA_PROVENANCE_REQUIRED")
    if value.source_kind not in _ALLOWED_SOURCE_KINDS:
        raise ValueError("RISK_DATA_PROVENANCE_SOURCE_KIND_INVALID")
    if synthetic_only and value.source_kind != "SYNTHETIC_SUPPLEMENT":
        raise ValueError("RISK_FALLBACK_MUST_BE_SYNTHETIC")
    if not value.source_ref or not value.source_ref.strip():
        raise ValueError("RISK_DATA_PROVENANCE_SOURCE_REF_REQUIRED")
    if not isinstance(value.sha256, str) or re.fullmatch(r"[0-9a-fA-F]{64}", value.sha256) is None:
        raise ValueError("RISK_DATA_PROVENANCE_SHA256_INVALID")
    if value.sha256.lower() != _snapshot_content_sha256(snapshot):
        raise ValueError("RISK_DATA_PROVENANCE_CONTENT_HASH_MISMATCH")


@dataclass(frozen=True)
class AccountRiskSnapshot:
    equity_krw: int
    peak_equity_krw: int
    daily_realized_loss_krw: int
    open_risk_total_krw: int
    open_risk_by_strategy_krw: Mapping[str, int]
    available_cash_krw: int
    available_margin_krw: int
    open_position_count: int
    active_strategy_id: str | None
    observed_age_seconds: int
    provenance: DataProvenance
    weekly_realized_loss_krw: int = 0


@dataclass(frozen=True)
class MarketRiskSnapshot:
    current_volatility: Decimal
    spread_ratio: Decimal
    available_depth_contracts: int
    days_to_expiry: int
    quote_age_seconds: int
    provenance: DataProvenance


@dataclass(frozen=True)
class ContractRiskInput:
    stress_loss_per_contract_krw: int
    premium_per_contract_krw: int
    margin_per_contract_krw: int
    provenance: DataProvenance


@dataclass(frozen=True)
class DynamicRiskPolicy:
    daily_loss_limit_krw: int | None
    base_risk_fraction: Decimal | None
    strategy_allocation_weight: Decimal
    baseline_volatility: Decimal
    max_spread_ratio: Decimal
    required_depth_contracts: int
    minimum_days_to_expiry: int
    max_quote_age_seconds: int
    max_account_age_seconds: int
    max_margin_utilization_ratio: Decimal
    max_drawdown_ratio: Decimal
    max_contracts_per_order: int = 1
    validation_only: bool = True
    runtime_eligible: bool = False
    allow_live_orders: bool = False
    per_trade_risk_ratio: Decimal | None = None
    daily_loss_limit_ratio: Decimal | None = None
    weekly_loss_limit_ratio: Decimal | None = None
    max_concurrent_risk_ratio: Decimal | None = None

    def __post_init__(self) -> None:
        if self.validation_only is not True or self.runtime_eligible is not False or self.allow_live_orders is not False:
            raise ValueError("DYNAMIC_RISK_VALIDATION_ONLY_REQUIRED")
        if self.max_contracts_per_order != 1:
            raise ValueError("DYNAMIC_RISK_ONE_CONTRACT_LIMIT_REQUIRED")
        if self.daily_loss_limit_krw is not None:
            _integer(self.daily_loss_limit_krw, "DAILY_LOSS_LIMIT")
        if self.base_risk_fraction is not None:
            fraction = _decimal(self.base_risk_fraction, "BASE_RISK_FRACTION")
            if fraction > 1:
                raise ValueError("BASE_RISK_FRACTION_OUT_OF_RANGE")
            object.__setattr__(self, "base_risk_fraction", fraction)
        object.__setattr__(
            self, "strategy_allocation_weight",
            _decimal(self.strategy_allocation_weight, "STRATEGY_ALLOCATION_WEIGHT"),
        )
        if self.strategy_allocation_weight > 1:
            raise ValueError("STRATEGY_ALLOCATION_WEIGHT_OUT_OF_RANGE")
        object.__setattr__(self, "baseline_volatility", _decimal(self.baseline_volatility, "BASELINE_VOLATILITY"))
        object.__setattr__(self, "max_spread_ratio", _decimal(self.max_spread_ratio, "MAX_SPREAD_RATIO"))
        object.__setattr__(
            self, "max_margin_utilization_ratio",
            _decimal(self.max_margin_utilization_ratio, "MAX_MARGIN_UTILIZATION_RATIO"),
        )
        object.__setattr__(self, "max_drawdown_ratio", _decimal(self.max_drawdown_ratio, "MAX_DRAWDOWN_RATIO"))
        if max(self.max_margin_utilization_ratio, self.max_drawdown_ratio, self.max_spread_ratio) > 1:
            raise ValueError("DYNAMIC_RISK_RATIO_OUT_OF_RANGE")
        ratio_fields = (
            "per_trade_risk_ratio", "daily_loss_limit_ratio",
            "weekly_loss_limit_ratio", "max_concurrent_risk_ratio",
        )
        supplied_ratios = [getattr(self, name) is not None for name in ratio_fields]
        if any(supplied_ratios) and not all(supplied_ratios):
            raise ValueError("A12_ACCOUNT_RISK_RATIOS_MUST_BE_COMPLETE")
        for name in ratio_fields:
            value = getattr(self, name)
            if value is not None:
                parsed = _decimal(value, name.upper())
                if parsed > 1:
                    raise ValueError("A12_ACCOUNT_RISK_RATIO_OUT_OF_RANGE")
                object.__setattr__(self, name, parsed)
        _integer(self.required_depth_contracts, "REQUIRED_DEPTH")
        _integer(self.minimum_days_to_expiry, "MINIMUM_DAYS_TO_EXPIRY")
        _integer(self.max_quote_age_seconds, "MAX_QUOTE_AGE", allow_zero=True)
        _integer(self.max_account_age_seconds, "MAX_ACCOUNT_AGE", allow_zero=True)


@dataclass(frozen=True)
class DynamicRiskResult:
    verdict: str
    reason_codes: tuple[str, ...]
    base_daily_risk_budget_krw: int
    remaining_account_risk_budget_krw: int
    strategy_risk_budget_krw: int
    market_risk_multiplier: Decimal
    account_drawdown_ratio: Decimal
    account_risk_multiplier: Decimal
    adjusted_risk_budget_krw: int
    computed_contracts: int
    estimated_stress_loss_krw: int
    estimated_premium_outlay_krw: int
    estimated_margin_krw: int
    minimum_capital_for_one_contract_krw: int | None
    synthetic_fallback_used: bool
    validation_only: bool = True
    order_submission_enabled: bool = False


def _validate_inputs(
    account: AccountRiskSnapshot,
    market: MarketRiskSnapshot,
    contract: ContractRiskInput,
) -> None:
    _validate_provenance(account.provenance, account)
    _validate_provenance(market.provenance, market)
    _validate_provenance(contract.provenance, contract)
    for name in (
        "equity_krw", "peak_equity_krw", "daily_realized_loss_krw",
        "weekly_realized_loss_krw", "open_risk_total_krw", "available_cash_krw", "available_margin_krw",
    ):
        _integer(getattr(account, name), name.upper(), allow_zero=name not in {"equity_krw", "peak_equity_krw"})
    _integer(account.open_position_count, "OPEN_POSITION_COUNT", allow_zero=True)
    _integer(account.observed_age_seconds, "ACCOUNT_AGE", allow_zero=True)
    if account.open_risk_by_strategy_krw is None:
        raise ValueError("OPEN_RISK_BY_STRATEGY_REQUIRED")
    for key, value in account.open_risk_by_strategy_krw.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("OPEN_RISK_STRATEGY_KEY_INVALID")
        _integer(value, "STRATEGY_OPEN_RISK", allow_zero=True)
    if sum(account.open_risk_by_strategy_krw.values()) > account.open_risk_total_krw:
        raise ValueError("OPEN_RISK_TOTAL_BELOW_STRATEGY_SUM")
    _integer(contract.stress_loss_per_contract_krw, "CONTRACT_STRESS_LOSS")
    _integer(contract.premium_per_contract_krw, "CONTRACT_PREMIUM")
    _integer(contract.margin_per_contract_krw, "CONTRACT_MARGIN")
    _decimal(market.current_volatility, "CURRENT_VOLATILITY")
    _decimal(market.spread_ratio, "SPREAD_RATIO", allow_zero=True)
    _integer(market.available_depth_contracts, "AVAILABLE_DEPTH", allow_zero=True)
    _integer(market.days_to_expiry, "DAYS_TO_EXPIRY", allow_zero=True)
    _integer(market.quote_age_seconds, "QUOTE_AGE", allow_zero=True)


def _result(
    verdict: str,
    reasons: tuple[str, ...],
    *,
    fallback: bool = False,
    base: int = 0,
    remaining: int = 0,
    strategy_budget: int = 0,
    market_factor: Decimal = Decimal(0),
    drawdown: Decimal = Decimal(0),
    account_factor: Decimal = Decimal(0),
    adjusted: int = 0,
    quantity: int = 0,
    contract: ContractRiskInput | None = None,
    minimum_capital: int | None = None,
) -> DynamicRiskResult:
    return DynamicRiskResult(
        verdict=verdict,
        reason_codes=reasons,
        base_daily_risk_budget_krw=base,
        remaining_account_risk_budget_krw=remaining,
        strategy_risk_budget_krw=strategy_budget,
        market_risk_multiplier=market_factor,
        account_drawdown_ratio=drawdown,
        account_risk_multiplier=account_factor,
        adjusted_risk_budget_krw=adjusted,
        computed_contracts=quantity,
        estimated_stress_loss_krw=quantity * contract.stress_loss_per_contract_krw if contract else 0,
        estimated_premium_outlay_krw=quantity * contract.premium_per_contract_krw if contract else 0,
        estimated_margin_krw=quantity * contract.margin_per_contract_krw if contract else 0,
        minimum_capital_for_one_contract_krw=minimum_capital,
        synthetic_fallback_used=fallback,
    )


def evaluate_dynamic_risk(
    *,
    strategy_id: str,
    account: AccountRiskSnapshot | None,
    market: MarketRiskSnapshot | None,
    contract: ContractRiskInput | None,
    policy: DynamicRiskPolicy,
    synthetic_fallback_account: AccountRiskSnapshot | None = None,
    synthetic_fallback_market: MarketRiskSnapshot | None = None,
    synthetic_fallback_contract: ContractRiskInput | None = None,
) -> DynamicRiskResult:
    """Calculate validation-only contract capacity from explicit risk inputs.

    The function never emits an order or approval token. All policy numbers are
    explicit inputs; missing account limits are not inferred from capital.
    """
    if not strategy_id or not strategy_id.strip():
        raise ValueError("STRATEGY_ID_REQUIRED")
    fallback_used = False
    market_fallback_used = False
    ratio_mode = policy.per_trade_risk_ratio is not None
    legacy_policy_unset = policy.daily_loss_limit_krw is None or policy.base_risk_fraction is None
    if not ratio_mode and legacy_policy_unset:
        return _result("VALIDATION_ONLY_POLICY_UNSET", ("APPROVED_ACCOUNT_RISK_POLICY_REQUIRED",), contract=contract)
    if account is None:
        if synthetic_fallback_account is None:
            return _result("VALIDATION_ONLY_INPUT_INCOMPLETE", ("ACCOUNT_SNAPSHOT_MISSING",), contract=contract)
        account = synthetic_fallback_account
        _validate_provenance(account.provenance, account, synthetic_only=True)
        if account.observed_age_seconds > policy.max_account_age_seconds:
            return _result(
                "VALIDATION_ONLY_INPUT_INCOMPLETE",
                ("SYNTHETIC_ACCOUNT_FALLBACK_STALE",),
            )
        fallback_used = True
    else:
        _validate_provenance(account.provenance, account)
        if account.observed_age_seconds > policy.max_account_age_seconds:
            if synthetic_fallback_account is None:
                return _result("VALIDATION_ONLY_INPUT_INCOMPLETE", ("ACCOUNT_SNAPSHOT_STALE",), contract=contract)
            _validate_provenance(synthetic_fallback_account.provenance, synthetic_fallback_account, synthetic_only=True)
            if synthetic_fallback_account.observed_age_seconds > policy.max_account_age_seconds:
                return _result(
                    "VALIDATION_ONLY_INPUT_INCOMPLETE",
                    ("SYNTHETIC_ACCOUNT_FALLBACK_STALE",),
                )
            account = synthetic_fallback_account
            fallback_used = True
    if contract is None:
        if synthetic_fallback_contract is None:
            return _result("VALIDATION_ONLY_INPUT_INCOMPLETE", ("CONTRACT_RISK_INPUT_MISSING",), fallback=fallback_used)
        contract = synthetic_fallback_contract
        _validate_provenance(contract.provenance, contract, synthetic_only=True)
        fallback_used = True
    else:
        _validate_provenance(contract.provenance, contract)
    if market is None:
        if synthetic_fallback_market is None:
            return _result("VALIDATION_ONLY_INPUT_INCOMPLETE", ("MARKET_DATA_MISSING",), fallback=fallback_used, contract=contract)
        market = synthetic_fallback_market
        _validate_provenance(market.provenance, market, synthetic_only=True)
        if market.quote_age_seconds > policy.max_quote_age_seconds:
            return _result(
                "VALIDATION_ONLY_INPUT_INCOMPLETE",
                ("SYNTHETIC_MARKET_FALLBACK_STALE",),
                fallback=fallback_used,
                contract=contract,
            )
        fallback_used = True
        market_fallback_used = True
    else:
        _validate_provenance(market.provenance, market)
        if market.quote_age_seconds > policy.max_quote_age_seconds:
            if synthetic_fallback_market is None:
                return _result("VALIDATION_ONLY_INPUT_INCOMPLETE", ("MARKET_QUOTE_STALE",), fallback=fallback_used, contract=contract)
            _validate_provenance(synthetic_fallback_market.provenance, synthetic_fallback_market, synthetic_only=True)
            if synthetic_fallback_market.quote_age_seconds > policy.max_quote_age_seconds:
                return _result(
                    "VALIDATION_ONLY_INPUT_INCOMPLETE",
                    ("SYNTHETIC_MARKET_FALLBACK_STALE",),
                    fallback=fallback_used,
                    contract=contract,
                )
            market = synthetic_fallback_market
            fallback_used = True
            market_fallback_used = True
    _validate_inputs(account, market, contract)
    if market_fallback_used:
        _validate_provenance(market.provenance, market, synthetic_only=True)

    if account.open_position_count > 0 or account.open_risk_total_krw > 0 or account.active_strategy_id is not None:
        return _result(
            "VALIDATION_ONLY_SEQUENTIAL_GUARD",
            ("SEQUENTIAL_ONE_STRATEGY_ONE_CONTRACT_POLICY",),
            fallback=fallback_used,
            contract=contract,
        )

    if ratio_mode:
        daily_limit = _floor(Decimal(account.equity_krw) * policy.daily_loss_limit_ratio)
        weekly_limit = _floor(Decimal(account.equity_krw) * policy.weekly_loss_limit_ratio)
        concurrent_limit = _floor(Decimal(account.equity_krw) * policy.max_concurrent_risk_ratio)
        per_trade_limit = _floor(Decimal(account.equity_krw) * policy.per_trade_risk_ratio)
        remaining_daily = max(0, daily_limit - account.daily_realized_loss_krw - account.open_risk_total_krw)
        remaining_weekly = max(0, weekly_limit - account.weekly_realized_loss_krw - account.open_risk_total_krw)
        remaining_concurrent = max(0, concurrent_limit - account.open_risk_total_krw)
        base_budget = min(per_trade_limit, daily_limit, weekly_limit, concurrent_limit)
        remaining_account = min(remaining_daily, remaining_weekly, remaining_concurrent)
    else:
        daily_limit = policy.daily_loss_limit_krw
        weekly_limit = None
        concurrent_limit = None
        per_trade_limit = None
        base_budget = min(
            policy.daily_loss_limit_krw,
            _floor(Decimal(account.equity_krw) * policy.base_risk_fraction),
        )
        remaining_account = max(0, base_budget - account.daily_realized_loss_krw - account.open_risk_total_krw)
    strategy_allocation = _floor(Decimal(base_budget) * policy.strategy_allocation_weight)
    strategy_realized_loss = (
        0 if ratio_mode
        else _floor(Decimal(account.daily_realized_loss_krw) * policy.strategy_allocation_weight)
    )
    strategy_open_risk = account.open_risk_by_strategy_krw.get(strategy_id, 0)
    strategy_budget = max(0, strategy_allocation - strategy_realized_loss - strategy_open_risk)
    available_risk = min(remaining_account, strategy_budget)

    drawdown = max(
        Decimal(0),
        (Decimal(account.peak_equity_krw) - Decimal(account.equity_krw)) / Decimal(account.peak_equity_krw),
    )
    account_factor = max(
        Decimal(0),
        Decimal(1) - drawdown / policy.max_drawdown_ratio,
    )

    volatility_factor = min(Decimal(1), policy.baseline_volatility / market.current_volatility)
    spread_factor = Decimal(1) if market.spread_ratio == 0 else min(
        Decimal(1), policy.max_spread_ratio / market.spread_ratio
    )
    depth_factor = min(
        Decimal(1),
        Decimal(market.available_depth_contracts) / Decimal(policy.required_depth_contracts),
    )
    expiry_factor = min(
        Decimal(1),
        Decimal(market.days_to_expiry) / Decimal(policy.minimum_days_to_expiry),
    )
    market_factor = volatility_factor * spread_factor * depth_factor * expiry_factor
    adjusted_budget = _floor(Decimal(available_risk) * account_factor * market_factor)

    risk_capacity = adjusted_budget // contract.stress_loss_per_contract_krw
    premium_capacity = account.available_cash_krw // contract.premium_per_contract_krw
    margin_limit = _floor(
        Decimal(account.available_margin_krw) * policy.max_margin_utilization_ratio
    )
    margin_capacity = margin_limit // contract.margin_per_contract_krw
    liquidity_capacity = market.available_depth_contracts
    quantity = min(
        policy.max_contracts_per_order,
        risk_capacity,
        premium_capacity,
        margin_capacity,
        liquidity_capacity,
    )

    minimum_capital: int | None = None
    effective_risk_multiplier = account_factor * market_factor
    if effective_risk_multiplier > 0:
        required_pre_adjustment_risk = (
            Decimal(contract.stress_loss_per_contract_krw) / effective_risk_multiplier
        )
        strategy_base_required = (
            required_pre_adjustment_risk + Decimal(strategy_realized_loss + strategy_open_risk)
        ) / policy.strategy_allocation_weight
        account_base_required = (
            required_pre_adjustment_risk
            + Decimal(account.daily_realized_loss_krw + account.open_risk_total_krw)
        )
        required_base_budget = _ceil(max(strategy_base_required, account_base_required))
        if required_base_budget <= daily_limit:
            risk_capital = _ceil(
                Decimal(required_base_budget) / (policy.per_trade_risk_ratio if ratio_mode else policy.base_risk_fraction)
            )
            margin_capital = _ceil(
                Decimal(contract.margin_per_contract_krw) / policy.max_margin_utilization_ratio
            )
            minimum_capital = max(risk_capital, contract.premium_per_contract_krw, margin_capital)

    reasons: list[str] = []
    if risk_capacity == 0:
        reasons.append("RISK_BUDGET_CAPACITY")
    if premium_capacity == 0:
        reasons.append("PREMIUM_CAPACITY")
    if margin_capacity == 0:
        reasons.append("MARGIN_CAPACITY")
    if liquidity_capacity == 0:
        reasons.append("LIQUIDITY_CAPACITY")
    if account_factor == 0:
        reasons.append("ACCOUNT_DRAWDOWN_LIMIT")
    if ratio_mode and remaining_daily < per_trade_limit:
        reasons.append("DAILY_LOSS_LIMIT")
    if ratio_mode and remaining_weekly < per_trade_limit:
        reasons.append("WEEKLY_LOSS_LIMIT")
    if ratio_mode and remaining_concurrent == 0:
        reasons.append("MAX_CONCURRENT_RISK_LIMIT")
    if market_factor == 0:
        reasons.append("MARKET_RISK_LIMIT")
    verdict = "VALIDATION_ONLY_ALLOW" if quantity > 0 else "VALIDATION_ONLY_NO_CAPACITY"
    if quantity > 0:
        reasons.append("VALIDATION_ONLY_SIZING_RESULT")
    return _result(
        verdict,
        tuple(reasons),
        fallback=fallback_used,
        base=base_budget,
        remaining=remaining_account,
        strategy_budget=strategy_budget,
        market_factor=market_factor,
        drawdown=drawdown,
        account_factor=account_factor,
        adjusted=adjusted_budget,
        quantity=quantity,
        contract=contract,
        minimum_capital=minimum_capital,
    )
