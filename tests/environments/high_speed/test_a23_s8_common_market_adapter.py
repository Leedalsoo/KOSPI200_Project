from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
from types import SimpleNamespace

import pytest

from environments.high_speed.a23_s8_common_market_adapter import (
    A23S8CommonMarketReplaySourceAdapter,
    A23S8CommonMarketValidationAdapter,
)
from environments.high_speed.synthetic_runtime_sources import build_synthetic_option_master_from_sources
from environments.high_speed.a23_s8_common_market_evidence import (
    build_a23_s8_common_market_evidence,
)
from tests.environments.high_speed.a23_s8_common_market_fixtures import (
    create_s8_common_base_fixture,
)

STRATEGY_ID = "track8_macro_regime_monthly_strangle"


def _adapter(tmp_path: Path, monkeypatch):
    base, profile_source, identities = create_s8_common_base_fixture(tmp_path)
    sidecar = tmp_path / "data" / "s8_common"
    build_a23_s8_common_market_evidence(
        base_dataset=base,
        output_dataset=sidecar,
        risk_profile_source=profile_source,
        repo_root=tmp_path,
    )
    monkeypatch.chdir(tmp_path)
    adapter = A23S8CommonMarketValidationAdapter(
        base_dataset=base,
        dataset=sidecar,
        manifest_path=sidecar / "manifest.json",
        risk_profile_path=sidecar / "risk_profile.json",
    )
    adapter.bind_run_id("A23-S8-ADAPTER-TEST")
    assert adapter.retry_calendar.source_type == "SYNTHETIC"
    assert adapter.retry_calendar.authoritative is False
    assert adapter.retry_calendar.timezone == "Asia/Seoul"
    submitted = datetime(2026, 10, 1, 9, 0, tzinfo=ZoneInfo("Asia/Seoul"))
    retry_day_two = datetime(2026, 10, 2, 14, 59, tzinfo=ZoneInfo("Asia/Seoul"))
    cutoff = datetime(2026, 10, 5, 15, 0, tzinfo=ZoneInfo("Asia/Seoul"))
    assert adapter.retry_calendar.is_retry_window_open(submitted, retry_day_two)
    assert not adapter.retry_calendar.is_retry_window_open(submitted, cutoff)
    return adapter, identities


def _identity(instrument_id: str, option_type: str, strike: str):
    return SimpleNamespace(
        shrn_iscd=instrument_id,
        expiry="20261112",
        option_type=option_type,
        strike=Decimal(strike),
        contract_multiplier=Decimal("250000"),
    )


def _prepared(instrument_id, identity, *, leg_id, side, quantity, bid, ask):
    leg = SimpleNamespace(
        leg_id=leg_id,
        side=side,
        quantity=quantity,
        instrument_id=instrument_id,
        option_type=identity.option_type,
        strike=identity.strike,
    )
    command = SimpleNamespace(instrument_id=instrument_id)
    return (
        leg,
        identity,
        "client-" + leg_id,
        command,
        None,
        Decimal(str(bid)),
        Decimal(str(ask)),
    )


