from decimal import Decimal

from infrastructure.kis.krx_kis_option_identity_resolver import (
    parse_kis_index_option_master,
)


def test_legacy_kis_master_resolver_assigns_mini_multiplier_from_type_code():
    raw = "\n".join(
        (
            "5|STD-CALL|STD-CALL-STANDARD|KOSPI200 C 20261210| |500.00",
            "6|STD-PUT|STD-PUT-STANDARD|KOSPI200 P 20261210| |500.00",
            "D|MINI-CALL|MINI-CALL-STANDARD|KOSPI200 C 20261210| |500.00",
            "E|MINI-PUT|MINI-PUT-STANDARD|KOSPI200 P 20261210| |500.00",
        )
    )

    identities = parse_kis_index_option_master(raw)

    assert identities["STD-CALL"].contract_multiplier == Decimal("250000")
    assert identities["STD-PUT"].contract_multiplier == Decimal("250000")
    assert identities["MINI-CALL"].contract_multiplier == Decimal("50000")
    assert identities["MINI-PUT"].contract_multiplier == Decimal("50000")
    assert identities["MINI-CALL"].instrument_family == "MINI"
    assert identities["MINI-PUT"].instrument_family == "MINI"
