#!/usr/bin/env python3
"""Run full GOOGL multifactor pipeline."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    "fetch_data.py",
    "build_fund.py",
    "build_features.py",
    "analysis.py",
    "analysis2.py",
    "analysis3.py",
    "analysis4.py",
    "make_figs.py",
]


def main():
    for step in STEPS:
        print("\n" + "=" * 60)
        print(f"RUN {step}")
        print("=" * 60)
        r = subprocess.run([sys.executable, str(ROOT / step)], cwd=ROOT)
        if r.returncode != 0:
            raise SystemExit(f"FAILED {step} code={r.returncode}")
    print("\nALL STEPS OK")


if __name__ == "__main__":
    main()
