import json
from hashlib import sha256
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

from environments.high_speed.synthetic_runtime_sources import SyntheticRuntimeSources
from environments.virtual.market.canonical import ReferenceCanonicalMarketTick

import pytest

from application.composition.validation_only_s4_option_lifecycle import build_s4_long_straddle_entry_plan
from core.option.option_master import InMemoryOptionContractMaster, KisOptionContractIdentity
from application.composition.track4_analytics_provider import build_track4_analytics_snapshot
from application.composition.validation_only_s4_runtime_position_source import ValidationOnlyS4RuntimePositionSource
from contracts.types import OptionInstrumentIdentity
from core.strategy.contracts import StrategyContext, StrategyInput
from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4MarketInput


APPROVAL_PATH = Path("config/validation_only/A23_STAGE11_S4_OPTION_LIFECYCLE_APPROVAL_20261223.json")


def _policy():
    approval = json.loads(APPROVAL_PATH.read_text(encoding="utf-8"))
    assert approval["approval_scope"] == "SHARED_RUNTIME_SYNTHETIC_OPTION_LIFECYCLE_VALIDATION_ONLY"
    assert approval["decision_source"] == "EXPLICIT_USER_APPROVAL_IN_CHAT"
    policy = dict(approval["s4"])
    policy["entry_iv_to_base_vol_ratio_max"] = Decimal(policy["entry_iv_to_base_vol_ratio_max"])
    return approval, policy


def _data(*, time_str="09:01:00", active_vol="0.20", base_vol="0.30",
          owned=0, actual_hedge=0, pending_hedge=0, owned_strike=None):
    return Track4MarketInput(
        observed_at=datetime(2026, 12, 23, 9, 1),
        current_price=Decimal("350"),
        active_vol=Decimal(active_vol),
        base_vol=Decimal(base_vol),
        time_str=time_str,
        current_delta=Decimal("0"),
        current_gamma=Decimal("0.02"),
        current_pnl=Decimal("0"),
        current_equity=Decimal("1000000"),
        price_history=(Decimal("350"), Decimal("350")),
        max_hedge_qty=1,
        actual_hedge_qty=actual_hedge,
        pending_hedge_qty=pending_hedge,
        owned_option_quantity=owned,
        owned_option_strike=(Decimal(str(owned_strike)) if owned_strike is not None else None),
        owned_option_expiry=("20261210" if owned_strike is not None else None),
    )


def _evaluate(strategy, data):
    analytics = build_track4_analytics_snapshot(
        data, run_id="A23-STAGE11-S4", as_of=data.observed_at,
    )
    return strategy.evaluate(StrategyContext(
        strategy_id=strategy.strategy_id,
        input=StrategyInput(payload=data),
        analytics=analytics,
    ))


def test_stage11_approval_is_synthetic_only_and_preserves_unresolved_execution_boundaries():
    approval, policy = _policy()
    assert policy["validation_only"] is True
    assert policy["option_structure"] == "LONG_ATM_STRADDLE"
    assert policy["option_legs"] == ["CALL", "PUT"]
    assert policy["option_quantity_each"] == 1
    assert policy["entry_iv_to_base_vol_ratio_max"] == Decimal("0.85")
    assert policy["synthetic_base_vol_reference"] == "0.30"
    assert policy["synthetic_active_iv_source"] == "SYNTHETIC_OPTION_IV_PAIR_MEAN"
    assert policy["synthetic_quote_freshness_seconds"] == 5
    assert policy["synthetic_pair_max_skew_seconds"] == 1
    assert policy["force_close_time"] == "15:10:00"
    assert policy["no_overnight"] is True
    assert policy["partial_fill_policy_approved"] is False
    assert policy["attempt_id_policy_changed"] is False
    assert policy["fill_event_owner_contract_changed"] is False
    assert approval["global_safety"]["live_orders"] is False
    sidecar = APPROVAL_PATH.with_suffix(APPROVAL_PATH.suffix + ".sha256")
    assert sidecar.is_file()
    assert sidecar.read_text(encoding="utf-8").split()[0] == sha256(APPROVAL_PATH.read_bytes()).hexdigest()
    assert approval["global_safety"]["real_vts"] is False


