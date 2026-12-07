from __future__ import annotations

import argparse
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
MANIFEST = "config/strategies/strategy-manifest.v1.json"


def get_path(obj: Any, dotted: str) -> Any:
    cur = obj
    for part in dotted.split("."):
        if isinstance(cur, list):
            if part.isdigit():
                cur = cur[int(part)]
            else:
                cur = next(row for row in cur if isinstance(row, dict) and row.get("strategy_id") == part)
        else:
            cur = cur[part]
    return cur


def parse_source(path: Path, text: str | None = None) -> Any:
    raw = path.read_text(encoding="utf-8-sig") if text is None else text
    return json.loads(raw) if path.suffix.lower() == ".json" else yaml.safe_load(raw)


def equivalent(left: Any, right: Any) -> bool:
    if left == right:
        return True
    if isinstance(left, bool) or isinstance(right, bool):
        return False
    try:
        from decimal import Decimal
        if isinstance(left, (int, float, str)) and isinstance(right, (int, float, str)):
            return Decimal(str(left)) == Decimal(str(right))
    except Exception:
        return False
    return False


def coerce_to_source(value: Any, baseline: Any) -> Any:
    if isinstance(baseline, str) and isinstance(value, (int, float)) and not isinstance(value, bool):
        from decimal import Decimal
        old = Decimal(baseline)
        places = max(0, -old.as_tuple().exponent)
        return format(Decimal(str(value)).quantize(Decimal(1).scaleb(-places)), "f")
    if isinstance(baseline, str) and isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(baseline, int) and not isinstance(baseline, bool) and isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(baseline, float) and isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    return value


