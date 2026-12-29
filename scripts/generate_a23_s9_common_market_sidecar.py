import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from environments.high_speed.a23_s9_common_market_sidecar_generator import main

if __name__ == "__main__":
    main()
