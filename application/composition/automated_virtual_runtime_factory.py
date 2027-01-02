"""Authoritative composition for automated Virtual strategy execution."""
from __future__ import annotations

import json
import hashlib as _hashlib
import logging
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from application.composition.authoritative_option_quote_freshness_provider import (
    AuthoritativeOptionQuoteFreshnessProvider,
)
from application.composition.validation_only_s4_freshness_provider import (
    S4ValidationOnlyFreshnessProvider,
)
from application.composition.automated_virtual_trading_loop import (
    AutomatedVirtualTradingLoop,
)
from application.composition.execution_multi_leg_resolver_registry import (
    ExecutionMultiLegResolverRegistry,
    NoExecutionPlanRequired,
)
from application.composition.futures_identity_source import KisFuturesIdentitySource
from application.composition.futures_target_configuration import (
    FuturesTargetConfiguration,
)
from application.composition.market_calendar_hub import MarketCalendarHub
from application.composition.option_expiry_source import KisOptionMasterExpirySource
from application.composition.standard_runtime_input_provider import (
    StandardRuntimeInputProvider,
)
from application.composition.validation_only_s4_runtime_position_source import (
    ValidationOnlyS4RuntimePositionSource,
)
from application.composition.validation_only_s4_option_lifecycle import (
    build_s4_long_straddle_entry_plan,
    build_s4_terminal_exit_plan,
)
from application.composition.track2_execution_plan_adapter import (
    Track2ExecutionPlanAdapter,
)
from application.composition.track2_terminal_close_executor import execute_with_fresh_track2_close_marks
from application.composition.track2_option_contract_source import (
    Track2OptionContractSource,
)
from application.composition.track2_u16_runtime_coordinator import (
    ValidationOnlyU16RuntimeCoordinator,
)
from application.composition.track2_u16_virtual_bridge_ports import (
    ValidationOnlyU16VirtualBridgePorts,
)
from application.composition.track3_hedge_identity_source import (
    Track3HedgeIdentitySource,
)
from application.composition.track3_multi_leg_execution_plan_adapter import (
    Track3MultiLegExecutionPlanAdapter,
)
from application.composition.track6_option_contract_source import (
    Track6OptionContractSource,
)
from application.composition.track7_option_contract_source import (
    Track7OptionContractSource,
)
from application.composition.track8_option_contract_source import (
    Track8OptionContractSource,
)
from application.composition.validation_only_runtime_auto_stop_switch import (
    ValidationOnlyRuntimeAutoStopSwitch,
    ValidationOnlyRuntimeStopAdmissionSource,
)
from application.composition.validation_only_composite_order_gate import ValidationOnlyCompositeOrderGate
from application.composition.virtual_multi_leg_execution import (
    VirtualMultiLegExecutionBridge,
)
from application.composition.virtual_track3_runtime_input_source import (
    VirtualTrack3RuntimeInputSource,
)
from application.strategy_hub.hub import StrategyHub
from contracts.futures_contract_spec import (
    FuturesProductType,
    KRXFuturesContractSpecSource,
)
from contracts.futures_identity_source_port import (
    FuturesInstrumentIdentity,
    require_futures_identity,
)
from contracts.risk_guard import RiskGuardStatusSource
from contracts.track9_iv_event_materializer import Track9IVEventMaterializer
from contracts.types import (
    ExecutionLeg,
    MultiLegExecutionPlan,
    OptionInstrumentIdentity,
    SyntheticCashBasketIdentity,
)
from core.risk.risk_engine import RiskEngine
from core.strategy.standard_registry import (
    STANDARD_STRATEGY_KEYS,
    build_standard_strategy_registry,
)
from core.strategy.track2_u16_repair_lifecycle import U16QuotePolicy, U16RepairState
from core.strategy.track5_gap_divergence import Track5GapDivergence
from core.strategy.track6_order_lifecycle import Track6LifecycleConfig
from core.strategy.track7_volatility_skew_weekly_insurance import (
    Track7VolatilitySkewWeeklyInsurance,
)
from environments.high_speed.track6_validation_outbox_store import (
    Track6ValidationOutboxStore,
)
from environments.high_speed.track6_validation_state_store import (
    Track6ValidationStateStore,
)
from environments.high_speed.validation_only_track6_execution import (
    Track6SyntheticFreshnessProvider,
)
from environments.high_speed.validation_only_track6_gates import (
    apply_track6_validation_gates,
)
from environments.high_speed.validation_only_track7_execution import (
    S7ValidationOnlyRuntimeAdapter,
)
from environments.virtual.account.track9_margin_read_model import (
    VSSFTrack9MarginReadModel,
)
from environments.virtual.authoritative_vssf.track9_fee_ledger import (
    VirtualTrack9FeeLedger,
)
from environments.virtual.authoritative_vssf.track9_position_execution_read_model import (
    VirtualTrack9PositionExecutionReadModel,
)
from environments.virtual.position.track2_u16_runtime_store import (
    SqliteTrack2U16RuntimeStore,
)
from infrastructure.kis.auth import KISAuthManager
from infrastructure.kis.basis_source import KISBasisSource
from infrastructure.kis.instrument_master_provider import (
    KisFuturesInstrumentMasterProvider,
)
from infrastructure.kis.kis_index_option_master_source import KIS_INDEX_MASTER_URL
from infrastructure.kis.kis_kospi200_daily_source import KISKOSPI200DailySource
from infrastructure.kis.track2_market_metrics_source import KISTrack2MarketMetricsSource
from infrastructure.kis.track2_market_observation_sink import (
    KISTrack2MarketObservationSink,
)
from infrastructure.kis.track2_option_iv_source import KISTrack2OptionIVSource
from infrastructure.kis.track3_runtime_input_source import KISTrack3RuntimeInputSource
from infrastructure.kis.track6_atm_volatility_source import KISTrack6ATMVolatilitySource
from infrastructure.kis.track9_atm_iv_source import KISTrack9ATMIVSource
from infrastructure.kis.track9_iv_observation_history_store import (
    KISTrack9IVObservationHistoryStore,
)
from infrastructure.kis.volume_profile_source import KISVolumeProfileSource

logger = logging.getLogger(__name__)


def _enforce_track6_outbox_recovery_gate(
    outbox_store,
    runtime_stop_switch,
    lifecycle_state_store=None,
    *,
    allow_current_run_active_lifecycle: bool = False,
):
    unresolved_pairs = tuple(outbox_store.unresolved_intents_across_runs())
    unresolved = tuple(
        client_order_id
        if run_id == outbox_store.run_id
        else f"{run_id}:{client_order_id}"
        for run_id, client_order_id in unresolved_pairs
    )
    active_runs = (
        tuple(lifecycle_state_store.active_runs_requiring_reconciliation())
        if lifecycle_state_store is not None
        else ()
    )
    # A verified full-portfolio checkpoint restores this run's lifecycle snapshot
    # before Runtime composition. Keep other runs and every unresolved outbox intent
    # fail-closed; only the restored current-run lifecycle is exempted.
    active_lifecycle = tuple(
        f"{run_id}:LIFECYCLE:{status}"
        for run_id, status in active_runs
        if not (allow_current_run_active_lifecycle and run_id == outbox_store.run_id)
    )
    recovery_items = tuple(sorted(set(unresolved + active_lifecycle)))
    if not recovery_items:
        return ()
    reason = f"X2_TRACK6_OUTBOX_RECONCILIATION_REQUIRED:{len(recovery_items)}"
    if runtime_stop_switch is None:
        raise RuntimeError("TRACK6_OUTBOX_RECOVERY_REQUIRES_X2_STOP_SWITCH")
    runtime_stop_switch.trip(reason)
    return recovery_items


def _track9_execution_result_callback_key(plan, result) -> tuple:
    report_fingerprint = tuple(sorted(
        (
            str(getattr(item, "client_order_id", "") or ""),
            str(getattr(item, "execution_id", "") or ""),
            str(getattr(getattr(item, "status", ""), "value", getattr(item, "status", ""))),
            int(getattr(item, "filled_quantity", 0) or 0),
            int(getattr(item, "remaining_quantity", 0) or 0),
            str(getattr(item, "execution_price", "") or ""),
            str(getattr(item, "fee", "") or ""),
            str(getattr(item, "execution_timestamp", "") or ""),
            tuple(sorted(
                (
                    str(getattr(fill, "execution_id", "") or ""),
                    int(getattr(fill, "filled_quantity", getattr(fill, "quantity", 0)) or 0),
                    str(getattr(fill, "execution_price", "") or ""),
                    str(getattr(fill, "execution_timestamp", "") or ""),
                    str(getattr(fill, "fee", "") or ""),
                )
                for fill in tuple(getattr(item, "execution_fills", ()) or ())
            )),
            str(getattr(item, "group_id", "") or ""),
            str(getattr(item, "leg_id", "") or ""),
        )
        for item in tuple(getattr(result, "reports", ()) or ())
    ))
    return (
        str(plan.group_id), str(plan.purpose or ""), report_fingerprint,
        bool(getattr(result, "group_complete", False)),
        int(getattr(result, "pending_legs", 0) or 0),
        bool(getattr(result, "position_flat", False)),
    )


def _should_release_validation_reservation_after_terminal_result(result) -> bool:
    """Keep validation risk reserved until the group is flat and has no pending orders."""
    return (
        bool(getattr(result, "position_flat", False))
        and int(getattr(result, "pending_legs", 0) or 0) == 0
    )

def _should_release_track7_validation_reservation(result, *, group_has_open_lots: bool) -> bool:
    """Keep Track7 risk reserved while any group order remains pending."""
    return not group_has_open_lots and int(getattr(result, "pending_legs", 0) or 0) == 0


def _is_validation_only_synthetic_provider(provider) -> bool:
    return (
        getattr(provider, "validation_only", False) is True
        and getattr(provider, "provenance", None) == "DERIVED_SCENARIO"
        and getattr(provider, "production_runtime_eligible", True) is False
        and getattr(provider, "identity_authority", None) == "SYNTHETIC_ONLY"
    )


def _looks_synthetic_provider(provider) -> bool:
    source_name = str(getattr(provider, "source_name", "") or "").upper()
    provenance = str(getattr(provider, "provenance", "") or "").upper()
    return source_name.startswith("SYNTHETIC:") or provenance in {"SYNTHETIC", "DERIVED_SCENARIO"}


def _track3_market_state_timestamp(market_tick, market_state) -> str:
    """Return the canonical observed time for validation-only Track3 hedge quotes."""
    observed_at = getattr(market_tick, "observed_at", None)
    if observed_at is None:
        observed_at = getattr(market_tick, "timestamp", None)
    if observed_at is None:
        observed_at = getattr(market_state, "as_of", None)
    if observed_at is None:
        raise ValueError("TRACK3_MARKET_TICK_TIMESTAMP_REQUIRED")
    return observed_at.isoformat() if hasattr(observed_at, "isoformat") else str(observed_at)