def test_s4_low_iv_natural_signal_emits_long_atm_straddle_entry_proposal():
    _, policy = _policy()
    strategy = Track4GammaScalping(
        enabled=True, capital_gate_min=Decimal("1"),
        risk_limits_available=True, validation_only_option_policy=policy,
    )

    signals = _evaluate(strategy, _data())

    assert len(signals) == 1
    proposal = signals[0].execution_proposal
    assert proposal.asset_type == "OPTION"
    assert proposal.side == "BUY"
    assert proposal.proposed_quantity == 1
    assert proposal.option_type == "CALL"
    assert proposal.strike == Decimal("350")
    assert proposal.tag_id == "S4_OPTION_ENTRY"


@pytest.mark.parametrize(
    "data",
    (
        _data(active_vol="0.27", base_vol="0.30"),
        _data(time_str="15:00:00"),
        _data(actual_hedge=1),
        _data(pending_hedge=-1),
    ),
)
def test_s4_option_entry_fails_closed_when_edge_window_or_flat_precondition_fails(data):
    _, policy = _policy()
    strategy = Track4GammaScalping(
        enabled=True, capital_gate_min=Decimal("1"),
        risk_limits_available=True, validation_only_option_policy=policy,
    )

    assert _evaluate(strategy, data) == ()


def test_s4_force_close_emits_one_group_terminal_exit_after_entry():
    _, policy = _policy()
    strategy = Track4GammaScalping(
        enabled=True, capital_gate_min=Decimal("1"),
        risk_limits_available=True, validation_only_option_policy=policy,
    )
    entry = _evaluate(strategy, _data())
    assert entry[0].execution_proposal.tag_id == "S4_OPTION_ENTRY"

    exit_signals = _evaluate(strategy, _data(
        time_str="15:10:00", owned=2, pending_hedge=0,
    ))

    assert len(exit_signals) == 1
    proposal = exit_signals[0].execution_proposal
    assert proposal.asset_type == "OPTION"
    assert proposal.side == "SELL"
    assert proposal.tag_id == "S4_OPTION_TERMINAL_EXIT"
    assert proposal.strike == Decimal("350")


def test_s4_terminal_exit_waits_for_pending_hedge_reconciliation():
    _, policy = _policy()
    strategy = Track4GammaScalping(
        enabled=True, capital_gate_min=Decimal("1"),
        risk_limits_available=True, validation_only_option_policy=policy,
    )
    _evaluate(strategy, _data())

    assert _evaluate(strategy, _data(
        time_str="15:10:00", owned=2, pending_hedge=-1,
    )) == ()


def test_s4_terminal_exit_recovers_owned_strike_after_runtime_state_restart():
    _, policy = _policy()
    strategy = Track4GammaScalping(
        enabled=True, capital_gate_min=Decimal("1"),
        risk_limits_available=True, validation_only_option_policy=policy,
    )

    signals = _evaluate(strategy, _data(
        time_str="15:10:00", owned=2, owned_strike="350",
    ))

    assert len(signals) == 1
    assert signals[0].execution_proposal.tag_id == "S4_OPTION_TERMINAL_EXIT"
    assert signals[0].execution_proposal.strike == Decimal("350")


def test_s4_terminal_exit_resets_only_after_confirmed_flat_callback():
    _, policy = _policy()
    strategy = Track4GammaScalping(
        enabled=True, capital_gate_min=Decimal("1"),
        risk_limits_available=True, validation_only_option_policy=policy,
    )
    _evaluate(strategy, _data())
    signals = _evaluate(strategy, _data(time_str="15:10:00", owned=2))
    assert signals[0].execution_proposal.tag_id == "S4_OPTION_TERMINAL_EXIT"

    strategy.on_execution_result(
        "S4_OPTION_TERMINAL_EXIT",
        SimpleNamespace(group_complete=True, pending_legs=0, position_flat=True),
    )

    assert strategy._exit_pending is False
    assert strategy.state.basecamp_active is False
    assert strategy.state.option_entry_strike is None


