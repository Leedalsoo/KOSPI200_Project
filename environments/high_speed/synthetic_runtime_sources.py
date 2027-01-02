"""Synthetic-only Runtime Input Sources for High-Speed validation.

These sources are explicitly marked SYNTHETIC and are never used by Live/KIS paths.
They make the generated market dataset exercise existing Runtime contracts without
pretending that synthetic values are authoritative market evidence.
"""
from __future__ import annotations
from contracts.trading_date import parse_trading_date
from contracts.clock import ClockProvider

import json
from collections import deque
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterable

from contracts.kis_kospi200_daily_source import KOSPI200DailyContext
from contracts.option_orderbook_source import OptionOrderBookLevel, OptionOrderBookSnapshot
from contracts.risk_guard import RiskGuardStatusSnapshot
from contracts.track2_market_metrics_source import Track2MarketMetrics
from contracts.track2_option_iv_source import Track2OptionIVObservation
from contracts.track9_authoritative_sources import Track9EventRiskSnapshot
from contracts.track6_volatility_source import Track6VolatilitySnapshot
from contracts.trading_state import SensorLevel
from core.option.option_master import InMemoryOptionContractMaster, KisOptionContractIdentity

SYNTHETIC_SOURCE = "SYNTHETIC:high-speed-market-model-v2"
VALIDATION_ONLY_PROVENANCE = "DERIVED_SCENARIO"


