from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from typing import Any

from contracts.futures_contract_spec import FuturesProductType, KRXFuturesContractSpecSource
from contracts.futures_identity_source_port import FuturesInstrumentIdentity
from contracts.market_data_freshness import FreshnessStatus, FreshnessVerdict
from contracts.types import OptionInstrumentIdentity


class S4ValidationOnlyFreshnessProvider:
    """Manifest-bound quote freshness for the approved S4 synthetic lifecycle only."""

    def __init__(self, *, option_master: Any, market: Any, synthetic_sources: Any,
                 max_age_seconds: int = 5) -> None:
        if option_master is None or market is None or synthetic_sources is None:
            raise ValueError("S4_SYNTHETIC_FRESHNESS_DEPENDENCIES_REQUIRED")
        if isinstance(max_age_seconds, bool) or int(max_age_seconds) < 0:
            raise ValueError("S4_SYNTHETIC_FRESHNESS_MAX_AGE_INVALID")
        self.option_master = option_master
        self.market = market
        self.synthetic_sources = synthetic_sources
        self.max_age_seconds = int(max_age_seconds)

    def __call__(self, plan: Any, leg: Any, identity: Any, command: Any) -> FreshnessVerdict:
        instrument_id = str(getattr(command, "instrument_id", "") or "").strip()
        symbol = str(getattr(command, "broker_symbol", "") or "").strip()

        def verdict(status: FreshnessStatus, reason: str, observed=None, digest=None):
            return FreshnessVerdict(
                status=status,
                reason=reason,
                policy_version="A23-STAGE11-S4-SYNTHETIC-FRESHNESS-v1",
                source="SYNTHETIC:DERIVED_SCENARIO",
                tr_id="A23_STAGE11_S4_COMMON_MARKET",
                environment="SYNTHETIC_VALIDATION_ONLY",
                instrument_id=instrument_id or None,
                symbol=symbol or None,
                source_instant=observed,
                received_at=(getattr(self.synthetic_sources, "_tick", None) and
                             datetime.fromisoformat(str(self.synthetic_sources._tick.timestamp))),
                evidence_sha256=digest,
            )

        if getattr(plan, "strategy_id", None) != "track4_gamma_scalping":
            return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S4_STRATEGY_SCOPE_REQUIRED")
        if not instrument_id or not symbol or identity is None:
            return verdict(FreshnessStatus.UNKNOWN, "S4_EXACT_COMMAND_IDENTITY_REQUIRED")
        tick = getattr(self.synthetic_sources, "_tick", None)
        if (tick is None or getattr(tick, "validation_only", False) is not True
                or not str(getattr(tick, "scenario_id", "") or "").strip()
                or not str(getattr(tick, "underlying_symbol", "") or "").strip()):
            return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_REPLAY_TICK_EVIDENCE_REQUIRED")
        try:
            replay_now = datetime.fromisoformat(str(tick.timestamp))
        except (TypeError, ValueError):
            return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_REPLAY_TIMESTAMP_INVALID")
        if replay_now.tzinfo is None:
            return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_REPLAY_TIMEZONE_REQUIRED")
        manifest_hash = str(getattr(self.synthetic_sources, "source_manifest_sha256", "") or "")
        sidecar_hash = str(getattr(self.synthetic_sources, "source_quote_sidecar_sha256", "") or "")
        if len(manifest_hash) != 64:
            return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_SOURCE_MANIFEST_HASH_REQUIRED")

        if isinstance(identity, OptionInstrumentIdentity):
            if not instrument_id.startswith("SYNTHETIC_CONTRACT:"):
                return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S4_SYNTHETIC_OPTION_ID_REQUIRED")
            master = self.option_master.get_contract_identity(symbol)
            quote = getattr(self.market, "option_quotes_by_instrument_id", {}).get(instrument_id)
            source_quote = getattr(self.synthetic_sources, "_option_quote_cache", {}).get(instrument_id)
            if master is None or not isinstance(quote, dict) or not isinstance(source_quote, dict):
                return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_OPTION_MASTER_OR_QUOTE_MISSING")
            try:
                expiry = str(identity.expiry or "").replace("-", "")[:8]
                master_expiry = str(master.expiry or "").replace("-", "")[:8]
                quote_expiry = str(quote["expiry"]).replace("-", "")[:8]
                strike = Decimal(str(identity.strike))
                multiplier = Decimal(str(identity.contract_multiplier))
                observed = datetime.fromisoformat(str(quote["timestamp"]))
                bid, ask, last = (Decimal(str(quote[key])) for key in ("bid", "ask", "last"))
                quote_multiplier = Decimal(str(quote["contract_multiplier"]))
                source_quote_time = datetime.fromisoformat(str(source_quote["timestamp"]))
                source_bid, source_ask, source_last = (
                    Decimal(str(source_quote[key])) for key in ("bid", "ask", "last")
                )
            except (KeyError, TypeError, ValueError):
                return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_OPTION_QUOTE_FIELDS_INVALID")
            if (master.stnd_iscd is not None or str(master.shrn_iscd) != instrument_id
                    or str(master.option_type).upper() != str(identity.option_type).upper()
                    or master_expiry != expiry or Decimal(str(master.strike)) != strike
                    or Decimal(str(master.contract_multiplier)) != multiplier
                    or str(identity.instrument_id) != instrument_id or str(identity.symbol) != symbol
                    or quote.get("source") != "SYNTHETIC:DERIVED_SCENARIO"
                    or str(quote.get("instrument_id", "")) != instrument_id
                    or str(quote.get("option_type", "")).upper() != str(identity.option_type).upper()
                    or quote_expiry != expiry or Decimal(str(quote.get("strike"))) != strike
                    or quote_multiplier != multiplier or bid <= 0 or ask < bid or last <= 0
                    or str(source_quote.get("instrument_id", "")) != instrument_id
                    or str(source_quote.get("expiry", "")).replace("-", "")[:8] != expiry
                    or Decimal(str(source_quote.get("strike", 0))) != strike
                    or source_quote_time != observed or source_bid != bid or source_ask != ask or source_last != last
                    or str(source_quote.get("scenario_id", "") or "") != str(tick.scenario_id)
                    or not str(source_quote.get("scenario_group_id", "") or "")):
                return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S4_SYNTHETIC_OPTION_IDENTITY_OR_QUOTE_MISMATCH", observed)
            if observed.tzinfo is None:
                return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_OPTION_QUOTE_TIMEZONE_REQUIRED", observed)
            age = (replay_now - observed).total_seconds()
            if age < 0 or age > self.max_age_seconds:
                return verdict(FreshnessStatus.STALE, "S4_SYNTHETIC_OPTION_QUOTE_STALE", observed)
            digest = sha256(
                f"{manifest_hash}|{sidecar_hash}|{tick.scenario_id}|{observed.isoformat()}|{instrument_id}|{bid}|{ask}|{last}".encode()
            ).hexdigest()
            return verdict(FreshnessStatus.FRESH, "S4_MANIFEST_BOUND_SYNTHETIC_OPTION_QUOTE", observed, digest)

        if isinstance(identity, FuturesInstrumentIdentity):
            expected_symbol = f"{str(tick.underlying_symbol).strip()}_FUTURES"
            expected_multiplier = KRXFuturesContractSpecSource.get(FuturesProductType.MINI).contract_multiplier
            if (identity.instrument_id != expected_symbol or identity.symbol != expected_symbol
                    or instrument_id != expected_symbol or symbol != expected_symbol
                    or identity.product_type is not FuturesProductType.MINI
                    or identity.contract_multiplier != expected_multiplier
                    or identity.identity_source != "SYNTHETIC:high-speed-market-model-v2"):
                return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S4_SYNTHETIC_MINI_FUTURES_IDENTITY_MISMATCH")
            try:
                price = Decimal(str(tick.underlying_price))
            except (TypeError, ValueError):
                return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_MINI_FUTURES_PRICE_INVALID")
            if price <= 0:
                return verdict(FreshnessStatus.UNKNOWN, "S4_SYNTHETIC_MINI_FUTURES_PRICE_INVALID")
            digest = sha256(
                f"{manifest_hash}|{sidecar_hash}|{tick.scenario_id}|{replay_now.isoformat()}|{instrument_id}|{price}".encode()
            ).hexdigest()
            return verdict(FreshnessStatus.FRESH, "S4_MANIFEST_BOUND_SYNTHETIC_MINI_FUTURES_QUOTE", replay_now, digest)

        return verdict(FreshnessStatus.IDENTITY_CONFLICT, "S4_UNSUPPORTED_SYNTHETIC_INSTRUMENT_IDENTITY")