def _lot(run_id, group_id, identity):
    return SimpleNamespace(
        run_id=run_id,
        strategy_id="track4_gamma_scalping",
        group_id=group_id,
        instrument_id=identity.instrument_id,
        instrument_identity=identity,
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
        remaining_quantity=1,
        side="BUY",
    )


def test_s4_entry_uses_anchor_series_when_shared_option_master_has_duplicate_economic_identities():
    master = InMemoryOptionContractMaster(auto_load_kis_source=False)
    for series in ("BASE_MONTHLY", "S2:A23_COMMON"):
        for option_type in ("CALL", "PUT"):
            master.register_contract_identity(KisOptionContractIdentity(
                shrn_iscd=f"SYNTHETIC_CONTRACT:{series}:{option_type}",
                stnd_iscd=None,
                expiry="20261210",
                option_type=option_type,
                strike=Decimal("350"),
                info_type="SYNTHETIC",
                contract_multiplier=Decimal("250000"),
                instrument_family="STANDARD",
                product_series=series,
            ))

    assert master.find_contract_identity("20261210", "CALL", Decimal("350")) is None
    plan = build_s4_long_straddle_entry_plan(
        option_master=master,
        run_id="A23-STAGE13-S4-ANCHOR-IDENTITY",
        expiry="20261210",
        strike=Decimal("350"),
        anchor_instrument_id="SYNTHETIC_CONTRACT:S2:A23_COMMON:CALL",
    )

    assert tuple(leg.instrument_identity.symbol for leg in plan.legs) == (
        "SYNTHETIC_CONTRACT:S2:A23_COMMON:CALL",
        "SYNTHETIC_CONTRACT:S2:A23_COMMON:PUT",
    )