class SyntheticRuntimeSources:
    """Manifest-aware provider for validation-only Virtual Runtime inputs."""

    validation_only = True
    max_quote_age_seconds = 5
    provenance = VALIDATION_ONLY_PROVENANCE
    production_runtime_eligible = False
    identity_authority = "SYNTHETIC_ONLY"

    def __init__(
        self, *, track5_opening_gap_points: Decimal = Decimal("0"),
        clock: ClockProvider | None = None, calendar: Any | None = None,
        source_manifest_sha256: str | None = None, scenario_id: str | None = None,
    ) -> None:
        if source_manifest_sha256 is not None:
            normalized_hash = str(source_manifest_sha256).lower()
            if len(normalized_hash) != 64 or any(char not in "0123456789abcdef" for char in normalized_hash):
                raise ValueError("SYNTHETIC_RUNTIME_SOURCE_MANIFEST_SHA256_INVALID")
            source_manifest_sha256 = normalized_hash
        if scenario_id is not None and not str(scenario_id).strip():
            raise ValueError("SYNTHETIC_RUNTIME_SOURCE_SCENARIO_ID_INVALID")
        self.source_manifest_sha256 = source_manifest_sha256
        self.scenario_id = str(scenario_id).strip() if scenario_id is not None else None
        self.provider_context_kind = "MANIFEST_BOUND" if source_manifest_sha256 else "FIXTURE_ONLY"
        self._clock = clock
        self._tick: Any | None = None
        self._iv: dict[tuple[str, str, Decimal], Decimal] = {}
        self._iv_observations: dict[tuple[str, str, Decimal], Track2OptionIVObservation] = {}
        self._s4_iv_observations: dict[tuple[str, str, Decimal], Track2OptionIVObservation] = {}
        self._s4_atm_selection_cache_key: tuple[Any, ...] | None = None
        self._s4_atm_selection_cache_value: Any | None = None
        self._option_quote_cache: dict[str, dict[str, Any]] = {}
        self._history: deque[tuple[datetime, Decimal, Decimal]] = deque(maxlen=60)
        self._poc: Decimal | None = None
        self._basis: Decimal | None = None
        self._metrics: Track2MarketMetrics | None = None
        self.calendar = calendar or SyntheticTradingCalendar()
        self.source_name = SYNTHETIC_SOURCE
        self._track5_daily_context: KOSPI200DailyContext | None = None
        self._track5_opening_gap_points = Decimal(str(track5_opening_gap_points))
        self._greeks = {
            "delta": Decimal("0.50"),
            "gamma": Decimal("0.01"),
            "theta": Decimal("-0.01"),
            "iv": Decimal("0.20"),
        }

    @property
    def snapshot(self):
        from contracts.track4_kis_greeks_provider import Track4KisGreeksSnapshot
        observed_at = self._tick.timestamp if self._tick is not None else (self._clock.now().isoformat() if self._clock is not None else datetime.now().isoformat())
        instrument_id = self._tick.instrument_id if self._tick is not None else "SYNTHETIC"
        return Track4KisGreeksSnapshot(
            instrument_id=instrument_id, observed_at=observed_at,
            delta=self._greeks["delta"], gamma=self._greeks["gamma"],
            theta=self._greeks["theta"], implied_volatility=self._greeks["iv"],
            source=SYNTHETIC_SOURCE,
        )

    def set_track5_daily_context(self, *, trading_date: date, open_price: Decimal, previous_close: Decimal) -> None:
        self._track5_daily_context = KOSPI200DailyContext(
            trading_date=trading_date,
            open_price=Decimal(str(open_price)),
            previous_close=Decimal(str(previous_close)),
            source=f"{SYNTHETIC_SOURCE}:track5-daily-boundary",
        )

    def get_context(self, trading_date: date) -> KOSPI200DailyContext | None:
        if self._track5_daily_context is not None and self._track5_daily_context.trading_date == trading_date:
            return self._track5_daily_context
        return None
    def current_delta(self) -> Decimal: return self._greeks["delta"]
    def current_gamma(self) -> Decimal: return self._greeks["gamma"]
    def current_theta(self) -> Decimal: return self._greeks["theta"]
    def active_vol(self) -> Decimal: return self._greeks["iv"]

    def prime_option_quote(self, tick: Any) -> None:
        """Cache one manifest-bound quote without advancing replay analytics state."""
        instrument_id = str(getattr(tick, "instrument_id", "") or "")
        if not instrument_id.startswith("SYNTHETIC_CONTRACT:"):
            return
        try:
            raw_observed = getattr(tick, "timestamp", None)
            observed = raw_observed if isinstance(raw_observed, datetime) else datetime.fromisoformat(str(raw_observed))
            bid = Decimal(str(tick.bid_price))
            ask = Decimal(str(tick.ask_price))
            last = Decimal(str(tick.last_price))
            if bid > 0 and ask >= bid and last > 0:
                self._option_quote_cache[instrument_id] = {
                    "instrument_id": instrument_id,
                    "option_type": str(tick.option_type).upper(),
                    "strike": Decimal(str(tick.strike_price)),
                    "expiry": str(tick.expiry),
                    "bid": bid, "ask": ask, "last": last,
                    "timestamp": observed,
                    "contract_multiplier": Decimal(str(getattr(tick, "contract_multiplier", 0))),
                    "delta": (Decimal(str(tick.delta)) if getattr(tick, "delta", None) is not None else None),
                    "gamma": (Decimal(str(tick.gamma)) if getattr(tick, "gamma", None) is not None else None),
                    "scenario_id": str(getattr(tick, "scenario_id", "") or ""),
                    "scenario_group_id": str(getattr(tick, "scenario_group_id", "") or ""),
                    "dte_trading_days": (int(tick.dte_trading_days) if getattr(tick, "dte_trading_days", None) is not None else None),
                    "volume": max(1, int(getattr(tick, "volume", 1) or 1)),
                    "bid_quantity": max(1, int(getattr(tick, "bid_quantity", 0) or 1)),
                    "ask_quantity": max(1, int(getattr(tick, "ask_quantity", 0) or 1)),
                    "source": "SYNTHETIC:DERIVED_SCENARIO",
                }
                raw_iv = getattr(tick, "implied_volatility", None)
                if raw_iv is not None:
                    iv = Decimal(str(raw_iv))
                    if iv > 0:
                        expiry = str(tick.expiry).replace("-", "")[:8]
                        option_type = str(tick.option_type).upper()
                        strike = Decimal(str(tick.strike_price))
                        self._s4_iv_observations[(expiry, option_type, strike)] = Track2OptionIVObservation(
                            symbol=instrument_id, expiry=expiry, option_type=option_type,
                            strike=strike, implied_volatility=iv, observed_at=observed,
                            source=SYNTHETIC_SOURCE,
                        )
        except (AttributeError, TypeError, ValueError):
            return

    def select_s4_atm_straddle(
        self, *, current_price: Decimal, observed_at: datetime,
        max_age_seconds: int = 5, max_pair_skew_seconds: int = 1,
    ) -> Any | None:
        """Select the nearest-expiry, nearest-ATM complete synthetic CALL+PUT pair."""
        try:
            spot = Decimal(str(current_price))
            if spot <= 0 or observed_at.tzinfo is None:
                return None
            cache_key = (observed_at.isoformat(), str(spot), int(max_age_seconds), int(max_pair_skew_seconds))
            if cache_key == self._s4_atm_selection_cache_key:
                return self._s4_atm_selection_cache_value
            grouped: dict[tuple[str, Decimal], dict[str, dict[str, Any]]] = {}
            for quote in self._option_quote_cache.values():
                if quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO":
                    continue
                expiry = str(quote.get("expiry", "")).replace("-", "")[:8]
                strike = Decimal(str(quote.get("strike", 0)))
                option_type = str(quote.get("option_type", "")).upper()
                if len(expiry) != 8 or strike <= 0 or option_type not in {"CALL", "PUT"}:
                    continue
                pair = grouped.setdefault((expiry, strike), {})
                if option_type in pair:
                    pair[option_type] = {}
                else:
                    pair[option_type] = quote
            candidates = []
            for (expiry, strike), pair in grouped.items():
                if set(pair) != {"CALL", "PUT"} or not pair["CALL"] or not pair["PUT"]:
                    continue
                call_quote, put_quote = pair["CALL"], pair["PUT"]
                call_dte, put_dte = call_quote.get("dte_trading_days"), put_quote.get("dte_trading_days")
                if call_dte is None and put_dte is None:
                    dte = 999999
                elif call_dte is None or put_dte is None or int(call_dte) != int(put_dte) or int(call_dte) < 0:
                    continue
                else:
                    dte = int(call_dte)
                if (call_quote.get("scenario_id") != put_quote.get("scenario_id")
                        or call_quote.get("scenario_group_id") != put_quote.get("scenario_group_id")
                        or not call_quote.get("scenario_group_id")
                        or Decimal(str(call_quote.get("contract_multiplier", 0))) != Decimal(str(put_quote.get("contract_multiplier", 0)))):
                    continue
                call_iv = self._s4_iv_observations.get((expiry, "CALL", strike))
                put_iv = self._s4_iv_observations.get((expiry, "PUT", strike))
                if call_iv is None or put_iv is None:
                    continue
                try:
                    call_time = datetime.fromisoformat(str(call_quote["timestamp"]))
                    put_time = datetime.fromisoformat(str(put_quote["timestamp"]))
                except (KeyError, TypeError, ValueError):
                    continue
                call_age = (observed_at - call_time).total_seconds()
                put_age = (observed_at - put_time).total_seconds()
                iv_call_age = (observed_at - call_iv.observed_at).total_seconds()
                iv_put_age = (observed_at - put_iv.observed_at).total_seconds()
                if (min(call_age, put_age, iv_call_age, iv_put_age) < 0
                        or max(call_age, put_age, iv_call_age, iv_put_age) > max_age_seconds
                        or abs((call_time - put_time).total_seconds()) > max_pair_skew_seconds
                        or abs((call_iv.observed_at - put_iv.observed_at).total_seconds()) > max_pair_skew_seconds):
                    continue
                candidates.append((dte, abs(strike - spot), expiry, strike))
            if not candidates:
                selected = None
            else:
                _dte, _distance, expiry, strike = min(
                    candidates, key=lambda item: (item[0], item[1], item[2], item[3])
                )
                selected = self.snapshot_s4_straddle_greeks(
                    expiry=expiry, strike=strike, observed_at=observed_at,
                    max_age_seconds=max_age_seconds, max_pair_skew_seconds=max_pair_skew_seconds,
                )
                if selected is not None:
                    from types import SimpleNamespace
                    selected = SimpleNamespace(
                        expiry=expiry, strike=strike, dte_trading_days=_dte,
                        observed_at=selected.observed_at, delta=selected.delta,
                        gamma=selected.gamma, active_iv=selected.active_iv,
                        source=selected.source, instrument_ids=selected.instrument_ids,
                    )
            self._s4_atm_selection_cache_key = cache_key
            self._s4_atm_selection_cache_value = selected
            return selected
        except (TypeError, ValueError, ArithmeticError):
            self._s4_atm_selection_cache_key = None
            self._s4_atm_selection_cache_value = None
            return None

    def snapshot_s4_straddle_greeks(
        self, *, expiry: str, strike: Decimal, observed_at: datetime,
        max_age_seconds: int = 5, max_pair_skew_seconds: int = 1,
    ) -> Any | None:
        """Return exact same-expiry/strike synthetic CALL+PUT aggregate Greeks."""
        from types import SimpleNamespace
        try:
            normalized_expiry = str(expiry).replace("-", "")[:8]
            exact_strike = Decimal(str(strike))
            if (
                len(normalized_expiry) != 8 or exact_strike <= 0
                or observed_at.tzinfo is None or max_age_seconds < 0
            ):
                return None
            pair = {}
            for quote in self._option_quote_cache.values():
                if (
                    quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                    or str(quote.get("expiry", "")).replace("-", "")[:8] != normalized_expiry
                    or Decimal(str(quote.get("strike", 0))) != exact_strike
                    or quote.get("delta") is None or quote.get("gamma") is None
                    or Decimal(str(quote.get("contract_multiplier", 0))) <= 0
                ):
                    continue
                option_type = str(quote.get("option_type", "")).upper()
                if option_type in {"CALL", "PUT"}:
                    if option_type in pair:
                        return None
                    pair[option_type] = quote
            if set(pair) != {"CALL", "PUT"}:
                return None
            call, put = pair["CALL"], pair["PUT"]
            call_at, put_at = call["timestamp"], put["timestamp"]
            if (
                call_at.tzinfo is None or put_at.tzinfo is None
                or call_at > observed_at or put_at > observed_at
                or (observed_at - call_at).total_seconds() > max_age_seconds
                or (observed_at - put_at).total_seconds() > max_age_seconds
                or abs((call_at - put_at).total_seconds()) > max_pair_skew_seconds
                or Decimal(str(call["contract_multiplier"])) != Decimal(str(put["contract_multiplier"]))
                or not call.get("scenario_id")
                or call.get("scenario_id") != put.get("scenario_id")
                or not call.get("scenario_group_id")
                or call.get("scenario_group_id") != put.get("scenario_group_id")
            ):
                return None
            call_iv_observation = self._s4_iv_observations.get((normalized_expiry, "CALL", exact_strike))
            put_iv_observation = self._s4_iv_observations.get((normalized_expiry, "PUT", exact_strike))
            if (
                call_iv_observation is None or put_iv_observation is None
                or call_iv_observation.source != SYNTHETIC_SOURCE
                or put_iv_observation.source != SYNTHETIC_SOURCE
                or call_iv_observation.observed_at > observed_at
                or put_iv_observation.observed_at > observed_at
                or (observed_at - call_iv_observation.observed_at).total_seconds() > max_age_seconds
                or (observed_at - put_iv_observation.observed_at).total_seconds() > max_age_seconds
                or abs((call_iv_observation.observed_at - put_iv_observation.observed_at).total_seconds()) > max_pair_skew_seconds
            ):
                return None
            return SimpleNamespace(
                expiry=normalized_expiry, strike=exact_strike,
                observed_at=max(call_at, put_at),
                delta=Decimal(str(call["delta"])) + Decimal(str(put["delta"])),
                gamma=Decimal(str(call["gamma"])) + Decimal(str(put["gamma"])),
                active_iv=(Decimal(str(call_iv_observation.implied_volatility)) + Decimal(str(put_iv_observation.implied_volatility))) / Decimal("2"),
                source="SYNTHETIC:DERIVED_SCENARIO",
                instrument_ids=(call["instrument_id"], put["instrument_id"]),
            )
        except (KeyError, TypeError, ValueError, ArithmeticError):
            return None

    def set_tick(self, tick: Any) -> None:
        self._tick = tick
        observed = datetime.fromisoformat(tick.timestamp)
        instrument_id = str(getattr(tick, "instrument_id", "") or "")
        if instrument_id.startswith("SYNTHETIC_CONTRACT:"):
            try:
                bid = Decimal(str(tick.bid_price))
                ask = Decimal(str(tick.ask_price))
                last = Decimal(str(tick.last_price))
                if bid > 0 and ask >= bid and last > 0:
                    self._option_quote_cache[instrument_id] = {
                        "instrument_id": instrument_id,
                        "option_type": str(tick.option_type).upper(),
                        "strike": Decimal(str(tick.strike_price)),
                        "expiry": str(tick.expiry),
                        "bid": bid,
                        "ask": ask,
                        "last": last,
                        "timestamp": observed,
                        "contract_multiplier": Decimal(str(getattr(tick, "contract_multiplier", 0))),
                        "delta": (Decimal(str(tick.delta)) if getattr(tick, "delta", None) is not None else None),
                        "gamma": (Decimal(str(tick.gamma)) if getattr(tick, "gamma", None) is not None else None),
                        "scenario_id": str(getattr(tick, "scenario_id", "") or ""),
                        "scenario_group_id": str(getattr(tick, "scenario_group_id", "") or ""),
                        "dte_trading_days": (int(tick.dte_trading_days) if getattr(tick, "dte_trading_days", None) is not None else None),
                        "volume": max(1, int(getattr(tick, "volume", 1) or 1)),
                        "bid_quantity": max(1, int(getattr(tick, "bid_quantity", 0) or 1)),
                        "ask_quantity": max(1, int(getattr(tick, "ask_quantity", 0) or 1)),
                        "source": "SYNTHETIC:DERIVED_SCENARIO",
                    }
            except (AttributeError, TypeError, ValueError):
                pass
        price = Decimal(str(tick.last_price))
        trading_date = observed.date()
        if self._track5_daily_context is None or self._track5_daily_context.trading_date != trading_date:
            spot = Decimal(str(tick.underlying_price))
            self.set_track5_daily_context(
                trading_date=trading_date,
                open_price=spot,
                previous_close=spot - self._track5_opening_gap_points,
            )
        volume = Decimal(str(max(1, tick.volume)))
        self._history.append((observed, price, volume))
        expiry = str(tick.expiry)
        strike = Decimal(str(tick.strike_price))
        # IV is reconstructed from the synthetic option quote model; this is
        # deliberately a synthetic source, not a claim of KIS IV evidence.
        moneyness = abs(float(strike) - float(tick.underlying_price)) / max(float(tick.underlying_price), 1.0)
        iv = Decimal(str(round(max(0.08, 0.18 + moneyness * 0.015), 6)))
        call_iv = iv + Decimal("0.04") if int(tick.seq_id) % 17 == 0 else iv
        put_iv = max(Decimal("0.08"), iv - Decimal("0.01")) if int(tick.seq_id) % 17 == 0 else iv
        self._iv[(expiry, "CALL", strike)] = call_iv
        self._iv[(expiry, "PUT", strike)] = put_iv
        raw_s4_iv = getattr(tick, "implied_volatility", None)
        if raw_s4_iv is not None and Decimal(str(raw_s4_iv)) > 0:
            s4_call_iv = s4_put_iv = Decimal(str(raw_s4_iv))
        else:
            s4_call_iv, s4_put_iv = call_iv, put_iv
        s4_expiry = expiry.replace("-", "")[:8]
        self._s4_iv_observations[(s4_expiry, "CALL", strike)] = Track2OptionIVObservation(
            symbol=str(getattr(tick, "instrument_id", "") or getattr(tick, "symbol", "SYNTHETIC_OPTION")),
            expiry=s4_expiry, option_type="CALL", strike=strike,
            implied_volatility=s4_call_iv, observed_at=observed, source=SYNTHETIC_SOURCE,
        )
        self._s4_iv_observations[(s4_expiry, "PUT", strike)] = Track2OptionIVObservation(
            symbol=str(getattr(tick, "instrument_id", "") or getattr(tick, "symbol", "SYNTHETIC_OPTION")),
            expiry=s4_expiry, option_type="PUT", strike=strike,
            implied_volatility=s4_put_iv, observed_at=observed, source=SYNTHETIC_SOURCE,
        )
        if raw_s4_iv is None:
            self._s4_atm_selection_cache_key = None
            self._s4_atm_selection_cache_value = None
        synthetic_symbol = instrument_id or str(getattr(tick, "symbol", "") or "SYNTHETIC_OPTION")
        self._iv_observations[(expiry, "CALL", strike)] = Track2OptionIVObservation(
            symbol=synthetic_symbol, expiry=expiry, option_type="CALL", strike=strike,
            implied_volatility=call_iv, observed_at=observed, source=SYNTHETIC_SOURCE,
        )
        self._iv_observations[(expiry, "PUT", strike)] = Track2OptionIVObservation(
            symbol=synthetic_symbol, expiry=expiry, option_type="PUT", strike=strike,
            implied_volatility=put_iv, observed_at=observed, source=SYNTHETIC_SOURCE,
        )
        spot = Decimal(str(tick.underlying_price))
        self._basis = spot * Decimal("0.0008")
        # Synthetic POC is derived from the generated underlying path. It is
        # only a test input for the synthetic environment.
        direction = Decimal("2") if int(tick.seq_id) % 17 == 0 else Decimal("0")
        self._poc = spot - direction
        prices = tuple(x[1] for x in self._history)
        volumes = tuple(x[2] for x in self._history)
        returns = tuple(abs(prices[i] / prices[i - 1] - 1) for i in range(1, len(prices)) if prices[i - 1])
        active = (sum(returns, Decimal("0")) / Decimal(len(returns))) if returns else Decimal("0")
        base = (sum(returns[-20:], Decimal("0")) / Decimal(len(returns[-20:]))) if returns[-20:] else active
        trigger = int(tick.seq_id) % 17 == 0
        bbw = tuple(max(p, price + Decimal("1")) for p in prices[-19:]) + (price,) if trigger else tuple(prices[-20:])
        current_volume = volume * Decimal("12") if trigger else volume
        vol_window = tuple(volumes[-19:]) + (current_volume,) if trigger else tuple(volumes[-20:])
        self._metrics = Track2MarketMetrics(
            bbw_window=bbw,
            volume_window=vol_window,
            active_vol=active,
            base_vol=base,
        )

    def get_iv(self, *, expiry: str, option_type: str, strike: Decimal) -> Decimal | None:
        from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
        try:
            exact_expiry = require_exact_option_expiry(expiry)
        except CanonicalOptionExpiryError:
            return None
        return self._iv.get((exact_expiry, str(option_type).upper(), Decimal(str(strike))))

    def get_observation(self, *, expiry: str, option_type: str, strike: Decimal) -> Track2OptionIVObservation | None:
        from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
        try:
            exact_expiry = require_exact_option_expiry(expiry)
        except CanonicalOptionExpiryError:
            return None
        return self._iv_observations.get((exact_expiry, str(option_type).upper(), Decimal(str(strike))))

    def get_track6_volatility(self, *, expiry: str, current_price: Decimal, observed_at: datetime, option_master: Any) -> Track6VolatilitySnapshot | None:
        metrics = self._metrics
        tick = self._tick
        if metrics is None or tick is None or metrics.base_vol is None or metrics.active_vol is None or metrics.base_vol <= 0:
            return None
        # DERIVED_SCENARIO only: the 10:00 observation is an explicit daily
        # volatility-spike regime. The baseline remains computed from the generated
        # market path; the spike is scenario metadata, not real KIS evidence.
        active = Decimal(str(metrics.active_vol))
        base = Decimal(str(metrics.base_vol))
        spike_window = observed_at.hour == 10 and observed_at.minute == 0
        if spike_window:
            active = max(active, base * Decimal("1.50"))
        identities = option_master.list_contract_identities(expiry=expiry)
        strikes = sorted({Decimal(str(i.strike)) for i in identities if str(getattr(i, "option_type", "")).upper() in {"CALL", "PUT"} and getattr(i, "strike", None) is not None})
        if not strikes:
            return None
        strike = min(strikes, key=lambda x: (abs(x - current_price), x))
        call_iv = self.get_iv(expiry=expiry, option_type="CALL", strike=strike)
        put_iv = self.get_iv(expiry=expiry, option_type="PUT", strike=strike)
        if call_iv is None or put_iv is None:
            return None
        return Track6VolatilitySnapshot(active_vol=active, base_vol=base, call_iv=call_iv, put_iv=put_iv, strike=strike, expiry=expiry, observed_at=observed_at, source=f"{SYNTHETIC_SOURCE}:track6-volatility-spike")

    def get_order_book(self, symbol: str) -> OptionOrderBookSnapshot | None:
        if self._tick is None or not symbol:
            return None
        if str(symbol).startswith("SYNTHETIC_CONTRACT:"):
            quote = self._option_quote_cache.get(str(symbol))
            if quote is None or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO":
                return None
            observed = quote.get("timestamp")
            raw_current = getattr(self._tick, "timestamp", None)
            current = raw_current if isinstance(raw_current, datetime) else datetime.fromisoformat(str(raw_current))
            if (not isinstance(observed, datetime) or observed.tzinfo is None
                    or current.tzinfo is None or observed > current
                    or current - observed > timedelta(seconds=self.max_quote_age_seconds)):
                return None
            bid_qty = Decimal(str(quote.get("bid_quantity", quote.get("volume", 1))))
            ask_qty = Decimal(str(quote.get("ask_quantity", quote.get("volume", 1))))
            bid = Decimal(str(quote["bid"]))
            ask = Decimal(str(quote["ask"]))
            asks = tuple(OptionOrderBookLevel(ask + Decimal("0.01") * i, ask_qty + Decimal(i * 2)) for i in range(5))
            bids = tuple(OptionOrderBookLevel(max(Decimal("0.01"), bid - Decimal("0.01") * i), bid_qty + Decimal(i * 2)) for i in range(5))
            return OptionOrderBookSnapshot(
                str(symbol), observed.strftime("%H:%M:%S"), asks, bids,
                f"{SYNTHETIC_SOURCE}:identity-bound", observed_at=observed,
            )
        # Non-synthetic symbols retain the legacy modelled book used by other
        # validation-only strategies; synthetic option IDs never fall back to it.
        mid = Decimal(str(self._tick.last_price))
        qty = Decimal(str(max(1, int(self._tick.volume))))
        trigger = int(self._tick.seq_id) % 17 == 0
        asks = tuple(OptionOrderBookLevel(mid + Decimal("0.01") * i, qty + Decimal(i * 2)) for i in range(1, 6))
        bid_base = qty * Decimal("8") if trigger else qty
        bids = tuple(OptionOrderBookLevel(max(Decimal("0.01"), mid - Decimal("0.01") * i), bid_base + Decimal(i * 4)) for i in range(1, 6))
        try:
            observed_at = datetime.fromisoformat(str(self._tick.timestamp))
        except (TypeError, ValueError):
            observed_at = None
        return OptionOrderBookSnapshot(
            symbol, self._tick.option_observed_hour, asks, bids, SYNTHETIC_SOURCE,
            observed_at=observed_at,
        )

    def get_poc(self, symbol: str) -> Decimal | None:
        return self._poc

    def get_basis(self, symbol: str) -> Decimal | None:
        return self._basis

    def get_metrics(self, symbol: str) -> Track2MarketMetrics | None:
        return self._metrics

    def get(self, *, symbol: str, observed_at: datetime, current_price: Decimal):
        window = tuple(x[1] for x in self._history)
        if not window:
            return None
        return type("SupportResistance", (), {
            "support": min(window[-20:]),
            "resistance": max(window[-20:]),
            "source": SYNTHETIC_SOURCE,
        })()

    def is_strategy_timed_out(self, strategy_id: str, observed_at: datetime) -> bool:
        return False

    def snapshot(self) -> RiskGuardStatusSnapshot:
        observed = datetime.fromisoformat(self._tick.timestamp) if self._tick is not None else (self._clock.now() if self._clock is not None else datetime.now())
        return RiskGuardStatusSnapshot(observed, True, False, SensorLevel.GREEN, SYNTHETIC_SOURCE, "SYNTHETIC-HS-V2")

    def upcoming(self, *, run_id: str, as_of) -> object | None:
        return type("SyntheticEvent", (), {"upcoming": True, "source": SYNTHETIC_SOURCE})()

    def event_risk(self, *, run_id: str, as_of) -> Track9EventRiskSnapshot:
        return Track9EventRiskSnapshot(Decimal("500000"), Decimal("100000"), SYNTHETIC_SOURCE)


