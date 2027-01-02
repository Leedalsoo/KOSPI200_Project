from __future__ import annotations
from contracts.trading_date import format_trading_date

from typing import Any

from contracts.track3_runtime_input_source import Track3RuntimeInputSource
from contracts.analytics import AnalyticsStatus
from core.domain.market_models import MarketState
from core.strategy.contracts import StrategyContext, StrategyInput, UnavailableStrategyPayload
from core.strategy.track3_statistical_arbitrage import Track3MarketInput
from application.composition.track3_analytics_provider import build_track3_analytics_snapshot


class Track3RuntimeInputProvider:
    """Materialize Track3 only from an injected authoritative source."""

    strategy_id = "Strategy_3_StatArb"

    def __init__(
        self, source: Track3RuntimeInputSource | None = None, *, validation_only_synthetic: bool = False
    ) -> None:
        self.source = source
        self.validation_only_synthetic = bool(validation_only_synthetic)

    def build(
        self,
        market_state: MarketState,
        *,
        account: Any | None = None,
        common_snapshot=None,
    ) -> StrategyContext:
        observed_at = market_state.as_of
        symbol = self._symbol(market_state)
        if self.source is None or not symbol:
            return self._unavailable("TRACK3_AUTHORITATIVE_SOURCE_REQUIRED")

        payload = self.source.get_input(symbol, observed_at)
        if payload is None:
            recent = tuple(getattr(getattr(self.source, "market", None), "recent_ticks", ()))
            if len(recent) <= 20:
                return self._unavailable("TRACK3_WARMUP_INSUFFICIENT_HISTORY")
            return self._unavailable("TRACK3_REQUIRED_AUTHORITATIVE_SOURCES_UNAVAILABLE")
        if payload.observed_at != observed_at:
            return self._unavailable("TRACK3_INPUT_TIMESTAMP_MISMATCH")
        if not payload.source.strip():
            return self._unavailable("TRACK3_INPUT_SOURCE_REQUIRED")
        if len(payload.spread_history) < 10:
            return self._unavailable("TRACK3_SPREAD_HISTORY_UNAVAILABLE")
        if payload.active_vol <= 0 or payload.base_vol <= 0:
            recent = tuple(getattr(getattr(self.source, "market", None), "recent_ticks", ()))
            if len(recent) <= 20:
                return self._unavailable("TRACK3_WARMUP_INSUFFICIENT_HISTORY")
            return self._unavailable("TRACK3_VOLATILITY_SOURCE_INVALID")
        if payload.total_fees < 0 or payload.premium_spent < 0:
            return self._unavailable("TRACK3_COST_SOURCE_INVALID")
        if not payload.options_legs:
            return self._unavailable("TRACK3_OPTION_LEGS_UNAVAILABLE")
        if payload.contract_multiplier is None or payload.contract_multiplier <= 0:
            return self._unavailable("TRACK3_CONTRACT_MULTIPLIER_UNAVAILABLE")

        tick = market_state.ticks[symbol]
        current_price = float(tick.price)
        common = None
        if account is not None:
            snapshot = account.snapshot() if callable(getattr(account, "snapshot", None)) else account
            balances = getattr(snapshot, "balances", {})
            pnl = balances.get("realized_pnl")
        else:
            pnl = None

        data = Track3MarketInput(
            spread_history=payload.spread_history,
            active_vol=payload.active_vol,
            base_vol=payload.base_vol,
            price_change_rate=payload.price_change_rate,
            bid_ask_spread=payload.bid_ask_spread,
            gap_pct=payload.gap_pct,
            is_gap=payload.is_gap,
            time_str=observed_at.strftime("%H:%M:%S"),
            market_stable=payload.market_stable,
            spread_normalizing=payload.spread_normalizing,
            allow_size_up=payload.allow_size_up,
            current_pnl=float(pnl) if pnl is not None else 0.0,
            total_fees=payload.total_fees,
            premium_spent=payload.premium_spent,
            current_price=current_price,
            options_legs=payload.options_legs,
            contract_multiplier=payload.contract_multiplier,
            date_str=format_trading_date(observed_at.date()),
            spread_identity_verified=self.validation_only_synthetic,
            futures_identity_verified=self.validation_only_synthetic,
            cost_model_verified=self.validation_only_synthetic,
        )
        analytics = build_track3_analytics_snapshot(
            data,
            run_id=common_snapshot.run_id if common_snapshot is not None else f"{self.strategy_id}:{observed_at.isoformat()}",
            current_pnl=float(pnl) if pnl is not None else None,
            as_of=observed_at,
            common_snapshot=common_snapshot,
        )
        common_metric_keys = (
            "volatility.active",
            "volatility.base",
            "market.current_regime",
        )
        common_metrics = (
            tuple(common_snapshot.get(key) for key in common_metric_keys)
            if common_snapshot is not None and callable(getattr(common_snapshot, "get", None))
            else ()
        )
        common_analytics_status = (
            "AVAILABLE"
            if len(common_metrics) == len(common_metric_keys)
            and all(
                metric is not None
                and getattr(metric, "status", None) is AnalyticsStatus.AVAILABLE
                and getattr(metric, "value", None) is not None
                for metric in common_metrics
            )
            else "UNAVAILABLE"
        )
        # The current Track3 payload has no separately verified Futures identity
        # field. A generic source label or synthetic symbol is not authoritative
        # instrument-identity evidence, so this required source stays unavailable.
        data_status = {
            "track3": "AVAILABLE",
            "source": payload.source,
            "common_analytics": common_analytics_status,
            "authoritative_futures_identity": (
                "SYNTHETIC_VALIDATION_ONLY" if self.validation_only_synthetic else "UNAVAILABLE"
            ),
            "validation_only": self.validation_only_synthetic,
            "production_runtime_eligible": False,
            "identity_provenance": (
                "SYNTHETIC_VALIDATION_ONLY" if self.validation_only_synthetic else "UNAVAILABLE"
            ),
            "execution_totals": (
                "AVAILABLE"
                if payload.total_fees is not None and payload.premium_spent is not None
                else "UNAVAILABLE"
            ),
            "contract_multiplier": (
                "AVAILABLE"
                if payload.contract_multiplier is not None and payload.contract_multiplier > 0
                else "UNAVAILABLE"
            ),
        }
        return StrategyContext(
            market_state=market_state,
            strategy_id=self.strategy_id,
            input=StrategyInput(payload=data, data_status=data_status),
            analytics=analytics,
        )

    @staticmethod
    def _symbol(market_state: MarketState) -> str:
        return next(iter(market_state.ticks), "")

    @classmethod
    def _unavailable(cls, reason: str) -> StrategyContext:
        sources = (
            "market_stability",
            "spread_normalization",
            "position_sizing",
            "fee_ledger",
            "premium_attribution",
            "option_legs",
        )
        return StrategyContext(
            market_state=None,
            strategy_id=cls.strategy_id,
            input=StrategyInput(
                payload=UnavailableStrategyPayload(cls.strategy_id, sources, reason),
                data_status={source: "UNAVAILABLE" for source in sources},
            ),
        )