def git_head_text(relpath: str) -> str | None:
    try:
        p = subprocess.run(
            ["git", "show", f"HEAD:{relpath}"], cwd=ROOT,
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        return p.stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def skip_ws(text: str, pos: int) -> int:
    while pos < len(text) and text[pos].isspace():
        pos += 1
    return pos


def json_value_end(text: str, pos: int) -> int:
    pos = skip_ws(text, pos)
    ch = text[pos]
    if ch == "{":
        i = skip_ws(text, pos + 1)
        if text[i] == "}":
            return i + 1
        while True:
            _, i = json.JSONDecoder().raw_decode(text, i)
            i = skip_ws(text, i)
            if text[i] != ":":
                raise ValueError("invalid JSON object")
            i = skip_ws(text, i + 1)
            i = json_value_end(text, i)
            i = skip_ws(text, i)
            if text[i] == "}":
                return i + 1
            if text[i] != ",":
                raise ValueError("invalid JSON object separator")
            i = skip_ws(text, i + 1)
    if ch == "[":
        i = skip_ws(text, pos + 1)
        if text[i] == "]":
            return i + 1
        while True:
            i = json_value_end(text, i)
            i = skip_ws(text, i)
            if text[i] == "]":
                return i + 1
            if text[i] != ",":
                raise ValueError("invalid JSON array separator")
            i = skip_ws(text, i + 1)
    _, end = json.JSONDecoder().raw_decode(text, pos)
    return end


def locate_json(text: str, parts: list[str], start: int = 0) -> tuple[int, int]:
    start = skip_ws(text, start)
    if not parts:
        return start, json_value_end(text, start)
    if text[start] == "{":
        i = skip_ws(text, start + 1)
        while i < len(text) and text[i] != "}":
            key, after_key = json.JSONDecoder().raw_decode(text, i)
            i = skip_ws(text, after_key)
            if text[i] != ":":
                raise ValueError("invalid JSON key separator")
            value_start = skip_ws(text, i + 1)
            value_end = json_value_end(text, value_start)
            if str(key) == parts[0]:
                if len(parts) == 1:
                    return value_start, value_end
                return locate_json(text, parts[1:], value_start)
            i = skip_ws(text, value_end)
            if text[i] == ",":
                i = skip_ws(text, i + 1)
            else:
                break
    if text[start] == "[":
        i = skip_ws(text, start + 1)
        if not parts[0].isdigit():
            while i < len(text) and text[i] != "]":
                end = json_value_end(text, i)
                candidate = json.loads(text[i:end])
                if isinstance(candidate, dict) and candidate.get("strategy_id") == parts[0]:
                    if len(parts) == 1:
                        return i, end
                    return locate_json(text, parts[1:], i)
                i = skip_ws(text, end)
                if text[i] == ",":
                    i = skip_ws(text, i + 1)
        else:
            idx = int(parts[0])
            for current in range(idx + 1):
                end = json_value_end(text, i)
                if current == idx:
                    if len(parts) == 1:
                        return i, end
                    return locate_json(text, parts[1:], i)
                i = skip_ws(text, end)
                if text[i] == ",":
                    i = skip_ws(text, i + 1)
    raise KeyError("JSON path not found: " + ".".join(parts))


def yaml_scalar(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def locate_yaml_line(text: str, dotted: str) -> tuple[int, int, int]:
    wanted = dotted.split(".")
    stack: list[tuple[int, str]] = []
    lines = text.splitlines(keepends=True)
    offset = 0
    for line_no, line in enumerate(lines):
        stripped = line.lstrip(" ")
        if not stripped.strip() or stripped.startswith("#") or stripped.startswith("- "):
            offset += len(line)
            continue
        indent = len(line) - len(stripped)
        match = re.match(r"([^:#][^:]*):(?:[ \t]*(.*?))?(?:\r?\n)?$", stripped)
        if not match:
            offset += len(line)
            continue
        key = match.group(1).strip().strip("'\"")
        value_part = match.group(2) or ""
        while stack and stack[-1][0] >= indent:
            stack.pop()
        current_path = [x[1] for x in stack] + [key]
        if current_path == wanted:
            if not value_part.strip():
                raise ValueError(f"YAML path is not a scalar: {dotted}")
            prefix_len = len(line) - len(stripped) + match.start(2)
            raw = value_part
            comment_at = raw.find(" #")
            if comment_at >= 0:
                raw = raw[:comment_at]
            raw = raw.rstrip()
            start = offset + prefix_len
            end = start + len(raw)
            return line_no, start, end
        if not value_part.strip():
            stack.append((indent, key))
        offset += len(line)
    raise KeyError("YAML path not found: " + dotted)


def replace_text_value(relpath: str, text: str, dotted: str, value: Any) -> str:
    path = ROOT / relpath
    if path.suffix.lower() == ".json":
        start, end = locate_json(text, dotted.split("."))
        return text[:start] + json.dumps(value, ensure_ascii=False, separators=(",", ":")) + text[end:]
    _, start, end = locate_yaml_line(text, dotted)
    return text[:start] + yaml_scalar(value) + text[end:]


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="기본 동작: 변경 계획만 출력")
    mode.add_argument("--apply", action="store_true", help="검증 통과 후 값만 제자리 치환")
    args = parser.parse_args()
    user = yaml.safe_load(USER_PATH.read_text(encoding="utf-8"))
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))

    check = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_user_parameters.py")],
        cwd=ROOT,
    )
    if check.returncode:
        print("차단: validate 실패로 sync를 중단합니다.")
        return check.returncode

    changes: dict[str, str] = {}
    blocked: list[str] = []
    no_change = 0
    for parameter_path, spec in schema["parameters"].items():
        desired = get_path(user, parameter_path)
        targets = spec.get("targets", [])
        sync_mode = spec.get("sync_mode", "blocked")
        if sync_mode == "local_only":
            if desired != spec.get("baseline_value"):
                print(f"local-only: {parameter_path} — 계산 참고값이며 운영 설정으로 동기화하지 않음")
            continue
        if desired != spec.get("baseline_value") and sync_mode != "mapped":
            blocked.append(
                f"{parameter_path}: 동작 보존이 입증된 동기화 경로 없음 "
                f"(hardcoded={len(spec.get('hardcoded_locations', []))}, blocked={spec.get('blocked_targets', [])})"
            )
            continue
        if sync_mode == "mapped" and not targets:
            blocked.append(f"{parameter_path}: mapped로 분류됐지만 대상 경로가 없습니다.")
            continue
        for target in targets:
            relpath, dotted = target["path"], target["key"]
            allowed = relpath == MANIFEST or relpath.startswith("config/validation_only/")
            if not allowed:
                blocked.append(f"{parameter_path}: 허용되지 않은 대상 {relpath}")
                continue
            path = ROOT / relpath
            if not path.is_file():
                blocked.append(f"{parameter_path}: 대상 파일 없음 {relpath}")
                continue
            current_text = changes.get(relpath, path.read_text(encoding="utf-8-sig"))
            current_obj = parse_source(path, current_text)
            current_value = get_path(current_obj, dotted)
            if equivalent(current_value, desired):
                no_change += 1
                continue
            base_text = git_head_text(relpath)
            if base_text is None:
                blocked.append(f"{parameter_path}: HEAD 기준 파일 없음 {relpath}")
                continue
            base_obj = parse_source(path, base_text)
            base_value = get_path(base_obj, dotted)
            if not equivalent(current_value, base_value):
                blocked.append(
                    f"{parameter_path}: 원본 설정이 HEAD와 달라 충돌 {relpath}:{dotted} "
                    f"(HEAD={base_value!r}, current={current_value!r}, desired={desired!r})"
                )
                continue
            source_value = coerce_to_source(desired, base_value)
            new_text = replace_text_value(relpath, current_text, dotted, source_value)
            changes[relpath] = new_text
            print(f"변경 예정: {relpath}:{dotted} {current_value!r} → {desired!r}")

    if blocked:
        for item in blocked:
            print("차단: " + item)
        print(f"sync BLOCKED: 변경 파일 {len(changes)}, 차단 항목 {len(blocked)}")
        return 2

    if not changes:
        print(f"sync diff=0: 대상 값 {no_change}개 일치, 파일 변경 없음")
        return 0

    if not args.apply:
        print(f"sync dry-run: {len(changes)}개 파일, 값 변경 {len(changes)}개 파일; 실제 쓰기 없음")
        return 0

    for relpath, text in changes.items():
        (ROOT / relpath).write_text(text, encoding="utf-8", newline="")
    print(f"sync apply 완료: {len(changes)}개 파일의 값만 치환했습니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
