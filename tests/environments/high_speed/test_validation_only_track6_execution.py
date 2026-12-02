from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from environments.high_speed.validation_only_track6_execution import (
    Track6SyntheticExecutionGate,
    calculate_track6_validation_execution_fee,
)

ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "data" / "derived_scenario" / "q25_a2_1_strategy6"
MANIFEST = ROOT / "reports" / "synth" / "Q25_A2_1_S6_SYN_EVT_MANIFEST_20261102.json"


@pytest.fixture
def gate():
    return Track6SyntheticExecutionGate(dataset=DATASET, manifest_path=MANIFEST)


def prepared_leg(name: str, *, price: str, identity_id: str | None = None):
    option_type = name.upper()
    leg = SimpleNamespace(
        leg_id=name, side="BUY", quantity=1, requested_price=Decimal(price),
    )
    identity = SimpleNamespace(
        instrument_id=identity_id or f"SYNTHETIC_CONTRACT:{name}",
        identity_source="OPTION_MASTER", option_type=option_type,
        contract_multiplier=Decimal("250000"),
    )
    return (leg, identity, f"client-{name}", None, None, Decimal("0.4"), Decimal("0.5"))


def plan(group_id="S6-TEST-GROUP"):
    return SimpleNamespace(
        group_id=group_id,
        strategy_id="track6_daily_tail_insurance",
        purpose="DAILY_TAIL_INSURANCE_ENTRY",
    )


def test_synthetic_execution_gate_accepts_pair_within_frozen_budget(gate):
    gate.validate_group(plan(), [
        prepared_leg("put", price="0.4"),
        prepared_leg("call", price="0.4"),
    ])


def test_synthetic_execution_gate_rejects_pair_over_approved_validation_budget(gate):
    with pytest.raises(ValueError, match="PREMIUM_LIMIT_EXCEEDED"):
        gate.validate_group(plan(), [
            prepared_leg("put", price="1.3"),
            prepared_leg("call", price="1.2"),
        ])


def test_synthetic_execution_gate_accepts_original_602500_pair_and_audits_operational_overage(gate):
    gate.bind_run_id("Q25-S6-RISK-BUDGET-TEST")
    gate.validate_group(plan(), [
        prepared_leg("put", price="1.15"),
        prepared_leg("call", price="1.26"),
    ])

    assert gate.evidence.max_premium_krw == 622_500
    assert gate.evidence.max_loss_krw == 622_500
    assert gate.evidence.operational_reference_limit_krw == 250_000
    assert gate.risk_audit_records[-1] == {
        "group_id": "S6-TEST-GROUP",
        "group_leg_count": 2,
        "group_pair_complete": True,
        "group_leg_premiums_krw": {"put": "287500.00", "call": "315000.00"},
        "computed_gross_premium_krw": "602500.00",
        "computed_entry_fee_reserve_krw": "2383",
        "computed_exit_fee_reserve_krw": "2383",
        "computed_total_fee_reserve_krw": "4766",
        "computed_max_loss_krw": "607266.00",
        "computed_concurrent_exposure_krw": "607266.00",
        "fee_model_id": "KIS_STANDARD_BRANCH_ONLINE_KOSPI200_OPTION_2025_10_27",
        "fee_source_url": "https://m.koreainvestment.com/main/customer/guide/_static/TF04ae010000.jsp?tab=3",
        "fee_provenance": "VALIDATION_ONLY_PUBLIC_BRANCH_ACCOUNT_REFERENCE",
        "exit_fees_included": True,
        "slippage_included": False,
        "margin_included": False,
        "tax_included": False,
        "max_loss_scope": "PREMIUM_PLUS_ENTRY_AND_CONSERVATIVE_EXIT_FEE_RESERVE; SLIPPAGE_MARGIN_TAX_UNMODELED",
        "operational_reference_overage_krw": "352500.00",
        "validation_budget_overage_krw": "0",
        "validation_max_loss_overage_krw": "0",
        "run_id": "Q25-S6-RISK-BUDGET-TEST",
        "scenario_id": gate.evidence.scenario_id,
        "manifest_sha256": gate.evidence.manifest_sha256,
        "dataset_sha256": gate.evidence.dataset_sha256,
    }


