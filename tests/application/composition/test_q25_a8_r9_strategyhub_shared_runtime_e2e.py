from __future__ import annotations

import json
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import islice
from pathlib import Path
from types import SimpleNamespace

import pytest

from application.bootstrap import create_virtual_runtime_bootstrap
from application.composition.automated_virtual_runtime_factory import (
    attach_a11_s6_fail_closed_validation_runtime,
    attach_a11_s6_s9_sequential_validation_runtime,
    attach_standard_automated_loop,
)
from application.strategy_hub.hub import StrategyHub
from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
from contracts.risk_guard import RiskGuardStatusSnapshot
from contracts.trading_state import SensorLevel
from contracts.types import (
    ExecutionLeg,
    MultiLegExecutionPlan,
    OptionInstrumentIdentity,
)
from core.risk.validation_only_portfolio_risk_engine import ValidationOnlyPortfolioRiskEngine
from core.oms.multi_leg_plan import build_trap_plan
from core.strategy.contracts import Signal, SignalKind
from core.strategy.registry import StrategyRegistry
from core.strategy.standard_registry import STANDARD_STRATEGY_KEYS
from core.strategy.strategy_execution_proposal import StrategyExecutionProposal
from environments.high_speed.replay_runner import HighSpeedReplayRunner
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.synthetic_runtime_sources import (
    SyntheticRuntimeSources,
    build_synthetic_option_master,
)
from environments.high_speed.virtual_runtime_replay import (
    _publish_contract_scoped_replay_quote,
)

DATASET = "data/derived_scenario/p5_run_20261026_trend_up_seed20261026"
S2_ID = "track2_asymmetric_trap"
S5_ID = "track5_gap_divergence"
S6_ID = "track6_daily_tail_insurance"


@pytest.fixture(scope="module")
def _synthetic_scenario():
    manifest_path = Path(DATASET) / "manifest.json"
    if not manifest_path.is_file():
        pytest.skip("No.1534: existing validation dataset is unavailable in this checkout; compare original source before classifying the gap")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("provenance") == "DERIVED_SCENARIO"
    assert manifest.get("dataset") == Path(DATASET).name
    anchor_relative_path = manifest.get("option_master_path")
    anchor_expected_sha256 = manifest.get("option_master_sha256")
    if not anchor_relative_path or not anchor_expected_sha256:
        pytest.skip("Validation dataset has no declared source anchor; provenance cannot be verified")
    anchor_path = Path(anchor_relative_path)
    if not anchor_path.is_file():
        pytest.skip("No.1534: source anchor is not materialized in this checkout; compare the original workspace first")
    assert sha256(anchor_path.read_bytes()).hexdigest() == str(anchor_expected_sha256).lower()

    adapter = SyntheticReplayAdapter(DATASET)
    option_master = build_synthetic_option_master(DATASET, validation_only_adapter=adapter)
    ticks = tuple(islice(HighSpeedReplayRunner(DATASET, synthetic_adapter=adapter).events(), 60))
    expiry = "20261008"
    timestamps = sorted({tick.timestamp for tick in ticks if str(tick.expiry) == expiry})
    assert len(timestamps) >= 5

    def at(timestamp: str, option_type: str, strike: str):
        target = Decimal(strike)
        return next(
            tick for tick in ticks
            if tick.timestamp == timestamp
            and str(tick.expiry) == expiry
            and str(tick.option_type).upper() == option_type
            and Decimal(str(tick.strike_price)) == target
        )

    quote_sets = {
        timestamp: tuple(
            tick for tick in ticks
            if tick.timestamp == timestamp and str(tick.expiry) == expiry
        )
        for timestamp in timestamps[:5]
    }
    return {
        "adapter": adapter,
        "option_master": option_master,
        "entry_tick": at(timestamps[0], "CALL", "1030.0"),
        "hedge_tick": at(timestamps[0], "PUT", "1030.0"),
        "exit_tick": at(timestamps[1], "CALL", "1030.0"),
        "s2_progress_tick": at(timestamps[1], "CALL", "1030.0"),
        "s2_progress_tick_2": at(timestamps[2], "CALL", "1030.0"),
        "s2_progress_tick_3": at(timestamps[3], "CALL", "1030.0"),
        "s2_exit_tick": at(timestamps[4], "CALL", "1030.0"),
        "s2_legs": {
            "inner_put": at(timestamps[0], "PUT", "1032.5"),
            "inner_call": at(timestamps[0], "CALL", "1057.5"),
            "outer_put": at(timestamps[0], "PUT", "1030.0"),
            "outer_call": at(timestamps[0], "CALL", "1060.0"),
        },
        "quote_sets": quote_sets,
    }


class _ScenarioLifecycleStrategy:
    """Test-only signal driver; strategy logic is covered by separate strategy tests."""

    def __init__(self, strategy_id: str, version: str, phases) -> None:
        self.strategy_id = strategy_id
        self.version = version
        self._phases = tuple(phases)
        self._phase = 0

    def feature_requirements(self):
        return ()

    def initialize(self, context) -> None:
        self._phase = 0

    def on_market_state(self, context) -> None:
        return None

    def reset(self) -> None:
        self._phase = 0

    def evaluate(self, context):
        if context.strategy_id != self.strategy_id or self._phase >= len(self._phases):
            return ()
        phase = self._phases[self._phase]
        self._phase += 1
        tick, side, tag = phase
        if side is None:
            return ()
        price = Decimal(str(tick.ask_price if side == "BUY" else tick.bid_price))
        proposal = StrategyExecutionProposal(
            proposed_quantity=1,
            asset_type="OPTION",
            requested_price=price,
            side=side,
            track_id=self.strategy_id,
            tag_id=tag,
            option_type=str(tick.option_type).upper(),
            strike=Decimal(str(tick.strike_price)),
        )
        return (
            Signal(
                strategy_id=self.strategy_id,
                direction=side,
                confidence=1.0,
                reason=f"R9_VALIDATION_ONLY_SHARED_RUNTIME_{tag}",
                kind=SignalKind.EXECUTION,
                execution_proposal=proposal,
            ),
        )


