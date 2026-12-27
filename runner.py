"""Runs one solution against tests in a child process.

stdin: {"code", "problem", "tests"}. stdout: one JSON line per finished test.
"""
import ast
import copy
import io
import json
import sys
import time
import traceback
from collections import deque

OUTPUT_LIMIT = 4000


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


class CappedOutput(io.TextIOBase):
    """Collects print() output without letting a runaway loop eat memory."""

    def __init__(self):
        self.parts, self.size = [], 0

    def writable(self):
        return True

    def write(self, text):
        room = OUTPUT_LIMIT - self.size
        if room > 0:
            self.parts.append(text[:room])
            self.size += len(text[:room])
        return len(text)

    def text(self):
        return "".join(self.parts) + ("\n... output cut off" if self.size >= OUTPUT_LIMIT else "")


def to_list(values):
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def from_list(node):
    out = []
    while node is not None:
        out.append(node.val)
        if len(out) > 100_000:
            raise ValueError("The returned linked list never ends (it contains a cycle).")
        node = node.next
    return out


def to_tree(values):
    if not values:
        return None
    root = TreeNode(values[0])
    queue, i = deque([root]), 1
    while queue and i < len(values):
        node = queue.popleft()
        for side in ("left", "right"):
            if i < len(values):
                if values[i] is not None:
                    child = TreeNode(values[i])
                    setattr(node, side, child)
                    queue.append(child)
                i += 1
    return root


def from_tree(root):
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
        else:
            out.append(node.val)
            if len(out) > 100_000:
                raise ValueError("The returned tree never ends (it contains a cycle).")
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


