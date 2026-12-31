"""Deterministic timestamp merge for validation-only multi-strategy replay."""
from __future__ import annotations

from dataclasses import dataclass, is_dataclass, replace
from copy import copy
from datetime import datetime
from decimal import Decimal
from heapq import merge
from itertools import groupby
from pathlib import Path
from typing import Any, Iterable

from environments.high_speed.replay_runner import HighSpeedReplayRunner


@dataclass(frozen=True)
class SyntheticPortfolioReplaySource:
    strategy_id: str
    dataset: Path
    adapter: Any

    def __init__(self, strategy_id: str, dataset: str | Path, adapter: Any) -> None:
        normalized_id = str(strategy_id or "").strip()
        root = Path(dataset).resolve()
        if not normalized_id or adapter is None or Path(getattr(adapter, "root", "")).resolve() != root:
            raise ValueError("SYNTHETIC_PORTFOLIO_REPLAY_SOURCE_INVALID")
        object.__setattr__(self, "strategy_id", normalized_id)
        object.__setattr__(self, "dataset", root)
        object.__setattr__(self, "adapter", adapter)


@dataclass(frozen=True)
class SyntheticPortfolioMarketBatch:
    timestamp: datetime
    anchor_tick: Any
    option_ticks: tuple[Any, ...]
    source_strategy_ids: tuple[str, ...]
    rebase_audit: tuple[tuple[str, str], ...] = ()
    anchor_strategy_id: str | None = None