@pytest.mark.parametrize("strategy_key", STANDARD_STRATEGY_KEYS)
def test_each_standard_strategy_routes_validation_scenario_through_shared_runtime(strategy_key, _synthetic_scenario):
    strategy_id, version = strategy_key
    scenario = _synthetic_scenario
    option_master = scenario["option_master"]
    entry_tick = scenario["entry_tick"]
    if strategy_id == S5_ID:
        phases = (
            (entry_tick, "BUY", "R9_E2E_ENTRY"),
            (scenario["hedge_tick"], "BUY", "R9_E2E_HEDGE"),
            (scenario["exit_tick"], "SELL", "R9_E2E_EXIT"),
        )
    elif strategy_id == S2_ID:
        phases = (
            (entry_tick, "BUY", "R9_E2E_ENTRY"),
            (scenario["s2_progress_tick"], None, None),
            (scenario["s2_progress_tick_2"], None, None),
            (scenario["s2_progress_tick_3"], None, None),
            (scenario["s2_exit_tick"], "SELL", "R9_E2E_EXIT"),
        )
    else:
        phases = (
            (entry_tick, "BUY", "R9_E2E_ENTRY"),
            (scenario["exit_tick"], "SELL", "R9_E2E_EXIT"),
        )

    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=250_000_000.0,
        risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)

    run_id = f"R9-SHARED-E2E-{strategy_id}"
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=(strategy_key,),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    registry = StrategyRegistry()
    registry.register(_ScenarioLifecycleStrategy(strategy_id, version, phases))
    loop.strategy_hub = StrategyHub(registry, (strategy_key,))

    def plan_resolver(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            raise AssertionError("R9_E2E_EXECUTION_PROPOSAL_REQUIRED")
        side = str(proposal.side).upper()
        if side == "BUY" and strategy_id == S2_ID:
            legs = scenario["s2_legs"]
            plan = build_trap_plan(
                group_id=f"{run_id}-ENTRY",
                strategy_id=strategy_id,
                purpose="ASYMMETRIC_TRAP_WIDE",
                short_put=Decimal(str(legs["outer_put"].strike_price)),
                short_call=Decimal(str(legs["outer_call"].strike_price)),
                long_put=Decimal(str(legs["inner_put"].strike_price)),
                long_call=Decimal(str(legs["inner_call"].strike_price)),
                quantity=1,
            )
            bound_legs = []
            for leg in plan.legs:
                master_identity = option_master.find_contract_identity(
                    str(entry_tick.expiry), str(leg.option_type), Decimal(str(leg.strike))
                )
                assert master_identity is not None
                bound_legs.append(replace(
                    leg,
                    instrument_identity=OptionInstrumentIdentity(
                        instrument_id=master_identity.shrn_iscd,
                        symbol=master_identity.shrn_iscd,
                        expiry=str(master_identity.expiry).replace("-", "")[:8],
                        option_type=str(master_identity.option_type).upper(),
                        strike=Decimal(str(master_identity.strike)),
                        contract_multiplier=Decimal(str(master_identity.contract_multiplier)),
                        identity_source="OPTION_MASTER",
                    ),
                ))
            return replace(plan, legs=tuple(bound_legs))
        if side == "BUY":
            hedge = strategy_id == S5_ID and proposal.tag_id == "R9_E2E_HEDGE"
            leg_id = "R9_E2E_HEDGE" if hedge else "R9_E2E_ENTRY"
            suffix = "HEDGE" if hedge else "ENTRY"
            return MultiLegExecutionPlan(
                group_id=f"{run_id}-GAP-HEDGE" if strategy_id == S5_ID else f"{run_id}-{suffix}",
                strategy_id=strategy_id,
                purpose=f"R9_SHARED_RUNTIME_{suffix}",
                legs=(
                    ExecutionLeg(
                        leg_id,
                        "BUY",
                        1,
                        str(proposal.option_type).upper(),
                        Decimal(str(proposal.strike)),
                        requested_price=Decimal(str(proposal.requested_price)),
                    ),
                ),
            )
        if strategy_id == S2_ID:
            purpose = "TRAP_CLOSE"
            return loop.multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id=strategy_id, purpose=purpose, asset_type="OPTION"
            )
        if strategy_id == S5_ID:
            return loop.multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id=strategy_id,
                purpose="TRACK5_GAP_HEDGE_TERMINAL_EXIT",
                asset_type="OPTION",
            )
        return loop.multi_leg_bridge.build_close_plan_from_open_lots(
            strategy_id=strategy_id,
            purpose="R9_SHARED_RUNTIME_TERMINAL_CLOSE",
            asset_type="OPTION",
            leg_id_prefix="R9_E2E_ENTRY",
        )

    loop.multi_leg_plan_resolver = plan_resolver
    current_tick = {"value": entry_tick}
    original_context_builder = loop.context_builder

    def fixture_context_builder(tick, state):
        contexts = original_context_builder(tick, state)
        identity = option_master.get_contract_identity(tick.instrument_id)
        assert identity is not None
        observed_at = datetime.fromisoformat(tick.timestamp)
        verdict = FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="R9_SYNTHETIC_FIXTURE_ONLY",
            policy_version="R9-TEST-FIXTURE-v1",
            source="DERIVED_SCENARIO_TEST_FIXTURE",
            tr_id="SYNTHETIC-REPLAY-TEST",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=identity.shrn_iscd,
            symbol=identity.shrn_iscd,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{tick.timestamp}|{identity.shrn_iscd}|{strategy_id}|R9-TEST".encode()
            ).hexdigest(),
        )
        contexts[strategy_id] = replace(
            contexts[strategy_id], input=None, freshness_verdict=verdict
        )
        return contexts

    loop.context_builder = fixture_context_builder

    def freshness(plan, leg, leg_identity, command):
        observed_at = datetime.fromisoformat(current_tick["value"].timestamp)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="R9_SYNTHETIC_FIXTURE_ONLY",
            policy_version="R9-TEST-FIXTURE-v1",
            source="DERIVED_SCENARIO_TEST_FIXTURE",
            tr_id="SYNTHETIC-REPLAY-TEST",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{command.instrument_id}|{strategy_id}|R9-TEST".encode()
            ).hexdigest(),
        )

    loop.multi_leg_bridge.freshness_verdict_provider = freshness
    if strategy_id == S2_ID:
        source_manifest = Path(DATASET) / "manifest.json"
        source_manifest_sha256 = sha256(source_manifest.read_bytes()).hexdigest()
        allowed_synthetic_ids = {
            item.shrn_iscd for item in option_master.list_contract_identities()
            if str(getattr(item, "shrn_iscd", "")).startswith("SYNTHETIC_CONTRACT:")
            and getattr(item, "stnd_iscd", None) is None
        }

        def validation_only_track2_identity_validator(plan, stored_identity, master_identity):
            return bool(
                len(source_manifest_sha256) == 64
                and master_identity is not None
                and stored_identity.instrument_id in allowed_synthetic_ids
                and stored_identity.instrument_id == master_identity.shrn_iscd
                and master_identity.stnd_iscd is None
                and str(master_identity.shrn_iscd).startswith("SYNTHETIC_CONTRACT:")
                and str(master_identity.expiry).replace("-", "")[:8] == stored_identity.expiry
                and str(master_identity.option_type).upper() == stored_identity.option_type
                and Decimal(str(master_identity.strike)) == Decimal(str(stored_identity.strike))
                and Decimal(str(master_identity.contract_multiplier)) == Decimal(str(stored_identity.contract_multiplier))
            )

        loop.multi_leg_bridge.validation_only_track2_identity_validator = validation_only_track2_identity_validator
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime

    for phase_index, (tick, _side, _tag) in enumerate(phases):
        current_tick["value"] = tick
        sources.set_tick(tick)
        quote_set = scenario["quote_sets"][tick.timestamp]
        for quote_tick in quote_set:
            _publish_contract_scoped_replay_quote(
                quote_tick,
                option_master=bootstrap.bundle.option_master,
                market=bootstrap.bundle.market,
                order_book=vssf_runtime.order_book,
            )
        bootstrap.bundle.market.publish_replay_tick(tick)
        result = loop.last_result
        assert result is not None
        if strategy_id == S2_ID and phase_index in {1, 2, 3}:
            assert result.signals == 0
            open_lots = tuple(
                lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id and lot.strategy_id == strategy_id and lot.remaining_quantity > 0
            )
            if phase_index == 3:
                assert len(open_lots) == 4
            else:
                assert len(open_lots) >= 2
        else:
            assert result.signals == 1
            assert result.approved == 1
            assert result.routed >= 1
            assert result.filled >= 1
            assert result.execution_ids
        if strategy_id == S5_ID and phase_index == 1:
            open_lots = tuple(
                lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id and lot.strategy_id == strategy_id and lot.remaining_quantity > 0
            )
            assert len(open_lots) == 2
            option_types = {str(lot.instrument_identity.option_type).upper() for lot in open_lots}
            assert option_types == {"CALL", "PUT"}

    open_lots = tuple(
        lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
        if lot.run_id == run_id and lot.strategy_id == strategy_id and lot.remaining_quantity > 0
    )
    assert open_lots == ()
    assert loop.fee_ledger is not None
    assert loop.fee_ledger.total(run_id=run_id) >= Decimal(0)
    assert bootstrap.bundle.account.snapshot() is not None











@pytest.mark.parametrize(
    "capital_mode",
    ("standard", "s1_first_limited", "s8_first_limited"),
    ids=("standard-capital", "shared-capital-s1-first", "shared-capital-s8-first"),
)
def test_two_strategies_share_one_account_without_cross_strategy_position_close(
    _synthetic_scenario, capital_mode,
):
    scenario = _synthetic_scenario
    option_master = scenario["option_master"]
    s1_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "TRACK1_TAIL_DEFENSE")
    s8_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "track8_macro_regime_monthly_strangle")
    s1_id, s1_version = s1_key
    s8_id, s8_version = s8_key
    s1_entry = scenario["entry_tick"]
    s8_entry = scenario["hedge_tick"]
    s1_exit = scenario["exit_tick"]
    s8_exit = scenario["s2_progress_tick_2"]

    sources = SyntheticRuntimeSources()
    initial_capital = 250_000_000.0 if capital_mode == "standard" else 4_340_000.0 * 0.85 / 0.50
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=initial_capital,
        risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)

    run_id = "R9-SHARED-E2E-CONCURRENT-S1-S8"
    strategy_keys = (s8_key, s1_key) if capital_mode == "s8_first_limited" else (s1_key, s8_key)
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=strategy_keys,
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    registry = StrategyRegistry()
    registry.register(_ScenarioLifecycleStrategy(
        s1_id, s1_version,
        ((s1_entry, "BUY", "R9_E2E_ENTRY"), (s1_exit, "SELL", "R9_E2E_EXIT")),
    ))
    registry.register(_ScenarioLifecycleStrategy(
        s8_id, s8_version,
        ((s8_entry, "BUY", "R9_E2E_ENTRY"), (s1_exit, None, None), (s8_exit, "SELL", "R9_E2E_EXIT")),
    ))
    loop.strategy_hub = StrategyHub(registry, strategy_keys)

    def plan_resolver(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            raise AssertionError("R9_CONCURRENT_E2E_EXECUTION_PROPOSAL_REQUIRED")
        strategy_id = str(evaluation.context.strategy_id)
        if str(proposal.side).upper() == "BUY":
            return MultiLegExecutionPlan(
                group_id=f"{run_id}-{strategy_id}-ENTRY",
                strategy_id=strategy_id,
                purpose="R9_CONCURRENT_SHARED_RUNTIME_ENTRY",
                legs=(ExecutionLeg(
                    "R9_E2E_ENTRY",
                    "BUY",
                    1,
                    str(proposal.option_type).upper(),
                    Decimal(str(proposal.strike)),
                    requested_price=Decimal(str(proposal.requested_price)),
                ),),
            )
        return loop.multi_leg_bridge.build_close_plan_from_open_lots(
            strategy_id=strategy_id,
            purpose="R9_CONCURRENT_SHARED_RUNTIME_EXIT",
            asset_type="OPTION",
            leg_id_prefix="R9_E2E_ENTRY",
        )

    loop.multi_leg_plan_resolver = plan_resolver
    target_identities = {
        s1_id: option_master.get_contract_identity(s1_entry.instrument_id),
        s8_id: option_master.get_contract_identity(s8_entry.instrument_id),
    }
    assert all(target_identities.values())
    current_tick = {"value": s1_entry}
    original_context_builder = loop.context_builder

    def fixture_context_builder(tick, state):
        contexts = original_context_builder(tick, state)
        observed_at = datetime.fromisoformat(tick.timestamp)
        for strategy_id, identity in target_identities.items():
            verdict = FreshnessVerdict(
                status=FreshnessStatus.FRESH,
                reason="R9_SYNTHETIC_FIXTURE_ONLY",
                policy_version="R9-TEST-FIXTURE-v1",
                source="DERIVED_SCENARIO_TEST_FIXTURE",
                tr_id="SYNTHETIC-REPLAY-TEST",
                environment="VIRTUAL_VALIDATION_ONLY",
                instrument_id=identity.shrn_iscd,
                symbol=identity.shrn_iscd,
                source_instant=observed_at,
                received_at=observed_at,
                evidence_sha256=sha256(
                    f"{tick.timestamp}|{identity.shrn_iscd}|{strategy_id}|R9-CONCURRENT".encode()
                ).hexdigest(),
            )
            contexts[strategy_id] = replace(
                contexts[strategy_id], input=None, freshness_verdict=verdict
            )
        return contexts

    loop.context_builder = fixture_context_builder

    def freshness(plan, leg, leg_identity, command):
        observed_at = datetime.fromisoformat(current_tick["value"].timestamp)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="R9_SYNTHETIC_FIXTURE_ONLY",
            policy_version="R9-TEST-FIXTURE-v1",
            source="DERIVED_SCENARIO_TEST_FIXTURE",
            tr_id="SYNTHETIC-REPLAY-TEST",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=command.broker_symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{command.instrument_id}|{command.strategy_id}|R9-CONCURRENT".encode()
            ).hexdigest(),
        )

    loop.multi_leg_bridge.freshness_verdict_provider = freshness
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime

    phases = (s1_entry, s1_exit, s8_exit)
    for phase_index, tick in enumerate(phases):
        current_tick["value"] = tick
        sources.set_tick(tick)
        for quote_tick in scenario["quote_sets"][tick.timestamp]:
            _publish_contract_scoped_replay_quote(
                quote_tick,
                option_master=bootstrap.bundle.option_master,
                market=bootstrap.bundle.market,
                order_book=vssf_runtime.order_book,
            )
        bootstrap.bundle.market.publish_replay_tick(tick)
        result = loop.last_result
        assert result is not None
        if phase_index == 0:
            assert result.signals == 2
            assert result.approved == 2
            if capital_mode != "standard":
                assert result.routed == 1
                assert result.filled == 1
                assert result.rejected == 1
                limited_open_lots = tuple(
                    lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
                    if lot.run_id == run_id and lot.remaining_quantity > 0
                )
                assert len(limited_open_lots) == 1
                assert limited_open_lots[0].strategy_id == strategy_keys[0][0]
                account_snapshot = bootstrap.bundle.account.snapshot()
                used_margin = Decimal(str(account_snapshot.balances["margin_used"]))
                total_balance = Decimal(str(account_snapshot.balances["cash"]))
                assert used_margin / total_balance <= Decimal("0.50")
                return
            assert result.routed == 2
            assert result.filled == 2
            open_lots = tuple(
                lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id and lot.remaining_quantity > 0
            )
            assert {lot.strategy_id for lot in open_lots} == {s1_id, s8_id}
        elif phase_index == 1:
            assert result.signals == 1
            assert result.approved == 1
            open_lots = tuple(
                lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id and lot.remaining_quantity > 0
            )
            assert {lot.strategy_id for lot in open_lots} == {s8_id}
        else:
            assert result.signals == 1
            assert result.approved == 1
            open_lots = tuple(
                lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
                if lot.run_id == run_id and lot.remaining_quantity > 0
            )
            assert open_lots == ()

    assert loop.fee_ledger is not None
    assert loop.fee_ledger.total(run_id=run_id) >= Decimal(0)


