from types import SimpleNamespace

from application.composition.runtime_strategy_to_decision_adapter import RuntimeStrategyToDecisionAdapter
from core.decision.decision_arbiter import DecisionArbiter
from core.strategy.contracts import SignalKind


def test_non_execution_signal_is_retained_for_evidence_but_not_arbitrated():
    evaluation = SimpleNamespace(
        result=SimpleNamespace(kind=SignalKind.NON_EXECUTION),
        context=SimpleNamespace(strategy_id='TRACK1_TAIL_DEFENSE'),
    )
    result = RuntimeStrategyToDecisionAdapter(DecisionArbiter()).arbitrate(
        (evaluation,), price=100.0, timestamp='2026-12-30T09:00:00+09:00', account=SimpleNamespace(),
    )

    assert result.canonical_signals == ()
    assert result.execution_plans == ()
    assert result.non_execution_evaluations == (evaluation,)
