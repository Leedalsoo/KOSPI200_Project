"""Independent Strategy 9: buy an ATM PUT+CALL pair for overnight insurance."""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, datetime, time
from decimal import Decimal
from typing import Sequence
from zoneinfo import ZoneInfo

from contracts.analytics import AnalyticsStatus
from contracts.types import (
    ExecutionLeg,
    MultiLegExecutionPlan,
    OptionInstrumentIdentity,
)
from core.strategy.contracts import (
    Signal,
    StrategyContext,
    StrategyFeatureRequirement,
    validate_strategy_features,
)
from core.strategy.strategy_execution_proposal import StrategyExecutionProposal
from core.strategy.track9_independent_policy import (
    ENTRY_EVALUATION_TIME,
    Track9AtmPair,
    Track9OpenLot,
    Track9OptionCandidate,
    Track9PolicyBlocked,
    Track9RuntimeInput,
    evaluate_track9_opening_move,
    is_track9_entry_evaluation_time,
    select_nearest_expiry_atm_pair,
)

_KST = ZoneInfo("Asia/Seoul")


@dataclass(frozen=True)
class Track9State:
    entry_date: date | None = None
    pair: Track9AtmPair | None = None
    entry_qty: int = 0
    put_entry_fill_price: Decimal | None = None
    call_entry_fill_price: Decimal | None = None
    exit_reason: str | None = None
    partial_open_lots: tuple[Track9OpenLot, ...] = ()
    state: str = "WAITING_ENTRY"


