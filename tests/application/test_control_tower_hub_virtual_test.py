from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from application.control_tower_hub import ControlTowerHub
from interfaces.control_tower.virtual_test_controller import VirtualTestController


@dataclass(frozen=True)
class _Tick:
    timestamp: str
    symbol: str
    expiry: str
    strike_price: float
    option_type: str
    bid_price: float
    ask_price: float
    last_price: float
    contract_multiplier: int
    seq_id: int


class _Scenario:
    def __init__(self):
        self.name = "CALM"
        self.seed = 42

    def state(self):
        return {"active_scenario": self.name, "available_scenarios": ["CALM", "STRESS"]}

    def set_scenario(self, name):
        if name not in {"CALM", "STRESS"}:
            raise ValueError("UNKNOWN_SCENARIO")
        self.name = name


class _Market:
    def __init__(self, *, option_master=None, scenario_config_path=None):
        self.option_master = option_master
        self.scenario = _Scenario()
        self.last_tick = None

    def generate_tick_stream(self, *, total_days, ticks_per_day):
        assert total_days == 1 and ticks_per_day == 1000
        for seq in range(1, 1001):
            tick = _Tick(
                timestamp=f"2026-01-02T09:{seq // 60:02d}:{seq % 60:02d}",
                symbol="KOSPI200", expiry="20260312", strike_price=350.0,
                option_type="CALL", bid_price=1.0, ask_price=1.1,
                last_price=1.05, contract_multiplier=250000, seq_id=seq,
            )
            self.last_tick = tick
            yield tick


class _RuntimeController:
    def __init__(self, state="RUNNING"):
        self.state = state

    def status(self):
        return SimpleNamespace(state=self.state)

    def stop(self):
        self.state = "STOPPED"


class _RunHub:
    def __init__(self, session=None):
        self.active = session
        self.started_payload = None
        self.restarted = None

    def start(self, **kwargs):
        self.started_payload = kwargs
        self.active = self.restarted
        return self.active

    def restart(self):
        self.active = self.restarted
        return self.active

    def close(self):
        self.active = None


def _session(*, strategy_keys=(("S2", "1.0"),), historical_store_path=None, environment="virtual", runtime_state="RUNNING"):
    market = _Market()
    runtime = _RuntimeController(runtime_state)
    controller = VirtualTestController(market=market, tick_handler=lambda tick: {"processed_seq": tick.seq_id})
    context = SimpleNamespace(
        run_id="UI-SYNTHETIC-001", environment=environment, scenario="CALM",
        historical_store_path=historical_store_path, historical_daily_store_path=None,
        strategy_keys=tuple(strategy_keys),
    )
    tower = SimpleNamespace(virtual_test_controller=controller)
    bundle = SimpleNamespace(market=market, broker_api=None)
    return SimpleNamespace(
        context=context, runtime_controller=runtime, ui_adapter=object(),
        strategy_hub=object(), control_tower_hub=tower, bundle=bundle,
    ), controller, runtime


def _hub(session):
    run_hub = _RunHub(session)
    controller = session.control_tower_hub.virtual_test_controller
    return ControlTowerHub(
        runtime_controller=session.runtime_controller,
        ui_adapter=session.ui_adapter,
        strategy_hub=session.strategy_hub,
        run_context=session.context,
        run_hub=run_hub,
        virtual_test_controller=controller,
    )


def test_virtual_test_feed_steps_synthetic_ticks_through_runtime_handler():
    session, _controller, _runtime = _session()
    hub = _hub(session)
    model = hub.virtual_test_read_model()
    assert model["market_data_provenance"] == "ASSUMED_SYNTHETIC"
    assert model["instrument_identity_source"] == "OPTION_MASTER"
    assert model["execution_scope"] == "VIRTUAL_BROKER_ONLY"
    assert model["feed_dataset_scope"] == "ONE_SYNTHETIC_SESSION_1000_TICKS_NOT_STAGE12_3_MONTH_DATASET"
    assert model["scenario_seed"] == 42
    assert model["selected_strategies"] == [{"strategy_id": "S2", "version": "1.0"}]

    assert hub.virtual_test_action("ARM")["kill_switch"] is False
    assert hub.virtual_test_action("START")["state"] == "RUNNING"
    advanced = hub.virtual_test_action("ADVANCE", count=3)
    assert advanced["advanced_ticks"] == 3
    assert advanced["processed_ticks"] == 3
    assert advanced["last_tick"]["seq_id"] == 3
    assert advanced["runtime_result"] == {"processed_seq": 3}


def test_virtual_test_pause_resume_and_halt_feed_are_separate_from_runtime_kill_switch():
    session, controller, runtime = _session()
    hub = _hub(session)
    hub.virtual_test_action("ARM")
    hub.virtual_test_action("START")
    assert hub.virtual_test_action("PAUSE")["state"] == "PAUSED"
    assert hub.virtual_test_action("RESUME")["state"] == "RUNNING"
    halted = hub.virtual_test_action("KILL_SWITCH", reason="TEST_HALT")
    assert halted["state"] == "HALTED"
    assert halted["kill_switch"] is True
    assert runtime.state == "RUNNING"
    with pytest.raises(RuntimeError, match="VIRTUAL_TEST_KILL_SWITCH_ENGAGED"):
        controller.next_tick()


