import json
from dataclasses import replace
from datetime import date, datetime
from types import SimpleNamespace
from decimal import Decimal
from pathlib import Path

from core.strategy.contracts import AnalyticsStatus
from core.strategy.contracts import AnalyticsStatus
from core.strategy.definition import load_strategy_manifest
from core.strategy.standard_registry import _instantiate_strategy, build_standard_strategy_registry
from core.strategy.track8_macro_regime_monthly_strangle import (
    Track8MacroRegimeMonthlyStrangle,
    Track8State,
)
from environments.high_speed.validation_only_trading_calendar import ValidationOnlyTradingCalendar


def _strategy_with_manifest_override(tmp_path: Path, key: str, value) -> Track8MacroRegimeMonthlyStrangle:
    source = Path(__file__).resolve().parents[2] / "config" / "strategies" / "strategy-manifest.v1.json"
    manifest = json.loads(source.read_text(encoding="utf-8"))
    row = next(item for item in manifest["strategies"] if item["strategy_id"] == "track8_macro_regime_monthly_strangle")
    row["parameters"][key] = value if isinstance(value, int) else str(value)
    target = tmp_path / f"s8-{key}-manifest.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    definition = load_strategy_manifest(target).by_id()["track8_macro_regime_monthly_strangle"]
    return _instantiate_strategy(Track8MacroRegimeMonthlyStrangle, definition)


def _baseline() -> Track8MacroRegimeMonthlyStrangle:
    return build_standard_strategy_registry(
        strategy_ids={"track8_macro_regime_monthly_strangle"}
    ).get("track8_macro_regime_monthly_strangle", "2.0")


def _metric(value):
    return SimpleNamespace(status=AnalyticsStatus.AVAILABLE, value=value)


def _calendar():
    return ValidationOnlyTradingCalendar(
        scenario_id="S8-A22-RETRY-TEST",
        calendar_id="S8-A22-RETRY-CALENDAR",
        trading_days=tuple(date(2026, 11, day) for day in (3, 4, 5, 6, 9)),
    )


def _cancel_result(*, submitted_at, observed_at):
    report = type("Report", (), {
        "leg_id": "call",
        "status": "CANCELLED",
        "filled_quantity": 0,
        "remaining_quantity": 1,
        "execution_price": None,
        "execution_timestamp": observed_at,
        "submitted_at": submitted_at,
        "lifecycle_reason": "TIMEOUT_10M",
        "rejected_reason": None,
    })()
    return type("Result", (), {"group_id": "S8-A22-GROUP", "reports": (report,), "group_complete": False})()


def _retry_strategy(strategy):
    strategy.runtime_config_verified = True
    strategy.risk_limits_available = True
    strategy.retry_calendar = _calendar()
    values = {
        "options.dte": Decimal("15"),
        "market.current_regime": "NORMAL",
        "options.call_strike": Decimal("515"),
        "options.put_strike": Decimal("485"),
        "options.call_contract_multiplier": Decimal("250000"),
        "options.put_contract_multiplier": Decimal("250000"),
        "options.expiry_date": "20261119",
    }
    context = SimpleNamespace(
        analytics=SimpleNamespace(
            as_of=datetime(2026, 11, 3, 9, 0),
            get=lambda key: _metric(values.get(key)),
        ),
        input=SimpleNamespace(common=SimpleNamespace(date_str="20261103")),
    )
    signal = strategy.evaluate_entry(context)[0]
    strategy.build_execution_plan("S8-A22-GROUP", proposal=signal.execution_proposal)
    return strategy


