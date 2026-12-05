from types import SimpleNamespace

import application.composition.validation_only_dynamic_risk_gate_adapter as adapter_module
from application.composition.validation_only_dynamic_risk_gate_adapter import (
    build_a12_validation_dynamic_risk_gate_adapter,
)
from environments.high_speed.validation_only_dynamic_risk_state_store import (
    PersistedAccountRiskState,
    SqliteValidationOnlyAccountRiskStateStore,
)


def test_a12_adapter_persists_new_peak_equity_before_future_drawdown_check(tmp_path, monkeypatch):
    path = tmp_path / "risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(
        PersistedAccountRiskState(
            period_day="2026-12-06",
            period_week="2026-W49",
            daily_realized_loss_krw=0,
            weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000,
            drawdown_stop_latched=False,
            stop_reason=None,
        )
    )
    monkeypatch.setattr(adapter_module, "evaluate_dynamic_risk", lambda **kwargs: object())
    adapter = build_a12_validation_dynamic_risk_gate_adapter(risk_state_store=store)
    account = SimpleNamespace(
        equity_krw=120_000_000,
        peak_equity_krw=100_000_000,
        daily_realized_loss_krw=0,
        weekly_realized_loss_krw=0,
    )
    adapter.input_provider = lambda command, account_input, positions: {"account": account}

    adapter.evaluate(SimpleNamespace(track_id="track6_daily_tail_insurance"), object(), object())

    persisted = store.load()
    assert persisted is not None
    assert persisted.peak_equity_krw == 120_000_000

    # A 10% fall from the newly persisted high-water mark must latch the stop.
    account.peak_equity_krw = 120_000_000
    account.equity_krw = 108_000_000
    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"), object(), object()
    )
    assert result.verdict == "VALIDATION_ONLY_STOP_LATCHED"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False

def test_a12_adapter_fails_closed_when_concurrent_writer_advances_peak_equity(tmp_path, monkeypatch):
    path = tmp_path / "risk-state.sqlite3"
    store = SqliteValidationOnlyAccountRiskStateStore(path)
    store.save(
        PersistedAccountRiskState(
            period_day="2026-12-06",
            period_week="2026-W49",
            daily_realized_loss_krw=0,
            weekly_realized_loss_krw=0,
            peak_equity_krw=100_000_000,
            drawdown_stop_latched=False,
            stop_reason=None,
        )
    )
    original_save = store.save
    raced = False

    def concurrent_writer_then_stale_save(state):
        nonlocal raced
        if not raced and state.peak_equity_krw == 120_000_000:
            raced = True
            original_save(
                PersistedAccountRiskState(
                    period_day=state.period_day,
                    period_week=state.period_week,
                    daily_realized_loss_krw=state.daily_realized_loss_krw,
                    weekly_realized_loss_krw=state.weekly_realized_loss_krw,
                    peak_equity_krw=130_000_000,
                    drawdown_stop_latched=False,
                    stop_reason=None,
                )
            )
        return original_save(state)

    monkeypatch.setattr(store, "save", concurrent_writer_then_stale_save)
    adapter = build_a12_validation_dynamic_risk_gate_adapter(risk_state_store=store)
    account = SimpleNamespace(
        equity_krw=120_000_000,
        peak_equity_krw=100_000_000,
        daily_realized_loss_krw=0,
        weekly_realized_loss_krw=0,
    )
    adapter.input_provider = lambda command, account_input, positions: {"account": account}

    result = adapter.evaluate(
        SimpleNamespace(track_id="track6_daily_tail_insurance"), object(), object()
    )

    assert result.verdict == "VALIDATION_ONLY_RISK_STATE_CONFLICT"
    assert result.computed_contracts == 0
    assert result.order_submission_enabled is False
    persisted = store.load()
    assert persisted is not None
    assert persisted.peak_equity_krw == 130_000_000
