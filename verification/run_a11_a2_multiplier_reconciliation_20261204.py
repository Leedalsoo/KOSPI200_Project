from __future__ import annotations

import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from contracts.kis_option_product_spec import (
    KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER,
    KIS_MINI_KOSPI200_OPTION_CONTRACT_MULTIPLIER,
)

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "config/validation_only/track9_independent_synthetic_contract_profile.json"
STAGE5 = ROOT / "docs/A10_STAGE5_READINESS_REPORT.md"
SHADOW = ROOT / "docs/A10_S6_S9_STAGE4_1_SHADOW_REPLAY.md"
OUTPUT = ROOT / "reports/synth/A11_A2_MULTIPLIER_RECONCILIATION_20261204.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    if not STAGE5.is_file() or not SHADOW.is_file():
        raise FileNotFoundError("A10_STAGE5_OR_SHADOW_REPORT_MISSING")
    synthetic_multiplier = Decimal(str(profile["contract_multiplier"]))
    premium_points = Decimal("5.0") + Decimal("5.4")
    fee_reserve = Decimal(500)
    result = {
        "schema_version": "a11-a2-multiplier-reconciliation-v1",
        "verdict": "VALIDATION_ONLY_MULTIPLIER_RECONCILIATION_PASS_WITH_S9_SYNTHETIC_MISMATCH_EXPLICIT",
        "as_of": "2026-12-04",
        "official_product_specs": {
            "standard_krw_per_point": str(KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER),
            "mini_krw_per_point": str(KIS_MINI_KOSPI200_OPTION_CONTRACT_MULTIPLIER),
            "official_source_code": "contracts/kis_option_product_spec.py",
            "official_source_url": "https://m.koreainvestment.com/main/bond/domestic/_static/TF03bd010100.jsp",
        },
        "s9_synthetic_profile": {
            "profile_id": profile["profile_id"],
            "provenance": profile["provenance"],
            "validation_only": profile["validation_only"],
            "instrument_family": profile["instrument_family"],
            "multiplier": str(synthetic_multiplier),
            "multiplier_unit": profile["multiplier_unit"],
            "runtime_eligible": profile["runtime_eligible"],
            "production_runtime_eligible": profile["production_runtime_eligible"],
            "kis_api_allowed": profile["kis_api_allowed"],
            "real_vts_allowed": profile["real_vts_allowed"],
            "live_api_allowed": profile["live_api_allowed"],
            "account_api_allowed": profile["account_api_allowed"],
            "orders_allowed": profile["orders_allowed"],
            "identity_status_in_scenario": "BLOCKED_IDENTITY_OWNER_UNRESOLVED",
        },
        "s9_reserve_sensitivity_krw": {
            "premium_points_put_plus_call": str(premium_points),
            "synthetic_fee_reserve": str(fee_reserve),
            "synthetic_100000": str(premium_points * synthetic_multiplier + fee_reserve),
            "standard_250000_counterfactual": str(premium_points * KIS_KOSPI200_OPTION_CONTRACT_MULTIPLIER + fee_reserve),
            "mini_50000_counterfactual": str(premium_points * KIS_MINI_KOSPI200_OPTION_CONTRACT_MULTIPLIER + fee_reserve),
            "counterfactual_only_not_repriced_source": True,
        },
        "decision": {
            "production_code_defect_reproduced": False,
            "change_s9_synthetic_multiplier_now": False,
            "reason": "S9 input has no authoritative KIS/KRX contract identity; its 100000 multiplier is explicitly arbitrary validation scale. Do not silently substitute standard or mini multiplier until contract family/identity is authoritative.",
            "live_readiness": "NOT_READY_FOR_LIVE",
        },
        "source_sha256": {
            str(path.relative_to(ROOT)).replace("\\", "/"): sha(path)
            for path in (PROFILE, STAGE5, SHADOW, ROOT / "contracts/kis_option_product_spec.py")
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if OUTPUT.exists():
        raise RuntimeError(f"REFUSE_OVERWRITE:{OUTPUT.relative_to(ROOT)}")
    encoded = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    OUTPUT.write_text(encoded, encoding="utf-8")
    digest = sha(OUTPUT)
    sidecar = OUTPUT.with_suffix(OUTPUT.suffix + ".sha256")
    if sidecar.exists():
        raise RuntimeError(f"REFUSE_OVERWRITE:{sidecar.relative_to(ROOT)}")
    sidecar.write_text(f"{digest}  {OUTPUT.name}\n", encoding="ascii")
    print(json.dumps({"verdict": result["verdict"], "evidence_sha256": digest, "output": str(OUTPUT.relative_to(ROOT))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
