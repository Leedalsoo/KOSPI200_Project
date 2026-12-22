from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from contracts.kis_index_option_market_ws_adapter import KISIndexOptionMarketWebSocketAdapter
from contracts.track2_option_iv_source import Track2OptionIVObservation
from application.composition.virtual_runtime_data_provider import VirtualRuntimeDataProvider
from environments.virtual.market.canonical import ReferenceCanonicalMarketTick

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config/synthetic/a23_stage3_iv_om03_scenarios_v1.json"
A14 = ROOT / "reports/synth/A14_S2_U17_PRESERVED_IV_IDENTITY_SYNC_AUDIT_20261207.json"
MANIFEST = ROOT / "config/strategies/strategy-manifest.v1.json"
ASSUMPTIONS = ROOT / "config/validation_only/a13_assumptions_20261206.yaml"
PROFILE = ROOT / "config/validation_only/q25_s3_s4/profile.v1.json"

class _Scenario:
    @staticmethod
    def active_config():
        return {}

class _Master:
    def get_contract_identity(self, symbol):
        return SimpleNamespace(expiry="20261210", option_type="CALL", strike=Decimal("500")) if symbol == "CALL500" else None

    def find_contract_identity(self, expiry, option_type, strike):
        symbol = "CALL500" if option_type == "CALL" else "PUT500"
        return SimpleNamespace(shrn_iscd=symbol, expiry=expiry, option_type=option_type, strike=strike)

class _IVSource:
    def __init__(self, row):
        self.records = {
            "CALL": Track2OptionIVObservation(
                symbol="CALL500", expiry="20261210", option_type="CALL", strike=Decimal("500"),
                implied_volatility=Decimal(row["call_iv"]), observed_at=datetime.fromisoformat(row["call_event_time"]),
                source="KIS:H0IOCNT0",
            ),
            "PUT": Track2OptionIVObservation(
                symbol="PUT500", expiry="20261210", option_type="PUT", strike=Decimal("500"),
                implied_volatility=Decimal(row["put_iv"]), observed_at=datetime.fromisoformat(row["put_event_time"]),
                source="KIS:H0IOCNT0",
            ),
        }

    def get_observation(self, *, expiry, option_type, strike):
        return self.records.get(option_type)

    def get_iv(self, *, expiry, option_type, strike):
        record = self.records.get(option_type)
        return record.implied_volatility if record else None

def _runtime(row):
    as_of = datetime.fromisoformat(row["runtime_as_of"])
    tick = ReferenceCanonicalMarketTick(
        timestamp=as_of.isoformat(), underlying_price=500.0, strike_price=500.0,
        last_price=12.5, seq_id=1, expiry="20261210", symbol="CALL500", instrument_id="CALL500",
    )
    market = SimpleNamespace(recent_ticks=[tick], underlying_history=[], scenario=_Scenario())
    provider = VirtualRuntimeDataProvider(
        market, option_master=_Master(), track2_option_iv_source=_IVSource(row),
        track2_option_iv_max_age_seconds=row["max_age_seconds"],
        track2_option_iv_max_pair_skew_seconds=row["max_pair_skew_seconds"],
    )
    return provider.snapshot(tick)

