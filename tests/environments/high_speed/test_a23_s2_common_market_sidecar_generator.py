from __future__ import annotations
import hashlib, json
from pathlib import Path
import pytest
from environments.high_speed.a23_s2_common_market_sidecar_generator import S2CommonMarketSidecarError, _iv_value, _nearest_strike, generate_s2_common_market_sidecar
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter

def _write_base_dataset(root: Path) -> Path:
    root.mkdir(parents=True); days=("20261012","20261013","20261015"); rows=[]; seq=0
    for day,hour,spot in ((days[0],"09:00:00",1000.0),(days[1],"09:01:00",1002.5),(days[1],"15:10:00",1003.0)):
        stamp=f"{day[:4]}-{day[4:6]}-{day[6:]}T{hour}+09:00"
        for kind in ("PUT","CALL"):
            seq+=1; iid=f"SYNTHETIC_CONTRACT:BASE:{day}:{kind}"
            tick={"timestamp":stamp,"underlying_price":spot,"underlying_symbol":"KOSPI200","underlying_observed_hour":stamp[0:13].replace("-","").replace("T",""),
                "underlying_source":"SYNTHETIC:DERIVED_SCENARIO","strike_price":1000.0,"option_type":kind,"contract_multiplier":250000.0,"bid_price":1.0,"ask_price":1.1,
                "last_price":1.05,"volume":10,"bid_quantity":10,"ask_quantity":10,"seq_id":seq,"expiry":"20261015","symbol":iid,"option_observed_hour":hour,
                "option_source":"SYNTHETIC:DERIVED_SCENARIO","instrument_id":iid,"synthetic_contract_id":iid,"source_instrument_code":iid,
                "instrument_identity_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED","contract_class":"monthly","contract_month":"202610","theoretical_mid_price":1.05,
                "intrinsic_value":0.0,"time_value":1.05,"time_to_expiry_seconds":100000,"implied_volatility":0.19,"delta":0.5,"gamma":0.01,
                "validation_only":True,"scenario_id":"BASE_TEST","scenario_group_id":day,"scenario_regime":"NORMAL","dte_trading_days":1}
            rows.append({"schema":"reference-canonical-market-tick-v1","provenance":"DERIVED_SCENARIO","synthetic":True,"dataset":"S2_TEST_BASE","tick":tick,
                "scenario_metadata":{"validation_only":True,"scenario_id":"BASE_TEST","regime":"NORMAL","contract_identity_authority":"SYNTHETIC_ONLY","instrument_family":"STANDARD","product_series":"MONTHLY","dte_trading_days":1}})
    files=[]
    for day,chunk in (("20261012",rows[:2]),("20261013",rows[2:])):
        path=root/f"{day}.jsonl"; path.write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in chunk),encoding="utf-8",newline="\n")
        files.append({"path":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"bytes":path.stat().st_size,"rows":len(chunk)})
    manifest={"schema":"reference-canonical-market-tick-v1","schema_version":"a23-portfolio-common-market-v1","dataset":"S2_TEST_BASE","scenario_id":"BASE_TEST","scenario_ids":["BASE_TEST"],"scenario_count":1,
        "scenario_regimes":{"BASE_TEST":"NORMAL"},"seed":17,"provenance":"DERIVED_SCENARIO","source_type":"DERIVED_SCENARIO","source":"SYNTHETIC:DERIVED_SCENARIO","synthetic":True,"validation_only":True,
        "production_runtime_eligible":False,"identity_source_status":"BLOCKED_IDENTITY_OWNER_UNRESOLVED","validation_identity_namespace":"SYNTHETIC_CONTRACT:",
        "identity_policy":{"mode":"SYNTHETIC_ONLY","synthetic_contract_id_namespace":"SYNTHETIC_CONTRACT:","production_standard_instrument_id_assigned":False,"runtime_use":"SYNTHETIC_VALIDATION_ONLY","source_runtime_use":"PROHIBITED"},
        "source_runtime_use_prohibited":True,"rows":6,"output_files":files,"monthly_expiries":{"202610":"20261013"},
        "trading_calendar":{"source_type":"SYNTHETIC","authoritative":False,"timezone":"Asia/Seoul","trading_days":["2026-10-12","2026-10-13","2026-10-15"]}}
    (root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8"); return root

def test_nearest_strike_uses_lower_strike_on_exact_tie():
    from decimal import Decimal
    assert _nearest_strike(Decimal("1001.25")) == Decimal("1000.0")
    assert _nearest_strike(Decimal("1001.26")) == Decimal("1002.5")

def test_assumed_iv_skew_follows_momentum_without_signal_side_effect():
    call=_iv_value(0.2,0.05,1000.0,1000.0,"CALL"); put=_iv_value(0.2,0.05,1000.0,1000.0,"PUT")
    assert call>put and 0.05<=put<call<=1.25

def test_generator_builds_manifest_bound_quote_and_iv_sidecars(tmp_path: Path):
    base=_write_base_dataset(tmp_path/"base"); output=tmp_path/"s2-sidecar"
    result=generate_s2_common_market_sidecar(base_dataset=base,output_dataset=output,repo_root=tmp_path,anchor_dataset=tmp_path/"missing-anchors")
    manifest=SyntheticReplayAdapter(output).manifest
    assert result.timestamps==3 and result.quote_rows==24 and result.iv_rows==6 and result.contract_identities>10
    assert manifest["base_manifest_sha256"]==hashlib.sha256((base/"manifest.json").read_bytes()).hexdigest()
    assert manifest["execution_enabled"] is False and manifest["order_submission_enabled"] is False
    assert manifest["iv_assumptions"]["future_anchor_observations_allowed"] is False and manifest["quote_rows_per_timestamp"]==8
    for day, expected_rows in (("20261012",8),("20261013",16)):
        records=[json.loads(x) for x in (output/f"{day}.jsonl").read_text(encoding="utf-8").splitlines()]
        assert len(records)==expected_rows and all(x["tick"]["volume"] is None for x in records)
        assert all(x["scenario_metadata"]["quote_only"] is True for x in records)
        assert {x["scenario_metadata"]["structure"] for x in records}=={"WIDE","NARROW"}
        assert set(__import__('collections').Counter(x["tick"]["timestamp"] for x in records).values())=={8}
    assert manifest["terminal_close_policy"] == "SYNTHETIC_VALIDATION_ONLY_EXPIRY_AND_HORIZON_CLOSE_V1"
    assert manifest["terminal_quote_snapshots"][0]["timestamp"] == "2026-10-13T15:10:00+09:00"

def test_generator_refuses_to_overwrite_existing_sidecar(tmp_path: Path):
    base=_write_base_dataset(tmp_path/"base"); output=tmp_path/"already-there"; output.mkdir()
    with pytest.raises(S2CommonMarketSidecarError,match="S2_OUTPUT_MUST_BE_NEW_VERSIONED_DIRECTORY"):
        generate_s2_common_market_sidecar(base_dataset=base,output_dataset=output,repo_root=tmp_path,anchor_dataset=tmp_path/"missing-anchors")

def test_common_market_adapter_registers_contract_grid_and_resolves_iv_pair(tmp_path: Path):
    from types import SimpleNamespace
    from decimal import Decimal
    from environments.high_speed.synthetic_runtime_sources import SyntheticOptionContractMaster
    from environments.high_speed.validation_only_s2_common_market_adapter import Track2CommonMarketValidationAdapter

    base = _write_base_dataset(tmp_path / "base")
    output = tmp_path / "s2-sidecar"
    generate_s2_common_market_sidecar(base_dataset=base, output_dataset=output, repo_root=tmp_path,
        anchor_dataset=tmp_path / "missing-anchors")
    adapter = Track2CommonMarketValidationAdapter(base_dataset=base, sidecar_manifest_path=output / "manifest.json",
        profile_path=Path("config/validation_only/track2/synthetic_scenario_profile.v1.json"))
    master = SyntheticOptionContractMaster(auto_load_kis_source=False)
    registered = adapter.register_quote_scenario_contracts(master)
    assert registered == len(adapter.contract_master_rows)
    selection = adapter.create_option_contract_source(master).select(expiry="20261013", current_price=Decimal("1001.25"))
    assert selection.atm_strike == Decimal("1000.0")

    stamp = "2026-10-12T09:00:00+09:00"
    runtime_sources = SimpleNamespace(_tick=SimpleNamespace(timestamp=stamp))
    iv_source = adapter.create_option_iv_source(runtime_sources)
    call = iv_source.get_observation(expiry="20261015", option_type="CALL", strike=Decimal("1000.0"))
    put = iv_source.get_observation(expiry="20261015", option_type="PUT", strike=Decimal("1000.0"))
    assert call is not None and put is not None
    assert call.source == put.source == "SYNTHETIC:A23_S2_COMMON_MARKET_IV_SURFACE"
    assert call.observed_at == put.observed_at

    tick = SimpleNamespace(timestamp=stamp, symbol="SYNTHETIC_CONTRACT:BASE:20261012:PUT",
        instrument_id="SYNTHETIC_CONTRACT:BASE:20261012:PUT", bid_price=Decimal("1.0"), ask_price=Decimal("1.1"))
    from datetime import datetime
    orderbook_source = adapter.create_option_orderbook_source(SimpleNamespace(_tick=tick))
    assert orderbook_source.manifest["validation_only"] is True
    assert orderbook_source.manifest["freshness_max_age_seconds"] == 5
    book = orderbook_source.get_order_book(tick.symbol)
    assert book is not None and book.is_complete()
    assert book.source == "SYNTHETIC:A23_S2_COMMON_MARKET_ORDERBOOK_SURFACE"
    assert book.observed_at == datetime.fromisoformat(stamp)

    # Track5 can select a different contract from the currently dispatched tick.
    # Resolve its quote/depth at the same replay timestamp instead of requiring
    # the selected contract to be the last tick in the market stream.
    requested_symbol = "SYNTHETIC_CONTRACT:BASE:20261012:PUT"
    current_tick = SimpleNamespace(timestamp=stamp,
        symbol="SYNTHETIC_CONTRACT:BASE:20261012:CALL",
        instrument_id="SYNTHETIC_CONTRACT:BASE:20261012:CALL")
    quote_cache = {requested_symbol: {
        "timestamp": datetime.fromisoformat(stamp), "bid": Decimal("1.0"),
        "ask": Decimal("1.1"), "bid_quantity": 10, "ask_quantity": 12,
        "source": "SYNTHETIC:DERIVED_SCENARIO",
    }}
    runtime_sources = SimpleNamespace(_tick=current_tick, _option_quote_cache=quote_cache)
    selected_book = adapter.create_option_orderbook_source(runtime_sources).get_order_book(requested_symbol)
    assert selected_book is not None and selected_book.is_complete()
    assert selected_book.symbol == requested_symbol
    assert selected_book.observed_at == datetime.fromisoformat(stamp)
    assert selected_book.bid_levels[0].price == Decimal("1.0")
    assert selected_book.ask_levels[0].price == Decimal("1.1")

    batch = adapter.quote_scenario_rows_by_timestamp[stamp]
    wide = {row["leg_role"]: row for row in batch if row["structure"] == "WIDE"}
    candidate = {"observed_at": stamp, "expiry": "20261013", "legs": [
        {"role": role, "option_type": row["option_type"], "strike": row["strike"]}
        for role, row in wide.items()
    ]}
    adapter.validate_candidate_scenario(candidate)
    assert len(adapter._active_candidate_role_by_instrument_id) == 4

    from contracts.types import OptionInstrumentIdentity
    for role, row in wide.items():
        identity = OptionInstrumentIdentity(instrument_id=row["instrument_id"], symbol=row["instrument_id"],
            expiry=row["expiry"], option_type=row["option_type"], strike=Decimal(row["strike"]),
            contract_multiplier=Decimal("250000"), identity_source="SYNTHETIC:DERIVED_SCENARIO")
        master_identity = master.get_contract_identity(row["instrument_id"])
        entry_plan = SimpleNamespace(strategy_id="track2_asymmetric_trap", legs=[SimpleNamespace(
            leg_id=role, option_type=row["option_type"], strike=Decimal(row["strike"]))])
        close_plan = SimpleNamespace(strategy_id="track2_asymmetric_trap", legs=[SimpleNamespace(
            leg_id="close-test", option_type=row["option_type"], strike=Decimal(row["strike"]))])
        assert adapter.validate_execution_identity(entry_plan, identity, master_identity)
        assert adapter.validate_execution_identity(close_plan, identity, master_identity)

    terminal_timestamp = "2026-10-13T15:10:00+09:00"
    terminal_calls = []
    market = SimpleNamespace(register_replay_option_quote=lambda **kwargs: terminal_calls.append(("market", kwargs)))
    runtime_sources = SimpleNamespace(prime_option_quote=lambda tick: terminal_calls.append(("prime", tick.instrument_id)))
    terminal_count = adapter.prime_terminal_quotes(market=market, runtime_sources=runtime_sources,
        timestamp=terminal_timestamp, expiry_scope="20261013")
    assert terminal_count == adapter.terminal_quote_snapshots[terminal_timestamp]["rows"]
    assert len(terminal_calls) == terminal_count * 2