class SyntheticPortfolioReplayTimeline:
    """Merge validated strategy datasets without fabricating a common spot path.

    Events sharing a timestamp must agree on the underlying price. Any source
    ordering, identity, or underlying conflict aborts the batch (fail-closed).
    """

    def __init__(
        self,
        sources: Iterable[SyntheticPortfolioReplaySource],
        *,
        anchor_strategy_id: str | None = None,
        rebase_to_anchor: bool = False,
        max_rebase_points: Decimal = Decimal("10"),
    ) -> None:
        self.sources = tuple(sources)
        if not self.sources:
            raise ValueError("SYNTHETIC_PORTFOLIO_REPLAY_SOURCES_REQUIRED")
        ids = [source.strategy_id for source in self.sources]
        roots = [source.dataset for source in self.sources]
        if len(ids) != len(set(ids)) or len(roots) != len(set(roots)):
            raise ValueError("SYNTHETIC_PORTFOLIO_REPLAY_SOURCE_DUPLICATE")
        self.anchor_strategy_id = str(anchor_strategy_id or "").strip() or None
        self.rebase_to_anchor = bool(rebase_to_anchor)
        self.max_rebase_points = Decimal(str(max_rebase_points))
        if not self.max_rebase_points.is_finite() or self.max_rebase_points <= 0:
            raise ValueError("SYNTHETIC_PORTFOLIO_MAX_REBASE_POINTS_INVALID")
        if self.rebase_to_anchor and self.anchor_strategy_id not in set(ids):
            raise ValueError("SYNTHETIC_PORTFOLIO_ANCHOR_STRATEGY_REQUIRED")
        if not self.rebase_to_anchor and self.anchor_strategy_id is not None:
            raise ValueError("SYNTHETIC_PORTFOLIO_ANCHOR_REQUIRES_EXPLICIT_REBASE_MODE")

    def _rebase_tick(self, tick: Any, *, target_spot: Decimal) -> tuple[Any, Decimal]:
        original_spot = Decimal(str(tick.underlying_price))
        shift = target_spot - original_spot
        if shift == 0:
            return tick, shift
        if abs(shift) > self.max_rebase_points:
            raise ValueError("SYNTHETIC_PORTFOLIO_REBASE_EXCEEDS_MAX_POINTS")
        try:
            delta = Decimal(str(tick.delta))
            gamma = Decimal(str(tick.gamma))
            if not delta.is_finite() or not gamma.is_finite():
                raise ValueError
            adjustment = delta * shift + Decimal("0.5") * gamma * shift * shift
            bid = Decimal(str(tick.bid_price)) + adjustment
            ask = Decimal(str(tick.ask_price)) + adjustment
            last = Decimal(str(tick.last_price)) + adjustment
            if (not bid.is_finite() or not ask.is_finite() or not last.is_finite()
                    or bid <= 0 or ask < bid or last <= 0):
                raise ValueError
        except (AttributeError, TypeError, ValueError, ArithmeticError) as exc:
            raise ValueError("SYNTHETIC_PORTFOLIO_REBASE_GREEKS_OR_QUOTES_INVALID") from exc
        updated_delta = delta + gamma * shift
        changes = {
            "underlying_price": target_spot,
            "bid_price": bid,
            "ask_price": ask,
            "last_price": last,
            "delta": updated_delta,
        }
        if is_dataclass(tick):
            return replace(tick, **changes), shift
        updated = copy(tick)
        for name, value in changes.items():
            setattr(updated, name, value)
        return updated, shift

    def _ordered_stream(self, source: SyntheticPortfolioReplaySource):
        previous: datetime | None = None
        runner = HighSpeedReplayRunner(source.dataset, synthetic_adapter=source.adapter)
        for tick in runner.events():
            try:
                observed = datetime.fromisoformat(str(tick.timestamp))
                underlying = Decimal(str(tick.underlying_price))
            except (AttributeError, TypeError, ValueError) as exc:
                raise ValueError("SYNTHETIC_PORTFOLIO_REPLAY_TICK_INVALID") from exc
            if observed.tzinfo is None or not underlying.is_finite() or underlying <= 0:
                raise ValueError("SYNTHETIC_PORTFOLIO_REPLAY_TIMESTAMP_OR_SPOT_INVALID")
            if previous is not None and observed < previous:
                raise ValueError("SYNTHETIC_PORTFOLIO_SOURCE_TIMESTAMP_ORDER_INVALID")
            previous = observed
            yield observed, source.strategy_id, tick

    def batches(self):
        streams = tuple(self._ordered_stream(source) for source in self.sources)
        ordered = merge(*streams, key=lambda item: (item[0], item[1]))
        for observed, group in groupby(ordered, key=lambda item: item[0]):
            rows = tuple(group)
            rebase_audit: dict[str, Decimal] = {}
            if self.rebase_to_anchor:
                available_strategy_ids = {row[1] for row in rows}
                selected_anchor_id = (
                    self.anchor_strategy_id
                    if self.anchor_strategy_id in available_strategy_ids
                    else min(available_strategy_ids)
                )
                anchor_spots = {
                    Decimal(str(tick.underlying_price))
                    for _, strategy_id, tick in rows
                    if strategy_id == selected_anchor_id
                }
                if len(anchor_spots) != 1:
                    raise ValueError("SYNTHETIC_PORTFOLIO_ANCHOR_TICK_CONFLICTED")
                target_spot = next(iter(anchor_spots))
                adjusted_rows = []
                for _, strategy_id, tick in rows:
                    if strategy_id == selected_anchor_id:
                        adjusted_rows.append((observed, strategy_id, tick))
                    else:
                        adjusted, shift = self._rebase_tick(tick, target_spot=target_spot)
                        adjusted_rows.append((observed, strategy_id, adjusted))
                        if shift:
                            prior_shift = rebase_audit.get(strategy_id)
                            if prior_shift is not None and prior_shift != shift:
                                raise ValueError("SYNTHETIC_PORTFOLIO_SOURCE_REBASE_NOT_UNIFORM")
                            rebase_audit[strategy_id] = shift
                rows = tuple(adjusted_rows)
            spots = {Decimal(str(row[2].underlying_price)) for row in rows}
            if len(spots) != 1:
                detail = ",".join(
                    f"{strategy_id}={tick.underlying_price}"
                    for _, strategy_id, tick in rows
                )
                raise ValueError(
                    f"SYNTHETIC_PORTFOLIO_UNDERLYING_PRICE_CONFLICT:{observed.isoformat()}:{detail}"
                )
            quote_by_id: dict[str, tuple] = {}
            for _, _, tick in rows:
                instrument_id = str(getattr(tick, "instrument_id", "") or "")
                if not instrument_id.startswith("SYNTHETIC_CONTRACT:"):
                    continue
                quote = (
                    str(getattr(tick, "expiry", "")),
                    str(getattr(tick, "option_type", "")).upper(),
                    str(getattr(tick, "strike_price", "")),
                    str(getattr(tick, "bid_price", "")),
                    str(getattr(tick, "ask_price", "")),
                    str(getattr(tick, "last_price", "")),
                    str(getattr(tick, "contract_multiplier", "")),
                    str(getattr(tick, "delta", "")),
                    str(getattr(tick, "gamma", "")),
                    str(getattr(tick, "scenario_id", "")),
                    str(getattr(tick, "scenario_group_id", "")),
                )
                prior = quote_by_id.get(instrument_id)
                if prior is not None and prior != quote:
                    raise ValueError("SYNTHETIC_PORTFOLIO_DUPLICATE_QUOTE_CONFLICT")
                quote_by_id[instrument_id] = quote
            yield SyntheticPortfolioMarketBatch(
                timestamp=observed,
                anchor_tick=next(
                    row[2] for row in rows
                    if row[1] == (selected_anchor_id if self.rebase_to_anchor else rows[0][1])
                ),
                option_ticks=tuple(row[2] for row in rows),
                source_strategy_ids=tuple(sorted({row[1] for row in rows})),
                rebase_audit=tuple(sorted((key, str(value)) for key, value in rebase_audit.items())),
                anchor_strategy_id=(selected_anchor_id if self.rebase_to_anchor else rows[0][1]),
            )

    @staticmethod
    def publish_batch(
        batch: SyntheticPortfolioMarketBatch, *, market: Any, runtime_sources: Any,
        context_tick: Any | None = None,
    ) -> None:
        if not str(getattr(runtime_sources, "source_name", "")).startswith("SYNTHETIC:"):
            raise ValueError("SYNTHETIC_PORTFOLIO_RUNTIME_SOURCE_REQUIRED")
        # Prime the complete timestamp in both source analytics and the Virtual
        # Market quote book before any strategy evaluates a source tick.
        quote_registrar = getattr(market, "register_replay_option_quote", None)
        if not callable(quote_registrar):
            raise TypeError("SYNTHETIC_PORTFOLIO_REPLAY_QUOTE_REGISTRAR_REQUIRED")
        for tick in batch.option_ticks:
            runtime_sources.prime_option_quote(tick)
            quote_registrar(
                symbol=str(tick.instrument_id),
                option_type=str(tick.option_type).upper(),
                strike=float(tick.strike_price),
                expiry=str(tick.expiry),
                bid=float(tick.bid_price),
                ask=float(tick.ask_price),
                last=float(tick.last_price),
                timestamp=str(tick.timestamp),
                contract_multiplier=float(tick.contract_multiplier),
                source="SYNTHETIC:DERIVED_SCENARIO",
            )
        # Preserve each source tick as a real replay event. Publishing only the
        # anchor tick hides non-anchor contract classes (notably S7 weekly ticks)
        # from StandardRuntimeInputProvider. All ticks in the batch have already
        # passed the shared-underlying and duplicate-quote checks.
        publisher = getattr(market, "publish_replay_tick", None)
        if not callable(publisher):
            raise TypeError("SYNTHETIC_PORTFOLIO_REPLAY_MARKET_PUBLISHER_REQUIRED")
        for tick in batch.option_ticks:
            # Quote-only sidecars prime the shared quote book only. Publishing them
            # would invoke quote-only strategy evaluation and could mutate strategy
            # state even though no order is routed.
            if (getattr(tick, "quote_only", False) is True
                    or getattr(tick, "last_price", None) is None
                    or getattr(tick, "volume", None) is None):
                continue
            runtime_sources.set_tick(tick)
            publisher(tick)
        if context_tick is not None:
            if str(getattr(context_tick, "timestamp", "")) != batch.timestamp.isoformat():
                raise ValueError("SYNTHETIC_PORTFOLIO_CONTEXT_TICK_TIMESTAMP_MISMATCH")
            # Multi-source publishing leaves the source provider on whichever
            # strategy tick happened to be last. Restore the explicit canonical
            # batch context without publishing/evaluating a duplicate strategy tick.
            runtime_sources.set_tick(context_tick)
