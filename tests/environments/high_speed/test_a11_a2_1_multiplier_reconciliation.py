import json
from decimal import Decimal
from pathlib import Path

import pytest

from contracts.kis_option_product_spec import (
    KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER,
    KIS_MINI_KOSPI200_OPTION_CONTRACT_MULTIPLIER,
    kis_option_contract_multiplier,
)

ROOT = Path(__file__).resolve().parents[3]
S9_PROFILE = ROOT / "config/validation_only/track9_independent_synthetic_contract_profile.json"


def test_official_standard_and_mini_multiplier_are_distinct_and_grounded():
    assert KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER == Decimal(250000)
    assert KIS_MINI_KOSPI200_OPTION_CONTRACT_MULTIPLIER == Decimal(50000)
    assert kis_option_contract_multiplier("STANDARD") == Decimal(250000)
    assert kis_option_contract_multiplier("MINI") == Decimal(50000)


def test_s9_one_hundred_thousand_multiplier_is_explicitly_synthetic_not_official():
    payload = json.loads(S9_PROFILE.read_text(encoding="utf-8"))
    assert payload["provenance"] == "SYNTHETIC"
    assert payload["validation_only"] is True
    assert payload["contract_multiplier"] == "100000"
    assert payload["multiplier_unit"] == "SYNTHETIC_CURRENCY_PER_INDEX_POINT"
    assert "arbitrary validation scale" in payload["notes"][0]
    for key in ("runtime_eligible", "production_runtime_eligible", "kis_api_allowed", "real_vts_allowed", "live_api_allowed", "account_api_allowed", "orders_allowed"):
        assert payload[key] is False
    with pytest.raises(ValueError, match="UNSUPPORTED"):
        kis_option_contract_multiplier("SYNTHETIC_100000")


def test_s9_reserve_sensitivity_is_not_silently_promoted_to_standard_multiplier():
    premium_points = Decimal("5.0") + Decimal("5.4")
    synthetic_fee_reserve = Decimal(500)
    synthetic_reserve = premium_points * Decimal(100000) + synthetic_fee_reserve
    standard_sensitivity = premium_points * KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER + synthetic_fee_reserve
    mini_sensitivity = premium_points * KIS_MINI_KOSPI200_OPTION_CONTRACT_MULTIPLIER + synthetic_fee_reserve
    assert synthetic_reserve == Decimal(1040500)
    assert standard_sensitivity == Decimal(2600500)
    assert mini_sensitivity == Decimal(520500)
    assert standard_sensitivity != synthetic_reserve
    assert mini_sensitivity != synthetic_reserve
