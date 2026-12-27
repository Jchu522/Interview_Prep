"""Checks every problem file in packs/, including the drafts and examples whose names start with _.

    python tests/check_packs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import packs  # noqa: E402
from server import run_code  # noqa: E402


def check(path):
    try:
        p = packs.read(path, "pack-" + packs.slug(path.stem))
    except ValueError as err:
        return [str(err)]
    if "solution" not in p:
        return [f"{path.name}: uses the old saved format, with no solution"]
    if run_code(p, p["starter"] + "pass", p["tests"])["ok"]:
        return [f"{path.name}: the starter code already passes"]
    r = run_code(p, p["solution"], p["tests"])
    if r["ok"]:
        return []
    return [f"{path.name}: the solution fails. {r['fatal'] or next(x for x in r['results'] if not x['ok'])}"]


if __name__ == "__main__":
    found = packs.files(drafts=True)
    names = [packs.slug(p.stem) for p in found]
    problems = [line for p in found for line in check(p)]
    problems += [f"{n}: two files have this name" for n in set(names) if names.count(n) > 1]
    print("\n".join(problems) or f"All good: {len(found)} pack problems")
    sys.exit(bool(problems))