def attach_standard_automated_loop(bootstrap, *, track3_runtime_input_source=None, strategy_keys=None, track9_iv_history_path=None, run_id=None, historical_observation_option_source=None, risk_guard_status_source: RiskGuardStatusSource | None = None, risk_engine: RiskEngine | None = None, validation_only_runtime_stop_switch: ValidationOnlyRuntimeAutoStopSwitch | None = None, runtime_evidence_supervisor=None, synthetic_runtime_sources=None, track4_greeks_provider=None, market_calendar_hub=None, validation_only_track6_signal_mode: bool = False, validation_only_track6_execution_gate=None, validation_only_s8_runtime_adapter=None, validation_only_s7_runtime_adapter: S7ValidationOnlyRuntimeAdapter | None = None, validation_only_s9_runtime_adapter=None, validation_only_track2_runtime_adapter=None, validation_only_track6_lifecycle_config: Track6LifecycleConfig | None = None, validation_only_track6_state_store=None, validation_only_track6_outbox_store=None, validation_only_u16_quote_policy: U16QuotePolicy | None = None, validation_only_u16_repair_price_resolver=None, validation_only_u21_quote_policy_adapter=None, validation_only_dynamic_risk_gate_adapter=None, validation_only_sequential_strategy_adapter=None, validation_only_portfolio_risk_engine=None, validation_only_track1_input_adapter=None, validation_only_portfolio_mode: bool = False, validation_only_track6_checkpoint_restore_authorized: bool = False):
    """Attach all nine Standard strategies to the RuntimeController-owned VMS."""
    if validation_only_dynamic_risk_gate_adapter is not None and (
        getattr(validation_only_dynamic_risk_gate_adapter, "validation_only", False) is not True
        or getattr(validation_only_dynamic_risk_gate_adapter, "order_submission_enabled", True) is not False
    ):
        raise ValueError("DYNAMIC_RISK_GATE_ADAPTER_MUST_REMAIN_VALIDATION_ONLY")
    if synthetic_runtime_sources is not None and not _is_validation_only_synthetic_provider(synthetic_runtime_sources):
        raise ValueError("SYNTHETIC_RUNTIME_SOURCE_MUST_BE_VALIDATION_ONLY")
    if runtime_evidence_supervisor is not None:
        if validation_only_runtime_stop_switch is None:
            raise ValueError("T5_EVIDENCE_SUPERVISOR_REQUIRES_X2_STOP_SWITCH")
        if getattr(runtime_evidence_supervisor, "stop_switch", None) is not validation_only_runtime_stop_switch:
            raise ValueError("T5_EVIDENCE_SUPERVISOR_MUST_SHARE_X2_STOP_SWITCH")
    if validation_only_runtime_stop_switch is not None:
        if risk_engine is None or risk_guard_status_source is None:
            raise ValueError("X2_RUNTIME_WIRING_REQUIRES_SHARED_RISK_ENGINE_AND_BASE_STATUS_SOURCE")
        risk_guard_status_source = ValidationOnlyRuntimeStopAdmissionSource(
            risk_guard_status_source, validation_only_runtime_stop_switch,
        )
    for provider_name, provider in (
        ("track4_greeks_provider", track4_greeks_provider),
        ("risk_guard_status_source", risk_guard_status_source),
        ("historical_observation_option_source", historical_observation_option_source),
    ):
        if provider is not None and _looks_synthetic_provider(provider):
            if not _is_validation_only_synthetic_provider(provider):
                raise ValueError(f"{provider_name.upper()}_SYNTHETIC_PROVIDER_MUST_BE_VALIDATION_ONLY")
    if validation_only_portfolio_risk_engine is not None:
        from core.risk.validation_only_portfolio_risk_engine import ValidationOnlyPortfolioRiskEngine
        if (synthetic_runtime_sources is None
                or not isinstance(validation_only_portfolio_risk_engine, ValidationOnlyPortfolioRiskEngine)):
            raise ValueError("PORTFOLIO_RISK_ENGINE_REQUIRES_SYNTHETIC_VALIDATION_ONLY_CONTEXT")
        if validation_only_portfolio_risk_engine.synthetic_source_name != str(getattr(synthetic_runtime_sources, "source_name", "")):
            raise ValueError("PORTFOLIO_RISK_ENGINE_SYNTHETIC_SOURCE_MISMATCH")
        if validation_only_portfolio_mode:
            from core.risk.validation_only_portfolio_risk_engine import (
                require_stage13_portfolio_margin_policy,
            )
            require_stage13_portfolio_margin_policy(validation_only_portfolio_risk_engine)
    selected_keys = tuple(strategy_keys) if strategy_keys else STANDARD_STRATEGY_KEYS
    selected_ids = {key[0] if isinstance(key, tuple) else str(key) for key in selected_keys}
    if validation_only_portfolio_mode:
        required_adapters = (
            validation_only_track1_input_adapter,
            validation_only_track2_runtime_adapter,
            validation_only_track6_execution_gate,
            validation_only_track6_lifecycle_config,
            validation_only_s7_runtime_adapter,
            validation_only_s8_runtime_adapter,
            validation_only_s9_runtime_adapter,
            validation_only_portfolio_risk_engine,
        )
        if selected_ids != {key[0] for key in STANDARD_STRATEGY_KEYS}:
            raise ValueError("A23_PORTFOLIO_MODE_REQUIRES_ALL_NINE_STRATEGIES")
        if synthetic_runtime_sources is None or any(item is None for item in required_adapters):
            raise ValueError("A23_PORTFOLIO_MODE_REQUIRES_COMPLETE_SYNTHETIC_ADAPTER_SET")
        if (validation_only_track6_signal_mode or validation_only_sequential_strategy_adapter is not None
                or validation_only_dynamic_risk_gate_adapter is not None):
            raise ValueError("A23_PORTFOLIO_MODE_CONFLICTING_RUNTIME_MODE")
    sequential_adapter = validation_only_sequential_strategy_adapter
    if sequential_adapter is not None:
        from application.composition.validation_only_sequential_strategy_runtime import (
            S6_STRATEGY_KEY, S9_STRATEGY_KEY,
        )
        if (getattr(sequential_adapter, 'validation_only', False) is not True
                or getattr(sequential_adapter, 'order_submission_enabled', True) is not False):
            raise ValueError('A11_SEQUENTIAL_ADAPTER_MUST_BE_VALIDATION_ONLY_NO_ORDERS')
        if selected_keys != (S6_STRATEGY_KEY, S9_STRATEGY_KEY):
            raise ValueError('A11_SEQUENTIAL_STRATEGY_SCOPE_MUST_BE_S6_THEN_S9')
        if validation_only_dynamic_risk_gate_adapter is None:
            raise ValueError('A11_SEQUENTIAL_RUNTIME_REQUIRES_FAIL_CLOSED_DYNAMIC_RISK_GATE')
        if (synthetic_runtime_sources is None or validation_only_track6_execution_gate is None
                or validation_only_track6_lifecycle_config is None
                or validation_only_runtime_stop_switch is None):
            raise ValueError('A11_SEQUENTIAL_RUNTIME_REQUIRES_S6_LIFECYCLE_AND_X2')
        if (getattr(sequential_adapter, 's9_validation_enabled', False)
                != (validation_only_s9_runtime_adapter is not None)):
            raise ValueError('A11_S9_VALIDATION_ADAPTER_POLICY_MISMATCH')
    elif (not validation_only_portfolio_mode and validation_only_s9_runtime_adapter is not None
          and validation_only_track6_execution_gate is not None):
        raise ValueError('S7_S8_S9_VALIDATION_ADAPTER_CANNOT_SHARE_TRACK6_GATES')
    if validation_only_dynamic_risk_gate_adapter is not None:
        scoped_strategy_ids = {str(key[0]) for key in selected_keys}
        if not scoped_strategy_ids or not scoped_strategy_ids.issubset(
            {"track6_daily_tail_insurance", "track9_event_overnight_insurance"}
        ):
            raise ValueError("A11_DYNAMIC_RISK_GATE_SCOPE_ONLY_S6_S9")
    selected_ids = {key[0] if isinstance(key, tuple) else str(key) for key in selected_keys}
    run_id = run_id or getattr(getattr(bootstrap, "run_context", None), "run_id", "")
    validation_strategy_adapters = (
        validation_only_s7_runtime_adapter,
        validation_only_s8_runtime_adapter,
        validation_only_s9_runtime_adapter,
    )
    if not validation_only_portfolio_mode and sum(adapter is not None for adapter in validation_strategy_adapters) > 1:
        raise ValueError("S7_S8_S9_VALIDATION_ADAPTERS_MUST_BE_ISOLATED")
    if not validation_only_portfolio_mode and (validation_only_s7_runtime_adapter is not None or validation_only_s8_runtime_adapter is not None
            or (validation_only_s9_runtime_adapter is not None and sequential_adapter is None)) and (
        validation_only_track6_signal_mode
        or validation_only_track6_execution_gate is not None
        or validation_only_track6_lifecycle_config is not None
    ):
        raise ValueError("S7_S8_S9_VALIDATION_ADAPTER_CANNOT_SHARE_TRACK6_GATES")
    if (validation_only_u16_quote_policy is None) != (validation_only_u16_repair_price_resolver is None):
        raise ValueError("U16_VALIDATION_POLICY_AND_PRICE_RESOLVER_MUST_BE_INJECTED_TOGETHER")
    if validation_only_u16_quote_policy is not None:
        if not isinstance(validation_only_u16_quote_policy, U16QuotePolicy) or not validation_only_u16_quote_policy.is_resolved():
            raise ValueError("U16_VALIDATION_QUOTE_AND_RETRY_POLICY_UNRESOLVED")
        if not callable(validation_only_u16_repair_price_resolver):
            raise ValueError("U16_VALIDATION_REPAIR_PRICE_RESOLVER_REQUIRED")
        if validation_only_track2_runtime_adapter is None:
            raise ValueError("U16_VALIDATION_TRACK2_SIDECAR_REQUIRED")
    registry = build_standard_strategy_registry(strategy_ids=selected_ids)
    if validation_only_track1_input_adapter is not None:
        if not validation_only_portfolio_mode or "TRACK1_TAIL_DEFENSE" not in selected_ids:
            raise ValueError("S1_VALIDATION_ADAPTER_REQUIRES_A23_PORTFOLIO_MODE")
        apply_s1_input = getattr(validation_only_track1_input_adapter, "apply_to_strategy", None)
        if not callable(apply_s1_input):
            raise ValueError("S1_VALIDATION_ADAPTER_STRATEGY_BINDING_REQUIRED")
        apply_s1_input(registry.get("TRACK1_TAIL_DEFENSE", "1.2.0"))
    stage9_runtime_approval = None
    s4_runtime_approval = None
    s4_option_policy = None
    if synthetic_runtime_sources is not None:
        approval_path = (
            Path(__file__).resolve().parents[2]
            / "config" / "validation_only" / "A23_STAGE9_S3_S5_RUNTIME_APPROVAL_20261223.json"
        )
        if approval_path.is_file():
            stage9_runtime_approval = json.loads(approval_path.read_text(encoding="utf-8"))
            if (stage9_runtime_approval.get("approval_scope") != "SYNTHETIC_VALIDATION_ONLY"
                    or stage9_runtime_approval.get("decision_source") != "EXPLICIT_USER_APPROVAL_IN_CHAT"):
                raise ValueError("A23_STAGE9_RUNTIME_APPROVAL_SCOPE_INVALID")
            if "Strategy_3_StatArb" in selected_ids:
                s3_policy = stage9_runtime_approval.get("s3", {})
                if s3_policy.get("runtime_identity_use_approved") is not True or s3_policy.get("virtual_runtime_eligible") is not True:
                    raise ValueError("A23_STAGE9_S3_SYNTHETIC_RUNTIME_APPROVAL_REQUIRED")
                s3_strategy = registry.get("Strategy_3_StatArb", "1.0")
                s3_strategy.enabled = True
                s3_strategy.capital_gate_min = Decimal("1")
                s3_strategy.risk_limits_available = True
            if "track5_gap_divergence" in selected_ids:
                s5_policy = stage9_runtime_approval.get("s5", {})
                if s5_policy.get("replacement_entry_policy_approved") is not True or s5_policy.get("validation_only_policy_approved") is not True:
                    raise ValueError("A23_STAGE9_S5_SYNTHETIC_POLICY_APPROVAL_REQUIRED")
                s5_strategy = registry.get("track5_gap_divergence", "2.0")
                s5_strategy.runtime_config_verified = True
                s5_strategy.risk_limits_available = True
                s5_strategy.validation_only_policy_approved = True
        if "track4_gamma_scalping" in selected_ids:
            s4_approval_path = (
                Path(__file__).resolve().parents[2]
                / "config" / "validation_only" / "A23_STAGE10_S4_SHARED_RUNTIME_APPROVAL_20261223.json"
            )
            if not s4_approval_path.is_file():
                raise ValueError("A23_STAGE10_S4_SHARED_RUNTIME_APPROVAL_REQUIRED")
            s4_runtime_approval = json.loads(s4_approval_path.read_text(encoding="utf-8"))
            s4_policy = s4_runtime_approval.get("s4", {})
            if (
                s4_runtime_approval.get("approval_scope") != "SHARED_RUNTIME_SYNTHETIC_VALIDATION_ONLY"
                or s4_runtime_approval.get("decision_source") != "EXPLICIT_USER_APPROVAL_IN_CHAT"
                or s4_policy.get("virtual_runtime_eligible") is not True
                or s4_policy.get("production_runtime_eligible") is not False
                or s4_policy.get("live_enabled") is not False
                or s4_policy.get("real_vts_enabled") is not False
                or s4_policy.get("broker_order_submission_enabled") is not False
                or s4_policy.get("virtual_runtime_order_execution_enabled") is not True
                or s4_policy.get("real_broker_order_submission_enabled") is not False
                or s4_policy.get("co_selection_supported") is not True
                or s4_policy.get("shared_runtime_strategy_selection") != "ALLOW_OTHER_APPROVED_STRATEGIES"
                or int(s4_policy.get("max_hedge_quantity", 0)) != 1
            ):
                raise ValueError("A23_STAGE10_S4_SHARED_RUNTIME_APPROVAL_SCOPE_INVALID")
            s4_strategy = registry.get("track4_gamma_scalping", "1.0")
            s4_strategy.enabled = True
            s4_strategy.capital_gate_min = Decimal("1")
            s4_strategy.risk_limits_available = True
            s4_option_approval_path = (
                Path(__file__).resolve().parents[2]
                / "config" / "validation_only"
                / "A23_STAGE11_S4_OPTION_LIFECYCLE_APPROVAL_20261223.json"
            )
            if s4_option_approval_path.is_file():
                s4_option_sidecar_path = s4_option_approval_path.with_suffix(
                    s4_option_approval_path.suffix + ".sha256"
                )
                expected_approval_sha = (
                    s4_option_sidecar_path.read_text(encoding="utf-8").split()[0]
                    if s4_option_sidecar_path.is_file() else ""
                )
                actual_approval_sha = _hashlib.sha256(s4_option_approval_path.read_bytes()).hexdigest()
                if expected_approval_sha != actual_approval_sha:
                    raise ValueError("A23_STAGE11_S4_OPTION_LIFECYCLE_APPROVAL_SHA256_MISMATCH")
                s4_option_approval = json.loads(s4_option_approval_path.read_text(encoding="utf-8"))
                s4_option_policy = s4_option_approval.get("s4", {})
                safety = s4_option_approval.get("global_safety", {})
                if (
                    s4_option_approval.get("approval_scope") != "SHARED_RUNTIME_SYNTHETIC_OPTION_LIFECYCLE_VALIDATION_ONLY"
                    or s4_option_approval.get("decision_source") != "EXPLICIT_USER_APPROVAL_IN_CHAT"
                    or s4_option_policy.get("validation_only") is not True
                    or s4_option_policy.get("option_entry_policy_approved") is not True
                    or s4_option_policy.get("option_terminal_exit_policy_approved") is not True
                    or s4_option_policy.get("production_runtime_eligible") is not False
                    or s4_option_policy.get("real_vts_enabled") is not False
                    or s4_option_policy.get("live_enabled") is not False
                    or s4_option_policy.get("real_broker_order_submission_enabled") is not False
                    or s4_option_policy.get("option_structure") != "LONG_ATM_STRADDLE"
                    or s4_option_policy.get("same_expiry_strike_multiplier_required") is not True
                    or s4_option_policy.get("option_master_identity_required") is not True
                    or s4_option_policy.get("terminal_exit_scope") != "ALL_S4_OWNED_OPTION_AND_MINI_FUTURES_LOTS_IN_ONE_GROUP"
                    or s4_option_policy.get("multi_option_greeks_supported") is not True
                    or s4_option_policy.get("multi_option_greeks_scope") != "EXACT_ONE_CALL_ONE_PUT_SAME_STRIKE_EXPIRY_MULTIPLIER"
                    or s4_option_policy.get("partial_fill_behavior") != "FAIL_CLOSED_RECONCILIATION_NO_BLIND_RETRY"
                    or tuple(s4_option_policy.get("option_legs", ())) != ("CALL", "PUT")
                    or int(s4_option_policy.get("option_quantity_each", 0)) != 1
                    or int(s4_option_policy.get("max_order_quantity", 0)) != 1
                    or s4_option_policy.get("entry_cutoff") != "15:00:00"
                    or s4_option_policy.get("force_close_time") != "15:10:00"
                    or s4_option_policy.get("synthetic_active_iv_source") != "SYNTHETIC_OPTION_IV_PAIR_MEAN"
                    or Decimal(str(s4_option_policy.get("synthetic_base_vol_reference", 0))) <= 0
                    or int(s4_option_policy.get("synthetic_quote_freshness_seconds", 0)) != 5
                    or int(s4_option_policy.get("synthetic_pair_max_skew_seconds", 0)) != 1
                    or s4_option_policy.get("partial_fill_policy_approved") is not False
                    or s4_option_policy.get("no_overnight") is not True
                    or s4_option_policy.get("attempt_id_policy_changed") is not False
                    or s4_option_policy.get("fill_event_owner_contract_changed") is not False
                    or safety.get("real_account_access") is not False
                    or safety.get("kis_api_calls") is not False
                    or safety.get("live_orders") is not False
                    or safety.get("real_vts") is not False
                    or safety.get("new_market_data_collection") is not False
                    or safety.get("scheduler_changes") is not False
                    or safety.get("raw_canonical_manifest_data_modified") is not False
                    or safety.get("account_capital_and_loss_limits") != "NULL_FAIL_CLOSED"
                ):
                    raise ValueError("A23_STAGE11_S4_OPTION_LIFECYCLE_APPROVAL_INVALID")
                s4_option_policy = dict(s4_option_policy)
                s4_option_policy["entry_iv_to_base_vol_ratio_max"] = str(s4_option_policy["entry_iv_to_base_vol_ratio_max"])
                s4_strategy.validation_only_option_policy = s4_option_policy
    if validation_only_portfolio_mode:
        from core.strategy.track6_order_lifecycle import Track6LifecycleConfig
        from environments.high_speed.validation_only_s8_runtime_adapter import S8ValidationOnlyRuntimeAdapter
        from environments.high_speed.validation_only_track2_runtime_adapter import Track2ValidationOnlyRuntimeAdapter
        from environments.high_speed.validation_only_track6_execution import Track6SyntheticExecutionGate
        from application.composition.track9_validation_only_runtime_adapter import Track9ValidationOnlyRuntimeAdapter
        from core.risk.validation_only_portfolio_risk_engine import ValidationOnlyPortfolioRiskEngine
        expected_keys = tuple(key[0] for key in STANDARD_STRATEGY_KEYS)
        actual_keys = tuple(key[0] if isinstance(key, tuple) else str(key) for key in selected_keys)
        if actual_keys != expected_keys:
            raise ValueError("A23_PORTFOLIO_MODE_REQUIRES_CANONICAL_S1_S9_ORDER")
        if not str(run_id or "").strip():
            raise ValueError("A23_PORTFOLIO_MODE_RUN_ID_REQUIRED")
        if stage9_runtime_approval is None or s4_option_policy is None:
            raise ValueError("A23_PORTFOLIO_MODE_REQUIRES_APPROVED_S3_S4_S5_POLICIES")
        if track4_greeks_provider is not synthetic_runtime_sources:
            raise ValueError("A23_PORTFOLIO_MODE_REQUIRES_SYNTHETIC_GREEKS_PROVIDER")
        typed_adapters = (
            (validation_only_track2_runtime_adapter, Track2ValidationOnlyRuntimeAdapter),
            (validation_only_track6_execution_gate, Track6SyntheticExecutionGate),
            (validation_only_s7_runtime_adapter, S7ValidationOnlyRuntimeAdapter),
            (validation_only_s8_runtime_adapter, S8ValidationOnlyRuntimeAdapter),
            (validation_only_s9_runtime_adapter, Track9ValidationOnlyRuntimeAdapter),
            (validation_only_portfolio_risk_engine, ValidationOnlyPortfolioRiskEngine),
        )
        if any(not isinstance(adapter, expected_type) for adapter, expected_type in typed_adapters):
            raise ValueError("A23_PORTFOLIO_MODE_VALIDATION_ADAPTER_TYPE_INVALID")
        adapter_instances = tuple(adapter for adapter, _ in typed_adapters)
        if len({id(adapter) for adapter in adapter_instances}) != len(adapter_instances):
            raise ValueError("A23_PORTFOLIO_MODE_ADAPTER_INSTANCES_MUST_BE_ISOLATED")
        if not isinstance(validation_only_track6_lifecycle_config, Track6LifecycleConfig):
            raise ValueError("A23_PORTFOLIO_MODE_TRACK6_LIFECYCLE_CONFIG_REQUIRED")
    if validation_only_track2_runtime_adapter is not None:
        if synthetic_runtime_sources is None or (not validation_only_portfolio_mode and selected_ids != {"track2_asymmetric_trap"}):
            raise ValueError("TRACK2_VALIDATION_REQUIRES_ISOLATED_SYNTHETIC_RUNTIME_AND_STRATEGY")
        if not validation_only_portfolio_mode and any(item is not None for item in (
            validation_only_s8_runtime_adapter, validation_only_s7_runtime_adapter,
            validation_only_s9_runtime_adapter, validation_only_track6_execution_gate,
            validation_only_track6_lifecycle_config,
        )):
            raise ValueError("TRACK2_VALIDATION_ADAPTER_CANNOT_SHARE_OTHER_STRATEGY_GATES")
        validation_only_track2_runtime_adapter.bind_run_id(run_id)
        validation_only_track2_runtime_adapter.apply_to_strategy(
            registry.get("track2_asymmetric_trap", "1.0"),
            synthetic_sources=synthetic_runtime_sources,
        )
    if validation_only_s9_runtime_adapter is not None:
        expected_s9_scope = (
            selected_ids if validation_only_portfolio_mode else
            ({"track6_daily_tail_insurance", "track9_event_overnight_insurance"}
             if sequential_adapter is not None else {"track9_event_overnight_insurance"})
        )
        if synthetic_runtime_sources is None or selected_ids != expected_s9_scope:
            raise ValueError("S9_VALIDATION_REQUIRES_APPROVED_SYNTHETIC_RUNTIME_SCOPE")
        if not validation_only_portfolio_mode and validation_only_s8_runtime_adapter is not None:
            raise ValueError("S9_VALIDATION_ADAPTER_CANNOT_SHARE_S8_GATE")
        if (not validation_only_portfolio_mode and sequential_adapter is None
                and validation_only_track6_execution_gate is not None):
            raise ValueError("S7_S8_S9_VALIDATION_ADAPTER_CANNOT_SHARE_TRACK6_GATES")
        validation_only_s9_runtime_adapter.bind_run_id(run_id)
        validation_only_s9_runtime_adapter.apply_to_strategy(
            registry.get("track9_event_overnight_insurance", "3.0"),
            synthetic_sources=synthetic_runtime_sources,
        )
    track6_validation_gate_evidence = None
    if validation_only_track6_execution_gate is not None:
        if validation_only_track6_signal_mode or synthetic_runtime_sources is None:
            raise ValueError("TRACK6_SYNTHETIC_EXECUTION_MODE_CONFLICT")
        selected_ids = {key[0] if isinstance(key, tuple) else str(key) for key in selected_keys}
        if "track6_daily_tail_insurance" not in selected_ids:
            raise ValueError("TRACK6_SYNTHETIC_EXECUTION_STRATEGY_NOT_SELECTED")
        validation_only_track6_execution_gate.bind_run_id(run_id)
        validation_only_track6_execution_gate.apply_to_strategy(
            registry.get("track6_daily_tail_insurance", "1.0"), synthetic_sources=synthetic_runtime_sources
        )
        track6_validation_gate_evidence = validation_only_track6_execution_gate.evidence
    if validation_only_track6_signal_mode:
        if synthetic_runtime_sources is None:
            raise ValueError("TRACK6_VALIDATION_SYNTHETIC_RUNTIME_REQUIRED")
        selected_strategy_ids = {
            key[0] if isinstance(key, tuple) else str(key)
            for key in selected_keys
        }
        if "track6_daily_tail_insurance" not in selected_strategy_ids:
            raise ValueError("TRACK6_VALIDATION_STRATEGY_NOT_SELECTED")
        track6_validation_gate_evidence = apply_track6_validation_gates(
            registry.get("track6_daily_tail_insurance", "1.0"),
            validation_only_synthetic=True,
            synthetic_runtime_sources=synthetic_runtime_sources,
        )
    if validation_only_s8_runtime_adapter is not None:
        if not validation_only_portfolio_mode and (validation_only_track6_execution_gate is not None or validation_only_track6_signal_mode):
            raise ValueError("S8_VALIDATION_GATE_MODE_CONFLICT")
        selected_ids = {key[0] if isinstance(key, tuple) else str(key) for key in selected_keys}
        if "track8_macro_regime_monthly_strangle" not in selected_ids or synthetic_runtime_sources is None:
            raise ValueError("S8_VALIDATION_STRATEGY_OR_SOURCE_REQUIRED")
        validation_only_s8_runtime_adapter.bind_run_id(run_id)
        validation_only_s8_runtime_adapter.apply_to_strategy(
            registry.get("track8_macro_regime_monthly_strangle", "2.0"),
            synthetic_sources=synthetic_runtime_sources,
        )
    if validation_only_s7_runtime_adapter is not None:
        if not validation_only_portfolio_mode and (validation_only_track6_execution_gate is not None or validation_only_track6_signal_mode or validation_only_s8_runtime_adapter is not None):
            raise ValueError("S7_VALIDATION_GATE_MODE_CONFLICT")
        selected_ids = {key[0] if isinstance(key, tuple) else str(key) for key in selected_keys}
        if "track7_volatility_skew_weekly_insurance" not in selected_ids or synthetic_runtime_sources is None:
            raise ValueError("S7_VALIDATION_STRATEGY_OR_SOURCE_REQUIRED")
        validation_only_s7_runtime_adapter.bind_run_id(run_id)
        validation_only_s7_runtime_adapter.apply_to_strategy(
            registry.get("track7_volatility_skew_weekly_insurance", "1.0"),
            synthetic_sources=synthetic_runtime_sources,
        )
    track6_outbox_store = None
    track6_state_store = None
    if validation_only_track6_lifecycle_config is not None:
        if synthetic_runtime_sources is None or validation_only_track6_execution_gate is None:
            raise ValueError("TRACK6_SEQUENTIAL_LIFECYCLE_REQUIRES_VALIDATION_ONLY_SYNTHETIC_GATE")
        strategy = registry.get("track6_daily_tail_insurance", "1.0")
        if (validation_only_track6_state_store is None) != (validation_only_track6_outbox_store is None):
            raise ValueError("TRACK6_VALIDATION_STATE_AND_OUTBOX_STORES_MUST_BE_INJECTED_TOGETHER")
        state_store = validation_only_track6_state_store or Track6ValidationStateStore(
            Path("reports/synth/q25_s6_runtime_state"), run_id=run_id,
        )
        track6_outbox_store = validation_only_track6_outbox_store or Track6ValidationOutboxStore(
            Path("reports/synth/q25_s6_runtime_outbox"), run_id=run_id,
        )
        _enforce_track6_outbox_recovery_gate(
            track6_outbox_store,
            validation_only_runtime_stop_switch,
            state_store,
            allow_current_run_active_lifecycle=(
                validation_only_portfolio_mode
                and validation_only_track6_checkpoint_restore_authorized
            ),
        )
        strategy.configure_validation_lifecycle(
            validation_only_track6_lifecycle_config, state_store=state_store, run_id=run_id,
        )
    strategy_hub = StrategyHub(registry, selected_keys)
    expiry_source = KisOptionMasterExpirySource(bootstrap.bundle.option_master)
    track2_option_iv_source = historical_observation_option_source or (
        synthetic_runtime_sources if synthetic_runtime_sources is not None
        else KISTrack2OptionIVSource(bootstrap.bundle.option_master)
    )
    track9_iv_history_source = (
        KISTrack9IVObservationHistoryStore(track9_iv_history_path)
        if track9_iv_history_path else None
    )
    track9_atm_iv_source = (
        KISTrack9ATMIVSource(option_master=bootstrap.bundle.option_master, history_source=track9_iv_history_source)
        if track9_iv_history_source is not None else None
    )
    track9_iv_event_materializer = Track9IVEventMaterializer() if track9_atm_iv_source is not None else None
    kospi200_daily_source = synthetic_runtime_sources if synthetic_runtime_sources is not None else KISKOSPI200DailySource(KISAuthManager.from_env(is_vts=True))
    if synthetic_runtime_sources is not None:
        from environments.high_speed.synthetic_runtime_sources import (
            SyntheticTrack6VolatilitySource,
        )
        track6_volatility_source = SyntheticTrack6VolatilitySource(synthetic_runtime_sources, bootstrap.bundle.option_master)
    else:
        track6_volatility_source = KISTrack6ATMVolatilitySource(
            option_master=bootstrap.bundle.option_master,
            option_iv_source=track2_option_iv_source,
        )
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime
    if (validation_only_track6_execution_gate is not None
            or validation_only_s7_runtime_adapter is not None
            or validation_only_track2_runtime_adapter is not None):
        from application.composition.validation_only_execution_fee_dispatcher import (
            build_validation_only_execution_fee_calculator,
        )

        vssf_runtime.execution_engine.fee_calculator = build_validation_only_execution_fee_calculator(
            track6_enabled=validation_only_track6_execution_gate is not None,
            track7_enabled=validation_only_s7_runtime_adapter is not None,
            track2_calculator=(
                validation_only_track2_runtime_adapter.calculate_execution_fee
                if validation_only_track2_runtime_adapter is not None else None
            ),
            fallback=vssf_runtime.execution_engine.fee_calculator,
        )
    if validation_only_track6_lifecycle_config is not None:
        strategy = registry.get("track6_daily_tail_insurance", "1.0")
        def track6_restart_reconciliation(data, lifecycle):
            selected = next((item for item in data.ranked_candidates
                             if item.rank == lifecycle.snapshot.selected_rank), None)
            if selected is None:
                return {}, {}, False
            account_positions = getattr(vssf_runtime.account, "positions", {})
            def qty(instrument_id):
                value = account_positions.get(instrument_id, 0)
                return int(getattr(value, "quantity", getattr(value, "qty", value)) or 0)
            positions = {
                "put": qty(selected.put_identity.instrument_id),
                "call": qty(selected.call_identity.instrument_id),
            }
            expected = lifecycle.snapshot.working_client_order_id
            if not expected:
                return {}, positions, True
            report = vssf_runtime.query_order(expected)
            if report is None or str(getattr(report, "client_order_id", "")) != expected:
                return {}, positions, False
            return {expected: report}, positions, True
        strategy.restart_reconciliation_provider = track6_restart_reconciliation
        def track6_restore_group_budget(data, lifecycle):
            snapshot = lifecycle.snapshot
            if not any(snapshot.filled_quantity.values()):
                return
            selected = next((item for item in data.ranked_candidates
                             if item.rank == snapshot.selected_rank), None)
            if selected is None or not snapshot.group_id:
                raise ValueError("TRACK6_RESTART_GROUP_BUDGET_RESTORE_EVIDENCE_MISSING")
            premiums = {}
            for leg, identity in (("put", selected.put_identity), ("call", selected.call_identity)):
                quantity = int(snapshot.filled_quantity.get(leg, 0) or 0)
                price = snapshot.average_fill_price.get(leg)
                if quantity <= 0:
                    continue
                if price is None or snapshot.client_order_ids.get(leg) is None:
                    raise ValueError("TRACK6_RESTART_GROUP_BUDGET_FILL_EVIDENCE_MISSING")
                premiums[leg] = {
                    "client_order_id": snapshot.client_order_ids[leg],
                    "instrument_id": identity.instrument_id,
                    "premium_krw": str(Decimal(str(price)) * Decimal(str(identity.contract_multiplier)) * quantity),
                    "premium_points": str(price),
                    "contract_multiplier_krw": str(identity.contract_multiplier),
                    "quantity": quantity,
                }
            validation_only_track6_execution_gate.sync_group_reservation(snapshot.group_id, premiums)
        strategy.restart_reconciliation_restore_provider = track6_restore_group_budget
    if track3_runtime_input_source is not None:
        track3_source = track3_runtime_input_source
    elif synthetic_runtime_sources is not None:
        track3_source = VirtualTrack3RuntimeInputSource(
            bootstrap.bundle.market,
            bootstrap.bundle.account,
            vssf_runtime,
            bootstrap.bundle.option_master,
        )
    else:
        track3_source = KISTrack3RuntimeInputSource()
    fee_ledger = VirtualTrack9FeeLedger()
    margin_read_model = VSSFTrack9MarginReadModel(bootstrap.bundle.account)
    run_id = run_id or getattr(getattr(bootstrap, "run_context", None), "run_id", "")
    market_calendar_hub = market_calendar_hub or MarketCalendarHub(
        getattr(bootstrap.bundle.option_master, "calendar", None)
        or getattr(synthetic_runtime_sources, "calendar", None)
    )
    if synthetic_runtime_sources is not None:
        retry_calendar = (
            getattr(synthetic_runtime_sources, "calendar", None)
            or getattr(market_calendar_hub, "calendar", None)
        )
        if (
            getattr(retry_calendar, "source_type", None) == "SYNTHETIC"
            and getattr(retry_calendar, "authoritative", True) is False
            and callable(getattr(retry_calendar, "is_retry_window_open", None))
            and "track8_macro_regime_monthly_strangle" in selected_ids
        ):
            registry.get("track8_macro_regime_monthly_strangle", "2.0").retry_calendar = retry_calendar
    def identity(evaluation, tick, *, asset_type=None):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            return None
        # Track2's approved signal is a four-leg plan. Its four contract identities
        # are bound by resolve_track2 from the manifest-local synthetic Option Master;
        # a single tick identity must not be mistaken for the whole group.
        if (validation_only_track2_runtime_adapter is not None
                and getattr(evaluation.context, "strategy_id", None) == "track2_asymmetric_trap"):
            tag_id = str(getattr(proposal, "tag_id", "") or "").upper()
            if tag_id == "TRAP_CLOSE":
                # TRAP_CLOSE is a group-level intent; resolve_track2 builds its plan
                # from every authoritative open lot, not a representative tick identity.
                return None
            # TRAP_PLAN is a four-leg intent; its identities are bound only by
            # resolve_track2 and must not be reduced to the current tick identity.
            return None
        if str(getattr(proposal, "tag_id", "")) == "DAILY_TAIL_INSURANCE_FORCE_CLOSE":
            # Canonical arbitration needs one concrete identity; the resolver below
            # still builds the complete close plan from every open S6 PositionLot.
            open_lots = tuple(
                lot for lot in multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id and lot.strategy_id == "track6_daily_tail_insurance"
                and lot.remaining_quantity > 0
            )
            if not open_lots or open_lots[0].instrument_identity is None:
                raise ValueError("TRACK6_FORCE_CLOSE_OPEN_LOT_IDENTITY_REQUIRED")
            return open_lots[0].instrument_identity
        resolved_asset_type = str(asset_type or proposal.asset_type).upper()
        if resolved_asset_type == "FUTURES":
            if synthetic_runtime_sources is not None:
                from contracts.futures_identity_source_port import (
                    FuturesInstrumentIdentity,
                )
                # Synthetic replay ticks expose the underlying as a MarketTick,
                # which intentionally has no broker futures contract field. Preserve
                # each strategy's validation product: Track4 hedges Mini, while the
                # other existing synthetic futures routes remain Standard.
                strategy_id = getattr(getattr(evaluation, "context", None), "strategy_id", None)
                product_type = (
                    FuturesProductType.MINI
                    if strategy_id == "track4_gamma_scalping"
                    else FuturesProductType.STANDARD
                )
                multiplier = KRXFuturesContractSpecSource.get(product_type).contract_multiplier
                observed_symbol = str(
                    getattr(tick, "underlying_symbol", None)
                    or getattr(tick, "symbol", None)
                    or getattr(tick, "instrument_id", "")
                ).strip()
                if not observed_symbol:
                    raise ValueError("VIRTUAL_SYNTHETIC_FUTURES_SYMBOL_REQUIRED")
                # Keep the synthetic Futures identity distinct from the option
                # replay tick symbol so VSSF cannot mark a Futures position with
                # an option premium from the shared synthetic MarketTick.
                futures_symbol = f"{observed_symbol}_FUTURES"
                return FuturesInstrumentIdentity(
                    instrument_id=futures_symbol,
                    symbol=futures_symbol,
                    product_type=product_type,
                    contract_multiplier=multiplier,
                    identity_source="SYNTHETIC:high-speed-market-model-v2",
                )
            if futures_identity_source is None:
                raise ValueError("VIRTUAL_AUTHORITATIVE_FUTURES_IDENTITY_SOURCE_REQUIRED")
            timestamp = (getattr(tick, "timestamp", None) or getattr(tick, "observed_at", None)) if tick is not None else None
            if not timestamp:
                raise ValueError("VIRTUAL_AUTHORITATIVE_FUTURES_AS_OF_REQUIRED")
            return futures_identity_source.identity_for_as_of(datetime.fromisoformat(str(timestamp)))
        if tick is None or not tick.expiry or not proposal.option_type or proposal.strike is None:
            raise ValueError("VIRTUAL_AUTHORITATIVE_OPTION_IDENTITY_INPUT_REQUIRED")
        observed_candidates = tuple(dict.fromkeys(
            str(value).strip()
            for value in (
                getattr(tick, "instrument_id", None),
                getattr(tick, "symbol", None),
            )
            if value
        ))
        identity = None
        if synthetic_runtime_sources is None:
            for observed_symbol in observed_candidates:
                observed_identity = bootstrap.bundle.option_master.get_contract_identity(observed_symbol)
                if observed_identity is None:
                    continue
                same_target = (
                    str(observed_identity.option_type).upper() == str(proposal.option_type).upper()
                    and Decimal(str(observed_identity.strike)) == Decimal(str(proposal.strike))
                )
                if same_target:
                    identity = observed_identity
                    break
        if identity is None and any(item is not None for item in (
            validation_only_track2_runtime_adapter,
            validation_only_track6_execution_gate,
            validation_only_s8_runtime_adapter,
            validation_only_s7_runtime_adapter,
            validation_only_s9_runtime_adapter,
            s4_option_policy,
        )):
            # Execution validation may only route an identity already present in the
            # manifest-adapted dataset Option Master. Never invoke the synthetic
            # fallback identity generator for an unlisted contract.
            requested_expiry = str(tick.expiry).replace("-", "")[:8]
            identity = next((
                candidate for candidate in bootstrap.bundle.option_master.list_contract_identities()
                if str(candidate.expiry).replace("-", "")[:8] == requested_expiry
                and str(candidate.option_type).upper() == str(proposal.option_type).upper()
                and candidate.strike is not None
                and Decimal(str(candidate.strike)) == Decimal(str(proposal.strike))
                and str(getattr(candidate, "shrn_iscd", "")).startswith("SYNTHETIC_CONTRACT:")
            ), None)
        elif identity is None:
            identity = bootstrap.bundle.option_master.find_contract_identity(
                tick.expiry, proposal.option_type, proposal.strike
            )
        if identity is None or not identity.shrn_iscd:
            raise ValueError("VIRTUAL_AUTHORITATIVE_OPTION_IDENTITY_NOT_FOUND")
        if identity.contract_multiplier is None:
            raise ValueError("VIRTUAL_AUTHORITATIVE_OPTION_MULTIPLIER_REQUIRED")
        return OptionInstrumentIdentity(
            instrument_id=(identity.stnd_iscd or identity.shrn_iscd),
            symbol=identity.shrn_iscd,
            expiry=identity.expiry.replace("-", "")[:8],
            option_type=identity.option_type,
            strike=identity.strike,
            contract_multiplier=identity.contract_multiplier,
            identity_source=("SYNTHETIC:DERIVED_SCENARIO" if any(item is not None for item in (
                validation_only_track2_runtime_adapter,
                validation_only_s7_runtime_adapter,
                validation_only_s8_runtime_adapter,
                validation_only_s9_runtime_adapter,
            )) or s4_option_policy is not None else "OPTION_MASTER"),
        )

    def context_builder(tick, state):
        observed_at = datetime.fromisoformat(tick.timestamp)
        if historical_observation_option_source is not None:
            historical_observation_option_source.set_as_of(observed_at)
        if synthetic_runtime_sources is not None:
            synthetic_runtime_sources.set_tick(tick)
        return provider.build(tick, state, bootstrap.bundle.account)

    track2_plan_adapter = Track2ExecutionPlanAdapter()
    track2_basis_source = None
    track2_metrics_source = None
    track2_volume_profile_source = None
    track2_market_observation_sink = None
    if synthetic_runtime_sources is None:
        track2_basis_source = KISBasisSource()
        track2_metrics_source = KISTrack2MarketMetricsSource()
        track2_volume_profile_source = KISVolumeProfileSource()
        track2_market_observation_sink = KISTrack2MarketObservationSink(
            basis_source=track2_basis_source,
            metrics_source=track2_metrics_source,
            volume_profile_source=track2_volume_profile_source,
        )
    track2_option_contract_source = (
        validation_only_track2_runtime_adapter.create_option_contract_source(bootstrap.bundle.option_master)
        if validation_only_track2_runtime_adapter is not None
        else Track2OptionContractSource(bootstrap.bundle.option_master)
    )
    if validation_only_track2_runtime_adapter is not None:
        validation_only_track2_runtime_adapter.bind_entry_plan_preflight(
            strategy=registry.get("track2_asymmetric_trap", "1.0"),
            contract_source=track2_option_contract_source,
            market=bootstrap.bundle.market,
        )
    track3_plan_adapter = Track3MultiLegExecutionPlanAdapter()
    futures_identity_source = None
    if synthetic_runtime_sources is None:
        try:
            futures_master = KisFuturesInstrumentMasterProvider(
                source_url=KIS_INDEX_MASTER_URL,
            ).current_mini_futures_source(underlying_short_code="2001")
            futures_identity_source = KisFuturesIdentitySource(
                futures_master,
                FuturesTargetConfiguration(
                    underlying_short_code="2001",
                    product_type=FuturesProductType.MINI,
                ),
            )
        except Exception as exc:
            # Keep the Virtual runtime available, but never fall back to a stale local master.
            logger.warning("VIRTUAL_FUTURES_IDENTITY_SOURCE_UNAVAILABLE: %s", exc)
    completed_s9_execution_results: set[tuple] = set()
    delivered_s9_strategy_callbacks: set[tuple] = set()
    completed_s7_s8_execution_results: set[tuple] = set()
    delivered_s7_s8_strategy_callbacks: set[tuple] = set()

    def on_multi_leg_execution_result(plan, result):
        is_s9 = plan.strategy_id == "track9_event_overnight_insurance"
        is_s7_s8 = (
            (validation_only_s7_runtime_adapter is not None
             and plan.strategy_id == "track7_volatility_skew_weekly_insurance")
            or (validation_only_s8_runtime_adapter is not None
                and plan.strategy_id == "track8_macro_regime_monthly_strangle")
        )
        callback_key = None
        if is_s9:
            result = replace(result, reports=multi_leg_bridge.group_reports(result.group_id))
            callback_key = _track9_execution_result_callback_key(plan, result)
            if callback_key in completed_s9_execution_results:
                return
            if callback_key not in delivered_s9_strategy_callbacks:
                strategy_hub.on_execution_result(plan.strategy_id, plan.purpose or "", result)
                delivered_s9_strategy_callbacks.add(callback_key)
        elif is_s7_s8:
            callback_key = (plan.strategy_id, *_track9_execution_result_callback_key(plan, result))
            if callback_key in completed_s7_s8_execution_results:
                return
            if callback_key not in delivered_s7_s8_strategy_callbacks:
                strategy_hub.on_execution_result(plan.strategy_id, plan.purpose or "", result)
                delivered_s7_s8_strategy_callbacks.add(callback_key)
        else:
            strategy_hub.on_execution_result(plan.strategy_id, plan.purpose or "", result)
        if (validation_only_s8_runtime_adapter is not None
                and plan.strategy_id == "track8_macro_regime_monthly_strangle"
                and _should_release_validation_reservation_after_terminal_result(result)):
            # S8's validated profile permits one concurrent group; retain its
            # existing profile-scoped release-all contract (No.1884).
            validation_only_s8_runtime_adapter.release_all_groups()
        if (validation_only_s9_runtime_adapter is not None and plan.strategy_id == "track9_event_overnight_insurance" and _should_release_validation_reservation_after_terminal_result(result)):
            validation_only_s9_runtime_adapter.release_group(plan.group_id)
        if (validation_only_s7_runtime_adapter is not None and plan.strategy_id == "track7_volatility_skew_weekly_insurance"):
            group_has_open_lots = any(lot.run_id == run_id and lot.strategy_id == "track7_volatility_skew_weekly_insurance" and lot.group_id == plan.group_id and lot.remaining_quantity > 0 for lot in multi_leg_bridge.position_lot_store.open_lots())
            if _should_release_track7_validation_reservation(
                result, group_has_open_lots=group_has_open_lots,
            ):
                validation_only_s7_runtime_adapter.release_group(plan.group_id)
        if is_s9:
            completed_s9_execution_results.add(callback_key)
        elif is_s7_s8:
            completed_s7_s8_execution_results.add(callback_key)
        if (validation_only_track6_execution_gate is not None
                and validation_only_track6_lifecycle_config is not None
                and plan.strategy_id == "track6_daily_tail_insurance"):
            lifecycle = getattr(strategy, "lifecycle", None)
            if (bool(getattr(result, "position_flat", False))
                    and int(getattr(result, "pending_legs", 0) or 0) == 0):
                validation_only_track6_execution_gate.release_group(plan.group_id)
            elif lifecycle is not None and any(lifecycle.snapshot.filled_quantity.values()):
                put_identity = getattr(strategy.state, "put_instrument_identity", None)
                call_identity = getattr(strategy.state, "call_instrument_identity", None)
                if put_identity is not None and call_identity is not None and lifecycle.snapshot.group_id:
                    premiums = {}
                    for leg, identity in (("put", put_identity), ("call", call_identity)):
                        quantity = int(lifecycle.snapshot.filled_quantity.get(leg, 0) or 0)
                        price = lifecycle.snapshot.average_fill_price.get(leg)
                        if quantity > 0 and price is not None and lifecycle.snapshot.client_order_ids.get(leg):
                            premiums[leg] = {
                                "client_order_id": lifecycle.snapshot.client_order_ids[leg],
                                "instrument_id": identity.instrument_id,
                                "premium_krw": str(Decimal(str(price)) * Decimal(str(identity.contract_multiplier)) * quantity),
                                "premium_points": str(price),
                                "contract_multiplier_krw": str(identity.contract_multiplier),
                                "quantity": quantity,
                            }
                    if premiums:
                        # Execution callbacks are keyed to the plan group; lifecycle may already have rolled to the next trading date.
                        validation_only_track6_execution_gate.sync_group_reservation(plan.group_id, premiums)
        if track6_outbox_store is not None and plan.strategy_id == "track6_daily_tail_insurance":
            for report in tuple(getattr(result, "reports", ()) or ()):
                track6_outbox_store.record_execution_result(report)

        if is_s9:
            completed_s9_execution_results.add(callback_key)

    authoritative_freshness_provider = AuthoritativeOptionQuoteFreshnessProvider(
        option_master=bootstrap.bundle.option_master,
        evidence_provider=(
            lambda _plan, _leg, _identity, command: (
                historical_observation_option_source.get_freshness_evidence(
                    str(command.broker_symbol or command.instrument_id or "")
                ) if historical_observation_option_source is not None else None
            )
        ),
    )
    s4_synthetic_freshness_provider = (
        S4ValidationOnlyFreshnessProvider(
            option_master=bootstrap.bundle.option_master,
            market=bootstrap.bundle.market,
            synthetic_sources=synthetic_runtime_sources,
            max_age_seconds=int(s4_option_policy["synthetic_quote_freshness_seconds"]),
        )
        if s4_option_policy is not None and synthetic_runtime_sources is not None else None
    )
    def validation_freshness_verdict(plan, leg, identity, command):
        if validation_only_track2_runtime_adapter is not None and plan.strategy_id == "track2_asymmetric_trap":
            return validation_only_track2_runtime_adapter.freshness_verdict(plan=plan, leg=leg, identity=identity, command=command, option_master=bootstrap.bundle.option_master, market=bootstrap.bundle.market, synthetic_sources=synthetic_runtime_sources)
        if validation_only_s8_runtime_adapter is not None and plan.strategy_id == "track8_macro_regime_monthly_strangle":
            return validation_only_s8_runtime_adapter.freshness_verdict(plan=plan, identity=identity, command=command, option_master=bootstrap.bundle.option_master, market=bootstrap.bundle.market, synthetic_sources=synthetic_runtime_sources)
        if validation_only_s9_runtime_adapter is not None and plan.strategy_id == "track9_event_overnight_insurance":
            return validation_only_s9_runtime_adapter.freshness_verdict(plan=plan, identity=identity, command=command, option_master=bootstrap.bundle.option_master, market=bootstrap.bundle.market, synthetic_sources=synthetic_runtime_sources)
        if validation_only_s7_runtime_adapter is not None and plan.strategy_id == "track7_volatility_skew_weekly_insurance":
            return validation_only_s7_runtime_adapter.freshness_verdict(plan=plan, identity=identity, command=command, option_master=bootstrap.bundle.option_master, market=bootstrap.bundle.market, synthetic_sources=synthetic_runtime_sources)
        if s4_synthetic_freshness_provider is not None and plan.strategy_id == "track4_gamma_scalping":
            return s4_synthetic_freshness_provider(plan, leg, identity, command)
        return authoritative_freshness_provider(plan, leg, identity, command)
    track6_freshness_provider = (
        Track6SyntheticFreshnessProvider(
            option_master=bootstrap.bundle.option_master,
            market=bootstrap.bundle.market,
            max_age_seconds=validation_only_track6_execution_gate.evidence.max_quote_age_seconds,
            synthetic_sources=synthetic_runtime_sources,
        ) if validation_only_track6_execution_gate is not None else None
    )

    def freshness_verdict_provider(plan, leg, identity, command):
        # Track6's quote policy is strategy-scoped and must not shadow
        # S2/S7/S8/S9 freshness providers in a shared Runtime.
        if plan.strategy_id == "track6_daily_tail_insurance" and track6_freshness_provider is not None:
            return track6_freshness_provider(plan, leg, identity, command)
        return validation_freshness_verdict(plan, leg, identity, command)
    def _validate_s9_group_with_live_position_lots(plan, prepared) -> None:
        # Resolve the shared Bridge store at validation time; a cached S9
        # input/store reference can predate a checkpoint restore.
        return validation_only_s9_runtime_adapter.validate_group_with_position_lot_store(
            plan,
            prepared,
            position_lot_store=multi_leg_bridge.position_lot_store,
        )

    multi_leg_bridge = VirtualMultiLegExecutionBridge(
        bundle=bootstrap.bundle,
        run_id=run_id,
        option_master=bootstrap.bundle.option_master,
        futures_identity_source=futures_identity_source,
        option_expiry_source=expiry_source,
        risk_guard_status_source=(risk_guard_status_source or synthetic_runtime_sources),
        execution_result_callback=on_multi_leg_execution_result,
        freshness_verdict_provider=freshness_verdict_provider,
        validation_only_track6_outbox_store=track6_outbox_store,
        validation_only_s9_state_store=(
            validation_only_s9_runtime_adapter.durable_state_store
            if validation_only_s9_runtime_adapter is not None else None
        ),
        validation_only_s9_reconcile_callback=(
            validation_only_s9_runtime_adapter.reconcile_group
            if validation_only_s9_runtime_adapter is not None else None
        ),
        validation_only_dynamic_risk_gate_adapter=validation_only_dynamic_risk_gate_adapter,
        validation_only_portfolio_risk_engine=validation_only_portfolio_risk_engine,
        validation_only_track2_identity_validator=(
            validation_only_track2_runtime_adapter.validate_execution_identity
            if validation_only_track2_runtime_adapter is not None
            and bool(getattr(validation_only_track2_runtime_adapter, "quote_scenario_rows", ()))
            else None
        ),
        validation_only_track2_pnl_evidence_provider=(
            (lambda **kwargs: validation_only_track2_runtime_adapter.pnl_evidence(
                **kwargs, market=bootstrap.bundle.market,
                synthetic_sources=synthetic_runtime_sources,
            ))
            if validation_only_track2_runtime_adapter is not None
            and bool(getattr(validation_only_track2_runtime_adapter, "quote_scenario_rows", ()))
            else None
        ),
        validation_order_gate=(
            ValidationOnlyCompositeOrderGate(
                gates_by_strategy_id={
                    strategy_id: (
                        _validate_s9_group_with_live_position_lots
                        if strategy_id == "track9_event_overnight_insurance"
                        else adapter.validate_group
                    )
                    for strategy_id, adapter in (
                        ("track6_daily_tail_insurance", validation_only_track6_execution_gate),
                        ("track7_volatility_skew_weekly_insurance", validation_only_s7_runtime_adapter),
                        ("track8_macro_regime_monthly_strangle", validation_only_s8_runtime_adapter),
                        ("track9_event_overnight_insurance", validation_only_s9_runtime_adapter),
                    )
                    if adapter is not None
                },
                ungated_strategy_ids=selected_ids - {
                    strategy_id
                    for strategy_id, adapter in (
                        ("track6_daily_tail_insurance", validation_only_track6_execution_gate),
                        ("track7_volatility_skew_weekly_insurance", validation_only_s7_runtime_adapter),
                        ("track8_macro_regime_monthly_strangle", validation_only_s8_runtime_adapter),
                        ("track9_event_overnight_insurance", validation_only_s9_runtime_adapter),
                    )
                    if adapter is not None
                },
            )
            if any(adapter is not None for adapter in (
                validation_only_track6_execution_gate,
                validation_only_s7_runtime_adapter,
                validation_only_s8_runtime_adapter,
                validation_only_s9_runtime_adapter,
            )) else None
        ),
    )
    u16_bridge_ports = None
    u16_runtime_coordinator = None
    u16_runtime_store = None
    if validation_only_track2_runtime_adapter is not None and validation_only_u16_quote_policy is not None:
        import hashlib
        state_dir = Path("data/validation_state")
        state_dir.mkdir(parents=True, exist_ok=True)
        run_key = hashlib.sha256(str(run_id).encode("utf-8")).hexdigest()[:20]
        u16_runtime_store = SqliteTrack2U16RuntimeStore(
            state_dir / f"track2_u16_{run_key}.sqlite3"
        )
        u16_bridge_ports = ValidationOnlyU16VirtualBridgePorts(
            validation_only=True,
            bridge=multi_leg_bridge,
            entry_plan_provider=multi_leg_bridge.get_group_plan,
            quote_policy=validation_only_u16_quote_policy,
            repair_price_resolver=validation_only_u16_repair_price_resolver,
        )
        u16_runtime_coordinator = ValidationOnlyU16RuntimeCoordinator(
            validation_only=True,
            submit_repair=u16_bridge_ports.submit_repair,
            submit_flatten=u16_bridge_ports.submit_flatten,
            state_store=u16_runtime_store,
        )

    def track1_fence_type_source():
        # Strategy 1 v1.2.0 is direction-agnostic and no longer stores the
        # legacy active_fence_type/market_opened state fields.
        return None



    track9_option_contract_source = None
    from application.composition.track5_option_contract_source import Track5ValidationOnlyOrderBookSource

    shared_option_orderbook_source = (
        validation_only_track2_runtime_adapter.create_option_orderbook_source(synthetic_runtime_sources)
        if synthetic_runtime_sources is not None
        and validation_only_track2_runtime_adapter is not None
        and callable(getattr(validation_only_track2_runtime_adapter, "create_option_orderbook_source", None))
        else synthetic_runtime_sources if synthetic_runtime_sources is not None else historical_observation_option_source
    )
    track5_option_orderbook_source = (
        Track5ValidationOnlyOrderBookSource(
            shared_option_orderbook_source,
            synthetic_runtime_sources,
            max_quote_age_seconds=int(getattr(synthetic_runtime_sources, "max_quote_age_seconds", 5)),
        )
        if synthetic_runtime_sources is not None
        else shared_option_orderbook_source
    )

    provider = StandardRuntimeInputProvider(
        bootstrap.bundle.market,
        track9_fee_ledger=fee_ledger,
        track9_margin_read_model=margin_read_model,
        run_id=run_id,
        option_expiry_source=expiry_source,
        trading_calendar=market_calendar_hub,
        option_master=bootstrap.bundle.option_master,
        track6_option_mark_max_age_seconds=(
            track6_validation_gate_evidence.max_quote_age_seconds
            if track6_validation_gate_evidence is not None else None
        ),
        track2_option_iv_source=(
            validation_only_track2_runtime_adapter.create_option_iv_source(synthetic_runtime_sources)
            if synthetic_runtime_sources is not None
            and validation_only_track2_runtime_adapter is not None
            and callable(getattr(validation_only_track2_runtime_adapter, "create_option_iv_source", None))
            else synthetic_runtime_sources if synthetic_runtime_sources is not None else track2_option_iv_source
        ),
        track2_option_iv_max_age_seconds=(0 if synthetic_runtime_sources is not None else None),
        track4_greeks_provider=track4_greeks_provider,
        track4_position_source=(
            ValidationOnlyS4RuntimePositionSource(
                multi_leg_bridge, run_id=run_id,
                require_straddle_pair=(s4_option_policy is not None),
            )
            if s4_runtime_approval is not None else None
        ),
        track4_max_hedge_qty=(int(s4_runtime_approval["s4"]["max_hedge_quantity"]) if s4_runtime_approval is not None else None),
        track4_option_entry_enabled=(s4_option_policy is not None),
        track4_option_entry_base_vol=(Decimal(str(s4_option_policy["synthetic_base_vol_reference"])) if s4_option_policy is not None else None),
        track4_validation_only_straddle_greeks_provider=(synthetic_runtime_sources if s4_option_policy is not None else None),
        option_orderbook_source=shared_option_orderbook_source,
        track5_option_orderbook_source=track5_option_orderbook_source,
        volume_profile_source=(synthetic_runtime_sources if synthetic_runtime_sources is not None else track2_volume_profile_source),
        basis_source=(synthetic_runtime_sources if synthetic_runtime_sources is not None else track2_basis_source),
        track2_metrics_source=(synthetic_runtime_sources if synthetic_runtime_sources is not None else track2_metrics_source),
        track9_iv_event_materializer=track9_iv_event_materializer,
        track9_atm_iv_source=track9_atm_iv_source,
        track7_order_timeout_source=(synthetic_runtime_sources if synthetic_runtime_sources is not None else getattr(bootstrap.bundle, "track7_order_timeout_source", None)),
        track7_support_resistance_source=(synthetic_runtime_sources if synthetic_runtime_sources is not None else getattr(bootstrap.bundle, "track7_support_resistance_source", None)),
        risk_guard_status_source=(risk_guard_status_source if risk_guard_status_source is not None else synthetic_runtime_sources),
        track3_runtime_input_source=track3_source,
        track6_option_contract_source=Track6OptionContractSource(bootstrap.bundle.option_master),
        track6_first_rank=(validation_only_track6_lifecycle_config.first_rank
                           if validation_only_track6_lifecycle_config is not None else None),
        track7_option_contract_source=Track7OptionContractSource(bootstrap.bundle.option_master),
        track8_option_contract_source=Track8OptionContractSource(bootstrap.bundle.option_master),
        validation_only_s8_runtime_adapter=validation_only_s8_runtime_adapter,
        validation_only_s9_runtime_adapter=validation_only_s9_runtime_adapter,
        track9_position_lot_store=multi_leg_bridge.position_lot_store,
        validation_only_portfolio_mode=validation_only_portfolio_mode,
        track9_option_contract_source=track9_option_contract_source,
        kospi200_daily_source=kospi200_daily_source,
        track6_volatility_source=track6_volatility_source,
        track1_fence_type_source=track1_fence_type_source,
        track1_position_lot_store=multi_leg_bridge.position_lot_store,
        track1_option_delta_source=historical_observation_option_source,
        validation_only_track1_input_adapter=validation_only_track1_input_adapter,
        strategy_keys=tuple(
            key[0] if isinstance(key, tuple) else str(key)
            for key in selected_keys
        ),
    )
    if validation_only_s9_runtime_adapter is not None:
        # Bind S9 close validation to the exact PositionLotStore owned by the
        # shared VirtualMultiLegExecutionBridge; cached input lots can be stale
        # after a later S9 group opens or a checkpoint is restored.
        validation_only_s9_runtime_adapter.bind_position_lot_store(
            multi_leg_bridge.position_lot_store
        )
    if stage9_runtime_approval is not None:
        if "Strategy_3_StatArb" in selected_ids:
            provider.track3.validation_only_synthetic = True
        if "track5_gap_divergence" in selected_ids:
            provider.validation_only_s5_policy_approved = True
    if synthetic_runtime_sources is not None:
        provider.track9_event_source = synthetic_runtime_sources
        from environments.high_speed.synthetic_runtime_sources import (
            SyntheticEventRiskSource,
        )
        provider.track9_event_risk_source = SyntheticEventRiskSource(synthetic_runtime_sources)

    provider.track9_position_execution_source = VirtualTrack9PositionExecutionReadModel(multi_leg_bridge)
    provider.track2_market_observation_sink = track2_market_observation_sink

    execution_resolvers = ExecutionMultiLegResolverRegistry(
        registry.definitions_by_strategy_id(selected_keys)
    )

    def has_open_lots_for_close(strategy_id, *, asset_type=None, option_type=None, strike=None, expiry=None, leg_id_prefix=None):
        for lot in multi_leg_bridge.position_lot_store.open_lots():
            if lot.run_id != run_id or lot.strategy_id != strategy_id or int(lot.remaining_quantity) <= 0:
                continue
            identity = getattr(lot, "instrument_identity", None)
            if asset_type == "OPTION" and not isinstance(identity, OptionInstrumentIdentity):
                continue
            if asset_type == "FUTURES" and not isinstance(identity, FuturesInstrumentIdentity):
                continue
            if option_type and str(getattr(identity, "option_type", "")).upper() != str(option_type).upper():
                continue
            if strike is not None:
                observed_strike = getattr(identity, "strike", None)
                if observed_strike is None or Decimal(str(observed_strike)) != Decimal(str(strike)):
                    continue
            if expiry and str(getattr(identity, "expiry", "")) != str(expiry):
                continue
            if leg_id_prefix and not str(getattr(lot, "leg_id", "")).startswith(str(leg_id_prefix)):
                continue
            return True
        return False

    def resolve_track2(evaluation, canonical):
        proposal = getattr(evaluation.result, "execution_proposal", None)
        if proposal is not None and str(getattr(proposal, "tag_id", "")).upper() == "TRAP_CLOSE":
            if not has_open_lots_for_close("track2_asymmetric_trap"):
                return None
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track2_asymmetric_trap",
                purpose="TRAP_CLOSE",
            )
        analytics = evaluation.context.analytics
        if analytics is None:
            raise ValueError("TRACK2_MULTI_LEG_ANALYTICS_REQUIRED")
        active = analytics.get("volatility.active")
        base = analytics.get("volatility.base")
        if active is None or base is None or getattr(active, "value", None) is None or getattr(base, "value", None) is None:
            raise ValueError("TRACK2_MULTI_LEG_VOLATILITY_REQUIRED")
        market_state = evaluation.context.market_state
        if market_state is None or "KOSPI200" not in market_state.ticks:
            raise ValueError("TRACK2_UNDERLYING_PRICE_REQUIRED")
        underlying = Decimal(str(market_state.ticks["KOSPI200"].price))
        expiry = track2_option_contract_source.nearest_expiry(as_of=market_state.as_of.date())
        selection = track2_option_contract_source.select(expiry=expiry, current_price=underlying)
        group_id = f"{run_id}-{canonical.signal_id}"
        plan = track2_plan_adapter.build_plan(
            approved_signal=canonical,
            strategy=registry.get("track2_asymmetric_trap", "1.0"),
            current_atm=selection.atm_strike,
            active_vol=float(active.value), base_vol=float(base.value), group_id=group_id,
        )
        bound_legs = []
        for leg in plan.legs:
            identity = track2_option_contract_source.resolve_identity(
                expiry=selection.expiry,
                option_type=leg.option_type,
                strike=Decimal(str(leg.strike)),
            )
            bound_legs.append(replace(
                leg,
                instrument_identity=OptionInstrumentIdentity(
                    instrument_id=identity.shrn_iscd,
                    symbol=identity.shrn_iscd,
                    expiry=identity.expiry,
                    option_type=identity.option_type,
                    strike=identity.strike,
                    contract_multiplier=Decimal(str(identity.contract_multiplier)),
                    identity_source=("SYNTHETIC:DERIVED_SCENARIO" if validation_only_track2_runtime_adapter is not None else "OPTION_MASTER"),
                ),
            ))
        return replace(plan, legs=tuple(bound_legs))

    def resolve_track3(evaluation, canonical):
        proposal = getattr(evaluation.result, "execution_proposal", None)
        if proposal is not None and str(getattr(proposal, "tag_id", "")).upper() == "CLOSE_STAT_ARB":
            if not has_open_lots_for_close("Strategy_3_StatArb"):
                track3_strategy = registry.get("Strategy_3_StatArb", "1.0")
                reconcile = getattr(track3_strategy, "on_no_open_lots_close", None)
                if callable(reconcile):
                    reconcile()
                return NoExecutionPlanRequired("TRACK3_CLOSE_WITHOUT_OPEN_LOTS")
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="Strategy_3_StatArb",
                purpose="CLOSE_STAT_ARB",
            )
        group_id = f"{run_id}-{canonical.signal_id}"
        observed_symbol = str(
            getattr(canonical, "instrument_id", None)
            or getattr(canonical, "symbol", None)
            or ""
        ).strip()
        if not observed_symbol:
            raise ValueError("TRACK3_WS_FUTURES_SYMBOL_REQUIRED")
        if synthetic_runtime_sources is not None:
            if stage9_runtime_approval is None:
                raise ValueError("A23_STAGE9_S3_APPROVAL_PROFILE_REQUIRED")
            s3_policy = stage9_runtime_approval["s3"]
            market_tick = next(iter(evaluation.context.market_state.ticks.values()))
            observed_identity = identity(evaluation, market_tick, asset_type="FUTURES")
            cash_identity = SyntheticCashBasketIdentity(
                instrument_id=str(s3_policy["cash_basket_identity"]),
                symbol="KOSPI200_CASH_BASKET",
                unit_multiplier=Decimal(str(s3_policy["cash_unit_multiplier"])),
                identity_source=str(s3_policy["identity_source"]),
            )
            cash_price = Decimal(str(s3_policy["cash_proxy_price_krw"]))
            futures_price = Decimal(str(getattr(bootstrap.bundle.market, "futures_price", 0) or getattr(market_tick, "price", 0)))
            if futures_price <= 0:
                raise ValueError("TRACK3_SYNTHETIC_FUTURES_QUOTE_REQUIRED")
            # This quote is a declared synthetic validation fixture only. It is not
            # sent to KIS or used to enable live/broker order submission.
            bootstrap.bundle.market.register_replay_cash_basket_quote(
                instrument_id=cash_identity.instrument_id,
                bid=float(cash_price), ask=float(cash_price), last=float(cash_price),
                timestamp=_track3_market_state_timestamp(market_tick, evaluation.context.market_state),
                unit_multiplier=float(cash_identity.unit_multiplier),
                source=cash_identity.identity_source,
            )
            class _SyntheticHedgeIdentitySource:
                def current_identity(self):
                    return observed_identity
                def identity_for_observed_symbol(self, _symbol):
                    return observed_identity
            hedge_source = _SyntheticHedgeIdentitySource()
        else:
            if futures_identity_source is None:
                raise ValueError("TRACK3_HEDGE_IDENTITY_SOURCE_REQUIRED")
            hedge_source = Track3HedgeIdentitySource(futures_identity_source)
            observed_identity = hedge_source.identity_for_observed_symbol(observed_symbol)
        return track3_plan_adapter.build_plan(
            strategy_id="Strategy_3_StatArb", group_id=group_id,
            side=canonical.side.value, quantity=canonical.qty,
            identity=observed_identity,
            hedge_identity_source=hedge_source,
            cash_basket_identity=(cash_identity if synthetic_runtime_sources is not None else None),
            futures_price=(futures_price if synthetic_runtime_sources is not None else None),
            cash_price=(cash_price if synthetic_runtime_sources is not None else None),
            cash_beta=(Decimal(str(stage9_runtime_approval["s3"]["cash_proxy_beta"]))
                       if synthetic_runtime_sources is not None and stage9_runtime_approval is not None else Decimal("1")),
            validation_only_synthetic=(synthetic_runtime_sources is not None and stage9_runtime_approval is not None),
        )

    def futures_identity_for_evaluation(evaluation):
        if synthetic_runtime_sources is not None:
            market_state = evaluation.context.market_state
            if market_state is None or not market_state.ticks:
                raise ValueError("FUTURES_MARKET_TICK_REQUIRED")
            observed_identity = identity(evaluation, next(iter(market_state.ticks.values())), asset_type="FUTURES")
            if not isinstance(observed_identity, FuturesInstrumentIdentity):
                raise ValueError("FUTURES_AUTHORITATIVE_IDENTITY_REQUIRED")
            return observed_identity
        return require_futures_identity(futures_identity_source)

    def build_futures_single_leg_plan(strategy_id, evaluation, canonical, *, group_id, purpose):
        instrument_identity = futures_identity_for_evaluation(evaluation)
        return MultiLegExecutionPlan(
            group_id=group_id,
            strategy_id=strategy_id,
            purpose=purpose,
            legs=(ExecutionLeg(
                leg_id=f"futures-{str(getattr(canonical, 'tag_id', '') or purpose).lower()}",
                side=canonical.side.value,
                quantity=int(canonical.qty),
                position_role="NONE",
                instrument_identity=instrument_identity,
            ),),
        )

    def resolve_track1(evaluation, canonical):
        proposal = getattr(evaluation.result, "execution_proposal", None)
        if proposal is None or str(getattr(proposal, "asset_type", "")).upper() != "FUTURES":
            return None
        tag = str(getattr(proposal, "tag_id", "") or "").upper()
        if tag == "FUTURES_UNWIND":
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="TRACK1_TAIL_DEFENSE",
                purpose="FUTURES_UNWIND",
            )
        return build_futures_single_leg_plan(
            "TRACK1_TAIL_DEFENSE", evaluation, canonical,
            group_id=f"{run_id}-TRACK1_TAIL_DEFENSE-FUTURES-HEDGE",
            purpose=tag or "FUTURES_HEDGE",
        )

    def resolve_track4(evaluation, canonical):
        proposal = getattr(evaluation.result, "execution_proposal", None)
        if proposal is None:
            return None
        asset_type = str(getattr(proposal, "asset_type", "")).upper()
        tag = str(getattr(proposal, "tag_id", "") or "").upper()
        if asset_type == "OPTION":
            if s4_option_policy is None:
                raise ValueError("S4_OPTION_EXECUTION_REQUIRES_STAGE11_SYNTHETIC_APPROVAL")
            if tag == "S4_OPTION_ENTRY":
                payload = getattr(getattr(evaluation.context, "input", None), "payload", None)
                expiry = getattr(payload, "option_expiry", None)
                strike = Decimal(str(getattr(proposal, "strike", 0)))
                canonical_symbol = str(getattr(canonical, "symbol", "") or "")
                if (
                    not expiry or strike <= 0
                    or not canonical_symbol.startswith("SYNTHETIC_CONTRACT:")
                ):
                    raise ValueError("S4_OPTION_ENTRY_SYNTHETIC_CANONICAL_IDENTITY_REQUIRED")
                return build_s4_long_straddle_entry_plan(
                    option_master=bootstrap.bundle.option_master,
                    run_id=run_id,
                    expiry=str(expiry),
                    strike=strike,
                    anchor_instrument_id=canonical_symbol,
                )
            if tag == "S4_OPTION_TERMINAL_EXIT":
                return build_s4_terminal_exit_plan(multi_leg_bridge=multi_leg_bridge)
            raise ValueError(f"S4_OPTION_EXECUTION_TAG_UNSUPPORTED:{tag}")
        if asset_type != "FUTURES":
            return None
        if tag in {"UNWIND_FUT_HEDGE", "PROFIT_TAKEN_TRAILING_STOP"}:
            if not has_open_lots_for_close("track4_gamma_scalping"):
                return None
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track4_gamma_scalping",
                purpose=tag,
            )
        if tag == "GAMMA_REBALANCE_CLOSE":
            if not has_open_lots_for_close("track4_gamma_scalping", asset_type="FUTURES"):
                return None
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track4_gamma_scalping",
                purpose=tag,
                asset_type="FUTURES",
            )
        return build_futures_single_leg_plan(
            "track4_gamma_scalping", evaluation, canonical,
            group_id=f"{run_id}-track4_gamma_scalping-FUTURES-HEDGE",
            purpose=tag or "GAMMA_REBALANCE",
        )

    def resolve_track6(evaluation, canonical):
        proposal = getattr(evaluation.result, "execution_proposal", None)
        if proposal is not None and str(getattr(proposal, "side", "")).upper() == "SELL":
            tag = str(getattr(proposal, "tag_id", "") or "DAILY_TAIL_INSURANCE_CLOSE")
            close_scope = {}
            if tag in {"DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_CALL"}:
                close_scope = {
                    "option_type": str(getattr(proposal, "option_type", "") or ""),
                    "strike": Decimal(str(proposal.strike)),
                }
            if not has_open_lots_for_close(
                "track6_daily_tail_insurance", asset_type="OPTION",
                option_type=close_scope.get("option_type"), strike=close_scope.get("strike"),
            ):
                return None
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track6_daily_tail_insurance",
                purpose=tag,
                asset_type="OPTION",
                **close_scope,
            )
        direction = str(getattr(evaluation.result, "direction", ""))
        if direction not in {"BUY_INSURANCE", "BUY_INSURANCE_OPPOSITE"}:
            return None
        strategy = registry.get("track6_daily_tail_insurance", "1.0")
        if strategy.sequential_lifecycle_enabled:
            group_id = f"{run_id}-track6-{strategy.state.bought_date or evaluation.context.analytics.as_of.strftime('%Y%m%d')}"
            return strategy.build_sequential_execution_plan(
                group_id, now=evaluation.context.analytics.as_of,
                client_order_id_factory=multi_leg_bridge._client_order_id,
            )
        return strategy.build_execution_plan(f"{run_id}-{canonical.signal_id}")

    def resolve_track7(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            raise ValueError("TRACK7_EXECUTION_PROPOSAL_REQUIRED")
        if str(getattr(proposal, "side", "")).upper() == "SELL":
            strategy = registry.get("track7_volatility_skew_weekly_insurance", "1.0")
            tag = str(getattr(proposal, "tag_id", "") or "")
            if tag in {"WEEKLY_INSURANCE_CLOSE_PUT", "WEEKLY_INSURANCE_CLOSE_CALL"}:
                close_option_type = str(getattr(proposal, "option_type", "") or "")
                close_strike = Decimal(str(proposal.strike))
                if not has_open_lots_for_close("track7_volatility_skew_weekly_insurance", asset_type="OPTION", option_type=close_option_type, strike=close_strike, expiry=strategy.state.expiry):
                    return None
                strategy.mark_exit_pending()
                return multi_leg_bridge.build_close_plan_from_open_lots(
                    strategy_id="track7_volatility_skew_weekly_insurance",
                    purpose=tag,
                    asset_type="OPTION",
                    option_type=str(getattr(proposal, "option_type", "") or ""),
                    strike=Decimal(str(proposal.strike)),
                    expiry=strategy.state.expiry,
                )
            if not has_open_lots_for_close("track7_volatility_skew_weekly_insurance", asset_type="OPTION"):
                return None
            expiry = strategy.state.expiry
            if not expiry:
                raise ValueError("TRACK7_TERMINAL_CLOSE_EXPIRY_REQUIRED")
            if not has_open_lots_for_close("track7_volatility_skew_weekly_insurance", asset_type="OPTION", expiry=expiry):
                return None
            strategy.mark_exit_pending()
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track7_volatility_skew_weekly_insurance",
                purpose="WEEKLY_INSURANCE_CLOSE",
                asset_type="OPTION",
                expiry=expiry,
            )
        strategy = registry.get("track7_volatility_skew_weekly_insurance", "1.0")
        if not isinstance(strategy, Track7VolatilitySkewWeeklyInsurance):
            raise ValueError("TRACK7_STRATEGY_REGISTRY_TYPE_REQUIRED")
        return strategy.build_execution_plan(f"{run_id}-{canonical.signal_id}", proposal=proposal)

    def resolve_track8(evaluation, canonical):
        proposal = getattr(evaluation.result, "execution_proposal", None)
        if proposal is not None and str(getattr(proposal, "side", "")).upper() == "SELL":
            strategy = registry.get("track8_macro_regime_monthly_strangle", "2.0")
            tag = str(getattr(proposal, "tag_id", "") or "")
            if tag in {"MONTHLY_STRANGLE_CLOSE_CALL", "MONTHLY_STRANGLE_CLOSE_PUT"}:
                if not has_open_lots_for_close("track8_macro_regime_monthly_strangle", asset_type="OPTION", option_type=str(getattr(proposal, "option_type", "") or ""), strike=Decimal(str(proposal.strike)), expiry=strategy.state.expiry):
                    return None
                return multi_leg_bridge.build_close_plan_from_open_lots(
                    strategy_id="track8_macro_regime_monthly_strangle",
                    purpose=tag,
                    asset_type="OPTION",
                    option_type=str(getattr(proposal, "option_type", "") or ""),
                    strike=Decimal(str(proposal.strike)),
                    expiry=strategy.state.expiry,
                )
            if not has_open_lots_for_close("track8_macro_regime_monthly_strangle", asset_type="OPTION"):
                return None
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track8_macro_regime_monthly_strangle",
                purpose="MONTHLY_STRANGLE_CLOSE",
            )
        strategy = registry.get("track8_macro_regime_monthly_strangle", "2.0")
        return strategy.build_execution_plan(
            f"{run_id}-{canonical.signal_id}", proposal=proposal
        )

    def resolve_track5(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            raise ValueError("TRACK5_EXECUTION_PROPOSAL_REQUIRED")
        strategy = registry.get("track5_gap_divergence", "2.0")
        if not isinstance(strategy, Track5GapDivergence):
            raise ValueError("TRACK5_STRATEGY_REGISTRY_TYPE_REQUIRED")
        tag = str(getattr(proposal, "tag_id", "") or "").upper()
        if str(getattr(proposal, "asset_type", "")).upper() == "FUTURES":
            if tag == "GAP_DIVERGENCE_FUTURES_FIRST_EXIT":
                if not has_open_lots_for_close("track5_gap_divergence", asset_type="FUTURES", leg_id_prefix="MINI_FUTURES_EXIT"):
                    return None
                return multi_leg_bridge.build_close_plan_from_open_lots(
                    strategy_id="track5_gap_divergence",
                    purpose="TRACK5_GAP_HEDGE_FUTURES_EXIT",
                    asset_type="FUTURES", leg_id_prefix="MINI_FUTURES_EXIT",
                )
            if tag == "GAP_DIVERGENCE_TERMINAL_EXIT":
                if not has_open_lots_for_close("track5_gap_divergence"):
                    return None
                return multi_leg_bridge.build_close_plan_from_open_lots(
                    strategy_id="track5_gap_divergence",
                    purpose="TRACK5_GAP_HEDGE_TERMINAL_EXIT",
                )
        if str(getattr(proposal, "asset_type", "")).upper() == "OPTION" and str(getattr(proposal, "side", "")).upper() == "SELL":
            if not has_open_lots_for_close("track5_gap_divergence", asset_type="OPTION", leg_id_prefix="OPTION_EXIT"):
                return None
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track5_gap_divergence",
                purpose="TRACK5_GAP_HEDGE_OPTION_EXIT",
                asset_type="OPTION", leg_id_prefix="OPTION_EXIT",
            )
        if str(getattr(proposal, "asset_type", "")).upper() == "OPTION" and str(getattr(proposal, "side", "")).upper() == "BUY":
            identity_source = str(getattr(canonical, "identity_source", "") or "")
            instrument_id = str(getattr(canonical, "instrument_id", "") or "")
            if not instrument_id or not identity_source.startswith("SYNTHETIC:"):
                raise ValueError("TRACK5_SYNTHETIC_OPTION_IDENTITY_REQUIRED")
            identity = OptionInstrumentIdentity(
                instrument_id=instrument_id,
                symbol=str(getattr(canonical, "symbol", "") or instrument_id),
                expiry=str(getattr(canonical, "expiry", "") or ""),
                option_type=str(getattr(getattr(canonical, "option_type", None), "value", getattr(canonical, "option_type", ""))),
                strike=Decimal(str(getattr(canonical, "strike", 0))),
                contract_multiplier=Decimal(str(getattr(canonical, "contract_multiplier", 0))),
                identity_source=identity_source,
            )
            if identity.option_type != proposal.option_type or identity.strike != proposal.strike:
                raise ValueError("TRACK5_OPTION_PROPOSAL_IDENTITY_MISMATCH")
            plan = strategy.build_execution_plan(
                f"{run_id}-{canonical.signal_id}",
                proposal=proposal,
            )
            return replace(
                plan,
                legs=tuple(replace(leg, instrument_identity=identity) for leg in plan.legs),
            )

        futures_identity = futures_identity_for_evaluation(evaluation)
        return strategy.build_execution_plan(
            f"{run_id}-{canonical.signal_id}",
            proposal=proposal,
            futures_identity=futures_identity,
        )

    def resolve_track9(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            raise ValueError("TRACK9_EXECUTION_PROPOSAL_REQUIRED")
        if str(getattr(proposal, "side", "")).upper() == "SELL":
            strategy = registry.get("track9_event_overnight_insurance", "3.0")
            if not has_open_lots_for_close("track9_event_overnight_insurance"):
                return None
            strategy.mark_exit_pending()
            return multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id="track9_event_overnight_insurance",
                purpose="OVERNIGHT_INSURANCE_CLOSE",
            )
        strategy = registry.get("track9_event_overnight_insurance", "3.0")
        return strategy.build_execution_plan(
            f"{run_id}-{canonical.signal_id}", proposal=proposal
        )

    execution_resolvers.register("TRACK1_TAIL_DEFENSE", resolve_track1)
    execution_resolvers.register("track2_asymmetric_trap", resolve_track2)
    execution_resolvers.register("track4_gamma_scalping", resolve_track4)
    execution_resolvers.register("track5_gap_divergence", resolve_track5)
    execution_resolvers.register("Strategy_3_StatArb", resolve_track3)
    execution_resolvers.register("track6_daily_tail_insurance", resolve_track6)
    execution_resolvers.register("track7_volatility_skew_weekly_insurance", resolve_track7)
    execution_resolvers.register("track8_macro_regime_monthly_strangle", resolve_track8)
    execution_resolvers.register("track9_event_overnight_insurance", resolve_track9)

    def multi_leg_plan_resolver(evaluation, canonical):
        strategy_id = str(getattr(evaluation.context, "strategy_id", "") or "")
        return execution_resolvers.resolve(strategy_id, evaluation, canonical)

    def refresh_track2_position_marks():
        if "track2_asymmetric_trap" not in selected_ids:
            return
        strategy2 = registry.get("track2_asymmetric_trap", "1.0")
        try:
            multi_leg_bridge.refresh_position_group_marks(
                strategy_id="track2_asymmetric_trap"
            )
            open_group_ids = {
                lot.group_id
                for lot in multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id
                and lot.strategy_id == "track2_asymmetric_trap"
                and int(lot.remaining_quantity) > 0
            }
            if len(open_group_ids) == 1:
                group_id = next(iter(open_group_ids))
                strategy2.update_group_pnl_snapshot(
                    multi_leg_bridge.position_groups.snapshot(group_id)
                )
            elif not open_group_ids:
                strategy2.update_group_pnl_snapshot(None)
            else:
                strategy2.update_group_pnl_status(
                    "GROUP_PNL_MULTIPLE_OPEN_GROUPS_UNRESOLVED"
                )
        except ValueError as exc:
            strategy2.update_group_pnl_status(
                f"GROUP_PNL_MARK_REFRESH_BLOCKED:{exc}"
            )

    deferred_lifecycle_actions = []

    def observe_pending_multi_leg(tick=None):
        # Reconcile only already-routed orders/fills before StrategyHub. No cancel,
        # repair, retry, flatten or new-entry side effect is permitted in this phase.
        pending_results = list(multi_leg_bridge.process_pending_quotes())
        refresh_track2_position_marks()
        return tuple(pending_results)

    def plan_pending_multi_leg(tick=None):
        deferred_lifecycle_actions.clear()
        if (sequential_adapter is not None
                and sequential_adapter.active_strategy_id != "track6_daily_tail_insurance"):
            return ()
        if tick is None:
            return ()
        now = datetime.fromisoformat(str(tick.timestamp))
        if "track6_daily_tail_insurance" in selected_ids:
            strategy6 = registry.get("track6_daily_tail_insurance", "1.0")
            if strategy6.sequential_lifecycle_enabled and strategy6.lifecycle is not None:
                action = strategy6.lifecycle_clock_action(now)
                if action is not None and action.kind in {"CANCEL", "CANCEL_AND_RECONCILE"} and action.client_order_id:
                    deferred_lifecycle_actions.append(("track6_daily_tail_insurance", action))
        if "track7_volatility_skew_weekly_insurance" in selected_ids:
            strategy7 = registry.get("track7_volatility_skew_weekly_insurance", "1.0")
            action7 = strategy7.lifecycle_clock_action(now)
            if action7 is not None and action7.kind == "CANCEL_AND_RECONCILE" and action7.client_order_id:
                deferred_lifecycle_actions.append(("track7_volatility_skew_weekly_insurance", action7))
        return tuple(deferred_lifecycle_actions)


    def process_pending_multi_leg(tick=None):
        if sequential_adapter is not None and sequential_adapter.active_strategy_id is None:
            return ()
        for strategy_id, action in tuple(deferred_lifecycle_actions):
            if strategy_id == "track6_daily_tail_insurance":
                multi_leg_bridge.cancel_pending_order(action.client_order_id)
            elif strategy_id == "track7_volatility_skew_weekly_insurance":
                strategy7 = registry.get("track7_volatility_skew_weekly_insurance", "1.0")
                try:
                    multi_leg_bridge.cancel_pending_order(action.client_order_id, reason=action.reason)
                except Exception:
                    strategy7.cancel_reconciliation_retry()
                    logger.warning("S7_CALL_CANCEL_RECONCILIATION_PENDING: %s", action.client_order_id, exc_info=True)
        deferred_lifecycle_actions.clear()
        pending_results = []

        if u16_runtime_coordinator is not None and u16_bridge_ports is not None and tick is not None:
            now = datetime.fromisoformat(str(tick.timestamp))
            for group_plan in multi_leg_bridge.group_plans_for_strategy("track2_asymmetric_trap"):
                group_reports = tuple(multi_leg_bridge.groups.get(group_plan.group_id, ()))
                for leg in group_plan.legs:
                    if not any(item.leg_id == leg.leg_id for item in group_reports):
                        continue
                    try:
                        repair_input = u16_bridge_ports.build_repair_input(
                            group_id=group_plan.group_id, leg_id=leg.leg_id, now=now,
                            quote_policy=validation_only_u16_quote_policy,
                        )
                        quote_usable = (repair_input.quote_present and repair_input.quote_fresh
                                        and repair_input.quote_spread_within_policy)
                        original_identity = multi_leg_bridge.identity_for_leg(group_plan, leg)
                        original_client_id = multi_leg_bridge._client_order_id(
                            group_plan, leg, original_identity,
                        )
                        if original_client_id in multi_leg_bridge.pending_legs and not quote_usable:
                            multi_leg_bridge.cancel_pending_order(
                                original_client_id, reason="U16_ORIGINAL_QUOTE_EXPIRED_OR_INVALID",
                            )
                            repair_input = u16_bridge_ports.build_repair_input(
                                group_id=group_plan.group_id, leg_id=leg.leg_id, now=now,
                                quote_policy=validation_only_u16_quote_policy,
                            )
                        prior_state = u16_runtime_coordinator.snapshot().get(
                            f"{group_plan.group_id}|{leg.leg_id}", {},
                        )
                        repair_client_id = prior_state.get("last_client_order_id")
                        if repair_client_id in multi_leg_bridge.pending_legs and not quote_usable:
                            evidence = u16_bridge_ports.cancel_repair_and_reconcile(
                                group_plan.group_id, leg.leg_id, repair_client_id,
                                reason="U16_REPAIR_QUOTE_EXPIRED_OR_INVALID",
                            )
                            u16_runtime_coordinator.record_repair_reconciliation(
                                group_plan.group_id, leg.leg_id,
                                terminal=evidence.terminal, reconciled=evidence.reconciled,
                            )
                            repair_input = u16_bridge_ports.build_repair_input(
                                group_id=group_plan.group_id, leg_id=leg.leg_id, now=now,
                                quote_policy=validation_only_u16_quote_policy,
                            )
                        flatten_id = prior_state.get("flatten_client_order_id")
                        flatten_ids = tuple(prior_state.get("flatten_client_order_ids", ()))
                        if flatten_id and flatten_ids:
                            flatten_evidence = u16_bridge_ports.reconcile_group_flatten(
                                group_plan.group_id, flatten_id, flatten_ids,
                            )
                            u16_runtime_coordinator.record_flatten_reconciliation(
                                group_plan.group_id, leg.leg_id,
                                terminal=flatten_evidence.terminal,
                                reconciled=flatten_evidence.reconciled,
                            )
                        result = u16_runtime_coordinator.process(repair_input)
                        if result.evaluation.state in {
                            U16RepairState.RECONCILIATION_REQUIRED,
                            U16RepairState.REPAIR_FAILED_GROUP_BLOCKED,
                        }:
                            multi_leg_bridge.block_track2_entry_progress(
                                group_plan.group_id, f"U16_{result.evaluation.state.value}:{result.evaluation.reason}",
                            )
                    except Exception as exc:
                        multi_leg_bridge.block_track2_entry_progress(
                            group_plan.group_id, f"U16_RUNTIME_FAIL_CLOSED:{type(exc).__name__}:{exc}",
                        )
                        logger.warning("U16_VALIDATION_RUNTIME_BLOCKED: %s/%s", group_plan.group_id, leg.leg_id, exc_info=True)
        if (validation_only_s9_runtime_adapter is not None and tick is not None
                and (sequential_adapter is None
                     or sequential_adapter.active_strategy_id == "track9_event_overnight_insurance")):
            now = datetime.fromisoformat(str(tick.timestamp))
            pending_results.extend(multi_leg_bridge.process_s9_entry_retries(now, strategy=registry.get("track9_event_overnight_insurance", "3.0")))
        if "track2_asymmetric_trap" in selected_ids:
            if (validation_only_track2_runtime_adapter is not None
                    and bool(getattr(validation_only_track2_runtime_adapter, "quote_scenario_rows", ()))):
                # In the isolated sidecar replay, all four current-time quotes are
                # already published for this event. Advance one leg at a time, but
                # finish the sequential chain within this same market timestamp so
                # U21 freshness is not bypassed or weakened between legs.
                for _ in range(4):
                    progressed = multi_leg_bridge.process_track2_entry_progress()
                    if not progressed:
                        break
                    pending_results.extend(progressed)
            else:
                pending_results.extend(multi_leg_bridge.process_track2_entry_progress())
        refresh_track2_position_marks()
        return tuple(pending_results)


    if sequential_adapter is not None:
        loop_ref = {}
        from application.composition.validation_only_sequential_strategy_runtime import (
            SequentialStrategyFlatnessEvidence,
            build_s9_sequential_flatness_evidence,
        )

        def sequential_flatness_evidence_provider(strategy_id: str):
            if strategy_id == "track9_event_overnight_insurance":
                s9_adapter = validation_only_s9_runtime_adapter
                if s9_adapter is None:
                    return None
                strategy9 = registry.get("track9_event_overnight_insurance", "3.0")
                positions = getattr(vssf_runtime.account, "positions", None)
                loop = loop_ref.get("loop")
                if loop is None:
                    return None
                open_lots = tuple(
                    lot for lot in multi_leg_bridge.position_lot_store.open_lots()
                    if getattr(lot, "run_id", None) == run_id
                    and getattr(lot, "strategy_id", None) == strategy_id
                    and int(getattr(lot, "remaining_quantity", 0) or 0) > 0
                )
                pending_legs = tuple(
                    value for value in multi_leg_bridge.pending_legs.values()
                    if getattr(value[0], "strategy_id", None) == strategy_id
                )
                return build_s9_sequential_flatness_evidence(
                    strategy=strategy9,
                    account_positions=positions,
                    open_lots=open_lots,
                    pending_order_ids=loop.fsm.pending_client_order_ids(strategy_id),
                    pending_multi_leg_count=len(pending_legs),
                    durable_state_store=s9_adapter.durable_state_store,
                )
            if strategy_id != "track6_daily_tail_insurance":
                return None
            strategy6 = registry.get("track6_daily_tail_insurance", "1.0")
            lifecycle = getattr(strategy6, "lifecycle", None)
            if lifecycle is None:
                return None
            snapshot = lifecycle.snapshot
            positions = getattr(vssf_runtime.account, "positions", None)
            if not hasattr(positions, "items"):
                return None
            open_account_positions = 0
            for value in positions.values():
                quantity = getattr(value, "quantity", getattr(value, "qty", value))
                if isinstance(quantity, bool):
                    return None
                try:
                    normalized_quantity = int(quantity or 0)
                except (TypeError, ValueError, OverflowError):
                    return None
                if normalized_quantity != 0:
                    open_account_positions += 1
            loop = loop_ref.get("loop")
            if loop is None:
                return None
            pending_ids = loop.fsm.pending_client_order_ids(strategy_id)
            outbox_pending = (track6_outbox_store.unresolved_client_order_ids()
                              if track6_outbox_store is not None else ())
            pending_legs = tuple(
                value for value in multi_leg_bridge.pending_legs.values()
                if getattr(value[0], "strategy_id", None) == strategy_id
            )
            active_runs = (track6_state_store.active_runs_requiring_reconciliation()
                           if track6_state_store is not None else ())
            current_run_requires_reconciliation = any(
                isinstance(item, (tuple, list)) and item and str(item[0]) == run_id
                for item in active_runs
            )
            lifecycle_open = sum(
                1 for quantity in snapshot.open_quantity.values() if int(quantity or 0) != 0
            )
            working_order = 1 if snapshot.working_client_order_id else 0
            reservation_ids = validation_only_track6_execution_gate.active_group_ids
            evidence = SequentialStrategyFlatnessEvidence(
                strategy_id=strategy_id,
                lifecycle_status=str(getattr(snapshot.status, "value", snapshot.status)),
                open_position_count=open_account_positions + lifecycle_open,
                pending_order_count=len(pending_ids) + len(outbox_pending) + working_order,
                unresolved_multi_leg_count=len(pending_legs),
                unresolved_reservation_count=len(reservation_ids),
                position_snapshot_complete=True,
                orders_reconciled=(not pending_ids and not outbox_pending and not working_order
                                   and not current_run_requires_reconciliation),
                provenance="SYNTHETIC_VALIDATION_ONLY",
            )
            return evidence if evidence.is_flat else None


    loop = AutomatedVirtualTradingLoop(
        bundle=bootstrap.bundle,
        strategy_hub=strategy_hub,
        run_id=run_id,
        fee_ledger=fee_ledger,
        context_builder=context_builder,
        identity_provider=identity,
        multi_leg_plan_resolver=multi_leg_plan_resolver,
        multi_leg_executor=(lambda plan: execute_with_fresh_track2_close_marks(multi_leg_bridge, plan)),
        pending_multi_leg_observer=observe_pending_multi_leg,
        pending_multi_leg_planner=plan_pending_multi_leg,
        pending_multi_leg_processor=process_pending_multi_leg,
        risk_guard_status_source=(risk_guard_status_source or synthetic_runtime_sources),
        risk_engine=risk_engine,
        runtime_stop_switch=validation_only_runtime_stop_switch,
        runtime_evidence_supervisor=runtime_evidence_supervisor,
        signal_observation_only=validation_only_track6_signal_mode,
        validation_only_u21_quote_policy_adapter=validation_only_u21_quote_policy_adapter,
        validation_only_dynamic_risk_gate_adapter=validation_only_dynamic_risk_gate_adapter,
        validation_only_sequential_strategy_adapter=sequential_adapter,
        validation_only_sequential_strategy_keys=(tuple(selected_keys) if sequential_adapter is not None else ()),
        sequential_flatness_evidence_provider=(sequential_flatness_evidence_provider
                                               if sequential_adapter is not None else None),
        runtime_close_callbacks=((registry.get("track6_daily_tail_insurance", "1.0").close_validation_lifecycle,)
                                if sequential_adapter is not None else ()),
    )
    if sequential_adapter is not None:
        loop_ref["loop"] = loop
    loop.standard_runtime_input_provider = provider
    loop.s9_strategy = (registry.get("track9_event_overnight_insurance", "3.0")
                        if validation_only_s9_runtime_adapter is not None else None)

    loop.track6_validation_gate_evidence = track6_validation_gate_evidence
    loop.u16_runtime_coordinator = u16_runtime_coordinator
    loop.u16_runtime_store = u16_runtime_store
    loop.u16_virtual_bridge_ports = u16_bridge_ports
    bootstrap.bundle.market.subscribe(loop.on_tick)
    subscribe_quote_only = getattr(bootstrap.bundle.market, "subscribe_quote_only", None)
    if callable(subscribe_quote_only):
        subscribe_quote_only(loop.on_quote_only_tick)
    loop.track2_market_observation_sink = track2_market_observation_sink
    # Expose the actual execution bridge used by the loop so Run/Control Tower
    # read models observe the same PositionGroup/ExecutionReport registry.
    loop.multi_leg_bridge = multi_leg_bridge
    return loop