def test_virtual_test_requires_one_strategy_and_running_virtual_runtime():
    session, _controller, runtime = _session(strategy_keys=())
    hub = _hub(session)
    with pytest.raises(RuntimeError, match="EXACTLY_ONE_SELECTED_STRATEGY"):
        hub.virtual_test_action("ARM")

    session2, _controller2, runtime2 = _session(runtime_state="STOPPED")
    hub2 = _hub(session2)
    hub2.virtual_test_action("ARM")
    with pytest.raises(RuntimeError, match="VIRTUAL_RUNTIME_NOT_RUNNING"):
        hub2.virtual_test_action("START")


def test_virtual_test_rejects_historical_store_and_non_virtual_sessions():
    session, _controller, _runtime = _session(historical_store_path="D:/historical/store.jsonl")
    hub = _hub(session)
    with pytest.raises(RuntimeError, match="FORBIDS_HISTORICAL_STORE"):
        hub.virtual_test_read_model()

    session2, _controller2, _runtime2 = _session(environment="paper")
    with pytest.raises(RuntimeError, match="REQUIRES_VIRTUAL_ENVIRONMENT"):
        _hub(session2).virtual_test_read_model()


def test_virtual_test_advance_count_and_scenario_change_are_fail_closed():
    session, _controller, _runtime = _session()
    hub = _hub(session)
    with pytest.raises(ValueError, match="1_TO_100"):
        hub.virtual_test_action("ADVANCE", count=101)
    hub.virtual_test_action("SET_SCENARIO", scenario="STRESS")
    assert hub.virtual_test_read_model()["scenario"] == "STRESS"
    hub.virtual_test_action("ARM")
    hub.virtual_test_action("START")
    hub.virtual_test_action("NEXT_TICK")
    with pytest.raises(RuntimeError, match="SCENARIO_CHANGE_REQUIRES_NEW_RUN"):
        hub.virtual_test_action("SET_SCENARIO", scenario="CALM")


def test_create_run_rebinds_runtime_and_virtual_test_controller():
    old_session, _old_controller, _old_runtime = _session()
    new_session, new_controller, _new_runtime = _session(strategy_keys=(("S4", "1.0"),))
    run_hub = _RunHub(old_session)
    run_hub.restarted = new_session
    hub = ControlTowerHub(
        runtime_controller=old_session.runtime_controller,
        ui_adapter=old_session.ui_adapter,
        strategy_hub=old_session.strategy_hub,
        run_context=old_session.context,
        run_hub=run_hub,
        virtual_test_controller=old_session.control_tower_hub.virtual_test_controller,
    )
    hub.create_run({"run_id": "NEW-RUN", "environment": "virtual", "strategy_keys": [["S4", "1.0"]]})
    assert hub.virtual_test_controller is new_controller
    assert hub.virtual_test_read_model()["selected_strategies"] == [{"strategy_id": "S4", "version": "1.0"}]


def test_run_restart_rebinds_virtual_test_controller():
    old_session, _old_controller, _old_runtime = _session()
    new_session, new_controller, _new_runtime = _session(strategy_keys=(("S4", "1.0"),))
    run_hub = _RunHub(old_session)
    run_hub.restarted = new_session
    hub = ControlTowerHub(
        runtime_controller=old_session.runtime_controller,
        ui_adapter=old_session.ui_adapter,
        strategy_hub=old_session.strategy_hub,
        run_context=old_session.context,
        run_hub=run_hub,
        virtual_test_controller=old_session.control_tower_hub.virtual_test_controller,
    )
    hub.run_action("START")
    assert hub.virtual_test_controller is new_controller
    assert hub.virtual_test_read_model()["selected_strategies"] == [{"strategy_id": "S4", "version": "1.0"}]


def test_create_run_rejects_multi_strategy_and_non_virtual_requests():
    session, _controller, _runtime = _session()
    run_hub = _RunHub(None)
    run_hub.restarted = session
    hub = ControlTowerHub(
        runtime_controller=session.runtime_controller, ui_adapter=session.ui_adapter,
        strategy_hub=session.strategy_hub, run_context=session.context,
        run_hub=run_hub, virtual_test_controller=session.control_tower_hub.virtual_test_controller,
    )
    with pytest.raises(ValueError, match="EXACTLY_ONE_STRATEGY"):
        hub.create_run({"run_id": "MULTI", "environment": "virtual", "strategy_keys": [["S2", "1.0"], ["S4", "1.0"]]})
    with pytest.raises(ValueError, match="VIRTUAL_ONLY"):
        hub.create_run({"run_id": "PAPER", "environment": "paper", "strategy_keys": [["S2", "1.0"]]})
