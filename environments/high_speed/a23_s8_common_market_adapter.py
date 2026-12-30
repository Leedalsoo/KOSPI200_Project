from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from environments.high_speed.a23_s8_common_market_evidence import (
    S8_STRATEGY_POLICY_INPUTS,
    compute_manifest_dataset_sha256,
)
from environments.high_speed.validation_only_trading_calendar import (
    ValidationOnlyTradingCalendar,
)
from environments.high_speed.validation_only_s8_runtime_adapter import (
    S8ValidationOnlyRuntimeAdapter,
)


class A23S8CommonMarketValidationAdapter(S8ValidationOnlyRuntimeAdapter):
    """S8 validation adapter bound to the shared A23 market and its monthly identity map."""

    def __init__(
        self, *, base_dataset: str | Path, dataset: str | Path,
        manifest_path: str | Path, risk_profile_path: str | Path,
    ) -> None:
        self.base_dataset = Path(base_dataset).resolve()
        base_manifest_path = self.base_dataset / "manifest.json"
        if not base_manifest_path.is_file():
            raise FileNotFoundError("A23_S8_COMMON_BASE_MANIFEST_MISSING")
        base_manifest = json.loads(base_manifest_path.read_text(encoding="utf-8"))
        base_manifest_sha256 = sha256(base_manifest_path.read_bytes()).hexdigest()
        base_dataset_sha256 = compute_manifest_dataset_sha256(
            self.base_dataset, base_manifest, verify_files=True
        )
        sidecar_manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        if sidecar_manifest.get("source_manifest_sha256") != base_manifest_sha256:
            raise ValueError("A23_S8_COMMON_BASE_MANIFEST_HASH_MISMATCH")
        if sidecar_manifest.get("source_dataset_sha256") != base_dataset_sha256:
            raise ValueError("A23_S8_COMMON_BASE_DATASET_HASH_MISMATCH")
        identity_mapping = sidecar_manifest.get("identity_mapping")
        if not isinstance(identity_mapping, dict) or not identity_mapping:
            raise ValueError("A23_S8_IDENTITY_MAPPING_REQUIRED")
        if sidecar_manifest.get("strategy_policy_inputs") != S8_STRATEGY_POLICY_INPUTS:
            raise ValueError("A23_S8_STRATEGY_POLICY_INPUTS_MISMATCH")
        trading_calendar = sidecar_manifest.get("trading_calendar")
        if trading_calendar != base_manifest.get("trading_calendar"):
            raise ValueError("A23_S8_RETRY_CALENDAR_BASE_BINDING_MISMATCH")
        if (
            not isinstance(trading_calendar, dict)
            or trading_calendar.get("source_type") != "SYNTHETIC"
            or trading_calendar.get("authoritative") is not False
            or trading_calendar.get("timezone") != "Asia/Seoul"
        ):
            raise ValueError("A23_S8_SYNTHETIC_RETRY_CALENDAR_REQUIRED")
        calendar_days = [str(value) for value in trading_calendar.get("trading_days", [])]
        retry_policy = sidecar_manifest.get("retry_calendar_policy") or {}
        expected_days_sha256 = sha256(
            json.dumps(calendar_days, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        if (
            retry_policy.get("source") != "base_manifest.trading_calendar"
            or retry_policy.get("source_type") != "SYNTHETIC"
            or retry_policy.get("authoritative") is not False
            or retry_policy.get("timezone") != "Asia/Seoul"
            or retry_policy.get("trading_day_count") != len(calendar_days)
            or retry_policy.get("trading_days_sha256") != expected_days_sha256
            or retry_policy.get("policy_source") != "No.1397"
        ):
            raise ValueError("A23_S8_RETRY_CALENDAR_POLICY_MISMATCH")
        parsed_days = tuple(
            date.fromisoformat(f"{value[:4]}-{value[4:6]}-{value[6:8]}")
            for value in calendar_days
        )
        calendar_id = str(
            trading_calendar.get("calendar_id")
            or f"{base_manifest.get('scenario_id')}:A23_S8_RETRY"
        )
        self.retry_calendar = ValidationOnlyTradingCalendar(
            scenario_id=str(base_manifest.get("scenario_id") or ""),
            calendar_id=calendar_id,
            trading_days=parsed_days,
            source_type="SYNTHETIC",
            timezone="Asia/Seoul",
            authoritative=False,
        )
        self.identity_mapping = identity_mapping
        self.base_manifest_sha256 = base_manifest_sha256
        self.base_dataset_sha256 = base_dataset_sha256
        super().__init__(
            dataset=dataset, manifest_path=manifest_path, risk_profile_path=risk_profile_path
        )

    @staticmethod
    def _actual_instrument_id(identity: Any) -> str:
        return str(
            getattr(identity, "shrn_iscd", "")
            or getattr(identity, "instrument_id", "")
        )

    def _mapping_for(self, instrument_id: str, identity: Any) -> dict[str, str] | None:
        mapping = self.identity_mapping.get(instrument_id)
        if not isinstance(mapping, dict):
            return None
        try:
            expected = (
                str(getattr(identity, "expiry", "")).replace("-", "")[:8],
                str(getattr(identity, "option_type", "")).upper(),
                Decimal(str(getattr(identity, "strike", "0"))),
                Decimal(str(getattr(identity, "contract_multiplier", "0"))),
            )
            observed = (
                str(mapping["expiry"]).replace("-", "")[:8],
                str(mapping["option_type"]).upper(),
                Decimal(str(mapping["strike"])),
                Decimal(str(mapping["contract_multiplier"])),
            )
        except (KeyError, TypeError, ValueError, InvalidOperation):
            return None
        return mapping if expected == observed else None

    def option_mark_prices(self, selection: Any, *, market: Any, tick: Any):
        if selection is None or tick is None:
            return None
        quotes = getattr(market, "option_quotes_by_instrument_id", {})
        if not isinstance(quotes, dict):
            return None
        tick_timestamp = getattr(tick, "timestamp", "")
        timestamp = (
            tick_timestamp.isoformat()
            if hasattr(tick_timestamp, "isoformat")
            else str(tick_timestamp)
        )
        selected_expiry = str(getattr(selection, "expiry", "")).replace("-", "")[:8]
        result: dict[str, Decimal] = {}
        for leg_id, identity in (
            ("call", getattr(selection, "call", None)),
            ("put", getattr(selection, "put", None)),
        ):
            if identity is None:
                return None
            instrument_id = self._actual_instrument_id(identity)
            mapping = self._mapping_for(instrument_id, identity)
            if mapping is None or mapping["expiry"] != selected_expiry:
                return None
            quote = quotes.get(instrument_id)
            if not isinstance(quote, dict):
                return None
            try:
                observed = str(quote["timestamp"])
                option_type = str(quote.get("option_type") or quote.get("right") or "").upper()
                expiry = str(quote.get("expiry") or quote.get("expiry_date") or "").replace("-", "")[:8]
                strike = Decimal(str(quote.get("strike", quote.get("strike_price"))))
                multiplier = Decimal(str(quote.get("contract_multiplier", quote.get("multiplier"))))
                bid = Decimal(str(quote.get("bid", quote.get("bid_price"))))
                ask = Decimal(str(quote.get("ask", quote.get("ask_price"))))
                last = Decimal(str(quote.get("last", quote.get("last_price"))))
            except (KeyError, TypeError, ValueError, InvalidOperation):
                return None
            if (
                quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                or str(quote.get("instrument_id") or instrument_id) != instrument_id
                or observed != timestamp
                or option_type != mapping["option_type"]
                or expiry != mapping["expiry"]
                or strike != Decimal(mapping["strike"])
                or multiplier != Decimal(mapping["contract_multiplier"])
                or bid <= 0 or ask <= bid or last <= 0
            ):
                return None
            result[leg_id] = last
        return result if set(result) == {"call", "put"} else None

    def validate_group(self, plan: Any, prepared: list[tuple]) -> None:
        normalized = []
        for item in prepared:
            if len(item) != 7:
                raise ValueError("A23_S8_PREPARED_LEG_SHAPE_INVALID")
            leg, identity, client_id, command, canonical, bid, ask = item
            actual_id = self._actual_instrument_id(identity)
            command_id = str(getattr(command, "instrument_id", "") or actual_id)
            if not actual_id or command_id != actual_id:
                raise ValueError("A23_S8_COMMAND_IDENTITY_MISMATCH")
            mapping = self._mapping_for(actual_id, identity)
            if mapping is None:
                raise ValueError("A23_S8_IDENTITY_NOT_IN_COMMON_MARKET_MANIFEST")
            leg_id = str(getattr(leg, "instrument_id", "") or "")
            if leg_id and leg_id != actual_id:
                raise ValueError("A23_S8_LEG_IDENTITY_MISMATCH")
            expiry = str(mapping["expiry"]).replace("-", "")[:8]
            option_type = str(mapping["option_type"]).upper()
            strike = Decimal(str(mapping["strike"]))
            validation_id = (
                f"SYNTHETIC_CONTRACT:A23S8:KOSPI200:{expiry}:{option_type}:{strike}"
            )
            validation_identity = SimpleNamespace(
                instrument_id=validation_id,
                expiry=expiry,
                option_type=option_type,
                strike=strike,
                contract_multiplier=Decimal(str(mapping["contract_multiplier"])),
                identity_source="OPTION_MASTER",
            )
            normalized.append(
                (leg, validation_identity, client_id, command, canonical, bid, ask)
            )
        super().validate_group(plan, normalized)

class A23S8CommonMarketReplaySourceAdapter:
    """Adapt S8 monthly quote-only evidence into the shared synthetic replay timeline."""

    accepted_source = "SYNTHETIC:DERIVED_SCENARIO"

    def __init__(self, *, dataset: str | Path, validation_adapter: A23S8CommonMarketValidationAdapter) -> None:
        self.root = Path(dataset).resolve()
        if self.root != validation_adapter.dataset:
            raise ValueError("A23_S8_REPLAY_SOURCE_DATASET_MISMATCH")
        self.validation_adapter = validation_adapter
        self.manifest = validation_adapter.manifest
        self.scenario_id = str(self.manifest.get("scenario_id") or "")
        if not self.scenario_id:
            raise ValueError("A23_S8_REPLAY_SOURCE_SCENARIO_ID_REQUIRED")
        self.identity_mapping = validation_adapter.identity_mapping

    def adapt_record(self, record: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(record, dict):
            raise ValueError("A23_S8_REPLAY_SOURCE_RECORD_REQUIRED")
        try:
            instrument_id = str(record["instrument_id"])
            timestamp = str(record["timestamp"])
            expiry = str(record["expiry"]).replace("-", "")[:8]
            option_type = str(record["option_type"]).upper()
            strike = Decimal(str(record["strike"]))
            multiplier = Decimal(str(record["contract_multiplier"]))
            bid = Decimal(str(record["bid"]))
            ask = Decimal(str(record["ask"]))
            last = Decimal(str(record["last"]))
            underlying = Decimal(str(record["underlying_price"]))
            implied_volatility = Decimal(str(record["implied_volatility"]))
        except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
            raise ValueError("A23_S8_REPLAY_SOURCE_QUOTE_FIELDS_INVALID") from exc
        if (not instrument_id.startswith("SYNTHETIC_CONTRACT:") or not timestamp
                or len(expiry) != 8 or option_type not in {"CALL", "PUT"}
                or min(strike, multiplier, bid, ask, last, underlying, implied_volatility) <= 0
                or ask < bid or record.get("source") != "SYNTHETIC:DERIVED_SCENARIO"):
            raise ValueError("A23_S8_REPLAY_SOURCE_QUOTE_INVALID")
        mapping = self.identity_mapping.get(instrument_id)
        if not isinstance(mapping, dict):
            raise ValueError("A23_S8_REPLAY_SOURCE_IDENTITY_NOT_IN_MANIFEST")
        try:
            expected = (
                str(mapping["expiry"]).replace("-", "")[:8],
                str(mapping["option_type"]).upper(),
                Decimal(str(mapping["strike"])),
                Decimal(str(mapping["contract_multiplier"])),
            )
        except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
            raise ValueError("A23_S8_REPLAY_SOURCE_MANIFEST_IDENTITY_INVALID") from exc
        if expected != (expiry, option_type, strike, multiplier):
            raise ValueError("A23_S8_REPLAY_SOURCE_IDENTITY_MISMATCH")
        tick = {
            "timestamp": timestamp,
            "synthetic_contract_id": instrument_id,
            "instrument_identity_status": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
            "source_instrument_code": instrument_id,
            "expiry": expiry,
            "option_type": option_type,
            "strike_price": str(strike),
            "contract_multiplier": str(multiplier),
            "bid_price": str(bid),
            "ask_price": str(ask),
            "last_price": str(last),
            "underlying_price": str(underlying),
            "implied_volatility": str(implied_volatility),
            "source": "SYNTHETIC:DERIVED_SCENARIO",
            "quote_only": True,
            "volume": None,
            "validation_only": True,
        }
        return {
            "provenance": "DERIVED_SCENARIO",
            "tick": tick,
            "scenario_metadata": {
                "validation_only": True,
                "scenario_id": self.scenario_id,
                "instrument_family": str(mapping.get("instrument_family") or "STANDARD"),
                "product_series": str(mapping.get("product_series") or "MONTHLY"),
            },
        }
