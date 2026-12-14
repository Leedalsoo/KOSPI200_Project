from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
from types import SimpleNamespace

from contracts.analytics import AnalyticsStatus
from core.strategy.standard_registry import build_standard_strategy_registry
from core.strategy.track6_daily_tail_insurance import (
    Track6DailyTailInsurance, Track6ExecutionInput, Track6OptionMark, Track6State,
)

KST = timezone(timedelta(hours=9))
PUT_ID = "SYNTHETIC_CONTRACT:A21-S6-PUT"
CALL_ID = "SYNTHETIC_CONTRACT:A21-S6-CALL"


def _mark(instrument_id: str, option_type: str, strike: str, bid: str, as_of: datetime) -> Track6OptionMark:
    return Track6OptionMark(
        instrument_id=instrument_id, option_type=option_type, strike=Decimal(strike),
        expiry="20261212", bid_price=Decimal(bid), ask_price=Decimal(bid) + Decimal("0.02"),
        last_price=Decimal(bid) + Decimal("0.01"), as_of=as_of,
        source="SYNTHETIC:A21_SENSITIVITY_TEST", evidence_sha256="a" * 64,
    )


def _context(as_of: datetime, marks: tuple[Track6OptionMark, ...]):
    payload = Track6ExecutionInput(
        strategy_id="track6_daily_tail_insurance", date_str="20261212",
        time_str=as_of.strftime("%H:%M:%S"), listed_put_strike=Decimal("487.5"),
        listed_call_strike=Decimal("512.5"), contract_multiplier=Decimal("250000"),
        listed_put_instrument_id=PUT_ID, listed_call_instrument_id=CALL_ID,
        expiry="20261212", option_marks=marks,
    )
    return SimpleNamespace(analytics=SimpleNamespace(as_of=as_of), input=SimpleNamespace(payload=payload))


def _active_strategy(strategy=None, **kwargs) -> Track6DailyTailInsurance:
    if strategy is None:
        strategy = Track6DailyTailInsurance(runtime_config_verified=True, risk_limits_available=True, **kwargs)
    strategy.state = Track6State(
        is_active=True, bought_date="20261212", long_put_strike=Decimal("487.5"),
        long_call_strike=Decimal("512.5"), put_instrument_id=PUT_ID,
        call_instrument_id=CALL_ID, put_entry_fill_price=Decimal("1.0"),
        call_entry_fill_price=Decimal("1.0"), put_open=True, call_open=False,
    )
    return strategy


def _strategy_from_manifest_copy(tmp_path: Path, parameter: str, value: str) -> Track6DailyTailInsurance:
    source = Path(__file__).resolve().parents[2] / "config" / "strategies" / "strategy-manifest.v1.json"
    manifest = json.loads(source.read_text(encoding="utf-8"))
    row = next(item for item in manifest["strategies"] if item["strategy_id"] == "track6_daily_tail_insurance")
    row["parameters"][parameter] = value
    target = tmp_path / f"manifest-{parameter}.json"
    target.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    registry = build_standard_strategy_registry(config_path=target, strategy_ids={"track6_daily_tail_insurance"})
    return registry.get("track6_daily_tail_insurance", "1.0")


def test_s6_parameter_defaults_match_existing_literals_exactly():
    strategy = Track6DailyTailInsurance()
    assert strategy.s6_take_profit_activation_multiple == Decimal("2.0")
    assert strategy.s6_trailing_retain_ratio == Decimal("0.90")


def test_s6_higher_take_profit_activation_multiple_delays_trailing_activation(tmp_path):
    as_of = datetime(2026, 12, 12, 10, 0, tzinfo=KST)
    marks = (_mark(PUT_ID, "PUT", "487.5", "2.25", as_of),)
    baseline = _active_strategy()
    configured = _active_strategy(_strategy_from_manifest_copy(tmp_path, "s6_take_profit_activation_multiple", "2.5"))

    baseline.evaluate_take_profit(_context(as_of, marks))
    configured.evaluate_take_profit(_context(as_of, marks))

    assert baseline.state.put_trailing_active is True
    assert configured.state.put_trailing_active is False


