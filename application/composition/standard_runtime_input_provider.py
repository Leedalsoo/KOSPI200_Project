"""Materialize nine Strategy inputs without synthetic/default runtime values.

A strategy receives a typed payload only when every required source for that
payload is available. Missing authoritative data is represented explicitly by
UnavailableStrategyPayload and never by a numeric/boolean placeholder.
"""
from __future__ import annotations
from dataclasses import replace
from contracts.trading_date import format_trading_date

from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import re
from typing import Any

from application.composition.virtual_runtime_data_provider import VirtualRuntimeDataProvider
from application.composition.common_runtime_input_assembler import CommonRuntimeInputAssembler
from core.domain.market_models import MarketState
from core.strategy.contracts import StrategyContext, StrategyInput, UnavailableStrategyPayload
from application.composition.track1_runtime_input_provider import Track1RuntimeInputProvider
from application.composition.track3_runtime_input_provider import Track3RuntimeInputProvider
from core.strategy.track4_gamma_scalping import Track4MarketInput
from core.strategy.track5_gap_divergence import Track5ExecutionInput
from core.strategy.track6_daily_tail_insurance import Track6ExecutionInput, Track6OptionMark
from core.strategy.track6_order_lifecycle import Track6RankCandidate
from core.strategy.track7_volatility_skew_weekly_insurance import Track7ExecutionInput
from application.composition.track7_option_contract_source import Track7OptionContractSource
from contracts.analytics import AnalyticsStatus
from contracts.risk_guard import RiskGuardStatusSource
from core.sensor.market_condition_sensor import MarketConditionSensor
from application.composition.track9_analytics_provider import build_track9_analytics_snapshot
from core.strategy.track9_independent_policy import select_nearest_expiry_atm_pair
from application.composition.track9_option_contract_source import Track9OptionContractSource
from contracts.option_expiry_source import OptionExpirySource
from contracts.option_orderbook_source import OptionOrderBookSource
from contracts.volume_profile_source import VolumeProfileSource
from contracts.basis_source import BasisSource
from contracts.track2_market_metrics_source import Track2MarketMetricsSource
from contracts.track2_option_iv_source import Track2OptionIVSource
from contracts.track4_kis_greeks_provider import Track4KisGreeksProvider
from contracts.track9_iv_event_materializer import Track9IVEventMaterializer, Track9ATMIVSource
from contracts.track9_fee_ledger import Track9FeeLedger
from contracts.track9_margin_read_model import Track9MarginReadModel
from contracts.track9_authoritative_sources import Track9PositionExecutionReadModel, Track9EventSource, Track9EventRiskSource
from contracts.kis_kospi200_daily_source import KOSPI200DailySource
from contracts.track6_volatility_source import Track6VolatilitySource
from contracts.types import OptionInstrumentIdentity
from application.composition.track6_option_contract_source import Track6OptionContractSource
from application.composition.track5_option_contract_source import Track5OptionContractSource
from application.composition.track8_option_contract_source import Track8OptionContractSource
from application.composition.track2_analytics_provider import build_track2_analytics_snapshot
from application.composition.track4_analytics_provider import build_track4_analytics_snapshot
from application.composition.track5_analytics_provider import build_track5_analytics_snapshot

def _track5_common_input(common, underlying_price):
    if common is None:
        return None
    current_price = Decimal(str(underlying_price)) if underlying_price is not None else None
    return replace(common, current_price=current_price)
from application.composition.track6_analytics_provider import build_track6_analytics_snapshot
from application.composition.track7_analytics_provider import build_track7_analytics_snapshot
from application.composition.track8_analytics_provider import build_track8_analytics_snapshot


