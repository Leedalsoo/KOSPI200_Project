from dataclasses import dataclass
from types import SimpleNamespace

from application.option_program_read_model import OptionProgramReadModel


@dataclass(frozen=True)
class StrategyStatus:
    strategy_id: str
    runtime_failures: int = 0
    unavailable: int = 0
    reaction_signals: int = 0
    approved: int = 0
    routed: int = 0
    filled_quantity: int = 0


class StrategyHub:
    strategy_keys = (("S1", "1.0"), ("S2", "1.0"))

    def is_enabled(self, strategy_id, version):
        return True


class RuntimeHub:
    def __init__(self, statuses=()):
        self.last_strategy_status = tuple(statuses)



def _read_model(statuses=()):
    return OptionProgramReadModel(
        runtime_controller=object(),
        runtime_hub=RuntimeHub(statuses),
        strategy_hub=StrategyHub(),
        bundle=SimpleNamespace(option_master=None),
        context=SimpleNamespace(historical_source=None),
    )


def test_strategy_status_is_not_run_when_runtime_has_no_observation():
    rows = _read_model()._strategy_rows()

    assert len(rows) == 2
    assert all(row["status"] is None for row in rows)
    assert all(row["observation_state"] == "NOT RUN" for row in rows)
    assert all(row["runtime_input_status"] == "NOT RUN" for row in rows)
    assert all(row["signal_status"] == "NOT RUN" for row in rows)


def test_zero_signal_is_reported_only_after_an_actual_runtime_status_exists():
    rows = _read_model((StrategyStatus("S1"),))._strategy_rows()
    by_id = {row["strategy_id"]: row for row in rows}

    assert by_id["S1"]["observation_state"] == "NO_SIGNAL_OBSERVED"
    assert by_id["S1"]["runtime_input_status"] == "AVAILABLE"
    assert by_id["S1"]["signal_status"] == "NO_SIGNAL_OBSERVED"
    assert by_id["S2"]["observation_state"] == "NOT RUN"
