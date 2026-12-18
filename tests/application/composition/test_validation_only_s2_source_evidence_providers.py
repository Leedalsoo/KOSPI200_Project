
from __future__ import annotations

import hashlib
import json
import shutil
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

from application.composition.validation_only_runtime_evidence_supervisor import (
    ValidationOnlyRuntimeEvidenceSupervisor,
)
from application.composition.validation_only_runtime_invariant_checker import (
    ValidationOnlyRuntimeInvariantChecker,
)
from application.composition.validation_only_s2_scenario_alternative_provider import (
    ValidationOnlyS2ScenarioAlternativeProvider,
)
from application.composition.validation_only_s2_source_evidence_providers import (
    ValidationOnlyS2AcceptedOriginalPrimaryProvider,
    ValidationOnlyS2NotionSourceReconciliationProvider,
    build_validation_only_s2_runtime_evidence_chain,
)
from application.composition.validation_only_vssf_runtime_evidence_adapter import (
    ValidationOnlyVSSFRuntimeEvidenceAdapter,
)
from core.oms.track2_u19_recovery import U19RecoveryStatus, evaluate_u19_recovery
from tests.application.composition.test_validation_only_s2_scenario_alternative_provider import (
    ROOT,
    _provider,
)

TICK = SimpleNamespace(
    timestamp="2026-10-12T09:26:00+09:00",
    underlying_price=1034.62,
)
DECISIONS = ("No.1534", "No.1535", "No.1538", "No.1554", "No.1555")
SCENARIO_DIR = (
    "q25_a8_p2_recovered_track2_four_leg_quotes_v3_market_calibrated_r3_20261115"
)
ORIGINAL_PROJECT_ROOT = ROOT.parent / "Q25_A8_R10"


