from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from environments.high_speed.a23_s7_weekly_sidecar_generator import _build_weekly_groups


def test_monday_and_thursday_weekly_groups_use_their_own_natural_entry_dates():
    days = (
        date(2026, 10, 12),
        date(2026, 10, 13),
        date(2026, 10, 14),
        date(2026, 10, 15),
        date(2026, 10, 16),
        date(2026, 10, 19),
        date(2026, 10, 20),
        date(2026, 10, 21),
        date(2026, 10, 22),
    )
    ticks = (
        (datetime(2026, 10, 12, 10, 0, tzinfo=timezone.utc), Decimal("1200")),
        (datetime(2026, 10, 15, 10, 0, tzinfo=timezone.utc), Decimal("1205")),
    )

    groups = _build_weekly_groups(days, ticks, start=days[0], end=days[-1])

    assert [(group["series"], group["entry"], group["expiry"]) for group in groups] == [
        ("MONDAY_WEEKLY", date(2026, 10, 12), date(2026, 10, 19)),
        ("THURSDAY_WEEKLY", date(2026, 10, 15), date(2026, 10, 22)),
    ]


def test_weekly_sidecar_requires_monday_10am_spot_reference():
    days = (date(2026, 10, 12), date(2026, 10, 15), date(2026, 10, 19))

    with pytest.raises(ValueError, match="A23_S7_10AM_REFERENCE_MISSING"):
        _build_weekly_groups(days, (), start=days[0], end=days[-1])
