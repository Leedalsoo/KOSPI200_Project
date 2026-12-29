from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path.cwd()))
from environments.high_speed.a23_s8_common_market_evidence import build_a23_s8_common_market_evidence
root=Path.cwd()
result=build_a23_s8_common_market_evidence(
    base_dataset=root/'data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026',
    output_dataset=root/'data/derived_scenario/a23_s8_common_market_3m_trend_up_seed20261026',
    risk_profile_source=root/'config/validation_only/q25_s8_v3/normal/risk_profile.json',
    repo_root=root,
)
print(json.dumps(result,ensure_ascii=False,indent=2))