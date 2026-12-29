from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any


class ControlTowerHub:
    """Stable read/command facade for Control Tower and run operations."""

    def __init__(self, *, runtime_controller: Any, ui_adapter: Any,
                 strategy_hub: Any | None = None, run_context: Any | None = None,
                 run_hub: Any | None = None, virtual_test_controller: Any | None = None) -> None:
        self._runtime_controller = runtime_controller
        self._ui_adapter = ui_adapter
        self._strategy_hub = strategy_hub
        self._run_context = run_context
        self._run_hub = run_hub
        self._virtual_test_controller = virtual_test_controller

    @property
    def virtual_test_controller(self) -> Any | None:
        return self._virtual_test_controller

    def _bind_run_session(self, session: Any) -> None:
        self._runtime_controller = session.runtime_controller
        self._ui_adapter = session.ui_adapter
        self._strategy_hub = session.strategy_hub
        self._run_context = session.context
        session_tower = getattr(session, "control_tower_hub", None)
        if session_tower is not None:
            self._virtual_test_controller = session_tower.virtual_test_controller

    def _active_synthetic_virtual_test(self) -> tuple[Any, Any]:
        if self._run_hub is None or self._run_hub.active is None:
            raise RuntimeError("VIRTUAL_TEST_RUN_NOT_ACTIVE")
        session = self._run_hub.active
        context = session.context
        if str(getattr(context, "environment", "")).strip().lower() != "virtual":
            raise RuntimeError("VIRTUAL_TEST_REQUIRES_VIRTUAL_ENVIRONMENT")
        if getattr(context, "historical_store_path", None) or getattr(context, "historical_daily_store_path", None):
            raise RuntimeError("VIRTUAL_TEST_SYNTHETIC_FEED_FORBIDS_HISTORICAL_STORE")
        session_tower = getattr(session, "control_tower_hub", None)
        controller = getattr(session_tower, "virtual_test_controller", None)
        if controller is None:
            raise RuntimeError("VIRTUAL_TEST_CONTROLLER_UNAVAILABLE")
        if self._virtual_test_controller is not controller:
            self._bind_run_session(session)
        if controller.market is not session.bundle.market:
            raise RuntimeError("VIRTUAL_TEST_MARKET_RUNTIME_IDENTITY_MISMATCH")
        return session, controller

    def virtual_test_read_model(self) -> dict[str, Any]:
        session, controller = self._active_synthetic_virtual_test()
        runtime_status = session.runtime_controller.status()
        model = controller.read_model()
        return {
            **model,
            "run_id": session.context.run_id,
            "environment": "VIRTUAL",
            "runtime_state": str(getattr(runtime_status, "state", "UNKNOWN")),
            "market_data_provenance": "ASSUMED_SYNTHETIC",
            "feed_source": type(session.bundle.market).__name__ + ".generate_tick_stream",
            "feed_dataset_scope": "ONE_SYNTHETIC_SESSION_1000_TICKS_NOT_STAGE12_3_MONTH_DATASET",
            "scenario_seed": getattr(getattr(session.bundle.market, "scenario", None), "seed", None),
            "instrument_identity_source": "OPTION_MASTER",
            "execution_scope": "VIRTUAL_BROKER_ONLY",
            "selected_strategies": [
                {"strategy_id": key[0], "version": key[1]}
                for key in tuple(getattr(session.context, "strategy_keys", ()))
            ],
        }

    def virtual_test_action(
        self,
        action: str,
        *,
        scenario: str | None = None,
        reason: str | None = None,
        count: int = 1,
    ) -> dict[str, Any]:
        session, controller = self._active_synthetic_virtual_test()
        action = action.upper()
        runtime_state = str(getattr(session.runtime_controller.status(), "state", "UNKNOWN")).upper()
        if action in {"START", "RESUME", "NEXT_TICK", "ADVANCE"} and runtime_state != "RUNNING":
            raise RuntimeError("VIRTUAL_RUNTIME_NOT_RUNNING")
        state = controller.read_model()
        selected_strategy_keys = tuple(getattr(session.context, "strategy_keys", ()))
        if action in {"ARM", "START", "RESUME", "NEXT_TICK", "ADVANCE"} and len(selected_strategy_keys) != 1:
            raise RuntimeError("VIRTUAL_TEST_REQUIRES_EXACTLY_ONE_SELECTED_STRATEGY")
        if action == "ARM":
            if state.get("state") != "READY":
                raise RuntimeError("VIRTUAL_TEST_ARM_REQUIRES_READY_STATE")
            controller.arm_for_test()
        elif action == "START":
            if state.get("state") != "READY" or state.get("kill_switch") is not False:
                raise RuntimeError("VIRTUAL_TEST_START_REQUIRES_ARMED_READY_STATE")
            controller.start()
        elif action == "RESUME":
            controller.resume()
        elif action == "PAUSE":
            if state.get("state") != "RUNNING":
                raise RuntimeError("VIRTUAL_TEST_PAUSE_REQUIRES_RUNNING_STATE")
            controller.pause()
        elif action in {"NEXT_TICK", "ADVANCE"}:
            if action == "NEXT_TICK":
                count = 1
            if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 100:
                raise ValueError("VIRTUAL_TEST_ADVANCE_COUNT_MUST_BE_1_TO_100")
            advanced = 0
            last_tick = None
            for _ in range(count):
                last_tick = controller.next_tick()
                if last_tick is None:
                    break
                advanced += 1
            return {**self.virtual_test_read_model(), "advanced_ticks": advanced, "tick": last_tick}
        elif action == "KILL_SWITCH":
            controller.engage_kill_switch(reason or "UI_SYNTHETIC_FEED_HALT")
        elif action == "SET_SCENARIO":
            if not scenario:
                raise ValueError("VIRTUAL_TEST_SCENARIO_REQUIRED")
            if state.get("state") != "READY" or state.get("processed_ticks", 0) != 0:
                raise RuntimeError("VIRTUAL_TEST_SCENARIO_CHANGE_REQUIRES_NEW_RUN")
            controller.set_scenario(scenario)
        else:
            raise ValueError(f"UNSUPPORTED_VIRTUAL_TEST_ACTION:{action}")
        return self.virtual_test_read_model()

    def status(self) -> dict[str, Any]: return self._ui_adapter.get_summary()
    def environment(self, tab_id: str) -> dict[str, Any]: return self._ui_adapter.get_tab_detail(tab_id)
    def command(self, command: str) -> dict[str, Any]: return self._ui_adapter.handle_command(command)

    def attach_run_hub(self, run_hub: Any) -> None:
        self._run_hub = run_hub

    def strategy_read_model(self) -> dict[str, Any]:
        hub = self._strategy_hub
        keys = tuple(getattr(hub, "strategy_keys", ())) if hub else ()
        rows = []
        for key in keys:
            strategy_id, version = (key[0], key[1]) if isinstance(key, tuple) else (key.strategy_id, key.version)
            rows.append({
                "strategy_id": strategy_id,
                "version": version,
                "enabled": bool(hub.is_enabled(strategy_id, version)),
                "entry_enabled": bool(hub.is_entry_enabled(strategy_id, version)),
                "exit_enabled": bool(hub.is_exit_enabled(strategy_id, version)),
            })
        return {"strategies": rows}

    def strategy_control(self, strategy_id: str, version: str, *, enabled: bool | None = None,
                         entry_enabled: bool | None = None, exit_enabled: bool | None = None) -> dict[str, Any]:
        hub = self._strategy_hub
        if hub is None:
            raise RuntimeError("STRATEGY_HUB_UNAVAILABLE")
        if enabled is not None:
            hub.set_enabled(strategy_id, version, enabled)
        if entry_enabled is not None:
            hub.set_entry_enabled(strategy_id, version, entry_enabled)
        if exit_enabled is not None:
            hub.set_exit_enabled(strategy_id, version, exit_enabled)
        return next(
            row for row in self.strategy_read_model()["strategies"]
            if row["strategy_id"] == strategy_id and row["version"] == version
        )

    def run_read_model(self) -> dict[str, Any]:
        session = getattr(self._run_hub, "active", None) if self._run_hub else None
        context = getattr(session, "context", self._run_context) if session else self._run_context
        result = {"active": session is not None, "run_id": getattr(context, "run_id", None),
                  "environment": getattr(context, "environment", None), "scenario": getattr(context, "scenario", None),
                  "strategy_keys": [list(key) for key in tuple(getattr(context, "strategy_keys", ()))],
                  "historical_source": getattr(context, "historical_source", None),
                  "historical_store_path": getattr(context, "historical_store_path", None),
                  "runtime_state": getattr(self._runtime_controller.status(), "state", "STOPPED")}
        if session is not None:
            market = session.bundle.market
            tick = getattr(market, "last_tick", None)
            result["last_replay_tick"] = None if tick is None else {
                "timestamp": tick.timestamp, "seq_id": tick.seq_id, "symbol": tick.symbol, "expiry": tick.expiry,
                "strike": tick.strike_price, "option_type": tick.option_type,
                "bid": tick.bid_price, "ask": tick.ask_price, "last": tick.last_price
            }
            broker_api = getattr(session.bundle, "broker_api", None)
            if broker_api is not None:
                for name, method in (("account", "get_account_snapshot"), ("position", "get_position_snapshot"), ("margin", "get_margin_state"), ("pnl", "get_pnl_state")):
                    try:
                        value = getattr(broker_api, method)()
                        if name == "account" and hasattr(value, "balances"):
                            result[name] = {"as_of": value.as_of.isoformat() if value.as_of else None, "balances": {k: str(v) for k, v in value.balances.items()}, "freshness": str(value.freshness)}
                        else:
                            result[name] = asdict(value) if is_dataclass(value) else value
                    except Exception as exc:
                        result[name] = {"status": "UNAVAILABLE", "reason": str(exc)}
                try:
                    group_ids = broker_api.get_group_ids()
                    result["execution_reports"] = [asdict(x) if is_dataclass(x) else x for x in broker_api.get_group_reports(next(iter(group_ids), ""))] if group_ids else []
                except Exception:
                    result["execution_reports"] = []
        return result

    def scenario_read_model(self) -> dict[str, Any]:
        session = getattr(self._run_hub, "active", None) if self._run_hub else None
        market = getattr(session, "bundle", None).market if session else None
        engine = getattr(market, "scenario", None)
        return engine.state() if engine is not None else {"active_scenario": None, "available_scenarios": []}

    def create_run(self, payload: dict[str, Any]) -> dict[str, Any]:
        if self._run_hub is None: raise RuntimeError("RUN_HUB_UNAVAILABLE")
        environment = str(payload.get("environment", "virtual")).strip().lower()
        if environment != "virtual":
            raise ValueError("CONTROL_TOWER_RUN_VIRTUAL_ONLY")
        strategy_keys = tuple(tuple(x) for x in payload.get("strategy_keys", ()))
        if len(strategy_keys) != 1:
            raise ValueError("CONTROL_TOWER_RUN_REQUIRES_EXACTLY_ONE_STRATEGY")
        if self._run_hub.active is not None: self._run_hub.close()
        session = self._run_hub.start(
            run_id=str(payload.get("run_id", "")).strip(), environment=environment,
            scenario=payload.get("scenario"), historical_source=payload.get("historical_source"), historical_store_path=payload.get("historical_store_path"), historical_daily_store_path=payload.get("historical_daily_store_path"),
            strategy_keys=strategy_keys,
            initial_capital=payload.get("initial_capital"), replay_speed=payload.get("replay_speed"),
        )
        self._bind_run_session(session)
        return self.run_read_model()

    def run_action(self, action: str) -> dict[str, Any]:
        session = self._run_hub.active if self._run_hub else None
        if session is None: raise RuntimeError("RUN_NOT_ACTIVE")
        action = action.upper()
        if action == "START":
            restarted = self._run_hub.restart()
            self._bind_run_session(restarted)
            return self.run_read_model()
        if action == "STOP":
            session.runtime_controller.stop()
            return self.run_read_model()
        if action == "REPLAY":
            market = session.bundle.market
            tick = market.replay_next()
            return {**self.run_read_model(), "replay_tick": None if tick is None else {
                "timestamp": tick.timestamp, "seq_id": tick.seq_id, "symbol": tick.symbol, "expiry": tick.expiry,
                "strike": tick.strike_price, "option_type": tick.option_type,
                "bid": tick.bid_price, "ask": tick.ask_price, "last": tick.last_price
            }}
        raise ValueError(f"UNSUPPORTED_RUN_ACTION:{action}")

    @property
    def runtime_controller(self) -> Any: return self._runtime_controller
    @property
    def strategy_hub(self) -> Any | None: return self._strategy_hub
    @property
    def run_context(self) -> Any | None: return self._run_context