def attach_a11_s6_fail_closed_validation_runtime(
    bootstrap: object,
    *,
    strategy_keys: tuple[tuple[str, str], ...],
    run_id: str,
    **kwargs,
) -> AutomatedVirtualTradingLoop:
    """Build the A11 S6-only runtime with account risk limits fail-closed."""
    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a11_fail_closed_dynamic_risk_gate_adapter,
    )

    normalized_keys = tuple(strategy_keys)
    strategy_ids = {str(key[0]) for key in normalized_keys}
    if strategy_ids != {"track6_daily_tail_insurance"}:
        raise ValueError("A11_DEFAULT_RUNTIME_SCOPE_IS_S6_ONLY_S9_HELD")
    if "validation_only_dynamic_risk_gate_adapter" in kwargs:
        raise ValueError("A11_DYNAMIC_RISK_GATE_ADAPTER_IS_FACTORY_MANAGED")
    return attach_standard_automated_loop(
        bootstrap,
        strategy_keys=normalized_keys,
        run_id=run_id,
        validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
        **kwargs,
    )


def attach_a11_s6_s9_sequential_validation_runtime(
    bootstrap: object,
    *,
    strategy_keys: tuple[tuple[str, str], ...],
    run_id: str,
    lock_path: str | Path,
    state_store_path: str | Path,
    s9_validation_enabled: bool = False,
    **kwargs,
) -> AutomatedVirtualTradingLoop:
    """Attach S6 then S9 behind one process lock and a durable fail-closed allocator.

    S9 remains held by default. Enabling S9 here is only a synthetic validation
    scenario flag; it is not operational/user approval and never enables orders.
    """
    from application.composition.validation_only_dynamic_risk_gate_adapter import (
        build_a11_fail_closed_dynamic_risk_gate_adapter,
    )
    from application.composition.validation_only_sequential_strategy_runtime import (
        S6_STRATEGY_KEY,
        S9_STRATEGY_KEY,
        SqliteSequentialStrategyAllocatorStateStore,
        ValidationOnlySequentialStrategyRuntimeAdapter,
    )

    normalized_keys = tuple(strategy_keys)
    if normalized_keys != (S6_STRATEGY_KEY, S9_STRATEGY_KEY):
        raise ValueError("A11_SEQUENTIAL_RUNTIME_KEYS_MUST_BE_S6_THEN_S9")
    if "validation_only_dynamic_risk_gate_adapter" in kwargs:
        raise ValueError("A11_DYNAMIC_RISK_GATE_ADAPTER_IS_FACTORY_MANAGED")
    required = (
        "synthetic_runtime_sources",
        "validation_only_track6_execution_gate",
        "validation_only_track6_lifecycle_config",
        "validation_only_runtime_stop_switch",
        "risk_engine",
        "risk_guard_status_source",
    )
    missing = tuple(name for name in required if kwargs.get(name) is None)
    if missing:
        raise ValueError("A11_SEQUENTIAL_RUNTIME_REQUIRED_INPUTS_MISSING:" + ",".join(missing))
    s9_adapter = kwargs.get("validation_only_s9_runtime_adapter")
    if s9_validation_enabled and s9_adapter is None:
        raise ValueError("A11_S9_VALIDATION_SCENARIO_REQUIRES_SYNTHETIC_S9_ADAPTER")
    if not s9_validation_enabled and s9_adapter is not None:
        raise ValueError("A11_S9_UNAPPROVED_DEFAULT_MUST_HOLD_S9")
    adapter = ValidationOnlySequentialStrategyRuntimeAdapter(
        run_id=run_id,
        state_store=SqliteSequentialStrategyAllocatorStateStore(state_store_path),
        lock_path=lock_path,
        s9_validation_enabled=s9_validation_enabled,
    )
    try:
        return attach_standard_automated_loop(
            bootstrap,
            strategy_keys=normalized_keys,
            run_id=run_id,
            validation_only_dynamic_risk_gate_adapter=build_a11_fail_closed_dynamic_risk_gate_adapter(),
            validation_only_sequential_strategy_adapter=adapter,
            **kwargs,
        )
    except Exception:
        adapter.close()
        raise