class SyntheticTrack6VolatilitySource:
    validation_only = True
    provenance = VALIDATION_ONLY_PROVENANCE
    production_runtime_eligible = False
    identity_authority = "SYNTHETIC_ONLY"

    def __init__(self, runtime_source: SyntheticRuntimeSources, option_master: Any) -> None:
        self.runtime_source = runtime_source
        self.option_master = option_master
        self.source_manifest_sha256 = runtime_source.source_manifest_sha256
        self.scenario_id = runtime_source.scenario_id

    def snapshot(self, *, expiry: str, current_price: Decimal, observed_at: datetime):
        return self.runtime_source.get_track6_volatility(
            expiry=expiry, current_price=current_price, observed_at=observed_at, option_master=self.option_master
        )

    def reset_for_new_session(self, session_date) -> None:
        return None


class SyntheticEventRiskSource:
    validation_only = True
    provenance = VALIDATION_ONLY_PROVENANCE
    production_runtime_eligible = False
    identity_authority = "SYNTHETIC_ONLY"

    def __init__(self, source: SyntheticRuntimeSources) -> None:
        self.source = source
        self.source_manifest_sha256 = source.source_manifest_sha256
        self.scenario_id = source.scenario_id

    def snapshot(self, *, run_id: str, as_of) -> Track9EventRiskSnapshot:
        return self.source.event_risk(run_id=run_id, as_of=as_of)


