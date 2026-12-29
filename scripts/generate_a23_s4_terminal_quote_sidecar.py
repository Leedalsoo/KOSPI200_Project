from __future__ import annotations

import argparse
from pathlib import Path

from environments.high_speed.a23_s4_terminal_quote_sidecar_generator import generate_s4_terminal_quote_sidecar


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the validation-only S4 terminal quote sidecar.")
    parser.add_argument("--dataset", required=True, type=Path, help="A23 common-market synthetic dataset directory")
    parser.add_argument("--output-dir", required=True, type=Path, help="Output directory for the sidecar and manifest")
    args = parser.parse_args()
    manifest = generate_s4_terminal_quote_sidecar(args.dataset, args.output_dir)
    print(f"SIDECAR_MANIFEST={manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