def test_a23_s8_adapter_marks_short_common_market_ids_and_validates_identity_map(tmp_path, monkeypatch):
    adapter, ids = _adapter(tmp_path, monkeypatch)
    call_id = ids["20261112:CALL:530"]
    put_id = ids["20261112:PUT:500"]
    call = _identity(call_id, "CALL", "530")
    put = _identity(put_id, "PUT", "500")
    selection = SimpleNamespace(expiry="20261112", call=call, put=put)
    timestamp = "2026-10-01T09:00:00+09:00"
    quotes = {
        call_id: {
            "instrument_id": call_id, "timestamp": timestamp, "source": "SYNTHETIC:DERIVED_SCENARIO",
            "expiry": "20261112", "option_type": "CALL", "strike": "530",
            "contract_multiplier": "250000", "bid": "1.0", "ask": "1.1", "last": "1.05",
        },
        put_id: {
            "instrument_id": put_id, "timestamp": timestamp, "source": "SYNTHETIC:DERIVED_SCENARIO",
            "expiry": "20261112", "option_type": "PUT", "strike": "500",
            "contract_multiplier": "250000", "bid": "1.0", "ask": "1.1", "last": "1.05",
        },
    }
    marks = adapter.option_mark_prices(
        selection,
        market=SimpleNamespace(option_quotes_by_instrument_id=quotes),
        tick=SimpleNamespace(timestamp=timestamp),
    )
    assert marks == {"call": Decimal("1.05"), "put": Decimal("1.05")}

    stale_quotes = {key: dict(value) for key, value in quotes.items()}
    stale_quotes[call_id]["timestamp"] = "2026-10-01T09:01:00+09:00"
    assert adapter.option_mark_prices(
        selection,
        market=SimpleNamespace(option_quotes_by_instrument_id=stale_quotes),
        tick=SimpleNamespace(timestamp=timestamp),
    ) is None

    mismatched = _identity(call_id, "CALL", "535")
    assert adapter.option_mark_prices(
        SimpleNamespace(expiry="20261112", call=mismatched, put=put),
        market=SimpleNamespace(option_quotes_by_instrument_id=quotes),
        tick=SimpleNamespace(timestamp=timestamp),
    ) is None


def test_a23_s8_adapter_validates_short_id_entry_and_close_via_manifest_identity_map(tmp_path, monkeypatch):
    adapter, ids = _adapter(tmp_path, monkeypatch)
    call_id = ids["20261112:CALL:530"]
    put_id = ids["20261112:PUT:500"]
    call = _identity(call_id, "CALL", "530")
    put = _identity(put_id, "PUT", "500")

    call_plan = SimpleNamespace(
        strategy_id=STRATEGY_ID, purpose="MONTHLY_STRANGLE_ENTRY_CALL", group_id="group-1"
    )
    put_plan = SimpleNamespace(
        strategy_id=STRATEGY_ID, purpose="MONTHLY_STRANGLE_ENTRY_PUT", group_id="group-1"
    )
    adapter.validate_group(
        call_plan,
        [_prepared(call_id, call, leg_id="call", side="BUY", quantity=1, bid="1.0", ask="1.1")],
    )
    adapter.validate_group(
        put_plan,
        [_prepared(put_id, put, leg_id="put", side="BUY", quantity=1, bid="1.0", ask="1.1")],
    )
    assert adapter.risk_audit_records[-1]["status"] == "ALLOW"

    close_plan = SimpleNamespace(
        strategy_id=STRATEGY_ID, purpose="MONTHLY_STRANGLE_CLOSE", group_id="group-1"
    )
    adapter.validate_group(
        close_plan,
        [
            _prepared(call_id, call, leg_id="close-call", side="SELL", quantity=1, bid="1.0", ask="1.1"),
            _prepared(put_id, put, leg_id="close-put", side="SELL", quantity=1, bid="1.0", ask="1.1"),
        ],
    )


def test_s8_first_leg_premium_block_rolls_back_empty_group_reservation(tmp_path, monkeypatch):
    adapter, ids = _adapter(tmp_path, monkeypatch)
    call_id = ids["20261112:CALL:530"]
    call = _identity(call_id, "CALL", "530")
    plan = SimpleNamespace(
        strategy_id=STRATEGY_ID, purpose="MONTHLY_STRANGLE_ENTRY_CALL", group_id="blocked-first-leg"
    )
    with pytest.raises(ValueError, match="S8_VALIDATION_PREMIUM_LIMIT_EXCEEDED"):
        adapter.validate_group(
            plan,
            [_prepared(call_id, call, leg_id="call", side="BUY", quantity=1, bid="9.8", ask="10.0")],
        )
    assert adapter.risk_audit_records[-1]["status"] == "BLOCKED_VALIDATION_PREMIUM_LIMIT"
    assert "blocked-first-leg" not in adapter._reserved