def test_s4_position_source_accepts_only_exact_synthetic_call_put_straddle_pair():
    call = OptionInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S4-CALL",
        symbol="SYNTHETIC_CONTRACT:S4-CALL",
        expiry="20261210", option_type="CALL", strike=Decimal("350"),
        contract_multiplier=Decimal("250000"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    put = OptionInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S4-PUT",
        symbol="SYNTHETIC_CONTRACT:S4-PUT",
        expiry="20261210", option_type="PUT", strike=Decimal("350"),
        contract_multiplier=Decimal("250000"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    bridge = SimpleNamespace(
        position_lot_store=SimpleNamespace(open_lots=lambda: (
            _lot("run-1", "run-1-S4-GAMMA", call),
            _lot("run-1", "run-1-S4-GAMMA", put),
        )),
        pending_legs={},
        groups={},
    )
    source = ValidationOnlyS4RuntimePositionSource(
        bridge, run_id="run-1", require_straddle_pair=True,
    )

    snapshot = source.snapshot(option_instrument_id=call.instrument_id)

    assert snapshot.owned_option_quantity == 2
    assert snapshot.actual_hedge_qty == 0
    assert snapshot.pending_hedge_qty == 0
    assert snapshot.owned_option_strike == Decimal("350")
    assert snapshot.owned_option_expiry == "20261210"


def test_s4_position_source_blocks_incomplete_option_pair():
    call = OptionInstrumentIdentity(
        instrument_id="SYNTHETIC_CONTRACT:S4-CALL",
        symbol="SYNTHETIC_CONTRACT:S4-CALL",
        expiry="20261210", option_type="CALL", strike=Decimal("350"),
        contract_multiplier=Decimal("250000"), identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    bridge = SimpleNamespace(
        position_lot_store=SimpleNamespace(open_lots=lambda: (
            _lot("run-1", "run-1-S4-GAMMA", call),
        )),
        pending_legs={},
        groups={},
    )
    source = ValidationOnlyS4RuntimePositionSource(
        bridge, run_id="run-1", require_straddle_pair=True,
    )

    with pytest.raises(ValueError, match="S4_STRADDLE_PAIR_INCOMPLETE_RECONCILIATION_REQUIRED"):
        source.snapshot(option_instrument_id=call.instrument_id)


def test_s4_synthetic_straddle_greeks_sum_exact_fresh_call_put_pair():
    sources = SyntheticRuntimeSources()
    observed = datetime.fromisoformat("2026-12-23T09:01:00+09:00")
    common = dict(
        timestamp=observed.isoformat(), underlying_price=350.0,
        underlying_symbol="SYNTHETIC_KOSPI200", strike_price=350.0,
        contract_multiplier=250000.0, bid_price=9.95, ask_price=10.05,
        last_price=10.0, volume=100, expiry="20261210", validation_only=True,
        scenario_id="A23-STAGE11-S4", scenario_group_id="S4-PAIR",
        scenario_regime="SYNTHETIC", dte_trading_days=10,
    )
    call = ReferenceCanonicalMarketTick(
        **common, option_type="CALL", symbol="SYNTHETIC_CONTRACT:CALL",
        instrument_id="SYNTHETIC_CONTRACT:CALL", seq_id=1, delta=0.60, gamma=0.01,
    )
    put = ReferenceCanonicalMarketTick(
        **common, option_type="PUT", symbol="SYNTHETIC_CONTRACT:PUT",
        instrument_id="SYNTHETIC_CONTRACT:PUT", seq_id=2, delta=-0.40, gamma=0.01,
    )
    sources.prime_option_quote(call)
    sources.prime_option_quote(put)
    sources.set_tick(call)

    snapshot = sources.snapshot_s4_straddle_greeks(
        expiry="20261210", strike=Decimal("350"), observed_at=observed,
    )

    assert snapshot is not None
    assert snapshot.delta == Decimal("0.20")
    assert snapshot.gamma == Decimal("0.02")
    assert snapshot.active_iv > 0
    assert set(snapshot.instrument_ids) == {
        "SYNTHETIC_CONTRACT:CALL", "SYNTHETIC_CONTRACT:PUT",
    }


def test_s4_synthetic_straddle_greeks_fail_closed_for_stale_or_missing_leg():
    sources = SyntheticRuntimeSources()
    observed = datetime.fromisoformat("2026-12-23T09:01:00+09:00")
    common = dict(
        timestamp=observed.isoformat(), underlying_price=350.0,
        underlying_symbol="SYNTHETIC_KOSPI200", strike_price=350.0,
        contract_multiplier=250000.0, bid_price=9.95, ask_price=10.05,
        last_price=10.0, volume=100, expiry="20261210", validation_only=True,
        scenario_id="A23-STAGE11-S4", scenario_group_id="S4-PAIR",
        scenario_regime="SYNTHETIC", dte_trading_days=10,
    )
    call = ReferenceCanonicalMarketTick(
        **common, option_type="CALL", symbol="SYNTHETIC_CONTRACT:CALL",
        instrument_id="SYNTHETIC_CONTRACT:CALL", seq_id=1, delta=0.60, gamma=0.01,
    )
    sources.prime_option_quote(call)

    assert sources.snapshot_s4_straddle_greeks(
        expiry="20261210", strike=Decimal("350"), observed_at=observed,
    ) is None

    stale_sources = SyntheticRuntimeSources()
    stale_put = ReferenceCanonicalMarketTick(
        **{
            **common,
            "timestamp": "2026-12-23T09:00:40+09:00",
        },
        option_type="PUT", symbol="SYNTHETIC_CONTRACT:PUT",
        instrument_id="SYNTHETIC_CONTRACT:PUT", seq_id=2, delta=-0.40, gamma=0.01,
    )
    stale_sources.prime_option_quote(call)
    stale_sources.prime_option_quote(stale_put)
    stale_sources.set_tick(call)
    assert stale_sources.snapshot_s4_straddle_greeks(
        expiry="20261210", strike=Decimal("350"), observed_at=observed,
    ) is None

    skew_sources = SyntheticRuntimeSources()
    skew_put = ReferenceCanonicalMarketTick(
        **{
            **common,
            "timestamp": "2026-12-23T09:00:58+09:00",
        },
        option_type="PUT", symbol="SYNTHETIC_CONTRACT:PUT",
        instrument_id="SYNTHETIC_CONTRACT:PUT", seq_id=3, delta=-0.40, gamma=0.01,
    )
    skew_sources.prime_option_quote(call)
    skew_sources.prime_option_quote(skew_put)
    skew_sources.set_tick(call)
    assert skew_sources.snapshot_s4_straddle_greeks(
        expiry="20261210", strike=Decimal("350"), observed_at=observed,
    ) is None
