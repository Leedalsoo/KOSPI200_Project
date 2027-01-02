from types import SimpleNamespace

from application.composition.runtime_strategy_to_decision_adapter import RuntimeStrategyToDecisionAdapter
from application.composition.execution_multi_leg_resolver_registry import NoExecutionPlanRequired
from core.decision.decision_arbiter import ArbitrationResult, DecisionArbiter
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


def test_no_execution_plan_required_is_skipped_not_downgraded_to_single_order(monkeypatch):
    canonical = SimpleNamespace(signal_id="signal-1", track_id="Strategy_3_StatArb")
    monkeypatch.setattr(
        "application.composition.runtime_strategy_to_decision_adapter.signal_to_canonical",
        lambda *args, **kwargs: canonical,
    )

    class AllowAllArbiter:
        def arbitrate(self, signals, account):
            return ArbitrationResult(list(signals), [], [])

    evaluation = SimpleNamespace(
        result=SimpleNamespace(kind=SignalKind.EXECUTION, execution_proposal=object(), direction="SELL"),
        context=SimpleNamespace(strategy_id="Strategy_3_StatArb"),
        runtime_context=SimpleNamespace(signal_id=lambda track_id: "signal-1"),
    )
    result = RuntimeStrategyToDecisionAdapter(AllowAllArbiter()).arbitrate(
        (evaluation,),
        price=100.0,
        timestamp="2026-12-30T09:00:00+09:00",
        account=SimpleNamespace(),
        multi_leg_plan_resolver=lambda *_: NoExecutionPlanRequired("TRACK3_CLOSE_WITHOUT_OPEN_LOTS"),
    )

    assert result.canonical_signals == (canonical,)
    assert result.execution_plans == ()
    assert result.multi_leg_decisions == ()
