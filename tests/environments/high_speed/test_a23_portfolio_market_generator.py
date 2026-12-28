from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from environments.high_speed.a23_portfolio_market_generator import (
    black_scholes_greeks,
    derive_p5_portfolio_dataset,
)
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.replay_runner import HighSpeedReplayRunner


def test_black_scholes_greeks_call_put_parity_and_expiry_edges():
    call_delta, call_gamma = black_scholes_greeks(
        spot=100, strike=100, volatility=0.2,
        time_to_expiry_seconds=365 * 24 * 60 * 60, option_type="CALL",
    )
    put_delta, put_gamma = black_scholes_greeks(
        spot=100, strike=100, volatility=0.2,
        time_to_expiry_seconds=365 * 24 * 60 * 60, option_type="PUT",
    )
    assert call_delta == pytest.approx(0.5398278, abs=1e-6)
    assert put_delta == pytest.approx(-0.4601722, abs=1e-6)
    assert call_gamma == pytest.approx(put_gamma, abs=1e-12)
    assert call_gamma > 0
    assert black_scholes_greeks(
        spot=101, strike=100, volatility=0.2,
        time_to_expiry_seconds=0, option_type="CALL",
    ) == (1.0, 0.0)


def _write_source_dataset(root: Path):
    root.mkdir()
    tick = {
        "timestamp": "2026-10-08T09:00:00+09:00",
        "underlying_price": 100.0,
        "underlying_symbol": "KOSPI200",
        "strike_price": 100.0,
        "option_type": "CALL",
        "contract_multiplier": 250000.0,
        "bid_price": 1.0,
        "ask_price": 1.2,
        "last_price": 1.1,
        "volume": 10,
        "seq_id": 1,
        "expiry": "20261008",
        "symbol": "KOSPI200",
        "instrument_id": "",
        "synthetic_contract_id": "SYNTHETIC_CONTRACT:SOURCE-1",
        "source_instrument_code": "B016AA12",
        "instrument_identity_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "contract_class": "monthly",
        "contract_month": "202610",
        "time_to_expiry_seconds": 3600,
        "implied_volatility": 0.2,
    }
    record = {
        "dataset": "source",
        "event_id": "source-event-1",
        "provenance": "DERIVED_SCENARIO",
        "schema": "reference-canonical-market-tick-v1",
        "synthetic": True,
        "tick": tick,
    }
    output = root / "20261008.jsonl"
    output.write_text(json.dumps(record) + "\n", encoding="utf-8")
    raw = output.read_bytes()
    manifest = {
        "schema": "reference-canonical-market-tick-v1",
        "provenance": "DERIVED_SCENARIO",
        "synthetic": True,
        "validation_only": True,
        "production_runtime_eligible": False,
        "identity_source_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        "identity_policy": {"runtime_use": "PROHIBITED"},
        "event_rows": 1,
        "seed": 20261008,
        "pattern": "trend_up",
        "date_start": "20261008",
        "date_end": "20261008",
        "horizon_months": 3,
        "contract_multiplier": 250000.0,
        "days": [{"date": "20261008", "file": "20261008.jsonl", "events": 1}],
        "monthly_expiries": {"202610": "20261008"},
        "weekly_series_expiries": {},
        "pricing_assumptions": {"model": "BLACK_SCHOLES_SCENARIO_APPROXIMATION"},
        "strategy_lifecycle": {},
        "output_files": [{
            "path": "20261008.jsonl", "rows": 1, "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }],
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_derivation_creates_separate_validation_only_dataset_with_lineage(tmp_path):
    source = tmp_path / "source"
    output = tmp_path / "derived"
    _write_source_dataset(source)

    result = derive_p5_portfolio_dataset(
        source_root=source,
        output_root=output,
        repo_root=Path(__file__).resolve().parents[3],
    )

    adapter = SyntheticReplayAdapter(output)
    ticks = tuple(HighSpeedReplayRunner(output, synthetic_adapter=adapter).events())
    manifest = adapter.manifest
    assert result["rows"] == 1
    assert len(ticks) == 1
    assert ticks[0].instrument_id == "SYNTHETIC_CONTRACT:SOURCE-1"
    assert ticks[0].validation_only is True
    assert ticks[0].delta is not None and ticks[0].gamma is not None
    assert manifest["source_runtime_use_prohibited"] is True
    assert manifest["identity_policy"]["runtime_use"] == "SYNTHETIC_VALIDATION_ONLY"
    assert manifest["production_runtime_eligible"] is False


def test_derivation_refuses_to_overwrite_existing_dataset(tmp_path):
    source = tmp_path / "source"
    output = tmp_path / "derived"
    _write_source_dataset(source)
    output.mkdir()

    with pytest.raises(FileExistsError, match="A23_PORTFOLIO_OUTPUT_DATASET_ALREADY_EXISTS"):
        derive_p5_portfolio_dataset(
            source_root=source,
            output_root=output,
            repo_root=Path(__file__).resolve().parents[3],
        )
