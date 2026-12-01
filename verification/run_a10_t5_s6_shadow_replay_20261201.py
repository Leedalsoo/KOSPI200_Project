from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from collections import Counter
from dataclasses import asdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from contracts.kis_index_price_websocket_adapter import KISIndexPriceWebSocketAdapter
from contracts.kis_option_product_spec import kis_option_contract_multiplier
from core.option.option_master import (
    InMemoryOptionContractMaster,
    KisOptionContractIdentity,
)
from infrastructure.kis.kis_websocket_market_observation_normalizer import (
    KISWebSocketMarketObservationNormalizer,
    WebSocketUnderlyingContext,
)
from infrastructure.kis.kis_websocket_option_identity_resolver import (
    KISWebSocketOptionIdentityResolver,
    rows_from_snapshot,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _json_default(value: Any) -> str:
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"unsupported JSON value: {type(value).__name__}")


def build_validation_option_master(resolver, symbols: set[str]):
    rows = {
        str(row["short_code"]): row
        for row in rows_from_snapshot(resolver.target_snapshot)
    }
    master = InMemoryOptionContractMaster(auto_load_kis_source=False)
    missing: list[str] = []
    for symbol in sorted(symbols):
        row = rows.get(symbol)
        expiry_record = resolver.get_expiry_record(symbol)
        if row is None or expiry_record is None:
            missing.append(symbol)
            continue
        family = str(row["instrument_family"])
        identity = KisOptionContractIdentity(
            shrn_iscd=symbol,
            stnd_iscd=str(row.get("standard_code") or "") or None,
            expiry=expiry_record.expiry_yyyymmdd,
            option_type=str(row["option_type"]),
            strike=Decimal(str(row["strike"])),
            info_type=str(row.get("type_code") or "") or None,
            contract_multiplier=kis_option_contract_multiplier(family),
            instrument_family=family,
            product_series=str(row.get("product_series") or "") or None,
            week_label=str(row.get("week_label") or "") or None,
            expiry_source=str(expiry_record.source),
            expiry_observed_at=str(expiry_record.received_at_utc),
            expiry_endpoint=str(expiry_record.endpoint),
            expiry_tr_id=str(expiry_record.tr_id),
            expiry_response_sha256=str(expiry_record.raw_response_sha256),
            expiry_master_sha256=str(expiry_record.master_sha256),
            master_sha256=str(resolver.target_snapshot.archive_sha256),
        )
        master.register_contract_identity(identity)
    return master, missing