class Track9EventOvernightInsurance:
    """Independent ATM PUT+CALL overnight insurance; no S1 exposure linkage."""

    strategy_id = "track9_event_overnight_insurance"
    version = "3.0"
    ENTRY_TIME = ENTRY_EVALUATION_TIME
    CONFIGURABLE_PARAMETERS = ()

    def __init__(self, pair_quantity: int = 1,
                 opening_shock_threshold: Decimal = Decimal("0.01"),
                 ENTRY_TIME: time = ENTRY_EVALUATION_TIME,
                 TRAILING_PROFIT_GIVEBACK: Decimal = Decimal("0.30")) -> None:
        if isinstance(pair_quantity, bool) or pair_quantity <= 0:
            raise ValueError("TRACK9_PAIR_QUANTITY_MUST_BE_POSITIVE")
        threshold = Decimal(str(opening_shock_threshold))
        if not threshold.is_finite() or threshold != Decimal("0.01"):
            raise ValueError("TRACK9_OPENING_THRESHOLD_MUST_MATCH_APPROVED_P0")
        self.pair_quantity = int(pair_quantity)
        self.opening_shock_threshold = threshold
        # Legacy manifest fields are accepted for compatibility but never override P0.
        self.ENTRY_TIME = ENTRY_EVALUATION_TIME
        self.state = Track9State()
        self._exit_pending = False
        self._closed_group_ids: set[str] = set()
        self.validation_only_runtime = False

    @staticmethod
    def _as_kst(value: datetime) -> datetime | None:
        if value.tzinfo is None or value.utcoffset() is None:
            return None
        return value.astimezone(_KST)

    def initialize(self, context: StrategyContext) -> None:
        self.reset()
        self._restore_from_open_lots(self._runtime_input(context))

    def on_market_state(self, context: StrategyContext) -> None:
        return None

    def reset(self) -> None:
        self.state = Track9State()
        self._exit_pending = False
        self._closed_group_ids.clear()

    @staticmethod
    def _runtime_input(context: StrategyContext) -> Track9RuntimeInput | None:
        payload = context.input.payload if context.input is not None else None
        return payload if isinstance(payload, Track9RuntimeInput) else None

    @staticmethod
    def _provenance_ready(payload: Track9RuntimeInput) -> bool:
        sources = dict(payload.source_provenance)
        required = ("contract_identity", "contract_multiplier", "tradability", "option_quotes",
                    "previous_official_close", "next_session_official_open", "trading_calendar",
                    "account", "position", "risk_limits")
        return all(sources.get(key) in {"OFFICIAL", "SYNTHETIC"} for key in required)

    @staticmethod
    def _quotes_ready(payload: Track9RuntimeInput, pair: Track9AtmPair) -> bool:
        quotes = {item.instrument_id: item for item in payload.option_quotes}
        for candidate in (pair.put, pair.call):
            quote = quotes.get(candidate.symbol)
            if quote is None:
                return False
            if (quote.option_type != candidate.option_type or quote.expiry != candidate.expiry
                    or quote.strike != candidate.strike or quote.bid <= 0
                    or quote.ask < quote.bid or quote.last <= 0):
                return False
            if quote.observed_at.tzinfo is None or payload.as_of.tzinfo is None:
                return False
            age = (payload.as_of - quote.observed_at).total_seconds()
            if age < 0 or Decimal(str(age)) > payload.max_quote_age_seconds:
                return False
        return True

    def _restore_from_open_lots(self, payload: Track9RuntimeInput | None) -> None:
        if payload is None:
            return
        lots = tuple(item for item in payload.open_lots
                     if item.strategy_id == self.strategy_id and item.side.upper() == "BUY"
                     and item.remaining_quantity > 0)
        if not lots:
            return
        by_type: dict[str, list[Track9OpenLot]] = {}
        for item in lots:
            by_type.setdefault(item.option_type.upper(), []).append(item)
        if set(by_type) not in ({"PUT"}, {"CALL"}, {"PUT", "CALL"}):
            self.state = Track9State(state="RECONCILIATION_REQUIRED")
            return
        for kind_lots in by_type.values():
            if len({(x.instrument_id, x.expiry, x.strike, x.contract_multiplier) for x in kind_lots}) != 1:
                self.state = Track9State(state="RECONCILIATION_REQUIRED")
                return
        if len(by_type) == 1:
            partial_lots = tuple(next(iter(by_type.values())))
            self.state = Track9State(
                entry_date=min(x.executed_at for x in partial_lots).date(),
                entry_qty=sum(x.remaining_quantity for x in partial_lots),
                partial_open_lots=partial_lots,
                state="OVERNIGHT_INSURANCE_PARTIAL",
            )
            return
        put_lots, call_lots = by_type["PUT"], by_type["CALL"]
        put_lot, call_lot = put_lots[0], call_lots[0]
        put_quantity = sum(x.remaining_quantity for x in put_lots)
        call_quantity = sum(x.remaining_quantity for x in call_lots)
        if (put_lot.expiry != call_lot.expiry or put_lot.strike != call_lot.strike
                or put_lot.contract_multiplier != call_lot.contract_multiplier):
            self.state = Track9State(state="RECONCILIATION_REQUIRED")
            return
        if put_quantity != call_quantity:
            self.state = Track9State(
                entry_date=min(x.executed_at for x in lots).date(),
                entry_qty=max(put_quantity, call_quantity),
                partial_open_lots=lots,
                state="OVERNIGHT_INSURANCE_PARTIAL",
            )
            return
        put = Track9OptionCandidate(put_lot.instrument_id, put_lot.expiry, "PUT", put_lot.strike,
                                    "STANDARD", put_lot.contract_multiplier, True)
        call = Track9OptionCandidate(call_lot.instrument_id, call_lot.expiry, "CALL", call_lot.strike,
                                      "STANDARD", call_lot.contract_multiplier, True)
        pair = Track9AtmPair(put.expiry, put.strike, put, call, put.contract_multiplier)
        entry_date = min(x.executed_at for x in lots).date()

        def weighted_entry_price(items: tuple[Track9OpenLot, ...]) -> Decimal | None:
            if not items or any(x.entry_price is None for x in items):
                return None
            quantity = sum(x.remaining_quantity for x in items)
            if quantity <= 0:
                return None
            return sum(Decimal(str(x.entry_price)) * x.remaining_quantity for x in items) / quantity

        self.state = Track9State(
            entry_date=entry_date, pair=pair, entry_qty=put_quantity,
            put_entry_fill_price=weighted_entry_price(tuple(put_lots)),
            call_entry_fill_price=weighted_entry_price(tuple(call_lots)),
            state="OVERNIGHT_INSURANCE_ACTIVE",
        )

    def mark_exit_pending(self) -> None:
        self._exit_pending = True
        if self.state.pair is not None or self.state.partial_open_lots:
            self.state = replace(self.state, state="EXIT_PENDING")

    def on_execution_result(self, purpose: str, result: object) -> None:
        reports = tuple(getattr(result, "reports", ()) or ())
        group_id = str(
            getattr(result, "group_id", None)
            or next((getattr(item, "group_id", None) for item in reports
                     if getattr(item, "group_id", None)), "")
        )
        if purpose == "OVERNIGHT_INSURANCE":
            if group_id and group_id in self._closed_group_ids:
                return
            totals = {"put": 0, "call": 0}
            values = {"put": Decimal("0"), "call": Decimal("0")}
            seen_execution_ids: set[str] = set()
            canonical_execution_ids = {
                str(getattr(fill, "execution_id", "") or "")
                for item in reports
                for fill in tuple(getattr(item, "execution_fills", ()) or ())
                if getattr(fill, "execution_id", None)
            }
            orders_with_fill_events = {
                str(getattr(item, "client_order_id", "") or "")
                for item in reports
                if tuple(getattr(item, "execution_fills", ()) or ())
                and getattr(item, "client_order_id", None)
            }
            cumulative_reports: dict[tuple[str, str], tuple[int, Decimal]] = {}
            for index, item in enumerate(reports):
                leg_id = str(getattr(item, "leg_id", "") or "")
                if leg_id not in totals:
                    continue
                client_order_id = str(getattr(item, "client_order_id", "") or "")
                fills = tuple(getattr(item, "execution_fills", ()) or ())
                if fills:
                    for fill in fills:
                        execution_id = str(getattr(fill, "execution_id", "") or "")
                        if execution_id and execution_id in seen_execution_ids:
                            continue
                        if execution_id:
                            seen_execution_ids.add(execution_id)
                        quantity = int(getattr(
                            fill, "filled_quantity", getattr(fill, "quantity", 0),
                        ) or 0)
                        price = getattr(fill, "execution_price", None)
                        if quantity > 0 and price is not None:
                            totals[leg_id] += quantity
                            values[leg_id] += Decimal(str(price)) * quantity
                    continue
                execution_id = str(getattr(item, "execution_id", "") or "")
                if execution_id:
                    if execution_id in canonical_execution_ids or execution_id in seen_execution_ids:
                        continue
                    seen_execution_ids.add(execution_id)
                    quantity = int(getattr(item, "filled_quantity", 0) or 0)
                    price = getattr(item, "execution_price", None)
                    if quantity > 0 and price is not None:
                        totals[leg_id] += quantity
                        values[leg_id] += Decimal(str(price)) * quantity
                    continue
                quantity = int(getattr(item, "filled_quantity", 0) or 0)
                price = getattr(item, "execution_price", None)
                if quantity <= 0 or price is None:
                    continue
                order_key = (leg_id, client_order_id or f"__report_{index}")
                prior = cumulative_reports.get(order_key)
                if prior is None or quantity > prior[0]:
                    cumulative_reports[order_key] = (quantity, Decimal(str(price)))
            for (leg_id, client_order_id), (quantity, price) in cumulative_reports.items():
                if client_order_id in orders_with_fill_events:
                    continue
                totals[leg_id] += quantity
                values[leg_id] += price * quantity
            put_price = values["put"] / totals["put"] if totals["put"] else self.state.put_entry_fill_price
            call_price = values["call"] / totals["call"] if totals["call"] else self.state.call_entry_fill_price
            if bool(getattr(result, "group_complete", False)) and totals["put"] > 0 and totals["call"] > 0:
                self.state = replace(self.state, put_entry_fill_price=put_price,
                                     call_entry_fill_price=call_price, state="OVERNIGHT_INSURANCE_ACTIVE")
            elif totals["put"] > 0 or totals["call"] > 0:
                self.state = replace(self.state, put_entry_fill_price=put_price,
                                     call_entry_fill_price=call_price, state="OVERNIGHT_INSURANCE_PARTIAL")
            else:
                self.state = replace(self.state, state="RECONCILIATION_REQUIRED")
            return
        if purpose != "OVERNIGHT_INSURANCE_CLOSE" or not self._exit_pending:
            return
        if bool(getattr(result, "group_complete", False)) and bool(getattr(result, "position_flat", False)):
            self.state = replace(self.state, state="OVERNIGHT_INSURANCE_CLOSED")
            self._exit_pending = False
            if group_id:
                self._closed_group_ids.add(group_id)
        else:
            self.state = replace(self.state, state="EXIT_PENDING")

    def feature_requirements(self) -> Sequence[StrategyFeatureRequirement]:
        keys = ("price.last", "options.atm_call_strike", "options.atm_put_strike",
                "options.contract_multiplier", "options.track9_put_mark_price",
                "options.track9_call_mark_price")
        return tuple(StrategyFeatureRequirement(key, "tick", 1.0, frozenset({AnalyticsStatus.AVAILABLE}))
                     for key in keys)

    def _entry_signal(self, payload: Track9RuntimeInput) -> Sequence[Signal]:
        as_of_kst = self._as_kst(payload.as_of)
        if as_of_kst is None or not is_track9_entry_evaluation_time(as_of_kst.time()):
            return ()
        try:
            pair = select_nearest_expiry_atm_pair(
                payload.contract_candidates, underlying_price=payload.underlying_price,
                as_of_date=as_of_kst.date(),
            )
        except Track9PolicyBlocked:
            return ()
        if not self._quotes_ready(payload, pair):
            return ()
        self.state = Track9State(
            entry_date=as_of_kst.date(), pair=pair, entry_qty=self.pair_quantity,
            state="ENTRY_PENDING",
        )
        proposal = StrategyExecutionProposal(
            proposed_quantity=self.pair_quantity, asset_type="OPTION", side="BUY",
            track_id=self.strategy_id, tag_id="OVERNIGHT_INSURANCE_ENTRY",
            option_type="PUT", strike=pair.put.strike,
        )
        return (Signal(
            self.strategy_id, "ENTER_OVERNIGHT_ATM_PUT_CALL", 1.0,
            f"S9_P0_ENTRY:15:00;EXPIRY:{pair.expiry:%Y%m%d};ATM:{pair.strike};"
            f"PUT:{pair.put.symbol};CALL:{pair.call.symbol};QTY:{self.pair_quantity};"
            f"PROVENANCE:{payload.provenance};SCENARIO:{payload.scenario_id}",
            execution_proposal=proposal,
        ),)

    def _opening_exit_signal(self, payload: Track9RuntimeInput) -> Sequence[Signal]:
        if self.state.state != "OVERNIGHT_INSURANCE_ACTIVE" or self.state.pair is None:
            return ()
        as_of_kst = self._as_kst(payload.as_of)
        if as_of_kst is None or self.state.entry_date is None or as_of_kst.date() <= self.state.entry_date:
            return ()
        if not self._quotes_ready(payload, self.state.pair):
            return ()
        try:
            decision = evaluate_track9_opening_move(
                previous_official_close=payload.previous_official_close,
                next_session_official_open=payload.next_session_official_open,
            )
        except Track9PolicyBlocked:
            return ()
        reason = ("OPENING_MOVE_AT_OR_ABOVE_1PCT_CLOSE_INSURANCE" if decision.action == "CLOSE_INSURANCE"
                  else "OPENING_MOVE_BELOW_1PCT_STOP_LOSS")
        self.state = replace(self.state, state="EXIT_PENDING", exit_reason=reason)
        self._exit_pending = True
        proposal = StrategyExecutionProposal(
            proposed_quantity=self.state.entry_qty, asset_type="OPTION", side="SELL",
            track_id=self.strategy_id, tag_id="OVERNIGHT_INSURANCE_CLOSE",
            option_type="PUT", strike=self.state.pair.put.strike,
        )
        return (Signal(
            self.strategy_id, "CLOSE_OVERNIGHT_ATM_PUT_CALL", 1.0,
            f"{reason};MOVE:{decision.move};THRESHOLD:0.01;"
            f"PREVIOUS_CLOSE:{payload.previous_official_close};"
            f"NEXT_OPEN:{payload.next_session_official_open};SCENARIO:{payload.scenario_id}",
            execution_proposal=proposal,
        ),)

    def _partial_opening_exit_signal(self, payload: Track9RuntimeInput) -> Sequence[Signal]:
        as_of_kst = self._as_kst(payload.as_of)
        if as_of_kst is None or self.state.entry_date is None or as_of_kst.date() <= self.state.entry_date:
            return ()
        lots = tuple(x for x in payload.open_lots
                     if x.strategy_id == self.strategy_id and x.side.upper() == "BUY"
                     and x.remaining_quantity > 0)
        if not lots:
            return ()
        identities = {(x.instrument_id, x.option_type.upper(), x.expiry, x.strike,
                       x.contract_multiplier) for x in lots}
        if not identities or len(identities) > 2:
            return ()
        option_types = {identity[1] for identity in identities}
        if not option_types.issubset({"PUT", "CALL"}) or len(option_types) != len(identities):
            return ()
        if len({(expiry, strike, multiplier) for _instrument, _kind, expiry, strike, multiplier in identities}) != 1:
            return ()
        quotes = {item.instrument_id: item for item in payload.option_quotes}
        for instrument_id, option_type, expiry, strike, _multiplier in identities:
            quote = quotes.get(instrument_id)
            if (quote is None or quote.option_type.upper() != option_type or quote.expiry != expiry
                    or quote.strike != strike or quote.bid <= 0 or quote.ask < quote.bid or quote.last <= 0
                    or quote.observed_at.tzinfo is None or payload.as_of.tzinfo is None):
                return ()
            age = (payload.as_of - quote.observed_at).total_seconds()
            if age < 0 or Decimal(str(age)) > payload.max_quote_age_seconds:
                return ()
        option_type = lots[0].option_type.upper()
        strike = lots[0].strike
        try:
            decision = evaluate_track9_opening_move(
                previous_official_close=payload.previous_official_close,
                next_session_official_open=payload.next_session_official_open,
            )
        except Track9PolicyBlocked:
            return ()
        reason = ("OPENING_MOVE_AT_OR_ABOVE_1PCT_CLOSE_INSURANCE"
                  if decision.action == "CLOSE_INSURANCE" else "OPENING_MOVE_BELOW_1PCT_STOP_LOSS")
        self.state = replace(self.state, state="EXIT_PENDING", exit_reason=reason)
        self._exit_pending = True
        proposal = StrategyExecutionProposal(
            proposed_quantity=sum(x.remaining_quantity for x in lots), asset_type="OPTION",
            side="SELL", track_id=self.strategy_id, tag_id="OVERNIGHT_INSURANCE_CLOSE",
            option_type=option_type, strike=strike,
        )
        return (Signal(
            self.strategy_id, "CLOSE_OVERNIGHT_PARTIAL_ATM_OPTION", 1.0,
            f"{reason};MOVE:{decision.move};THRESHOLD:0.01;"
            f"PREVIOUS_CLOSE:{payload.previous_official_close};"
            f"NEXT_OPEN:{payload.next_session_official_open};SCENARIO:{payload.scenario_id}",
            execution_proposal=proposal,
        ),)

    def _pending_exit_retry_signal(self, payload: Track9RuntimeInput) -> Sequence[Signal]:
        """Retry only the risk-reducing close for lots that are still open."""
        if self.state.state != "EXIT_PENDING":
            return ()
        lots = tuple(
            lot for lot in payload.open_lots
            if lot.strategy_id == self.strategy_id
            and lot.side.upper() == "BUY"
            and lot.remaining_quantity > 0
        )
        expected_instrument_ids: set[str] = set()
        if self.state.pair is not None:
            expected_instrument_ids.update((self.state.pair.put.symbol, self.state.pair.call.symbol))
        expected_instrument_ids.update(lot.instrument_id for lot in self.state.partial_open_lots)
        if expected_instrument_ids:
            lots = tuple(lot for lot in lots if lot.instrument_id in expected_instrument_ids)
        expected_group_ids = {
            lot.group_id for lot in self.state.partial_open_lots
            if getattr(lot, "group_id", None)
        }
        payload_group_ids = {
            getattr(lot, "group_id", None) for lot in lots
            if getattr(lot, "group_id", None)
        }
        if expected_group_ids and payload_group_ids:
            lots = tuple(lot for lot in lots if getattr(lot, "group_id", None) in expected_group_ids)
        if not lots:
            return ()
        proposal = StrategyExecutionProposal(
            proposed_quantity=sum(lot.remaining_quantity for lot in lots),
            asset_type="OPTION",
            side="SELL",
            track_id=self.strategy_id,
            tag_id="OVERNIGHT_INSURANCE_CLOSE",
            option_type=lots[0].option_type.upper(),
            strike=lots[0].strike,
        )
        reason = self.state.exit_reason or "S9_EXIT_PENDING_RETRY"
        return (Signal(
            strategy_id=self.strategy_id,
            direction="SELL",
            confidence=1.0,
            reason=f"{reason};EXIT_PENDING_RETRY;OPEN_LOTS:{len(lots)};SCENARIO:{payload.scenario_id}",
            execution_proposal=proposal,
        ),)

    def evaluate(self, context: StrategyContext) -> Sequence[Signal]:
        if context.strategy_id != self.strategy_id:
            return ()
        payload = self._runtime_input(context)
        if payload is None:
            return ()
        # A rejected or partially completed close remains EXIT_PENDING. Retry
        # only SELL against current open lots; do not depend on entry analytics,
        # and never recreate a missing BUY leg. Final admission still checks
        # live quotes, freshness, positions, and pending close quantities.
        if self.state.state == "EXIT_PENDING":
            return self._pending_exit_retry_signal(payload)
        if not self._provenance_ready(payload) or context.analytics is None:
            return ()
        metrics = validate_strategy_features(self.feature_requirements(), context.analytics)
        if any(metric.status is not AnalyticsStatus.AVAILABLE or metric.value is None for metric in metrics):
            return ()
        if self.state.state == "WAITING_ENTRY":
            return self._entry_signal(payload)
        if self.state.state == "OVERNIGHT_INSURANCE_CLOSED":
            as_of_kst = self._as_kst(payload.as_of)
            if as_of_kst is not None and as_of_kst.time() == self.ENTRY_TIME:
                self.state = Track9State()
                return self._entry_signal(payload)
            return ()
        if self.state.state == "OVERNIGHT_INSURANCE_ACTIVE":
            return self._opening_exit_signal(payload)
        if self.state.state == "OVERNIGHT_INSURANCE_PARTIAL":
            return self._partial_opening_exit_signal(payload)
        return ()

    def build_execution_plan(self, group_id: str, *, proposal: StrategyExecutionProposal) -> MultiLegExecutionPlan:
        if proposal.asset_type != "OPTION" or proposal.track_id != self.strategy_id:
            raise ValueError("TRACK9_OPTION_EXECUTION_PROPOSAL_REQUIRED")
        pair = self.state.pair
        if pair is None or self.state.entry_qty <= 0:
            raise ValueError("TRACK9_INDEPENDENT_PAIR_STATE_REQUIRED")
        side = str(proposal.side or "").upper()
        if side != "BUY":
            raise ValueError("TRACK9_ENTRY_MUST_BE_BUY_BUY")
        def identity(candidate: Track9OptionCandidate) -> OptionInstrumentIdentity:
            return OptionInstrumentIdentity(
                instrument_id=candidate.symbol, symbol=candidate.symbol,
                expiry=candidate.expiry.strftime("%Y%m%d"), option_type=candidate.option_type,
                strike=candidate.strike, contract_multiplier=candidate.contract_multiplier,
                identity_source="SYNTHETIC:DERIVED_SCENARIO",
            )
        return MultiLegExecutionPlan(
            group_id=group_id, strategy_id=self.strategy_id,
            purpose="OVERNIGHT_INSURANCE",
            legs=(
                ExecutionLeg("put", "BUY", self.state.entry_qty, "PUT", pair.put.strike,
                             position_role="OVERNIGHT_INSURANCE", instrument_identity=identity(pair.put)),
                ExecutionLeg("call", "BUY", self.state.entry_qty, "CALL", pair.call.strike,
                             position_role="OVERNIGHT_INSURANCE", instrument_identity=identity(pair.call)),
            ),
            strategy_code_version=self.version,
        )


__all__ = ("Track9EventOvernightInsurance", "Track9State")