def test_s8_second_leg_premium_block_preserves_already_reserved_first_leg(tmp_path, monkeypatch):
    adapter, ids = _adapter(tmp_path, monkeypatch)
    call_id = ids["20261112:CALL:530"]
    put_id = ids["20261112:PUT:500"]
    call = _identity(call_id, "CALL", "530")
    put = _identity(put_id, "PUT", "500")
    plan = SimpleNamespace(
        strategy_id=STRATEGY_ID, purpose="MONTHLY_STRANGLE_ENTRY_CALL", group_id="blocked-second-leg"
    )
    adapter.validate_group(
        plan,
        [_prepared(call_id, call, leg_id="call", side="BUY", quantity=1, bid="1.0", ask="1.1")],
    )
    plan.purpose = "MONTHLY_STRANGLE_ENTRY_PUT"
    with pytest.raises(ValueError, match="S8_VALIDATION_PREMIUM_LIMIT_EXCEEDED"):
        adapter.validate_group(
            plan,
            [_prepared(put_id, put, leg_id="put", side="BUY", quantity=1, bid="9.3", ask="9.5")],
        )
    assert adapter.risk_audit_records[-1]["status"] == "BLOCKED_VALIDATION_PREMIUM_LIMIT"
    assert set(adapter._reserved["blocked-second-leg"]) == {"call"}
    assert adapter._reserved["blocked-second-leg"]["call"] == Decimal("275000.0")

def test_a23_s8_replay_source_adapts_manifest_bound_quote_rows_as_quote_only(tmp_path, monkeypatch):
    adapter, _ = _adapter(tmp_path, monkeypatch)
    source = A23S8CommonMarketReplaySourceAdapter(
        dataset=adapter.dataset,
        validation_adapter=adapter,
    )
    output = (adapter.dataset / Path(adapter.manifest["output_path"]).name)
    with output.open(encoding="utf-8") as handle:
        raw = json.loads(next(line for line in handle if line.strip()))

    adapted = source.adapt_record(raw)
    tick = adapted["tick"]

    assert adapted["provenance"] == "DERIVED_SCENARIO"
    assert tick["synthetic_contract_id"] == raw["instrument_id"]
    assert tick["strike_price"] == raw["strike"]
    assert tick["quote_only"] is True
    assert tick["volume"] is None
    assert tick["validation_only"] is True
    assert adapted["scenario_metadata"]["product_series"] == "monthly:202611"


def test_a23_s8_replay_source_rejects_quote_identity_mismatch(tmp_path, monkeypatch):
    adapter, _ = _adapter(tmp_path, monkeypatch)
    source = A23S8CommonMarketReplaySourceAdapter(
        dataset=adapter.dataset,
        validation_adapter=adapter,
    )
    output = (adapter.dataset / Path(adapter.manifest["output_path"]).name)
    with output.open(encoding="utf-8") as handle:
        raw = json.loads(next(line for line in handle if line.strip()))
    raw["strike"] = str(Decimal(str(raw["strike"])) + Decimal("2.5"))

    with pytest.raises(ValueError, match="A23_S8_REPLAY_SOURCE_IDENTITY_MISMATCH"):
        source.adapt_record(raw)


def test_a23_s8_quote_only_source_is_included_in_one_synthetic_option_master(tmp_path, monkeypatch):
    adapter, ids = _adapter(tmp_path, monkeypatch)
    source = A23S8CommonMarketReplaySourceAdapter(
        dataset=adapter.dataset,
        validation_adapter=adapter,
    )
    master = build_synthetic_option_master_from_sources(((adapter.dataset, source),))

    assert master.get_contract_identity(ids["20261112:CALL:530"]) is not None
    assert master.get_contract_identity(ids["20261112:PUT:500"]) is not None
