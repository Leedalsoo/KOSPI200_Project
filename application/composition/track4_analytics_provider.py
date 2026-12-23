"""Compose Strategy 4's canonical AnalyticsSnapshot."""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from contracts.analytics import AnalyticsMetric, AnalyticsProvenance, AnalyticsRequest, AnalyticsStatus, AnalyticsSnapshot, MarketSnapshot
from core.analytics.engine import AnalyticsEngine
from core.analytics.track4 import build_track4_evaluators
from core.analytics.common import build_common_analytics_snapshot, merge_analytics_snapshots


def override_s4_validation_volatility(
    snapshot: AnalyticsSnapshot, *, active_iv: Decimal, base_vol: Decimal,
) -> AnalyticsSnapshot:
    """Replace only S4's synthetic validation IV/base-vol inputs in its private snapshot."""
    active = Decimal(str(active_iv))
    base = Decimal(str(base_vol))
    if active <= 0 or base <= 0:
        raise ValueError("S4_SYNTHETIC_VOLATILITY_REFERENCES_MUST_BE_POSITIVE")
    metrics = dict(snapshot.metrics)
    provenance = (AnalyticsProvenance(
        source="validation-only-s4-stage11-synthetic-volatility",
        dependencies=("synthetic_option_iv_pair_mean", "synthetic_base_vol_reference"),
        source_as_of=snapshot.as_of,
    ),)
    for key, value in (
        ("volatility.active", active),
        ("volatility.base", base),
        ("volatility.ratio", active / base),
    ):
        metrics[key] = AnalyticsMetric(
            metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
            unit="decimal" if key != "volatility.ratio" else "ratio",
            as_of=snapshot.as_of, calculation_version="A23-STAGE11-S4",
            provenance=provenance,
        )
    return replace(snapshot, metrics=metrics)


def build_track4_analytics_snapshot(data, *, run_id: str, as_of, common_snapshot=None):
    observations = {
        "active_vol": data.active_vol,
        "base_vol": data.base_vol,
        "current_delta": data.current_delta,
        "current_gamma": data.current_gamma,
        "current_theta": data.current_theta,
        "current_pnl": data.current_pnl,
        "current_equity": data.current_equity,
        "price_history": data.price_history,
    }
    premium_spent = getattr(data, "premium_spent", None)
    if premium_spent is not None:
        observations["premium_spent"] = premium_spent
    snapshot = MarketSnapshot(
        run_id=run_id,
        as_of=as_of,
        provenance=AnalyticsProvenance(source="standard-runtime.track4"),
        instrument_identity=None,
        observations=observations,
    )
    keys = (
        ("volatility.active", ("active_vol",)),
        ("volatility.base", ("base_vol",)),
        ("volatility.ratio", ("active_vol", "base_vol")),
        ("options.delta", ("current_delta",)),
        ("options.gamma", ("current_gamma",)),
        ("options.theta", ("current_theta",)),
        ("portfolio.current_pnl", ("current_pnl",)),
        ("portfolio.equity", ("current_equity",)),
        ("price.tick_deadband", ("price_history",)),
    )
    if "premium_spent" in observations:
        keys += (("portfolio.premium_spent", ("premium_spent",)),)
    requests = tuple(
        AnalyticsRequest(key, "tick", 1, dependencies, 1.0, "authoritative", "1")
        for key, dependencies in keys
    )
    if common_snapshot is None:
        common_snapshot = build_common_analytics_snapshot(snapshot, ("volatility.ratio",))
    common_keys = set(common_snapshot.metrics)
    requests = tuple(request for request in requests if request.metric_key not in common_keys)
    if not requests:
        return common_snapshot
    strategy_snapshot = AnalyticsEngine(build_track4_evaluators()).evaluate(snapshot, requests)
    return merge_analytics_snapshots(common_snapshot, strategy_snapshot) if common_snapshot is not None else strategy_snapshot
