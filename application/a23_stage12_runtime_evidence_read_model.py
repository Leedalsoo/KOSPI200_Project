"""Read-only projection of the latest A23 per-strategy synthetic Runtime evidence."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any


REPORTS = {
    "S2": "reports/validation/A23_STAGE12_S2_COMMON_MARKET_RUNTIME_E2E_20261229.json",
    "S4": "reports/validation/A23_STAGE12_S4_COMMON_MARKET_RUNTIME_E2E_20261229.json",
    "S6": "reports/validation/A23_STAGE12_S6_COMMON_MARKET_RUNTIME_E2E_20261229.json",
    "S7": "reports/validation/A23_STAGE12_S7_COMMON_MARKET_FEE_E2E_20261229.json",
    "S8": "reports/validation/A23_STAGE12_S8_COMMON_MARKET_ADAPTER_AND_RISK_GATE_20261229.json",
    "S9": "reports/validation/A23_STAGE12_S9_COMMON_MARKET_RUNTIME_E2E_20261229.json",
}
S3_S5_REPORT = "reports/validation/A23_STAGE9_S3_S5_RUNTIME_NATURAL_SIGNAL_REPORT_20261223.md"


class A23Stage12RuntimeEvidenceReadModel:
    """Expose report-backed per-strategy facts without claiming a portfolio run."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self.root = (repo_root or Path(__file__).resolve().parents[1]).resolve()

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _head(self) -> str | None:
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=self.root,
                text=True, capture_output=True, timeout=3, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        return result.stdout.strip() if result.returncode == 0 else None

    def _git_head_match(self, relative: str, working_sha256: str) -> str:
        try:
            result = subprocess.run(
                ["git", "show", f"HEAD:{relative}"], cwd=self.root,
                capture_output=True, timeout=5, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return "GIT_HEAD_UNAVAILABLE"
        if result.returncode != 0:
            return "NOT_TRACKED_IN_HEAD"
        committed_sha256 = hashlib.sha256(result.stdout).hexdigest()
        return "GIT_HEAD_MATCH" if committed_sha256 == working_sha256 else "WORKTREE_DIFFERS_FROM_HEAD"

    def _load(self, strategy_id: str, relative: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
        path = (self.root / relative).resolve()
        try:
            path.relative_to(self.root)
            raw = path.read_bytes()
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("REPORT_OBJECT_REQUIRED")
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError):
            return None, {"path": relative, "sha256": None, "verification": "UNAVAILABLE"}
        digest = hashlib.sha256(raw).hexdigest()
        return data, {"path": relative, "sha256": digest, "verification": self._git_head_match(relative, digest)}

    def build(self) -> dict[str, Any]:
        rows: list[dict[str, Any]] = []
        for sid, relative in REPORTS.items():
            data, evidence = self._load(sid, relative)
            if data is None:
                rows.append({"strategy_id": sid, "stage": "STAGE12", "status": "EVIDENCE_UNAVAILABLE", "metrics": {}, "terminal": {}, "evidence": evidence})
                continue
            metrics: dict[str, Any] = {}
            terminal: dict[str, Any] = {}
            verdict = str(data.get("verdict") or data.get("status") or "UNSPECIFIED")
            if sid == "S2":
                runtime = data.get("runtime", {})
                state = data.get("terminal_state", {})
                metrics = {"signals": runtime.get("natural_strategy_signals"), "decisions": runtime.get("multi_leg_decisions"), "groups": runtime.get("completed_position_groups"), "execution_reports": runtime.get("execution_projections"), "fee_rows": runtime.get("fee_ledger_records")}
                terminal = {"open_lots": state.get("open_lots"), "pending_legs": state.get("pending_legs"), "flat": state.get("full_flatness_pass")}
            elif sid == "S4":
                metrics = {"signals": data.get("signals"), "routed": data.get("routed"), "fills": data.get("filled"), "rejected": data.get("rejected")}
                terminal = {"open_lots": data.get("final_open_lots"), "pending_legs": data.get("pending_legs"), "flat": data.get("final_open_lots") == 0 and data.get("final_account_positions") == 0 and data.get("pending_legs") == 0}
            elif sid == "S6":
                runtime = data.get("runtime", {})
                metrics = {"groups": runtime.get("position_group_ids"), "fills": runtime.get("fill_ledger_rows"), "risk_audits": runtime.get("risk_audit_records"), "policy_blocked_groups": runtime.get("blocked_budget_audit_count"), "fee_inclusive_net_pnl_krw": runtime.get("fee_inclusive_net_pnl_krw")}
                terminal = {"open_lots": runtime.get("final_open_lots"), "pending_legs": runtime.get("final_pending_legs"), "flat": runtime.get("final_open_lots") == 0 and runtime.get("final_pending_legs") == 0}
            elif sid == "S7":
                replay = data.get("replay", {})
                pnl = data.get("pnl_krw", {})
                metrics = {"groups": replay.get("position_groups"), "fills": replay.get("fills"), "risk_audits": replay.get("risk_audits"), "fee_inclusive_net_pnl_krw": pnl.get("fee_inclusive_net")}
                terminal = {"open_lots": replay.get("final_open_lots"), "pending_legs": replay.get("final_pending_legs"), "flat": replay.get("final_open_lots") == 0 and replay.get("final_pending_legs") == 0}
            elif sid == "S8":
                runtime = data.get("runtime_diagnostic", {})
                metrics = {"signals": runtime.get("natural_signals"), "risk_audits": runtime.get("risk_audits"), "risk_status": runtime.get("risk_audit_status"), "orders": runtime.get("orders_submitted"), "fills": runtime.get("fills"), "blocked_premium_krw": runtime.get("computed_gross_premium_krw")}
                terminal = {"open_lots": runtime.get("open_lots"), "pending_legs": runtime.get("pending_legs"), "flat": runtime.get("open_lots") == 0 and runtime.get("pending_legs") == 0}
            elif sid == "S9":
                metrics = {"natural_entry_days": data.get("natural_entry_days"), "signals": data.get("signals"), "routed": data.get("routed_orders"), "fills": data.get("fills"), "fee_assumption": data.get("fee_assumption")}
                terminal = {"open_lots": data.get("final_open_lots"), "pending_retries": len(data.get("pending_retries", {})), "flat": data.get("final_open_lots") == 0 and not data.get("pending_retries")}
            safety = data.get("safety", {})
            production_eligible = data.get("production_runtime_eligible", safety.get("production_runtime_eligible", False))
            if production_eligible is not False or data.get("live_orders", safety.get("live_orders_used", False)) is True:
                verdict = "SAFETY_FLAG_INVALID"
                evidence["verification"] = "SAFETY_REVIEW_REQUIRED"
            rows.append({
                "strategy_id": sid, "stage": "STAGE12", "status": verdict,
                "scope": str(data.get("scope") or "standalone synthetic Runtime"),
                "metrics": metrics, "terminal": terminal,
                "run_id": data.get("run_id"), "evidence": evidence,
                "code_commit": data.get("code_commit"),
            })

        s3s5_path = (self.root / S3_S5_REPORT).resolve()
        try:
            s3s5_path.relative_to(self.root)
            raw = s3s5_path.read_bytes()
            body = raw.decode("utf-8")
            sha = hashlib.sha256(raw).hexdigest()
            git_match = self._git_head_match(S3_S5_REPORT, sha)
            for sid in ("S3", "S5"):
                marker = f"## {sid}"
                present = marker in body and "STAGE9_SYNTHETIC_RUNTIME_PASS" in body
                rows.append({
                    "strategy_id": sid, "stage": "STAGE9",
                    "status": "STAGE9_SYNTHETIC_RUNTIME_PASS" if present else "EVIDENCE_UNAVAILABLE",
                    "scope": "Earlier standalone synthetic Runtime; Stage12 common-market result not recorded",
                    "metrics": {}, "terminal": {}, "run_id": None,
                    "evidence": {"path": S3_S5_REPORT, "sha256": sha, "verification": git_match if present else "CONTENT_CHECK_FAILED"},
                })
        except (OSError, UnicodeError, ValueError):
            for sid in ("S3", "S5"):
                rows.append({"strategy_id": sid, "stage": "STAGE9", "status": "EVIDENCE_UNAVAILABLE", "metrics": {}, "terminal": {}, "evidence": {"path": S3_S5_REPORT, "sha256": None, "verification": "UNAVAILABLE"}})

        rows.append({
            "strategy_id": "S1", "stage": "POLICY", "status": "SIGNAL_ONLY_EXECUTION_DISABLED",
            "scope": "No.1920 policy; execution remains disabled", "metrics": {}, "terminal": {},
            "evidence": {"path": None, "sha256": None, "verification": "POLICY_REFERENCE"},
        })
        order = {f"S{i}": i for i in range(1, 10)}
        rows.sort(key=lambda item: order[item["strategy_id"]])
        return {
            "schema_version": "a23-per-strategy-runtime-evidence-v1",
            "current_head": self._head(),
            "scope": "PER_STRATEGY_STANDALONE_EVIDENCE_ONLY",
            "all_nine_portfolio": "NOT RUN",
            "capital_sweep": "NOT RUN",
            "minimum_capital": "NOT RUN",
            "strategy_ranking": "NOT RUN",
            "overall_status": "SYNTHETIC / NOT_READY_FOR_LIVE",
            "strategies": rows,
        }
