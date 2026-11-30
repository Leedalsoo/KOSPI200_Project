from datetime import datetime, timezone
from decimal import Decimal

import pytest

from contracts.analytics import AnalyticsProvenance, AnalyticsRequest, MarketSnapshot
from core.analytics.common import COMMON_METRIC_CONTRACTS, build_common_analytics_snapshot
from core.analytics.engine import AnalyticsEngine
from core.analytics.track2 import build_track2_evaluators
from core.analytics.track7 import build_track7_evaluators
from core.analytics.track8 import build_track8_evaluators


AS_OF = datetime(2026, 11, 30, 1, 0, tzinfo=timezone.utc)
CALL_IV = Decimal("34.0221")
PUT_IV = Decimal("31.8457")
EXPECTED_UNIT = "source-native-unverified"


def _market():
    return MarketSnapshot(
        run_id="S2-IV-UNIT-VALIDATION",
        as_of=AS_OF,
        provenance=AnalyticsProvenance(source="synthetic-validation"),
        instrument_identity=None,
        observations={
            "call_iv": CALL_IV,
            "put_iv": PUT_IV,
            "atm_iv": CALL_IV,
            "active_vol": Decimal("0.012"),
            "base_vol": Decimal("0.010"),
        },
    )


def _evaluate(evaluators, keys):
    requests = tuple(
        AnalyticsRequest(key, "tick", 1, (dependency,), 1.0, "authoritative", "1")
        for key, dependency in keys
    )
    return AnalyticsEngine(evaluators).evaluate(_market(), requests)


def test_common_iv_metrics_do_not_claim_unverified_kis_numeric_scale():
    snapshot = build_common_analytics_snapshot(
        _market(), ("options.call_iv", "options.put_iv")
    )

    assert COMMON_METRIC_CONTRACTS["options.call_iv"].canonical_unit == EXPECTED_UNIT
    assert COMMON_METRIC_CONTRACTS["options.put_iv"].canonical_unit == EXPECTED_UNIT
    assert snapshot.get("options.call_iv").unit == EXPECTED_UNIT
    assert snapshot.get("options.put_iv").unit == EXPECTED_UNIT
    assert snapshot.get("options.call_iv").value == CALL_IV
    assert snapshot.get("options.put_iv").value == PUT_IV


@pytest.mark.parametrize(
    ("evaluators", "keys"),
    [
        (
            build_track2_evaluators(),
            (
                ("options.call_iv", "call_iv"),
                ("options.put_iv", "put_iv"),
                ("volatility.active", "active_vol"),
                ("volatility.base", "base_vol"),
            ),
        ),
        (
            build_track7_evaluators(),
            (
                ("options.call_iv", "call_iv"),
                ("options.put_iv", "put_iv"),
                ("options.skew", "call_iv"),
            ),
        ),
        (
            build_track8_evaluators(),
            (
                ("options.call_iv", "call_iv"),
                ("options.put_iv", "put_iv"),
                ("options.atm_iv", "atm_iv"),
            ),
        ),
    ],
)
def test_strategy_fallback_iv_metrics_use_same_unverified_source_unit(evaluators, keys):
    snapshot = _evaluate(evaluators, keys)

    for key, _ in keys:
        metric = snapshot.get(key)
        assert metric is not None
        if key.startswith("volatility."):
            assert metric.unit == "decimal"
        else:
            assert metric.unit == EXPECTED_UNIT

    assert snapshot.get("options.call_iv").value == CALL_IV
    assert snapshot.get("options.put_iv").value == PUT_IV


def test_track2_volatility_decimal_units_are_unchanged_by_iv_unit_reconciliation():
    snapshot = _evaluate(
        build_track2_evaluators(),
        (("volatility.active", "active_vol"), ("volatility.base", "base_vol")),
    )

    assert snapshot.get("volatility.active").unit == "decimal"
    assert snapshot.get("volatility.base").unit == "decimal"
