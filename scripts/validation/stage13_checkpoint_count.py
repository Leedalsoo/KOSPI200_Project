"""Read the number of durable Stage13 portfolio checkpoints."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path


def main() -> int:
    path = Path(sys.argv[1])
    if not path.is_file():
        print(0)
        return 0
    with sqlite3.connect(path, timeout=10) as connection:
        exists = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "portfolio_runtime_checkpoint"),
        ).fetchone()
        count = 0 if exists is None else connection.execute(
            "SELECT COUNT(*) FROM portfolio_runtime_checkpoint"
        ).fetchone()[0]
    print(int(count))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
