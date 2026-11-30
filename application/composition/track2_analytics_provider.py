"""Compose Strategy 2's canonical AnalyticsSnapshot from runtime observations."""
from __future__ import annotations

from contracts.analytics import AnalyticsProvenance, AnalyticsRequest, MarketSnapshot
from core.analytics.engine import AnalyticsEngine
from core.analytics.track2 import build_track2_evaluators
from core.analytics.common import COMMON_METRIC_CONTRACTS, merge_analytics_snapshots


def build_track2_analytics_snapshot(data, *, run_id: str, common_snapshot=None):
    observations = {
        "bbw_window": data.bbw_window,
        "volume_window": data.volume_window,
        "basis": data.basis,
        "put_iv": data.put_iv,
        "call_iv": data.option_iv,
        "poc_price": data.poc_price,
        "bid_qtys": data.option_bid_qtys,
        "ask_qtys": data.option_ask_qtys,
        "active_vol": data.active_vol,
        "base_vol": data.base_vol,
    }
    if any(value is None for value in observations.values()):
        return None
    snapshot = MarketSnapshot(
        run_id=run_id,
        as_of=data.as_of,
        provenance=AnalyticsProvenance(source="standard-runtime.track2"),
        instrument_identity=None,
        observations=observations,
    )
    keys = (
        ("volatility.bbw", ("bbw_window",)),
        ("volume.z_score", ("volume_window",)),
        ("microstructure.obi", ("bid_qtys", "ask_qtys")),
        ("futures.basis", ("basis",)),
        ("options.put_iv", ("put_iv",)),
        ("options.call_iv", ("call_iv",)),
        ("options.atm_iv", ("call_iv", "put_iv")),
        ("volume_profile.poc", ("poc_price",)),
        ("volatility.active", ("active_vol",)),
        ("volatility.base", ("base_vol",)),
    )
    requests = tuple(
        AnalyticsRequest(
            metric_key=key,
            timeframe="tick",
            window=1 if common_snapshot is not None else 20,
            dependencies=deps,
            freshness_seconds=1.0,
            source_requirement="authoritative",
            analytics_version="1",
        )
        for key, deps in keys
    )
    common_keys = set(COMMON_METRIC_CONTRACTS) if common_snapshot is not None else set()
    requests = tuple(request for request in requests if request.metric_key not in common_keys)
    if not requests:
        return common_snapshot
    strategy_snapshot = AnalyticsEngine(build_track2_evaluators()).evaluate(snapshot, requests)
    return merge_analytics_snapshots(common_snapshot, strategy_snapshot) if common_snapshot is not None else strategy_snapshot
