"""Helpers that describe problems in the format the app uses."""
import ast
import re

from roadmap import ROADMAP

TOPICS = list(ROADMAP)
INFO = {slug: (number, title, topic, level) for topic, rows in ROADMAP.items() for slug, number, title, level in rows}

LIST_DEF = """# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

"""
TREE_DEF = """# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

"""


def make_starter(sig, arg_kinds, ret_kind):
    kinds = set(arg_kinds) | {ret_kind}
    head = (LIST_DEF if kinds & {"list", "lists"} else "") + (TREE_DEF if "tree" in kinds else "")
    name, rest = sig.split("(", 1)
    return f"{head}class Solution:\n    def {name}(self, {rest}:\n        \n"


def param_names(sig):
    fn = ast.parse(f"def {sig}: pass").body[0]
    return [a.arg for a in fn.args.args]


PROBLEMS = []


def P(slug, num, title, topic, diff, sig, statement, tests, args=None, ret="json", cmp="exact"):
    names = param_names(sig)
    args = args or ["json"] * len(names)
    PROBLEMS.append(dict(
        id=slug, number=num, title=title, topic=topic, difficulty=diff, kind="function",
        entry=sig.split("(")[0], params=names, arg_kinds=args, ret_kind=ret, compare=cmp,
        statement=statement.strip(), starter=make_starter(sig, args, ret),
        tests=[dict(args=list(a), expected=e) for a, e in tests],
        url=f"https://leetcode.com/problems/{slug}/"))


def D(slug, num, title, topic, diff, cls, starter, statement, tests):
    """Design problem: each test is (operations, argument lists, expected returns)."""
    PROBLEMS.append(dict(
        id=slug, number=num, title=title, topic=topic, difficulty=diff, kind="design",
        entry=cls, params=["operations", "arguments"], arg_kinds=["json", "json"],
        ret_kind="json", compare="exact", statement=statement.strip(), starter=starter,
        tests=[dict(args=[o, a], expected=e) for o, a, e in tests],
        url=f"https://leetcode.com/problems/{slug}/"))


def link(slug):
    return f"https://leetcode.com/problems/{slug}/"


def with_constraints(text, constraints):
    lines = "\n".join(f"- `{c.strip()}`" for c in constraints.split(";") if c.strip())
    return text.strip() + (f"\n\n**Constraints**\n{lines}" if lines else "")


def A(slug, sig, text, constraints, tests, sol, args=None, ret="json", cmp="exact", params=None,
      adapter=None, inplace=None, starter=None, cls="Solution"):
    """Function problem. `sol` is the body of a reference solution (or a whole class when `starter` is given).

    adapter: name of a special calling convention in runner.py. inplace: index of the argument to check afterwards.
    """
    number, title, topic, level = INFO[slug]
    names = param_names(sig)
    args = args or ["json"] * len(names)
    code = starter or make_starter(sig, args, ret)
    body = sol if starter else code.rstrip() + "\n" + "\n".join(" " * 8 + s for s in sol.strip().splitlines())
    PROBLEMS.append(dict(
        id=slug, number=number, title=title, topic=topic, difficulty=level, kind="function", cls=cls,
        entry=sig.split("(")[0], params=params or names, arg_kinds=args, ret_kind=ret, compare=cmp,
        adapter=adapter, inplace=inplace, statement=with_constraints(text, constraints), starter=code,
        tests=[dict(args=list(a), expected=e) for a, e in tests], solution=body, url=link(slug)))


def C(slug, cls, methods, text, constraints, tests, sol):
    """Class-design problem. Each test reads like "MinStack(); push(1); top()->1"."""
    number, title, topic, level = INFO[slug]
    starter = f"class {cls}:\n"
    for m in methods:
        name, rest = m.split("(", 1)
        starter += f"\n    def {name}(self{'' if rest.startswith(')') else ', '}{rest}:\n        \n"
    parsed = []
    for t in tests:
        ops, op_args, want = [], [], []
        for call in t.split("; "):
            name, a, _, e = re.fullmatch(r"(\w+)\((.*?)\)(->(.*))?", call.strip()).groups()
            ops.append(name)
            op_args.append(ast.literal_eval(f"[{a}]"))
            want.append(ast.literal_eval(e) if e else None)
        parsed.append(dict(args=[ops, op_args], expected=want))
    PROBLEMS.append(dict(
        id=slug, number=number, title=title, topic=topic, difficulty=level, kind="design", cls=cls, entry=cls,
        params=["operations", "arguments"], arg_kinds=["json", "json"], ret_kind="json", compare="exact",
        statement=with_constraints(text, constraints), starter=starter, tests=parsed, solution=sol, url=link(slug)))