class StandardRuntimeInputProvider:
    """Build standard inputs from observable VMS/VSSF sources only."""

    def __init__(self, market: Any, *, track9_fee_ledger: Track9FeeLedger | None = None, track9_margin_read_model: Track9MarginReadModel | None = None, track9_position_execution_source: Track9PositionExecutionReadModel | None = None, track9_event_source: Track9EventSource | None = None, track9_event_risk_source: Track9EventRiskSource | None = None, run_id: str | None = None, track7_order_timeout_source: Any | None = None, track7_support_resistance_source: Any | None = None, option_expiry_source: OptionExpirySource | None = None, trading_calendar: Any | None = None, option_master: Any | None = None, option_orderbook_source: OptionOrderBookSource | None = None, track5_option_orderbook_source: OptionOrderBookSource | None = None, track9_iv_event_materializer: Track9IVEventMaterializer | None = None, track9_atm_iv_source: Track9ATMIVSource | None = None, volume_profile_source: VolumeProfileSource | None = None, basis_source: BasisSource | None = None, track2_metrics_source: Track2MarketMetricsSource | None = None, track2_option_iv_source: Track2OptionIVSource | None = None, track2_option_iv_max_age_seconds: int | None = None, track2_option_iv_max_pair_skew_seconds: int | None = None, track3_runtime_input_source: Any | None = None, track6_option_contract_source: Track6OptionContractSource | None = None, track6_option_mark_max_age_seconds: int | None = None, track7_option_contract_source: Track7OptionContractSource | None = None, track8_option_contract_source: Track8OptionContractSource | None = None, track9_option_contract_source: Track9OptionContractSource | None = None, risk_guard_status_source: RiskGuardStatusSource | None = None, track4_greeks_provider: Track4KisGreeksProvider | None = None, track4_position_source: Any | None = None, track4_max_hedge_qty: int | None = None, track4_option_entry_enabled: bool = False, track4_option_entry_base_vol: Decimal | None = None, track4_validation_only_straddle_greeks_provider: Any | None = None, kospi200_daily_source: KOSPI200DailySource | None = None, track6_volatility_source: Track6VolatilitySource | None = None, track1_fence_type_source: Any | None = None, track1_position_lot_store: Any | None = None, track1_option_delta_source: Any | None = None, validation_only_track1_input_adapter: Any | None = None, strategy_keys: tuple[str, ...] | None = None, validation_only_s8_runtime_adapter: Any | None = None, validation_only_s9_runtime_adapter: Any | None = None, track9_position_lot_store: Any | None = None, track6_first_rank: int | None = None, validation_only_portfolio_mode: bool = False) -> None:
        self.risk_guard_status_source = risk_guard_status_source
        self.strategy_keys = frozenset(strategy_keys or ())
        self.market_condition_sensor = MarketConditionSensor()
        self.track9_fee_ledger = track9_fee_ledger
        self.track9_margin_read_model = track9_margin_read_model
        self.track9_position_execution_source = track9_position_execution_source
        self.track9_event_source = track9_event_source
        self.track9_event_risk_source = track9_event_risk_source
        self.run_id = run_id
        self.track9_margin_ratio = None
        self.common_runtime_assembler = CommonRuntimeInputAssembler(
            fee_ledger=track9_fee_ledger, run_id=run_id
        )
        self.track7_order_timeout_source = track7_order_timeout_source
        self.track7_support_resistance_source = track7_support_resistance_source
        self.track6_option_contract_source = track6_option_contract_source
        self.track6_option_mark_max_age_seconds = track6_option_mark_max_age_seconds
        self.track6_first_rank = track6_first_rank
        self.track5_option_contract_source = Track5OptionContractSource(option_master, track5_option_orderbook_source if track5_option_orderbook_source is not None else option_orderbook_source) if option_master is not None else None
        self.track7_option_contract_source = track7_option_contract_source
        self.track8_option_contract_source = track8_option_contract_source
        self.validation_only_s8_runtime_adapter = validation_only_s8_runtime_adapter
        self.validation_only_s9_runtime_adapter = validation_only_s9_runtime_adapter
        self.validation_only_s5_policy_approved = False
        self.track9_position_lot_store = track9_position_lot_store
        self.validation_only_portfolio_mode = bool(validation_only_portfolio_mode)
        self.track4_position_source = track4_position_source
        self.track4_max_hedge_qty = track4_max_hedge_qty
        self.track4_option_entry_enabled = bool(track4_option_entry_enabled)
        self.track4_option_entry_base_vol = (Decimal(str(track4_option_entry_base_vol)) if track4_option_entry_base_vol is not None else None)
        self.track4_validation_only_straddle_greeks_provider = track4_validation_only_straddle_greeks_provider
        self.option_master = option_master
        self.track9_option_contract_source = track9_option_contract_source
        self.option_orderbook_source = option_orderbook_source
        self.data = VirtualRuntimeDataProvider(
            market, option_expiry_source=option_expiry_source, track7_order_timeout_source=track7_order_timeout_source, track7_support_resistance_source=track7_support_resistance_source, trading_calendar=trading_calendar, option_master=option_master,
            option_orderbook_source=option_orderbook_source,
            volume_profile_source=volume_profile_source,
            basis_source=basis_source,
            track2_metrics_source=track2_metrics_source,
            track2_option_iv_source=track2_option_iv_source,
            track2_option_iv_max_age_seconds=track2_option_iv_max_age_seconds,
            track2_option_iv_max_pair_skew_seconds=track2_option_iv_max_pair_skew_seconds,
            track9_iv_event_materializer=track9_iv_event_materializer,
            track9_atm_iv_source=track9_atm_iv_source,
            track4_greeks_provider=track4_greeks_provider,
            kospi200_daily_source=kospi200_daily_source,
            track6_volatility_source=track6_volatility_source,
        )
        self.track3 = Track3RuntimeInputProvider(track3_runtime_input_source)
        self.track1 = Track1RuntimeInputProvider(
            fence_type_source=track1_fence_type_source,
            position_lot_store=track1_position_lot_store,
            option_delta_source=track1_option_delta_source,
        )
        self.validation_only_track1_input_adapter = validation_only_track1_input_adapter

    @staticmethod
    def _track1_validation_data_status(*, payload_available: bool, market_state_available: bool) -> dict[str, str]:
        return {
            "market_state.ticks": "AVAILABLE" if market_state_available else "UNAVAILABLE",
            "s1_validation_input": "AVAILABLE" if payload_available else "UNAVAILABLE",
            "provenance": "DERIVED_SCENARIO",
            "execution_enabled": "DISABLED",
            "production_runtime_eligible": "FALSE",
        }

    @staticmethod
    def _current_tick_as_of(tick: Any, market_state: MarketState, data_snapshot: Any) -> datetime:
        # CanonicalMarketTick exposes observed_at, while some validation adapters
        # expose timestamp. Prefer the actual tick's own event time over a cached
        # MarketState timestamp when binding time-sensitive sidecar inputs.
        tick_as_of = getattr(tick, "timestamp", None) or getattr(tick, "observed_at", None)
        if isinstance(tick_as_of, str):
            tick_as_of = datetime.fromisoformat(tick_as_of)
        if tick_as_of is not None:
            return tick_as_of
        market_as_of = getattr(market_state, "as_of", None)
        return market_as_of if market_as_of is not None else data_snapshot.as_of

    @staticmethod
    def _unavailable(strategy_id: str, sources: tuple[str, ...], reason: str) -> StrategyContext:
        return StrategyContext(
            strategy_id=strategy_id,
            input=StrategyInput(
                payload=UnavailableStrategyPayload(strategy_id, sources, reason),
                data_status={source: "UNAVAILABLE" for source in sources},
            ),
        )


    def _track6_option_marks(self, as_of: datetime) -> tuple[Track6OptionMark, ...]:
        max_age = self.track6_option_mark_max_age_seconds
        if max_age is None or max_age < 0:
            return ()
        market = self.data.market
        quotes = getattr(market, "option_quotes_by_instrument_id", {})
        option_master = getattr(self.track6_option_contract_source, "option_master", None)
        if not isinstance(quotes, dict) or option_master is None:
            return ()
        marks = []
        for instrument_id, quote in quotes.items():
            if not str(instrument_id).startswith("SYNTHETIC_CONTRACT:") or not isinstance(quote, dict):
                continue
            if quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO":
                continue
            identity = option_master.get_contract_identity(str(instrument_id))
            if identity is None or str(getattr(identity, "shrn_iscd", "")) != str(instrument_id):
                continue
            try:
                bid = Decimal(str(quote["bid"]))
                ask = Decimal(str(quote["ask"]))
                last = Decimal(str(quote["last"]))
                multiplier = Decimal(str(quote["contract_multiplier"]))
                observed = datetime.fromisoformat(str(quote["timestamp"]))
                strike = Decimal(str(quote["strike"]))
                expiry = str(quote["expiry"])
                option_type = str(quote["option_type"]).upper()
            except (KeyError, TypeError, ValueError):
                continue
            if (str(quote.get("instrument_id", "")) != str(instrument_id)
                    or observed.tzinfo is None or as_of.tzinfo is None or observed > as_of
                    or as_of - observed > timedelta(seconds=max_age)
                    or bid <= 0 or ask < bid or last <= 0 or multiplier <= 0
                    or option_type not in {"PUT", "CALL"}
                    or option_type != str(getattr(identity, "option_type", "")).upper()
                    or strike != Decimal(str(getattr(identity, "strike", "0")))
                    or expiry.replace("-", "")[:8] != str(getattr(identity, "expiry", "")).replace("-", "")[:8]
                    or multiplier != Decimal(str(getattr(identity, "contract_multiplier", "0")))):
                continue
            digest = sha256(
                f"{instrument_id}|{option_type}|{strike}|{expiry}|{observed.isoformat()}|{bid}|{ask}|{last}|{quote['source']}".encode("utf-8")
            ).hexdigest()
            marks.append(Track6OptionMark(
                instrument_id=str(instrument_id), option_type=option_type, strike=strike,
                expiry=expiry, bid_price=bid, ask_price=ask, last_price=last,
                as_of=observed, source=str(quote["source"]), evidence_sha256=digest,
            ))
        return tuple(marks)

    @staticmethod
    def _position_values(account: Any | None) -> tuple[int, int]:
        if account is None:
            return 0, 0
        positions = getattr(account, "positions", None)
        if not isinstance(positions, dict):
            return 0, 0
        active = sum(int(v.get("qty", 0) or 0) for v in positions.values() if isinstance(v, dict))
        return active, active

    def build(self, tick: Any, market_state: MarketState, account: Any | None = None) -> dict[str, StrategyContext]:
        d = self.data.snapshot(tick)
        instrument_id = (
            tick.instrument_id
            if tick.instrument_id in market_state.ticks
            else next(iter(market_state.ticks), None)
        )
        try:
            condition = (
                self.market_condition_sensor.analyze(market_state, instrument_id)
                if instrument_id is not None
                else None
            )
        except (KeyError, ValueError, TypeError):
            condition = None
        common = self.common_runtime_assembler.common_input(d, account)
        self.track9_margin_ratio = None
        if self.track9_margin_read_model is not None and self.run_id:
            snapshot = self.track9_margin_read_model.snapshot(run_id=self.run_id)
            if snapshot is not None:
                self.track9_margin_ratio = snapshot.used_margin / snapshot.total_balance

        risk_guard_status = (
            self.risk_guard_status_source.snapshot()
            if self.risk_guard_status_source is not None else None
        )
        common_analytics = self.common_runtime_assembler.analytics_snapshot(
            d,
            common,
            condition=condition,
            margin_ratio=self.track9_margin_ratio,
            risk_guard_status=risk_guard_status,
        )
        contexts: dict[str, StrategyContext] = {}

        # Isolated S9 validation runs do not construct unrelated strategy inputs.
        if self.strategy_keys == frozenset({"track9_event_overnight_insurance"}):
            if self.validation_only_s9_runtime_adapter is None:
                return {"track9_event_overnight_insurance": self._unavailable(
                    "track9_event_overnight_insurance",
                    ("official_independent_option_master", "official_previous_close_next_open",
                     "official_option_quotes", "authoritative_position_lots"),
                    "S9_OFFICIAL_INDEPENDENT_RUNTIME_INPUT_NOT_CONNECTED",
                )}
            try:
                payload = self.validation_only_s9_runtime_adapter.build_runtime_input(
                    tick=tick, data=d, market=self.data.market, option_master=self.option_master,
                    position_lot_store=self.track9_position_lot_store,
                )
                pair = select_nearest_expiry_atm_pair(
                    payload.contract_candidates, underlying_price=payload.underlying_price,
                    as_of_date=payload.as_of.date(),
                )
                quote_by_id = {item.instrument_id: item for item in payload.option_quotes}
                put_quote, call_quote = quote_by_id.get(pair.put.symbol), quote_by_id.get(pair.call.symbol)
                analytics = build_track9_analytics_snapshot(
                    d, run_id=self.run_id or "S9-VALIDATION", as_of=payload.as_of,
                    option_contract_selection=pair, common_snapshot=common_analytics,
                    option_prices={
                        "put_mark_price": put_quote.last if put_quote is not None else None,
                        "call_mark_price": call_quote.last if call_quote is not None else None,
                    },
                    provenance_source=("SYNTHETIC:DERIVED_SCENARIO" if payload.provenance == "SYNTHETIC" else "OFFICIAL"),
                )
            except (ValueError, TypeError, AttributeError) as exc:
                self.s9_last_unavailable_reason = str(exc)
                return {"track9_event_overnight_insurance": self._unavailable(
                    "track9_event_overnight_insurance",
                    ("manifest_bound_synthetic_option_master", "synthetic_two_sided_quotes",
                     "synthetic_open_close_reference", "virtual_position_lots"),
                    str(exc) or "S9_VALIDATION_RUNTIME_INPUT_UNAVAILABLE",
                )}
            self.s9_last_runtime_input = payload
            self.s9_last_analytics = analytics
            self.s9_last_unavailable_reason = None
            return {"track9_event_overnight_insurance": StrategyContext(
                market_state, "track9_event_overnight_insurance",
                StrategyInput(common, payload, data_status={
                    "authoritative_option_contract": "AVAILABLE",
                    "option_orderbook": "AVAILABLE",
                    "filled_position_execution_read_model": "AVAILABLE",
                    "common_analytics": "AVAILABLE",
                    "provenance": payload.provenance, "scenario_id": payload.scenario_id,
                    "source_provenance": dict(payload.source_provenance),
                }), analytics=analytics,
            )}

        # Strategy-specific Runtime Input is materialized only for strategies
        # selected for this run. This prevents an unrelated strategy's
        # authoritative source graph from becoming a hidden per-tick dependency.
        if self.strategy_keys == frozenset({"track4_gamma_scalping"}):
            if (
                d.option_delta is None
                or d.option_gamma is None
                or d.active_vol is None
                or d.base_vol is None
                or common.budget is None
                or common.current_pnl is None
                or not d.prices
            ):
                contexts["track4_gamma_scalping"] = self._unavailable(
                    "track4_gamma_scalping",
                    ("option_greeks", "account_equity", "ohlc_history"),
                    "TRACK4_COMMON_ANALYTICS_INPUTS_UNAVAILABLE",
                )
            else:
                try:
                    track4_position = (
                        self.track4_position_source.snapshot(option_instrument_id=str(getattr(tick, "instrument_id", "")))
                        if self.track4_position_source is not None else None
                    )
                except (ValueError, TypeError, AttributeError) as exc:
                    contexts["track4_gamma_scalping"] = self._unavailable(
                        "track4_gamma_scalping",
                        ("s4_owned_option_lot", "s4_filled_hedge_position", "s4_pending_hedge_orders"),
                        str(exc) or "TRACK4_EXECUTION_READ_MODEL_UNAVAILABLE",
                    )
                    return contexts
                underlying_history = tuple(getattr(self.data.market, "underlying_history", ()))
                track4_prices = tuple(Decimal(str(price)) for _observed, price in underlying_history)
                if self.track4_position_source is not None and (
                    track4_position is None or (track4_position.owned_option_quantity <= 0 and not self.track4_option_entry_enabled)
                ):
                    contexts["track4_gamma_scalping"] = self._unavailable(
                        "track4_gamma_scalping",
                        ("s4_owned_option_lot", "s4_filled_hedge_position", "s4_pending_hedge_orders"),
                        "TRACK4_OWNED_OPTION_POSITION_OR_EXECUTION_READ_MODEL_UNAVAILABLE",
                    )
                    return contexts
                track4_delta, track4_gamma, track4_active_vol = d.option_delta, d.option_gamma, d.active_vol
                pair_expiry = str(getattr(tick, "expiry", "") or "")
                pair_strike = Decimal(str(getattr(tick, "strike_price", 0)))
                if self.track4_validation_only_straddle_greeks_provider is not None:
                    has_owned_straddle = bool(
                        track4_position is not None and track4_position.owned_option_quantity > 0
                    )
                    if has_owned_straddle:
                        pair_expiry = track4_position.owned_option_expiry
                        pair_strike = track4_position.owned_option_strike
                        pair_greeks = self.track4_validation_only_straddle_greeks_provider.snapshot_s4_straddle_greeks(
                            expiry=str(pair_expiry or ""),
                            strike=Decimal(str(pair_strike or 0)),
                            observed_at=d.as_of,
                            max_age_seconds=5,
                            max_pair_skew_seconds=1,
                        )
                    else:
                        pair_greeks = self.track4_validation_only_straddle_greeks_provider.select_s4_atm_straddle(
                            current_price=d.underlying_price,
                            observed_at=d.as_of,
                            max_age_seconds=5,
                            max_pair_skew_seconds=1,
                        )
                        pair_expiry = getattr(pair_greeks, "expiry", None)
                        pair_strike = getattr(pair_greeks, "strike", None)
                    track4_delta = pair_greeks.delta if pair_greeks is not None else None
                    track4_gamma = pair_greeks.gamma if pair_greeks is not None else None
                    track4_active_vol = pair_greeks.active_iv if pair_greeks is not None else None
                track4_payload = Track4MarketInput(
                    observed_at=d.as_of,
                    current_price=d.underlying_price,
                    active_vol=(track4_active_vol if self.track4_validation_only_straddle_greeks_provider is not None else d.active_vol),
                    base_vol=(self.track4_option_entry_base_vol if self.track4_option_entry_enabled and self.track4_option_entry_base_vol is not None else d.base_vol),
                    time_str=d.as_of.strftime("%H:%M:%S"),
                    current_delta=track4_delta,
                    current_gamma=track4_gamma,
                    current_pnl=common.current_pnl,
                    current_equity=common.budget,
                    price_history=track4_prices,
                    current_theta=None,
                    max_hedge_qty=self.track4_max_hedge_qty,
                    actual_hedge_qty=(track4_position.actual_hedge_qty if track4_position is not None else None),
                    pending_hedge_qty=(track4_position.pending_hedge_qty if track4_position is not None else None),
                    owned_option_quantity=(track4_position.owned_option_quantity if track4_position is not None else None),
                    option_expiry=(str(pair_expiry or "").replace("-", "")[:8] or None),
                    owned_option_strike=(track4_position.owned_option_strike if track4_position is not None else None),
                    owned_option_expiry=(track4_position.owned_option_expiry if track4_position is not None else None),
                    atm_option_strike=(Decimal(str(pair_strike)) if pair_strike is not None else None),
                )
                track4_common_analytics = common_analytics
                if (
                    self.track4_option_entry_enabled
                    and track4_active_vol is not None
                    and track4_active_vol > 0
                    and self.track4_option_entry_base_vol is not None
                ):
                    from application.composition.track4_analytics_provider import override_s4_validation_volatility
                    track4_common_analytics = override_s4_validation_volatility(
                        common_analytics,
                        active_iv=track4_active_vol,
                        base_vol=self.track4_option_entry_base_vol,
                    )
                contexts["track4_gamma_scalping"] = StrategyContext(
                    market_state,
                    "track4_gamma_scalping",
                    StrategyInput(common, track4_payload),
                    analytics=build_track4_analytics_snapshot(
                        track4_payload,
                        run_id=self.run_id or "virtual",
                        as_of=d.as_of,
                        common_snapshot=track4_common_analytics,
                    ),
                )
            return contexts

        if self.validation_only_track1_input_adapter is not None:
            tick_as_of = self._current_tick_as_of(tick, market_state, d)
            track1_result = self.validation_only_track1_input_adapter.build(
                tick=tick,
                as_of=tick_as_of,
            )
            track1_data_status = self._track1_validation_data_status(
                payload_available=track1_result.payload is not None,
                market_state_available=bool(market_state.ticks),
            )
            track1_unavailable_reason = "S1_VALIDATION_ONLY_INPUT_UNAVAILABLE"
        else:
            track1_result = self.track1.build(
                as_of=d.as_of,
                active_vol=d.active_vol,
                base_vol=d.base_vol,
                days_to_expiry=(float(d.days_to_expiry) if d.days_to_expiry is not None else None),
                underlying_history=tuple(getattr(self.data.market, "underlying_history", ())),
            )
            track1_data_status = {}
            track1_unavailable_reason = "TRACK1_REQUIRED_AUTHORITATIVE_SOURCES_UNAVAILABLE"
        if track1_result.payload is None:
            contexts["TRACK1_TAIL_DEFENSE"] = self._unavailable(
                "TRACK1_TAIL_DEFENSE",
                track1_result.missing_sources,
                track1_unavailable_reason,
            )
        else:
            contexts["TRACK1_TAIL_DEFENSE"] = StrategyContext(
                market_state,
                "TRACK1_TAIL_DEFENSE",
                StrategyInput(common, track1_result.payload, data_status=track1_data_status),
            )

        # Track2: IV may exist in the option chain, but POC and order-book
        # quantities must also be authoritative before a typed payload is built.
        if d.option_iv is None or d.put_iv is None:
            contexts["track2_asymmetric_trap"] = self._unavailable(
                "track2_asymmetric_trap", ("option_iv_chain",), "OPTION_CHAIN_UNAVAILABLE"
            )
        else:
            if d.poc_price is None:
                contexts["track2_asymmetric_trap"] = self._unavailable(
                    "track2_asymmetric_trap", ("volume_profile_poc",),
                    "VOLUME_PROFILE_POC_UNAVAILABLE",
                )
            elif d.option_bid_qtys is None or d.option_ask_qtys is None:
                contexts["track2_asymmetric_trap"] = self._unavailable(
                    "track2_asymmetric_trap", ("option_orderbook_quantities",),
                    "OPTION_ORDERBOOK_QUANTITIES_UNAVAILABLE",
                )
            elif d.basis is None:
                contexts["track2_asymmetric_trap"] = self._unavailable(
                    "track2_asymmetric_trap", ("basis",),
                    "TRACK2_BASIS_SOURCE_UNAVAILABLE",
                )
            elif d.bbw_window is None or d.volume_window is None:
                contexts["track2_asymmetric_trap"] = self._unavailable(
                    "track2_asymmetric_trap", ("bbw_window", "volume_window"),
                    "TRACK2_BBW_VOLUME_SOURCE_UNAVAILABLE",
                )
            elif d.active_vol is None or d.base_vol is None:
                contexts["track2_asymmetric_trap"] = self._unavailable(
                    "track2_asymmetric_trap", ("active_vol", "base_vol"),
                    "TRACK2_VOLATILITY_SOURCE_UNAVAILABLE",
                )
            else:
                contexts["track2_asymmetric_trap"] = StrategyContext(
                    market_state, "track2_asymmetric_trap", StrategyInput(common),
                    analytics=build_track2_analytics_snapshot(
                        d, run_id=self.run_id or "virtual", common_snapshot=common_analytics
                    ),
                )

        if self.strategy_keys == frozenset({"track2_asymmetric_trap"}):
            return contexts


        # Track3 is materialized only when Track3 is selected for this run. Other strategies must not depend on Track3-only analytics injection.
        if "Strategy_3_StatArb" in self.strategy_keys:
            if hasattr(self.track3.source, "set_common_analytics") and common_analytics is not None:
                active_metric = common_analytics.get("volatility.active")
                base_metric = common_analytics.get("volatility.base")
                regime_metric = common_analytics.get("market.current_regime")
                if active_metric is not None and base_metric is not None and regime_metric is not None:
                    if (
                        active_metric.value is not None
                        and base_metric.value is not None
                        and float(active_metric.value) > 0
                        and float(base_metric.value) > 0
                        and regime_metric.value is not None
                        and str(regime_metric.value).strip()
                    ):
                        self.track3.source.set_common_analytics(
                            observed_at=market_state.as_of,
                            active_vol=float(active_metric.value),
                            base_vol=float(base_metric.value),
                            current_regime=str(regime_metric.value),
                        )
            if hasattr(self.track3.source, "set_execution_totals"):
                total_fees = common.total_fees
                premium_spent = None
                if self.track9_position_execution_source is not None and self.run_id:
                    position_snapshot = self.track9_position_execution_source.snapshot(
                        run_id=self.run_id, strategy_id="Strategy_3_StatArb"
                    )
                    if position_snapshot is not None:
                        premium_spent = position_snapshot.premium_spent
                if total_fees is not None and premium_spent is not None:
                    self.track3.source.set_execution_totals(
                        observed_at=market_state.as_of,
                        total_fees=Decimal(str(total_fees)),
                        premium_spent=Decimal(str(premium_spent)),
                    )
            contexts["Strategy_3_StatArb"] = self.track3.build(
                market_state, account=account, common_snapshot=common_analytics
            )

        # Track4 consumes canonical analytics. Same-tick Greeks remain authoritative
        # inputs when supplied; optional attribution metrics remain unavailable without
        # their dedicated authoritative source.
        if d.option_delta is None or d.option_gamma is None or d.active_vol is None or d.base_vol is None or common.budget is None or common.current_pnl is None or not d.prices:
            contexts["track4_gamma_scalping"] = self._unavailable(
                "track4_gamma_scalping",
                ("option_greeks", "account_equity", "ohlc_history"),
                "TRACK4_COMMON_ANALYTICS_INPUTS_UNAVAILABLE",
            )
        else:
            try:
                track4_position = (
                    self.track4_position_source.snapshot(option_instrument_id=str(getattr(tick, "instrument_id", "")))
                    if self.track4_position_source is not None else None
                )
            except (ValueError, TypeError, AttributeError) as exc:
                contexts["track4_gamma_scalping"] = self._unavailable(
                    "track4_gamma_scalping",
                    ("s4_owned_option_lot", "s4_filled_hedge_position", "s4_pending_hedge_orders"),
                    str(exc) or "TRACK4_EXECUTION_READ_MODEL_UNAVAILABLE",
                )
                return contexts
            underlying_history = tuple(getattr(self.data.market, "underlying_history", ()))
            track4_prices = tuple(Decimal(str(price)) for _observed, price in underlying_history)
            if self.track4_position_source is not None and (
                track4_position is None or (track4_position.owned_option_quantity <= 0 and not self.track4_option_entry_enabled)
            ):
                contexts["track4_gamma_scalping"] = self._unavailable(
                    "track4_gamma_scalping",
                    ("s4_owned_option_lot", "s4_filled_hedge_position", "s4_pending_hedge_orders"),
                    "TRACK4_OWNED_OPTION_POSITION_OR_EXECUTION_READ_MODEL_UNAVAILABLE",
                )
                return contexts
            track4_delta, track4_gamma, track4_active_vol = d.option_delta, d.option_gamma, d.active_vol
            if self.track4_validation_only_straddle_greeks_provider is not None:
                pair_greeks = self.track4_validation_only_straddle_greeks_provider.snapshot_s4_straddle_greeks(
                    expiry=str(getattr(tick, "expiry", "") or ""),
                    strike=Decimal(str(getattr(tick, "strike_price", 0))),
                    observed_at=d.as_of,
                    max_age_seconds=5,
                )
                track4_delta = pair_greeks.delta if pair_greeks is not None else None
                track4_gamma = pair_greeks.gamma if pair_greeks is not None else None
                track4_active_vol = pair_greeks.active_iv if pair_greeks is not None else None
            track4_payload = Track4MarketInput(
                observed_at=d.as_of,
                current_price=d.underlying_price,
                active_vol=(track4_active_vol if self.track4_validation_only_straddle_greeks_provider is not None else d.active_vol),
                base_vol=(self.track4_option_entry_base_vol if self.track4_option_entry_enabled and self.track4_option_entry_base_vol is not None else d.base_vol),
                time_str=d.as_of.strftime("%H:%M:%S"),
                current_delta=track4_delta,
                current_gamma=track4_gamma,
                current_pnl=common.current_pnl,
                current_equity=common.budget,
                price_history=track4_prices,
                current_theta=None,
                max_hedge_qty=self.track4_max_hedge_qty,
                actual_hedge_qty=(track4_position.actual_hedge_qty if track4_position is not None else None),
                pending_hedge_qty=(track4_position.pending_hedge_qty if track4_position is not None else None),
                owned_option_quantity=(track4_position.owned_option_quantity if track4_position is not None else None),
                option_expiry=(str(getattr(tick, "expiry", "")).replace("-", "")[:8] or None),
                owned_option_strike=(track4_position.owned_option_strike if track4_position is not None else None),
                owned_option_expiry=(track4_position.owned_option_expiry if track4_position is not None else None),
            )
            track4_common_analytics = common_analytics
            if (
                self.track4_option_entry_enabled
                and track4_active_vol is not None
                and track4_active_vol > 0
                and self.track4_option_entry_base_vol is not None
            ):
                from application.composition.track4_analytics_provider import override_s4_validation_volatility
                track4_common_analytics = override_s4_validation_volatility(
                    common_analytics,
                    active_iv=track4_active_vol,
                    base_vol=self.track4_option_entry_base_vol,
                )
            contexts["track4_gamma_scalping"] = StrategyContext(
                market_state,
                "track4_gamma_scalping",
                StrategyInput(common, track4_payload),
                analytics=build_track4_analytics_snapshot(
                    track4_payload, run_id=self.run_id or "virtual", as_of=d.as_of,
                    common_snapshot=track4_common_analytics,
                ),
            )

        # Track5 requires the authoritative KOSPI200 daily boundary and a
        # liquid second/third OTM option selection for the execution contract.
        daily_status = d.status.get("kospi200_daily")
        track5_execution_input = None
        track5_selection = None
        track5_missing = []
        if daily_status is None or not daily_status.available:
            track5_missing.append("KOSPI200_daily_open_previous_close")
        elif self.track5_option_contract_source is None:
            track5_missing.append("track5_option_contract_source")
        else:
            try:
                gap_direction = (
                    "CALL" if Decimal(str(d.open_price)) > Decimal(str(d.previous_close))
                    else "PUT"
                )
                # For an opening gap that is initially flat, choose from the
                # current underlying move; the strategy itself still enforces
                # the 30-minute opening-window condition.
                if Decimal(str(d.open_price)) == Decimal(str(d.previous_close)):
                    gap_direction = "CALL" if Decimal(str(d.underlying_price)) >= Decimal(str(d.open_price)) else "PUT"
                selection = self.track5_option_contract_source.select(
                    expiry=str(getattr(tick, "expiry", "") or ""),
                    current_price=Decimal(str(d.underlying_price)),
                    option_type=gap_direction,
                    as_of=d.as_of,
                    max_quote_age_seconds=(
                        self.track5_option_contract_source.validation_only_max_quote_age_seconds
                    ),
                )
                track5_selection = selection
                track5_execution_input = Track5ExecutionInput(
                    expiry=selection.expiry,
                    atm_strike=selection.atm_strike,
                    selected_strike=selection.selected_strike,
                    option_type=selection.option_type,
                    strike_rank=selection.strike_rank,
                    liquidity_score=selection.liquidity_score,
                    gap_anchor_provenance=(
                        "ASSUMED_SYNTHETIC" if self.validation_only_s5_policy_approved else None
                    ),
                )
            except (ValueError, TypeError, AttributeError) as exc:
                track5_missing.append(str(exc))
        if track5_missing:
            contexts["track5_gap_divergence"] = self._unavailable(
                "track5_gap_divergence",
                tuple(dict.fromkeys(track5_missing)),
                "TRACK5_REQUIRED_EXECUTION_SOURCES_UNAVAILABLE",
            )
        else:
            track5_common = _track5_common_input(common, d.underlying_price)
            track5_validation_only = bool(
                track5_selection is not None
                and track5_selection.validation_only
                and self.validation_only_s5_policy_approved
                and self.validation_only_portfolio_mode
            )
            track5_data_status = {
                "KOSPI200_daily_open_previous_close": "AVAILABLE",
                "authoritative_option_contract": (
                    "SYNTHETIC_VALIDATION_ONLY"
                    if track5_selection is not None and track5_selection.validation_only
                    else "AVAILABLE"
                ),
                "authoritative_futures_identity": (
                    "SYNTHETIC_VALIDATION_ONLY"
                    if track5_validation_only else "UNAVAILABLE"
                ),
                "common_analytics": "AVAILABLE" if common_analytics is not None else "UNAVAILABLE",
                "validation_only": track5_validation_only,
                "production_runtime_eligible": False,
                "option_contract_provenance": (
                    track5_selection.provenance if track5_selection is not None else "UNAVAILABLE"
                ),
                "gap_anchor_provenance": track5_execution_input.gap_anchor_provenance,
            }
            contexts["track5_gap_divergence"] = StrategyContext(
                market_state,
                "track5_gap_divergence",
                StrategyInput(track5_common, track5_execution_input, data_status=track5_data_status),
                analytics=build_track5_analytics_snapshot(
                    d, run_id=self.run_id or "virtual", as_of=d.as_of,
                    common_snapshot=common_analytics,
                ),
            )

        if self.track6_option_contract_source is None:
            contexts["track6_daily_tail_insurance"] = self._unavailable(
                "track6_daily_tail_insurance", ("listed_option_contracts",), "TRACK6_OPTION_CONTRACT_SOURCE_UNAVAILABLE"
            )
        else:
            try:
                identity_prefix = None
                if self.track6_option_mark_max_age_seconds is not None:
                    current_instrument_id = str(getattr(tick, "instrument_id", "") or "")
                    scope_match = re.match(r"^(SYNTHETIC_CONTRACT:SYNTH-S6-\d+-\d{8})-", current_instrument_id)
                    if scope_match is None:
                        raise ValueError("TRACK6_SYNTHETIC_CONTRACT_SCOPE_REQUIRED")
                    identity_prefix = scope_match.group(1)
                current_price = (Decimal(str(getattr(tick, "underlying_price")))
                                 if getattr(tick, "underlying_price", None) is not None else None)
                ranked_selections = self.track6_option_contract_source.select_ranked_candidates(
                    expiry=getattr(tick, "expiry", ""),
                    current_price=current_price,
                    identity_prefix=identity_prefix,
                ) if current_price is not None else ()
                ranked_candidates = tuple(
                    Track6RankCandidate(
                        rank=item.rank,
                        put_strike=Decimal(str(item.put.strike)),
                        call_strike=Decimal(str(item.call.strike)),
                        put_identity=OptionInstrumentIdentity(
                            instrument_id=str(item.put.shrn_iscd), symbol=str(item.put.shrn_iscd),
                            expiry=str(item.put.expiry), option_type=str(item.put.option_type).upper(),
                            strike=Decimal(str(item.put.strike)),
                            contract_multiplier=Decimal(str(item.put.contract_multiplier)),
                            identity_source="OPTION_MASTER",
                        ),
                        call_identity=OptionInstrumentIdentity(
                            instrument_id=str(item.call.shrn_iscd), symbol=str(item.call.shrn_iscd),
                            expiry=str(item.call.expiry), option_type=str(item.call.option_type).upper(),
                            strike=Decimal(str(item.call.strike)),
                            contract_multiplier=Decimal(str(item.call.contract_multiplier)),
                            identity_source="OPTION_MASTER",
                        ),
                    ) for item in ranked_selections
                )
                if self.track6_first_rank in {5, 6}:
                    preference = (self.track6_first_rank, 11 - self.track6_first_rank)
                    by_rank = {item.rank: item for item in ranked_selections}
                    selected_ranked = next((by_rank[rank] for rank in preference if rank in by_rank), None)
                    if selected_ranked is None:
                        raise ValueError("TRACK6_RANK_5_6_CANDIDATES_UNAVAILABLE")
                    from application.composition.track6_option_contract_source import Track6OptionContractSelection
                    selection = Track6OptionContractSelection(
                        atm_strike=selected_ranked.atm_strike,
                        put=selected_ranked.put,
                        call=selected_ranked.call,
                    )
                else:
                    selection = self.track6_option_contract_source.select(
                        expiry=getattr(tick, "expiry", ""),
                        current_price=current_price,
                        identity_prefix=identity_prefix,
                    )
                    ranked_candidates = ()
                multiplier = Decimal(str(selection.put.contract_multiplier))
                call_multiplier = Decimal(str(selection.call.contract_multiplier))
                if multiplier <= 0 or call_multiplier <= 0 or multiplier != call_multiplier:
                    raise ValueError("TRACK6_CONTRACT_MULTIPLIER_REQUIRED")
            except (ValueError, TypeError, AttributeError) as exc:
                contexts["track6_daily_tail_insurance"] = self._unavailable(
                    "track6_daily_tail_insurance", ("listed_option_contracts",), str(exc)
                )
            else:
                put_identity = OptionInstrumentIdentity(
                    instrument_id=str(selection.put.shrn_iscd),
                    symbol=str(selection.put.shrn_iscd),
                    expiry=str(selection.put.expiry),
                    option_type=str(selection.put.option_type).upper(),
                    strike=Decimal(str(selection.put.strike)),
                    contract_multiplier=multiplier,
                    identity_source="OPTION_MASTER",
                )
                call_identity = OptionInstrumentIdentity(
                    instrument_id=str(selection.call.shrn_iscd),
                    symbol=str(selection.call.shrn_iscd),
                    expiry=str(selection.call.expiry),
                    option_type=str(selection.call.option_type).upper(),
                    strike=Decimal(str(selection.call.strike)),
                    contract_multiplier=call_multiplier,
                    identity_source="OPTION_MASTER",
                )
                execution_input = Track6ExecutionInput(
                    strategy_id="track6_daily_tail_insurance",
                    date_str=format_trading_date(d.as_of.date()),
                    time_str=d.as_of.strftime("%H:%M:%S"),
                    listed_put_strike=Decimal(str(selection.put.strike)),
                    listed_call_strike=Decimal(str(selection.call.strike)),
                    contract_multiplier=multiplier,
                    listed_put_instrument_id=str(selection.put.shrn_iscd),
                    listed_call_instrument_id=str(selection.call.shrn_iscd),
                    listed_put_identity=put_identity,
                    listed_call_identity=call_identity,
                    expiry=str(selection.put.expiry),
                    option_marks=self._track6_option_marks(d.as_of),
                    ranked_candidates=ranked_candidates,
                )
                contexts["track6_daily_tail_insurance"] = StrategyContext(
                    market_state, "track6_daily_tail_insurance", StrategyInput(common, execution_input),
                    analytics=build_track6_analytics_snapshot(
                        d, run_id=self.run_id or "virtual", as_of=d.as_of,
                        common_snapshot=common_analytics,
                    ),
                )

        # Track7 consumes canonical analytics only when every required source and
        # the authoritative Option Master contract pair are available.
        track7_missing_sources: list[str] = []
        if not all(value is not None for value in (d.is_new_week_start, d.is_expiry_day)):
            track7_missing_sources.append("expiry_calendar")

        track7_selection = None
        contract_class = str(getattr(tick, "contract_class", "monthly") or "monthly").lower()
        if contract_class != "weekly":
            track7_missing_sources.append("authoritative_weekly_option_contract_required")
        elif self.track7_option_contract_source is None:
            track7_missing_sources.append("listed_option_contracts")
        else:
            try:
                track7_selection = self.track7_option_contract_source.select(
                    expiry=str(getattr(tick, "expiry", "") or ""),
                    reference_price=Decimal(str(getattr(tick, "underlying_price"))),
                )
            except (ValueError, TypeError, AttributeError):
                track7_missing_sources.append("listed_option_contracts")

        track7_option_prices = {}
        if track7_selection is not None and self.option_orderbook_source is not None:
            try:
                put_book = self.option_orderbook_source.get_order_book(str(track7_selection.put.shrn_iscd))
                call_book = self.option_orderbook_source.get_order_book(str(track7_selection.call.shrn_iscd))
                if put_book is not None and call_book is not None and put_book.bid_levels and call_book.bid_levels:
                    track7_option_prices = {
                        "put_mark_price": Decimal(str(put_book.bid_levels[0].price)),
                        "call_mark_price": Decimal(str(call_book.bid_levels[0].price)),
                    }
            except (AttributeError, TypeError, ValueError):
                track7_option_prices = {}
        # Option marks are required for Strategy7's trailing-profit exit, but they
        # are not required to establish the weekly entry. On the first replay tick
        # the historical book may legitimately have no prior bid for the selected
        # pair. Keep the analytics metric UNAVAILABLE in that case instead of
        # turning the whole strategy input into an unavailable payload.
        if track7_missing_sources:
            contexts["track7_volatility_skew_weekly_insurance"] = self._unavailable(
                "track7_volatility_skew_weekly_insurance", tuple(track7_missing_sources),
                "TRACK7_REQUIRED_AUTHORITATIVE_SOURCES_UNAVAILABLE",
            )
        else:
            execution_input = Track7ExecutionInput(
                strategy_id="track7_volatility_skew_weekly_insurance",
                expiry=track7_selection.expiry,
                reference_price=Decimal(str(getattr(tick, "underlying_price"))),
                put_strike=track7_selection.put_strike,
                call_strike=track7_selection.call_strike,
                contract_multiplier=track7_selection.contract_multiplier,
            )
            contexts["track7_volatility_skew_weekly_insurance"] = StrategyContext(
                market_state, "track7_volatility_skew_weekly_insurance",
                StrategyInput(common, execution_input),
                analytics=build_track7_analytics_snapshot(
                    d, run_id=self.run_id or "virtual", as_of=d.as_of,
                    common_snapshot=common_analytics,
                    option_prices=track7_option_prices,
                ),
            )

        track8_selection = None
        if contract_class == "monthly" and self.track8_option_contract_source is not None:
            try:
                expiry = str(d.option_expiry or getattr(tick, "expiry", ""))
                current_price = Decimal(str(getattr(tick, "underlying_price"))) if getattr(tick, "underlying_price", None) is not None else None
                track8_selection = self.track8_option_contract_source.select(
                    expiry=expiry, current_price=current_price
                )
            except (ValueError, TypeError, AttributeError):
                track8_selection = None

        # Track8 receives canonical common analytics only when every required
        # source is available. Common metrics are checked by AnalyticsStatus rather
        # than by the legacy RuntimeInput fields.
        track8_common_required = (
            "market.current_regime",
            "volatility.active",
            "portfolio.current_pnl",
            "portfolio.total_fees",
            "portfolio.margin_ratio",
            "risk.guard_active",
        )
        track8_common_missing = tuple(
            metric_key
            for metric_key in track8_common_required
            if (
                (metric := common_analytics.get(metric_key)) is None
                or metric.status != AnalyticsStatus.AVAILABLE
            )
        )
        track8_validation_pair_quotes_ready = True
        track8_validation_option_marks = None
        if self.validation_only_s8_runtime_adapter is not None:
            track8_validation_pair_quotes_ready = self.validation_only_s8_runtime_adapter.pair_quotes_ready(
                track8_selection, market=self.data.market, tick=tick
            )
            if track8_validation_pair_quotes_ready:
                track8_validation_option_marks = self.validation_only_s8_runtime_adapter.option_mark_prices(
                    track8_selection, market=self.data.market, tick=tick
                )
        track8_validation_marks_ready = (
            self.validation_only_s8_runtime_adapter is None
            or track8_validation_option_marks is not None
        )
        track8_required = (
            d.days_to_expiry,
            d.option_iv,
            d.put_iv,
            track8_selection,
            self.track9_margin_ratio,
            track8_validation_pair_quotes_ready,
            track8_validation_marks_ready,
        )
        if (not all(value is not None for value in track8_required)
                or track8_common_missing or not track8_validation_pair_quotes_ready):
            missing = []
            if track8_selection is None:
                missing.append("track8_authoritative_option_contract")
            if d.days_to_expiry is None:
                missing.append("dte")
            if d.option_iv is None or d.put_iv is None:
                missing.append("option_iv_chain")
            if self.track9_margin_ratio is None:
                missing.append("margin_read_model")
            if not track8_validation_pair_quotes_ready:
                missing.append("validation_only_current_timestamp_call_put_quotes")
            if not track8_validation_marks_ready:
                missing.append("validation_only_current_timestamp_call_put_marks")
            missing.extend(track8_common_missing)
            contexts["track8_macro_regime_monthly_strangle"] = self._unavailable(
                "track8_macro_regime_monthly_strangle",
                tuple(dict.fromkeys(missing)),
                "TRACK8_REQUIRED_AUTHORITATIVE_SOURCES_UNAVAILABLE",
            )
        else:
            contexts["track8_macro_regime_monthly_strangle"] = StrategyContext(
                market_state, "track8_macro_regime_monthly_strangle", StrategyInput(common),
                analytics=build_track8_analytics_snapshot(
                    d, run_id=self.run_id or "virtual", as_of=d.as_of,
                    option_contract_selection=track8_selection,
                    common_snapshot=common_analytics,
                    option_mark_prices=track8_validation_option_marks,
                ),
            )

        # Stage13 explicitly permits S9's manifest-bound synthetic input adapter in
        # the one-account portfolio Runtime. S9 still receives only its own contract
        # universe and exact-ID quote pair; other strategies' quotes are not borrowed.
        if "track9_event_overnight_insurance" in self.strategy_keys:
            adapter = self.validation_only_s9_runtime_adapter
            if not self.validation_only_portfolio_mode or adapter is None:
                reason = ("S9_VALIDATION_REQUIRES_ISOLATED_S9_ONLY_RUNTIME"
                          if adapter is not None else "S9_OFFICIAL_INDEPENDENT_RUNTIME_INPUT_NOT_CONNECTED")
                contexts["track9_event_overnight_insurance"] = self._unavailable(
                    "track9_event_overnight_insurance",
                    ("official_independent_option_master", "official_previous_close_next_open",
                     "official_option_quotes", "authoritative_position_lots"),
                    reason,
                )
            else:
                try:
                    payload = adapter.build_runtime_input(
                        tick=tick, data=d, market=self.data.market, option_master=self.option_master,
                        position_lot_store=self.track9_position_lot_store,
                    )
                    pair = select_nearest_expiry_atm_pair(
                        payload.contract_candidates, underlying_price=payload.underlying_price,
                        as_of_date=payload.as_of.date(),
                    )
                    quote_by_id = {item.instrument_id: item for item in payload.option_quotes}
                    put_quote, call_quote = quote_by_id.get(pair.put.symbol), quote_by_id.get(pair.call.symbol)
                    analytics = build_track9_analytics_snapshot(
                        d, run_id=self.run_id or "S9-VALIDATION", as_of=payload.as_of,
                        option_contract_selection=pair, common_snapshot=common_analytics,
                        option_prices={
                            "put_mark_price": put_quote.last if put_quote is not None else None,
                            "call_mark_price": call_quote.last if call_quote is not None else None,
                        },
                        provenance_source=("SYNTHETIC:DERIVED_SCENARIO" if payload.provenance == "SYNTHETIC" else "OFFICIAL"),
                    )
                except (ValueError, TypeError, AttributeError) as exc:
                    self.s9_last_unavailable_reason = str(exc)
                    contexts["track9_event_overnight_insurance"] = self._unavailable(
                        "track9_event_overnight_insurance",
                        ("manifest_bound_synthetic_option_master", "synthetic_two_sided_quotes",
                         "synthetic_open_close_reference", "virtual_position_lots"),
                        str(exc) or "S9_VALIDATION_RUNTIME_INPUT_UNAVAILABLE",
                    )
                else:
                    self.s9_last_runtime_input = payload
                    self.s9_last_analytics = analytics
                    self.s9_last_unavailable_reason = None
                    contexts["track9_event_overnight_insurance"] = StrategyContext(
                        market_state, "track9_event_overnight_insurance",
                        StrategyInput(common, payload, data_status={
                            "authoritative_option_contract": "AVAILABLE",
                            "option_orderbook": "AVAILABLE",
                            "filled_position_execution_read_model": "AVAILABLE",
                            "common_analytics": "AVAILABLE",
                            "provenance": payload.provenance, "scenario_id": payload.scenario_id,
                            "source_provenance": dict(payload.source_provenance),
                        }), analytics=analytics,
                    )
        return contexts
