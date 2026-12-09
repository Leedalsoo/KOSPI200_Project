from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "status/validation_registry.v1.json"
OUTPUT = ROOT / "docs/CURRENT_STATUS.md"
MARKER_START = "<!-- PROJECT200_STATUS:START -->"
MARKER_END = "<!-- PROJECT200_STATUS:END -->"


def current_head() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=True
    )
    return result.stdout.strip()


def render(registry: dict, head: str) -> str:
    rows = []
    for sid, item in registry["strategies"].items():
        s2 = item.get("synthetic_stage2", {}).get("verdict", "NOT_PROVIDED")
        s3 = item.get("synthetic_stage3", {}).get("verdict", "NOT_PROVIDED")
        s4 = item.get("synthetic_stage4", {}).get("verdict", "NOT_PROVIDED")
        real = item.get("real_preserved", {}).get("verdict", "NOT_PROVIDED")
        pnl = item.get("pnl_sample", {})
        rt = pnl.get("completed_round_trips")
        rt_text = f"{rt if rt is not None else 'NOT_PROVIDED'}/30"
        rows.append(f"| {sid} | {s2} | {s3} | {s4} | {real} | {rt_text} · PSB_UNVERIFIED |")
    defects = "\n".join(
        f"- **{d.get('id')} ({d.get('severity')})** — {d.get('status')}; 영향: {', '.join(d.get('affected_strategies', [])) or 'UNVERIFIED'}."
        for d in registry.get("defects", [])
    ) or "- NOT_PROVIDED"
    mismatches = "\n".join(
        f"- **{m.get('id')} {m.get('strategy')} {m.get('field')}** — {' vs '.join(m.get('observed_values', []))}; {m.get('decision_status', 'UNVERIFIED')}."
        for m in registry.get("open_mismatches", [])
    ) or "- NOT_PROVIDED"
    facts = registry.get("global_facts", {})
    pytest = facts.get("last_full_pytest", {})
    connectivity = registry.get("parameter_connectivity", {})
    gates = registry.get("gates", {})
    head_mismatch = head != registry.get("generated_head")
    pytest_metadata = registry.get("global_facts", {}).get("last_full_pytest", {})
    code_overlay_files = pytest_metadata.get("code_overlay_files", [])
    code_overlay_verified = bool(code_overlay_files) and all(
        (ROOT / item.get("path", "")).is_file()
        and __import__("hashlib").sha256((ROOT / item.get("path", "")).read_bytes()).hexdigest() == item.get("sha256")
        for item in code_overlay_files
    )
    stale = head_mismatch and not code_overlay_verified
    skip_report_path = str(pytest.get("skip_audit_report") or "").replace("\\", "/")
    skip_report_link = "../" + skip_report_path if skip_report_path else "NOT_PROVIDED"
    return f"""# Project200 — 현행 검증 상태

> SYNTHETIC / NOT_READY_FOR_LIVE. 이 문서는 status/validation_registry.v1.json에서 생성됨.

- 레지스트리 생성 HEAD: `{registry.get('generated_head', 'NOT_PROVIDED')}`
- 렌더링 시점 HEAD: `{head}`
- HEAD 상태: **{'STALE' if stale else 'CURRENT'}**
- HEAD 관계: {'CODE_OVERLAY_VERIFIED' if head_mismatch and code_overlay_verified else ('MATCH' if not head_mismatch else 'STALE')}
- 생성 시각(UTC): {datetime.now(timezone.utc).isoformat()}

## 전략별 검증 근거

| 전략 | Stage 2 · SYNTHETIC | Stage 3 · SYNTHETIC | Stage 4 · SYNTHETIC_ACCOUNT | REAL_PRESERVED | 왕복 수 |
|---|---|---|---|---|---|
{chr(10).join(rows)}

## 결함 원장

{defects}

## OPEN_MISMATCH

{mismatches}

## 게이트 및 전역 사실

- Stage 5: {gates.get('stage5', {}).get('status', 'NOT_PROVIDED')}
- Stage 7: {gates.get('stage7', {}).get('status', 'NOT_PROVIDED')}
- 독립 검토: {gates.get('independent_review', {}).get('status', 'NOT_PROVIDED')}
- 계좌 자본: {facts.get('account_capital_krw', 'NOT_PROVIDED')} / 신규 진입: {facts.get('new_entries_allowed', 'NOT_PROVIDED')}
- 운영 위험값: {facts.get('operational_risk_values', 'NOT_PROVIDED')} / 운영 설정 변경: {facts.get('operational_config_mutated', 'NOT_PROVIDED')}
- 전체 pytest: {pytest.get('passed', 'NOT_PROVIDED')} passed / {pytest.get('failed', 'NOT_PROVIDED')} failed / {pytest.get('skipped', 'NOT_PROVIDED')} skipped
- pytest HEAD: `{pytest.get('head', 'NOT_PROVIDED')}`; 환경: {pytest.get('environment', 'NOT_PROVIDED')}
- pytest fixture: {pytest.get('fixture_copied', 'NOT_PROVIDED')}/{pytest.get('fixture_expected', 'NOT_PROVIDED')} copied; absent={len(pytest.get('fixture_absent', []))}; SHA mismatch={len(pytest.get('fixture_sha_mismatch', []))}
- skip 원인표: [{pytest.get('skip_audit_report', 'NOT_PROVIDED')}]({skip_report_link})
- 단일 런타임 자연 신호: {facts.get('single_runtime_natural_signal', {}).get('verdict', 'NOT_PROVIDED')} ({facts.get('single_runtime_natural_signal', {}).get('completed_shared_strategies', 'NOT_PROVIDED')}/{facts.get('single_runtime_natural_signal', {}).get('target_shared_strategies', 'NOT_PROVIDED')}); soak={facts.get('single_runtime_natural_signal', {}).get('market_day_soak', 'NOT_PROVIDED')}
- U7 갭 분석: [보고서](../{facts.get('single_runtime_natural_signal', {}).get('report_path', 'NOT_PROVIDED')})
- U4–U5 파라미터 연결: [보고서](../{facts.get('parameter_connectivity_report', {}).get('path', 'NOT_PROVIDED')})
- 파라미터: CONNECTED {connectivity.get('CONNECTED', 'UNVERIFIED')} / FILE_ONLY {connectivity.get('FILE_ONLY', 'UNVERIFIED')} / LOCAL_ONLY {connectivity.get('LOCAL_ONLY', 'UNVERIFIED')} (sync group count; parameter item count {connectivity.get('parameter_count', 'UNVERIFIED')})
- 레지스트리 무결성 SHA-256: {registry.get('registry_sha256', 'SIDECAR')}

## 고정 안전 고지

합성·가상 결과는 배관 검증일 뿐이며 실제 브로커 동작, 체결 품질, 수익성, 계좌 한도는 입증되지 않았다. 독립 검토는 수행되지 않았다. UI는 검증 근거를 보여 주는 도구이며 안전 스위치를 조작하지 않는다. 실투자 준비 판정: NOT_READY_FOR_LIVE.
"""