def replay_observed_raw(source_root: Path, day: date, temp_dir: Path, master_snapshot_date: date | None) -> dict[str, Any]:
    raw_dir = source_root / "data" / "kis_market_data_restart" / day.strftime("%Y%m%d")
    raw_path = raw_dir / "kis_vts_websocket_raw.jsonl"
    sidecar_path = raw_dir / "kis_vts_websocket_raw.jsonl.manifest.json"
    if not raw_path.is_file() or not sidecar_path.is_file():
        raise FileNotFoundError("PRESERVED_WS_RAW_OR_SIDECAR_MISSING")

    raw_sha = sha256_file(raw_path)
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8-sig"))
    if raw_sha != str(sidecar.get("file_sha256") or "").lower():
        raise ValueError("PRESERVED_WS_RAW_SIDECAR_SHA_MISMATCH")

    resolver = KISWebSocketOptionIdentityResolver.for_trading_date(
        day, project_root=source_root, target_master_snapshot_date=master_snapshot_date
    )
    option_adapter = KISIndexPriceWebSocketAdapter()
    normalizer = KISWebSocketMarketObservationNormalizer(resolver)
    counters: Counter[str] = Counter()
    iv_pair_options: dict[tuple[str, str], set[str]] = {}
    iv_observation_count = 0
    order_book_depth_counts: Counter[str] = Counter()
    symbols: set[str] = set()
    errors: list[str] = []
    last_underlying: WebSocketUnderlyingContext | None = None
    last_sequence = 0
    last_received_at: datetime | None = None
    observation_path = temp_dir / "historical_market_observations.jsonl.observations.jsonl"
    run_id = f"A10-T5-S6-OBSERVED-{day:%Y%m%d}"

    with raw_path.open("r", encoding="utf-8") as raw_handle, observation_path.open(
        "w", encoding="utf-8"
    ) as output:
        for line_number, line in enumerate(raw_handle, 1):
            if not line.strip():
                continue
            record = json.loads(line)
            counters["raw_records"] += 1
            sequence = int(record.get("sequence") or 0)
            if sequence <= last_sequence:
                counters["sequence_reversals"] += 1
            last_sequence = sequence
            received_at = datetime.fromisoformat(str(record["received_at"]))
            if last_received_at is not None and received_at < last_received_at:
                counters["receive_time_reversals"] += 1
            last_received_at = received_at

            payload = str(record.get("payload") or "")
            expected_payload_sha = str(record.get("payload_sha256") or "").lower()
            if sha256_text(payload) != expected_payload_sha:
                counters["payload_hash_mismatches"] += 1
                continue

            tr_id = str(record.get("tr_id") or "")
            counters[f"tr:{tr_id}"] += 1
            if tr_id == "H0UPCNT0":
                try:
                    underlying = option_adapter.adapt(payload, source="KIS:H0UPCNT0")
                    last_underlying = WebSocketUnderlyingContext(
                        price=underlying.price,
                        symbol="KOSPI200",
                        observed_hour=underlying.observed_hour,
                        source="KIS:H0UPCNT0:receipt_order",
                    )
                    counters["underlying_frames_valid"] += 1
                except (ValueError, RuntimeError, KeyError, TypeError, ArithmeticError) as exc:
                    counters["underlying_frame_errors"] += 1
                    if len(errors) < 10:
                        errors.append(f"underlying line {line_number}: {type(exc).__name__}: {exc}")
                continue

            if tr_id not in {"H0IOASP0", "H0IOCNT0"}:
                counters["unsupported_frames"] += 1
                continue

            try:
                observations = normalizer.normalize_frame(
                    payload,
                    received_at=received_at,
                    run_id=run_id,
                    raw_id=f"{day:%Y%m%d}:{sequence}",
                    raw_content_hash=expected_payload_sha,
                    frame_record_index=sequence,
                    session_date=day,
                    underlying=last_underlying,
                )
                for observation in observations:
                    symbols.add(observation.contract.instrument_id)
                    if observation.underlying_price is None:
                        counters["excluded_missing_underlying"] += 1
                        continue
                    if (
                        observation.quote.last is None
                        or observation.quote.bid is None
                        or observation.quote.ask is None
                    ):
                        counters["excluded_incomplete_top_of_book"] += 1
                        continue
                    if observation.analytics.implied_volatility is not None:
                        iv_observation_count += 1
                        pair_key = (
                            str(observation.contract.expiry),
                            str(observation.contract.strike),
                        )
                        iv_pair_options.setdefault(pair_key, set()).add(
                            str(observation.contract.option_type).upper()
                        )
                    metadata = dict(observation.provenance.metadata)
                    order_book_depth_counts[str(metadata.get("order_book_depth", "unknown"))] += 1
                    output.write(
                        json.dumps(
                            {
                                "schema": "canonical-market-observation-v1",
                                "observation": asdict(observation),
                            },
                            ensure_ascii=False,
                            separators=(",", ":"),
                            default=_json_default,
                        )
                        + "\n"
                    )
                    counters["canonical_observations"] += 1
            except (ValueError, RuntimeError, KeyError, TypeError, ArithmeticError) as exc:
                counters["normalization_errors"] += 1
                if len(errors) < 10:
                    errors.append(f"option line {line_number}: {type(exc).__name__}: {exc}")

    if counters["payload_hash_mismatches"]:
        raise ValueError("RAW_PAYLOAD_HASH_MISMATCH")
    if counters["normalization_errors"]:
        raise ValueError("WS_RAW_NORMALIZATION_ERRORS")

    master, missing_master_symbols = build_validation_option_master(resolver, symbols)
    identity_summary = resolver.summary(symbols=tuple(sorted(symbols)))
    if missing_master_symbols:
        identity_summary["option_master_missing_symbols"] = missing_master_symbols

    # Run the same Virtual Runtime replay entry point used by the existing strategy replay harness.
    import verification.current_strategy_replay as replay

    replay.ROOT = source_root
    result = replay.run_strategy(
        "track6_daily_tail_insurance",
        "1.0",
        observation_path,
        int(counters["canonical_observations"]),
        historical_source=replay.WEBSOCKET_SOURCE,
        trading_date=day,
        option_master=master,
        identity_summary=identity_summary,
    )
    from core.strategy.track6_daily_tail_insurance import Track6DailyTailInsurance

    s6_candidate = Track6DailyTailInsurance()
    result["selected_strategy_keys"] = [["track6_daily_tail_insurance", "1.0"]]
    result["selected_strategy_gate"] = {
        "runtime_config_verified": s6_candidate.runtime_config_verified,
        "risk_limits_available": s6_candidate.risk_limits_available,
        "entry_enabled": True,
        "effective_entry_state": (
            "BLOCKED_CONFIG"
            if not s6_candidate.runtime_config_verified or not s6_candidate.risk_limits_available
            else "CONFIGURED"
        ),
        "account_risk_basis": "A10 Stage 1-C null/fail-closed",
    }
    result["raw_input"] = {
        "path": str(raw_path),
        "sha256": raw_sha,
        "sidecar_sha256": sha256_file(sidecar_path),
        "record_count_manifest": sidecar.get("record_count"),
        "record_count_read": counters["raw_records"],
        "tr_counts": {
            "H0IOASP0": counters["tr:H0IOASP0"],
            "H0IOCNT0": counters["tr:H0IOCNT0"],
            "H0IFCNT0": counters["tr:H0IFCNT0"],
            "H0UPCNT0": counters["tr:H0UPCNT0"],
        },
        "payload_hash_mismatches": counters["payload_hash_mismatches"],
        "receive_time_reversals": counters["receive_time_reversals"],
        "sequence_reversals": counters["sequence_reversals"],
    }
    result["normalization"] = {
        "canonical_observations": counters["canonical_observations"],
        "excluded_missing_underlying": counters["excluded_missing_underlying"],
        "excluded_incomplete_top_of_book": counters["excluded_incomplete_top_of_book"],
        "iv_observations": iv_observation_count,
        "iv_expiry_strike_pairs": len(iv_pair_options),
        "iv_complete_call_put_pairs": sum(
            {"CALL", "PUT"}.issubset(option_types)
            for option_types in iv_pair_options.values()
        ),
        "iv_call_only_pairs": sum(
            option_types == {"CALL"} for option_types in iv_pair_options.values()
        ),
        "iv_put_only_pairs": sum(
            option_types == {"PUT"} for option_types in iv_pair_options.values()
        ),
        "iv_unit": "source-native-unverified",
        "order_book_depth_counts": dict(order_book_depth_counts),
        "underlying_frames_valid": counters["underlying_frames_valid"],
        "normalization_errors": counters["normalization_errors"],
        "underlying_frame_errors": counters["underlying_frame_errors"],
        "unsupported_frames": counters["unsupported_frames"],
        "symbols": len(symbols),
        "identity_resolved": identity_summary.get("resolved_symbols", 0),
        "identity_unresolved": identity_summary.get("unresolved_symbols", 0),
        "option_master_missing_symbols": missing_master_symbols,
        "master_snapshot": resolver.target_snapshot.archive_path.name,
        "master_sha256": resolver.target_snapshot.archive_sha256,
        "multiplier_provenance": (
            "KIS/KRX product-spec code constant used only for validation plumbing; "
            "not verified against live KIS account/provider fields"
        ),
        "timestamp_policy": (
            "H0IOCNT0 source time is retained as an unverified candidate; H0IOASP0 observed_at uses receipt time. "
            "H0UPCNT0 underlying is attached by raw receipt order."
        ),
    }
    result["canonical_observation_sha256"] = sha256_file(observation_path)
    result["canonical_observation_bytes"] = observation_path.stat().st_size
    result["normalization_error_samples"] = errors
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--date", default="20261113")
    parser.add_argument("--master-snapshot-date", default=None)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    day = date(int(args.date[:4]), int(args.date[4:6]), int(args.date[6:8]))
    master_snapshot_date = (
        date(
            int(args.master_snapshot_date[:4]),
            int(args.master_snapshot_date[4:6]),
            int(args.master_snapshot_date[6:8]),
        )
        if args.master_snapshot_date
        else None
    )
    source_root = args.source_root.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"a10_t5_s6_{day:%Y%m%d}_") as temp:
        temp_dir = Path(temp)
        result = replay_observed_raw(source_root, day, temp_dir, master_snapshot_date)

        supplement_path = PROJECT_ROOT / "reports" / "synth" / "Q25_A10_S6_OUTBOX_E2E_20261201.json"
        supplement = json.loads(supplement_path.read_text(encoding="utf-8"))
        result["synthetic_supplement"] = {
            "path": str(supplement_path.relative_to(PROJECT_ROOT)),
            "sha256": sha256_file(supplement_path),
            "authority": supplement.get("authority"),
            "verdict": supplement.get("verdict"),
            "runs": {
                "FAST": supplement.get("runs", {}).get("FAST"),
                "DETAILED": supplement.get("runs", {}).get("DETAILED"),
            },
            "scope": "synthetic pipeline supplement only; not market-observed signal/PnL",
        }
        result["verdict"] = (
            "VALIDATION_ONLY_PASS"
            if not result.get("errors")
            and result.get("processed_ticks", 0) > 0
            and result.get("invalid_observation_count", 0) == 0
            and result.get("quote_only_event_count", 0) == 0
            and supplement.get("verdict") == "PSB_PASS"
            else "VALIDATION_ONLY_PARTIAL"
        )
        selected_gate = result.get("selected_strategy_gate") or {}
        result["natural_signal_outcome"] = (
            "NO_SIGNAL_FAIL_CLOSED_CONFIG"
            if (result.get("result") or {}).get("signals", 0) == 0
            and not selected_gate.get("runtime_config_verified")
            and not selected_gate.get("risk_limits_available")
            else "SIGNAL_OBSERVED" if (result.get("result") or {}).get("signals", 0) > 0
            else "NO_SIGNAL_OTHER_OR_UNRESOLVED"
        )
        result["authority"] = "VALIDATION_ONLY_MIXED_PROVENANCE_NON_AUTHORITATIVE"
        result["trading_date"] = day.strftime("%Y%m%d")
        result["master_snapshot_date"] = (
            master_snapshot_date.strftime("%Y%m%d") if master_snapshot_date else None
        )
        result["strategy_scope"] = "S6 only; first_rank=5; timeout_split=per_order"
        result["safety"] = {
            "environment": "VIRTUAL",
            "live": False,
            "real_vts": False,
            "broker_api": False,
            "order_api": False,
            "new_collection": False,
            "account_risk_limits": "NULL_FAIL_CLOSED",
            "runtime_config": "NOT_OPERATIONALLY_VERIFIED",
            "market_pnl_claim": False,
        }

    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=_json_default) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "sha256": sha256_file(args.output),
        "verdict": result["verdict"],
        "processed_ticks": result.get("processed_ticks"),
        "signals": (result.get("result") or {}).get("signals", 0),
        "approved": (result.get("result") or {}).get("approved", 0),
        "routed": (result.get("result") or {}).get("routed", 0),
        "filled": (result.get("result") or {}).get("filled", 0),
        "invalid_observations": result.get("invalid_observation_count"),
        "identity_resolved": (result.get("normalization") or {}).get("identity_resolved"),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())