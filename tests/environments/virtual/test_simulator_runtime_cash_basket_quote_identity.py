from environments.virtual.market.simulator_runtime import VirtualMarketSimulatorRuntime


def test_replay_cash_basket_quote_store_preserves_synthetic_instrument_identity():
    market = VirtualMarketSimulatorRuntime()
    timestamp = "2026-11-02T09:10:00+09:00"
    first = "SYNTHETIC_CASH_BASKET:S3:SCENARIO_A"
    second = "SYNTHETIC_CASH_BASKET:S3:SCENARIO_B"
    common = dict(timestamp=timestamp, unit_multiplier=1, source="SYNTHETIC:DERIVED_SCENARIO")
    market.register_replay_cash_basket_quote(
        instrument_id=first, bid=49999.0, ask=50001.0, last=50000.0, **common
    )
    market.register_replay_cash_basket_quote(
        instrument_id=second, bid=50999.0, ask=51001.0, last=51000.0, **common
    )

    quotes = market.cash_basket_quotes_by_instrument_id
    assert quotes[first]["instrument_id"] == first
    assert quotes[first]["last"] == 50000.0
    assert quotes[second]["instrument_id"] == second
    assert quotes[second]["last"] == 51000.0
    assert quotes[first]["unit_multiplier"] == 1
    assert quotes[first]["source"] == "SYNTHETIC:DERIVED_SCENARIO"
    quotes[first]["last"] = -1
    assert market.cash_basket_quotes_by_instrument_id[first]["last"] == 50000.0



def test_replay_cash_basket_quote_rejects_non_synthetic_or_unverified_values():
    import pytest

    market = VirtualMarketSimulatorRuntime()
    with pytest.raises(ValueError, match="VMS_REPLAY_CASH_BASKET_SYNTHETIC_SOURCE_REQUIRED"):
        market.register_replay_cash_basket_quote(
            instrument_id="CASH", bid=99, ask=100, last=99.5,
            timestamp="2026-11-02T09:10:00+09:00", unit_multiplier=1, source="BROKER:LIVE",
        )
    with pytest.raises(ValueError, match="VMS_REPLAY_CASH_BASKET_TIMESTAMP_UNVERIFIED"):
        market.register_replay_cash_basket_quote(
            instrument_id="CASH", bid=99, ask=100, last=99.5,
            timestamp="2026-11-02T09:10:00", unit_multiplier=1,
        )
    with pytest.raises(ValueError, match="VMS_REPLAY_CASH_BASKET_BID_ASK_INVALID"):
        market.register_replay_cash_basket_quote(
            instrument_id="CASH", bid=101, ask=100, last=100.5,
            timestamp="2026-11-02T09:10:00+09:00", unit_multiplier=1,
        )