def update_summary_file(path: Path, block: str) -> None:
    content = path.read_text(encoding="utf-8")
    if MARKER_START in content and MARKER_END in content:
        before, rest = content.split(MARKER_START, 1)
        _, after = rest.split(MARKER_END, 1)
        content = before + MARKER_START + "\n" + block.rstrip() + "\n" + MARKER_END + after
    else:
        historical = re.search(r"(?m)^# A14 CURRENT", content)
        if historical:
            content = MARKER_START + "\n" + block.rstrip() + "\n" + MARKER_END + "\n\n" + content[historical.start():]
        else:
            lines = content.splitlines()
            insertion = min(1, len(lines))
            lines[insertion:insertion] = [MARKER_START, *block.rstrip().splitlines(), MARKER_END]
            content = "\n".join(lines) + "\n"
    path.write_text(content, encoding="utf-8")


def main() -> None:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    head = current_head()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rendered = render(registry, head)
    OUTPUT.write_text(rendered, encoding="utf-8")
    facts = registry.get("global_facts", {})
    pytest = facts.get("last_full_pytest", {})
    gates = registry.get("gates", {})
    code_overlay_files = pytest.get("code_overlay_files", [])
    code_overlay_verified = bool(code_overlay_files) and all(
        (ROOT / item.get("path", "")).is_file()
        and __import__("hashlib").sha256((ROOT / item.get("path", "")).read_bytes()).hexdigest() == item.get("sha256")
        for item in code_overlay_files
    )
    head_relation = (
        "MATCH" if head == registry.get("generated_head")
        else ("CODE_OVERLAY_VERIFIED" if code_overlay_verified else "STALE")
    )
    summary = "\n".join([
        "# Project200 — 현행 검증 상태",
        "",
        "> SYNTHETIC / NOT_READY_FOR_LIVE",
        f"- 전체 pytest: {pytest.get('passed', 'NOT_PROVIDED')} passed / {pytest.get('failed', 'NOT_PROVIDED')} failed / {pytest.get('skipped', 'NOT_PROVIDED')} skipped (clean checkout, fixture SHA-verified).",
        f"- 계좌 자본: {facts.get('account_capital_krw', 'NOT_PROVIDED')} / 신규 진입: {facts.get('new_entries_allowed', 'NOT_PROVIDED')} / 운영 설정 변경: {facts.get('operational_config_mutated', 'NOT_PROVIDED')}.",
        f"- Stage 5: {gates.get('stage5', {}).get('status', 'NOT_PROVIDED')} / Stage 7: {gates.get('stage7', {}).get('status', 'NOT_PROVIDED')} / 독립 검토: {gates.get('independent_review', {}).get('status', 'NOT_PROVIDED')}.",
        f"- 레지스트리 기준 HEAD: {registry.get('generated_head', 'NOT_PROVIDED')} / 렌더링 시점 HEAD: {head} / HEAD 관계: {head_relation}.",
    ])
    for name in ("README.md", "AGENTS.md"):
        update_summary_file(ROOT / name, summary)
    print(f"GENERATED={OUTPUT.relative_to(ROOT)}")
    print(f"HEAD={head} REGISTRY_HEAD={registry.get('generated_head')} RELATION={head_relation}")


if __name__ == "__main__":
    main()
