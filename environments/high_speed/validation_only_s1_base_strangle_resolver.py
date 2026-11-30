from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from contracts.market_data_freshness import FreshnessEvidence, FreshnessPolicy, evaluate_freshness
from contracts.types import ExecutionLeg, MultiLegExecutionPlan, OptionInstrumentIdentity


class S1BaseStrangleValidationError(ValueError):
    pass


class S1BaseStranglePlanResolver:
    """Builds a validation-only S1 base-strangle group from one native Track1 proposal."""

    STRATEGY_ID = "TRACK1_TAIL_DEFENSE"
    GROUP_ID = "A8R2-S1-BASE-STRANGLE-20261117"
    PURPOSE = "S1_BASE_STRANGLE_ENTRY"
    ROLES = ("base_call", "base_put", "short_call")

    def __init__(self, manifest: dict[str, Any], quotes: list[dict[str, Any]], manifest_sha256: str):
        self.manifest = manifest
        self.manifest_sha256 = manifest_sha256
        self.active_event = "ENTRY"
        self._quotes = {
            event: {
                row["instrument_id"]: row
                for row in quotes
                if row["event"] == event
            }
            for event in ("ENTRY", "EXIT_DTE4")
        }
        self._identities: dict[str, OptionInstrumentIdentity] = {}
        self.last_plan: MultiLegExecutionPlan | None = None
        for role in self.ROLES:
            contract = manifest["source_contract_crosswalk"][role]
            self._identities[role] = OptionInstrumentIdentity(
                instrument_id=str(contract["instrument_id"]),
                symbol=str(contract["instrument_id"]),
                expiry=str(contract["expiry"]),
                option_type=str(contract["option_type"]),
                strike=Decimal(str(contract["strike"])),
                contract_multiplier=Decimal(str(contract["contract_multiplier"])),
                identity_source=str(contract["identity_source"]),
            )
        self._policy = FreshnessPolicy(
            version="NO1538_MAX_ANCHOR_AGE_893S_VALIDATION_ONLY",
            source_age_enabled=True,
            max_age=timedelta(seconds=int(manifest["quote_generation_policy"]["max_anchor_age_seconds"])),
            max_future_skew=timedelta(seconds=1),
        )

    def identity(self, role: str) -> OptionInstrumentIdentity:
        try:
            return self._identities[role]
        except KeyError as exc:
            raise S1BaseStrangleValidationError(f"R2_S1_UNKNOWN_LEG_ROLE:{role}") from exc

    def quote(self, event: str, role: str) -> dict[str, Any]:
        identity = self.identity(role)
        try:
            return self._quotes[event][identity.instrument_id]
        except KeyError as exc:
            raise S1BaseStrangleValidationError(f"R2_S1_QUOTE_MISSING:{event}:{role}") from exc

    def set_active_event(self, event: str) -> None:
        if event not in self._quotes:
            raise S1BaseStrangleValidationError(f"R2_S1_UNKNOWN_QUOTE_EVENT:{event}")
        self.active_event = event

    def register_event_quotes(self, market: Any, event: str) -> None:
        self.set_active_event(event)
        for role in self.ROLES:
            row = self.quote(event, role)
            market.register_replay_option_quote(
                symbol=str(row["instrument_id"]),
                option_type=str(row["option_type"]),
                strike=float(row["strike"]),
                expiry=str(row["expiry"]),
                bid=float(row["bid"]),
                ask=float(row["ask"]),
                last=float(row["last"]),
                timestamp=str(row["quote_timestamp"]),
                contract_multiplier=float(row["contract_multiplier"]),
                source="SYNTHETIC:DERIVED_SCENARIO",
            )

    def resolve(self, proposal: Any, *, group_id: str | None = None) -> MultiLegExecutionPlan:
        if proposal is None:
            raise S1BaseStrangleValidationError("R2_S1_NATIVE_SHORT_PROPOSAL_REQUIRED")
        expected = self.manifest["entry_event"]["natural_short_leg"]
        actual = {
            "asset_type": str(getattr(proposal, "asset_type", "")).upper(),
            "side": str(getattr(proposal, "side", "")).upper(),
            "option_type": str(getattr(proposal, "option_type", "")).upper(),
            "strike": Decimal(str(getattr(proposal, "strike", "0"))),
            "quantity": int(getattr(proposal, "proposed_quantity", 0)),
        }
        required = {
            "asset_type": "OPTION",
            "side": str(expected["side"]).upper(),
            "option_type": str(expected["option_type"]).upper(),
            "strike": Decimal(str(expected["strike"])),
            "quantity": int(expected["quantity"]),
        }
        if actual != required:
            raise S1BaseStrangleValidationError(
                f"R2_S1_NATIVE_PROPOSAL_MISMATCH:actual={actual}:expected={required}"
            )
        selected_group_id = group_id or self.GROUP_ID
        if not selected_group_id.strip():
            raise S1BaseStrangleValidationError("R2_S1_GROUP_ID_REQUIRED")

        base_call = self.identity("base_call")
        base_put = self.identity("base_put")
        short_call = self.identity("short_call")
        legs = (
            ExecutionLeg(
                leg_id="S1_BASE_CALL_LONG",
                side="BUY",
                quantity=1,
                option_type="CALL",
                strike=Decimal("892.5"),
                requested_price=None,
                position_role="NONE",
                instrument_identity=base_call,
            ),
            ExecutionLeg(
                leg_id="S1_BASE_PUT_LONG",
                side="BUY",
                quantity=1,
                option_type="PUT",
                strike=Decimal("867.5"),
                requested_price=None,
                position_role="NONE",
                instrument_identity=base_put,
            ),
            ExecutionLeg(
                leg_id=str(getattr(proposal, "tag_id", "S1_SHORT_CALL_STEP_1")),
                side="SELL",
                quantity=1,
                option_type="CALL",
                strike=Decimal("887.5"),
                requested_price=None,
                position_role="NONE",
                instrument_identity=short_call,
            ),
        )
        plan = MultiLegExecutionPlan(
            group_id=selected_group_id,
            strategy_id=self.STRATEGY_ID,
            purpose=self.PURPOSE,
            legs=legs,
            strategy_code_version="1.2.0",
            strategy_config_version=str(self.manifest["dataset_id"]),
            strategy_config_hash=self.manifest_sha256,
            attempt_id=f"{selected_group_id}:ENTRY",
        )
        self.last_plan = plan
        return plan

    def freshness_verdict(self, _plan: Any, _leg: Any, identity: OptionInstrumentIdentity, _command: Any):
        row = self.quote(self.active_event, self._role_for_identity(identity))
        source_instant = datetime.fromisoformat(row["source_anchor_received_at"])
        received_at = datetime.fromisoformat(row["quote_timestamp"])
        evidence = FreshnessEvidence(
            source="SYNTHETIC:DERIVED_SCENARIO",
            endpoint="synthetic://a8r2-s1-base-strangle",
            tr_id="H0IOASP0",
            environment="SYNTHETIC",
            instrument_id=identity.instrument_id,
            symbol=identity.symbol,
            raw_source_time=row["source_anchor_received_at"],
            source_instant=source_instant,
            received_at=received_at,
            raw_payload_sha256=str(row["source_anchor_payload_sha256"]),
            source_time_semantics_verified=True,
            capability_verified=True,
            metadata={
                "validation_only": True,
                "quote_source": "SYNTHETIC:DERIVED_SCENARIO",
                "timestamp_basis": "COLLECTOR_RECEIVED_AT_ONLY",
                "anchor_age_seconds": row["source_anchor_age_seconds"],
                "max_anchor_age_seconds": self.manifest["quote_generation_policy"]["max_anchor_age_seconds"],
                "observed_hour_semantics_verified": False,
                "future_observation_used": row["future_observation_used"],
                "price_basis": row["price_basis"],
                "source_symbol": row["source_symbol"],
            },
        )
        return evaluate_freshness(
            evidence,
            policy=self._policy,
            expected_instrument_id=identity.instrument_id,
            expected_symbol=identity.symbol,
            expected_environment="SYNTHETIC",
        )

    def _role_for_identity(self, identity: OptionInstrumentIdentity) -> str:
        for role, candidate in self._identities.items():
            if candidate.instrument_id == identity.instrument_id:
                return role
        raise S1BaseStrangleValidationError(f"R2_S1_IDENTITY_NOT_REGISTERED:{identity.instrument_id}")