def test_s6_higher_trailing_retain_ratio_triggers_close_at_a_smaller_pullback(tmp_path):
    as_of = datetime(2026, 12, 12, 10, 1, tzinfo=KST)
    marks = (_mark(PUT_ID, "PUT", "487.5", "2.35", as_of),)
    baseline = _active_strategy()
    configured = _active_strategy(_strategy_from_manifest_copy(tmp_path, "s6_trailing_retain_ratio", "0.95"))
    for strategy in (baseline, configured):
        strategy.state = Track6State(
            is_active=True, bought_date="20261212", long_put_strike=Decimal("487.5"),
            long_call_strike=Decimal("512.5"), put_instrument_id=PUT_ID,
            call_instrument_id=CALL_ID, put_entry_fill_price=Decimal("1.0"),
            call_entry_fill_price=Decimal("1.0"), put_high_watermark=Decimal("2.5"),
            put_trailing_active=True, put_open=True,
        )

    baseline_signals = baseline.evaluate_take_profit(_context(as_of, marks))
    configured_signals = configured.evaluate_take_profit(_context(as_of, marks))

    assert baseline_signals == ()
    assert len(configured_signals) == 1
    assert configured_signals[0].execution_proposal.tag_id == "DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT"


def test_s6_standard_registry_reads_existing_parameter_defaults_and_new_rule_values():
    registry = build_standard_strategy_registry(strategy_ids={"track6_daily_tail_insurance"})
    strategy = registry.get("track6_daily_tail_insurance", "1.0")

    assert strategy.insurance_qty == 1
    assert strategy.s6_take_profit_activation_multiple == Decimal("2.0")
    assert strategy.s6_trailing_retain_ratio == Decimal("0.90")


def test_s6_higher_insurance_qty_increases_entry_proposal_quantity(tmp_path):
    as_of = datetime(2026, 12, 12, 10, 0, tzinfo=KST)
    marks = (
        _mark(PUT_ID, "PUT", "487.5", "1.00", as_of),
        _mark(CALL_ID, "CALL", "512.5", "1.00", as_of),
    )
    payload = Track6ExecutionInput(
        strategy_id="track6_daily_tail_insurance", date_str="20261212",
        time_str="10:00:00", listed_put_strike=Decimal("487.5"),
        listed_call_strike=Decimal("512.5"), contract_multiplier=Decimal("250000"),
        listed_put_instrument_id=PUT_ID, listed_call_instrument_id=CALL_ID,
        expiry="20261212", option_marks=marks,
    )
    values = {
        "price.last": Decimal("500"),
        "volatility.active": Decimal("30"),
        "volatility.base": Decimal("20"),
    }
    analytics = SimpleNamespace(
        as_of=as_of,
        get=lambda key: SimpleNamespace(
            status=AnalyticsStatus.AVAILABLE, value=values.get(key),
        ),
    )
    context = SimpleNamespace(analytics=analytics, input=SimpleNamespace(payload=payload))

    baseline = _strategy_from_manifest_copy(tmp_path, "insurance_qty", "1")
    configured = _strategy_from_manifest_copy(tmp_path, "insurance_qty", "2")
    for strategy in (baseline, configured):
        strategy.runtime_config_verified = True
        strategy.risk_limits_available = True

    baseline_signals = baseline.evaluate_buy(context)
    configured_signals = configured.evaluate_buy(context)

    assert len(baseline_signals) == len(configured_signals) == 1
    assert baseline_signals[0].execution_proposal.proposed_quantity == 1
    assert configured_signals[0].execution_proposal.proposed_quantity == 2
    assert configured_signals[0].execution_proposal.proposed_quantity > baseline_signals[0].execution_proposal.proposed_quantity