def test_s8_higher_per_leg_stop_ratio_triggers_stop_at_higher_mark(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s8_per_leg_stop_ratio", "0.55")
    for strategy in (baseline, raised):
        strategy.state = Track8State(
            is_active=True,
            qty_call=1,
            call_strike=Decimal("510"),
            call_entry_fill_price=Decimal("2.0"),
            call_peak_mark=Decimal("1.9"),
            call_contract_multiplier=Decimal("250000"),
            call_open=True,
        )
    context = type("Context", (), {
        "analytics": type("Analytics", (), {
            "as_of": datetime(2026, 11, 3, 13, 0),
            "get": staticmethod(lambda key: type("Metric", (), {
                "status": __import__("core.strategy.contracts", fromlist=["AnalyticsStatus"]).AnalyticsStatus.AVAILABLE,
                "value": Decimal("1.05") if key == "options.track8_call_mark_price" else None,
            })()),
        })(),
    })()

    assert baseline.s8_per_leg_stop_ratio == Decimal("0.50")
    assert raised.s8_per_leg_stop_ratio == Decimal("0.55")
    assert baseline.evaluate_take_profit(context) == ()
    signals = raised.evaluate_take_profit(context)
    assert len(signals) == 1
    assert signals[0].reason == "CALL_LEG_50PCT_ENTRY_FILL_STOP"


def test_s8_higher_trailing_activation_multiple_delays_trailing_arm(tmp_path):
    baseline = _baseline()
    raised = _strategy_with_manifest_override(tmp_path, "s8_trailing_activation_multiple", "2.1")
    for strategy in (baseline, raised):
        strategy.state = Track8State(
            is_active=True,
            qty_call=1,
            call_strike=Decimal("510"),
            call_entry_fill_price=Decimal("100"),
            call_peak_mark=Decimal("205"),
            call_contract_multiplier=Decimal("250000"),
            call_open=True,
        )
    context = type("Context", (), {
        "analytics": type("Analytics", (), {
            "as_of": datetime(2026, 11, 3, 13, 0),
            "get": staticmethod(lambda key: type("Metric", (), {
                "status": __import__("core.strategy.contracts", fromlist=["AnalyticsStatus"]).AnalyticsStatus.AVAILABLE,
                "value": Decimal("180") if key == "options.track8_call_mark_price" else None,
            })()),
        })(),
    })()

    assert baseline.s8_trailing_activation_multiple == Decimal("2.0")
    assert raised.s8_trailing_activation_multiple == Decimal("2.1")
    assert len(baseline.evaluate_take_profit(context)) == 1
    assert raised.evaluate_take_profit(context) == ()


def test_s8_higher_retry_limit_allows_one_more_retry(tmp_path):
    baseline = _retry_strategy(_baseline())
    raised = _retry_strategy(_strategy_with_manifest_override(tmp_path, "s8_retry_limit", 4))
    for strategy in (baseline, raised):
        strategy.state = replace(strategy.state, call_retry_count=3)
        strategy.on_execution_result(
            "MONTHLY_STRANGLE_ENTRY_CALL",
            _cancel_result(
                submitted_at=datetime(2026, 11, 3, 9, 0),
                observed_at=datetime(2026, 11, 3, 9, 10),
            ),
        )

    assert baseline.s8_retry_limit == 3
    assert baseline.state.entry_stage == "BLOCKED"
    assert baseline.state.entry_block_reason == "TRACK8_CALL_RETRY_LIMIT_REACHED"
    assert raised.s8_retry_limit == 4
    assert raised.state.entry_stage == "RETRY_WAIT"


def test_s8_higher_retry_confirmation_timeout_delays_retry_eligibility(tmp_path):
    baseline = _retry_strategy(_baseline())
    raised = _retry_strategy(_strategy_with_manifest_override(tmp_path, "s8_retry_confirmation_timeout", 660))
    for strategy in (baseline, raised):
        strategy.on_execution_result(
            "MONTHLY_STRANGLE_ENTRY_CALL",
            _cancel_result(
                submitted_at=datetime(2026, 11, 3, 9, 0),
                observed_at=datetime(2026, 11, 3, 9, 10, 30),
            ),
        )

    assert baseline.s8_retry_confirmation_timeout == 600
    assert baseline.state.entry_stage == "RETRY_WAIT"
    assert raised.s8_retry_confirmation_timeout == 660
    assert raised.state.entry_stage == "BLOCKED"
    assert raised.state.entry_block_reason == "TRACK8_TIMEOUT_BEFORE_10M_CONFIRMATION"
