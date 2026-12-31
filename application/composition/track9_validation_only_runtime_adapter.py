"""Manifest-bound S9 synthetic Runtime input, quote freshness and Virtual order gate."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from threading import RLock
from typing import Any

from application.composition.s9_validation_only_durable_state_store import (
    S9ValidationOnlyDurableStateStore,
)
from application.composition.track9_validation_only_contract_adapter import (
    Track9SyntheticContractProfile,
)
from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
from contracts.order_quantity_limit import require_order_quantity_within_selected_limit
from core.strategy.track9_independent_policy import (
    Track9OpenLot,
    Track9RuntimeInput,
    Track9SyntheticQuote,
    select_nearest_expiry_atm_pair,
)

STRATEGY_ID = "track9_event_overnight_insurance"
SYNTHETIC_ID_PREFIX = "SYNTHETIC_CONTRACT:S9-"
MANIFEST_SCHEMA = "q25-a2-1-s6-syn-evt-manifest-v1"


@dataclass(frozen=True)
class S9ValidationEvidence:
    scenario_id: str
    manifest_sha256: str
    dataset_sha256: str
    contract_profile_sha256: str
    risk_profile_sha256: str
    initial_capital_krw: int
    max_gross_premium_krw: int
    max_loss_krw: int
    max_quantity_per_leg: int
    max_concurrent_groups: int
    max_quote_age_seconds: Decimal


class Track9ValidationOnlyRuntimeAdapter:
    """Supplies only DERIVED_SCENARIO inputs to the registered S9 StrategyHub path."""

    def __init__(self, *, dataset: str | Path, manifest_path: str | Path,
                 contract_profile_path: str | Path, risk_profile_path: str | Path,
                 durable_state_store_path: str | Path | None = None) -> None:
        self.dataset = Path(dataset).resolve()
        self.manifest_path = Path(manifest_path).resolve()
        self.contract_profile_path = Path(contract_profile_path).resolve()
        self.risk_profile_path = Path(risk_profile_path).resolve()
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.contract_profile = Track9SyntheticContractProfile.load(self.contract_profile_path)
        self.risk_profile = json.loads(self.risk_profile_path.read_text(encoding="utf-8"))
        self._validate_inputs()
        self.manifest_sha256 = sha256(self.manifest_path.read_bytes()).hexdigest()
        self.dataset_sha256 = str(
            self.manifest.get("dataset_sha256") or self.manifest["output_sha256"]
        ).lower()
        self.contract_profile_sha256 = sha256(self.contract_profile_path.read_bytes()).hexdigest()
        self.risk_profile_sha256 = sha256(self.risk_profile_path.read_bytes()).hexdigest()
        limits = self.risk_profile["limits"]
        self.evidence = S9ValidationEvidence(
            scenario_id=str(self.manifest["scenario_id"]),
            manifest_sha256=self.manifest_sha256,
            dataset_sha256=self.dataset_sha256,
            contract_profile_sha256=self.contract_profile_sha256,
            risk_profile_sha256=self.risk_profile_sha256,
            initial_capital_krw=int(self.risk_profile["initial_capital_krw"]),
            max_gross_premium_krw=int(limits["max_gross_premium_krw"]),
            max_loss_krw=int(limits["max_loss_krw"]),
            max_quantity_per_leg=require_order_quantity_within_selected_limit(int(limits["max_quantity_per_leg"]), context="S9_MAX_QUANTITY_PER_LEG"),
            max_concurrent_groups=int(limits["max_concurrent_groups"]),
            max_quote_age_seconds=Decimal(str(limits["max_quote_age_seconds"])),
        )
        self.run_id = "UNBOUND"
        self._last_input: Track9RuntimeInput | None = None
        # Runtime-only reference; composition rebinds it after checkpoint restore.
        self._position_lot_store: Any = None
        state_store_path = (
            Path(durable_state_store_path).resolve()
            if durable_state_store_path is not None
            else self.manifest_path.with_suffix('.s9-validation-state.sqlite3')
        )
        self.durable_state_store = S9ValidationOnlyDurableStateStore(state_store_path)
        self._reserved: dict[str, Decimal] = {
            key: Decimal(value)
            for key, value in self.durable_state_store.active_reservations().items()
        }
        # Protects the in-process audit list; SQLite serializes durable reservation
        # capacity writes across independent store connections.
        self._reservation_lock = RLock()
        self.risk_audit_records: list[dict[str, Any]] = []

    @staticmethod
    def _parse_expiry(value: Any) -> date:
        text = str(value or "").replace("-", "")
        if len(text) != 8 or not text.isdigit():
            raise ValueError("S9_SYNTHETIC_EXACT_EXPIRY_REQUIRED")
        return date(int(text[:4]), int(text[4:6]), int(text[6:8]))

    def _validate_inputs(self) -> None:
        m, r = self.manifest, self.risk_profile
        if (m.get("schema_version") != MANIFEST_SCHEMA
                or m.get("source_type") != "DERIVED_SCENARIO"
                or m.get("provenance") != "DERIVED_SCENARIO"
                or m.get("synthetic") is not True
                or m.get("validation_only") is not True
                or m.get("runtime_eligible") is not False
                or m.get("production_runtime_eligible") is not False
                or m.get("identity_source_status") != "BLOCKED_IDENTITY_OWNER_UNRESOLVED"
                or m.get("expiry_is_authoritative") is not False
                or m.get("strategy_id") != STRATEGY_ID
                or m.get("orders_allowed") is not False):
            raise ValueError("S9_VALIDATION_MANIFEST_INVALID")
        output_path = str(m.get("output_path") or "")
        output = (Path.cwd() / output_path).resolve()
        if output.parent != self.dataset or not output.is_file():
            raise ValueError("S9_VALIDATION_DATASET_PATH_MISMATCH")
        output_files = m.get("output_files")
        if output_files is not None:
            if not isinstance(output_files, list) or not output_files:
                raise ValueError("S9_VALIDATION_OUTPUT_FILES_INVALID")
            verified_files: list[tuple[str, str, int, int]] = []
            total_rows = 0
            primary_entry = None
            for entry in output_files:
                if not isinstance(entry, dict):
                    raise ValueError("S9_VALIDATION_OUTPUT_FILE_ENTRY_INVALID")
                relative = str(entry.get("path") or "")
                if not relative or Path(relative).name != relative:
                    raise ValueError("S9_VALIDATION_OUTPUT_FILE_PATH_INVALID")
                candidate = (self.dataset / relative).resolve()
                if candidate.parent != self.dataset or not candidate.is_file():
                    raise ValueError("S9_VALIDATION_OUTPUT_FILE_PATH_INVALID")
                expected_sha = str(entry.get("sha256") or "").lower()
                expected_bytes = entry.get("bytes")
                expected_rows = entry.get("rows")
                if (len(expected_sha) != 64 or not isinstance(expected_bytes, int)
                        or not isinstance(expected_rows, int)):
                    raise ValueError("S9_VALIDATION_OUTPUT_FILE_ENTRY_INVALID")
                actual_sha = sha256(candidate.read_bytes()).hexdigest()
                actual_rows = sum(1 for line in candidate.open(encoding="utf-8") if line.strip())
                if (actual_sha != expected_sha or candidate.stat().st_size != expected_bytes
                        or actual_rows != expected_rows):
                    raise ValueError("S9_VALIDATION_OUTPUT_FILE_EVIDENCE_MISMATCH")
                verified_files.append((relative, actual_sha, expected_bytes, actual_rows))
                total_rows += actual_rows
                if candidate == output:
                    primary_entry = (actual_sha, expected_bytes, actual_rows)
            if primary_entry is None:
                raise ValueError("S9_VALIDATION_PRIMARY_OUTPUT_NOT_IN_FILE_SET")
            if (primary_entry[0] != str(m.get("output_sha256", "")).lower()
                    or primary_entry[1] != m.get("output_bytes")
                    or primary_entry[2] != m.get("rows")):
                raise ValueError("S9_VALIDATION_PRIMARY_OUTPUT_EVIDENCE_MISMATCH")
            dataset_digest = sha256("".join(
                f"{name}|{digest}|{size}|{count}\n"
                for name, digest, size, count in sorted(verified_files)
            ).encode("utf-8")).hexdigest()
            if (total_rows != m.get("dataset_rows")
                    or dataset_digest != str(m.get("dataset_sha256", "")).lower()):
                raise ValueError("S9_VALIDATION_DATASET_AGGREGATE_EVIDENCE_MISMATCH")
        else:
            digest = sha256(output.read_bytes()).hexdigest()
            if (digest != str(m.get("output_sha256", "")).lower()
                    or output.stat().st_size != m.get("output_bytes")):
                raise ValueError("S9_VALIDATION_DATASET_HASH_OR_SIZE_MISMATCH")
            rows = sum(1 for line in output.read_text(encoding="utf-8").splitlines() if line.strip())
            if rows != m.get("rows"):
                raise ValueError("S9_VALIDATION_DATASET_ROW_COUNT_MISMATCH")
        if (m.get("contract_profile_path") != self.contract_profile_path.relative_to(Path.cwd()).as_posix()
                or m.get("contract_profile_sha256") != sha256(self.contract_profile_path.read_bytes()).hexdigest()):
            raise ValueError("S9_VALIDATION_CONTRACT_PROFILE_BINDING_MISMATCH")
        if (m.get("risk_profile_path") != self.risk_profile_path.relative_to(Path.cwd()).as_posix()
                or m.get("risk_profile_sha256") != sha256(self.risk_profile_path.read_bytes()).hexdigest()):
            raise ValueError("S9_VALIDATION_RISK_PROFILE_BINDING_MISMATCH")
        required_false = ("runtime_eligible", "production_runtime_eligible", "allow_kis_api",
                          "allow_real_vts", "allow_live_orders", "allow_real_account",
                          "operational_config_mutated")
        if (r.get("provenance") != "SYNTHETIC" or r.get("validation_only") is not True
                or any(r.get(key) is not False for key in required_false)
                or r.get("risk_checks_enabled") is not True
                or r.get("virtual_broker_orders_allowed") is not True):
            raise ValueError("S9_VALIDATION_RISK_PROFILE_INVALID")
        limits = r.get("limits")
        if not isinstance(limits, dict):
            raise ValueError("S9_VALIDATION_RISK_LIMITS_REQUIRED")
        for key in ("max_gross_premium_krw", "max_loss_krw", "max_quantity_per_leg",
                    "max_concurrent_groups", "max_quote_age_seconds"):
            if Decimal(str(limits.get(key, 0))) <= 0:
                raise ValueError(f"S9_VALIDATION_RISK_LIMIT_INVALID:{key}")
        expected_policy = {
            "entry_evaluation_time": "15:00:00",
            "entry_evaluation_timezone": "Asia/Seoul",
            "entry_instrument_selection": "NEAREST_EXPIRY_SAME_STRIKE_ATM_PUT_CALL",
            "pair_quantity_per_leg": 1,
            "opening_move_threshold": "0.01",
            "opening_move_metric": "ABS((next_session_open-previous_close)/previous_close)",
            "at_or_above_threshold_action": "CLOSE_INSURANCE",
            "below_threshold_action": "STOP_LOSS",
            "trailing_profit_exit": "NOT_USED",
        }
        if m.get("strategy_code_version") != "3.0" or m.get("strategy_policy") != expected_policy:
            raise ValueError("S9_VALIDATION_STRATEGY_POLICY_BINDING_MISMATCH")
        official_status = m.get("official_data_status")
        if not isinstance(official_status, dict) or not official_status or any(value != "MISSING" for value in official_status.values()):
            raise ValueError("S9_OFFICIAL_DATA_MUST_REMAIN_EXPLICITLY_MISSING")
        refs = m.get("synthetic_reference_inputs")
        if (not isinstance(refs, dict) or Decimal(str(refs.get("previous_official_close", 0))) <= 0
                or Decimal(str(refs.get("next_session_official_open", 0))) <= 0):
            raise ValueError("S9_SYNTHETIC_OPEN_CLOSE_REFERENCE_REQUIRED")
        session_lineage = m.get("session_open_close_lineage")
        if session_lineage is not None:
            if not isinstance(session_lineage, dict) or not session_lineage:
                raise ValueError("S9_SESSION_OPEN_CLOSE_LINEAGE_INVALID")
            for trading_day, entry in session_lineage.items():
                if (len(str(trading_day)) != 8 or not str(trading_day).isdigit()
                        or not isinstance(entry, dict)):
                    raise ValueError("S9_SESSION_OPEN_CLOSE_LINEAGE_INVALID")
                for field in ("previous_official_close", "next_session_official_open"):
                    reference = entry.get(field)
                    if reference is None and field == "previous_official_close":
                        continue
                    if not isinstance(reference, dict):
                        raise ValueError("S9_SESSION_OPEN_CLOSE_REFERENCE_INVALID")
                    value = Decimal(str(reference.get("value", 0)))
                    observed = datetime.fromisoformat(str(reference.get("timestamp", "")))
                    if (not value.is_finite() or value <= 0 or observed.tzinfo is None
                            or not str(reference.get("provenance", "")).startswith("ASSUMED_SYNTHETIC_")):
                        raise ValueError("S9_SESSION_OPEN_CLOSE_REFERENCE_INVALID")
        candidate_universe = m.get("contract_universe_by_date")
        if candidate_universe is not None:
            if not isinstance(candidate_universe, dict):
                raise ValueError("S9_CONTRACT_UNIVERSE_BY_DATE_INVALID")
            for trading_day, symbols in candidate_universe.items():
                if (len(str(trading_day)) != 8 or not str(trading_day).isdigit()
                        or not isinstance(symbols, list) or len(symbols) != len(set(symbols))
                        or any(not str(symbol).startswith(SYNTHETIC_ID_PREFIX) for symbol in symbols)):
                    raise ValueError("S9_CONTRACT_UNIVERSE_BY_DATE_INVALID")
        accepted_scenarios = m.get("accepted_market_scenario_ids")
        if accepted_scenarios is not None:
            if (not isinstance(accepted_scenarios, list) or not accepted_scenarios
                    or str(m.get("scenario_id")) not in accepted_scenarios
                    or len(accepted_scenarios) != len(set(accepted_scenarios))):
                raise ValueError("S9_ACCEPTED_MARKET_SCENARIO_IDS_INVALID")
        disabled_dates = m.get("entry_disabled_dates", [])
        if (not isinstance(disabled_dates, list)
                or len(disabled_dates) != len(set(disabled_dates))
                or any(len(str(day)) != 8 or not str(day).isdigit() for day in disabled_dates)):
            raise ValueError("S9_ENTRY_DISABLED_DATES_INVALID")
        disabled_time = m.get("entry_disabled_time", "15:00:00")
        if (not isinstance(disabled_time, str) or len(disabled_time) != 8
                or disabled_time[2] != ":" or disabled_time[5] != ":"):
            raise ValueError("S9_ENTRY_DISABLED_TIME_INVALID")

    def bind_run_id(self, run_id: str) -> None:
        if not run_id or not str(run_id).strip():
            raise ValueError("S9_VALIDATION_RUN_ID_REQUIRED")
        if self.run_id != "UNBOUND" and self.run_id != str(run_id):
            raise ValueError("S9_VALIDATION_RUN_ID_ALREADY_BOUND")
        self.run_id = str(run_id)

    def bind_position_lot_store(self, position_lot_store: Any) -> None:
        if position_lot_store is None or not callable(getattr(position_lot_store, "open_lots", None)):
            raise ValueError("S9_VALIDATION_POSITION_LOT_STORE_REQUIRED")
        self._position_lot_store = position_lot_store

    def apply_to_strategy(self, strategy: Any, *, synthetic_sources: Any) -> None:
        if getattr(strategy, "strategy_id", None) != STRATEGY_ID:
            raise ValueError("S9_VALIDATION_STRATEGY_MISMATCH")
        if not str(getattr(synthetic_sources, "source_name", "")).startswith("SYNTHETIC:"):
            raise ValueError("S9_VALIDATION_SYNTHETIC_SOURCE_REQUIRED")
        strategy.validation_only_runtime = True

    def build_runtime_input(self, *, tick: Any, data: Any, market: Any,
                            option_master: Any, position_lot_store: Any) -> Track9RuntimeInput:
        if position_lot_store is not None:
            self.bind_position_lot_store(position_lot_store)
        tick_scenario = str(getattr(tick, "scenario_id", "") or "")
        accepted_scenarios = self.manifest.get("accepted_market_scenario_ids") or [self.evidence.scenario_id]
        if (getattr(tick, "validation_only", False) is not True
                or tick_scenario not in {str(item) for item in accepted_scenarios}):
            raise ValueError("S9_VALIDATION_TICK_SCENARIO_MISMATCH")
        as_of = datetime.fromisoformat(str(tick.timestamp))
        if as_of.tzinfo is None:
            raise ValueError("S9_VALIDATION_TICK_TIMESTAMP_TIMEZONE_REQUIRED")

        # The Standard Runtime Option Master can contain every strategy's
        # contracts. S9 must select only its own validation namespace and never
        # reinterpret another strategy's multiplier or identity as an S9 contract.
        s9_identities = tuple(
            identity for identity in option_master.list_contract_identities()
            if str(getattr(identity, "shrn_iscd", "") or "").startswith(SYNTHETIC_ID_PREFIX)
        )
        all_candidates = self.contract_profile.build_candidates(s9_identities)
        candidate_by_symbol = {item.symbol: item for item in all_candidates}
        universe_by_date = self.manifest.get("contract_universe_by_date")
        if isinstance(universe_by_date, dict):
            selected_symbols = set(universe_by_date.get(as_of.strftime("%Y%m%d"), ()))
            unknown_symbols = selected_symbols.difference(candidate_by_symbol)
            if unknown_symbols:
                raise ValueError("S9_VALIDATION_DATE_UNIVERSE_IDENTITY_MISSING")
            daily_candidates = tuple(item for item in all_candidates if item.symbol in selected_symbols)
        else:
            daily_candidates = all_candidates
        disabled_dates = set(self.manifest.get("entry_disabled_dates", ()))
        disabled_time = str(self.manifest.get("entry_disabled_time", "15:00:00"))
        candidates = (
            () if as_of.strftime("%Y%m%d") in disabled_dates
            and as_of.strftime("%H:%M:%S") == disabled_time
            else daily_candidates
        )

        open_lots: list[Track9OpenLot] = []
        if position_lot_store is not None:
            for lot in position_lot_store.open_lots():
                if (getattr(lot, "run_id", None) != self.run_id
                        or getattr(lot, "strategy_id", None) != STRATEGY_ID
                        or str(getattr(lot, "side", "")).upper() != "BUY"
                        or int(getattr(lot, "remaining_quantity", 0)) <= 0):
                    continue
                identity = getattr(lot, "instrument_identity", None)
                if identity is None:
                    raise ValueError("S9_VALIDATION_OPEN_LOT_IDENTITY_MISSING")
                instrument_id = str(lot.instrument_id)
                if instrument_id not in candidate_by_symbol:
                    raise ValueError("S9_VALIDATION_OPEN_LOT_CONTRACT_IDENTITY_MISSING")
                open_lots.append(Track9OpenLot(
                    strategy_id=STRATEGY_ID, instrument_id=instrument_id,
                    expiry=self._parse_expiry(identity.expiry),
                    option_type=str(identity.option_type).upper(),
                    strike=Decimal(str(identity.strike)),
                    remaining_quantity=int(lot.remaining_quantity), side=str(lot.side).upper(),
                    entry_price=Decimal(str(getattr(lot, "entry_price", "0") or "0")),
                    contract_multiplier=Decimal(str(lot.contract_multiplier)),
                    executed_at=lot.execution_timestamp,
                    group_id=str(getattr(lot, "group_id", "") or "") or None,
                ))

        quote_map = getattr(market, "option_quotes_by_instrument_id", {})
        # Keep today's quote universe available to analytics even when the
        # manifest explicitly disables a final-session re-entry at 15:00.
        quote_symbols = {item.symbol for item in daily_candidates}
        quote_symbols.update(item.instrument_id for item in open_lots)
        quotes: list[Track9SyntheticQuote] = []
        for symbol in sorted(quote_symbols):
            candidate = candidate_by_symbol[symbol]
            raw = quote_map.get(symbol) if isinstance(quote_map, dict) else None
            if not isinstance(raw, dict):
                continue
            try:
                observed = datetime.fromisoformat(str(raw["timestamp"]))
                quote = Track9SyntheticQuote(
                    instrument_id=str(raw["instrument_id"]),
                    option_type=str(raw["option_type"]).upper(),
                    strike=Decimal(str(raw["strike"])),
                    expiry=self._parse_expiry(raw["expiry"]),
                    bid=Decimal(str(raw["bid"])), ask=Decimal(str(raw["ask"])),
                    last=Decimal(str(raw["last"])), observed_at=observed,
                    source=str(raw["source"]),
                )
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("S9_VALIDATION_SYNTHETIC_QUOTE_INVALID") from exc
            age = (as_of - observed).total_seconds()
            if (quote.source != "SYNTHETIC:DERIVED_SCENARIO"
                    or quote.instrument_id != candidate.symbol
                    or quote.option_type != candidate.option_type
                    or quote.strike != candidate.strike or quote.expiry != candidate.expiry
                    or Decimal(str(raw.get("contract_multiplier", 0))) != candidate.contract_multiplier
                    or observed.tzinfo is None or age < 0
                    or quote.bid <= 0 or quote.ask < quote.bid or quote.last <= 0):
                raise ValueError("S9_VALIDATION_SYNTHETIC_QUOTE_IDENTITY_OR_FRESHNESS_INVALID")
            if Decimal(str(age)) > self.evidence.max_quote_age_seconds:
                continue
            quotes.append(quote)

        session_lineage = self.manifest.get("session_open_close_lineage")
        if isinstance(session_lineage, dict):
            session = session_lineage.get(as_of.strftime("%Y%m%d"), {})
            previous_ref = session.get("previous_official_close") if isinstance(session, dict) else None
            open_ref = session.get("next_session_official_open") if isinstance(session, dict) else None
            previous_close = (Decimal(str(previous_ref["value"]))
                              if isinstance(previous_ref, dict) else None)
            open_observed = (datetime.fromisoformat(str(open_ref["timestamp"]))
                             if isinstance(open_ref, dict) else None)
            next_open = (Decimal(str(open_ref["value"]))
                         if isinstance(open_ref, dict) and open_observed is not None
                         and as_of >= open_observed else None)
            previous_status = "SYNTHETIC" if previous_close is not None else "MISSING"
            open_status = "SYNTHETIC" if next_open is not None else "MISSING"
        else:
            refs = self.manifest["synthetic_reference_inputs"]
            previous_close = Decimal(str(refs["previous_official_close"]))
            next_open = Decimal(str(refs["next_session_official_open"]))
            previous_status = open_status = "SYNTHETIC"

        source_status = {
            "contract_identity": "SYNTHETIC", "contract_multiplier": "SYNTHETIC",
            "tradability": "SYNTHETIC", "option_quotes": "SYNTHETIC",
            "previous_official_close": previous_status,
            "next_session_official_open": open_status,
            "trading_calendar": "SYNTHETIC", "account": "SYNTHETIC",
            "position": "SYNTHETIC", "risk_limits": "SYNTHETIC",
        }
        provenance = tuple(source_status.items()) + tuple(
            (key, "MISSING") for key in self.manifest["official_data_status"]
        )
        runtime_input = Track9RuntimeInput(
            contract_candidates=tuple(candidates),
            underlying_price=Decimal(str(tick.underlying_price)), as_of=as_of,
            previous_official_close=previous_close,
            next_session_official_open=next_open,
            option_quotes=tuple(quotes), open_lots=tuple(open_lots), provenance="SYNTHETIC",
            source_provenance=provenance, scenario_id=self.evidence.scenario_id,
            manifest_sha256=self.evidence.manifest_sha256, dataset_sha256=self.evidence.dataset_sha256,
            contract_profile_sha256=self.evidence.contract_profile_sha256,
            risk_profile_sha256=self.evidence.risk_profile_sha256,
            max_quote_age_seconds=self.evidence.max_quote_age_seconds,
        )
        self._last_input = runtime_input
        return runtime_input

    def _current_open_lots(self) -> tuple[Track9OpenLot, ...]:
        if self._position_lot_store is None:
            return tuple(self._last_input.open_lots if self._last_input is not None else ())
        open_lots: list[Track9OpenLot] = []
        for lot in self._position_lot_store.open_lots():
            if (getattr(lot, "run_id", None) != self.run_id
                    or getattr(lot, "strategy_id", None) != STRATEGY_ID
                    or str(getattr(lot, "side", "")).upper() != "BUY"
                    or int(getattr(lot, "remaining_quantity", 0)) <= 0):
                continue
            identity = getattr(lot, "instrument_identity", None)
            instrument_id = str(getattr(lot, "instrument_id", "") or "")
            if identity is None or not instrument_id.startswith(SYNTHETIC_ID_PREFIX):
                raise ValueError("S9_VALIDATION_OPEN_LOT_IDENTITY_MISSING")
            open_lots.append(Track9OpenLot(
                strategy_id=STRATEGY_ID, instrument_id=instrument_id,
                expiry=self._parse_expiry(identity.expiry),
                option_type=str(identity.option_type).upper(),
                strike=Decimal(str(identity.strike)),
                remaining_quantity=int(lot.remaining_quantity),
                side=str(lot.side).upper(),
                entry_price=Decimal(str(getattr(lot, "entry_price", "0") or "0")),
                contract_multiplier=Decimal(str(lot.contract_multiplier)),
                executed_at=lot.execution_timestamp,
                group_id=str(getattr(lot, "group_id", "") or "") or None,
            ))
        return tuple(open_lots)

    def validate_group_with_position_lot_store(
        self,
        plan: Any,
        prepared: list[tuple],
        *,
        position_lot_store: Any,
    ) -> None:
        """Validate against the authoritative live PositionLotStore."""
        self.bind_position_lot_store(position_lot_store)
        self.validate_group(plan, prepared)

    def validate_group(self, plan: Any, prepared: list[tuple]) -> None:
        if getattr(plan, "strategy_id", None) != STRATEGY_ID:
            raise ValueError("S9_VALIDATION_ORDER_SCOPE_INVALID")
        purpose = str(getattr(plan, "purpose", "") or "")
        if purpose == "OVERNIGHT_INSURANCE" and self.durable_state_store.recovery_required:
            # A restored unresolved reservation is a validation denial, not a
            # process-fatal runtime error. The bridge records a REJECTED report;
            # the reservation remains until the actual group is flat/released.
            raise ValueError("S9_DURABLE_RECOVERY_RECONCILIATION_REQUIRED")
        group_id = str(getattr(plan, "group_id", "") or "")
        if not group_id or not prepared:
            raise ValueError("S9_VALIDATION_GROUP_REQUIRED")
        expected_types = {"PUT", "CALL"}
        if purpose == "OVERNIGHT_INSURANCE" and self._last_input is None:
            raise ValueError("S9_VALIDATION_RUNTIME_INPUT_REQUIRED")
        if purpose == "OVERNIGHT_INSURANCE_CLOSE" and self._last_input is None and self._position_lot_store is None:
            raise ValueError("S9_VALIDATION_RUNTIME_INPUT_REQUIRED")
        expected_symbols: dict[str, str] = {}
        expected_lots: dict[str, list[Track9OpenLot]] = {}
        if purpose == "OVERNIGHT_INSURANCE":
            pair = select_nearest_expiry_atm_pair(
                self._last_input.contract_candidates,
                underlying_price=self._last_input.underlying_price,
                as_of_date=self._last_input.as_of.date(),
            )
            expected_symbols = {"PUT": pair.put.symbol, "CALL": pair.call.symbol}
        elif purpose == "OVERNIGHT_INSURANCE_CLOSE":
            lots = self._current_open_lots()
            if any(item.group_id is not None for item in lots):
                lots = tuple(item for item in lots if item.group_id == group_id)
            expected_lots = {}
            for item in lots:
                expected_lots.setdefault(item.option_type.upper(), []).append(item)
            if not lots or not set(expected_lots).issubset(expected_types):
                raise ValueError("S9_VALIDATION_CLOSE_OPEN_LOTS_REQUIRED")
            for kind_lots in expected_lots.values():
                if len({(x.instrument_id, x.expiry, x.strike, x.contract_multiplier)
                        for x in kind_lots}) != 1:
                    raise ValueError("S9_VALIDATION_CLOSE_OPEN_LOT_IDENTITY_AMBIGUOUS")
        else:
            raise ValueError("S9_VALIDATION_PURPOSE_INVALID")
        seen: set[str] = set()
        gross = Decimal("0")
        for leg, identity, _client_id, _command, _canonical, bid, ask in prepared:
            option_type = str(getattr(identity, "option_type", "")).upper()
            instrument_id = str(getattr(identity, "instrument_id", ""))
            multiplier = Decimal(str(getattr(identity, "contract_multiplier", 0)))
            quantity = int(getattr(leg, "quantity", 0))
            role = getattr(leg, "position_role", None)
            role_value = getattr(role, "value", role)
            if (option_type not in expected_types or option_type in seen
                    or not instrument_id.startswith(SYNTHETIC_ID_PREFIX)
                    or str(getattr(identity, "identity_source", "")) != "SYNTHETIC:DERIVED_SCENARIO"
                    or str(role_value).upper() != "OVERNIGHT_INSURANCE"
                    or quantity <= 0 or quantity > self.evidence.max_quantity_per_leg
                    or multiplier != self.contract_profile.contract_multiplier):
                raise ValueError("S9_VALIDATION_LEG_IDENTITY_ROLE_OR_QUANTITY_INVALID")
            if purpose == "OVERNIGHT_INSURANCE" and instrument_id != expected_symbols.get(option_type):
                raise ValueError("S9_VALIDATION_ENTRY_NOT_SELECTED_ATM_PAIR")
            if purpose == "OVERNIGHT_INSURANCE_CLOSE":
                expected_type_lots = expected_lots.get(option_type, ())
                expected_quantity = sum(item.remaining_quantity for item in expected_type_lots
                                         if item.instrument_id == instrument_id)
                if (not expected_type_lots
                        or any(item.instrument_id != instrument_id for item in expected_type_lots)
                        or quantity != min(expected_quantity, self.evidence.max_quantity_per_leg)
                        or multiplier != expected_type_lots[0].contract_multiplier):
                    raise ValueError("S9_VALIDATION_CLOSE_MUST_MATCH_OPEN_POSITION_LOT")
            seen.add(option_type)
            bid_d, ask_d = Decimal(str(bid)), Decimal(str(ask))
            if bid_d <= 0 or ask_d < bid_d:
                raise ValueError("S9_VALIDATION_ORDER_QUOTE_INVALID")
            if purpose == "OVERNIGHT_INSURANCE":
                if str(getattr(leg, "side", "")).upper() != "BUY":
                    raise ValueError("S9_VALIDATION_ENTRY_BUY_ONLY")
                gross += ask_d * quantity * multiplier
            elif purpose == "OVERNIGHT_INSURANCE_CLOSE":
                if str(getattr(leg, "side", "")).upper() != "SELL":
                    raise ValueError("S9_VALIDATION_CLOSE_SELL_ONLY")
        if purpose == "OVERNIGHT_INSURANCE":
            if seen != expected_types and not (len(seen) == 1 and group_id in self._reserved):
                raise ValueError("S9_VALIDATION_PUT_CALL_PAIR_REQUIRED")
        elif seen != set(expected_lots):
            raise ValueError("S9_VALIDATION_CLOSE_OPEN_LOTS_REQUIRED")
        with self._reservation_lock:
            if purpose == "OVERNIGHT_INSURANCE":
                if self._last_input is None:
                    raise ValueError("S9_VALIDATION_RUNTIME_INPUT_REQUIRED")
                if group_id not in self._reserved and len(self._reserved) >= self.evidence.max_concurrent_groups:
                    raise ValueError("S9_VALIDATION_CONCURRENT_GROUP_LIMIT_EXCEEDED")
                if gross > self.evidence.max_gross_premium_krw or gross > self.evidence.max_loss_krw:
                    raise ValueError("S9_VALIDATION_SYNTHETIC_PREMIUM_RISK_LIMIT_EXCEEDED")
                if group_id not in self._reserved:
                    self.durable_state_store.reserve(group_id, str(gross), max_concurrent_groups=self.evidence.max_concurrent_groups, run_id=self.run_id)
                    self._reserved[group_id] = gross
            self.risk_audit_records.append({
                "run_id": self.run_id, "scenario_id": self.evidence.scenario_id,
                "manifest_sha256": self.evidence.manifest_sha256,
                "dataset_sha256": self.evidence.dataset_sha256,
                "risk_profile_sha256": self.evidence.risk_profile_sha256,
                "group_id": group_id, "purpose": purpose, "gross_premium_krw": str(gross),
                "max_gross_premium_krw": self.evidence.max_gross_premium_krw,
                "max_loss_krw": self.evidence.max_loss_krw, "status": "ALLOW_VIRTUAL_ONLY",
            })

    def freshness_verdict(self, *, plan: Any, identity: Any, command: Any,
                          option_master: Any, market: Any, synthetic_sources: Any) -> FreshnessVerdict:
        instrument_id = str(getattr(command, "instrument_id", "") or "")
        symbol = str(getattr(command, "broker_symbol", "") or instrument_id)
        def verdict(status: FreshnessStatus, reason: str, observed=None, digest=None):
            return FreshnessVerdict(
                status=status, reason=reason, policy_version="S9-SYNTHETIC-FRESHNESS-v1",
                source="SYNTHETIC:DERIVED_SCENARIO", tr_id="S9_VALIDATION_MANIFEST",
                environment="SYNTHETIC_VALIDATION_ONLY", instrument_id=instrument_id,
                symbol=symbol, source_instant=observed, received_at=observed, evidence_sha256=digest,
            )
        if (getattr(plan, "strategy_id", None) != STRATEGY_ID
                or not instrument_id.startswith(SYNTHETIC_ID_PREFIX)):
            return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S9_SYNTHETIC_IDENTITY_REQUIRED")
        master = option_master.get_contract_identity(instrument_id)
        quote = getattr(market, "option_quotes_by_instrument_id", {}).get(instrument_id)
        if master is None or not isinstance(quote, dict):
            return verdict(FreshnessStatus.UNKNOWN, "S9_SYNTHETIC_MASTER_OR_QUOTE_MISSING")
        try:
            observed = datetime.fromisoformat(str(quote["timestamp"]))
            replay_now = datetime.fromisoformat(str(synthetic_sources._tick.timestamp))
            bid, ask, last = (Decimal(str(quote[key])) for key in ("bid", "ask", "last"))
            multiplier = Decimal(str(quote["contract_multiplier"]))
        except Exception:
            return verdict(FreshnessStatus.UNKNOWN, "S9_SYNTHETIC_QUOTE_FIELDS_INVALID")
        if (quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                or str(master.shrn_iscd) != instrument_id
                or str(master.option_type).upper() != str(identity.option_type).upper()
                or Decimal(str(master.strike)) != Decimal(str(identity.strike))
                or self._parse_expiry(master.expiry) != self._parse_expiry(identity.expiry)
                or multiplier != self.contract_profile.contract_multiplier
                or bid <= 0 or ask < bid or last <= 0
                or observed.tzinfo is None or replay_now.tzinfo is None):
            return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S9_SYNTHETIC_QUOTE_IDENTITY_MISMATCH", observed)
        age = (replay_now - observed).total_seconds()
        if age < 0 or Decimal(str(age)) > self.evidence.max_quote_age_seconds:
            return verdict(FreshnessStatus.STALE, "S9_SYNTHETIC_QUOTE_STALE", observed)
        digest = sha256(
            f"{self.manifest_sha256}|{self.dataset_sha256}|{observed.isoformat()}|{instrument_id}|{bid}|{ask}|{last}".encode()
        ).hexdigest()
        return verdict(FreshnessStatus.FRESH, "S9_MANIFEST_BOUND_SYNTHETIC_QUOTE", observed, digest)

    def _release_writer_lease_if_idle(self) -> None:
        if not self.durable_state_store.active_reservations() and not self.durable_state_store.pending_retries():
            self.durable_state_store.release_writer_lease()

    def release_group(self, group_id: str) -> None:
        with self._reservation_lock:
            self.durable_state_store.release(str(group_id))
            self._reserved.pop(str(group_id), None)
            self._release_writer_lease_if_idle()

    def reconcile_group(self, group_id: str, *, evidence_ref: str) -> None:
        with self._reservation_lock:
            self.durable_state_store.reconcile(str(group_id), evidence_ref=evidence_ref)
            self._reserved.pop(str(group_id), None)
            self._release_writer_lease_if_idle()

    def release_all_groups(self) -> None:
        with self._reservation_lock:
            for group_id in tuple(self._reserved):
                self.durable_state_store.release(group_id)
            self._reserved.clear()
            self._release_writer_lease_if_idle()
