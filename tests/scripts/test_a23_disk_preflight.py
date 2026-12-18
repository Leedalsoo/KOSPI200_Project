from __future__ import annotations

import pytest

from scripts.run_clean_full_pytest import disk_space_preflight


class Usage:
    def __init__(self, free: int) -> None:
        self.free = free


def test_low_c_space_does_not_block_when_d_has_capacity(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def disk_usage(drive: str) -> Usage:
        calls.append(drive)
        assert drive == "D:\\"
        return Usage(6 * 1024**3)

    monkeypatch.setattr("scripts.run_clean_full_pytest.shutil.disk_usage", disk_usage)

    assert disk_space_preflight("D:\\") == []
    assert calls == ["D:\\"]


def test_d_space_below_five_gib_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def disk_usage(drive: str) -> Usage:
        calls.append(drive)
        assert drive == "D:\\"
        return Usage(4 * 1024**3)

    monkeypatch.setattr("scripts.run_clean_full_pytest.shutil.disk_usage", disk_usage)

    assert disk_space_preflight("D:\\") == ["D:\\"]
    assert calls == ["D:\\"]
