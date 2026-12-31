from datetime import datetime, timezone, timedelta
from decimal import Decimal
from threading import RLock
from types import SimpleNamespace

from application.composition.track9_validation_only_runtime_adapter import (
    STRATEGY_ID,
    Track9ValidationOnlyRuntimeAdapter,
)


class _PositionLotStore:
    def __init__(self, lots):
        self._lots = tuple(lots)

    def open_lots(self):
        return self._lots


def _lot(*, run_id, group_id, option_type, strike, instrument_id):
    return SimpleNamespace(
        run_id=run_id,
        group_id=group_id,
        strategy_id=STRATEGY_ID,
        side="BUY",
        remaining_quantity=1,
        instrument_id=instrument_id,
        instrument_identity=SimpleNamespace(
            expiry="2026-11-12",
            option_type=option_type,
            strike=Decimal(str(strike)),
        ),
        entry_price=Decimal("8.15"),
        contract_multiplier=Decimal("100000"),
        execution_timestamp=datetime(2026, 10, 12, 15, 0, tzinfo=timezone(timedelta(hours=9))),
    )


def _prepared_leg(option_type, strike, instrument_id):
    leg = SimpleNamespace(
        leg_id=option_type.lower(),
        side="SELL",
        quantity=1,
        position_role="OVERNIGHT_INSURANCE",
    )
    identity = SimpleNamespace(
        instrument_id=instrument_id,
        option_type=option_type,
        contract_multiplier=Decimal("100000"),
        identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    return (leg, identity, f"client-{option_type.lower()}", object(), object(), Decimal("0.04"), Decimal("0.06"))


def test_s9_close_validation_rebinds_live_group_scoped_store_when_adapter_state_is_stale():
    run_id = "S9-LIVE-LOT-STORE-TEST"
    group_id = "S9-GROUP-1"
    put_id = "SYNTHETIC_CONTRACT:S9-20261112-1047.5-PUT"
    call_id = "SYNTHETIC_CONTRACT:S9-20261112-1047.5-CALL"
    other_put_id = "SYNTHETIC_CONTRACT:S9-20261112-1050-PUT"
    other_call_id = "SYNTHETIC_CONTRACT:S9-20261112-1050-CALL"

    adapter = object.__new__(Track9ValidationOnlyRuntimeAdapter)
    adapter.run_id = run_id
    # The last strategy input is intentionally stale and contains no open lots.
    adapter._last_input = SimpleNamespace(open_lots=())
    live_store = _PositionLotStore((
        _lot(run_id=run_id, group_id=group_id, option_type="PUT", strike="1047.5", instrument_id=put_id),
        _lot(run_id=run_id, group_id=group_id, option_type="CALL", strike="1047.5", instrument_id=call_id),
        _lot(run_id=run_id, group_id="S9-GROUP-OTHER", option_type="PUT", strike="1050", instrument_id=other_put_id),
        _lot(run_id=run_id, group_id="S9-GROUP-OTHER", option_type="CALL", strike="1050", instrument_id=other_call_id),
    ))
    adapter.bind_position_lot_store(_PositionLotStore(()))
    adapter.evidence = SimpleNamespace(
        max_quantity_per_leg=1,
        scenario_id="S9-SYNTHETIC-TEST",
        manifest_sha256="manifest",
        dataset_sha256="dataset",
        risk_profile_sha256="risk",
        max_gross_premium_krw=10_000_000,
        max_loss_krw=10_000_000,
    )
    adapter.contract_profile = SimpleNamespace(contract_multiplier=Decimal("100000"))
    adapter._reserved = {}
    adapter._reservation_lock = RLock()
    adapter.risk_audit_records = []
    adapter.durable_state_store = SimpleNamespace(recovery_required=False)

    plan = SimpleNamespace(
        strategy_id=STRATEGY_ID,
        purpose="OVERNIGHT_INSURANCE_CLOSE",
        group_id=group_id,
    )
    adapter.validate_group_with_position_lot_store(
        plan,
        [
            _prepared_leg("PUT", "1047.5", put_id),
            _prepared_leg("CALL", "1047.5", call_id),
        ],
        position_lot_store=live_store,
    )

    assert adapter._position_lot_store is live_store
    assert adapter.risk_audit_records[-1]["status"] == "ALLOW_VIRTUAL_ONLY"
    assert adapter.risk_audit_records[-1]["group_id"] == group_id