def test_synthetic_execution_gate_rejects_generated_non_dataset_identity(gate):
    with pytest.raises(ValueError, match="LEG_CONTRACT_INVALID"):
        gate.validate_group(plan(), [
            prepared_leg("put", price="0.2", identity_id="SYN-20261105-PUT-487.5"),
            prepared_leg("call", price="0.2"),
        ])



def test_synthetic_execution_gate_allows_identity_bound_per_leg_exit_without_entry_budget(gate):
    exit_plan = SimpleNamespace(
        strategy_id="track6_daily_tail_insurance",
        purpose="DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT",
    )
    leg = SimpleNamespace(leg_id="close-put-001", side="SELL", quantity=1)
    identity = SimpleNamespace(
        instrument_id="SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102-PUT-487.5",
        identity_source="OPTION_MASTER", option_type="PUT",
        contract_multiplier=Decimal("250000"),
    )
    gate.validate_group(exit_plan, [
        (leg, identity, "client-close-put", None, None, Decimal("0.5"), Decimal("0.6")),
    ])

def test_synthetic_execution_gate_admits_sequential_single_legs_with_cumulative_pair_budget(gate):
    group = plan("S6-SEQUENTIAL-GROUP")
    gate.validate_group(group, [prepared_leg("put", price="1.15")])
    assert gate.risk_audit_records[-1]["computed_gross_premium_krw"] == "287500.00"
    assert gate.risk_audit_records[-1]["group_pair_complete"] is False

    gate.validate_group(group, [prepared_leg("call", price="1.26")])
    audit = gate.risk_audit_records[-1]
    assert audit["computed_gross_premium_krw"] == "602500.00"
    assert audit["group_pair_complete"] is True
    assert audit["group_leg_count"] == 2


def test_synthetic_execution_gate_blocks_second_sequential_leg_if_cumulative_cap_exceeded(gate):
    group = plan("S6-SEQUENTIAL-OVER-BUDGET")
    gate.validate_group(group, [prepared_leg("put", price="1.30")])
    with pytest.raises(ValueError, match="PREMIUM_LIMIT_EXCEEDED"):
        gate.validate_group(group, [prepared_leg("call", price="1.20")])
    assert gate.risk_audit_records[-1]["computed_gross_premium_krw"] == "625000.00"
    assert gate._group_premium_by_leg[group.group_id].keys() == {"put"}


def test_synthetic_execution_gate_allows_idempotent_revalidation_of_same_sequential_leg(gate):
    group = plan("S6-SEQUENTIAL-IDEMPOTENT")
    leg = prepared_leg("put", price="1.15")
    gate.validate_group(group, [leg])
    gate.validate_group(group, [leg])
    assert gate.risk_audit_records[-1]["computed_gross_premium_krw"] == "287500.00"
    assert gate.risk_audit_records[-1]["group_leg_count"] == 1


def test_synthetic_execution_gate_releases_group_only_when_runtime_confirms_flat(gate):
    group = plan("S6-SEQUENTIAL-RELEASE")
    gate.validate_group(group, [prepared_leg("put", price="1.15")])
    assert group.group_id in gate._group_premium_by_leg
    gate.release_group(group.group_id)
    assert group.group_id not in gate._group_premium_by_leg


def test_synthetic_execution_gate_includes_entry_fees_in_max_loss_admission(gate):
    with pytest.raises(ValueError, match="MAX_LOSS_EXCEEDED"):
        gate.validate_group(plan("S6-FEE-INCLUSIVE-MAX-LOSS"), [
            prepared_leg("put", price="1.25"),
            prepared_leg("call", price="1.24"),
        ])

    audit = gate.risk_audit_records[-1]
    assert audit["computed_gross_premium_krw"] == "622500.00"
    assert audit["computed_entry_fee_reserve_krw"] == "2462"
    assert audit["computed_exit_fee_reserve_krw"] == "2462"
    assert audit["computed_total_fee_reserve_krw"] == "4924"
    assert audit["computed_max_loss_krw"] == "627424.00"