def plain(value):
    """Turn a result into JSON-friendly data."""
    if isinstance(value, (list, tuple, deque)):
        return [plain(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted((plain(v) for v in value), key=repr)
    if isinstance(value, dict) or type(value).__name__ in ("dict_values", "dict_keys"):
        return {str(k): plain(v) for k, v in value.items()} if isinstance(value, dict) else [plain(v) for v in value]
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    return repr(value)


def same(got, want, close=False):
    if isinstance(got, list) and isinstance(want, list):
        return len(got) == len(want) and all(same(g, w, close) for g, w in zip(got, want))
    if isinstance(got, bool) or isinstance(want, bool):
        return got is want
    if close and isinstance(got, (int, float)) and isinstance(want, (int, float)):
        return abs(got - want) <= 1e-5
    return got == want


def matches(got, want, how, args):
    if how in CHECKERS:
        return bool(CHECKERS[how](got, want, *args))
    if isinstance(got, list) and isinstance(want, list):
        if how == "unordered_deep":
            got = [sorted(x, key=repr) if isinstance(x, list) else x for x in got]
            want = [sorted(x, key=repr) if isinstance(x, list) else x for x in want]
        if how.startswith("unordered"):
            got, want = sorted(got, key=repr), sorted(want, key=repr)
    return same(got, want, how == "float")


# ------------------------------------------------ problems with several right answers
def check_palindrome(got, want, s):
    return isinstance(got, str) and got in s and got == got[::-1] and len(got) == len(want)


def check_reorganize(got, want, s):
    return got == want if not want else (
        isinstance(got, str) and sorted(got) == sorted(s) and all(x != y for x, y in zip(got, got[1:])))


def check_happy(got, want, a, b, c):
    return (isinstance(got, str) and len(got) == len(want) and set(got) <= set("abc")
            and all(got.count(ch) <= n for ch, n in zip("abc", (a, b, c)))
            and not any(ch * 3 in got for ch in "abc"))


def check_alien(got, want, words):
    if not want:
        return got == ""
    if not isinstance(got, str) or sorted(got) != sorted(set("".join(words))):
        return False
    keys = [[got.index(c) for c in w] for w in words]
    return keys == sorted(keys)


def check_courses(got, want, n, needs):
    if not want:
        return got == []
    return isinstance(got, list) and sorted(got, key=repr) == sorted(range(n), key=repr) and all(
        got.index(b) < got.index(a) for a, b in needs)


def check_matrix(got, want, k, rows, cols):
    if not want:
        return got == []
    if not (isinstance(got, list) and len(got) == k and all(isinstance(r, list) and len(r) == k for r in got)):
        return False
    at = {v: (i, j) for i, r in enumerate(got) for j, v in enumerate(r) if v != 0}
    return (sum(v != 0 for r in got for v in r) == k and set(at) == set(range(1, k + 1))
            and all(at[a][0] < at[b][0] for a, b in rows) and all(at[a][1] < at[b][1] for a, b in cols))


def check_bst(got, want, *args):
    """Any valid search tree with the right values."""
    if not isinstance(got, list):
        return False
    values, stack, node = [], [], to_tree(got)
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        values.append(node.val)
        node = node.right
    return values == sorted(v for v in want if v is not None)


def check_edge_groups(got, want, *args):
    return isinstance(got, list) and len(got) == 2 and all(isinstance(g, list) and sorted(g) == sorted(w) for g, w in zip(got, want))


CHECKERS = {"edge_groups": check_edge_groups, "palindrome": check_palindrome, "reorganize": check_reorganize, "happy": check_happy, "alien": check_alien,
            "courses": check_courses, "matrix": check_matrix, "bst": check_bst}


# ------------------------------------------------ problems with a special calling convention
class RandomNode:
    def __init__(self, x=0, next=None, random=None):
        self.val, self.next, self.random = x, next, random


class GraphNode:
    def __init__(self, val=0, neighbors=None):
        self.val, self.neighbors = val, neighbors if neighbors is not None else []


class QuadNode:
    def __init__(self, val=False, isLeaf=False, topLeft=None, topRight=None, bottomLeft=None, bottomRight=None):
        self.val, self.isLeaf, self.topLeft, self.topRight, self.bottomLeft, self.bottomRight = (
            val, isLeaf, topLeft, topRight, bottomLeft, bottomRight)


NODES = {"random_list": RandomNode, "clone_graph": GraphNode, "quad_tree": QuadNode}


def call_cycle(new, name, space, values, pos):
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if pos >= 0:
        nodes[-1].next = nodes[pos]
    return getattr(new(), name)(nodes[0] if nodes else None)


def call_random_list(new, name, space, pairs):
    def walk(head):
        nodes = []
        while head is not None:
            nodes.append(head)
            if len(nodes) > 100_000:
                raise ValueError("The returned list never ends (it contains a cycle).")
            head = head.next
        return nodes
    nodes = [RandomNode(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        nodes[i].next = nodes[i + 1] if i + 1 < len(nodes) else None
        nodes[i].random = nodes[r] if r is not None else None
    copy = walk(getattr(new(), name)(nodes[0] if nodes else None))
    if {id(n) for n in nodes} & {id(n) for n in copy}:
        raise ValueError("The copy reuses nodes from the original list.")
    where = {id(n): i for i, n in enumerate(copy)}
    for n in copy:
        if n.random is not None and id(n.random) not in where:
            raise ValueError("A random pointer in the copy points outside the copy.")
    return [[n.val, None if n.random is None else where[id(n.random)]] for n in copy]


def call_clone_graph(new, name, space, adjacency):
    nodes = [GraphNode(i + 1) for i in range(len(adjacency))]
    for node, near in zip(nodes, adjacency):
        node.neighbors = [nodes[v - 1] for v in near]
    copy = getattr(new(), name)(nodes[0] if nodes else None)
    if copy is None:
        return []
    seen, queue = {copy.val: copy}, deque([copy])
    while queue:
        for n in queue.popleft().neighbors:
            if n.val not in seen:
                seen[n.val] = n
                queue.append(n)
            elif seen[n.val] is not n:
                raise ValueError(f"Node {n.val} was copied more than once.")
    if {id(n) for n in nodes} & {id(n) for n in seen.values()}:
        raise ValueError("The copy reuses nodes from the original graph.")
    return [[n.val for n in seen[v].neighbors] for v in sorted(seen)]


def call_quad_tree(new, name, space, grid):
    def describe(n):
        if n.isLeaf:
            return int(bool(n.val))
        return [describe(c) for c in (n.topLeft, n.topRight, n.bottomLeft, n.bottomRight)]
    return describe(getattr(new(), name)(grid))


def call_tree_nodes(new, name, space, values, p, q):
    root = to_tree(values)
    found, stack = {}, [root]
    while stack:
        n = stack.pop()
        if n:
            found[n.val] = n
            stack += [n.left, n.right]
    got = getattr(new(), name)(root, found[p], found[q])
    return got.val if isinstance(got, TreeNode) else got


def call_prefix(new, name, space, nums, *rest):
    k = getattr(new(), name)(nums, *rest)
    if not isinstance(k, int) or not 0 <= k <= len(nums):
        raise ValueError(f"Return how many elements are kept, not {k!r}.")
    return nums[:k]


def call_string_codec(new, name, space, strs):
    text = new().encode(list(strs))
    if not isinstance(text, str):
        raise ValueError("encode must return a string.")
    return new().decode(text)


def call_tree_codec(new, name, space, values):
    text = new().serialize(to_tree(values))
    if not isinstance(text, str):
        raise ValueError("serialize must return a string.")
    return from_tree(new().deserialize(text))


def call_guess(new, name, space, n, pick):
    space["guess"] = lambda num: 0 if num == pick else (-1 if num > pick else 1)
    return getattr(new(), name)(n)


class MountainArray:
    def __init__(self, values):
        self._values, self._calls = values, 0

    def get(self, index):
        self._calls += 1
        if self._calls > 100:
            raise ValueError("More than 100 calls to MountainArray.get.")
        return self._values[index]

    def length(self):
        return len(self._values)


def call_mountain(new, name, space, target, values):
    return getattr(new(), name)(target, MountainArray(values))


ADAPTERS = {"cycle": call_cycle, "random_list": call_random_list, "clone_graph": call_clone_graph,
            "quad_tree": call_quad_tree, "tree_nodes": call_tree_nodes, "prefix": call_prefix,
            "string_codec": call_string_codec, "tree_codec": call_tree_codec, "guess": call_guess,
            "mountain": call_mountain}


def user_error():
    kind, err, tb = sys.exc_info()
    frames = [f for f in traceback.extract_tb(tb) if f.filename == "solution.py"]
    if len(frames) > 6:
        frames = frames[:2] + frames[-3:]
    where = "".join(f"  line {f.lineno}, in {f.name}\n" for f in frames)
    if isinstance(err, SyntaxError) and err.filename == "solution.py":
        where = f"  line {err.lineno}: {(err.text or '').strip()}\n"
        return where + f"{kind.__name__}: {err.msg}"
    return where + f"{kind.__name__}: {err}"


def raises(kind, action):
    """For interview checks: did `action` raise this kind of error?"""
    try:
        action()
    except kind:
        return True
    return False


def run_check(code, space):
    """Run a check beside the candidate's code and return the value of its last line."""
    tree = ast.parse(code)
    scope = dict(space)
    exec(compile(ast.Module(tree.body[:-1], []), "check", "exec"), scope)
    return eval(compile(ast.Expression(tree.body[-1].value), "check", "eval"), scope)


def main():
    job = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    problem, channel = job["problem"], sys.stdout
    sys.setrecursionlimit(12_000)

    def emit(obj):
        channel.write(json.dumps(obj) + "\n")
        channel.flush()

    space = {"__name__": "solution", "ListNode": ListNode, "TreeNode": TreeNode}
    cls, adapter = problem.get("cls") or "Solution", problem.get("adapter")
    if adapter in NODES:
        space["Node"] = NODES[adapter]
    exec("from typing import *\nfrom collections import *\nfrom functools import *\nfrom itertools import *\n"
         "from heapq import *\nfrom bisect import *\nfrom math import *\n"
         "import collections, functools, itertools, heapq, bisect, math, re, random, string, operator\n", space)
    # math.pow hides the builtin; LeetCode users expect the builtin.
    space["pow"] = pow

    sys.stdout = load_output = CappedOutput()
    script = problem["kind"] == "script"
    if script:  # Interview exercises start from a clean namespace plus any provided code.
        space = {"__name__": "solution"}
        exec(compile(problem.get("support") or "", "provided.py", "exec"), space)
        space["raises"] = raises
    try:
        exec(compile(job["code"], "solution.py", "exec"), space)
        if script:
            pass
        elif problem["kind"] == "design":
            space[problem["entry"]]
        else:
            getattr(space[cls], problem["entry"])
    except BaseException as err:
        if isinstance(err, KeyError) and str(err).strip("'") in (cls, problem["entry"]):
            message = f"Couldn't find class {err}. Keep the class name from the starter code."
        else:
            message = user_error()
        emit({"fatal": message, "stdout": load_output.text()})
        return

    readers = {"list": to_list, "tree": to_tree, "lists": lambda v: [to_list(x) for x in v]}
    writers = {"list": from_list, "tree": from_tree}
    for index, test in enumerate(job["tests"]):
        sys.stdout = out = CappedOutput()
        result = {"index": index}
        given = copy.deepcopy(test["args"])  # Solutions may change their input.
        start = time.perf_counter()
        try:
            if script:
                got = run_check(given[0], space)
            elif problem["kind"] == "design":
                ops, op_args = given
                obj, got = space[problem["entry"]](*op_args[0]), [None]
                for name, args in zip(ops[1:], op_args[1:]):
                    got.append(getattr(obj, name)(*args))
            elif adapter:
                got = ADAPTERS[adapter](space[cls], problem["entry"], space, *given)
            else:
                args = [readers.get(k, lambda v: v)(a) for k, a in zip(problem["arg_kinds"], given)]
                got, kind = getattr(space[cls](), problem["entry"])(*args), problem["ret_kind"]
                if problem.get("inplace") is not None:
                    got, kind = args[problem["inplace"]], problem["arg_kinds"][problem["inplace"]]
                got = writers.get(kind, lambda v: v)(got)
            result["ms"] = round((time.perf_counter() - start) * 1000, 2)
            result["got"] = plain(got)
            result["ok"] = matches(result["got"], test["expected"], problem["compare"], test["args"])
        except BaseException:
            result["ms"] = round((time.perf_counter() - start) * 1000, 2)
            result["ok"], result["error"] = False, user_error()
        result["stdout"] = out.text()
        emit(result)


if __name__ == "__main__":
    main()
