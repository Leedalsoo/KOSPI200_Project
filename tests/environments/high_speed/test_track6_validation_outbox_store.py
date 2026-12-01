from multiprocessing import get_context
from types import SimpleNamespace

import pytest

from environments.high_speed.track6_validation_outbox_store import (
    Track6ValidationOutboxError,
    Track6ValidationOutboxStore,
)


def _command(**overrides):
    values = {
        "client_order_id": "S6-RUN-20261201-PUT",
        "instrument_id": "SYNTHETIC_CONTRACT:PUT:485",
        "broker_symbol": "SYNTHETIC_CONTRACT:PUT:485",
        "side": "BUY",
        "quantity": 1,
        "order_type": "LIMIT",
        "asset_type": "OPTION",
        "requested_price": "1.25",
        "strategy_id": "track6_daily_tail_insurance",
        "order_purpose": "DAILY_TAIL_INSURANCE_ENTRY",
        "track_id": "track6_daily_tail_insurance",
        "tag_id": "put",
        "group_id": "S6-RUN-20261201",
        "leg_id": "put",
        "position_role": "LONG_PUT",
        "instrument_identity": SimpleNamespace(
            instrument_id="SYNTHETIC_CONTRACT:PUT:485",
            symbol="SYNTHETIC_CONTRACT:PUT:485",
            expiry="20261210",
            option_type="PUT",
            strike="485",
            contract_multiplier="250000",
            identity_source="SYNTHETIC:DERIVED_SCENARIO",
        ),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _report(**overrides):
    values = {
        "client_order_id": "S6-RUN-20261201-PUT",
        "broker_order_id": "VIRTUAL-ORDER-1",
        "execution_id": "EXEC-1",
        "status": "PARTIALLY_FILLED",
        "filled_quantity": 1,
        "remaining_quantity": 1,
        "execution_price": "1.25",
        "execution_timestamp": "2026-12-01T09:01:00+09:00",
        "fee": "0",
        "rejected_reason": None,
        "group_id": "S6-RUN-20261201",
        "leg_id": "put",
        "execution_fills": (),
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_submit_intent_is_durable_and_restart_never_replays_same_client_order(tmp_path):
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201")
    store.record_submit_intent(_command())

    restarted = Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201")
    assert restarted.unresolved_client_order_ids() == ("S6-RUN-20261201-PUT",)
    with pytest.raises(Track6ValidationOutboxError, match="DUPLICATE_CLIENT_ORDER_ID"):
        restarted.record_submit_intent(_command())


def test_partial_result_remains_unresolved_until_terminal_result_is_applied(tmp_path):
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201")
    store.record_submit_intent(_command())
    store.record_execution_result(_report())
    assert store.unresolved_client_order_ids() == ("S6-RUN-20261201-PUT",)

    store.record_execution_result(_report(
        status="FILLED", filled_quantity=2, remaining_quantity=0, execution_id="EXEC-2",
    ))
    assert store.unresolved_client_order_ids() == ()


def test_cancel_intent_stays_unresolved_until_cancel_result_is_applied(tmp_path):
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201")
    store.record_submit_intent(_command())
    store.record_execution_result(_report())
    store.record_cancel_intent(_command(), reason="S6_TIMEOUT")
    assert store.unresolved_client_order_ids() == ("S6-RUN-20261201-PUT",)

    store.record_execution_result(_report(
        status="CANCELLED", filled_quantity=1, remaining_quantity=0, execution_id="EXEC-3",
    ))
    assert store.unresolved_client_order_ids() == ()


def test_reused_client_order_id_with_changed_contract_identity_fails_closed(tmp_path):
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201")
    store.record_submit_intent(_command())
    changed_identity = SimpleNamespace(
        instrument_id="SYNTHETIC_CONTRACT:CALL:515",
        symbol="SYNTHETIC_CONTRACT:CALL:515",
        expiry="20261210", option_type="CALL", strike="515",
        contract_multiplier="250000", identity_source="SYNTHETIC:DERIVED_SCENARIO",
    )
    with pytest.raises(Track6ValidationOutboxError, match="IDENTITY_CONFLICT"):
        store.record_submit_intent(_command(instrument_id="SYNTHETIC_CONTRACT:CALL:515", instrument_identity=changed_identity))


def test_outbox_hash_chain_detects_torn_or_modified_record(tmp_path):
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201")
    store.record_submit_intent(_command())
    store.path.write_bytes(store.path.read_bytes().replace(b"S6-RUN-20261201-PUT", b"S6-RUN-20261201-CALL", 1))
    with pytest.raises(Track6ValidationOutboxError, match="HASH_MISMATCH"):
        Track6ValidationOutboxStore(tmp_path, run_id="S6-RUN-20261201").unresolved_client_order_ids()


def _outbox_concurrent_submit_worker(root, result_queue):
    try:
        Track6ValidationOutboxStore(root, run_id="S6-OUTBOX-CONCURRENT").record_submit_intent(
            _command(client_order_id="S6-CONCURRENT-PUT", group_id="S6-CONCURRENT")
        )
        result_queue.put("RECORDED")
    except Track6ValidationOutboxError as exc:
        result_queue.put(str(exc))


def test_two_processes_cannot_persist_same_client_order_intent_twice(tmp_path):
    context = get_context("spawn")
    result_queue = context.Queue()
    processes = [
        context.Process(target=_outbox_concurrent_submit_worker, args=(tmp_path, result_queue))
        for _ in range(2)
    ]
    for process in processes:
        process.start()
    results = [result_queue.get(timeout=15) for _ in processes]
    for process in processes:
        process.join(timeout=15)
        assert process.exitcode == 0

    assert results.count("RECORDED") == 1
    assert any("WRITER_LOCKED" in item or "DUPLICATE_CLIENT_ORDER_ID" in item for item in results)
    store = Track6ValidationOutboxStore(tmp_path, run_id="S6-OUTBOX-CONCURRENT")
    assert sum(item["event"] == "SUBMIT_INTENT" for item in store.load_records()) == 1