class SyntheticOptionContractMaster(InMemoryOptionContractMaster):
    def get_expiry(self, symbol: str):
        identity = self.get_contract_identity(symbol)
        if identity is None or not identity.expiry:
            return None
        from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
        try:
            return require_exact_option_expiry(identity.expiry)
        except CanonicalOptionExpiryError:
            return None

    def find_contract_identity(self, expiry: str, option_type: str, strike: Decimal):
        from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
        try:
            exact_expiry = require_exact_option_expiry(expiry)
        except CanonicalOptionExpiryError:
            return None
        found = super().find_contract_identity(exact_expiry, option_type, strike)
        if found is not None:
            return found
        requested_strike = Decimal(str(strike))
        synthetic_id = f"SYN-{exact_expiry}-{str(option_type).upper()}-{requested_strike:.4f}"
        identity = KisOptionContractIdentity(
            shrn_iscd=synthetic_id,
            stnd_iscd=None,
            expiry=exact_expiry,
            option_type=str(option_type).upper(),
            strike=requested_strike,
            info_type="SYNTHETIC",
            contract_multiplier=Decimal("250000"),
        )
        self.register_contract_identity(identity)
        return identity



def build_synthetic_option_master_from_sources(
    sources: Iterable[tuple[str | Path, Any]],
) -> InMemoryOptionContractMaster:
    """Merge independently validated synthetic datasets into one synthetic Option Master.

    Each source must carry its own manifest-bound replay adapter. Conflicting
    identities fail closed; no Standard/KIS instrument identifiers are assigned.
    """
    source_items = tuple(sources)
    if not source_items:
        raise ValueError("SYNTHETIC_PORTFOLIO_OPTION_MASTER_SOURCES_REQUIRED")
    master = SyntheticOptionContractMaster(auto_load_kis_source=False)
    seen_roots: set[Path] = set()
    for dataset, adapter in source_items:
        root = Path(dataset).resolve()
        if (not root.is_dir() or adapter is None
                or not callable(getattr(adapter, "adapt_record", None))
                or Path(getattr(adapter, "root", "")).resolve() != root):
            raise ValueError("SYNTHETIC_PORTFOLIO_SOURCE_ADAPTER_DATASET_MISMATCH")
        if root in seen_roots:
            raise ValueError("SYNTHETIC_PORTFOLIO_SOURCE_DATASET_DUPLICATE")
        seen_roots.add(root)
        files = tuple(sorted(root.glob("*.jsonl")))
        if not files:
            raise ValueError("SYNTHETIC_PORTFOLIO_SOURCE_PARTITIONS_REQUIRED")
        for path in files:
            with path.open(encoding="utf-8") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    record_provenance = record.get("provenance")
                    accepted_source = getattr(adapter, "accepted_source", None)
                    if (record_provenance not in {"SYNTHETIC", "DERIVED_SCENARIO"}
                            and (not accepted_source or record.get("source") != accepted_source)):
                        raise ValueError("SYNTHETIC_PORTFOLIO_RECORD_PROVENANCE_REQUIRED")
                    adapted = adapter.adapt_record(record)
                    tick = adapted.get("tick") if isinstance(adapted, dict) else None
                    if not isinstance(tick, dict) or tick.get("validation_only") is not True:
                        raise ValueError("SYNTHETIC_PORTFOLIO_ADAPTED_TICK_REQUIRED")
                    synthetic_id = str(tick.get("synthetic_contract_id") or "")
                    if not synthetic_id.startswith("SYNTHETIC_CONTRACT:"):
                        raise ValueError("SYNTHETIC_PORTFOLIO_CONTRACT_NAMESPACE_REQUIRED")
                    from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
                    try:
                        exact_expiry = require_exact_option_expiry(str(tick.get("expiry", "")))
                    except CanonicalOptionExpiryError as exc:
                        raise ValueError("SYNTHETIC_PORTFOLIO_EXACT_EXPIRY_REQUIRED") from exc
                    metadata = adapted.get("scenario_metadata") or {}
                    if not isinstance(metadata, dict):
                        raise ValueError("SYNTHETIC_PORTFOLIO_SCENARIO_METADATA_INVALID")
                    identity = KisOptionContractIdentity(
                        shrn_iscd=synthetic_id,
                        stnd_iscd=None,
                        expiry=exact_expiry,
                        option_type=str(tick.get("option_type", "")).upper(),
                        strike=Decimal(str(tick.get("strike_price"))),
                        info_type="SYNTHETIC",
                        contract_multiplier=Decimal(str(tick.get("contract_multiplier", 0))),
                        instrument_family=str(metadata.get("instrument_family") or "STANDARD"),
                        product_series=str(metadata.get("product_series") or ""),
                    )
                    if (identity.option_type not in {"CALL", "PUT"}
                            or not identity.strike.is_finite() or identity.strike <= 0
                            or not identity.contract_multiplier.is_finite() or identity.contract_multiplier <= 0):
                        raise ValueError("SYNTHETIC_PORTFOLIO_CONTRACT_IDENTITY_INVALID")
                    existing = master.get_contract_identity(synthetic_id)
                    if existing is not None and existing != identity:
                        raise ValueError("SYNTHETIC_PORTFOLIO_OPTION_IDENTITY_CONFLICT")
                    if existing is None:
                        master.register_contract_identity(identity)
    if not master.list_contract_identities():
        raise ValueError("SYNTHETIC_PORTFOLIO_OPTION_MASTER_EMPTY")
    return master


