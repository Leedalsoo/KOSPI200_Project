from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from typing import Any


STRATEGY_ROWS = (
    ("S1", "TRACK1_TAIL_DEFENSE"),
    ("S2", "track2_asymmetric_trap"),
    ("S3", "Strategy_3_StatArb"),
    ("S4", "track4_gamma_scalping"),
    ("S5", "track5_gap_divergence"),
    ("S6", "track6_daily_tail_insurance"),
    ("S7", "track7_volatility_skew_weekly_insurance"),
    ("S8", "track8_macro_regime_monthly_strangle"),
    ("S9", "track9_event_overnight_insurance"),
)


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _number(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class A23Stage13PortfolioEvidenceReadModel:
    """Read-only evidence view for Stage13 shared-Runtime portfolio replays."""

    def __init__(self, repo_root: str | Path | None = None) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[1]).resolve()
        self.report_root = self.repo_root / "reports" / "validation"

    def build(self) -> dict[str, Any]:
        run_dirs = [
            path for path in self.report_root.glob("A23_STAGE13_S1_S9_*")
            if path.is_dir() and (path / "progress.json").is_file()
        ]
        run_dirs.sort(key=lambda path: (path / "progress.json").stat().st_mtime, reverse=True)
        if not run_dirs:
            return {
                "status": "NOT_RUN",
                "run_id": None,
                "configuration": {},
                "progress": {"batches": 0, "total_batches": 0, "percent": 0.0},
                "strategies": [
                    {"label": label, "strategy_id": strategy_id, "signal_count": 0, "position_group_count": 0, "net_pnl_krw": 0.0, "status": "NOT_RUN"}
                    for label, strategy_id in STRATEGY_ROWS
                ],
                "account": {},
                "terminal": {},
                "checks": {},
                "matrix": {"status": "NOT_RUN", "runs": []},
                "evidence": {},
            }

        run_dir = run_dirs[0]
        progress_path = run_dir / "progress.json"
        result_path = run_dir / "result.json"
        progress = _read_json(progress_path) or {}
        result = _read_json(result_path) or {}
        error_path = run_dir / "error.txt"
        error = error_path.read_text(encoding="utf-8", errors="replace")[-4000:] if error_path.is_file() else None

        progress_status = str(progress.get("status") or "")
        if result:
            status = "COMPLETED"
        elif progress_status.startswith(("INTERRUPTED_", "FAILED_DIAGNOSTIC_")):
            status = progress_status
        elif error:
            status = "FAILED"
        else:
            status = progress_status or "WAITING"
        batches = int(progress.get("batches", result.get("market", {}).get("batches", 0)) or 0)
        total_batches = int(progress.get("total_batches", result.get("market", {}).get("batches", 0)) or 0)
        signals = progress.get("signals") or result.get("strategy_signal_counts") or {}
        non_execution_signals = progress.get("non_execution_signals") or result.get("non_execution_signal_counts") or {}
        groups = result.get("strategy_groups") or {}
        strategies = []
        for label, strategy_id in STRATEGY_ROWS:
            group = groups.get(strategy_id) or {}
            signal_count = int(signals.get(strategy_id, 0) or 0)
            non_execution_signal_count = int(non_execution_signals.get(strategy_id, 0) or 0)
            strategies.append({
                "label": label,
                "strategy_id": strategy_id,
                "signal_count": signal_count,
                "non_execution_signal_count": non_execution_signal_count,
                "position_group_count": int(group.get("groups", 0) or 0) if result else None,
                "order_legs": int(group.get("order_legs", 0) or 0) if result else None,
                "filled_legs": int(group.get("filled_legs", 0) or 0) if result else None,
                "pending_legs": int(group.get("pending_legs", 0) or 0) if result else None,
                "rejected_legs": int(group.get("rejected_legs", 0) or 0) if result else None,
                "complete_groups": int(group.get("complete_groups", 0) or 0) if result else None,
                "net_pnl_krw": _number(group.get("net_pnl_krw")) if result else None,
                "fees_krw": _number(group.get("fees_krw")) if result else None,
                "status": "SIGNAL_ONLY" if non_execution_signal_count else ("SIGNAL_SEEN" if signal_count else ("NO_SIGNAL" if result else "WAITING")),
            })

        initial_capital = _number(progress.get("initial_capital_krw", result.get("initial_capital_krw")))
        margin_cap = _number(progress.get("margin_cap", result.get("margin_cap")), 0.5)
        peak_margin = _number(progress.get("peak_margin_krw", result.get("peak_margin_krw")))
        open_lots = int(result.get("open_lots", 0) or 0) if result else None
        pending_legs = int(result.get("pending_legs", 0) or 0) if result else None
        reconciliation = _number(result.get("cash_reconciliation_difference_krw"), float("inf")) if result else None
        applied_s5_days = sum(
            1 for item in (result.get("track5_daily_context_audit") or [])
            if isinstance(item, dict) and item.get("status") == "APPLIED"
        )
        checks = {
            "terminal_flat": (open_lots == 0 and pending_legs == 0) if result else None,
            "cash_reconciled_within_0_01_krw": abs(reconciliation) <= 0.01 if result else None,
            "margin_within_cap": initial_capital > 0 and peak_margin <= initial_capital * margin_cap if result else None,
            "s1_signal_seen": int(signals.get("TRACK1_TAIL_DEFENSE", 0) or 0) > 0 if result else None,
            "s3_signal_seen": int(signals.get("Strategy_3_StatArb", 0) or 0) > 0 if result else None,
            "s5_signal_seen": int(signals.get("track5_gap_divergence", 0) or 0) > 0 if result else None,
            "s5_daily_context_applied": applied_s5_days > 0 if result else None,
        }

        matrix_path = self.report_root / "A23_STAGE13_10_RUN_MATRIX_20261230.json"
        matrix_data = _read_json(matrix_path)
        matrix = matrix_data or {"status": "NOT_RUN", "runs": []}
        progress_percent = (100.0 * batches / total_batches) if total_batches else 0.0
        last_checkpoint = result.get("last_checkpoint") or {}
        s1_input_evidence = result.get("s1_input_evidence") or {}
        evidence = {
            "progress_path": str(progress_path.relative_to(self.repo_root)).replace("\\", "/"),
            "progress_sha256": sha256(progress_path.read_bytes()).hexdigest(),
            "result_path": str(result_path.relative_to(self.repo_root)).replace("\\", "/") if result_path.is_file() else None,
            "result_sha256": sha256(result_path.read_bytes()).hexdigest() if result_path.is_file() else None,
            "daily_context_path": "reports/validation/A23_STAGE13_TRACK5_DAILY_CONTEXT_AUDIT_20261230.json",
            "s1_event_count": int(progress.get("s1_event_count") or s1_input_evidence.get("event_count", 0) or 0),
            "s1_dataset_sha256": progress.get("s1_dataset_sha256") or s1_input_evidence.get("dataset_sha256"),
            "s2_terminal_quote_rows": int(result.get("s2_terminal_quote_rows", progress.get("s2_terminal_quote_rows", 0)) or 0),
            "s4_terminal_quote_rows": int(result.get("s4_terminal_quote_rows", progress.get("s4_terminal_quote_rows", 0)) or 0),
            "checkpoint_id": progress.get("checkpoint_id") or last_checkpoint.get("checkpoint_id"),
            "checkpoint_sha256": progress.get("checkpoint_sha256") or last_checkpoint.get("payload_sha256"),
            "next_batch_index": progress.get("next_batch_index") or last_checkpoint.get("batch_index"),
        }
        return {
            "status": status,
            "run_id": progress.get("run_id", result.get("run_id")),
            "configuration": {
                "period_months": progress.get("period_months", result.get("period_months", 3)),
                "initial_capital_krw": initial_capital,
                "margin_cap": margin_cap,
                "option_master_contracts": int(progress.get("option_master_contracts", result.get("option_master_contracts", 0)) or 0),
                "validation_only": True,
                "production_runtime_eligible": False,
            },
            "progress": {
                "batches": batches,
                "total_batches": total_batches,
                "percent": round(progress_percent, 2),
                "events": int(progress.get("events", 0) or 0),
                "published_ticks": int(progress.get("published_ticks", 0) or 0),
                "decisions": int(progress.get("decisions", 0) or 0),
                "elapsed_seconds": _number(progress.get("elapsed_seconds")),
                "peak_margin_krw": peak_margin,
                "source_batches": progress.get("source_batches") or result.get("source_batches") or {},
            },
            "strategies": strategies,
            "account": {
                "cash_delta_krw": _number(result.get("cash_delta_krw", progress.get("account_cash_delta_krw"))) if result or "account_cash_delta_krw" in progress else None,
            "realized_pnl_krw": _number(result.get("realized_pnl_krw", progress.get("account_realized_pnl_krw"))) if result or "account_realized_pnl_krw" in progress else None,
            "unrealized_pnl_krw": _number(result.get("unrealized_pnl_krw", progress.get("account_unrealized_pnl_krw"))) if result or "account_unrealized_pnl_krw" in progress else None,
            "account_net_pnl_krw": _number(result.get("account_net_pnl_krw", progress.get("account_net_pnl_krw"))) if result or "account_net_pnl_krw" in progress else None,
            "fee_total_krw": _number(result.get("fee_total_krw")) if result else None,
            "balances": result.get("account_balances") or progress.get("account_balances") or {},
            "snapshot_status": "FINAL" if result else "INTERIM_NOT_FINAL",
            },
            "terminal": {
                "open_lots_before_liquidation": int(result.get("open_lots_before_terminal_liquidation", 0) or 0) if result else None,
                "open_lots_after_liquidation": open_lots,
                "pending_legs": pending_legs,
                "liquidation_groups": result.get("terminal_liquidation_groups") or [],
                "cash_reconciliation_difference_krw": reconciliation,
                "status": "FINAL" if result else "NOT_RUN_UNTIL_REPLAY_COMPLETES",
            },
            "checks": checks,
            "matrix": matrix,
            "evidence": evidence,
            "error": error,
        }
