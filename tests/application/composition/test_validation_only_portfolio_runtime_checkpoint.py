from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from application.composition.validation_only_portfolio_runtime_checkpoint import (
    PortfolioRuntimeCheckpointIdentity,
    SqliteValidationOnlyPortfolioRuntimeCheckpointStore,
)


def _identity() -> PortfolioRuntimeCheckpointIdentity:
    return PortfolioRuntimeCheckpointIdentity(
        run_id="A23-STAGE13-TEST-RUN", runtime_id="RUNTIME-ONE", account_id="ACCOUNT-ONE",
        option_master_sha256="a" * 64, source_manifest_sha256="b" * 64,
        scenario_id="SYNTHETIC-SCENARIO", risk_policy_id="A23_SYNTHETIC_PORTFOLIO_MARGIN_50_V1",
        margin_cap="0.50", seed="20261026",
    )


def _state(identity: PortfolioRuntimeCheckpointIdentity, next_batch: int) -> dict:
    strategy_ids = {
        "track1_tail_defense", "track2_asymmetric_trap", "Strategy_3_StatArb",
        "track4_gamma_scalping", "track5_gap_divergence", "track6_daily_tail_insurance",
        "track7_volatility_skew_weekly_insurance", "track8_macro_regime_monthly_strangle",
        "track9_event_overnight_insurance",
    }
    return {
        "account_state": {"balances": {"cash": "250000000"}, "positions": {}, "ledger_transactions": [], "fees": []},
        "vssf_state": {"execution_reports": [], "execution_sequence": 0, "order_books": {}, "pending_orders": {}, "market_time": None},
        "bridge_state": {"groups": {}, "group_plans": {}, "position_groups": {}, "position_lots": {}, "fee_ledger": {},
                         "pending_legs": {}, "execution_legs": {}, "provenance": {},
                         "applied_execution_fingerprints": {}, "retry_state": {}},
        "strategy_states": {key: {} for key in strategy_ids},
        "adapter_states": {}, "market_state": {},
        "runtime_context": {"identity": identity.as_dict()},
        "replay_cursor": {"next_batch_index": next_batch, "last_timestamp": "2026-10-26T09:00:00+09:00"},
        "execution_watermarks": {}, "durable_store_manifest": {},
    }


def test_checkpoint_store_round_trips_full_nine_strategy_state_and_chain(tmp_path: Path) -> None:
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "runtime.sqlite3")
    identity = _identity()
    first = store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=_state(identity, 250))
    second = store.save(identity=identity, batch_index=500, timestamp="2026-10-26T11:00:00+09:00", state=_state(identity, 500))

    restored = store.load_latest(identity)

    assert restored == second
    assert restored.previous_checkpoint_id == first.checkpoint_id
    assert restored.previous_sha256 == first.payload_sha256
    assert store.checkpoint_count(identity.run_id) == 2
    assert store.integrity_check() == "ok"


def test_checkpoint_store_rejects_missing_strategy_state(tmp_path: Path) -> None:
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "runtime.sqlite3")
    identity = _identity()
    state = _state(identity, 250)
    state["strategy_states"].pop("track9_event_overnight_insurance")

    with pytest.raises(ValueError, match="NINE_STRATEGY_STATES_REQUIRED"):
        store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=state)


def test_checkpoint_store_rejects_nonadvancing_batch_and_identity_change(tmp_path: Path) -> None:
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(tmp_path / "runtime.sqlite3")
    identity = _identity()
    store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=_state(identity, 250))

    with pytest.raises(ValueError, match="BATCH_NOT_ADVANCING"):
        store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:01:00+09:00", state=_state(identity, 250))
    changed = PortfolioRuntimeCheckpointIdentity(**{**identity.as_dict(), "option_master_sha256": "c" * 64})
    with pytest.raises(ValueError, match="IDENTITY_OR_ENVELOPE_MISMATCH"):
        store.load_latest(changed)


def test_checkpoint_store_detects_payload_tampering(tmp_path: Path) -> None:
    path = tmp_path / "runtime.sqlite3"
    store = SqliteValidationOnlyPortfolioRuntimeCheckpointStore(path)
    identity = _identity()
    store.save(identity=identity, batch_index=250, timestamp="2026-10-26T10:00:00+09:00", state=_state(identity, 250))
    with sqlite3.connect(path) as connection:
        connection.execute("UPDATE portfolio_runtime_checkpoint SET payload_json=REPLACE(payload_json, '250000000', '249000000')")

    with pytest.raises(ValueError, match="INTEGRITY_FAILURE"):
        store.load_latest(identity)