class _StaticRiskGuardSource:
    def __init__(self, *, allowed: bool, observed_at: datetime) -> None:
        self.allowed = allowed
        self.observed_at = observed_at

    def snapshot(self):
        return RiskGuardStatusSnapshot(
            observed_at=self.observed_at,
            admission_allowed=self.allowed,
            kill_switch_engaged=not self.allowed,
            health_level=SensorLevel.GREEN if self.allowed else SensorLevel.BLOCKED,
            reason="R9_TEST_ALLOWED" if self.allowed else "R9_TEST_RISK_DENIED",
            decision_version="R9-FAULT-INJECTION-v1",
        )


@pytest.mark.parametrize("fault", ("risk_guard_denied", "stale_quote", "identity_mismatch"))
def test_shared_runtime_fault_injection_never_routes_unapproved_risk(fault, _synthetic_scenario):
    scenario = _synthetic_scenario
    tick = scenario["entry_tick"]
    option_master = scenario["option_master"]
    identity = option_master.get_contract_identity(tick.instrument_id)
    assert identity is not None

    sources = SyntheticRuntimeSources()
    observed_at = datetime.fromisoformat(tick.timestamp)
    risk_guard = _StaticRiskGuardSource(
        allowed=fault != "risk_guard_denied", observed_at=observed_at
    )
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=250_000_000.0,
        risk_guard_status_source=risk_guard,
    )
    if bootstrap.automated_loop is not None:
        bootstrap.bundle.market.unsubscribe(bootstrap.automated_loop.on_tick)

    strategy_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "TRACK1_TAIL_DEFENSE")
    strategy_id, version = strategy_key
    run_id = f"R9-FAULT-INJECTION-{fault}"
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=(strategy_key,),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=risk_guard,
    )
    registry = StrategyRegistry()
    registry.register(_ScenarioLifecycleStrategy(
        strategy_id, version, ((tick, "BUY", "R9_FAULT_ENTRY"),)
    ))
    loop.strategy_hub = StrategyHub(registry, (strategy_key,))

    def plan_resolver(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        assert proposal is not None
        return MultiLegExecutionPlan(
            group_id=f"{run_id}-ENTRY",
            strategy_id=strategy_id,
            purpose="R9_VALIDATION_ONLY_FAULT_INJECTION",
            legs=(ExecutionLeg(
                "R9_FAULT_ENTRY", "BUY", 1,
                str(proposal.option_type).upper(), Decimal(str(proposal.strike)),
                requested_price=Decimal(str(proposal.requested_price)),
            ),),
        )

    loop.multi_leg_plan_resolver = plan_resolver
    original_context_builder = loop.context_builder

    def fixture_context_builder(current_tick, state):
        contexts = original_context_builder(current_tick, state)
        current_identity = option_master.get_contract_identity(current_tick.instrument_id)
        assert current_identity is not None
        current_observed = datetime.fromisoformat(current_tick.timestamp)
        verdict = FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="R9_SYNTHETIC_FIXTURE_ONLY",
            policy_version="R9-TEST-FIXTURE-v1",
            source="DERIVED_SCENARIO_TEST_FIXTURE",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=current_identity.shrn_iscd,
            symbol=current_identity.shrn_iscd,
            source_instant=current_observed,
            received_at=current_observed,
            evidence_sha256=sha256(
                f"{current_tick.timestamp}|{current_identity.shrn_iscd}|R9-FAULT".encode()
            ).hexdigest(),
        )
        contexts[strategy_id] = replace(contexts[strategy_id], input=None, freshness_verdict=verdict)
        return contexts

    loop.context_builder = fixture_context_builder

    def fault_freshness(plan, leg, leg_identity, command):
        status = FreshnessStatus.STALE if fault == "stale_quote" else FreshnessStatus.FRESH
        symbol = "SYNTHETIC_CONTRACT:INTENTIONALLY_MISMATCHED" if fault == "identity_mismatch" else command.broker_symbol
        return FreshnessVerdict(
            status=status,
            reason=f"R9_FAULT_{fault.upper()}",
            policy_version="R9-FAULT-INJECTION-v1",
            source="DERIVED_SCENARIO_TEST_FIXTURE",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=command.instrument_id,
            symbol=symbol,
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{fault}|{command.instrument_id}|{symbol}".encode()
            ).hexdigest(),
        )

    loop.multi_leg_bridge.freshness_verdict_provider = fault_freshness
    sources.set_tick(tick)
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime
    for quote_tick in scenario["quote_sets"][tick.timestamp]:
        _publish_contract_scoped_replay_quote(
            quote_tick,
            option_master=bootstrap.bundle.option_master,
            market=bootstrap.bundle.market,
            order_book=vssf_runtime.order_book,
        )
    bootstrap.bundle.market.publish_replay_tick(tick)

    result = loop.last_result
    assert result is not None
    assert result.signals == 1
    assert result.approved == 1  # strategy-level approval; risk/router admission is separately denied
    assert result.routed == 0
    assert result.filled == 0
    assert result.rejected == 1
    assert result.execution_ids == ()
    open_lots = tuple(
        lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots()
        if lot.run_id == run_id and lot.remaining_quantity > 0
    )
    assert open_lots == ()

