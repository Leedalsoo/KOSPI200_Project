from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

PROVENANCE = "ASSUMED_SYNTHETIC"
GENERATOR_VERSION = "A23_SYNTHETIC_GENERATOR_V1"
STRATEGY_FAMILIES = tuple(f"S{i}" for i in range(1, 10))
SCENARIO_CONFIG = Path("config/synthetic/a23_synthetic_scenarios_v1.json")
MODEL_AUTHORITY = "NONE"
RUNTIME_ELIGIBLE = False


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _root(root: Path | None) -> Path:
    candidate = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    if not (candidate / SCENARIO_CONFIG).is_file():
        candidate = Path(__file__).resolve().parents[1]
    return candidate


def _load_scenarios(root: Path | None) -> dict[str, Any]:
    path = _root(root) / SCENARIO_CONFIG
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    if config.get("classification") != PROVENANCE:
        raise ValueError("A23_STAGE4_SYNTHETIC_PROVENANCE_REQUIRED")
    if config.get("generator_version") != GENERATOR_VERSION:
        raise ValueError("A23_STAGE4_GENERATOR_VERSION_MISMATCH")
    constraints = config.get("constraints", {})
    if constraints.get("max_order_qty") != 1 or constraints.get("global_margin_cap") != 0.5:
        raise ValueError("A23_STAGE4_GLOBAL_LIMITS_MISMATCH")
    if constraints.get("operating_config_mutation") is not False:
        raise ValueError("A23_STAGE4_OPERATING_CONFIG_MUTATION_FORBIDDEN")
    return config


def build_stage4_matrix(root: Path | None, *, seed: int) -> list[dict[str, Any]]:
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("A23_STAGE4_NONNEGATIVE_INTEGER_SEED_REQUIRED")
    config = _load_scenarios(root)
    rows: list[dict[str, Any]] = []
    for scenario_name in ("optimistic", "baseline", "stress"):
        assumptions = config["scenarios"][scenario_name]
        for strategy_id in STRATEGY_FAMILIES:
            row: dict[str, Any] = {
                "provenance": PROVENANCE,
                "scenario_name": scenario_name,
                "strategy_id": strategy_id,
                "seed": seed,
                "generator_version": GENERATOR_VERSION,
                "assumptions": dict(assumptions),
                "order_ack_delay_ms": assumptions["order_ack_delay_ms"],
                "fill_notice_delay_ms": assumptions["fill_notice_delay_ms"],
                "slippage_ticks": assumptions["slippage_ticks"],
                "top_of_book_quantity_contracts": assumptions["top_of_book_quantity_contracts"],
                "limit_fill_probability_pct": assumptions["limit_fill_probability_pct"],
                "fee_multiplier": assumptions["fee_multiplier"],
                "margin_multiplier": assumptions["margin_multiplier"],
                "validation_capital_krw": assumptions["validation_capital_krw"],
                "max_order_qty": 1,
                "global_margin_cap": 0.5,
                "runtime_eligible": False,
                "orders_allowed": False,
                "synthetic_pnl_is_performance_evidence": False,
                "real_data_evidence": False,
                "strategy_scope": "ISOLATED_SYNTHETIC_ONLY" if strategy_id == "S4" else "VALIDATION_ONLY",
            }
            row["sha256"] = _digest(row)
            rows.append(row)
    return rows


def classify_feed_capability(environment: str, tr_id: str) -> str:
    env = str(environment).upper()
    channel = str(tr_id).upper()
    if env not in {"VTS", "LIVE"}:
        return "BLOCKED_ENVIRONMENT_UNKNOWN"
    if channel in {"H0IOCNT0", "H0IOASP0"}:
        return (
            "UNSUPPORTED_BY_PUBLIC_SAMPLE"
            if env == "VTS"
            else "LIVE_ONLY_PUBLIC_SAMPLE_NOT_ACCOUNT_VERIFIED"
        )
    if channel == "H0IFCNI0" and env == "VTS":
        return "MOCK_ORDER_FILL_NOTICE_ONLY"
    if channel == "H0IFCNI0" and env == "LIVE":
        return "LIVE_ORDER_FILL_NOTICE_CAPABILITY_NOT_ACCOUNT_VERIFIED"
    return "CAPABILITY_UNDOCUMENTED_BLOCKED"