def build_synthetic_option_master(
    dataset: str | Path, *, validation_only_adapter=None
) -> InMemoryOptionContractMaster:
    """Build a synthetic Option Master; adapter mode never assigns Standard IDs."""
    master = SyntheticOptionContractMaster(auto_load_kis_source=False)
    root = Path(dataset)
    if validation_only_adapter is not None and Path(validation_only_adapter.root).resolve() != root.resolve():
        raise ValueError("SYNTHETIC_REPLAY_ADAPTER_DATASET_MISMATCH")
    for path in sorted(root.glob("*.jsonl")):
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                record = json.loads(line)
                tick = record["tick"]
                if validation_only_adapter is not None:
                    record = validation_only_adapter.adapt_record(record)
                    tick = record["tick"]
                    synthetic_id = str(tick["synthetic_contract_id"])
                else:
                    synthetic_id = str(tick["instrument_id"])
                from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
                try:
                    exact_expiry = require_exact_option_expiry(str(tick.get("expiry", "")))
                except CanonicalOptionExpiryError:
                    # Legacy auxiliary records without exact dates are unavailable,
                    # not a source from which to synthesize an expiry.
                    continue
                identity = KisOptionContractIdentity(
                    shrn_iscd=synthetic_id,
                    stnd_iscd=None if validation_only_adapter is not None else str(tick["instrument_id"]),
                    expiry=exact_expiry,
                    option_type=str(tick["option_type"]),
                    strike=Decimal(str(tick["strike_price"])),
                    info_type="SYNTHETIC",
                    contract_multiplier=Decimal(str(tick["contract_multiplier"])),
                    instrument_family=(str(record.get("scenario_metadata", {}).get("instrument_family") or "STANDARD") if validation_only_adapter is not None else None),
                    product_series=(str(record.get("scenario_metadata", {}).get("product_series") or "") if validation_only_adapter is not None else None),
                )
                existing = master.get_contract_identity(synthetic_id)
                if existing is not None:
                    if existing == identity:
                        continue
                    raise ValueError("SYNTHETIC_OPTION_IDENTITY_CONFLICT")
                master.register_contract_identity(identity)
    return master


class SyntheticTradingCalendar:
    def is_trading_day(self, value: date) -> bool:
        return value.weekday() < 5

    def prev_trading_day(self, value: date) -> date:
        candidate = value - timedelta(days=1)
        while candidate.weekday() >= 5:
            candidate -= timedelta(days=1)
        return candidate

    def resolve_option_expiry(self, tick: Any) -> date:
        from contracts.option_expiry import CanonicalOptionExpiryError, require_exact_option_expiry
        raw = str(getattr(tick, "expiry", "") or "").strip()
        try:
            exact = require_exact_option_expiry(raw)
            return parse_trading_date(exact)
        except CanonicalOptionExpiryError as exc:
            raise ValueError("OPTION_EXPIRY_EXACT_DATE_REQUIRED") from exc


    def flags(self, observed_date: date, option_expiry: date | None):
        if option_expiry is None:
            return None, None, None
        return observed_date.weekday() == 0, observed_date == option_expiry, observed_date.weekday() == 4


__all__ = ["SYNTHETIC_SOURCE", "SyntheticRuntimeSources", "SyntheticEventRiskSource", "SyntheticTradingCalendar", "build_synthetic_option_master", "build_synthetic_option_master_from_sources"]
