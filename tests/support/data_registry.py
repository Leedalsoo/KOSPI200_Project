from __future__ import annotations

import hashlib
import json
import shutil
import stat
from collections.abc import Iterable
from pathlib import Path


class DataRegistryError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or any(part in {"..", ""} for part in path.parts):
        raise DataRegistryError(f"unsafe registry path: {value}")
    return path


def materialize_registered_inputs(
    repo_root: Path,
    source_roots: Iterable[Path],
    registry_path: Path,
    *,
    marker_path: Path | None = None,
) -> list[dict[str, str]]:
    repo_root = repo_root.resolve()
    roots = [Path(root).resolve() for root in source_roots]
    registry = json.loads(Path(registry_path).read_text(encoding="utf-8"))
    if registry.get("schema_version") != 1:
        raise DataRegistryError("unsupported test data registry schema")

    if marker_path is not None:
        preserved = cleanup_registered_inputs(repo_root, marker_path)
        if preserved:
            raise DataRegistryError(
                "previous temporary inputs were modified and cannot be safely cleaned: "
                + ", ".join(preserved)
            )

    created: list[dict[str, str]] = []
    for entry in registry.get("entries", []):
        relative = _safe_relative_path(entry["path"])
        expected = str(entry["sha256"]).lower()
        destination = (repo_root / relative).resolve()
        if repo_root not in destination.parents:
            raise DataRegistryError(f"registry path escapes repository: {relative}")

        if destination.exists():
            if not destination.is_file():
                raise DataRegistryError(f"registered input is not a file: {relative}")
            actual = sha256_file(destination)
            if actual != expected:
                raise DataRegistryError(
                    f"existing checkout input SHA mismatch: {relative}; "
                    f"expected={expected}; actual={actual}; refusing overwrite"
                )
            continue

        matches: list[Path] = []
        mismatches: list[str] = []
        for source_root in roots:
            source = source_root / relative
            if not source.is_file():
                continue
            actual = sha256_file(source)
            if actual == expected:
                matches.append(source)
            else:
                mismatches.append(f"{source}={actual}")

        if not matches:
            raise DataRegistryError(
                f"no preserved source matches registry SHA for {relative}; "
                f"expected={expected}; candidates={mismatches}"
            )

        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(matches[0], destination)
        destination.chmod(destination.stat().st_mode | stat.S_IWRITE)
        actual = sha256_file(destination)
        if actual != expected:
            destination.unlink(missing_ok=True)
            raise DataRegistryError(
                f"copied input SHA mismatch: {relative}; expected={expected}; actual={actual}"
            )
        created.append({"path": relative.as_posix(), "sha256": expected})

    if marker_path is not None and created:
        marker_path.parent.mkdir(parents=True, exist_ok=True)
        marker_path.write_text(
            json.dumps({"schema_version": 1, "created": created}, indent=2) + "\n",
            encoding="utf-8",
        )
    return created


def cleanup_registered_inputs(repo_root: Path, marker_path: Path) -> list[str]:
    repo_root = repo_root.resolve()
    marker_path = Path(marker_path)
    if not marker_path.is_file():
        return []
    marker = json.loads(marker_path.read_text(encoding="utf-8"))
    preserved: list[str] = []
    remaining: list[dict[str, str]] = []
    for entry in marker.get("created", []):
        relative = _safe_relative_path(entry["path"])
        expected = str(entry["sha256"]).lower()
        target = (repo_root / relative).resolve()
        if repo_root not in target.parents:
            preserved.append(relative.as_posix())
            remaining.append({"path": relative.as_posix(), "sha256": expected})
            continue
        if not target.is_file():
            continue
        if sha256_file(target) == expected:
            try:
                target.chmod(target.stat().st_mode | stat.S_IWRITE)
                target.unlink()
            except OSError:
                preserved.append(relative.as_posix())
                remaining.append({"path": relative.as_posix(), "sha256": expected})
        else:
            preserved.append(relative.as_posix())
            remaining.append({"path": relative.as_posix(), "sha256": expected})
    if remaining:
        marker_path.write_text(
            json.dumps({"schema_version": 1, "created": remaining}, indent=2) + "\n",
            encoding="utf-8",
        )
    else:
        marker_path.unlink(missing_ok=True)
    return preserved