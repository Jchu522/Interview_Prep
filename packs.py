"""Problems that live in their own JSON files: the ones in packs/ and the ones added from the page.

The format is described in packs/README.md.
"""
import json
import re
from pathlib import Path

from problem_format import TOPICS, make_starter, param_names

FOLDER = Path(__file__).resolve().parent / "packs"
KINDS = {"json", "list", "tree"}
COMPARE = {"exact", "unordered", "unordered_deep", "float"}
LEVELS = ("Easy", "Medium", "Hard")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def build(raw, pid):
    """Turn a problem file into the shape the app uses. Raises ValueError saying what's wrong with it."""
    if not isinstance(raw, dict):
        raise ValueError("it must be a JSON object")
    for key in ("title", "topic", "signature", "statement", "solution"):
        if not isinstance(raw.get(key), str) or not raw[key].strip():
            raise ValueError(f"{key!r} is missing or isn't text")
    signature = raw["signature"].strip()
    try:
        params = param_names(signature)
    except SyntaxError:
        raise ValueError("'signature' must look like: twoSum(nums: List[int], target: int) -> List[int]") from None
    kinds, ret, compare = raw.get("arg_kinds") or ["json"] * len(params), raw.get("ret_kind", "json"), raw.get("compare", "exact")
    if raw.get("difficulty") not in LEVELS:
        raise ValueError(f"'difficulty' must be one of {', '.join(LEVELS)}")
    if not isinstance(kinds, list) or len(kinds) != len(params) or not all(k in KINDS for k in [*kinds, ret]):
        raise ValueError("'arg_kinds' needs one of json, list or tree per argument, and 'ret_kind' one of the same")
    if compare not in COMPARE:
        raise ValueError(f"'compare' must be one of {', '.join(sorted(COMPARE))}")
    tests = raw.get("tests")
    if not isinstance(tests, list) or len(tests) < 3:
        raise ValueError("it needs at least 3 tests")
    for n, t in enumerate(tests, 1):
        if not isinstance(t, dict) or "expected" not in t or not isinstance(t.get("args"), list) or len(t["args"]) != len(params):
            raise ValueError(f"test {n} needs 'expected', and 'args' with {len(params)} value(s)")
    return dict(id=pid, number=raw.get("number"), title=raw["title"], topic=raw["topic"], difficulty=raw["difficulty"],
                kind="function", entry=signature.split("(")[0].strip(), params=params, arg_kinds=kinds, ret_kind=ret,
                compare=compare, statement=raw["statement"], starter=make_starter(signature, kinds, ret),
                tests=[{"args": t["args"], "expected": t["expected"]} for t in tests],
                solution=raw["solution"], url=raw.get("url"), custom=True)


def read(path, pid):
    try:
        raw = json.loads(path.read_text("utf-8-sig"))
        if isinstance(raw, dict) and "starter" in raw:  # Added from the page before this format existed.
            return raw
        return build(raw, pid)
    except ValueError as err:
        raise ValueError(f"{path.name}: {err}") from None


def files(drafts=False):
    """Problem files in packs/. Names starting with _ are kept out of the app."""
    return [p for p in sorted(FOLDER.rglob("*.json")) if drafts or not p.name.startswith("_")]


def load():
    found = {}
    for path in files():
        pid = "pack-" + slug(path.stem)
        try:
            if pid in found:
                raise ValueError(f"{path.name}: another pack already has a file with this name")
            found[pid] = read(path, pid)
        except ValueError as err:
            print(f"Skipped a problem. {err}", flush=True)
    return list(found.values())


def topics(problems):
    """The usual topics, then any new ones that the added problems bring."""
    return list(dict.fromkeys([*TOPICS, *(p["topic"] for p in problems)]))