def _build_s6_s9_shared_runtime(scenario, *, capital_mode="standard", order="s6_first", close_order=None):
    """Validation-only shared-account orchestration; strategy signals are deterministic test drivers."""
    from hashlib import sha256

    option_master = scenario["option_master"]
    s6_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "track6_daily_tail_insurance")
    s9_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "track9_event_overnight_insurance")
    s6_id, s6_version = s6_key
    s9_id, s9_version = s9_key
    s6_entry = scenario["entry_tick"]
    s9_call = scenario["entry_tick"]
    s9_put = scenario["hedge_tick"]
    s6_exit = scenario["exit_tick"]
    s9_exit = scenario["s2_progress_tick_2"]
    s6_master_identity = option_master.get_contract_identity(s6_entry.instrument_id)
    s9_call_master_identity = option_master.get_contract_identity(s9_call.instrument_id)
    s9_put_master_identity = option_master.get_contract_identity(s9_put.instrument_id)
    assert s6_master_identity and s9_call_master_identity and s9_put_master_identity

    def bind_identity(master_identity):
        return OptionInstrumentIdentity(
            instrument_id=master_identity.shrn_iscd,
            symbol=master_identity.shrn_iscd,
            expiry=str(master_identity.expiry).replace("-", "")[:8],
            option_type=str(master_identity.option_type).upper(),
            strike=Decimal(str(master_identity.strike)),
            contract_multiplier=Decimal(str(master_identity.contract_multiplier)),
            identity_source="OPTION_MASTER",
        )

    s6_identity = bind_identity(s6_master_identity)
    s9_call_identity = bind_identity(s9_call_master_identity)
    s9_put_identity = bind_identity(s9_put_master_identity)
    s6_cost = Decimal(str(s6_entry.ask_price)) * Decimal(str(s6_identity.contract_multiplier))
    s9_cost = (
        Decimal(str(s9_call.ask_price)) * Decimal(str(s9_call_identity.contract_multiplier))
        + Decimal(str(s9_put.ask_price)) * Decimal(str(s9_put_identity.contract_multiplier))
    )
    if capital_mode == "limited":
        initial_capital = float(max(s6_cost, s9_cost) / Decimal("0.50") + Decimal(1000))
    else:
        initial_capital = 250_000_000.0

    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=initial_capital,
        risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)

    run_id = f"A10-S25-S6-S9-{capital_mode}-{order}-{close_order or 'entry-only'}"
    strategy_keys = (s6_key, s9_key) if order == "s6_first" else (s9_key, s6_key)
    loop = attach_standard_automated_loop(
        bootstrap,
        strategy_keys=strategy_keys,
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )

    s6_phases = [(s6_entry, "BUY", "S25_S6_ENTRY")]
    s9_phases = [(s9_call, "BUY", "S25_S9_ENTRY")]
    if close_order == "s6_first":
        s6_phases.extend(((s6_exit, "SELL", "S25_S6_EXIT"), (s9_exit, None, None)))
        s9_phases.extend(((s6_exit, None, None), (s9_exit, "SELL", "S25_S9_EXIT")))
    elif close_order == "s9_first":
        s6_phases.extend(((s9_exit, None, None), (s6_exit, "SELL", "S25_S6_EXIT")))
        s9_phases.extend(((s9_exit, "SELL", "S25_S9_EXIT"), (s6_exit, None, None)))
    elif close_order == "simultaneous":
        s6_phases.append((s6_exit, "SELL", "S25_S6_EXIT"))
        s9_phases.append((s6_exit, "SELL", "S25_S9_EXIT"))
    registry = StrategyRegistry()
    registry.register(_ScenarioLifecycleStrategy(s6_id, s6_version, tuple(s6_phases)))
    registry.register(_ScenarioLifecycleStrategy(s9_id, s9_version, tuple(s9_phases)))
    loop.strategy_hub = StrategyHub(registry, strategy_keys)

    def plan_resolver(evaluation, canonical):
        proposal = evaluation.result.execution_proposal
        if proposal is None:
            raise AssertionError("A10_S25_EXECUTION_PROPOSAL_REQUIRED")
        strategy_id = str(evaluation.context.strategy_id)
        if str(proposal.side).upper() == "SELL":
            return loop.multi_leg_bridge.build_close_plan_from_open_lots(
                strategy_id=strategy_id,
                purpose=f"A10_S25_{'S6' if strategy_id == s6_id else 'S9'}_ISOLATED_CLOSE",
                asset_type="OPTION",
            )
        if strategy_id == s6_id:
            return MultiLegExecutionPlan(
                group_id=f"{run_id}-{s6_id}-ENTRY",
                strategy_id=s6_id,
                purpose="A10_S25_S6_SINGLE_LEG_ENTRY",
                legs=(ExecutionLeg(
                    "S6_ENTRY", "BUY", 1, "CALL", Decimal(str(s6_entry.strike_price)),
                    requested_price=Decimal(str(s6_entry.ask_price)),
                    instrument_identity=s6_identity,
                ),),
            )
        return MultiLegExecutionPlan(
            group_id=f"{run_id}-{s9_id}-ENTRY",
            strategy_id=s9_id,
            purpose="A10_S25_S9_ATM_PUT_CALL_BUY_BUY",
            legs=(
                ExecutionLeg(
                    "S9_PUT", "BUY", 1, "PUT", Decimal(str(s9_put.strike_price)),
                    requested_price=Decimal(str(s9_put.ask_price)),
                    instrument_identity=s9_put_identity,
                ),
                ExecutionLeg(
                    "S9_CALL", "BUY", 1, "CALL", Decimal(str(s9_call.strike_price)),
                    requested_price=Decimal(str(s9_call.ask_price)),
                    instrument_identity=s9_call_identity,
                ),
            ),
        )

    loop.multi_leg_plan_resolver = plan_resolver
    target_identities = {s6_id: s6_identity, s9_id: s9_call_identity}
    current_tick = {"value": s6_entry}
    original_context_builder = loop.context_builder

    def fixture_context_builder(tick, state):
        contexts = original_context_builder(tick, state)
        observed_at = datetime.fromisoformat(tick.timestamp)
        for strategy_id, identity in target_identities.items():
            verdict = FreshnessVerdict(
                status=FreshnessStatus.FRESH,
                reason="A10_S25_SYNTHETIC_FIXTURE_ONLY",
                policy_version="A10-S25-TEST-FIXTURE-v1",
                source="DERIVED_SCENARIO_TEST_FIXTURE",
                tr_id="SYNTHETIC-REPLAY-TEST",
                environment="VIRTUAL_VALIDATION_ONLY",
                instrument_id=identity.instrument_id,
                symbol=identity.instrument_id,
                source_instant=observed_at,
                received_at=observed_at,
                evidence_sha256=sha256(
                    f"{tick.timestamp}|{identity.instrument_id}|{strategy_id}|A10-S25".encode()
                ).hexdigest(),
            )
            contexts[strategy_id] = replace(contexts[strategy_id], input=None, freshness_verdict=verdict)
        return contexts

    loop.context_builder = fixture_context_builder

    def freshness(plan, leg, identity, command):
        observed_at = datetime.fromisoformat(current_tick["value"].timestamp)
        instrument_id = str(getattr(command, "instrument_id", "") or identity.instrument_id)
        return FreshnessVerdict(
            status=FreshnessStatus.FRESH,
            reason="A10_S25_SYNTHETIC_FIXTURE_ONLY",
            policy_version="A10-S25-TEST-FIXTURE-v1",
            source="DERIVED_SCENARIO_TEST_FIXTURE",
            tr_id="SYNTHETIC-REPLAY-TEST",
            environment="VIRTUAL_VALIDATION_ONLY",
            instrument_id=instrument_id,
            symbol=str(getattr(command, "broker_symbol", "") or instrument_id),
            source_instant=observed_at,
            received_at=observed_at,
            evidence_sha256=sha256(
                f"{observed_at.isoformat()}|{instrument_id}|{plan.strategy_id}|A10-S25".encode()
            ).hexdigest(),
        )

    loop.multi_leg_bridge.freshness_verdict_provider = freshness
    return bootstrap, loop, sources, run_id, (s6_id, s9_id), (s6_entry, s6_exit, s9_exit), s6_cost, s9_cost, initial_capital


def _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, tick):
    current_tick["value"] = tick
    sources.set_tick(tick)
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime
    for quote_tick in scenario["quote_sets"][tick.timestamp]:
        _publish_contract_scoped_replay_quote(
            quote_tick,
            option_master=bootstrap.bundle.option_master,
            market=bootstrap.bundle.market,
            order_book=vssf_runtime.order_book,
        )
    bootstrap.bundle.market.publish_replay_tick(tick)
    assert loop.last_result is not None
    return loop.last_result


@pytest.mark.parametrize("order", ("s6_first", "s9_first"))
def test_a10_s25_s6_s9_shared_account_margin_admission_is_ordered_and_bounded(_synthetic_scenario, order):
    scenario = _synthetic_scenario
    bootstrap, loop, sources, run_id, strategy_ids, ticks, s6_cost, s9_cost, _initial_capital = _build_s6_s9_shared_runtime(
        scenario, capital_mode="limited", order=order,
    )
    current_tick = {"value": ticks[0]}
    result = _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, ticks[0])
    lots = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    assert result.signals == 2 and result.approved == 2
    assert len({lot.strategy_id for lot in lots}) == 1
    expected_winner = strategy_ids[0] if order == "s6_first" else strategy_ids[1]
    assert {lot.strategy_id for lot in lots} == {expected_winner}
    assert s6_cost <= Decimal(str(bootstrap.bundle.account.snapshot().balances["cash"])) * Decimal("0.50") or expected_winner != strategy_ids[0]
    assert s9_cost <= Decimal(str(bootstrap.bundle.account.snapshot().balances["cash"])) * Decimal("0.50") or expected_winner != strategy_ids[1]
    assert Decimal(str(bootstrap.bundle.account.snapshot().balances["margin_used"])) / Decimal(str(bootstrap.bundle.account.snapshot().balances["cash"])) <= Decimal("0.50")


