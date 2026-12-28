from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path



def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repo_root))
    from environments.high_speed.a23_portfolio_market_generator import derive_p5_portfolio_dataset
    parser = argparse.ArgumentParser(description="Create a separate validation-only A23 portfolio market dataset")
    parser.add_argument(
        "--source",
        default=str(repo_root / "data/derived_scenario/p5_run_20261026_trend_up_seed20261026"),
    )
    parser.add_argument(
        "--output",
        default=str(repo_root / "data/derived_scenario/a23_portfolio_common_market_3m_trend_up_seed20261026"),
    )
    args = parser.parse_args()
    result = derive_p5_portfolio_dataset(
        source_root=args.source,
        output_root=args.output,
        repo_root=repo_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
