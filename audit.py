#!/usr/bin/env python3
"""Run the congruence check and the preserved exact-arithmetic auditors."""

from pathlib import Path
from runpy import run_path

from check_congruences import check


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions are disabled. Use python3 -E -B audit.py.")
    check()
    companion = Path(__file__).resolve().parent
    for filename in ("irreducibility.py", "verify.py"):
        run_path(str(companion / filename), run_name="__main__")