def test_synthetic_execution_gate_rejects_pair_when_conservative_exit_fee_pushes_max_loss_over_cap(gate):
    with pytest.raises(ValueError, match="MAX_LOSS_EXCEEDED"):
        gate.validate_group(plan("S6-EXIT-FEE-RESERVE-OVERAGE"), [
            prepared_leg("put", price="1.24"),
            prepared_leg("call", price="1.24"),
        ])

    audit = gate.risk_audit_records[-1]
    assert audit["computed_gross_premium_krw"] == "620000.00"
    assert int(audit["computed_entry_fee_reserve_krw"]) > 0
    assert audit["computed_exit_fee_reserve_krw"] == audit["computed_entry_fee_reserve_krw"]
    assert Decimal(audit["computed_max_loss_krw"]) == (
        Decimal("620000") + Decimal(audit["computed_total_fee_reserve_krw"])
    )
    assert Decimal(audit["computed_max_loss_krw"]) > gate.evidence.max_loss_krw


def test_track6_execution_fee_model_charges_entry_and_exit_and_ignores_other_strategies():
    from types import SimpleNamespace

    from shared.contracts.canonical import CanonicalAssetType

    command = SimpleNamespace(
        strategy_id="track6_daily_tail_insurance",
        asset_type=CanonicalAssetType.OPTION,
        contract_multiplier=250000,
    )
    entry_fee = calculate_track6_validation_execution_fee(command, "1.15", 1)
    exit_fee = calculate_track6_validation_execution_fee(command, "0.85", 1)

    assert entry_fee > 0
    assert exit_fee > 0
    assert calculate_track6_validation_execution_fee(
        SimpleNamespace(strategy_id="other_strategy", asset_type="OPTION"), "1.15", 1
    ) == 0


def test_track6_execution_fee_model_fails_closed_without_multiplier():
    from types import SimpleNamespace

    import pytest

    command = SimpleNamespace(strategy_id="track6_daily_tail_insurance", asset_type="OPTION")
    with pytest.raises(ValueError, match="MULTIPLIER_REQUIRED"):
        calculate_track6_validation_execution_fee(command, "1.15", 1)

@pytest.mark.parametrize("quantity", [1.5, True])
def test_synthetic_execution_gate_rejects_non_integer_contract_quantity(gate, quantity):
    leg = prepared_leg("put", price="0.4")
    leg[0].quantity = quantity

    with pytest.raises(ValueError, match="TRACK6_SYNTHETIC_EXECUTION_LEG_CONTRACT_INVALID"):
        gate.validate_group(plan("S6-FRACTIONAL-QUANTITY"), [leg])


@pytest.mark.parametrize("quantity", [1.5, True])
def test_synthetic_execution_gate_rejects_non_integer_exit_quantity(gate, quantity):
    exit_plan = SimpleNamespace(
        strategy_id="track6_daily_tail_insurance",
        purpose="DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT",
    )
    leg = SimpleNamespace(leg_id="close-put", side="SELL", quantity=quantity)
    identity = SimpleNamespace(
        instrument_id="SYNTHETIC_CONTRACT:SYNTH-S6-PUT",
        identity_source="OPTION_MASTER", option_type="PUT",
        contract_multiplier=Decimal("250000"),
    )

    with pytest.raises(ValueError, match="TRACK6_SYNTHETIC_EXECUTION_EXIT_LEG_INVALID"):
        gate.validate_group(exit_plan, [
            (leg, identity, "client-close-put", None, None, Decimal("0.4"), Decimal("0.5")),
        ])
