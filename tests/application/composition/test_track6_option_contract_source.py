from decimal import Decimal
from types import SimpleNamespace

from application.composition.track6_option_contract_source import (
    Track6OptionContractSource,
)


def identity(group, option_type, strike):
    prefix = f"SYNTHETIC_CONTRACT:SYNTH-S6-{group}-20261102"
    return SimpleNamespace(
        shrn_iscd=f"{prefix}-{option_type}-{strike}",
        expiry="20261102",
        option_type=option_type,
        strike=Decimal(str(strike)),
        contract_multiplier=Decimal("250000"),
    )


class Master:
    def __init__(self, identities):
        self.identities = tuple(identities)

    def list_contract_identities(self, expiry):
        return tuple(item for item in self.identities if item.expiry == expiry)


def test_synthetic_contract_selection_is_scoped_to_current_scenario_group():
    identities = []
    for group in (1, 2):
        identities.extend(
            (
                identity(group, "PUT", "487.5"),
                identity(group, "PUT", "500"),
                identity(group, "CALL", "500"),
                identity(group, "CALL", "512.5"),
            )
        )
    source = Track6OptionContractSource(Master(identities))
    selected = source.select(
        expiry="20261102",
        current_price=Decimal("500"),
        identity_prefix="SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102",
    )
    assert selected.put.shrn_iscd.endswith("-PUT-487.5")
    assert selected.call.shrn_iscd.endswith("-CALL-512.5")
    assert "SYNTH-S6-1-" in selected.put.shrn_iscd
    assert "SYNTH-S6-1-" in selected.call.shrn_iscd


def test_synthetic_contract_selection_rejects_empty_or_invalid_scope():
    source = Track6OptionContractSource(Master(()))
    try:
        source.select(
            expiry="20261102",
            current_price=Decimal("500"),
            identity_prefix="SYNTHETIC_CONTRACT:SYNTH-S6-9-20261102",
        )
    except ValueError as exc:
        assert str(exc) == "TRACK6_SYNTHETIC_IDENTITY_SCOPE_EMPTY"
    else:
        raise AssertionError("empty scenario scope must fail closed")


def test_ranked_contract_candidates_return_rank5_and_rank6_without_selecting_a_default():
    identities = [
        identity(1, "PUT", "487.5"),
        identity(1, "PUT", "485"),
        identity(1, "PUT", "500"),
        identity(1, "CALL", "500"),
        identity(1, "CALL", "512.5"),
        identity(1, "CALL", "515"),
    ]
    source = Track6OptionContractSource(Master(identities))
    candidates = source.select_ranked_candidates(
        expiry="20261102",
        current_price=Decimal("500"),
        identity_prefix="SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102",
    )
    assert [item.rank for item in candidates] == [5, 6]
    assert candidates[0].put.strike == Decimal("487.5")
    assert candidates[0].call.strike == Decimal("512.5")
    assert candidates[1].put.strike == Decimal("485")
    assert candidates[1].call.strike == Decimal("515")


def test_ranked_contract_candidates_omit_unlisted_rank_instead_of_inventing_contracts():
    identities = [
        identity(1, "PUT", "485"),
        identity(1, "PUT", "500"),
        identity(1, "CALL", "500"),
        identity(1, "CALL", "515"),
    ]
    source = Track6OptionContractSource(Master(identities))
    candidates = source.select_ranked_candidates(
        expiry="20261102",
        current_price=Decimal("500"),
        identity_prefix="SYNTHETIC_CONTRACT:SYNTH-S6-1-20261102",
    )
    assert [item.rank for item in candidates] == [6]


class UnfilteredMaster:
    def __init__(self, identities):
        self.identities = tuple(identities)

    def list_contract_identities(self, expiry):
        # Simulates a faulty/stale upstream master implementation that ignores expiry.
        return self.identities


def test_track6_contract_selection_rejects_master_rows_from_a_different_expiry():
    requested = identity(1, "PUT", "487.5")
    requested_call = identity(1, "CALL", "512.5")
    center_put = identity(1, "PUT", "500")
    center_call = identity(1, "CALL", "500")
    stale_put = SimpleNamespace(
        shrn_iscd="SYNTHETIC_CONTRACT:SYNTH-S6-1-20261030-PUT-487.5",
        expiry="20261030",
        option_type="PUT",
        strike=Decimal("487.5"),
        contract_multiplier=Decimal("250000"),
    )
    source = Track6OptionContractSource(
        UnfilteredMaster(
            (requested, requested_call, center_put, center_call, stale_put)
        )
    )

    selected = source.select(
        expiry="20261102",
        current_price=Decimal("500"),
    )

    assert selected.put.expiry == "20261102"
    assert selected.call.expiry == "20261102"


def test_ranked_track6_contract_candidates_reject_rows_from_a_different_expiry():
    center_put = identity(1, "PUT", "500")
    center_call = identity(1, "CALL", "500")
    valid_put = identity(1, "PUT", "487.5")
    valid_call = identity(1, "CALL", "512.5")
    stale_call = SimpleNamespace(
        shrn_iscd="SYNTHETIC_CONTRACT:SYNTH-S6-1-20261030-CALL-512.5",
        expiry="20261030",
        option_type="CALL",
        strike=Decimal("512.5"),
        contract_multiplier=Decimal("250000"),
    )
    source = Track6OptionContractSource(
        UnfilteredMaster((center_put, center_call, valid_put, valid_call, stale_call))
    )

    candidates = source.select_ranked_candidates(
        expiry="20261102",
        current_price=Decimal("500"),
    )

    assert len(candidates) == 1
    assert candidates[0].put.expiry == "20261102"
    assert candidates[0].call.expiry == "20261102"


def test_track6_contract_selection_rejects_mixed_standard_and_mini_pair():
    put = identity(1, "PUT", "487.5")
    call = identity(1, "CALL", "512.5")
    call.contract_multiplier = Decimal("50000")
    source = Track6OptionContractSource(Master((put, call)))

    try:
        source.select(expiry="20261102", current_price=Decimal("500"))
    except ValueError as exc:
        assert str(exc) == "TRACK6_LISTED_STRIKE_NOT_FOUND"
    else:
        raise AssertionError("mixed standard/Mini legs must not form an S6 pair")

    assert source.select_ranked_candidates(
        expiry="20261102", current_price=Decimal("500")
    ) == ()


def test_track6_contract_selection_rejects_legacy_synthetic_100k_multiplier():
    put = identity(1, "PUT", "487.5")
    call = identity(1, "CALL", "512.5")
    put.contract_multiplier = Decimal("100000")
    call.contract_multiplier = Decimal("100000")
    source = Track6OptionContractSource(Master((put, call)))

    try:
        source.select(expiry="20261102", current_price=Decimal("500"))
    except ValueError as exc:
        assert str(exc) == "TRACK6_LISTED_STRIKE_NOT_FOUND"
    else:
        raise AssertionError("legacy synthetic 100,000 multiplier must not form an S6 pair")

    assert source.select_ranked_candidates(
        expiry="20261102", current_price=Decimal("500")
    ) == ()
