from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
USER_PATH = ROOT / "config" / "USER_PARAMETERS.yaml"
SCHEMA_PATH = ROOT / "config" / "user_parameters.schema.yaml"
FORBIDDEN_KEYS = {
    "live_api_enabled", "real_vts_api_enabled", "order_submission_enabled",
    "execution_enabled", "orders_allowed", "allow_live_orders", "kis_api_allowed",
    "real_vts_allowed", "live_enabled", "runtime_enabled",
    "production_runtime_enabled", "shared_runtime_enabled", "runtime_eligible",
    "production_runtime_eligible", "enabled", "operational_config_mutated",
    "fail_closed_on_missing_identity_quote_or_risk_calculation",
}


def load_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def get_path(obj: Any, dotted: str) -> Any:
    cur = obj
    for part in dotted.split("."):
        cur = cur[part]
    return cur


def git_head_file(relpath: str) -> str | None:
    try:
        p = subprocess.run(
            ["git", "show", f"HEAD:{relpath}"], cwd=ROOT,
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        return p.stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def walk_keys(obj: Any):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield str(key)
            yield from walk_keys(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk_keys(value)


def leaf_paths(obj: Any, prefix: str = "") -> set[str]:
    if isinstance(obj, dict):
        paths: set[str] = set()
        for key, value in obj.items():
            child = f"{prefix}.{key}" if prefix else str(key)
            paths.update(leaf_paths(value, child))
        return paths
    if isinstance(obj, list):
        return {prefix}
    return {prefix}


def risk_chain_ok(risk: dict[str, Any]) -> bool:
    values = [
        risk["pair_max_loss_ratio"], risk["concurrent_total_risk_ratio"],
        risk["daily_loss_limit_ratio"], risk["weekly_loss_limit_ratio"],
        risk["max_drawdown_stop_ratio"],
    ]
    return values == sorted(values)


def strategy_constraints_ok(user: dict[str, Any]) -> bool:
    s3, s8 = user["S3"], user["S8"]
    return (
        s3["z_exit_threshold"] < s3["z_entry_threshold"] < s3["z_stop_loss_threshold"]
        and s3["convergence_exit_abs_z"] < s3["entry_abs_z"] < s3["stop_abs_z"]
        and s8["EXPIRY_HOLD_DTE_CUTOFF"] < s8["DTE_ENTRY"]
    )


def type_ok(value: Any, spec: dict[str, Any]) -> bool:
    typ = spec["type"]
    if typ == "nullable_number":
        return value is None or (isinstance(value, (int, float)) and not isinstance(value, bool))
    if typ == "nullable_integer":
        return value is None or (isinstance(value, int) and not isinstance(value, bool))
    if typ == "nullable_string":
        return value is None or isinstance(value, str)
    if typ == "nullable_integer":
        return value is None or (isinstance(value, int) and not isinstance(value, bool))
    if typ == "boolean":
        return isinstance(value, bool)
    if typ == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if typ == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if typ == "time":
        return isinstance(value, str) and re.fullmatch(r"\d{2}:\d{2}:\d{2}", value) is not None
    if typ == "time_hm":
        return isinstance(value, str) and re.fullmatch(r"\d{2}:\d{2}", value) is not None
    if typ == "duration":
        return isinstance(value, str) and re.fullmatch(r"PT\d+[HMS]", value) is not None
    return isinstance(value, str)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    user = load_yaml(USER_PATH)
    schema = load_yaml(SCHEMA_PATH)
    params = schema["parameters"]

    forbidden = sorted(set(k.lower() for k in walk_keys(user)) & FORBIDDEN_KEYS)
    if forbidden:
        errors.append("안전 스위치 키 포함: " + ", ".join(forbidden))

    for path, spec in params.items():
        try:
            value = get_path(user, path)
        except (KeyError, TypeError):
            errors.append(f"필수 항목 누락: {path}")
            continue
        if not type_ok(value, spec):
            errors.append(f"자료형 오류: {path} expected={spec['type']} actual={type(value).__name__}")
            continue
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            lo, hi = spec.get("minimum"), spec.get("maximum")
            if lo is not None and value < lo:
                errors.append(f"허용 범위 미달: {path}={value} < {lo}")
            if hi is not None and value > hi:
                errors.append(f"허용 범위 초과: {path}={value} > {hi}")

    expected_top = {
        "공통_계좌_위험", "공통_실행", "S1", "S2", "S3", "S4", "S5",
        "S6", "S7", "S8", "S9", "수정_불필요_참고",
    }
    if set(user) != expected_top:
        errors.append(
            "최상위 키 불일치: missing="
            + ",".join(sorted(expected_top - set(user)))
            + " unknown="
            + ",".join(sorted(set(user) - expected_top))
        )
    expected_paths = set(params) | {"수정_불필요_참고.항목"}
    actual_paths = leaf_paths(user)
    if actual_paths != expected_paths:
        errors.append(
            "키 누락/알 수 없는 키: missing="
            + ",".join(sorted(expected_paths - actual_paths))
            + " unknown="
            + ",".join(sorted(actual_paths - expected_paths))
        )

    risk = user["공통_계좌_위험"]
    if not risk_chain_ok(risk):
        errors.append("위험 체계 단조성 위반: pair ≤ concurrent ≤ daily ≤ weekly ≤ drawdown")
    if not strategy_constraints_ok(user):
        errors.append("전략 상호 제약 위반: S3 Z 관계(exit < entry < stop), S8 DTE 관계(expiry cutoff < entry DTE)를 확인하세요.")
    if risk["pair_max_loss_ratio"] > 0.01:
        warnings.append("주의: 거래 pair 최대 손실률이 1%를 초과합니다.")
    if risk["concurrent_total_risk_ratio"] > 0.02:
        warnings.append("주의: 동시 총 위험률이 2%를 초과합니다.")
    if risk["daily_loss_limit_ratio"] > 0.02:
        warnings.append("주의: 일 손실 한도가 2%를 초과합니다.")
    if risk["weekly_loss_limit_ratio"] > 0.05:
        warnings.append("주의: 주 손실 한도가 5%를 초과합니다.")

    # Read-only C section must remain identical to the schema snapshot.
    c_rows = user["수정_불필요_참고"]["항목"]
    c_by_id = {row["id"]: row for row in c_rows}
    if len(c_by_id) != len(schema["c_reference"]):
        errors.append("C 참고 항목 수/중복 오류")
    if any(set(row) != {"id", "value", "unit", "source"} for row in c_rows):
        errors.append("C 참고 구역은 id/value/unit/source만 허용합니다.")
    for ref in schema["c_reference"]:
        row = c_by_id.get(ref["id"])
        expected_row = {"id": ref["id"], "value": ref.get("value"), "unit": ref.get("unit") or "미확인", "source": ref.get("source", "")}
        if row != expected_row:
            errors.append(f"C 읽기 전용 행 변경 또는 누락: {ref['id']}")

    capital = risk["계좌자본_원"]
    if capital is None:
        print("정보: 계좌자본=null → fail-closed 유지, 신규 진입 가능 pair=0")
    else:
        if not isinstance(capital, int) or isinstance(capital, bool) or capital <= 0:
            errors.append("계좌자본은 null 또는 양의 정수 KRW여야 합니다.")
        else:
            pair_loss = capital * risk["pair_max_loss_ratio"]
            strategy_premium = capital * risk["option_premium_budget_per_strategy_ratio"]
            aggregate_premium = capital * risk["aggregate_option_premium_budget_ratio"]
            print(f"정보: pair 손실 한도={pair_loss:,.0f}원")
            print(f"정보: 전략별 프리미엄 예산={strategy_premium:,.0f}원")
            print(f"정보: 전체 프리미엄 예산={aggregate_premium:,.0f}원")
            for name, reserve in (("S6", 607266), ("S9", 1040500)):
                status = "충족" if strategy_premium >= reserve else "부족"
                print(f"정보: {name} reserve {reserve:,.0f}원 대비 전략별 프리미엄 예산 {status}")
            total_reserve = 607266 + 1040500
            status = "충족" if aggregate_premium >= total_reserve else "부족"
            print(f"정보: S6+S9 reserve {total_reserve:,.0f}원 대비 전체 프리미엄 예산 {status}")
            print("정보: 자본 입력은 계산 참고용이며 운영 risk config/안전 게이트를 변경하지 않습니다. 신규 진입은 별도 승인 전까지 fail-closed입니다.")

    old_text = git_head_file("config/USER_PARAMETERS.yaml")
    old_user = yaml.safe_load(old_text) if old_text else None
    changed = []
    for path, spec in params.items():
        try:
            new_value = get_path(user, path)
            old_value = get_path(old_user, path) if old_user else spec.get("baseline_value")
        except (KeyError, TypeError):
            continue
        if old_value != new_value:
            changed.append((path, old_value, new_value, spec))
    if changed:
        print("\n영향 보고")
        print("| 항목 | 이전 → 새 값 | 영향 전략 | 재검증 범위 |")
        print("|---|---|---|---|")
        for path, old_value, new_value, spec in changed:
            print(
                f"| {path} | {old_value!r} → {new_value!r} | "
                f"{spec.get('strategy', 'GLOBAL')} | {spec.get('revalidation_scope', '영향 분석 필요')} |"
            )
    else:
        print("정보: 직전 커밋 대비 변경 항목 없음")

    for msg in warnings:
        print("주의: " + msg)
    if errors:
        for msg in errors:
            print("차단: " + msg)
        return 1
    print(
        f"검증 PASS: {len(params)}개 사용자 항목, "
        f"{len(schema['c_reference'])}개 C 참고 항목; 파일 읽기 전용 검증 완료"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