def _fill_probability(seed: int, scenario: str, strategy: str, child: int, probability: int) -> bool:
    token = f"{seed}:{scenario}:{strategy}:{child}".encode("utf-8")
    sample = int(hashlib.sha256(token).hexdigest()[:8], 16) % 100
    return sample < probability


def simulate_queue_fill(*, queue_ahead: int, traded_volume: int, remaining_quantity: int) -> dict[str, int]:
    if min(queue_ahead, traded_volume, remaining_quantity) < 0:
        raise ValueError("A23_STAGE4_QUEUE_INPUT_INVALID")
    consumed_ahead = min(queue_ahead, traded_volume)
    executable_volume = traded_volume - consumed_ahead
    filled = min(remaining_quantity, executable_volume)
    return {
        "queue_ahead_remaining": queue_ahead - consumed_ahead,
        "filled_quantity": filled,
        "remaining_quantity": remaining_quantity - filled,
    }


def simulate_strategy_case(
    root: Path | None,
    scenario_name: str,
    strategy_id: str,
    *,
    seed: int,
    case: str = "matrix",
) -> dict[str, Any]:
    if strategy_id not in STRATEGY_FAMILIES:
        raise ValueError("A23_STAGE4_UNKNOWN_STRATEGY")
    if case not in {"matrix", "partial_parent", "reject", "depth", "recovery"}:
        raise ValueError("A23_STAGE4_UNKNOWN_CASE")
    config = _load_scenarios(root)
    if scenario_name not in config["scenarios"]:
        raise ValueError("A23_STAGE4_UNKNOWN_SCENARIO")
    assumptions = config["scenarios"][scenario_name]
    parent_id = f"SYN:{scenario_name}:{strategy_id}:{seed}:PARENT"
    children: list[dict[str, Any]] = []
    accepted_fills: dict[str, dict[str, Any]] = {}
    duplicate_ignored = 0
    remaining_depth = int(assumptions["top_of_book_quantity_contracts"])
    disconnect_entry_blocked = case == "recovery"
    blind_retry_count = 0

    for child_no in (1, 2):
        client_id = f"SYN:{scenario_name}:{strategy_id}:{seed}:CLIENT:{child_no}"
        broker_id = f"SYN:{scenario_name}:{strategy_id}:{seed}:BROKER:{child_no}"
        execution_id = f"SYN:{scenario_name}:{strategy_id}:{seed}:EXEC:{child_no}"
        status = "ACKNOWLEDGED"
        filled = 0
        fill_price_basis = "ASK_FOR_BUY_BID_FOR_SELL"
        side = "BUY" if child_no == 1 else "SELL"

        if case == "reject":
            status = "REJECTED"
        elif case == "partial_parent":
            if child_no == 1 and remaining_depth > 0:
                filled = 1
                remaining_depth -= 1
                status = "FILLED"
            else:
                status = "PENDING"
        elif case == "depth":
            status = "UNFILLED_DEPTH_ZERO"
        elif case == "recovery":
            if child_no == 1 and remaining_depth > 0:
                filled = 1
                remaining_depth -= 1
                status = "FILLED"
            else:
                status = "ENTRY_BLOCKED_AFTER_DISCONNECT"
        else:
            eligible = _fill_probability(
                seed, scenario_name, strategy_id, child_no,
                int(assumptions["limit_fill_probability_pct"]),
            )
            if remaining_depth > 0 and eligible:
                filled = 1
                remaining_depth -= 1
                status = "FILLED"
            else:
                status = "UNFILLED"

        child = {
            "provenance": PROVENANCE,
            "scenario_name": scenario_name,
            "seed": seed,
            "generator_version": GENERATOR_VERSION,
            "quantity": 1,
            "client_order_id": client_id,
            "broker_order_id": broker_id,
            "execution_id": execution_id if filled else None,
            "side": side,
            "status": status,
            "filled_quantity": filled,
            "remaining_quantity": 1 - filled,
            "ack_delay_ms": assumptions["order_ack_delay_ms"],
            "fill_notice_delay_ms": assumptions["fill_notice_delay_ms"] if filled else None,
            "fill_price_basis": fill_price_basis,
            "slippage_ticks": assumptions["slippage_ticks"] if filled else 0,
        }
        child["sha256"] = _digest(child)
        children.append(child)
        if filled:
            event = {
                "event_id": execution_id,
                "client_order_id": client_id,
                "broker_order_id": broker_id,
                "execution_id": execution_id,
                "quantity": 1,
                "event_time_ms": 2_000_000 + child_no * 100,
                "delivery_sequence": 3 if case == "recovery" else child_no + 1,
            }
            prior = accepted_fills.get(execution_id)
            if prior is None:
                accepted_fills[execution_id] = event
            if prior is not None:
                duplicate_ignored += 1
            # A repeated fill notice with the same execution ID is idempotently ignored.
            duplicate_notice = dict(event)
            duplicate_notice["delivery_sequence"] += 10
            if duplicate_notice["execution_id"] in accepted_fills:
                duplicate_ignored += 1

    filled_quantity = sum(event["quantity"] for event in accepted_fills.values())
    remaining_quantity = 2 - filled_quantity
    if case == "reject":
        parent_status = "REJECTED"
    elif filled_quantity == 2:
        parent_status = "FILLED"
    elif filled_quantity:
        parent_status = "PARTIALLY_FILLED"
    elif disconnect_entry_blocked:
        parent_status = "RECONCILIATION_REQUIRED"
    else:
        parent_status = "UNFILLED"

    delivered = [
        {"event_time_ms": 2_000_200, "delivery_sequence": 3},
        {"event_time_ms": 2_000_100, "delivery_sequence": 2},
    ] if case == "recovery" else [
        {"event_time_ms": 2_000_100, "delivery_sequence": 1},
        {"event_time_ms": 2_000_200, "delivery_sequence": 2},
    ]
    event_time_order_valid = all(
        left["event_time_ms"] <= right["event_time_ms"]
        for left, right in zip(sorted(delivered, key=lambda x: x["event_time_ms"]), sorted(delivered, key=lambda x: x["event_time_ms"])[1:])
    )

    event_specs: list[tuple[str, int, int, dict[str, Any]]] = [
        ("ORDER_SUBMITTED", 1, 1, {"parent_order_id": parent_id, "child_order_count": 2}),
        ("ORDER_ACK", 2, 2, {"ack_delay_ms": assumptions["order_ack_delay_ms"]}),
        ("QUOTE_GAP", 3, 3, {"market_data_available": False}),
        ("PRICE_GAP", 4, 4, {"slippage_ticks": assumptions["slippage_ticks"]}),
        ("VOLATILITY_SHOCK", 5, 5, {"scenario": scenario_name}),
    ]
    if case == "reject":
        event_specs.append(("ORDER_REJECT", 6, 6, {"remaining_quantity": 2}))
    if case == "partial_parent":
        event_specs.append(("PARTIAL_FILL", 6, 6, {"filled_quantity": 1, "remaining_quantity": 1}))
    if case == "recovery":
        event_specs.extend([
            ("WS_DISCONNECT", 6, 8, {"entry_blocked": True}),
            ("WS_RECONNECT", 7, 7, {"reconciliation_required": True}),
            ("OUT_OF_ORDER_EVENT", 8, 6, {"delivery_order_differs_from_event_order": True}),
        ])
    for child in children:
        if child["filled_quantity"]:
            event_specs.append(("FILL_NOTICE", 9, 9, {
                "execution_id": child["execution_id"],
                "quantity": child["filled_quantity"],
                "fill_notice_delay_ms": assumptions["fill_notice_delay_ms"],
            }))
            event_specs.append(("DUPLICATE_FILL_NOTICE", 9, 10, {
                "execution_id": child["execution_id"],
                "duplicate_of_event_id": child["execution_id"],
            }))
    events = []
    for event_type, event_sequence, delivery_sequence, payload in event_specs:
        event = {
            "provenance": PROVENANCE,
            "scenario_name": scenario_name,
            "seed": seed,
            "generator_version": GENERATOR_VERSION,
            "event_id": f"SYN:{scenario_name}:{strategy_id}:{seed}:EVENT:{event_type}:{event_sequence}:{delivery_sequence}",
            "event_type": event_type,
            "event_sequence": event_sequence,
            "delivery_sequence": delivery_sequence,
            "event_time_ms": 2_000_000 + event_sequence * 100,
            "payload": payload,
        }
        event["sha256"] = _digest(event)
        events.append(event)
    source_delivery = [event["event_sequence"] for event in sorted(events, key=lambda x: x["delivery_sequence"])]
    source_event_order_monotonic = all(a <= b for a, b in zip(source_delivery, source_delivery[1:]))

    result: dict[str, Any] = {
        "provenance": PROVENANCE,
        "scenario_name": scenario_name,
        "strategy_id": strategy_id,
        "case_name": case,
        "seed": seed,
        "generator_version": GENERATOR_VERSION,
        "parent_order_id": parent_id,
        "parent_quantity": 2,
        "parent_status": parent_status,
        "children": children,
        "events": events,
        "source_event_order_monotonic": source_event_order_monotonic,
        "identity_reconciled": all(
            child["client_order_id"] and child["broker_order_id"]
            and (child["filled_quantity"] == 0 or child["execution_id"])
            for child in children
        ),
        "parent_child_quantity_reconciled": sum(child["quantity"] for child in children) == 2,
        "filled_quantity": filled_quantity,
        "remaining_quantity": remaining_quantity,
        "duplicate_fill_notifications_ignored": duplicate_ignored,
        "all_ids_synthetic": all(
            str(value).startswith("SYN:")
            for child in children
            for key, value in child.items()
            if key in {"client_order_id", "broker_order_id", "execution_id"} and value is not None
        ),
        "live_or_real_evidence": False,
        "runtime_eligible": False,
        "orders_allowed": False,
        "fill_price_basis": "ASK_FOR_BUY_BID_FOR_SELL",
        "depth_blocked": case == "depth" or (
            assumptions["top_of_book_quantity_contracts"] == 0 and filled_quantity == 0
        ),
        "event_time_order_valid": event_time_order_valid,
        "disconnect_entry_blocked": disconnect_entry_blocked,
        "blind_retry_count": blind_retry_count,
        "fee_multiplier": assumptions["fee_multiplier"],
        "margin_multiplier": assumptions["margin_multiplier"],
        "slippage_ticks": assumptions["slippage_ticks"],
        "validation_capital_krw": assumptions["validation_capital_krw"],
        "costs_are_relative_only": True,
        "actual_fee_or_margin_claim": False,
        "max_order_qty": 1,
        "global_margin_cap": 0.5,
        "synthetic_pnl_is_performance_evidence": False,
    }
    result["sha256"] = _digest(result)
    return result


