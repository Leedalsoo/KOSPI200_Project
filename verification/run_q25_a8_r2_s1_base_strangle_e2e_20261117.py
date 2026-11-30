from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from application.run_hub.contracts import RunContextFactory
from application.run_hub.virtual_session_factory import create_virtual_run_session
from application.strategy_hub.hub import StrategyHub
from contracts.types import CanonicalMarketTick, MarketState
from core.option.option_master import InMemoryOptionContractMaster, KisOptionContractIdentity
from core.strategy.contracts import StrategyContext, StrategyInput
from core.strategy.registry import StrategyRegistry
from core.strategy.track1_tail_defense import Track1Input, Track1TailDefense
from environments.high_speed.replay_trace import ReplayExecutionObserver, ReplayLogMode, ReplayTraceController, _trace_value
from environments.high_speed.validation_only_s1_base_strangle_resolver import S1BaseStranglePlanResolver
from environments.virtual.authoritative_vssf.execution_engine import ExecutionEngine

DATASET = ROOT / "data/derived_scenario/q25_a8_r2_s1_base_strangle_validation_only_20261117"
REPORT = ROOT / "reports/synth/Q25_A8_R2_S1_BASE_STRANGLE_E2E_20261117.json"
TRACE = ROOT / "reports/synth/Q25_A8_R2_S1_BASE_STRANGLE_E2E_DETAILED_TRACE_20261117.jsonl"
RUN_ID = "Q25-A8-R2-S1-BASE-STRANGLE-E2E-20261117"
GROUP_ID = S1BaseStranglePlanResolver.GROUP_ID
STRATEGY_ID = S1BaseStranglePlanResolver.STRATEGY_ID
INITIAL_CAPITAL = Decimal("250000000")
KST = ZoneInfo("Asia/Seoul")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_fixture() -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    manifest_path = DATASET / "manifest.json"
    quotes_path = DATASET / "quotes.jsonl"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    quotes = [json.loads(line) for line in quotes_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if manifest.get("validation_only") is not True or manifest.get("orders_allowed") is not False:
        raise ValueError("R2_S1_VALIDATION_ONLY_BOUNDARY_REQUIRED")
    if manifest.get("future_observation_count") != 0:
        raise ValueError("R2_S1_FUTURE_OBSERVATION_FORBIDDEN")
    if sha256_file(quotes_path) != manifest["quote_rows_sha256"]:
        raise ValueError("R2_S1_QUOTE_SIDECAR_HASH_MISMATCH")
    return manifest, quotes, sha256_file(manifest_path)


class ValidationOnlyFeeExecutionEngine(ExecutionEngine):
    """Injects a declared synthetic fee fixture into Virtual fills only."""

    def __init__(self, fee_per_contract_per_side: Decimal):
        super().__init__()
        self.fee_per_contract_per_side = fee_per_contract_per_side
        self.fee_ledger: list[dict[str, Any]] = []

    def execute_order(self, command, price, qty, *, timestamp):
        report = super().execute_order(command, price, qty, timestamp=timestamp)
        fee = self.fee_per_contract_per_side * Decimal(str(qty))
        report = replace(report, fee=float(fee))
        self.reports[-1] = report
        self.fee_ledger.append({
            "client_order_id": str(getattr(report, "client_order_id", "")),
            "execution_id": str(getattr(report, "exec_id", "")),
            "instrument_id": str(getattr(report, "instrument_id", "")),
            "identity_source": str(getattr(report, "identity_source", "")),
            "side": str(getattr(getattr(command, "side", ""), "value", getattr(command, "side", ""))),
            "quantity": int(qty),
            "fee_krw": str(fee),
            "fee_basis": "SYNTHETIC_VALIDATION_ONLY_FIXED_PER_CONTRACT_PER_SIDE",
        })
        return report


def build_option_master(manifest: dict[str, Any]) -> InMemoryOptionContractMaster:
    master = InMemoryOptionContractMaster(auto_load_kis_source=False)
    entry_master_sha = manifest["source_files"]["entry_master_20261021"]["archive_sha256"]
    exit_master_sha = manifest["source_files"]["exit_master_20261106"]["archive_sha256"]
    for role, row in manifest["source_contract_crosswalk"].items():
        master.register_contract_identity(KisOptionContractIdentity(
            shrn_iscd=str(row["instrument_id"]),
            stnd_iscd=None,
            expiry=str(row["expiry"]),
            option_type=str(row["option_type"]),
            strike=Decimal(str(row["strike"])),
            contract_multiplier=Decimal(str(row["contract_multiplier"])),
            instrument_family="STANDARD",
            product_series="MONTHLY",
            expiry_source="SYNTHETIC:DERIVED_SCENARIO:MONTHLY_SERIES_CROSSWALK",
            expiry_master_sha256=entry_master_sha,
            master_sha256=exit_master_sha,
        ))
    return master


def build_strategy_context(
    *,
    timestamp: datetime,
    underlying_price: Decimal,
    reference_point: Decimal,
    days_to_expiry: float,
    open_short_quantity: int,
) -> StrategyContext:
    observed_at = timestamp.astimezone(KST)
    tick = CanonicalMarketTick(
        instrument_id="KOSPI200",
        observed_at=observed_at,
        price=underlying_price,
    )
    market_state = MarketState(
        as_of=observed_at,
        ticks={"KOSPI200": tick},
        quality={},
    )
    payload = Track1Input(
        days_to_expiry=days_to_expiry,
        current_time=observed_at,
        reference_point=reference_point,
        reference_point_verified=True,
        open_short_quantity=open_short_quantity,
        pending_short_quantity=0,
        exposure_snapshot_verified=True,
        dte_basis_verified=True,
    )
    return StrategyContext(
        market_state=market_state,
        strategy_id=STRATEGY_ID,
        input=StrategyInput(payload=payload),
    )


def register_virtual_market_quotes(session, resolver: S1BaseStranglePlanResolver, event: str) -> None:
    resolver.register_event_quotes(session.bundle.market, event)


def update_vssf_market_marks(vssf, resolver: S1BaseStranglePlanResolver, event: str) -> None:
    resolver.set_active_event(event)
    for role in resolver.ROLES:
        row = resolver.quote(event, role)
        timestamp = str(row["quote_timestamp"])
        vssf.process_market_data(SimpleNamespace(
            timestamp=timestamp,
            instrument_id=str(row["instrument_id"]),
            symbol=str(row["instrument_id"]),
            bid_price=float(row["bid"]),
            ask_price=float(row["ask"]),
            last_price=float(row["last"]),
        ))


def report_row(report: Any) -> dict[str, Any]:
    return {
        "group_id": str(getattr(report, "group_id", "")),
        "leg_id": str(getattr(report, "leg_id", "")),
        "client_order_id": str(getattr(report, "client_order_id", "")),
        "execution_id": str(getattr(report, "execution_id", "")),
        "status": str(getattr(getattr(report, "status", None), "value", getattr(report, "status", ""))),
        "filled_quantity": int(getattr(report, "filled_quantity", 0)),
        "remaining_quantity": int(getattr(report, "remaining_quantity", 0)),
        "execution_price": str(getattr(report, "execution_price", None)),
        "fee": str(getattr(report, "fee", None)),
        "execution_timestamp": (
            getattr(report, "execution_timestamp").isoformat()
            if getattr(report, "execution_timestamp", None) is not None else None
        ),
        "instrument_id": str(getattr(report, "instrument_id", "")),
    }


def calculate_fill_pnl(entry_plan, close_plan, entry_reports, close_reports) -> tuple[Decimal, Decimal]:
    entry_by_instrument = {}
    close_by_instrument = {}
    for leg, report in zip(entry_plan.legs, entry_reports):
        instrument_id = leg.instrument_identity.instrument_id
        if report.filled_quantity != leg.quantity or report.execution_price is None:
            raise ValueError(f"R2_S1_ENTRY_FILL_INCOMPLETE:{leg.leg_id}")
        entry_by_instrument[instrument_id] = {
            "side": leg.side.upper(),
            "price": Decimal(str(report.execution_price)),
            "quantity": int(report.filled_quantity),
            "multiplier": Decimal(str(leg.instrument_identity.contract_multiplier)),
        }
    for leg, report in zip(close_plan.legs, close_reports):
        instrument_id = leg.instrument_identity.instrument_id
        if report.filled_quantity != leg.quantity or report.execution_price is None:
            raise ValueError(f"R2_S1_CLOSE_FILL_INCOMPLETE:{leg.leg_id}")
        close_by_instrument[instrument_id] = {
            "price": Decimal(str(report.execution_price)),
            "quantity": int(report.filled_quantity),
        }
    if set(entry_by_instrument) != set(close_by_instrument):
        raise ValueError("R2_S1_ENTRY_CLOSE_INSTRUMENT_SET_MISMATCH")
    gross = Decimal("0")
    for instrument_id, entry in entry_by_instrument.items():
        close = close_by_instrument[instrument_id]
        if entry["quantity"] != close["quantity"]:
            raise ValueError(f"R2_S1_ENTRY_CLOSE_QUANTITY_MISMATCH:{instrument_id}")
        direction = Decimal("1") if entry["side"] == "BUY" else Decimal("-1")
        gross += (
            (close["price"] - entry["price"])
            * direction
            * Decimal(entry["quantity"])
            * entry["multiplier"]
        )
    fees = sum(
        (Decimal(str(getattr(report, "fee", 0) or 0)) for report in (*entry_reports, *close_reports)),
        Decimal("0"),
    )
    return gross, fees


def run_mode(mode: ReplayLogMode, trace_output: Path | None = None) -> dict[str, Any]:
    manifest, quotes, manifest_sha = load_fixture()
    resolver = S1BaseStranglePlanResolver(manifest, quotes, manifest_sha)
    option_master = build_option_master(manifest)
    registry = StrategyRegistry()
    strategy = Track1TailDefense()
    strategy.runtime_config_verified = True
    strategy.risk_limits_available = True
    registry.register(strategy)
    hub = StrategyHub(registry, ((STRATEGY_ID, "1.2.0"),))
    run_context = RunContextFactory().create(
        run_id=RUN_ID,
        environment="VIRTUAL_VALIDATION_ONLY",
        strategy_keys=(),
        initial_capital=float(INITIAL_CAPITAL),
    )
    session = create_virtual_run_session(run_context, option_master)
    trace = ReplayTraceController(mode, output_path=trace_output)
    observer = None
    try:
        loop = session.runtime_hub.loop
        bridge = loop.multi_leg_bridge
        vssf = session.bundle.execution._authoritative_execute.__self__.vssf_runtime
        fee_per_side = Decimal(str(manifest["fee_model"]["fee_per_contract_per_side_krw"]))
        fee_engine = ValidationOnlyFeeExecutionEngine(fee_per_side)
        vssf.execution_engine = fee_engine

        entry_event = manifest["entry_event"]
        entry_time = datetime.fromisoformat(entry_event["timestamp"])
        entry_price = Decimal(str(entry_event["underlying_price"]))
        reference_point = Decimal(str(manifest["reference_point"]["value"]))
        context = build_strategy_context(
            timestamp=entry_time,
            underlying_price=entry_price,
            reference_point=reference_point,
            days_to_expiry=float(entry_event["strategy_dte_input"]),
            open_short_quantity=0,
        )

        register_virtual_market_quotes(session, resolver, "ENTRY")
        loop.strategy_hub = hub
        loop.context_builder = lambda _tick, _state: {STRATEGY_ID: context}
        loop.identity_provider = lambda _evaluation, _tick: resolver.identity("short_call")
        loop.multi_leg_plan_resolver = lambda evaluation, _canonical: resolver.resolve(
            evaluation.result.execution_proposal,
            group_id=GROUP_ID,
        )
        loop.multi_leg_executor = bridge.execute
        bridge.freshness_verdict_provider = resolver.freshness_verdict
        vssf.clock = None
        vssf._market_time = entry_time
        timestamp = entry_time.isoformat()
        observer = ReplayExecutionObserver(trace, run_id=RUN_ID)
        observer.event_sequence = 1
        observer.attach(bridge.ack, adapter_name="A8R2_S1_VALIDATION_ONLY_VIRTUAL_BROKER")
        trace.emit(
            "replay_started",
            run_id=RUN_ID,
            event_sequence=1,
            timestamp=timestamp,
            payload={
                "mode": mode.value,
                "validation_only": True,
                "manifest_sha256": manifest_sha,
                "dataset_id": manifest["dataset_id"],
            },
        )
        trace.emit(
            "market_event",
            run_id=RUN_ID,
            event_sequence=1,
            timestamp=timestamp,
            payload={
                "event": "ENTRY",
                "underlying_price": str(entry_price),
                "reference_point": str(reference_point),
                "quote_rows": [resolver.quote("ENTRY", role) for role in resolver.ROLES],
                "source": "SYNTHETIC:DERIVED_SCENARIO",
            },
        )
        tick = SimpleNamespace(
            timestamp=timestamp,
            seq_id=1,
            underlying_price=entry_price,
            volume=Decimal("1"),
            ask_price=entry_price,
        )
        runtime_result = loop.on_tick(tick)
        entry_plan = resolver.last_plan
        if entry_plan is None:
            raise RuntimeError("R2_S1_ENTRY_PLAN_NOT_CREATED")
        entry_reports = tuple(bridge.group_reports(GROUP_ID))
        update_vssf_market_marks(vssf, resolver, "ENTRY")
        bridge.refresh_position_group_marks()
        entry_group_snapshot = bridge.position_groups.snapshot(GROUP_ID)
        entry_open_lots = tuple(
            lot for lot in bridge.position_lot_store.open_lots()
            if lot.group_id == GROUP_ID and lot.strategy_id == STRATEGY_ID
        )
        entry_risk_approvals = bridge.risk_approvals(GROUP_ID)
        trace.emit(
            "runtime_result",
            run_id=RUN_ID,
            event_sequence=1,
            timestamp=timestamp,
            payload={
                "result": _trace_value(runtime_result),
                "risk_approvals": _trace_value(entry_risk_approvals),
            },
        )
        trace.emit(
            "position_marked",
            run_id=RUN_ID,
            event_sequence=1,
            timestamp=timestamp,
            payload={
                "position_group": _trace_value(entry_group_snapshot),
                "open_lots": _trace_value(entry_open_lots),
            },
        )

        exit_event = manifest["exit_event"]
        exit_time = datetime.fromisoformat(exit_event["timestamp"])
        exit_price = Decimal(str(exit_event["underlying_price"]))
        register_virtual_market_quotes(session, resolver, "EXIT_DTE4")
        vssf._market_time = exit_time
        update_vssf_market_marks(vssf, resolver, "EXIT_DTE4")
        bridge.refresh_position_group_marks()

        dte4_context = build_strategy_context(
            timestamp=exit_time,
            underlying_price=exit_price,
            reference_point=reference_point,
            days_to_expiry=float(exit_event["dte_trigger"]),
            open_short_quantity=1,
        )
        dte4_strategy = Track1TailDefense()
        dte4_strategy.runtime_config_verified = True
        dte4_strategy.risk_limits_available = True
        dte4_result = dte4_strategy.evaluate(dte4_context)
        dte4_signals = tuple(getattr(dte4_result, "signals", ()) or ())
        if dte4_signals:
            raise RuntimeError("R2_S1_DTE4_MUST_BLOCK_NEW_SHORT_SIGNALS")

        close_plan = bridge.build_close_plan_from_open_lots(
            strategy_id=STRATEGY_ID,
            purpose=str(exit_event["close_purpose"]),
            asset_type="OPTION",
        )
        if len(close_plan.legs) != 3:
            raise RuntimeError(f"R2_S1_DTE4_CLOSE_LEG_COUNT_MISMATCH:{len(close_plan.legs)}")
        observer.event_sequence = 2
        exit_timestamp = exit_time.isoformat()
        trace.emit(
            "market_event",
            run_id=RUN_ID,
            event_sequence=2,
            timestamp=exit_timestamp,
            payload={
                "event": "EXIT_DTE4",
                "underlying_price": str(exit_price),
                "dte_trigger": float(exit_event["dte_trigger"]),
                "close_plan": _trace_value(close_plan),
                "source": "SYNTHETIC:DERIVED_SCENARIO",
            },
        )
        close_result = bridge.execute(close_plan)
        all_reports = tuple(sorted(
            bridge.group_reports(GROUP_ID),
            key=lambda report: int(str(getattr(report, "execution_id", "EXEC-0")).split("-")[-1]),
        ))
        entry_execution_ids = {str(getattr(report, "execution_id", "")) for report in entry_reports}
        close_reports = tuple(
            report for report in all_reports
            if str(getattr(report, "execution_id", "")) not in entry_execution_ids
        )
        update_vssf_market_marks(vssf, resolver, "EXIT_DTE4")
        bridge.refresh_position_group_marks()
        final_group_snapshot = bridge.position_groups.snapshot(GROUP_ID)
        final_open_lots = tuple(
            lot for lot in bridge.position_lot_store.open_lots()
            if lot.group_id == GROUP_ID and lot.strategy_id == STRATEGY_ID
        )
        final_risk_approvals = bridge.risk_approvals(GROUP_ID)
        account_snapshot = session.bundle.account.snapshot()
        vssf_account = vssf.account
        gross_pnl, fee_total = calculate_fill_pnl(entry_plan, close_plan, entry_reports, close_reports)
        net_pnl = gross_pnl - fee_total
        account_realized = Decimal(str(getattr(vssf_account, "realized_pnl", 0)))
        account_unrealized = Decimal(str(getattr(vssf_account, "unrealized_pnl", 0)))
        account_balance = Decimal(str(getattr(vssf_account, "balance", INITIAL_CAPITAL)))
        account_equity_delta = account_balance + account_realized + account_unrealized - INITIAL_CAPITAL
        positions = {
            str(instrument_id): int(Decimal(str(position.get("qty", 0))))
            for instrument_id, position in vssf_account.positions.items()
        }
        positions_nonzero = {key: value for key, value in positions.items() if value != 0}
        observer_summary = observer.summary()
        engine_reports_by_id = {
            str(getattr(report, "exec_id", "")): report
            for report in fee_engine.reports
        }
        reports = []
        for report in all_reports:
            row = report_row(report)
            engine_report = engine_reports_by_id.get(str(getattr(report, "execution_id", "")))
            if engine_report is not None:
                row["instrument_id"] = str(getattr(engine_report, "instrument_id", ""))
                row["identity_source"] = str(getattr(engine_report, "identity_source", ""))
            reports.append(row)
        fee_ledger = list(fee_engine.fee_ledger)

        semantic = {
            "run_id": RUN_ID,
            "strategy_id": STRATEGY_ID,
            "group_id": GROUP_ID,
            "entry_signal_count": int(getattr(runtime_result, "signals", 0)),
            "entry_approved_count": int(getattr(runtime_result, "approved", 0)),
            "entry_routed_count": int(getattr(runtime_result, "routed", 0)),
            "entry_filled_count": int(getattr(runtime_result, "filled", 0)),
            "entry_rejected_count": int(getattr(runtime_result, "rejected", 0)),
            "entry_leg_count": len(entry_plan.legs),
            "entry_filled_legs": len(entry_reports),
            "close_leg_count": len(close_plan.legs),
            "close_filled_legs": len(close_reports),
            "dte4_new_short_signal_count": len(dte4_signals),
            "close_position_flat": bool(getattr(close_result, "position_flat", False)),
            "open_lot_count_after_close": len(final_open_lots),
            "nonzero_account_positions_after_close": positions_nonzero,
            "gross_pnl_krw": str(gross_pnl),
            "fee_total_krw": str(fee_total),
            "net_pnl_krw": str(net_pnl),
            "account_realized_pnl_krw": str(account_realized),
            "account_unrealized_pnl_krw": str(account_unrealized),
            "account_balance_krw": str(account_balance),
            "account_equity_delta_krw": str(account_equity_delta),
            "entry_exit_reports": reports,
            "fee_ledger": fee_ledger,
            "final_group_snapshot": _trace_value(final_group_snapshot),
            "observer_summary": observer_summary,
        }
        if len(entry_reports) != 3 or len(close_reports) != 3:
            raise RuntimeError("R2_S1_ALL_THREE_ENTRY_AND_CLOSE_LEGS_MUST_FILL")
        if not bool(getattr(close_result, "position_flat", False)):
            raise RuntimeError("R2_S1_GROUP_CLOSE_NOT_FLAT")
        if final_open_lots or positions_nonzero:
            raise RuntimeError("R2_S1_RESIDUAL_POSITION_AFTER_DTE4_CLOSE")
        if fee_total != Decimal("6000"):
            raise RuntimeError(f"R2_S1_FEE_LEDGER_TOTAL_MISMATCH:{fee_total}")
        if abs(gross_pnl - account_realized) > Decimal("0.01"):
            raise RuntimeError(f"R2_S1_GROSS_PNL_ACCOUNT_RECONCILIATION_MISMATCH:{gross_pnl}:{account_realized}")
        if abs(net_pnl - account_equity_delta) > Decimal("0.01"):
            raise RuntimeError(f"R2_S1_NET_PNL_ACCOUNT_EQUITY_MISMATCH:{net_pnl}:{account_equity_delta}")
        if len(fee_ledger) != 6:
            raise RuntimeError(f"R2_S1_FEE_LEDGER_ROW_COUNT_MISMATCH:{len(fee_ledger)}")
        if observer_summary.get("order_commands_observed") != 6:
            raise RuntimeError(f"R2_S1_OBSERVER_ORDER_COUNT_MISMATCH:{observer_summary}")
        if observer_summary.get("execution_reports_observed") != 6 or observer_summary.get("fills_observed") != 6:
            raise RuntimeError(f"R2_S1_OBSERVER_FILL_EVIDENCE_MISMATCH:{observer_summary}")
        if getattr(trace, "write_errors", []):
            raise RuntimeError(f"R2_S1_TRACE_WRITE_ERRORS:{trace.write_errors}")

        trace.emit(
            "runtime_result",
            run_id=RUN_ID,
            event_sequence=2,
            timestamp=exit_timestamp,
            payload={
                "result": _trace_value(close_result),
                "risk_approvals": _trace_value(final_risk_approvals),
                "gross_pnl_krw": str(gross_pnl),
                "fee_total_krw": str(fee_total),
                "net_pnl_krw": str(net_pnl),
            },
        )
        trace.emit(
            "position_marked",
            run_id=RUN_ID,
            event_sequence=2,
            timestamp=exit_timestamp,
            payload={
                "position_group": _trace_value(final_group_snapshot),
                "account": _trace_value(account_snapshot),
                "open_lots": _trace_value(final_open_lots),
            },
        )
        trace.emit(
            "replay_finished",
            run_id=RUN_ID,
            event_sequence=2,
            timestamp=exit_timestamp,
            payload={
                "execution_ids": [row["execution_id"] for row in reports],
                "observer": observer_summary,
                "gross_pnl_krw": str(gross_pnl),
                "fees_krw": str(fee_total),
                "net_pnl_krw": str(net_pnl),
            },
        )
        return {
            "semantic": semantic,
            "runtime_result": _trace_value(runtime_result),
            "close_result": _trace_value(close_result),
            "entry_group_snapshot": _trace_value(entry_group_snapshot),
            "account_snapshot": _trace_value(account_snapshot),
            "entry_open_lots": _trace_value(entry_open_lots),
            "risk_approvals": _trace_value(final_risk_approvals),
            "trace_write_errors": list(getattr(trace, "write_errors", [])),
        }
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=REPORT)
    parser.add_argument("--trace", type=Path, default=TRACE)
    args = parser.parse_args()
    if args.output.exists() or args.trace.exists():
        raise FileExistsError("R2_S1_REFUSING_TO_OVERWRITE_EXISTING_REPORT")
    fast = run_mode(ReplayLogMode.FAST, None)
    detailed = run_mode(ReplayLogMode.DETAILED, args.trace)
    parity = fast["semantic"] == detailed["semantic"]
    if not parity:
        raise RuntimeError("R2_S1_FAST_DETAILED_SEMANTIC_PARITY_FAILED")
    manifest, _quotes, manifest_sha = load_fixture()
    report = {
        "schema": "q25-a8-r2-s1-base-strangle-e2e-v1",
        "report_id": "Q25_A8_R2_S1_BASE_STRANGLE_E2E_20261117",
        "verdict": "VALIDATION_ONLY_PASS" if parity else "FAIL",
        "interpretation": {
            "input_runtime_entry_group_close_fee_pnl": "PASS_VALIDATION_ONLY",
            "strategy_performance_certified": False,
            "production_or_live_ready": False,
            "actual_kis_fee_schedule_verified": False,
            "actual_kis_account_contract_identity_verified": False,
            "dte_operating_policy_verified": False,
        },
        "dataset_id": manifest["dataset_id"],
        "dataset_manifest_sha256": manifest_sha,
        "quote_sidecar_sha256": manifest["quote_rows_sha256"],
        "fast_detailed_semantic_parity": parity,
        "semantic_result": fast["semantic"],
        "fast_observer": fast["semantic"]["observer_summary"],
        "detailed_observer": detailed["semantic"]["observer_summary"],
        "detailed_trace_path": str(args.trace.relative_to(ROOT)).replace("\\", "/"),
        "detailed_trace_sha256": sha256_file(args.trace),
        "source_lineage": manifest["source_files"],
        "safety": manifest["safety"],
        "limitations": [
            "The 880.0 monthly reference is a validation-only candidate derived from the observed 878.83 open and nearest listed strike; U23 monthly-start policy remains unresolved.",
            "20261112 expiry is exact for B01611887 only; base call and base put use same monthly-series crosswalk, not contract-specific expiry evidence.",
            "250000 contract multiplier is validation-only and is not an account-authoritative KIS identity value.",
            "The 11/06 target contracts had no direct WS option quote; exit sidecar uses nearest available same-type 810.0 anchors with No.1538-style IV repricing, median spread, L1 depth proxy and anchor-age provenance.",
            "DTE4 is a validation-only boundary fixture based on the draft calendar crosswalk, not an approved operating DTE policy.",
            "Fee model is a synthetic 1000 KRW per contract per side fixture; actual KIS fees, taxes, margin and slippage remain unverified.",
            "All 12 operating risk limits remain null/fail-closed; validation strategy admission flags do not change operating risk limits.",
            "No Live, REAL_VTS, real-account, order API, new collection or collector restart was used.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "verdict": report["verdict"],
        "fast_detailed_semantic_parity": parity,
        "semantic_result": fast["semantic"],
        "report": str(args.output),
        "report_sha256": sha256_file(args.output),
        "trace": str(args.trace),
        "trace_sha256": sha256_file(args.trace),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
