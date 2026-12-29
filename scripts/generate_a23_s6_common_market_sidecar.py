from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path.cwd()))
from environments.high_speed.a23_s6_common_market_sidecar_generator import generate_s6_common_market_sidecar
root=Path.cwd()
result=generate_s6_common_market_sidecar(
    base_dataset=root/'data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026',
    output_dataset=root/'data/derived_scenario/a23_s6_common_market_weekly_sidecar_3m_trend_up_seed20261026',
    manifest_path=root/'config/validation_only/a23_portfolio_common_market/s6_sidecar_manifest.json',
    repo_root=root,
)
print(json.dumps(result,ensure_ascii=False,indent=2))