@pytest.mark.parametrize("close_order", ("s6_first", "s9_first"))
def test_a10_s25_s6_s9_shared_account_close_preserves_other_strategy_lots(_synthetic_scenario, close_order):
    scenario = _synthetic_scenario
    bootstrap, loop, sources, run_id, strategy_ids, ticks, _, _, _ = _build_s6_s9_shared_runtime(
        scenario, capital_mode="standard", order="s6_first", close_order=close_order,
    )
    current_tick = {"value": ticks[0]}
    _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, ticks[0])
    open_lots = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    assert {lot.strategy_id for lot in open_lots} == set(strategy_ids)

    first_exit = ticks[1] if close_order == "s6_first" else ticks[2]
    _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, first_exit)
    remaining = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    expected_remaining = strategy_ids[1] if close_order == "s6_first" else strategy_ids[0]
    assert remaining and {lot.strategy_id for lot in remaining} == {expected_remaining}

    second_exit = ticks[2] if close_order == "s6_first" else ticks[1]
    _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, second_exit)
    final_lots = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    assert final_lots == ()


def test_a10_s25_s6_s9_shared_account_standard_capital_holds_distinct_groups(_synthetic_scenario):
    scenario = _synthetic_scenario
    bootstrap, loop, sources, run_id, strategy_ids, ticks, _, _, _ = _build_s6_s9_shared_runtime(scenario)
    current_tick = {"value": ticks[0]}
    result = _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, ticks[0])
    lots = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    assert result.routed == 3 and result.filled == 3
    assert {lot.strategy_id for lot in lots} == set(strategy_ids)
    assert len({lot.group_id for lot in lots}) == 2
    assert len([lot for lot in lots if lot.strategy_id == strategy_ids[0]]) == 1
    assert len([lot for lot in lots if lot.strategy_id == strategy_ids[1]]) == 2


def test_a10_s25_s6_s9_shared_group_id_collision_fails_before_projection(_synthetic_scenario):
    from application.composition.virtual_multi_leg_execution import (
        VirtualMultiLegExecutionBridge,
    )
    from environments.virtual.authoritative_vssf.track9_fee_ledger import (
        VirtualTrack9FeeLedger,
    )
    from environments.virtual.position.virtual_position_lot_store import (
        VirtualPositionLotStore,
    )

    bridge = object.__new__(VirtualMultiLegExecutionBridge)
    bridge.run_id = "A10-S25-COLLISION"
    bridge.execution_legs = {}
    bridge.provenance = {}
    bridge.leg_positions = {}
    bridge._applied_execution_fingerprints = {}
    bridge.position_lot_store = VirtualPositionLotStore()
    bridge.fee_ledger = VirtualTrack9FeeLedger()
    bridge.groups = {}
    bridge._group_strategy_by_id = {"A10-S25-SHARED-GROUP": "track6_daily_tail_insurance"}
    plan = MultiLegExecutionPlan(
        group_id="A10-S25-SHARED-GROUP",
        strategy_id="track9_event_overnight_insurance",
        purpose="A10_S25_CROSS_STRATEGY_GROUP_COLLISION",
        legs=(ExecutionLeg("S9_CALL", "BUY", 1, "CALL", Decimal(1030)),),
    )
    with pytest.raises(RuntimeError, match="MULTI_LEG_GROUP_ID_STRATEGY_COLLISION_RECONCILIATION_REQUIRED"):
        bridge.execute(plan)
    assert bridge._group_strategy_by_id == {"A10-S25-SHARED-GROUP": "track6_daily_tail_insurance"}
    assert bridge.position_lot_store.open_lots() == ()


def test_a23_portfolio_mode_rejects_legacy_seventy_percent_margin_policy():
    sources = SimpleNamespace(
        source_name="SYNTHETIC:DERIVED_SCENARIO",
        validation_only=True,
        provenance="DERIVED_SCENARIO",
        production_runtime_eligible=False,
        identity_authority="SYNTHETIC_ONLY",
    )
    risk_engine = ValidationOnlyPortfolioRiskEngine(
        margin_engine=object(),
        synthetic_runtime_sources=sources,
        validation_only=True,
    )
    with pytest.raises(ValueError, match="A23_STAGE13_REQUIRES_50_PERCENT_MARGIN_POLICY"):
        attach_standard_automated_loop(
            object(),
            synthetic_runtime_sources=sources,
            validation_only_portfolio_risk_engine=risk_engine,
            validation_only_portfolio_mode=True,
        )


def test_a23_portfolio_mode_fails_closed_without_complete_adapter_set(_synthetic_scenario):
    scenario = _synthetic_scenario
    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=scenario["option_master"],
        initial_capital=250_000_000.0,
        risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)
    with pytest.raises(ValueError, match="A23_PORTFOLIO_MODE_REQUIRES_COMPLETE_SYNTHETIC_ADAPTER_SET"):
        attach_standard_automated_loop(
            bootstrap,
            run_id="A23-PORTFOLIO-INCOMPLETE-GUARD",
            synthetic_runtime_sources=sources,
            validation_only_portfolio_mode=True,
        )


def test_a10_s25_s6_s9_strategy_specific_validation_adapters_remain_isolated(_synthetic_scenario):
    scenario = _synthetic_scenario
    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=scenario["option_master"],
        initial_capital=250_000_000.0,
        risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)
    s6_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "track6_daily_tail_insurance")
    s9_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == "track9_event_overnight_insurance")
    with pytest.raises(ValueError, match="S7_S8_S9_VALIDATION_ADAPTER_CANNOT_SHARE_TRACK6_GATES"):
        attach_standard_automated_loop(
            bootstrap,
            strategy_keys=(s6_key, s9_key),
            run_id="A10-S25-ISOLATION-GUARD",
            synthetic_runtime_sources=sources,
            validation_only_track6_execution_gate=object(),
            validation_only_s9_runtime_adapter=object(),
        )

def test_a10_s25_s6_s9_simultaneous_terminal_closes_both_strategy_groups(_synthetic_scenario):
    scenario = _synthetic_scenario
    bootstrap, loop, sources, run_id, strategy_ids, ticks, _, _, _ = _build_s6_s9_shared_runtime(
        scenario, capital_mode="standard", order="s6_first", close_order="simultaneous",
    )
    current_tick = {"value": ticks[0]}
    _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, ticks[0])
    before_close = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    assert {lot.strategy_id for lot in before_close} == set(strategy_ids)

    result = _publish_s6_s9_phase(scenario, bootstrap, loop, sources, current_tick, ticks[1])
    after_close = tuple(lot for lot in loop.multi_leg_bridge.position_lot_store.open_lots() if lot.run_id == run_id and lot.remaining_quantity > 0)
    assert result.signals == 2 and result.approved == 2
    assert after_close == ()
def test_a11_s6_pair_is_denied_by_dynamic_risk_before_virtual_oms_when_account_policy_is_null(_synthetic_scenario):
    scenario = _synthetic_scenario
    option_master = scenario["option_master"]
    entry_tick = scenario["entry_tick"]
    strategy_key = next(key for key in STANDARD_STRATEGY_KEYS if key[0] == S6_ID)
    strategy_id, version = strategy_key
    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master,
        initial_capital=250_000_000.0,
        risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)

    run_id = "A11-A3-2-S6-DYNAMIC-RISK-E2E"
    loop = attach_a11_s6_fail_closed_validation_runtime(
        bootstrap,
        strategy_keys=(strategy_key,),
        run_id=run_id,
        synthetic_runtime_sources=sources,
        track4_greeks_provider=sources,
        risk_guard_status_source=sources,
    )
    registry = StrategyRegistry()
    registry.register(_ScenarioLifecycleStrategy(
        strategy_id,
        version,
        ((entry_tick, "BUY", "A11_DYNAMIC_RISK_ENTRY"),),
    ))
    loop.strategy_hub = StrategyHub(registry, (strategy_key,))

    def plan_resolver(evaluation, canonical):
        legs = (
            ExecutionLeg("S6_PUT", "BUY", 1, "PUT", Decimal("1030.0"), requested_price=Decimal(str(scenario["hedge_tick"].ask_price))),
            ExecutionLeg("S6_CALL", "BUY", 1, "CALL", Decimal("1030.0"), requested_price=Decimal(str(entry_tick.bid_price))),
        )
        bound = []
        for leg in legs:
            master_identity = option_master.find_contract_identity(
                str(entry_tick.expiry), leg.option_type, Decimal(str(leg.strike))
            )
            assert master_identity is not None
            bound.append(replace(
                leg,
                instrument_identity=OptionInstrumentIdentity(
                    instrument_id=master_identity.shrn_iscd,
                    symbol=master_identity.shrn_iscd,
                    expiry=str(master_identity.expiry).replace("-", "")[:8],
                    option_type=str(master_identity.option_type).upper(),
                    strike=Decimal(str(master_identity.strike)),
                    contract_multiplier=Decimal(str(master_identity.contract_multiplier)),
                    identity_source="OPTION_MASTER",
                ),
            ))
        return MultiLegExecutionPlan(
            group_id=f"{run_id}-PAIR",
            strategy_id=strategy_id,
            purpose="S6_DAILY_TAIL_INSURANCE_ENTRY",
            legs=tuple(bound),
        )

    loop.multi_leg_plan_resolver = plan_resolver
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime
    sources.set_tick(entry_tick)
    for quote_tick in scenario["quote_sets"][entry_tick.timestamp]:
        _publish_contract_scoped_replay_quote(
            quote_tick,
            option_master=bootstrap.bundle.option_master,
            market=bootstrap.bundle.market,
            order_book=vssf_runtime.order_book,
        )
    bootstrap.bundle.market.publish_replay_tick(entry_tick)

    result = loop.last_result
    assert result is not None
    assert result.signals == 1
    assert result.approved == 1  # StrategyHub decision approved; RiskGate rejects the order.
    assert result.routed == 0
    assert result.rejected == 1
    assert result.execution_ids == ()
    dynamic_adapter = loop.risk_gate.validation_only_dynamic_risk_gate_adapter
    assert dynamic_adapter is not None
    assert loop.multi_leg_bridge.risk_gate.validation_only_dynamic_risk_gate_adapter is dynamic_adapter
    dynamic_result = loop.multi_leg_bridge.risk_gate.last_dynamic_risk_result
    assert dynamic_result is not None
    assert dynamic_result.verdict == "VALIDATION_ONLY_POLICY_UNSET"
    assert dynamic_result.computed_contracts == 0
    assert loop.multi_leg_bridge.risk_gate.last_evaluation_result.decision == "DENY"