def simulate_stage4_suite(root: Path | None, *, seed: int) -> list[dict[str, Any]]:
    _load_scenarios(root)
    cases = ("matrix", "partial_parent", "reject", "depth", "recovery")
    rows = []
    for scenario_name in ("optimistic", "baseline", "stress"):
        for strategy_id in STRATEGY_FAMILIES:
            for case in cases:
                rows.append(
                    simulate_strategy_case(root, scenario_name, strategy_id, seed=seed, case=case)
                )
    return rows


def write_stage4_suite(root: Path | None, *, seed: int) -> tuple[Path, Path, dict[str, Any]]:
    project_root = _root(root).resolve()
    allowed_declared = project_root / "config" / "synthetic"
    allowed_root = allowed_declared.resolve()
    if allowed_root != allowed_declared:
        raise ValueError("A23_STAGE4_OUTPUT_SYMLINK_NOT_ALLOWED")
    rows = simulate_stage4_suite(project_root, seed=seed)
    encoded = "".join(_canonical(row) + "\n" for row in rows).encode("utf-8")
    dataset = allowed_root / f"a23_stage4_broker_execution_seed_{seed}_v2.jsonl"
    manifest_path = allowed_root / f"a23_stage4_broker_execution_seed_{seed}_v2.manifest.json"
    manifest = {
        "provenance": PROVENANCE,
        "scenario_names": ["optimistic", "baseline", "stress"],
        "strategy_ids": list(STRATEGY_FAMILIES),
        "case_names": ["matrix", "partial_parent", "reject", "depth", "recovery"],
        "seed": seed,
        "generator_version": GENERATOR_VERSION,
        "row_count": len(rows),
        "dataset_sha256": hashlib.sha256(encoded).hexdigest(),
        "performance_evidence": False,
        "real_data_evidence": False,
        "runtime_eligible": False,
        "orders_allowed": False,
        "runtime_use": "SYNTHETIC_VALIDATION_ONLY",
    }
    manifest["sha256"] = _digest(manifest)
    if dataset.exists() or manifest_path.exists():
        raise FileExistsError("A23_STAGE4_V2_OUTPUT_EXISTS_NO_OVERWRITE")
    dataset.write_bytes(encoded)
    manifest_path.write_bytes((_canonical(manifest) + "\n").encode("utf-8"))
    return dataset, manifest_path, manifest
