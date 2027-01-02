"""Manifest-bound S2 adapter for the shared A23 synthetic market timeline."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

from contracts.kis_option_product_spec import KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER, KIS_OPTION_PRODUCT_SPEC_URL, kis_option_contract_multiplier
from contracts.option_expiry import require_exact_option_expiry
from contracts.option_orderbook_source import OptionOrderBookLevel, OptionOrderBookSnapshot
from contracts.track2_option_iv_source import Track2OptionIVObservation
from core.risk.track2_synthetic_scenario_profile import load_track2_synthetic_scenario_profile
from environments.high_speed.replay_runner import HighSpeedReplayRunner
from environments.high_speed.synthetic_replay_adapter import SyntheticReplayAdapter
from environments.high_speed.validation_only_track2_runtime_adapter import (
    SYNTHETIC_ID_PREFIX,
    STRATEGY_ID,
    Track2SyntheticOptionContractSource,
    Track2SyntheticValidationEvidence,
    Track2ValidationOnlyRuntimeAdapter,
)

QUOTE_SOURCE = "SYNTHETIC:DERIVED_SCENARIO"
IV_SOURCE = "SYNTHETIC:A23_S2_COMMON_MARKET_IV_SURFACE"
ORDERBOOK_SOURCE = "SYNTHETIC:A23_S2_COMMON_MARKET_ORDERBOOK_SURFACE"
S2_COMMON_PREFIX = "SYNTHETIC_CONTRACT:S2:A23_COMMON:"


class Track2CommonMarketIVSource:
    """Resolve the IV pair for the currently published common-market tick."""

    validation_only = True
    production_runtime_eligible = False
    source_name = IV_SOURCE

    def __init__(self, *, adapter: "Track2CommonMarketValidationAdapter", runtime_sources: Any) -> None:
        self.adapter = adapter
        self.runtime_sources = runtime_sources

    def get_observation(self, *, expiry: str, option_type: str, strike: Decimal) -> Track2OptionIVObservation | None:
        tick = getattr(self.runtime_sources, "_tick", None)
        if tick is None:
            return None
        try:
            stamp = datetime.fromisoformat(str(tick.timestamp))
            exact_expiry = require_exact_option_expiry(expiry)
            kind = str(option_type).upper()
            strike_text = format(Decimal(str(strike)), "f")
        except (AttributeError, TypeError, ValueError):
            return None
        if stamp.tzinfo is None or kind not in {"CALL", "PUT"}:
            return None
        row = self.adapter.iv_surface.get((stamp.isoformat(), exact_expiry, kind, strike_text))
        if row is None:
            return None
        if kind == str(getattr(tick, "option_type", "")).upper():
            symbol = str(getattr(tick, "symbol", None) or getattr(tick, "instrument_id", ""))
        else:
            symbol_key = "|".join((stamp.isoformat(), exact_expiry, kind, strike_text))
            symbol = "SYNTHETIC_CONTRACT:S2:IV:" + sha256(symbol_key.encode("utf-8")).hexdigest()[:24]
        return Track2OptionIVObservation(
            symbol=symbol,
            expiry=exact_expiry,
            option_type=kind,
            strike=Decimal(strike_text),
            implied_volatility=Decimal(str(row["implied_volatility"])),
            observed_at=stamp,
            source=IV_SOURCE,
        )

    def get_iv(self, *, expiry: str, option_type: str, strike: Decimal) -> Decimal | None:
        observation = self.get_observation(expiry=expiry, option_type=option_type, strike=strike)
        return observation.implied_volatility if observation is not None else None


class Track2CommonMarketOrderBookSource:
    """Manifest-bound synthetic depth for common-market option ticks."""

    validation_only = True
    production_runtime_eligible = False
    source_name = ORDERBOOK_SOURCE

    def __init__(self, *, adapter: "Track2CommonMarketValidationAdapter", runtime_sources: Any) -> None:
        self.adapter = adapter
        self.runtime_sources = runtime_sources
        # Track5OptionContractSource consumes the source manifest for its
        # validation-only and quote-freshness gates. The 5-second ceiling is
        # stricter than the exact-timestamp lookup below and matches the
        # SyntheticRuntimeSources identity-bound order-book contract.
        self.manifest = dict(adapter.quote_scenario_manifest)
        self.manifest["freshness_max_age_seconds"] = 5

    def get_order_book(self, symbol: str) -> OptionOrderBookSnapshot | None:
        tick = getattr(self.runtime_sources, "_tick", None)
        if tick is None or not str(symbol):
            return None
        try:
            replay_time = datetime.fromisoformat(str(getattr(tick, "timestamp", "")))
        except (TypeError, ValueError):
            return None
        if replay_time.tzinfo is None:
            return None
        stamp = replay_time.isoformat()
        requested_symbol = str(symbol)
        row = self.adapter.orderbook_surface.get((stamp, requested_symbol))
        if row is None:
            return None

        # Track5 may select a different listed contract from the currently
        # dispatched tick. Resolve that contract's cached quote at this exact
        # replay timestamp; never reuse a stale quote or another contract's price.
        quote_cache = getattr(self.runtime_sources, "_option_quote_cache", None)
        quote = quote_cache.get(requested_symbol) if isinstance(quote_cache, dict) else None
        if quote is not None:
            observed_at = quote.get("timestamp")
            if (
                not isinstance(observed_at, datetime)
                or observed_at.tzinfo is None
                or observed_at.isoformat() != stamp
                or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
            ):
                return None
            bid = Decimal(str(quote.get("bid", 0)))
            ask = Decimal(str(quote.get("ask", 0)))
        else:
            current_symbol = str(getattr(tick, "symbol", None) or getattr(tick, "instrument_id", ""))
            if current_symbol != requested_symbol:
                return None
            observed_at = replay_time
            bid = Decimal(str(getattr(tick, "bid_price", 0)))
            ask = Decimal(str(getattr(tick, "ask_price", 0)))
        if bid <= 0 or ask <= bid:
            return None
        bid_quantity = Decimal(str(row["bid_quantity"]))
        ask_quantity = Decimal(str(row["ask_quantity"]))
        bids = tuple(OptionOrderBookLevel(max(Decimal("0.01"), bid - Decimal("0.01") * i), bid_quantity + Decimal(i * 2)) for i in range(5))
        asks = tuple(OptionOrderBookLevel(ask + Decimal("0.01") * i, ask_quantity + Decimal(i * 2)) for i in range(5))
        return OptionOrderBookSnapshot(
            requested_symbol, observed_at.strftime("%H:%M:%S"), asks, bids,
            ORDERBOOK_SOURCE, observed_at=observed_at,
        )


class Track2CommonMarketValidationAdapter(Track2ValidationOnlyRuntimeAdapter):
    """S2 execution/identity adapter using a separate common-market sidecar."""

    def __init__(self, *, base_dataset: str | Path, sidecar_manifest_path: str | Path,
                 profile_path: str | Path) -> None:
        self.dataset = Path(base_dataset).resolve()
        self.root = self.dataset
        self.manifest_path = self.dataset / "manifest.json"
        self.profile_path = Path(profile_path).resolve()
        self.sidecar_manifest_path = Path(sidecar_manifest_path).resolve()
        self.sidecar_dataset = self.sidecar_manifest_path.parent
        if not self.manifest_path.is_file() or not self.sidecar_manifest_path.is_file():
            raise ValueError("S2_COMMON_MARKET_BASE_OR_SIDECAR_MANIFEST_REQUIRED")
        self.base_replay_adapter = SyntheticReplayAdapter(self.dataset)
        self.sidecar_replay_adapter = SyntheticReplayAdapter(self.sidecar_dataset)
        self.manifest = self.base_replay_adapter.manifest
        self.quote_scenario_manifest = self.sidecar_replay_adapter.manifest
        self.profile = load_track2_synthetic_scenario_profile(self.profile_path)
        self._validate_common_manifests()
        self.calendar = self._build_validation_calendar()
        self.evidence = self._build_base_evidence()
        self.run_id = "UNBOUND"
        self.preflight_checked = 0
        self.preflight_passed = 0
        self.blocked_entries: list[dict[str, str]] = []
        self.candidate_scenarios: list[dict[str, Any]] = []
        self.quote_scenario_manifest_path = self.sidecar_manifest_path
        self.quote_scenario_rows: tuple[dict[str, Any], ...] = self._load_quote_rows()
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in self.quote_scenario_rows:
            grouped[row["timestamp"]].append(row)
        self.quote_scenario_rows_by_timestamp = {key: tuple(value) for key, value in grouped.items()}
        self.quote_scenario_candidate_by_timestamp: dict[str, dict[str, Any]] = {}
        self.quote_scenario_identity_ids = frozenset(row["instrument_id"] for row in self.quote_scenario_rows)
        self.quote_row_by_id = {row["instrument_id"]: row for row in self.quote_scenario_rows}
        self._active_candidate_role_by_instrument_id: dict[str, str] = {}
        self._active_candidate_timestamp: str | None = None
        self.contract_master_rows = self._load_contract_master()
        self.terminal_quotes = self._load_terminal_quotes()
        self.terminal_quote_snapshots = {str(item["timestamp"]): dict(item) for item in self.quote_scenario_manifest.get("terminal_quote_snapshots", [])}
        self.iv_surface = self._load_iv_surface()
        self.orderbook_surface = self._load_orderbook_surface()

    def _validate_common_manifests(self) -> None:
        base = self.manifest
        sidecar = self.quote_scenario_manifest
        if (base.get("schema_version") != "a23-portfolio-common-market-v1"
                or base.get("validation_only") is not True
                or base.get("production_runtime_eligible") is not False
                or base.get("source_runtime_use_prohibited") is not True):
            raise ValueError("S2_COMMON_BASE_MANIFEST_POLICY_INVALID")
        if (sidecar.get("schema_version") != "q25-a2-1-s6-syn-evt-manifest-v1"
                or sidecar.get("scenario_id") != "A23_S2_COMMON_MARKET_SEED20261026"
                or sidecar.get("validation_only") is not True
                or sidecar.get("production_runtime_eligible") is not False
                or sidecar.get("execution_enabled") is not False
                or sidecar.get("order_submission_enabled") is not False):
            raise ValueError("S2_COMMON_SIDECAR_MANIFEST_POLICY_INVALID")
        if (sidecar.get("base_manifest_sha256") != sha256(self.manifest_path.read_bytes()).hexdigest()
                or sidecar.get("base_registry_id") != base.get("dataset")):
            raise ValueError("S2_COMMON_SIDECAR_BASE_LINEAGE_MISMATCH")
        if sidecar.get("profile_id") != self.profile.profile_id or sidecar.get("profile_sha256") != sha256(self.profile_path.read_bytes()).hexdigest():
            raise ValueError("S2_COMMON_SIDECAR_PROFILE_MISMATCH")
        spec = sidecar.get("contract_specification") or {}
        multiplier = kis_option_contract_multiplier("STANDARD")
        if (multiplier != KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER
                or spec != {"product_family": "STANDARD", "contract_cycle": "MONTHLY", "multiplier": str(multiplier),
                            "multiplier_provenance": "KIS_OFFICIAL_PRODUCT_SPEC", "source_url": KIS_OPTION_PRODUCT_SPEC_URL}):
            raise ValueError("S2_COMMON_SIDECAR_CONTRACT_SPEC_INVALID")
        u21 = sidecar.get("u21") or {}
        expected = self.profile.u21_quote_policy
        if (str(u21.get("max_age_seconds")) != str(expected["max_age_seconds"])
                or str(u21.get("max_spread")) != str(expected["max_spread"])
                or str(u21.get("tick_size")) != str(expected["tick_size"])):
            raise ValueError("S2_COMMON_SIDECAR_U21_POLICY_MISMATCH")
        if sidecar.get("quote_rows_per_timestamp") != 8 or set(sidecar.get("structures", ())) != {"WIDE", "NARROW"}:
            raise ValueError("S2_COMMON_SIDECAR_STRUCTURE_COVERAGE_INVALID")

    def _build_validation_calendar(self):
        from datetime import date
        from environments.high_speed.validation_only_trading_calendar import ValidationOnlyTradingCalendar
        schedule = self.quote_scenario_manifest["trading_calendar"]
        days = tuple(
            date(int(str(item)[:4]), int(str(item)[4:6]), int(str(item)[6:8]))
            if len(str(item)) == 8 and str(item).isdigit() else date.fromisoformat(str(item))
            for item in schedule["trading_days"]
        )
        return ValidationOnlyTradingCalendar(
            scenario_id=str(self.quote_scenario_manifest["scenario_id"]),
            calendar_id=str(schedule.get("calendar_id") or self.quote_scenario_manifest["dataset"]),
            trading_days=days,
            source_type=str(schedule.get("source_type") or ""),
            timezone=str(schedule.get("timezone") or ""),
            authoritative=bool(schedule.get("authoritative", True)),
        )

    def _build_base_evidence(self) -> Track2SyntheticValidationEvidence:
        files = self.manifest.get("output_files", [])
        fingerprint = []
        dates = []
        total = 0
        for item in files:
            name = str(item.get("path") or "")
            digest = str(item.get("sha256") or "")
            rows = int(item.get("rows", 0))
            fingerprint.append(f"{Path(name).stem}:{digest}:{rows}")
            dates.append(Path(name).stem)
            total += rows
        return Track2SyntheticValidationEvidence(
            manifest_path=str(self.manifest_path),
            manifest_sha256=sha256(self.manifest_path.read_bytes()).hexdigest(),
            dataset_sha256=sha256("\n".join(fingerprint).encode("utf-8")).hexdigest(),
            profile_path=str(self.profile_path),
            profile_sha256=sha256(self.profile_path.read_bytes()).hexdigest(),
            registry_id=str(self.manifest["dataset"]),
            rows=total,
            trading_dates=tuple(sorted(dates)),
        )

    @staticmethod
    def _safe_file(root: Path, item: Any, label: str) -> Path:
        if not isinstance(item, dict):
            raise ValueError(f"S2_COMMON_{label.upper()}_METADATA_REQUIRED")
        name = str(item.get("path") or "")
        if not name or Path(name).name != name:
            raise ValueError(f"S2_COMMON_{label.upper()}_PATH_INVALID")
        path = (root / name).resolve()
        if path.parent != root or not path.is_file():
            raise ValueError(f"S2_COMMON_{label.upper()}_FILE_REQUIRED")
        if sha256(path.read_bytes()).hexdigest() != str(item.get("sha256") or "").lower():
            raise ValueError(f"S2_COMMON_{label.upper()}_HASH_MISMATCH")
        if path.stat().st_size != int(item.get("bytes", -1)):
            raise ValueError(f"S2_COMMON_{label.upper()}_BYTES_MISMATCH")
        return path

    def _load_quote_rows(self) -> tuple[dict[str, Any], ...]:
        base_spots: dict[str, Decimal] = {}
        self.base_iv_required_keys: set[tuple[str, str, str, str]] = set()
        self.base_orderbook_required_keys: set[tuple[str, str]] = set()
        for tick in HighSpeedReplayRunner(self.dataset, synthetic_adapter=self.base_replay_adapter).events():
            stamp = str(tick.timestamp)
            spot = Decimal(str(tick.underlying_price))
            if stamp in base_spots and base_spots[stamp] != spot:
                raise ValueError("S2_COMMON_BASE_TIMESTAMP_SPOT_CONFLICT")
            base_spots[stamp] = spot
            strike_text = format(Decimal(str(tick.strike_price)), "f")
            self.base_orderbook_required_keys.add((stamp, str(tick.instrument_id)))
            self.base_iv_required_keys.add((stamp, str(tick.expiry), str(tick.option_type).upper(), strike_text))
            self.base_iv_required_keys.add((stamp, str(tick.expiry), "PUT" if str(tick.option_type).upper() == "CALL" else "CALL", strike_text))
        rows: list[dict[str, Any]] = []
        spec = self.quote_scenario_manifest["contract_specification"]
        for item in self.quote_scenario_manifest.get("output_files", []):
            path = self._safe_file(self.sidecar_dataset, item, "quote_partition")
            with path.open(encoding="utf-8") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    tick = record.get("tick") or {}
                    meta = record.get("scenario_metadata") or {}
                    stamp = str(tick.get("timestamp") or "")
                    if (stamp not in base_spots or Decimal(str(tick.get("underlying_price"))) != base_spots[stamp]
                            or tick.get("volume") is not None or meta.get("quote_only") is not True
                            or record.get("provenance") != "DERIVED_SCENARIO"):
                        raise ValueError("S2_COMMON_QUOTE_ROW_NOT_ALIGNED_TO_BASE_OR_NOT_QUOTE_ONLY")
                    iid = str(tick.get("instrument_id") or "")
                    if not iid.startswith(S2_COMMON_PREFIX):
                        raise ValueError("S2_COMMON_QUOTE_ID_NAMESPACE_INVALID")
                    rows.append({
                        "timestamp": stamp, "expiry": str(tick["expiry"]), "option_type": str(tick["option_type"]).upper(),
                        "strike": str(tick["strike_price"]), "instrument_id": iid,
                        "bid": str(tick["bid_price"]), "ask": str(tick["ask_price"]), "last": str(tick["last_price"]),
                        "contract_multiplier": str(tick["contract_multiplier"]), "contract_product_family": "STANDARD",
                        "contract_cycle": "MONTHLY", "contract_multiplier_provenance": spec["multiplier_provenance"],
                        "contract_multiplier_source": spec["source_url"], "leg_role": str(meta["leg_role"]),
                        "structure": str(meta["structure"]), "source": QUOTE_SOURCE, "provenance": "SYNTHETIC",
                    })
        counts = Counter(row["timestamp"] for row in rows)
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            grouped[row["timestamp"]].append(row)
        if (len(rows) != int(self.quote_scenario_manifest.get("rows", -1))
                or not counts or set(counts.values()) != {8}
                or len(counts) != int(self.quote_scenario_manifest.get("timestamps", -1))):
            raise ValueError("S2_COMMON_QUOTE_ROW_COUNTS_INVALID")
        for timestamp, batch in grouped.items():
            structures = {name: [row for row in batch if row["structure"] == name] for name in ("WIDE", "NARROW")}
            if any(len(items) != 4 or {row["leg_role"] for row in items} != {"inner_put", "inner_call", "outer_put", "outer_call"}
                   for items in structures.values()):
                raise ValueError(f"S2_COMMON_QUOTE_STRUCTURE_LEGS_INVALID:{timestamp}")
        if len({(r["timestamp"], r["instrument_id"]) for r in rows}) != len(rows):
            raise ValueError("S2_COMMON_QUOTE_DUPLICATE_TIMESTAMP_ID")
        return tuple(rows)

    def _load_contract_master(self) -> tuple[dict[str, Any], ...]:
        path = self._safe_file(self.sidecar_dataset, self.quote_scenario_manifest.get("contract_master_file"), "contract_master")
        rows = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(rows, list) or len(rows) != self.quote_scenario_manifest.get("contract_identity_count"):
            raise ValueError("S2_COMMON_CONTRACT_MASTER_COUNT_INVALID")
        ids = set()
        for row in rows:
            iid = str(row.get("instrument_id") or "")
            if (not iid.startswith(S2_COMMON_PREFIX) or iid in ids or row.get("stnd_iscd") is not None
                    or row.get("instrument_family") != "STANDARD" or row.get("product_series") != "MONTHLY"
                    or Decimal(str(row.get("contract_multiplier"))) != Decimal("250000")):
                raise ValueError("S2_COMMON_CONTRACT_MASTER_IDENTITY_INVALID")
            require_exact_option_expiry(str(row.get("expiry")))
            if str(row.get("option_type")).upper() not in {"CALL", "PUT"} or Decimal(str(row.get("strike"))) <= 0:
                raise ValueError("S2_COMMON_CONTRACT_MASTER_CONTRACT_INVALID")
            ids.add(iid)
        return tuple(rows)

    def _load_terminal_quotes(self) -> dict[tuple[str, str], dict[str, Any]]:
        policy = self.quote_scenario_manifest.get("terminal_close_policy")
        if policy != "SYNTHETIC_VALIDATION_ONLY_EXPIRY_AND_HORIZON_CLOSE_V1":
            raise ValueError("S2_COMMON_TERMINAL_CLOSE_POLICY_MISSING")
        path = self._safe_file(self.sidecar_dataset, self.quote_scenario_manifest.get("terminal_liquidation_quotes_file"), "terminal_quotes")
        contract_ids = {str(row["instrument_id"]) for row in self.contract_master_rows}
        snapshot_map = {str(item["timestamp"]): item for item in self.quote_scenario_manifest.get("terminal_quote_snapshots", [])}
        rows: dict[tuple[str, str], dict[str, Any]] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            stamp = datetime.fromisoformat(str(row["timestamp"]))
            iid = str(row["instrument_id"])
            if (stamp.tzinfo is None or iid not in contract_ids or row.get("source") != QUOTE_SOURCE
                    or row.get("provenance") != "SYNTHETIC" or row.get("validation_only_terminal_quote") is not True
                    or row.get("operational_policy_approved") is not False or stamp.isoformat() not in snapshot_map):
                raise ValueError("S2_COMMON_TERMINAL_QUOTE_PROVENANCE_INVALID")
            if Decimal(str(row["ask"])) - Decimal(str(row["bid"])) > Decimal(str(self.quote_scenario_manifest["u21"]["max_spread"])):
                raise ValueError("S2_COMMON_TERMINAL_QUOTE_SPREAD_INVALID")
            key = (stamp.isoformat(), iid)
            if key in rows:
                raise ValueError("S2_COMMON_TERMINAL_QUOTE_DUPLICATE")
            rows[key] = row
        if len(rows) != int(self.quote_scenario_manifest["terminal_liquidation_quotes_file"]["rows"]):
            raise ValueError("S2_COMMON_TERMINAL_QUOTE_COUNT_INVALID")
        for stamp, meta in snapshot_map.items():
            if sum(1 for key in rows if key[0] == stamp) != int(meta["rows"]):
                raise ValueError("S2_COMMON_TERMINAL_QUOTE_SNAPSHOT_COUNT_INVALID")
        return rows

    def _load_iv_surface(self) -> dict[tuple[str, str, str, str], dict[str, Any]]:
        path = self._safe_file(self.sidecar_dataset, self.quote_scenario_manifest.get("iv_surface_file"), "iv_surface")
        rows = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            stamp = datetime.fromisoformat(str(row["timestamp"]))
            if stamp.tzinfo is None or row.get("source") != IV_SOURCE or row.get("future_anchor_observations_used") is not False:
                raise ValueError("S2_COMMON_IV_SURFACE_PROVENANCE_INVALID")
            key = (stamp.isoformat(), require_exact_option_expiry(str(row["expiry"])), str(row["option_type"]).upper(), format(Decimal(str(row["strike"])), "f"))
            if key in rows or key[2] not in {"CALL", "PUT"}:
                raise ValueError("S2_COMMON_IV_SURFACE_DUPLICATE_OR_CONTRACT_INVALID")
            iv = Decimal(str(row["implied_volatility"]))
            if not iv.is_finite() or iv <= 0 or iv > Decimal("1.25"):
                raise ValueError("S2_COMMON_IV_SURFACE_VALUE_INVALID")
            rows[key] = row
        if len(rows) != self.quote_scenario_manifest.get("iv_surface_rows"):
            raise ValueError("S2_COMMON_IV_SURFACE_ROW_COUNT_INVALID")
        missing = self.base_iv_required_keys - set(rows)
        if missing:
            raise ValueError(f"S2_COMMON_IV_SURFACE_BASE_COVERAGE_MISSING:{len(missing)}")
        return rows

    def _load_orderbook_surface(self) -> dict[tuple[str, str], dict[str, Any]]:
        path = self._safe_file(self.sidecar_dataset, self.quote_scenario_manifest.get("orderbook_surface_file"), "orderbook_surface")
        rows: dict[tuple[str, str], dict[str, Any]] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            stamp = datetime.fromisoformat(str(row["timestamp"]))
            if (stamp.tzinfo is None or row.get("source") != ORDERBOOK_SOURCE
                    or row.get("provenance") != "SYNTHETIC" or row.get("strategy_signal_injection") is not False
                    or row.get("model") != "DETERMINISTIC_ARC_SINUSOIDAL_ORDERFLOW_V1"):
                raise ValueError("S2_COMMON_ORDERBOOK_SURFACE_PROVENANCE_INVALID")
            key = (stamp.isoformat(), str(row["instrument_id"]))
            if key in rows:
                raise ValueError("S2_COMMON_ORDERBOOK_SURFACE_DUPLICATE_KEY")
            bid_quantity = int(row["bid_quantity"])
            ask_quantity = int(row["ask_quantity"])
            if bid_quantity <= 0 or ask_quantity <= 0:
                raise ValueError("S2_COMMON_ORDERBOOK_SURFACE_QUANTITY_INVALID")
            rows[key] = row
        if len(rows) != self.quote_scenario_manifest.get("orderbook_surface_rows"):
            raise ValueError("S2_COMMON_ORDERBOOK_SURFACE_ROW_COUNT_INVALID")
        missing = self.base_orderbook_required_keys - set(rows)
        if missing:
            raise ValueError(f"S2_COMMON_ORDERBOOK_SURFACE_BASE_COVERAGE_MISSING:{len(missing)}")
        return rows

    def bind_run_id(self, run_id: str) -> None:
        value = str(run_id or "").strip()
        if not value:
            raise ValueError("TRACK2_SYNTHETIC_RUN_ID_REQUIRED")
        if self.run_id != "UNBOUND" and self.run_id != value:
            raise ValueError("TRACK2_SYNTHETIC_RUN_ID_ALREADY_BOUND")
        self.run_id = value

    def register_quote_scenario_contracts(self, option_master: Any) -> int:
        from core.option.option_master import KisOptionContractIdentity
        identities = {}
        for row in self.contract_master_rows:
            iid = row["instrument_id"]
            identity = KisOptionContractIdentity(
                shrn_iscd=iid, stnd_iscd=None, expiry=require_exact_option_expiry(row["expiry"]),
                option_type=row["option_type"], strike=Decimal(str(row["strike"])), info_type="SYNTHETIC",
                contract_multiplier=kis_option_contract_multiplier("STANDARD"),
                instrument_family="STANDARD", product_series="MONTHLY",
            )
            existing = identities.get(iid)
            if existing is not None and existing != identity:
                raise ValueError("S2_COMMON_OPTION_MASTER_DUPLICATE_IDENTITY_CONFLICT")
            identities[iid] = identity
        registered = 0
        for iid, identity in identities.items():
            existing = option_master.get_contract_identity(iid)
            if existing is not None and existing != identity:
                raise ValueError("S2_COMMON_OPTION_MASTER_PREEXISTING_CONFLICT")
            if existing is None:
                option_master.register_contract_identity(identity)
                registered += 1
        return registered

    def prime_terminal_quotes(self, *, market: Any, runtime_sources: Any, timestamp: str,
                              expiry_scope: str | None = None) -> int:
        snapshot = self.terminal_quote_snapshots.get(str(timestamp))
        if snapshot is None:
            raise ValueError(f"S2_COMMON_TERMINAL_SNAPSHOT_NOT_DECLARED:{timestamp}")
        declared_scope = snapshot.get("expiry_scope")
        if declared_scope != expiry_scope:
            raise ValueError("S2_COMMON_TERMINAL_EXPIRY_SCOPE_MISMATCH")
        from types import SimpleNamespace
        selected = [row for (stamp, _), row in self.terminal_quotes.items() if stamp == str(timestamp)
                    and (expiry_scope is None or row["expiry"] == expiry_scope)]
        if len(selected) != int(snapshot["rows"]):
            raise ValueError("S2_COMMON_TERMINAL_SNAPSHOT_ROWS_INCOMPLETE")
        for row in selected:
            tick = SimpleNamespace(
                timestamp=str(row["timestamp"]), symbol=str(row["instrument_id"]), instrument_id=str(row["instrument_id"]),
                option_type=str(row["option_type"]), strike_price=Decimal(str(row["strike"])), expiry=str(row["expiry"]),
                bid_price=Decimal(str(row["bid"])), ask_price=Decimal(str(row["ask"])), last_price=Decimal(str(row["last"])),
                volume=None, bid_quantity=int(row["bid_quantity"]), ask_quantity=int(row["ask_quantity"]),
                contract_multiplier=Decimal(str(row["contract_multiplier"])), option_source=QUOTE_SOURCE,
            )
            runtime_sources.prime_option_quote(tick)
            market.register_replay_option_quote(
                symbol=tick.symbol, option_type=tick.option_type, strike=float(tick.strike_price), expiry=tick.expiry,
                bid=float(tick.bid_price), ask=float(tick.ask_price), last=float(tick.last_price), timestamp=tick.timestamp,
                contract_multiplier=float(tick.contract_multiplier), source=QUOTE_SOURCE,
            )
        return len(selected)

    def quote_scenario_ticks(self) -> tuple[Any, ...]:
        return tuple(HighSpeedReplayRunner(self.sidecar_dataset, synthetic_adapter=self.sidecar_replay_adapter).events())

    def validate_candidate_scenario(self, candidate: dict[str, Any]) -> None:
        timestamp = str(candidate.get("observed_at") or "")
        rows = self.quote_scenario_rows_by_timestamp.get(timestamp, ())
        expiry = str(candidate.get("expiry") or "")
        expected = {(str(row["option_type"]).upper(), Decimal(str(row["strike"]))): row for row in rows if row["expiry"] == expiry}
        role_by_identity = {}
        for leg in candidate.get("legs", []):
            role = str(leg.get("role") or "")
            key = (str(leg.get("option_type") or "").upper(), Decimal(str(leg.get("strike"))))
            row = expected.get(key)
            if row is None:
                raise ValueError(f"S2_COMMON_SELECTED_LEG_QUOTE_MISSING:{role}:{key}")
            role_by_identity[row["instrument_id"]] = role
        if set(role_by_identity.values()) != {"inner_put", "inner_call", "outer_put", "outer_call"}:
            raise ValueError("S2_COMMON_SELECTED_LEG_ROLE_SET_INVALID")
        self._active_candidate_timestamp = timestamp
        self._active_candidate_role_by_instrument_id = role_by_identity

    def create_option_contract_source(self, option_master: Any) -> Track2SyntheticOptionContractSource:
        return Track2SyntheticOptionContractSource(option_master, profile=self.profile, scenario_identity_ids=self.quote_scenario_identity_ids)

    def create_option_iv_source(self, runtime_sources: Any) -> Track2CommonMarketIVSource:
        return Track2CommonMarketIVSource(adapter=self, runtime_sources=runtime_sources)

    def create_option_orderbook_source(self, runtime_sources: Any) -> Track2CommonMarketOrderBookSource:
        return Track2CommonMarketOrderBookSource(adapter=self, runtime_sources=runtime_sources)

    def adapt_record(self, record: dict[str, Any]) -> dict[str, Any]:
        dataset = str(record.get("dataset") or "")
        if dataset == self.quote_scenario_manifest.get("dataset"):
            return self.sidecar_replay_adapter.adapt_record(record)
        return self.base_replay_adapter.adapt_record(record)

    def validate_execution_identity(self, plan: Any, stored_identity: Any, master_identity: Any) -> bool:
        instrument_id = str(getattr(stored_identity, "instrument_id", "") or "")
        if (getattr(plan, "strategy_id", None) != STRATEGY_ID or instrument_id not in self.quote_scenario_identity_ids
                or getattr(stored_identity, "identity_source", None) != QUOTE_SOURCE or master_identity is None):
            return False
        if (str(getattr(master_identity, "shrn_iscd", "")) != instrument_id or getattr(master_identity, "stnd_iscd", None) is not None
                or str(getattr(master_identity, "instrument_family", "")).upper() != "STANDARD"
                or str(getattr(master_identity, "product_series", "")).upper() != "MONTHLY"
                or str(getattr(master_identity, "expiry", "")) != str(getattr(stored_identity, "expiry", ""))
                or str(getattr(master_identity, "option_type", "")).upper() != str(getattr(stored_identity, "option_type", "")).upper()
                or Decimal(str(getattr(master_identity, "strike", "-1"))) != Decimal(str(getattr(stored_identity, "strike", "-2")))
                or Decimal(str(getattr(master_identity, "contract_multiplier", "0"))) != kis_option_contract_multiplier("STANDARD")
                or Decimal(str(getattr(stored_identity, "contract_multiplier", "0"))) != kis_option_contract_multiplier("STANDARD")):
            return False
        matching = [leg for leg in getattr(plan, "legs", ())
                    if str(getattr(leg, "option_type", "")).upper() == str(getattr(stored_identity, "option_type", "")).upper()
                    and Decimal(str(getattr(leg, "strike", "-1"))) == Decimal(str(getattr(stored_identity, "strike", "-2")))]
        if len(matching) != 1:
            return False
        plan_leg_id = str(getattr(matching[0], "leg_id", ""))
        if plan_leg_id in {"inner_put", "inner_call", "outer_put", "outer_call"}:
            return self._active_candidate_role_by_instrument_id.get(instrument_id) == plan_leg_id
        # Runtime-generated close legs use close-* IDs; identity and current quote
        # freshness are still checked against this manifest-bound contract set.
        return plan_leg_id.startswith("close-") or plan_leg_id.startswith("exit-")

    def freshness_verdict(self, *, plan: Any, leg: Any, identity: Any, command: Any,
                          option_master: Any, market: Any, synthetic_sources: Any):
        verdict = super().freshness_verdict(plan=plan, leg=leg, identity=identity, command=command,
                                            option_master=option_master, market=market, synthetic_sources=synthetic_sources)
        return replace(verdict, policy_version="S2-COMMON-MARKET-SYNTHETIC-FRESHNESS-v1",
                       source="SYNTHETIC:A23_S2_COMMON_MARKET_SIDECAR", tr_id="A23_S2_COMMON_MARKET_MANIFEST",
                       evidence_sha256=sha256((self.evidence.manifest_sha256 + self.quote_scenario_manifest["base_manifest_sha256"]
                                               + self.quote_scenario_manifest["contract_master_file"]["sha256"]).encode()).hexdigest())

    def pnl_evidence(self, *, snapshot: Any, reports: Any, is_entry: bool, market: Any, synthetic_sources: Any):
        if not is_entry and snapshot is not None:
            remapped_legs = []
            for leg in getattr(snapshot, "legs", ()):
                role = str(getattr(leg, "leg_id", ""))
                instrument_id = str(getattr(leg, "instrument_id", ""))
                row = self.quote_row_by_id.get(instrument_id)
                side = "BUY" if role in {"inner_put", "inner_call"} else "SELL" if role in {"outer_put", "outer_call"} else None
                if row is None or side is None:
                    remapped_legs.append(leg)
                    continue
                # build_close_plan_from_open_lots hashes the original lot identity,
                # position_role (NONE for S2 entry legs), and original side into close-*.
                key = ("OPTION", instrument_id, str(row["expiry"]), str(row["option_type"]).upper(),
                       str(row["strike"]), "NONE", side)
                digest = sha256("|".join(str(part) for part in key).encode("utf-8")).hexdigest()[:12]
                remapped_legs.append(replace(leg, leg_id=f"close-{digest}"))
            snapshot = replace(snapshot, legs=tuple(remapped_legs))
        return super().pnl_evidence(snapshot=snapshot, reports=reports, is_entry=is_entry,
                                    market=market, synthetic_sources=synthetic_sources)

    def calculate_execution_fee(self, command: Any, execution_price: Any, quantity: int) -> Decimal:
        """Charge the declared S2 synthetic per-contract fee on validation-only fills."""
        if str(getattr(command, "strategy_id", "")) != STRATEGY_ID:
            return Decimal("0")
        asset_type = getattr(command, "asset_type", "")
        asset_type = getattr(asset_type, "value", asset_type)
        if str(asset_type).upper() != "OPTION":
            raise ValueError("TRACK2_VALIDATION_EXECUTION_FEE_OPTION_REQUIRED")
        multiplier = Decimal(str(getattr(command, "contract_multiplier", "0") or "0"))
        price = Decimal(str(execution_price))
        if multiplier <= 0:
            raise ValueError("TRACK2_VALIDATION_EXECUTION_FEE_MULTIPLIER_REQUIRED")
        if isinstance(quantity, bool) or int(quantity) <= 0 or not price.is_finite() or price <= 0:
            raise ValueError("TRACK2_VALIDATION_EXECUTION_FEE_FILL_INVALID")
        fee_per_contract = Decimal(str(self.profile.synthetic_cost_models["fee_krw_per_leg"]))
        if not fee_per_contract.is_finite() or fee_per_contract < 0:
            raise ValueError("TRACK2_VALIDATION_EXECUTION_FEE_MODEL_INVALID")
        return fee_per_contract * Decimal(int(quantity))

    def apply_to_strategy(self, strategy: Any, *, synthetic_sources: Any) -> None:
        super().apply_to_strategy(strategy, synthetic_sources=synthetic_sources)


__all__ = ["Track2CommonMarketIVSource", "Track2CommonMarketValidationAdapter"]