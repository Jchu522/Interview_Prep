"""Checks every interview exercise with its reference solution.

    py tests/check_interviews.py
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from interviews import INTERVIEWS  # noqa: E402
from server import as_script, run_code  # noqa: E402


def check(ex):
    bad, script = [], as_script(ex)
    for n, phase in enumerate(ex["phases"], 1):
        r = run_code(script, ex["solution"], phase["checks"])
        if not r["ok"]:
            fail = r["fatal"] or next(x for x in r["results"] if not x["ok"])
            bad.append(f"{ex['id']} phase {n}: {fail}")
        if run_code(script, ex["starter"], phase["checks"])["ok"]:
            bad.append(f"{ex['id']} phase {n}: starter code already passes")
    return bad


if __name__ == "__main__":
    with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as pool:
        problems = [line for lines in pool.map(check, INTERVIEWS) for line in lines]
    print("\n".join(problems) or f"All good: {len(INTERVIEWS)} interviews, "
          f"{sum(len(p['checks']) for e in INTERVIEWS for p in e['phases'])} checks")
    sys.exit(bool(problems))
