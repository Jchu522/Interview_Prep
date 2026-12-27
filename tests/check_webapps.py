"""Check every web app step's Python checks: the reference solution passes, and the code before it doesn't.

The page checks need a browser, so they aren't covered here.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import server  # noqa: E402,F401
import webapp_api  # noqa: E402


def cases():
    for p in webapp_api.PROJECTS:
        before, checks = p["app"], []
        for n, s in enumerate(p["steps"], 1):
            after = s["app"] or before
            checks = checks + s["api"]
            yield p, n, before, after, s["api"], checks
            before = after


def check(case):
    p, n, before, after, new, everything = case
    where = f"{p['id']} step {n}"
    problems = [f"{where}: solution fails '{c['title']}': {r['error']}"
                for c, r in zip(everything, webapp_api.run_api_checks(p, after, everything)) if not r["ok"]]
    if new and all(r["ok"] for r in webapp_api.run_api_checks(p, before, new)):
        problems.append(f"{where}: already passes before the step is done")
    return problems


todo = list(cases())
with ThreadPoolExecutor(4) as pool:
    problems = [x for found in pool.map(check, todo) for x in found]
print("\n".join(problems) or f"All good: {len(todo)} steps, {sum(len(c[4]) for c in todo)} Python checks")
sys.exit(bool(problems))