def _source_fixture(tmp_path: Path, *, source_capability_verified: bool = False) -> tuple[Path, Path]:
    project = tmp_path / "project"
    accepted_root = project / "data" / "accepted_market_data" / "runtime_v2"
    scenario_source = ORIGINAL_PROJECT_ROOT / "data" / "derived_scenario" / SCENARIO_DIR
    scenario_target = project / "data" / "derived_scenario" / SCENARIO_DIR
    accepted_root.mkdir(parents=True)
    scenario_target.parent.mkdir(parents=True)
    shutil.copytree(scenario_source, scenario_target)

    raw_root = tmp_path / "original" / "20261012"
    raw_root.mkdir(parents=True)
    raw_file = raw_root / "kis_vts_websocket_raw.jsonl"
    raw_file.write_text(json.dumps({"fixture_class": "SYNTHETIC", "source_adapter": "KIS_VTS_WEBSOCKET_RAW_SCHEMA_COMPAT", "source_origin": "GENERATED_TEST_FIXTURE_NOT_KIS_CAPTURE", "trading_date": "20261012", "observed_at": TICK.timestamp, "underlying_price": str(TICK.underlying_price)}) + "\n", encoding="utf-8")
    raw_digest = hashlib.sha256(raw_file.read_bytes()).hexdigest()
    (raw_root / "kis_vts_websocket_raw.jsonl.manifest.json").write_text(
        json.dumps({
            "trading_date": "20261012",
            "source": "KIS_VTS_WEBSOCKET_RAW",
            "record_count": 1,
            "fixture_class": "SYNTHETIC",
            "source_origin": "GENERATED_TEST_FIXTURE_NOT_KIS_CAPTURE",
            "file_sha256": raw_digest,
        }),
        encoding="utf-8",
    )
    (raw_root / "manifest.json").write_text(
        json.dumps({
            "trading_date": "20261012",
            "files": [{
                "path": "kis_vts_websocket_raw.jsonl",
                "sha256": raw_digest,
            }],
        }),
        encoding="utf-8",
    )

    source_partition = (
        ORIGINAL_PROJECT_ROOT / "data" / "accepted_market_data" / "runtime_v2" / "20261012.jsonl"
    )
    rows = [
        json.loads(line)
        for line in source_partition.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    for row in rows:
        row["scenario_metadata"]["source_raw_sha256"] = raw_digest
        row["scenario_metadata"].update(
            {
                "fixture_class": "SYNTHETIC",
                "source_capability_status": "SYNTHETIC_UNVERIFIED",
                "source_environment": "SYNTHETIC",
                "source_environment_status": "UNVERIFIED",
                "source_timestamp_absolute": "false",
                "source_timestamp_timezone": "UNVERIFIED",
                "source_timestamp_date_resolution": "UNVERIFIED",
                "source_time_semantics_verified": "false",
            }
        )
        if source_capability_verified:
            row["scenario_metadata"].update(
                {
                    "source_capability_status": "VERIFIED_SYNTHETIC_SIMULATION",
                    "source_environment": "SYNTHETIC_SIMULATION",
                    "source_environment_status": "SIMULATED",
                    "source_timestamp_absolute": "true",
                    "source_timestamp_timezone": "Asia/Seoul",
                    "source_timestamp_date_resolution": "TRADING_DATE",
                    "source_time_semantics_verified": "true",
                }
            )
    partition = accepted_root / "20261012.jsonl"
    partition.write_text(
        "\n".join(json.dumps(row, separators=(",", ":")) for row in rows) + "\n",
        encoding="utf-8",
    )
    partition_hash = hashlib.sha256(partition.read_bytes()).hexdigest()
    (accepted_root / "manifest.json").write_text(
        json.dumps({
            "acceptance": "ACCEPTED_FOR_PROJECT_VERIFICATION",
            "registry_id": "KOSPI200_ACCEPTED_MARKET_DATA_20261114",
            "days": [{"date": "20261012", "sha256": partition_hash}],
        }),
        encoding="utf-8",
    )
    return project, tmp_path / "original"


def test_t9_primary_checks_exact_original_four_leg_coverage_without_synthesizing():
    scope = _provider(TICK.timestamp)
    primary = ValidationOnlyS2AcceptedOriginalPrimaryProvider(
        project_root=ROOT,
        scope_provider=scope,
    )

    assert primary.is_applicable(TICK)
    assert primary(TICK) is None
    assert primary.last_diagnostic == "ACCEPTED_ORIGINAL_SYNCHRONOUS_LEG_COVERAGE_0_OF_4"


def test_t9_reconciliation_verifies_raw_hash_and_all_source_anchor_ids(tmp_path):
    project, original = _source_fixture(tmp_path)
    scope = _provider(TICK.timestamp)
    reconciliation = ValidationOnlyS2NotionSourceReconciliationProvider(
        project_root=project,
        original_source_root=original,
        scope_provider=scope,
        notion_decision_refs=DECISIONS,
    )

    assert reconciliation.is_applicable(TICK)
    assert reconciliation(TICK, ()) is None
    assert reconciliation.last_diagnostic.startswith(
        "NOTION_SOURCE_RECONCILIATION_VERIFIED:No.1534,No.1535,No.1538,No.1554,No.1555"
    )
    assert "RAW_WS_SHA256_MATCHED" in reconciliation.last_diagnostic
    assert "ANCHORS_12_OF_12" in reconciliation.last_diagnostic
    assert "ORIGINAL_LEG_COVERAGE_0_OF_4" in reconciliation.last_diagnostic


def test_t9_reconciliation_requires_mandatory_no_1534(tmp_path):
    project, original = _source_fixture(tmp_path)
    scope = _provider(TICK.timestamp)

    try:
        ValidationOnlyS2NotionSourceReconciliationProvider(
            project_root=project,
            original_source_root=original,
            scope_provider=scope,
            notion_decision_refs=("No.1535", "No.1538", "No.1554", "No.1555"),
        )
    except ValueError as exc:
        assert "No.1534" in str(exc)
    else:
        raise AssertionError("No.1534 must remain mandatory")



def _pre_entry_alternative(run_id="SYNTHETIC:T9:PRE_ENTRY"):
    bridge = SimpleNamespace(
        run_id=run_id,
        groups={},
        provenance={},
        execution_legs={},
        pending_legs={},
        position_lot_store=SimpleNamespace(
            history=lambda: (),
            open_lots=lambda: (),
            close_events=lambda: (),
        ),
        fee_ledger=SimpleNamespace(snapshot=lambda *, run_id: ()),
    )
    runtime = SimpleNamespace(
        account=SimpleNamespace(
            positions={},
            realized_pnl=Decimal(0),
            unrealized_pnl=Decimal(0),
        )
    )
    adapter = ValidationOnlyVSSFRuntimeEvidenceAdapter(
        bridge=bridge,
        vssf_runtime=runtime,
        run_id=run_id,
    )
    return ValidationOnlyS2ScenarioAlternativeProvider(
        project_root=ROOT,
        run_id=run_id,
        vssf_adapter=adapter,
        source_roots=(ORIGINAL_PROJECT_ROOT,) if ORIGINAL_PROJECT_ROOT.is_dir() else (),
    )

def test_t9_supervisor_runs_primary_then_source_reconciliation_then_synthetic_fallback(tmp_path):
    project, original = _source_fixture(tmp_path)
    alternative = _pre_entry_alternative()
    primary = ValidationOnlyS2AcceptedOriginalPrimaryProvider(
        project_root=ROOT,
        scope_provider=alternative,
    )
    reconciliation = ValidationOnlyS2NotionSourceReconciliationProvider(
        project_root=project,
        original_source_root=original,
        scope_provider=alternative,
        notion_decision_refs=DECISIONS,
    )

    class _StopSwitch:
        def __init__(self):
            self.calls = []

        def snapshot(self):
            return SimpleNamespace(status="ARMED")

        def evaluate(self, **kwargs):
            self.calls.append(kwargs)
            return SimpleNamespace(status="ARMED")

    class _Recovery:
        def recover(self, *, group_id, broker_snapshot, ledger_snapshot, expected_group_manifest=None):
            return evaluate_u19_recovery(
                group_id=group_id,
                broker_snapshot=broker_snapshot,
                ledger_snapshot=ledger_snapshot,
                expected_group_manifest=expected_group_manifest,
                require_expected_group_manifest=True,
            )

    stop = _StopSwitch()
    supervisor = ValidationOnlyRuntimeEvidenceSupervisor(
        stop_switch=stop,
        invariant_checker=ValidationOnlyRuntimeInvariantChecker(),
        u19_recovery_coordinator=_Recovery(),
        risk_guard_status_source=SimpleNamespace(
            snapshot=lambda: SimpleNamespace(
                admission_allowed=True,
                kill_switch_engaged=False,
                reason="HEALTHY",
            )
        ),
        primary_provider=primary,
        reconciliation_provider=reconciliation,
        alternative_provider=alternative,
    )

    result = supervisor.evaluate(TICK)

    assert result.candidate_source == "PROVENANCE_PRESERVING_ALTERNATIVE"
    assert result.attempts[0] == (
        "PRIMARY_ACCEPTED_ORIGINAL:ACCEPTED_ORIGINAL_SYNCHRONOUS_LEG_COVERAGE_0_OF_4"
    )
    assert result.attempts[1].startswith(
        "NOTION_AND_SOURCE_RECONCILIATION:NOTION_SOURCE_RECONCILIATION_VERIFIED:"
    )
    assert result.attempts[2] == "PROVENANCE_PRESERVING_ALTERNATIVE:VALIDATED"
    assert result.u19_decision.status is U19RecoveryStatus.FLAT_CONFIRMED
    assert result.invariant_report.status == ValidationOnlyRuntimeInvariantChecker.PASS
    assert result.stop_snapshot.status == "ARMED"
    assert len(stop.calls) == 1



def test_t10_builder_creates_complete_isolated_pre_entry_provider_chain(tmp_path):
    import pytest

    project, original = _source_fixture(tmp_path / "synthetic-kis-fixture")
    alternative = _pre_entry_alternative("SYNTHETIC:T10:PRE_ENTRY")

    class _StopSwitch:
        def __init__(self):
            self.calls = []

        def snapshot(self):
            return SimpleNamespace(status="ARMED")

        def evaluate(self, **kwargs):
            self.calls.append(kwargs)
            return SimpleNamespace(status="ARMED")

    stop = _StopSwitch()
    chain = build_validation_only_s2_runtime_evidence_chain(
        project_root=project,
        original_source_root=original,
        run_id="SYNTHETIC:T10:PRE_ENTRY",
        bridge=alternative.vssf_adapter.bridge,
        vssf_runtime=alternative.vssf_adapter.vssf_runtime,
        stop_switch=stop,
        risk_guard_status_source=SimpleNamespace(
            snapshot=lambda: SimpleNamespace(
                admission_allowed=True,
                kill_switch_engaged=False,
                reason="HEALTHY",
            )
        ),
        u19_state_store_path=tmp_path / "u19" / "state.sqlite3",
        notion_decision_refs=DECISIONS,
        scenario_source_roots=(ORIGINAL_PROJECT_ROOT,),
        candidate_id="S2-CANDIDATE-002",
    )

    assert chain.supervisor.stop_switch is stop
    assert chain.alternative_provider.candidate_id == "S2-CANDIDATE-002"
    assert chain.vssf_adapter.scope_group_id == (
        f"VALIDATION_ONLY:RUN:{chain.vssf_adapter.run_id}:CANDIDATE:S2-CANDIDATE-002"
    )
    assert chain.alternative_provider.position_phase == "PRE_ENTRY"
    _source_manifest, candidate, _profile, _quotes, _hashes = chain.alternative_provider._load_verified_sources()
    candidate_tick = SimpleNamespace(
        timestamp=candidate["observed_at"],
        underlying_price=candidate["underlying_price"],
        candidate_id="S2-CANDIDATE-002",
    )
    result = chain.supervisor.evaluate(candidate_tick)
    assert result.candidate_source == "PROVENANCE_PRESERVING_ALTERNATIVE"
    assert result.u19_decision.status is U19RecoveryStatus.FLAT_CONFIRMED
    assert result.invariant_report.status == ValidationOnlyRuntimeInvariantChecker.PASS
    assert result.stop_snapshot.status == "ARMED"
    assert chain.recovery_store.load_latest(result.u19_decision.group_id) is not None
    assert len(stop.calls) == 1


def test_t10_builder_rejects_non_armed_x2(tmp_path):
    import pytest

    project = ROOT
    original = tmp_path
    alternative = _pre_entry_alternative("SYNTHETIC:T10:PRE_ENTRY")

    with pytest.raises(ValueError, match="T10_S2_X2_NOT_ARMED"):
        build_validation_only_s2_runtime_evidence_chain(
            project_root=project,
            original_source_root=original,
            run_id="SYNTHETIC:T10:PRE_ENTRY",
            bridge=alternative.vssf_adapter.bridge,
            vssf_runtime=alternative.vssf_adapter.vssf_runtime,
            stop_switch=SimpleNamespace(snapshot=lambda: SimpleNamespace(status="TRIPPED")),
            risk_guard_status_source=SimpleNamespace(snapshot=lambda: None),
            u19_state_store_path=tmp_path / "u19" / "state.sqlite3",
            notion_decision_refs=DECISIONS,
        )

def test_t15_primary_provider_requires_verified_capability_and_absolute_source_time(tmp_path):
    project, _original = _source_fixture(tmp_path)
    calls = []

    class _FourLegPrimaryProvider(ValidationOnlyS2AcceptedOriginalPrimaryProvider):
        @staticmethod
        def _matching_original_rows(rows, candidate, timestamp):
            return tuple(rows[:4])

    def builder(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(candidate_source="ORIGINAL_ACCEPTED")

    provider = _FourLegPrimaryProvider(
        project_root=project,
        scope_provider=_provider(TICK.timestamp),
        candidate_builder=builder,
    )

    assert provider(TICK) is None
    assert provider.last_diagnostic == "ACCEPTED_ORIGINAL_SOURCE_CAPABILITY_OR_TIME_SEMANTICS_UNVERIFIED"
    assert calls == []


def test_t15_primary_provider_accepts_only_explicitly_verified_source_provenance(tmp_path):
    project, _original = _source_fixture(tmp_path, source_capability_verified=True)
    calls = []

    class _FourLegPrimaryProvider(ValidationOnlyS2AcceptedOriginalPrimaryProvider):
        @staticmethod
        def _matching_original_rows(rows, candidate, timestamp):
            return tuple(rows[:4])

    def builder(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(candidate_source="ORIGINAL_ACCEPTED")

    provider = _FourLegPrimaryProvider(
        project_root=project,
        scope_provider=_provider(TICK.timestamp),
        candidate_builder=builder,
    )

    result = provider(TICK)

    assert result.candidate_source == "ORIGINAL_ACCEPTED"
    assert provider.last_diagnostic == "ACCEPTED_ORIGINAL_CANDIDATE_BUILT"
    assert len(calls) == 1
    assert len(calls[0]["original_rows"]) == 4


def test_t15_notion_reconciliation_rejects_unverified_raw_ws_capability_even_with_verified_partition_metadata(tmp_path):
    project, original = _source_fixture(tmp_path, source_capability_verified=True)
    timing_path = original / "20261012" / "kis_vts_websocket_timing.jsonl"
    timing_path.write_text(
        json.dumps(
            {
                "tr_id": "H0IOCNT0",
                "source_capability_status": "UNVERIFIED_FOR_VTS_OFFICIAL_SAMPLE_SAYS_LIVE_ONLY",
                "source_clock_timezone": "UNVERIFIED",
                "source_date_semantics": "UNVERIFIED",
            }
        ) + chr(10),
        encoding="utf-8",
    )
    calls = []

    class _FourLegReconciliationProvider(ValidationOnlyS2NotionSourceReconciliationProvider):
        @staticmethod
        def _matching_original_rows(rows, candidate, timestamp):
            return tuple(rows[:4])

    def builder(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(candidate_source="ORIGINAL_RECONCILED")

    provider = _FourLegReconciliationProvider(
        project_root=project,
        original_source_root=original,
        scope_provider=_provider(TICK.timestamp),
        notion_decision_refs=DECISIONS,
        candidate_builder=builder,
    )

    assert provider(TICK, ()) is None
    assert "SOURCE_CAPABILITY_OR_TIME_SEMANTICS_UNVERIFIED" in provider.last_diagnostic
    assert calls == []


def test_t15_unverified_ws_capability_falls_through_to_synthetic_without_x2_trip(tmp_path):
    primary_project, _ = _source_fixture(tmp_path / "primary", source_capability_verified=False)
    reconcile_project, reconcile_original = _source_fixture(
        tmp_path / "reconcile",
        source_capability_verified=True,
    )
    timing_path = reconcile_original / "20261012" / "kis_vts_websocket_timing.jsonl"
    timing_path.write_text(
        json.dumps(
            {
                "tr_id": "H0IOCNT0",
                "source_capability_status": "UNVERIFIED_FOR_VTS_OFFICIAL_SAMPLE_SAYS_LIVE_ONLY",
                "source_clock_timezone": "UNVERIFIED",
                "source_date_semantics": "UNVERIFIED",
            }
        ) + chr(10),
        encoding="utf-8",
    )
    alternative = _pre_entry_alternative("SYNTHETIC:T15:CAPABILITY_FALLBACK")
    calls = []

    class _FourLegPrimaryProvider(ValidationOnlyS2AcceptedOriginalPrimaryProvider):
        @staticmethod
        def _matching_original_rows(rows, candidate, timestamp):
            return tuple(rows[:4])

    class _FourLegReconciliationProvider(ValidationOnlyS2NotionSourceReconciliationProvider):
        @staticmethod
        def _matching_original_rows(rows, candidate, timestamp):
            return tuple(rows[:4])

    def builder(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(candidate_source="ORIGINAL")

    primary = _FourLegPrimaryProvider(
        project_root=primary_project,
        scope_provider=alternative,
        candidate_builder=builder,
    )
    reconciliation = _FourLegReconciliationProvider(
        project_root=reconcile_project,
        original_source_root=reconcile_original,
        scope_provider=alternative,
        notion_decision_refs=DECISIONS,
        candidate_builder=builder,
    )

    class _StopSwitch:
        def __init__(self):
            self.calls = []

        def snapshot(self):
            return SimpleNamespace(status="ARMED")

        def evaluate(self, **kwargs):
            self.calls.append(kwargs)
            return SimpleNamespace(status="ARMED")

    class _Recovery:
        def recover(self, *, group_id, broker_snapshot, ledger_snapshot, expected_group_manifest=None):
            return evaluate_u19_recovery(
                group_id=group_id,
                broker_snapshot=broker_snapshot,
                ledger_snapshot=ledger_snapshot,
                expected_group_manifest=expected_group_manifest,
                require_expected_group_manifest=True,
            )

    stop = _StopSwitch()
    supervisor = ValidationOnlyRuntimeEvidenceSupervisor(
        stop_switch=stop,
        invariant_checker=ValidationOnlyRuntimeInvariantChecker(),
        u19_recovery_coordinator=_Recovery(),
        risk_guard_status_source=SimpleNamespace(
            snapshot=lambda: SimpleNamespace(
                admission_allowed=True,
                kill_switch_engaged=False,
                reason="HEALTHY",
            )
        ),
        primary_provider=primary,
        reconciliation_provider=reconciliation,
        alternative_provider=alternative,
    )

    result = supervisor.evaluate(TICK)

    assert result.candidate_source == "PROVENANCE_PRESERVING_ALTERNATIVE"
    assert "SOURCE_CAPABILITY_OR_TIME_SEMANTICS_UNVERIFIED" in result.attempts[0]
    assert "SOURCE_CAPABILITY_OR_TIME_SEMANTICS_UNVERIFIED" in result.attempts[1]
    assert result.attempts[2] == "PROVENANCE_PRESERVING_ALTERNATIVE:VALIDATED"
    assert result.stop_snapshot.status == "ARMED"
    assert calls == []
    assert len(stop.calls) == 1
