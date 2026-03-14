#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEST_DATA_DIR = ROOT / "test_data"
OUTPUT_DIR = ROOT / "output"
ENTRYPOINT = ROOT / "test.py"


def main() -> int:
    OUTPUT_DIR.mkdir(exist_ok=True)
    json_files = sorted(TEST_DATA_DIR.glob("*/*.json"))

    for input_path in json_files:
        output_path = OUTPUT_DIR / input_path.name
        print(f"evaluating {input_path.name}")
        subprocess.run(
            [sys.executable, str(ENTRYPOINT), str(input_path), str(output_path)],
            check=True,
            cwd=ROOT,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