@pytest.mark.parametrize("risk_mode", ("null", "synthetic_pair_over_budget", "synthetic_pair_at_budget", "synthetic_pair_one_leg_stale", "synthetic_pair_one_leg_missing_freshness", "persisted_stop_latched", "persisted_snapshot_mismatch", "persisted_state_missing", "persisted_state_corrupt", "persisted_peak_write_conflict", "persisted_stop_write_conflict", "persisted_peak_refresh_pair", "synthetic_pair_one_leg_provenance_corrupt", "synthetic_pair_one_leg_identity_mismatch", "synthetic_pair_one_leg_freshness_provider_error", "synthetic_pair_one_leg_malformed_freshness", "synthetic_pair_one_leg_invalid_freshness_status", "synthetic_pair_one_leg_invalid_freshness_policy", "synthetic_pair_one_leg_invalid_freshness_timestamp", "synthetic_pair_one_leg_invalid_freshness_hash"))
def test_a11_sequential_factory_enforces_pair_risk_budget_and_holds_s9(tmp_path, monkeypatch, risk_mode):
    from application.composition.validation_only_runtime_auto_stop_switch import (
        PersistedRuntimeStopState,
        ValidationOnlyRuntimeAutoStopSwitch,
    )
    from application.composition import automated_virtual_runtime_factory as runtime_factory_module
    from environments.high_speed.track6_validation_outbox_store import Track6ValidationOutboxStore
    from environments.high_speed.track6_validation_state_store import Track6ValidationStateStore

    monkeypatch.setattr(
        runtime_factory_module,
        "Track6ValidationOutboxStore",
        lambda root, run_id: Track6ValidationOutboxStore(tmp_path / "isolated-outbox", run_id=run_id),
    )
    monkeypatch.setattr(
        runtime_factory_module,
        "Track6ValidationStateStore",
        lambda root, run_id: Track6ValidationStateStore(tmp_path / "isolated-state", run_id=run_id),
    )
    from application.composition.validation_only_sequential_strategy_runtime import (
        S6_STRATEGY_KEY,
        S9_STRATEGY_KEY,
    )
    from application.composition import validation_only_dynamic_risk_gate_adapter as dynamic_risk_adapter_module
    from application.composition.validation_only_dynamic_risk_gate_adapter import ValidationOnlyDynamicRiskGateAdapter
    from core.risk.risk_engine import RiskEngine
    from core.risk.risk_guard import RiskGuard
    from core.strategy.track6_order_lifecycle import Track6LifecycleConfig
    from environments.high_speed.replay_runner import HighSpeedReplayRunner
    from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
    from environments.high_speed.synthetic_runtime_sources import (
        build_synthetic_option_master,
    )
    from environments.high_speed.validation_only_dynamic_risk_engine import (
        AccountRiskSnapshot,
        ContractRiskInput,
        DataProvenance,
        DynamicRiskPolicy,
        MarketRiskSnapshot,
        _snapshot_content_sha256,
    )
    from environments.high_speed.validation_only_track6_execution import (
        Track6SyntheticExecutionGate,
    )

    dataset = Path("data/derived_scenario/q25_a2_1_strategy6")
    manifest = "reports/synth/A11_Q25_A2_1_S6_SYNTHETIC_CALENDAR_SUPPLEMENT_20261204.json"
    adapter = SyntheticReplayAdapter(dataset, manifest_path=manifest)
    option_master = build_synthetic_option_master(dataset, validation_only_adapter=adapter)
    ticks = tuple(islice(HighSpeedReplayRunner(dataset, synthetic_adapter=adapter).events(), 12))
    timestamp = ticks[0].timestamp
    quote_set = tuple(tick for tick in ticks if tick.timestamp == timestamp)
    entry_tick = next(tick for tick in quote_set if tick.option_type == "CALL" and Decimal(str(tick.strike_price)) == Decimal("500.0"))
    hedge_tick = next(tick for tick in quote_set if tick.option_type == "PUT" and Decimal(str(tick.strike_price)) == Decimal("500.0"))
    scenario = {"option_master": option_master, "entry_tick": entry_tick, "hedge_tick": hedge_tick,
                "quote_sets": {timestamp: quote_set}}
    sources = SyntheticRuntimeSources()
    bootstrap = create_virtual_runtime_bootstrap(
        option_master=option_master, initial_capital=250_000_000.0, risk_guard_status_source=sources,
    )
    original_loop = bootstrap.automated_loop
    if original_loop is not None:
        bootstrap.bundle.market.unsubscribe(original_loop.on_tick)
    vssf_runtime = bootstrap.bundle.execution._authoritative_execute.__self__.vssf_runtime
    risk_engine = RiskEngine(margin_engine=vssf_runtime.margin_engine)

    class _MemoryStopStateStore:
        def load(self):
            return None

        def trip(self, reason, tripped_at):
            return PersistedRuntimeStopState(tripped_at, (reason,))

    stop_switch = ValidationOnlyRuntimeAutoStopSwitch(
        risk_guard=RiskGuard(), risk_engine=risk_engine, state_store=_MemoryStopStateStore(),
    )
    execution_gate = Track6SyntheticExecutionGate(
        dataset=dataset, manifest_path="reports/synth/Q25_A2_1_S6_SYN_EVT_MANIFEST_20261102.json",
    )
    if risk_mode in {"synthetic_pair_over_budget", "synthetic_pair_at_budget", "synthetic_pair_one_leg_stale", "synthetic_pair_one_leg_missing_freshness", "persisted_stop_latched", "persisted_snapshot_mismatch", "persisted_state_missing", "persisted_state_corrupt", "persisted_peak_write_conflict", "persisted_stop_write_conflict", "persisted_peak_refresh_pair", "synthetic_pair_one_leg_provenance_corrupt", "synthetic_pair_one_leg_identity_mismatch", "synthetic_pair_one_leg_freshness_provider_error", "synthetic_pair_one_leg_malformed_freshness", "synthetic_pair_one_leg_invalid_freshness_status", "synthetic_pair_one_leg_invalid_freshness_policy", "synthetic_pair_one_leg_invalid_freshness_timestamp", "synthetic_pair_one_leg_invalid_freshness_hash"}:
        def bind_synthetic_provenance(snapshot):
            provenance = DataProvenance(
                source_kind="SYNTHETIC_SUPPLEMENT",
                source_ref=f"A12-PAIR-RISK-{type(snapshot).__name__}",
                sha256="0" * 64,
            )
            bound = replace(snapshot, provenance=provenance)
            return replace(bound, provenance=replace(provenance, sha256=_snapshot_content_sha256(bound)))

        synthetic_account = bind_synthetic_provenance(AccountRiskSnapshot(
            equity_krw=(11_000_000 if risk_mode == "persisted_peak_refresh_pair" else 10_000_000),
            peak_equity_krw=10_000_000,
            daily_realized_loss_krw=0,
            open_risk_total_krw=0,
            open_risk_by_strategy_krw={},
            available_cash_krw=10_000_000,
            available_margin_krw=10_000_000,
            open_position_count=0,
            active_strategy_id=None,
            observed_age_seconds=1,
            provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "placeholder-account", "0" * 64),
        ))
        synthetic_market = bind_synthetic_provenance(MarketRiskSnapshot(
            current_volatility=Decimal(20),
            spread_ratio=Decimal("0.10"),
            available_depth_contracts=4,
            days_to_expiry=8,
            quote_age_seconds=1,
            provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "placeholder-market", "0" * 64),
        ))
        synthetic_contract = bind_synthetic_provenance(ContractRiskInput(
            stress_loss_per_contract_krw=(250_000 if risk_mode in {"synthetic_pair_at_budget", "persisted_peak_refresh_pair"} else 300_000),
            premium_per_contract_krw=100_000,
            margin_per_contract_krw=100_000,
            provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "placeholder-contract", "0" * 64),
        ))
        synthetic_policy = DynamicRiskPolicy(
            daily_loss_limit_krw=500_000,
            base_risk_fraction=Decimal("0.05"),
            strategy_allocation_weight=Decimal("1.0"),
            baseline_volatility=Decimal(20),
            max_spread_ratio=Decimal("0.20"),
            required_depth_contracts=2,
            minimum_days_to_expiry=4,
            max_quote_age_seconds=5,
            max_account_age_seconds=10,
            max_margin_utilization_ratio=Decimal("0.75"),
            max_drawdown_ratio=Decimal("0.20"),
            max_contracts_per_order=1,
        )
        risk_inputs_seen = []
        def provide_synthetic_risk_inputs(command, account, positions):
            tag_id = str(getattr(command, "tag_id", ""))
            risk_inputs_seen.append(tag_id)
            market_snapshot = synthetic_market
            if risk_mode == "synthetic_pair_one_leg_provenance_corrupt" and tag_id == "put":
                market_snapshot = replace(
                    synthetic_market,
                    provenance=replace(synthetic_market.provenance, sha256="0" * 64),
                )
            return {
                "account": synthetic_account,
                "market": market_snapshot,
                "contract": synthetic_contract,
            }

        synthetic_risk_adapter_kwargs = {"input_provider": provide_synthetic_risk_inputs}
        if risk_mode in {
            "persisted_stop_latched", "persisted_snapshot_mismatch",
            "persisted_state_missing", "persisted_state_corrupt",
            "persisted_peak_write_conflict", "persisted_stop_write_conflict",
            "persisted_peak_refresh_pair",
        }:
            import sqlite3

            from environments.high_speed.validation_only_dynamic_risk_state_store import (
                PersistedAccountRiskState,
                SqliteValidationOnlyAccountRiskStateStore,
            )

            persisted_state_path = tmp_path / "persisted-risk-state.sqlite3"
            initial_store = SqliteValidationOnlyAccountRiskStateStore(persisted_state_path)
            if risk_mode in {"persisted_peak_write_conflict", "persisted_stop_write_conflict"}:
                account_equity = 11_000_000 if risk_mode == "persisted_peak_write_conflict" else 9_000_000
                synthetic_account = bind_synthetic_provenance(AccountRiskSnapshot(
                    equity_krw=account_equity,
                    peak_equity_krw=10_000_000,
                    daily_realized_loss_krw=0,
                    open_risk_total_krw=0,
                    open_risk_by_strategy_krw={},
                    available_cash_krw=10_000_000,
                    available_margin_krw=10_000_000,
                    open_position_count=0,
                    active_strategy_id=None,
                    observed_age_seconds=1,
                    provenance=DataProvenance("SYNTHETIC_SUPPLEMENT", "A12-risk-state-write-conflict", "0" * 64),
                ))
                if risk_mode == "persisted_stop_write_conflict":
                    synthetic_policy = replace(synthetic_policy, max_drawdown_ratio=Decimal("0.10"))
                persisted_state = PersistedAccountRiskState(
                    period_day="2026-12-06", period_week="2026-W49",
                    daily_realized_loss_krw=0, weekly_realized_loss_krw=0,
                    peak_equity_krw=10_000_000, drawdown_stop_latched=False, stop_reason=None,
                )
                class _FailingRiskStateStore:
                    def load(self):
                        return persisted_state

                    def save(self, state):
                        raise RuntimeError("A12_RISK_STATE_SYNTHETIC_WRITE_CONFLICT")

                persisted_store = _FailingRiskStateStore()
            elif risk_mode != "persisted_state_missing":
                is_latched = risk_mode == "persisted_stop_latched"
                initial_store.save(PersistedAccountRiskState(
                    period_day="2026-12-06",
                    period_week="2026-W49",
                    daily_realized_loss_krw=(200_000 if is_latched else (1 if risk_mode == "persisted_snapshot_mismatch" else 0)),
                    weekly_realized_loss_krw=(500_000 if is_latched else 0),
                    peak_equity_krw=(10_000_000 if risk_mode == "persisted_peak_refresh_pair" else 100_000_000),
                    drawdown_stop_latched=is_latched,
                    stop_reason=("MAX_DRAWDOWN_10_PERCENT" if is_latched else None),
                ))
                if risk_mode == "persisted_state_corrupt":
                    with sqlite3.connect(persisted_state_path) as db:
                        db.execute(
                            f"UPDATE {initial_store.TABLE} SET payload_sha256=? WHERE singleton=1",
                            ("0" * 64,),
                        )
                    persisted_store = initial_store
                else:
                    persisted_store = SqliteValidationOnlyAccountRiskStateStore(persisted_state_path)
            else:
                persisted_store = SqliteValidationOnlyAccountRiskStateStore(persisted_state_path)
            synthetic_risk_adapter_kwargs["risk_state_store"] = persisted_store
        synthetic_risk_adapter = ValidationOnlyDynamicRiskGateAdapter(
            {S6_STRATEGY_KEY[0]: synthetic_policy, S9_STRATEGY_KEY[0]: synthetic_policy},
            **synthetic_risk_adapter_kwargs,
        )
        monkeypatch.setattr(
            dynamic_risk_adapter_module,
            "build_a11_fail_closed_dynamic_risk_gate_adapter",
            lambda: synthetic_risk_adapter,
        )
    else:
        risk_inputs_seen = []

    run_id = f"A12-S6-{risk_mode[-40:].upper()}"
    loop = attach_a11_s6_s9_sequential_validation_runtime(
        bootstrap, strategy_keys=(S6_STRATEGY_KEY, S9_STRATEGY_KEY), run_id=run_id,
        lock_path=tmp_path / "global-runtime.lock", state_store_path=tmp_path / "allocator.sqlite3",
        synthetic_runtime_sources=sources, validation_only_track6_execution_gate=execution_gate,
        validation_only_track6_lifecycle_config=Track6LifecycleConfig(first_rank=5, timeout_split="per_order"),
        validation_only_runtime_stop_switch=stop_switch, risk_engine=risk_engine,
        risk_guard_status_source=sources, track4_greeks_provider=sources,
    )
    assert execution_gate.run_id == run_id
    assert execution_gate.run_id == run_id
    assert loop.standard_runtime_input_provider.track6_first_rank == 5
    assert len(loop.runtime_close_callbacks) == 1
    s6_strategy = loop.runtime_close_callbacks[0].__self__
    assert s6_strategy.lifecycle_config == Track6LifecycleConfig(
        first_rank=5, timeout_split="per_order",
    )
    assert loop.s9_strategy is None
    registry = StrategyRegistry()
    s6_driver = _ScenarioLifecycleStrategy(S6_STRATEGY_KEY[0], S6_STRATEGY_KEY[1], ((entry_tick, "BUY", "A11_S6_ENTRY"),))
    s9_driver = _ScenarioLifecycleStrategy(S9_STRATEGY_KEY[0], S9_STRATEGY_KEY[1], ((entry_tick, "BUY", "A11_S9_SHOULD_NOT_RUN"),))
    registry.register(s6_driver)
    registry.register(s9_driver)
    loop.strategy_hub = StrategyHub(registry, (S6_STRATEGY_KEY, S9_STRATEGY_KEY))

    def plan_resolver(evaluation, canonical):
        legs = (
            ExecutionLeg("put", "BUY", 1, "PUT", Decimal("500.0"), requested_price=Decimal(str(hedge_tick.bid_price))),
            ExecutionLeg("call", "BUY", 1, "CALL", Decimal("500.0"), requested_price=Decimal(str(entry_tick.ask_price))),
        )
        bound = []
        for leg in legs:
            identity = option_master.find_contract_identity(str(entry_tick.expiry), leg.option_type, Decimal(str(leg.strike)))
            assert identity is not None
            bound.append(replace(leg, instrument_identity=OptionInstrumentIdentity(
                instrument_id=(hedge_tick.instrument_id if leg.option_type == "PUT" else entry_tick.instrument_id),
                symbol=(hedge_tick.instrument_id if leg.option_type == "PUT" else entry_tick.instrument_id),
                expiry=str(identity.expiry).replace("-", "")[:8],
                option_type=str(identity.option_type).upper(), strike=Decimal(str(identity.strike)),
                contract_multiplier=Decimal(str(identity.contract_multiplier)), identity_source="OPTION_MASTER",
            )))
        return MultiLegExecutionPlan(
            group_id=f"{run_id}-PAIR", strategy_id=S6_STRATEGY_KEY[0],
            purpose="DAILY_TAIL_INSURANCE_ENTRY", legs=tuple(bound),
        )

    loop.multi_leg_plan_resolver = plan_resolver
    if risk_mode in {"synthetic_pair_over_budget", "synthetic_pair_at_budget", "synthetic_pair_one_leg_stale", "synthetic_pair_one_leg_missing_freshness", "persisted_stop_latched", "persisted_snapshot_mismatch", "persisted_state_missing", "persisted_state_corrupt", "persisted_peak_write_conflict", "persisted_stop_write_conflict", "persisted_peak_refresh_pair", "synthetic_pair_one_leg_provenance_corrupt", "synthetic_pair_one_leg_identity_mismatch", "synthetic_pair_one_leg_freshness_provider_error", "synthetic_pair_one_leg_malformed_freshness", "synthetic_pair_one_leg_invalid_freshness_status", "synthetic_pair_one_leg_invalid_freshness_policy", "synthetic_pair_one_leg_invalid_freshness_timestamp", "synthetic_pair_one_leg_invalid_freshness_hash"}:
        freshness_seen = []

        def freshness(plan, leg, identity, command):
            freshness_seen.append(leg.leg_id)
            observed_at = datetime.fromisoformat(entry_tick.timestamp)
            instrument_id = str(getattr(command, "instrument_id", "") or identity.instrument_id)
            symbol = str(getattr(command, "broker_symbol", "") or instrument_id)
            if risk_mode == "synthetic_pair_one_leg_freshness_provider_error" and leg.leg_id == "put":
                raise RuntimeError("A12_SYNTHETIC_FRESHNESS_PROVIDER_FAILURE")
            if risk_mode == "synthetic_pair_one_leg_malformed_freshness" and leg.leg_id == "put":
                return {"status": "FRESH", "instrument_id": instrument_id, "symbol": symbol}
            if risk_mode == "synthetic_pair_one_leg_invalid_freshness_status" and leg.leg_id == "put":
                return replace(
                    FreshnessVerdict(
                        status=FreshnessStatus.FRESH,
                        reason="A12_SYNTHETIC_INVALID_STATUS",
                        policy_version="A12-PAIR-RISK-TEST-v1",
                        source="DERIVED_SCENARIO_TEST_FIXTURE",
                        tr_id="SYNTHETIC-REPLAY-TEST",
                        environment="VIRTUAL_VALIDATION_ONLY",
                        instrument_id=instrument_id,
                        symbol=symbol,
                        source_instant=observed_at,
                        received_at=observed_at,
                        evidence_sha256="0" * 64,
                    ),
                    status="FRESH",
                )
            if risk_mode == "synthetic_pair_one_leg_identity_mismatch" and leg.leg_id == "put":
                instrument_id = "SYNTHETIC-WRONG-INSTRUMENT"
            if risk_mode == "synthetic_pair_one_leg_missing_freshness" and leg.leg_id == "put":
                return None
            verdict = FreshnessVerdict(
                status=(
                    FreshnessStatus.STALE
                    if risk_mode == "synthetic_pair_one_leg_stale" and leg.leg_id == "put"
                    else FreshnessStatus.FRESH
                ),
                reason=(
                    "A12_SYNTHETIC_ONE_LEG_STALE"
                    if risk_mode == "synthetic_pair_one_leg_stale" and leg.leg_id == "put"
                    else "A12_SYNTHETIC_PAIR_RISK_TEST_ONLY"
                ),
                policy_version="A12-PAIR-RISK-TEST-v1",
                source="DERIVED_SCENARIO_TEST_FIXTURE",
                tr_id="SYNTHETIC-REPLAY-TEST",
                environment="VIRTUAL_VALIDATION_ONLY",
                instrument_id=instrument_id,
                symbol=symbol,
                source_instant=observed_at,
                received_at=observed_at,
                evidence_sha256=sha256(
                    f"{observed_at.isoformat()}|{instrument_id}|{plan.strategy_id}|A12-PAIR-RISK".encode()
                ).hexdigest(),
            )
            if risk_mode == "synthetic_pair_one_leg_invalid_freshness_policy" and leg.leg_id == "put":
                return replace(verdict, policy_version=None)
            if risk_mode == "synthetic_pair_one_leg_invalid_freshness_timestamp" and leg.leg_id == "put":
                return replace(verdict, source_instant="not-a-datetime")
            if risk_mode == "synthetic_pair_one_leg_invalid_freshness_hash" and leg.leg_id == "put":
                return replace(verdict, evidence_sha256=b"not-a-string")
            return verdict

        loop.multi_leg_bridge.freshness_verdict_provider = freshness

    try:
        result = _publish_s6_s9_phase(scenario, bootstrap, loop, sources, {"value": entry_tick}, entry_tick)
        assert result.signals == 1
        assert s9_driver._phase == 0
        assert loop.validation_only_sequential_strategy_adapter.active_strategy_id == S6_STRATEGY_KEY[0]
        dynamic_result = loop.multi_leg_bridge.risk_gate.last_dynamic_risk_result
        if risk_mode == "null":
            assert result.routed == 0 and result.rejected == 1
            assert result.execution_ids == ()
            assert dynamic_result.verdict == "VALIDATION_ONLY_POLICY_UNSET"
            assert dynamic_result.computed_contracts == 0
            assert loop.multi_leg_bridge.risk_gate.last_evaluation_result.decision == "DENY"
        elif risk_mode == "synthetic_pair_over_budget":
            assert set(risk_inputs_seen) == {"put", "call"}
            assert dynamic_result.verdict == "VALIDATION_ONLY_ALLOW"
            assert dynamic_result.computed_contracts == 1
            assert dynamic_result.estimated_stress_loss_krw == 300_000
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert {report.rejected_reason for report in reports} == {
                "DYNAMIC_RISK_GROUP_STRESS_LOSS_EXCEEDS_BUDGET"
            }
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode in {
            "synthetic_pair_one_leg_invalid_freshness_timestamp",
            "synthetic_pair_one_leg_invalid_freshness_hash",
        }:
            assert set(risk_inputs_seen) == {"put", "call"}
            assert set(freshness_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            expected_field = (
                "FreshnessVerdict.source_instant"
                if risk_mode == "synthetic_pair_one_leg_invalid_freshness_timestamp"
                else "FreshnessVerdict.evidence_sha256"
            )
            assert {report.rejected_reason for report in reports} == {
                f"MARKET_DATA_FRESHNESS_VERDICT_INVALID:{expected_field}"
            }
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode == "synthetic_pair_one_leg_invalid_freshness_policy":
            assert set(risk_inputs_seen) == {"put", "call"}
            assert set(freshness_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert {report.rejected_reason for report in reports} == {
                "MARKET_DATA_FRESHNESS_VERDICT_INVALID:FreshnessVerdict.policy_version"
            }
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode == "synthetic_pair_one_leg_invalid_freshness_status":
            assert set(risk_inputs_seen) == {"put", "call"}
            assert set(freshness_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert {report.rejected_reason for report in reports} == {
                "MARKET_DATA_FRESHNESS_VERDICT_INVALID:FreshnessVerdict.status"
            }
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode == "synthetic_pair_one_leg_malformed_freshness":
            assert set(risk_inputs_seen) == {"put", "call"}
            assert set(freshness_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert {report.rejected_reason for report in reports} == {
                "MARKET_DATA_FRESHNESS_VERDICT_INVALID:dict"
            }
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode == "synthetic_pair_one_leg_freshness_provider_error":
            assert set(risk_inputs_seen) == {"put", "call"}
            assert set(freshness_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert {report.rejected_reason for report in reports} == {
                "MARKET_DATA_FRESHNESS_PROVIDER_ERROR:RuntimeError"
            }
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode == "synthetic_pair_one_leg_provenance_corrupt":
            assert set(risk_inputs_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert any(
                "DYNAMIC_RISK_ADAPTER_FAILED:ValueError" in str(report.rejected_reason)
                for report in reports
            )
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode in {"persisted_stop_latched", "persisted_snapshot_mismatch", "persisted_state_missing", "persisted_state_corrupt", "persisted_peak_write_conflict", "persisted_stop_write_conflict"}:
            assert set(risk_inputs_seen) == {"put", "call"}
            expected_verdict = {
                "persisted_stop_latched": "VALIDATION_ONLY_STOP_LATCHED",
                "persisted_snapshot_mismatch": "VALIDATION_ONLY_RISK_STATE_MISMATCH",
                "persisted_state_missing": "VALIDATION_ONLY_RISK_STATE_UNAVAILABLE",
                "persisted_state_corrupt": "VALIDATION_ONLY_RISK_STATE_CORRUPT",
                "persisted_peak_write_conflict": "VALIDATION_ONLY_RISK_STATE_CONFLICT",
                "persisted_stop_write_conflict": "VALIDATION_ONLY_RISK_STATE_CONFLICT",
            }[risk_mode]
            assert dynamic_result.verdict == expected_verdict
            assert dynamic_result.computed_contracts == 0
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            assert all(
                f"DYNAMIC_RISK_{expected_verdict}" in str(report.rejected_reason)
                for report in reports
            )
            assert result.routed == 0
            assert result.execution_ids == ()
        elif risk_mode in {"synthetic_pair_one_leg_stale", "synthetic_pair_one_leg_missing_freshness", "synthetic_pair_one_leg_identity_mismatch", "synthetic_pair_one_leg_freshness_provider_error", "synthetic_pair_one_leg_malformed_freshness", "synthetic_pair_one_leg_invalid_freshness_status", "synthetic_pair_one_leg_invalid_freshness_policy", "synthetic_pair_one_leg_invalid_freshness_timestamp", "synthetic_pair_one_leg_invalid_freshness_hash"}:
            assert set(risk_inputs_seen) == {"put", "call"}
            assert set(freshness_seen) == {"put", "call"}
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.status == "REJECTED" for report in reports)
            expected_reason = (
                "MARKET_DATA_FRESHNESS_VERDICT_REQUIRED"
                if risk_mode == "synthetic_pair_one_leg_missing_freshness"
                else ("MARKET_DATA_FRESHNESS_COMMAND_IDENTITY_MISMATCH"
                      if risk_mode == "synthetic_pair_one_leg_identity_mismatch"
                      else "MARKET_DATA_FRESHNESS_STALE:A12_SYNTHETIC_ONE_LEG_STALE")
            )
            assert {report.rejected_reason for report in reports} == {expected_reason}
            assert result.routed == 0
            assert result.execution_ids == ()
        else:
            assert set(risk_inputs_seen) == {"put", "call"}
            assert dynamic_result.verdict == "VALIDATION_ONLY_ALLOW"
            assert dynamic_result.computed_contracts == 1
            assert dynamic_result.estimated_stress_loss_krw == 250_000
            reports = loop.multi_leg_bridge.group_reports(f"{run_id}-PAIR")
            assert len(reports) == 2
            assert all(report.rejected_reason != "DYNAMIC_RISK_GROUP_STRESS_LOSS_EXCEEDS_BUDGET" for report in reports)
            assert result.routed == 2
    finally:
        loop.close()