def test_stage3_synthetic_config_has_row_level_provenance_and_hashes():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    assert doc["provenance"] == "ASSUMED_SYNTHETIC"
    assert doc["runtime_eligible"] is False and doc["orders_allowed"] is False
    assert doc["official_values_available"] is False
    assert doc["seed"] == 20261222
    assert doc["generator_version"] == "A23_SYNTHETIC_GENERATOR_V1"
    for row in doc["rows"]:
        assert row["provenance"] == "ASSUMED_SYNTHETIC"
        assert row["seed"] == doc["seed"]
        assert row["generator_version"] == doc["generator_version"]
        supplied = row["sha256"]
        unhashed = {key: value for key, value in row.items() if key != "sha256"}
        canonical = json.dumps(unhashed, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        import hashlib
        assert supplied == hashlib.sha256(canonical).hexdigest()

def test_h0iocnt0_adapter_keeps_hts_iv_field_33_separate_from_average_field_52():
    values = ["0"] * 58
    values[0], values[1], values[2], values[10] = "CALL500", "090000", "12.5", "10"
    values[33], values[41], values[42], values[52] = "34.0221", "12.6", "12.4", "99.1234"
    frame = "0|H0IOCNT0|1|" + "^".join(values)
    adapted = KISIndexOptionMarketWebSocketAdapter().adapt(frame)
    assert adapted.implied_volatility == Decimal("34.0221")
    assert adapted.observed_hour == "090000"
    assert adapted.implied_volatility != Decimal(values[52])

def test_same_tick_call_put_pair_passes_without_iv_numeric_conversion():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    row = next(x for x in doc["rows"] if x["scenario_name"] == "same_tick_call_put_pair")
    runtime = _runtime(row)
    assert runtime.option_iv == Decimal("34.0221")
    assert runtime.put_iv == Decimal("31.8457")
    assert runtime.option_iv != Decimal("0.340221")

def test_pair_skew_at_explicit_synthetic_limit_is_accepted():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    row = next(x for x in doc["rows"] if x["scenario_name"] == "pair_skew_at_limit")
    runtime = _runtime(row)
    assert runtime.option_iv == Decimal("34.0221")
    assert runtime.put_iv == Decimal("31.8457")

def test_pair_skew_above_limit_is_fail_closed():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    row = next(x for x in doc["rows"] if x["scenario_name"] == "pair_skew_over_limit")
    runtime = _runtime(row)
    assert runtime.option_iv is None and runtime.put_iv is None
    assert runtime.status["iv_greeks"].reason == row["expected_reason"]

def test_future_and_prior_session_iv_events_are_rejected():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    for name in ("future_event_rejected", "prior_session_rejected"):
        row = next(x for x in doc["rows"] if x["scenario_name"] == name)
        runtime = _runtime(row)
        assert runtime.option_iv is None and runtime.put_iv is None
        assert runtime.status["iv_greeks"].reason == row["expected_reason"]

def test_preserved_h04_audit_remains_real_preserved_and_unresolved():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    ref = doc["preserved_evidence"]
    raw = (ROOT / ref["path"]).read_bytes()
    import hashlib
    assert hashlib.sha256(raw).hexdigest() == ref["sha256"]
    audit = json.loads(A14.read_text(encoding="utf-8-sig"))
    assert audit["data_provenance"] == "REAL_PRESERVED"
    assert audit["master"]["same_day_master_for_20261013_session"] is False
    day = next(x for x in audit["days"] if x["day"] == "20261013")
    assert day["rest_target_contracts"] == 26
    assert day["ws_unique_symbols"] == 53
    assert day["ws_target_symbol_overlap"] == 0
    assert day["ws_same_month_strike_side_overlap"] == 0
    assert day["same_hhmmss_pairs"] == 3

def test_om03_keeps_runtime_and_validation_model_values_separate():
    doc = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    row = next(x for x in doc["rows"] if x["scenario_name"] == "om03_scope_comparison")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    s3 = next(x for x in manifest["strategies"] if x["strategy_id"] == "Strategy_3_StatArb")
    import yaml
    assumptions = yaml.safe_load(ASSUMPTIONS.read_text(encoding="utf-8-sig"))
    assert s3["parameters"]["z_exit_threshold"] == row["runtime_z_exit_threshold"] == 0.2
    assert s3["parameters"]["max_holding_ticks"] == row["runtime_max_holding_ticks"] == 300
    assert assumptions["strategy_specific"]["S3"]["convergence_exit_abs_z"] == row["validation_model_convergence_exit_abs_z"] == 0.5
    assert assumptions["strategy_specific"]["S3"]["max_hold_minutes"] == row["validation_model_max_hold_minutes"] == 60
    assert row["classification"] == "SCOPE_DIFFERENT" and row["merge_permitted"] is False
    profile = json.loads(PROFILE.read_text(encoding="utf-8-sig"))
    assert profile["s3"]["z_score"] == 2.5
    assert abs(profile["s3"]["z_score"]) > 0.5
    assert row["signal_difference_band"] == "0.2 < abs(z_score) <= 0.5"

def test_track2_kis_event_time_is_explicitly_kst_aware():
    from datetime import date
    from contracts.kis_index_option_market_ws_adapter import KisIndexOptionMarketObservation
    from infrastructure.kis.track2_option_iv_source import KISTrack2OptionIVSource

    source = KISTrack2OptionIVSource(_Master())
    record = source.update_observation(
        KisIndexOptionMarketObservation(
            shrn_iscd="CALL500", observed_hour="090000", last_price=Decimal("12.5"),
            ask_price=Decimal("12.6"), bid_price=Decimal("12.4"), volume=Decimal("10"),
            source="KIS:H0IOCNT0", implied_volatility=Decimal("34.0221"),
        ),
        session_date=date(2026, 12, 22),
    )
    assert record.observed_at.tzinfo is not None
    assert record.observed_at.isoformat() == "2026-12-22T09:00:00+09:00"
