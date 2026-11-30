from decimal import Decimal

from contracts.kis_index_futures_market_ws_adapter import KisIndexFuturesMarketObservation
from infrastructure.kis.track2_market_metrics_source import KISTrack2MarketMetricsSource


def _observation(hour: str, price: str, volume: str) -> KisIndexFuturesMarketObservation:
    return KisIndexFuturesMarketObservation(
        shrn_iscd="101S6000",
        observed_hour=hour,
        price=Decimal(price),
        volume=Decimal(volume),
        ask_price=Decimal(price) + Decimal("0.05"),
        bid_price=Decimal(price) - Decimal("0.05"),
        source="KIS:H0IFCNT0",
    )


def test_out_of_order_futures_tick_does_not_pollute_track2_volatility_windows() -> None:
    source = KISTrack2MarketMetricsSource(price_window=4, history_size=8)
    for hour, price, volume in (
        ("090001", "100.0", "10"),
        ("090002", "101.0", "11"),
        ("090003", "100.5", "12"),
        ("090004", "102.0", "13"),
        ("090005", "103.0", "14"),
    ):
        source.update(_observation(hour, price, volume))

    before = source.get_metrics("101S6000")
    assert before is not None

    # A delayed packet has a newer cumulative volume but an older event time.
    source.update(_observation("090003", "90.0", "15"))

    after = source.get_metrics("101S6000")
    assert after == before

    # The ignored packet must not advance cumulative volume either.
    source.update(_observation("090006", "104.0", "15"))
    final = source.get_metrics("101S6000")
    assert final is not None
    assert final.volume_window[-1] == Decimal("1")


def test_same_second_cumulative_volume_updates_remain_distinct_market_observations() -> None:
    source = KISTrack2MarketMetricsSource(price_window=2, history_size=4)
    source.update(_observation("090001", "100.0", "10"))
    source.update(_observation("090001", "101.0", "11"))
    source.update(_observation("090002", "102.0", "12"))

    metrics = source.get_metrics("101S6000")
    assert metrics is not None
    assert metrics.volume_window == (Decimal("1"), Decimal("1"))
    assert metrics.active_vol > 0
    assert metrics.base_vol > 0
