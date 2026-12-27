"""Writes bank/more_tests.json: extra edge cases and random cases for every problem (spoilers!).

    py tests/make_tests.py          show what would be written
    py tests/make_tests.py --write  write it

Every expected answer has to come out the same from two solutions: the fast reference one, and a slow,
simple one below that works a different way. A case they disagree on is reported and nothing is written.
"""
import copy
import itertools as it
import json
import math
import posixpath
import random
import re
import statistics
import sys
from collections import Counter, defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from functools import lru_cache, reduce
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import runner  # noqa: E402
import server  # noqa: E402
from check_problems import PROBLEMS, solution  # noqa: E402

OUT = ROOT / "bank" / "more_tests.json"
RANDOM_CASES = 10
inf = math.inf
sys.setrecursionlimit(10_000)
SPEC = {}


class Skip(Exception):
    """This input breaks the problem's promises, such as having exactly one answer."""


def T(pid, edges, rand, slow):
    """edges: inputs with one argument each, or tuples of arguments. rand(g): one random input. slow(*args): the answer."""
    assert pid not in SPEC, pid
    SPEC[pid] = (edges, rand, slow)


# ------------------------------------------------------------------ random inputs
def ints(g, a, b, lo, hi): return [g.randint(lo, hi) for _ in range(g.randint(a, b))]
def text(g, letters, a, b): return "".join(g.choice(letters) for _ in range(g.randint(a, b)))
def grid(g, rows, cols, values):
    r, c = g.randint(1, rows), g.randint(1, cols)
    return [[g.choice(values) for _ in range(c)] for _ in range(r)]
def distinct(g, a, b, lo, hi): return g.sample(range(lo, hi + 1), g.randint(a, b))
def ups(g, a, b, lo, hi): return sorted(distinct(g, a, b, lo, hi))
def rotated(g, xs):
    k = g.randrange(len(xs))
    return xs[k:] + xs[:k]
def spans(g, a, b, top, longest=6):
    out = []
    for _ in range(g.randint(a, b)):
        s = g.randint(0, top)
        out.append([s, s + g.randint(1, longest)])
    return out


def tree(g, a, b, values):
    """A random tree as a level-order list. `values` is a function."""
    n = g.randint(a, b)
    if not n:
        return []
    root = runner.TreeNode(values())
    nodes = [root]
    while len(nodes) < n:
        parent, side = g.choice(nodes), g.choice(("left", "right"))
        if getattr(parent, side) is None:
            child = runner.TreeNode(values())
            setattr(parent, side, child)
            nodes.append(child)
    return runner.from_tree(root)


def bst(g, a, b, lo=0, hi=60):
    root = None
    for v in distinct(g, a, b, lo, hi):
        if root is None:
            root = runner.TreeNode(v)
            continue
        node = root
        while True:
            side = "left" if v < node.val else "right"
            if getattr(node, side) is None:
                setattr(node, side, runner.TreeNode(v))
                break
            node = getattr(node, side)
    return runner.from_tree(root) if root else []


def uniq_tree(g, a, b):
    pool = g.sample(range(-50, 100), b + 1)
    return tree(g, a, b, pool.pop)


# ------------------------------------------------------------------ helpers for the slow answers
to_tree, from_tree = runner.to_tree, runner.from_tree
def nodes_of(root): return [] if not root else [root] + nodes_of(root.left) + nodes_of(root.right)
def depth(n): return 1 + max(depth(n.left), depth(n.right)) if n else 0
def subs(s): return [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
def near(m, r, c): return [(a, b) for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if 0 <= a < len(m) and 0 <= b < len(m[0])]
def cells(m): return [(r, c) for r in range(len(m)) for c in range(len(m[0]))]
def flood(m, start, ok):
    seen, todo = {start}, [start]
    while todo:
        r, c = todo.pop()
        for p in near(m, r, c):
            if p not in seen and ok((r, c), p):
                seen.add(p)
                todo.append(p)
    return seen
def regions(m, value):
    left = {(r, c) for r, c in cells(m) if m[r][c] == value}
    out = []
    while left:
        out.append(flood(m, min(left), lambda a, b: m[b[0]][b[1]] == value))
        left -= out[-1]
    return out
def cuts(s):
    """Every way to split s into pieces."""
    for mask in range(1 << max(0, len(s) - 1)):
        parts, at = [], 0
        for i in range(1, len(s)):
            if mask >> (i - 1) & 1:
                parts.append(s[at:i])
                at = i
        yield parts + [s[at:]]
def subsets(xs):
    for mask in range(1 << len(xs)):
        yield [x for i, x in enumerate(xs) if mask >> i & 1]
def groups(nodes, edges):
    where = {n: {n} for n in nodes}
    for a, b in edges:
        if where[a] is not where[b]:
            both = where[a] | where[b]
            for n in both:
                where[n] = both
    return list({id(s): s for s in where.values()}.values())
def reach(n, edges):
    r = [[False] * n for _ in range(n)]
    for a, b in edges:
        r[a][b] = True
    for k, i, j in it.product(range(n), repeat=3):
        r[i][j] = r[i][j] or (r[i][k] and r[k][j])
    return r
def bfs(start, moves, goal):
    seen, level, steps = {start}, [start], 0
    while level:
        if any(goal(x) for x in level):
            return steps
        level = list({y for x in level for y in moves(x)} - seen)
        seen |= set(level)
        steps += 1
    return None


# ================================================================== arrays and hashing
T("concatenation-of-array", [[5], [0, 0], [-1, 1], [1000, -1000, 7], [1, 2, 3, 4, 5, 6, 7, 8]], lambda g: (ints(g, 1, 12, -50, 50),), lambda a: a + a)
T("contains-duplicate", [[1], [0, 0], [-1, 1], [-1, -1], [1, 2, 3, 4, 5, 1], [1000000000, -1000000000, 1000000000], [5, 4, 3, 2, 1], [0, -0]], lambda g: (ints(g, 1, 10, -12, 12),),
  lambda a: any(a[i] == a[j] for i in range(len(a)) for j in range(i)))
T("valid-anagram", [("a", "a"), ("a", "b"), ("ab", "a"), ("a", "ab"), ("aab", "abb"), ("aacc", "ccac"), ("abc", "cba"), ("zzz", "zzzz")],
  lambda g: (lambda s: (s, "".join(g.sample(s, len(s))) if g.random() < .5 else text(g, "abc", len(s), len(s))))(text(g, "abcd", 1, 9)), lambda s, t: all(s.count(c) == t.count(c) for c in s + t))
def slow_two_sum(a, t, base=0):
    found = [[i + base, j + base] for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] + a[j] == t]
    if len(found) != 1: raise Skip
    return found[0]
T("two-sum", [([-3, 4, 3, 90], 0), ([0, 4, 3, 0], 0), ([-1, -2, -3, -4, -5], -8), ([1000000000, -1000000000], 0), ([2, 5, 5, 11], 10), ([3, 2, 95, 4, -3], 92), ([5, 1, 2, 7], 12), ([4, 8, 1, 2], 12), ([1, 5, 9, 3], 6)],
  lambda g: (lambda a: (a, sum(g.sample(a, 2))))(ints(g, 2, 9, -30, 30)), slow_two_sum)
def slow_prefix(a):
    n = 0
    while all(len(s) > n for s in a) and len({s[n] for s in a}) == 1: n += 1
    return a[0][:n]
T("longest-common-prefix", [["a"], [""], ["", ""], ["", "b"], ["b", ""], ["same", "same", "same"], ["abc", "ab", "a"], ["a", "ab", "abc"], ["dog", "racecar", "car"], ["ab", "abc", "b"]],
  lambda g: ([p + text(g, "ab", 0, 4) for p in [text(g, "abc", 0, 4)] for _ in range(g.randint(1, 5))],), slow_prefix)
def slow_groups(a):
    out = []
    for s in a:
        for x in out:
            if all(s.count(c) == x[0].count(c) for c in s + x[0]): x.append(s); break
        else: out.append([s])
    return out
T("group-anagrams", [[""], ["a"], ["", ""], ["a", "a"], ["", "b"], ["ab", "ba", "abc", "cab", "aab"], ["abb", "aab", "bba"], ["bdddddddddd", "bbbbbbbbbbc"], ["ac", "bb"]],
  lambda g: ([text(g, "abc", 0, 3) for _ in range(g.randint(1, 10))],), slow_groups)
T("remove-element", [([], 0), ([1], 1), ([1], 2), ([2, 2, 2], 2), ([3, 3, 1], 3), ([1, 3, 3], 3), ([4, 5], 5), ([4, 5], 4), ([0, 0, 1], 0)], lambda g: (ints(g, 0, 10, 0, 4), g.randint(0, 4)), lambda a, v: [x for x in a if x != v])
def slow_major(a):
    best = max(a, key=a.count)
    if a.count(best) * 2 <= len(a): raise Skip
    return best
T("majority-element", [[1], [5, 5], [-1, -1, 2], [2, -1, -1], [1, 2, 1], [0, 0, 1, 1, 0], [1, 1, 1, 2, 3], [3, 2, 1, 1, 1], [1000000000, 1000000000, -1000000000]],
  lambda g: (lambda v, k: (g.sample([v] * (k + g.randint(1, 3)) + ints(g, k, k, -5, 5), 2 * k)[:] if False else g.sample((xs := [v] * (k + 1) + ints(g, k, k, -5, 5)), len(xs)),))(g.randint(-5, 5), g.randint(0, 6)), slow_major)
T("sort-an-array", [[1], [2, 1], [1, 1], [0, -1, 0], [-5, -2, -9], [3, 3, 2, 2, 1, 1], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [50000, -50000, 0], [2, 1, 2, 1, 2, 1]], lambda g: (ints(g, 1, 15, -20, 20),), sorted)
T("sort-colors", [[0], [1], [2], [1, 0], [2, 0], [2, 1], [2, 2, 0, 0], [1, 1, 1], [1, 2, 0], [0, 1, 2], [2, 1, 0], [1, 0, 1, 0]], lambda g: (ints(g, 1, 14, 0, 2),), lambda a: [v for v in range(3) for _ in range(a.count(v))])
def slow_top(a, k):
    order = sorted(set(a), key=lambda v: -a.count(v))
    if not 1 <= k <= len(order) or (k < len(order) and a.count(order[k - 1]) == a.count(order[k])): raise Skip
    return order[:k]
T("top-k-frequent-elements", [([1], 1), ([1, 2], 2), ([-1, -1, 2], 1), ([4, 4, 4, 4], 1), ([5, 3, 5, 3, 5, 1], 2), ([1, 2, 3], 3), ([0, 0, -1], 2), ([3, 0, 1, 0], 1)], lambda g: (ints(g, 1, 14, -3, 4), g.randint(1, 4)), slow_top)
T("encode-and-decode-strings", [[], [""], ["", ""], ["#"], ["5#hello"], ["a,b", "c;d"], ["1", "12", "123"], ["\\", "/", "|"], ["\n", "\t", " "], ["é", "日本", "🙂"], ["", "a", ""], ["None"], ["3#", "#3", "##"]],
  lambda g: ([text(g, "a1#,:; /\\", 0, 6) for _ in range(g.randint(0, 6))],), lambda a: a)
T("product-of-array-except-self", [[0, 0], [1, 0], [0, 4, 0], [-1, 1], [-1, -1, -1], [2, 2], [5, 1, 0, 3], [1, 1, 1, 1], [-2, 3, -4]], lambda g: (ints(g, 2, 9, -4, 4),), lambda a: [math.prod(a[:i] + a[i + 1:]) for i in range(len(a))])
SUDOKU = ["534678912", "672195348", "198342567", "859761423", "426853791", "713924856", "961537284", "287419635", "345286179"]
def sudoku(g):
    b = [[c if g.random() < .5 else "." for c in row] for row in SUDOKU]
    if g.random() < .6: b[g.randrange(9)][g.randrange(9)] = g.choice("123456789")
    return (b,)
def slow_sudoku(b):
    full = [(r, c) for r, c in cells(b) if b[r][c] != "."]
    return not any(b[r][c] == b[x][y] and (r == x or c == y or (r // 3, c // 3) == (x // 3, y // 3)) for (r, c), (x, y) in it.combinations(full, 2))
def board9(*put):
    b = [["."] * 9 for _ in range(9)]
    for r, c, v in put: b[r][c] = v
    return b
T("valid-sudoku", [board9(), [list(r) for r in SUDOKU], board9((0, 0, "1"), (0, 8, "1")), board9((0, 0, "1"), (8, 0, "1")), board9((0, 0, "1"), (2, 2, "1")), board9((0, 0, "1"), (1, 3, "1")), board9((2, 2, "7"), (3, 3, "7")), board9((6, 6, "9"), (8, 8, "9"))], sudoku, slow_sudoku)
def slow_run(a):
    s, best = set(a), 0
    for v in s:
        n = 1
        while v + n in s: n += 1
        best = max(best, n)
    return best
T("longest-consecutive-sequence", [[], [0], [1, 1, 1], [-1, 0, 1], [10, 5, 12, 3, 55, 30, 4, 11, 2], [1, 3, 5], [2, 1], [1, 2, 0, 1], [-5, -4, -3, 7, 8], [1000000000, 999999999]], lambda g: (ints(g, 0, 14, -8, 8),), slow_run)
def slow_trades(p):
    @lru_cache(None)
    def go(i, held): return 0 if i == len(p) else max(go(i + 1, held), p[i] + go(i + 1, False) if held else go(i + 1, True) - p[i])
    return go(0, False)
T("best-time-to-buy-and-sell-stock-ii", [[1], [1, 2], [2, 1], [3, 3, 3], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [2, 1, 2, 0, 1], [6, 1, 3, 2, 4, 7], [0, 5, 0, 5]], lambda g: (ints(g, 1, 12, 0, 12),), slow_trades)
T("majority-element-ii", [[1], [1, 2], [2, 2], [1, 2, 3], [1, 1, 2, 2], [0, 0, 0], [1, 1, 1, 2, 2, 3, 3], [2, 1, 1, 3, 1, 4, 5, 6], [-1, -1, -2, -2, 3], [4, 4, 5, 5, 6, 6]], lambda g: (ints(g, 1, 12, 0, 3),), lambda a: [v for v in set(a) if 3 * a.count(v) > len(a)])
T("subarray-sum-equals-k", [([1], 1), ([1], 0), ([0], 0), ([0, 0, 0], 0), ([1, -1, 0], 0), ([-1, -1, 1], 0), ([-1, -1, 1], -1), ([3, 4, 7, 2, -3, 1, 4, 2], 7), ([5], -5), ([1, 2, 1, 2, 1], 3)], lambda g: (ints(g, 1, 14, -4, 4), g.randint(-5, 5)), lambda a, k: sum(sum(s) == k for s in subs(a)))
T("first-missing-positive", [[0, 2], [1], [2], [0], [-1], [1, 1], [2, 1], [2, 2], [3, 4, -1, 1], [7, 8, 9, 11, 12], [1, 2, 3], [0, 1, 2], [2147483647, -2147483648], [1, 1, 2, 2], [4, 3, 2, 1]], lambda g: (ints(g, 1, 12, -3, 9),), lambda a: next(i for i in it.count(1) if i not in a))

# ================================================================== two pointers
T("reverse-string", [["a"], ["a", "b"], ["a", "a"], ["A", " ", "m"], ["1", "2", "3", "4"], ["x", "y", "z"], ["a", "b", "b", "a"]], lambda g: (list(text(g, "abcXY 1", 1, 12)),), lambda s: [s[-i - 1] for i in range(len(s))])
def slow_pal(s):
    t = "".join(re.findall("[a-z0-9]", s.lower()))
    return all(t[i] == t[-i - 1] for i in range(len(t)))
T("valid-palindrome", [" ", "a", "ab", "0P", ".,", "a.", "ab_a", "1a2", "Aa", "race a car", "No lemon, no melon", "a,b", "9 8 9", "!!a!!"], lambda g: ((lambda h: h + g.choice(["", "x", ","]) + h[::-1].swapcase() if g.random() < .6 else text(g, "abA1, ", 1, 8))(text(g, "aB1, ", 1, 5)),), slow_pal)
T("valid-palindrome-ii", ["a", "ab", "aa", "abc", "abb", "bba", "abca", "deeee", "eeeed", "abcdba", "abccbca", "aabcda"], lambda g: ((lambda h: (lambda p: p[:(k := g.randint(0, len(p)))] + g.choice("abc") + p[k:] + (g.choice("ab") if g.random() < .3 else ""))(h + h[::-1]))(text(g, "abc", 1, 5)),), lambda s: any(t == t[::-1] for t in [s] + [s[:i] + s[i + 1:] for i in range(len(s))]))
T("merge-strings-alternately", [("a", "b"), ("a", "bcd"), ("abc", "d"), ("ab", "pqrs"), ("abcd", "pq"), ("zz", "zz"), ("a", "zzzzzz")], lambda g: (text(g, "abc", 1, 8), text(g, "xyz", 1, 8)), lambda a, b: "".join(x + y for x, y in it.zip_longest(a, b, fillvalue="")))
T("merge-sorted-array", [([0], 0, [1], 1), ([1], 1, [], 0), ([2, 0], 1, [1], 1), ([1, 0], 1, [2], 1), ([4, 5, 6, 0, 0, 0], 3, [1, 2, 3], 3), ([1, 1, 0, 0], 2, [1, 1], 2), ([0, 0, 0], 0, [1, 2, 3], 3), ([-1, 0, 0, 0], 2, [-2, 3], 2), ([0, 0, 3, 0, 0], 3, [-1, 9], 2)],
  lambda g: (lambda a, b: (a + [0] * len(b), len(a), b, len(b)))(sorted(ints(g, 0, 6, -9, 9)), sorted(ints(g, 1, 6, -9, 9))), lambda a, m, b, n: sorted(a[:m] + b))
T("remove-duplicates-from-sorted-array", [[1], [1, 1], [1, 2], [-1, 0, 0, 0, 3], [0, 0, 1, 1, 1, 2, 2, 3, 3, 4], [5, 5, 5, 5], [-3, -3, -2, -1], [1, 2, 3], [1, 2, 2]], lambda g: (sorted(ints(g, 1, 14, -5, 5)),), lambda a: sorted(set(a)))
T("two-sum-ii-input-array-is-sorted", [([2, 3, 4], 6), ([-1, 0], -1), ([1, 1], 2), ([0, 0, 3, 4], 0), ([-5, -3, 0, 2], -8), ([1, 2, 3, 9], 12), ([-10, 1, 5, 20], 10), ([1, 3, 4, 4], 8), ([1, 2], 3)], lambda g: (lambda a: (a, sum(g.sample(a, 2))))(sorted(ints(g, 2, 9, -20, 20))), lambda a, t: slow_two_sum(a, t, 1))
def slow_ksum(a, k, t): return [list(c) for c in {tuple(sorted(c)) for c in it.combinations(a, k) if sum(c) == t}]
T("3sum", [[0, 0, 0], [0, 0, 0, 0], [0, 1, 1], [1, 2, 3], [-1, -2, -3], [-2, 0, 1, 1, 2], [-1, -1, 2, 2], [0, 0, 1, -1], [-4, 2, 2, 2], [3, -2, -1, 0], [-1, 0, 1, 0]], lambda g: (ints(g, 3, 11, -5, 5),), lambda a: slow_ksum(a, 3, 0))
T("4sum", [([0], 0), ([1, 2, 3], 6), ([0, 0, 0, 0], 0), ([0, 0, 0, 0], 1), ([2, 2, 2, 2, 2], 8), ([-3, -1, 0, 2, 4, 5], 0), ([1, -2, -5, -4, -3, 3, 3, 5], -11), ([1000000000, 1000000000, 1000000000, 1000000000], -294967296), ([-1, -1, -1, 3], 0)], lambda g: (ints(g, 1, 10, -4, 4), g.randint(-6, 6)), lambda a, t: slow_ksum(a, 4, t))
def slow_rotate(a, k):
    for _ in range(k): a = a[-1:] + a[:-1]
    return a
T("rotate-array", [([1], 0), ([1], 5), ([1, 2], 1), ([1, 2], 2), ([1, 2], 3), ([1, 2, 3], 0), ([1, 2, 3], 3), ([1, 2, 3], 4), ([-1, -100, 3, 99], 2), ([1, 2, 3, 4, 5, 6], 4), ([1, 2, 3, 4], 1002)], lambda g: (ints(g, 1, 10, -9, 9), g.randint(0, 25)), slow_rotate)
T("container-with-most-water", [[1, 1], [0, 0], [0, 5], [4, 3, 2, 1, 4], [1, 2, 1], [5, 5, 5, 5], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [1, 8, 100, 2, 100, 4, 8, 3, 7], [10, 9, 8, 7, 6]], lambda g: (ints(g, 2, 12, 0, 15),), lambda h: max(min(h[i], h[j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h))))
def slow_boats(p, limit):
    @lru_cache(None)
    def go(left):
        if not left: return 0
        a, rest = left[0], left[1:]
        return 1 + min([go(rest)] + [go(rest[:i] + rest[i + 1:]) for i, b in enumerate(rest) if a + b <= limit])
    return go(tuple(sorted(p)))
T("boats-to-save-people", [([1], 1), ([1, 1], 1), ([1, 1], 2), ([3, 5, 3, 4], 5), ([5, 1, 4, 2], 6), ([2, 2, 2], 6), ([3, 2, 2, 1], 3), ([2, 4], 5), ([1, 1, 1, 1], 4)], lambda g: (lambda p: (p, max(p) + g.randint(0, 5)))(ints(g, 1, 9, 1, 9)), slow_boats)
T("trapping-rain-water", [[0], [5], [2, 0, 2], [0, 0, 0], [3, 0, 0, 2, 0, 4], [4, 2, 0, 3, 2, 5], [5, 4, 1, 2], [1, 2, 3], [3, 2, 1], [2, 1, 2, 1, 2], [5, 0, 5, 0, 5], [0, 3, 0], [4, 1, 1, 0, 2, 3]], lambda g: (ints(g, 1, 14, 0, 7),), lambda h: sum(min(max(h[:i + 1]), max(h[i:])) - h[i] for i in range(len(h))))

# ================================================================== sliding window
T("contains-duplicate-ii", [([1], 0), ([1, 1], 0), ([1, 1], 1), ([1, 0, 1], 1), ([1, 0, 1], 2), ([1, 2, 3, 1, 2, 3], 2), ([1, 2, 3, 1, 2, 3], 3), ([99, 99], 100000), ([-1, -1], 1), ([1, 2, 1, 1], 1)], lambda g: (ints(g, 1, 10, 0, 6), g.randint(0, 5)), lambda a, k: any(a[i] == a[j] and j - i <= k for i in range(len(a)) for j in range(i + 1, len(a))))
T("best-time-to-buy-and-sell-stock", [[1], [1, 2], [2, 1], [3, 3], [7, 6, 4, 3, 1], [2, 4, 1], [3, 2, 6, 5, 0, 3], [1, 2, 3, 4], [2, 1, 2, 1, 0, 1, 2], [0, 10000]], lambda g: (ints(g, 1, 12, 0, 20),), lambda p: max([0] + [p[j] - p[i] for i in range(len(p)) for j in range(i + 1, len(p))]))
T("longest-substring-without-repeating-characters", ["", " ", "a", "au", "aa", "abba", "dvdf", "tmmzuxt", "bbbbb", "pwwkew", "aab", "abcdefg", "a b a", "1!1!2", "ohvhjdml"], lambda g: (text(g, "abcde ", 0, 14),), lambda s: max([0] + [len(x) for x in subs(s) if len(set(x)) == len(x)]))
T("longest-repeating-character-replacement", [("A", 1), ("AB", 0), ("AB", 1), ("AAAA", 2), ("ABCD", 3), ("ABCD", 10), ("ABAA", 0), ("KRSCDCSONAJNHLBMDQGIFCPEKPOHQIHLTDIQGEKLRLCQNBOHNDQGHJPNDQPERNFSSSRDEQLFPCCCARFMDLHADJADAGNNSBNCJQOF", 4), ("BAAAB", 2)], lambda g: (text(g, "ABC", 1, 13), g.randint(0, 4)), lambda s, k: max(len(x) for x in subs(s) if len(x) - max(Counter(x).values()) <= k))
T("permutation-in-string", [("a", "b"), ("a", "ba"), ("abc", "ab"), ("abc", "cba"), ("aa", "aba"), ("aa", "abaa"), ("ab", "ab"), ("aab", "eidbaaooo"), ("xyz", "afdgzyxksldfm"), ("adc", "dcda")], lambda g: (text(g, "abc", 1, 4), text(g, "abc", 1, 12)), lambda a, b: any(sorted(x) == sorted(a) for x in subs(b)))
T("minimum-size-subarray-sum", [(1, [1]), (2, [1]), (5, [5, 1]), (5, [1, 5]), (4, [1, 4, 4]), (11, [1, 2, 3, 4, 5]), (15, [1, 2, 3, 4, 5]), (16, [1, 2, 3, 4, 5]), (100, [50, 50]), (3, [1, 1, 1])], lambda g: (g.randint(1, 30), ints(g, 1, 12, 1, 9)), lambda t, a: min([len(x) for x in subs(a) if sum(x) >= t], default=0))
T("find-k-closest-elements", [([1], 1, 0), ([1, 2, 3, 4, 5], 4, -1), ([1, 2, 3, 4, 5], 2, 9), ([1, 3], 1, 2), ([1, 1, 1, 10, 10, 10], 1, 9), ([1, 2, 3], 3, 2), ([0, 0, 1, 2, 3, 3, 4, 7, 7, 8], 3, 5), ([-5, -1, 0, 4], 2, -3), ([1, 5, 10], 1, 4)], lambda g: (lambda a: (a, g.randint(1, len(a)), g.randint(-12, 12)))(sorted(ints(g, 1, 10, -10, 10))), lambda a, k, x: sorted(sorted(a, key=lambda v: (abs(v - x), v))[:k]))
def slow_window(s, t):
    ok = [x for x in subs(s) if not Counter(t) - Counter(x)]
    if not ok: return ""
    small = min(map(len, ok))
    best = [x for x in ok if len(x) == small]
    if len(best) > 1: raise Skip
    return best[0]
T("minimum-window-substring", [("a", "a"), ("a", "b"), ("a", "aa"), ("aa", "aa"), ("ab", "b"), ("ab", "a"), ("abc", "cba"), ("aAb", "A"), ("bba", "ab"), ("cabwefgewcwaefgcf", "cae"), ("xyz", "xyzz"), ("bdab", "ab")], lambda g: (text(g, "abcA", 1, 13), text(g, "abc", 1, 4)), slow_window)
T("sliding-window-maximum", [([1], 1), ([1, -1], 1), ([9, 11], 2), ([4, -2], 2), ([7, 2, 4], 2), ([1, 2, 3, 4], 3), ([4, 3, 2, 1], 3), ([5, 5, 5], 2), ([-7, -8, 7, 5, 7, 1, 6, 0], 4), ([1, 3, 1, 2, 0, 5], 3), ([2, 1], 2)], lambda g: (lambda a: (a, g.randint(1, len(a))))(ints(g, 1, 13, -9, 9)), lambda a, k: [max(a[i:i + k]) for i in range(len(a) - k + 1)])

# ================================================================== binary search
def near_or_in(g, a, lo, hi): return g.choice(a) if g.random() < .5 else g.randint(lo, hi)
def slow_find(a, t): return a.index(t) if t in a else -1
T("binary-search", [([5], 5), ([5], -5), ([5], 6), ([1, 2], 1), ([1, 2], 2), ([1, 2], 3), ([-9, -3, 0], -9), ([1, 3, 5, 7], 4), ([1, 3, 5, 7], 7), ([1, 3, 5, 7], 0)], lambda g: (lambda a: (a, near_or_in(g, a, -21, 21)))(ups(g, 1, 12, -20, 20)), slow_find)
T("search-insert-position", [([1], 0), ([1], 1), ([1], 2), ([1, 3], 2), ([1, 3], 4), ([1, 3], 0), ([1, 3, 5, 6], 2), ([1, 3, 5, 6], 7), ([-5, -2], -3), ([1, 2, 4, 5], 3)], lambda g: (lambda a: (a, near_or_in(g, a, -21, 21)))(ups(g, 1, 12, -20, 20)), lambda a, t: sum(v < t for v in a))
T("guess-number-higher-or-lower", [(1, 1), (2, 1), (2, 2), (3, 2), (100, 1), (100, 100), (2147483647, 2147483647), (2147483647, 1), (2126753390, 1702766719)], lambda g: (lambda n: (n, g.randint(1, n)))(g.randint(1, 2 ** g.randint(1, 31) - 1)), lambda n, pick: pick)
T("sqrtx", [0, 1, 5, 8, 10, 24, 25, 26, 99, 100, 2147395599, 2147395600, 2147483647, 46340 ** 2 - 1], lambda g: (g.randint(0, 2 ** g.randint(2, 31) - 1),), math.isqrt)
def matrix2(g):
    r, c = g.randint(1, 5), g.randint(1, 5)
    v = ups(g, r * c, r * c, -40, 60)
    return [v[i * c:i * c + c] for i in range(r)]
T("search-a-2d-matrix", [([[1]], 1), ([[1]], 0), ([[1]], 2), ([[1, 3]], 3), ([[1], [3]], 3), ([[1], [3]], 2), ([[1, 3, 5], [7, 9, 11]], 7), ([[1, 3, 5], [7, 9, 11]], 5), ([[1, 3, 5], [7, 9, 11]], 6), ([[1, 3, 5], [7, 9, 11]], 12), ([[-8, -6], [-4, 0]], -8)], lambda g: (lambda m: (m, near_or_in(g, sum(m, []), -40, 60)))(matrix2(g)), lambda m, t: any(t in r for r in m))
T("koko-eating-bananas", [([1], 1), ([5], 1), ([5], 5), ([5], 2), ([30, 11, 23, 4, 20], 5), ([30, 11, 23, 4, 20], 6), ([1, 1, 1], 3), ([2, 2], 1000), ([10, 10], 3), ([9, 9, 9], 7)], lambda g: (lambda p: (p, len(p) + g.randint(0, 12)))(ints(g, 1, 7, 1, 30)), lambda p, h: next(k for k in it.count(1) if sum(math.ceil(Fraction(x, k)) for x in p) <= h))
def slow_split(a, k): return min(max(map(sum, parts)) for parts in cuts(a) if len(parts) <= k)
T("capacity-to-ship-packages-within-d-days", [([1], 1), ([1, 2], 1), ([1, 2], 2), ([3, 2, 2, 4, 1, 4], 3), ([1, 2, 3, 1, 1], 4), ([5, 5, 5], 3), ([10, 1, 1, 1], 2), ([1, 1, 1, 10], 2), ([2, 2, 2, 2], 2)], lambda g: (lambda w: (w, g.randint(1, len(w))))(ints(g, 1, 10, 1, 15)), slow_split)
T("find-minimum-in-rotated-sorted-array", [[1], [1, 2], [2, 1], [1, 2, 3], [2, 3, 1], [3, 1, 2], [-1, 5, -9, -4], [11, 13, 15, 17], [5, 1, 2, 3, 4], [2, 3, 4, 5, 1]], lambda g: (rotated(g, ups(g, 1, 12, -20, 20)),), min)
T("search-in-rotated-sorted-array", [([1], 0), ([1], 1), ([1, 3], 3), ([3, 1], 1), ([3, 1], 3), ([3, 1], 2), ([5, 1, 3], 5), ([5, 1, 3], 3), ([4, 5, 6, 7, 0, 1, 2], 3), ([1, 2, 3], 3), ([2, 3, 1], 1), ([6, 7, 1, 2, 3, 4, 5], 6)], lambda g: (lambda a: (a, near_or_in(g, a, -21, 21)))(rotated(g, ups(g, 1, 11, -20, 20))), slow_find)
T("search-in-rotated-sorted-array-ii", [([1], 1), ([1], 0), ([1, 1], 1), ([1, 1], 2), ([1, 0, 1, 1, 1], 0), ([1, 1, 1, 0, 1], 0), ([2, 2, 2, 3, 2], 3), ([1, 1, 1, 1], 0), ([3, 1, 1, 1], 3)], lambda g: (lambda a: (a, near_or_in(g, a, -5, 5)))(rotated(g, sorted(ints(g, 1, 11, -4, 4)))), lambda a, t: t in a)
T("split-array-largest-sum", [([0], 1), ([5], 1), ([1, 4, 4], 3), ([1, 2, 3, 4, 5], 2), ([1, 2, 3, 4, 5], 1), ([0, 0, 0], 2), ([10, 1, 1], 2), ([2, 3, 1, 2, 4, 3], 5), ([1, 2147483, 7], 2)], lambda g: (lambda a: (a, g.randint(1, len(a))))(ints(g, 1, 10, 0, 15)), slow_split)
T("median-of-two-sorted-arrays", [([], [1]), ([1], []), ([], [2, 3]), ([1, 2], [3, 4]), ([0, 0], [0, 0]), ([1], [2, 3, 4, 5, 6]), ([5, 6], [1, 2]), ([-5, 3], [-2]), ([1, 1, 1], [1, 1]), ([100000], [100001]), ([1, 5, 9], [2, 3])], lambda g: (sorted(ints(g, 0, 7, -12, 12)), sorted(ints(g, 1, 8, -12, 12))), lambda a, b: float(statistics.median(a + b)))
def mountain(g):
    v = ups(g, 3, 12, 0, 40)
    left = sorted(g.sample(v[:-1], g.randint(1, len(v) - 2)))
    right = [x for x in v[:-1] if x not in left] + g.sample(left, g.randint(0, 1))
    return left + [v[-1]] + sorted(right, reverse=True)
T("find-in-mountain-array", [(3, [0, 1, 2, 4, 2, 1]), (0, [0, 5, 0]), (5, [0, 5, 0]), (1, [0, 5, 1]), (1, [1, 5, 0]), (4, [1, 5, 2]), (2, [1, 2, 5, 2]), (9, [1, 5, 1]), (0, [3, 5, 3, 2, 0])], lambda g: (lambda m: (near_or_in(g, m, 0, 41), m))(mountain(g)), lambda t, m: slow_find(m, t))

# ================================================================== linked lists (as arrays)
def items(g, a=0, b=10): return ints(g, a, b, -9, 9)
T("reverse-linked-list", [[], [1], [1, 2], [1, 1], [1, 2, 3], [-1, 0, 1, 0], [5, 5, 5, 1]], lambda g: (items(g),), lambda a: a[::-1])
T("merge-two-sorted-lists", [([], []), ([], [0]), ([1], []), ([2], [1]), ([1], [1]), ([1, 2, 3], [4, 5, 6]), ([4, 5, 6], [1, 2, 3]), ([-5, 0], [-5, 0]), ([1, 1, 1], [1]), ([1, 9], [2, 3, 4])], lambda g: (sorted(items(g, 0, 7)), sorted(items(g, 0, 7))), lambda a, b: sorted(a + b))
T("linked-list-cycle", [([], -1), ([1], -1), ([1], 0), ([1, 2], -1), ([1, 2], 0), ([1, 2], 1), ([1, 1, 1], -1), ([1, 1, 1], 2), ([1, 2, 3, 4, 5], 2), ([1, 2, 3, 4], 3)], lambda g: (lambda a: (a, g.randint(0, len(a) - 1) if g.random() < .5 else -1))(items(g, 1, 9)), lambda a, pos: pos >= 0)
def slow_reorder(a): return [a.pop(0) if i % 2 == 0 else a.pop() for i in range(len(a))]
T("reorder-list", [[1], [1, 2], [1, 2, 3], [1, 2, 3, 4, 5], [1, 1, 2, 2], [6, 5, 4, 3, 2, 1], [7, 7, 7]], lambda g: (items(g, 1, 12),), slow_reorder)
T("remove-nth-node-from-end-of-list", [([1], 1), ([1, 2], 1), ([1, 2], 2), ([1, 2, 3], 3), ([1, 2, 3], 1), ([1, 2, 3], 2), ([1, 1, 1], 2), ([1, 2, 3, 4, 5], 5)], lambda g: (lambda a: (a, g.randint(1, len(a))))(items(g, 1, 10)), lambda a, n: a[:len(a) - n] + a[len(a) - n + 1:])
T("copy-list-with-random-pointer", [[], [[1, None]], [[1, 0]], [[1, 1], [2, 1]], [[1, 1], [2, 0]], [[3, None], [3, 0], [3, None]], [[1, 2], [2, 2], [3, 0]], [[0, 0], [0, 0]]], lambda g: ((lambda n: [[g.randint(-9, 9), g.choice([None, *range(n)])] for _ in range(n)])(g.randint(1, 8)),), lambda a: a)
def slow_add(a, b): return [int(c) for c in str(sum(int("".join(map(str, x[::-1]))) for x in (a, b)))[::-1]]
def digits(g, a, b): return ints(g, a - 1, b - 1, 0, 9) + [g.randint(1, 9)]
T("add-two-numbers", [([0], [0]), ([0], [7]), ([5], [5]), ([9, 9, 9], [1]), ([1], [9, 9, 9]), ([9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9]), ([0, 1], [0, 1, 2]), ([1, 8], [0]), ([2, 4, 9], [5, 6, 4, 9])], lambda g: (digits(g, 1, 7), digits(g, 1, 7)), slow_add)
def slow_repeat(a):
    twice = [v for v in set(a) if a.count(v) > 1]
    if len(twice) != 1 or not all(1 <= v < len(a) for v in a): raise Skip
    return twice[0]
def one_repeat(g):
    n = g.randint(1, 10)
    v = g.randint(1, n)
    a = [v] * g.randint(2, n + 1)
    a += g.sample([x for x in range(1, n + 1) if x != v], n + 1 - len(a))
    return (g.sample(a, len(a)),)
T("find-the-duplicate-number", [[1, 1], [2, 1, 2], [1, 1, 2], [2, 2, 2], [3, 1, 3, 4, 2], [3, 3, 3, 3, 3], [1, 2, 3, 4, 4], [4, 3, 1, 4, 2], [2, 5, 9, 6, 9, 3, 8, 9, 7, 1]], one_repeat, slow_repeat)
T("reverse-linked-list-ii", [([5], 1, 1), ([3, 5], 1, 2), ([3, 5], 1, 1), ([3, 5], 2, 2), ([1, 2, 3], 1, 3), ([1, 2, 3], 1, 2), ([1, 2, 3], 2, 3), ([1, 2, 3, 4, 5], 3, 3), ([1, 1, 2, 2], 2, 3)], lambda g: (lambda a: (a, *sorted((g.randint(1, len(a)), g.randint(1, len(a))))))(items(g, 1, 10)), lambda a, l, r: a[:l - 1] + a[l - 1:r][::-1] + a[r:])
T("merge-k-sorted-lists", [[], [[]], [[], []], [[1]], [[], [1]], [[1], [0]], [[2], [], [-1]], [[1, 2, 3]], [[1, 1], [1, 1], [1]], [[-10, 5], [-10, -9], [6]], [[4], [3], [2], [1]]], lambda g: ([sorted(items(g, 0, 5)) for _ in range(g.randint(0, 6))],), lambda a: sorted(sum(a, [])))
T("reverse-nodes-in-k-group", [([1], 1), ([1, 2], 2), ([1, 2], 1), ([1, 2, 3], 2), ([1, 2, 3], 3), ([1, 2, 3, 4, 5], 3), ([1, 2, 3, 4, 5, 6], 3), ([1, 2, 3, 4, 5, 6, 7], 4), ([1, 2, 3, 4], 4)], lambda g: (lambda a: (a, g.randint(1, len(a))))(items(g, 1, 12)), lambda a, k: sum((a[i:i + k][::-1] if i + k <= len(a) else a[i:] for i in range(0, len(a), k)), []))

# ================================================================== stack
def ball_game(g):
    ops, size = [], 0
    for _ in range(g.randint(1, 12)):
        op = g.choice(["n", "n", "C", "D", "+"])
        if (op in "CD" and size < 1) or (op == "+" and size < 2): op = "n"
        ops.append(str(g.randint(-20, 20)) if op == "n" else op)
        size += -1 if op == "C" else 1
    return (ops,)
def slow_ball(ops):
    if "C" in ops:
        i = ops.index("C")  # Drop each cancelled operation with its C, then score what's left.
        return slow_ball(ops[:i - 1] + ops[i + 1:])
    s = []
    for o in ops: s.append(s[-1] + s[-2] if o == "+" else s[-1] * 2 if o == "D" else int(o))
    return sum(s)
T("baseball-game", [["1"], ["0"], ["1", "C"], ["5", "D"], ["-5", "D", "D"], ["1", "2", "+"], ["1", "C", "3"], ["5", "-2", "4", "C", "D", "9", "+", "+"], ["3", "4", "C", "D"], ["-1", "-1", "+", "+"]], ball_game, slow_ball)
def slow_brackets(s):
    while (t := s.replace("()", "").replace("[]", "").replace("{}", "")) != s: s = t
    return not s
def brackets(g):
    s = ""
    for _ in range(g.randint(1, 6)):
        o, c = g.choice(["()", "[]", "{}"])
        s = g.choice([o + s + c, s + o + c, o + c + s])
    if g.random() < .5:
        i = g.randrange(len(s))
        s = s[:i] + g.choice(["", "(", ")", "]", "{"]) + s[i + 1:]
    return (s or "(",)
T("valid-parentheses", ["(", ")", "]", "((", "))", ")(", "([)]", "{[]}", "(]", "()[]{}", "(((", "([]", "[])", "{{}}[]", "(()(", "}{"], brackets, slow_brackets)
def rpn(g, d=0):
    if d > 3 or g.random() < .25 + .15 * d: return [str(g.randint(-12, 12))]
    return rpn(g, d + 1) + rpn(g, d + 1) + [g.choice("+-*/")]
def slow_rpn(t):
    def take():
        x = t.pop()
        if x not in ("+", "-", "*", "/"): return int(x)
        b, a = take(), take()
        if x == "/":
            if not b: raise Skip
            return math.trunc(Fraction(a, b))
        return a + b if x == "+" else a - b if x == "-" else a * b
    v = take()
    if abs(v) >= 2 ** 31: raise Skip
    return v
T("evaluate-reverse-polish-notation", [["18"], ["-3"], ["4", "13", "5", "/", "+"], ["-7", "2", "/"], ["7", "-2", "/"], ["-7", "-2", "/"], ["0", "5", "/"], ["1", "2", "/"], ["-1", "2", "/"], ["3", "4", "-"], ["2", "3", "4", "*", "-"], ["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]], lambda g: (rpn(g),), slow_rpn)
def slow_rocks(a):
    while True:
        i = next((i for i in range(len(a) - 1) if a[i] > 0 > a[i + 1]), None)
        if i is None: return a
        l, r = a[i], -a[i + 1]
        a = a[:i] + ([l] if l > r else [-r] if r > l else []) + a[i + 2:]
T("asteroid-collision", [[1, -1], [1, 2], [-1, 1], [-2, -1, 1, 2], [8, -8], [10, 2, -5], [5, -10], [1, 2, 3, -4], [4, 3, 2, -3], [-5, 5, -5], [1, -2, 3, -4], [2, 2, -2], [1, 1, -1, -1], [-1, -2]], lambda g: ([g.choice((1, -1)) * g.randint(1, 6) for _ in range(g.randint(2, 11))],), slow_rocks)
T("daily-temperatures", [[30], [30, 30], [30, 40], [40, 30], [30, 60, 90], [90, 60, 30], [30, 40, 50, 60], [50, 50, 51], [70, 60, 65, 70, 75], [89, 62, 70, 58, 47, 47, 46, 76, 100, 70]], lambda g: (ints(g, 1, 12, 30, 42),), lambda a: [next((j - i for j in range(i + 1, len(a)) if a[j] > a[i]), 0) for i in range(len(a))])
def slow_fleet(target, pos, speed):
    when = {p: Fraction(target - p, s) for p, s in zip(pos, speed)}
    return sum(all(when[q] < when[p] for q in pos if q > p) for p in pos)
T("car-fleet", [(10, [3], [3]), (100, [0, 2, 4], [4, 2, 1]), (10, [0, 5], [2, 1]), (10, [0, 5], [1, 1]), (10, [6, 8], [3, 2]), (10, [0, 4, 2], [2, 1, 3]), (5, [0, 1], [5, 4]), (20, [6, 2, 17], [3, 9, 2]), (10, [1, 3, 5, 7], [1, 1, 1, 1])], lambda g: (lambda p: (20, p, [g.randint(1, 6) for _ in p]))(distinct(g, 1, 8, 0, 19)), slow_fleet)
T("simplify-path", ["/", "/../", "/..", "/.", "//", "///a", "/a/", "/a/b/..", "/a/../../b", "/...", "/.../a/../b/c/../d/./", "/a//b////c/d//././/..", "/a/./b/../../c/", "/..hidden", "/a..b", "/.a", "/a/b/c/../../.."], lambda g: ("".join("/" + g.choice(["a", "b", "..", ".", "", "...", "cd"]) for _ in range(g.randint(1, 8))) + g.choice(["", "/"]),), lambda p: "/" + posixpath.normpath(p).lstrip("/"))
def slow_decode(s):
    while m := re.search(r"(\d+)\[([a-z]*)\]", s): s = s[:m.start()] + m[2] * int(m[1]) + s[m.end():]
    return s
def packed(g, d=0): return "".join(text(g, "abc", 1, 2) if d > 1 or g.random() < .5 else f"{g.choice((1, 2, 3, 10 if d else 12))}[{packed(g, d + 1)}]" for _ in range(g.randint(1, 2)))
def short_packed(g):
    while len(s := packed(g)) > 30: pass
    return (s,)
T("decode-string", ["a", "abc", "1[a]", "10[a]", "2[abc]3[cd]ef", "abc3[cd]xyz", "3[a2[c]]", "2[2[2[a]]]", "2[a]b2[c]", "100[z]", "a2[b3[c]d]e", "3[z]2[2[y]pq4[2[jk]e1[f]]]ef"], short_packed, slow_decode)
T("largest-rectangle-in-histogram", [[0], [5], [2, 4], [4, 2], [1, 1], [0, 0], [2, 0, 2], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [2, 1, 2], [3, 6, 5, 7, 4, 8, 1, 0], [4, 4, 4, 1], [1, 4, 4, 4], [0, 9]], lambda g: (ints(g, 1, 12, 0, 8),), lambda h: max(min(x) * len(x) for x in subs(h)))

# ================================================================== trees
def small(g): return lambda: g.randint(-9, 9)
TREES = [[], [1], [1, 2], [1, None, 2], [1, 2, 3], [1, 2, None, 3], [1, None, 2, None, 3], [1, 2, 3, 4, 5, 6, 7], [1, 2, 3, None, 4, 5], [5, 5, 5, None, 5]]
FULL = TREES[1:]
def any_tree(g): return (tree(g, 1, 12, small(g)),)
def order(n, how):
    if not n: return []
    l, r = order(n.left, how), order(n.right, how)
    return l + [n.val] + r if how == "in" else [n.val] + l + r if how == "pre" else l + r + [n.val]
T("binary-tree-inorder-traversal", TREES, any_tree, lambda t: order(to_tree(t), "in"))
T("binary-tree-preorder-traversal", TREES, any_tree, lambda t: order(to_tree(t), "pre"))
T("binary-tree-postorder-traversal", TREES, any_tree, lambda t: order(to_tree(t), "post"))
def slow_invert(t):
    root = to_tree(t)
    for n in nodes_of(root): n.left, n.right = n.right, n.left
    return from_tree(root) if root else []
T("invert-binary-tree", TREES, any_tree, slow_invert)
def levels(t):
    out, level = [], [n for n in [to_tree(t)] if n]
    while level:
        out.append([n.val for n in level])
        level = [c for n in level for c in (n.left, n.right) if c]
    return out
T("maximum-depth-of-binary-tree", TREES, any_tree, lambda t: len(levels(t)))
T("diameter-of-binary-tree", FULL + [[1, 2, None, 3, 4, 5, None, None, 6], [1, 2, None, 3, None, 4]], any_tree, lambda t: max(depth(n.left) + depth(n.right) for n in nodes_of(to_tree(t))))
T("balanced-binary-tree", TREES + [[1, 2, 2, 3, 3, None, None, 4, 4], [1, 2, 2, 3, None, None, 3, 4, None, None, 4], [1, 2, 3, 4, None, None, 5]], lambda g: (tree(g, 1, 7, small(g)),), lambda t: all(abs(depth(n.left) - depth(n.right)) < 2 for n in nodes_of(to_tree(t))))
T("same-tree", [([], []), ([], [1]), ([1], []), ([1], [1]), ([1], [2]), ([1, 2], [1, None, 2]), ([1, 2, 1], [1, 1, 2]), ([1, 2, 3], [1, 2]), ([0], []), ([1, None, 2, 3], [1, None, 2, 3])],
  lambda g: (lambda t: (t, t if g.random() < .4 else [v if v is None or g.random() < .85 else 7 for v in t]))(tree(g, 1, 8, small(g))), lambda a, b: a == b)
T("subtree-of-another-tree", [([1], [1]), ([1], [2]), ([1, 1], [1]), ([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]), ([12], [2]), ([1, 2, 3], [2, 3]), ([1, None, 1, None, 1, 2], [1, None, 1, 2]), ([1, 2, 3], [1, 2]), ([2, 1, 3], [3]), ([4, 1, None, None, 2], [1, None, 2])],
  lambda g: (lambda t: (t, from_tree(g.choice(nodes_of(to_tree(t)))) if g.random() < .5 else tree(g, 1, 3, lambda: g.randint(0, 1))))(tree(g, 1, 11, lambda: g.randint(0, 1))), lambda a, b: any(from_tree(n) == b for n in nodes_of(to_tree(a))))
def slow_lca(t, p, q):
    holds = [n for n in nodes_of(to_tree(t)) if {p, q} <= set(order(n, "in"))]
    return min(holds, key=lambda n: len(order(n, "in"))).val
T("lowest-common-ancestor-of-a-binary-search-tree", [([2, 1], 2, 1), ([2, 1], 1, 2), ([1, None, 2], 1, 2), ([2, 1, 3], 1, 3), ([2, 1, 3], 3, 1), ([5, 3, 6, 2, 4, None, None, 1], 1, 4), ([5, 3, 6, 2, 4, None, None, 1], 1, 3), ([3, 2, None, 1], 3, 1)], lambda g: (lambda t: (t, *g.sample([v for v in t if v is not None], 2)))(bst(g, 2, 12)), slow_lca)
T("insert-into-a-binary-search-tree", [([], 5), ([1], 2), ([2], 1), ([2, 1, 3], 4), ([2, 1, 3], 0), ([1, None, 3], 2), ([40, 20, 60, 10, 30, 50, 70], 25), ([3, 1], 2), ([-5, None, 0], -3)], lambda g: (lambda t: (t, g.choice([v for v in range(0, 61) if v not in t])))(bst(g, 0, 10)), lambda t, v: t + [v])
T("delete-node-in-a-bst", [([], 0), ([1], 1), ([1], 2), ([2, 1], 2), ([2, None, 3], 2), ([2, 1, 3], 2), ([2, 1, 3], 1), ([5, 3, 6, 2, 4, None, 7], 0), ([5, 3, 6, 2, 4, None, 7], 5), ([50, 30, 70, None, 40, 60, 80], 50), ([5, 2, 9, None, None, 8, None, 7], 5)], lambda g: (lambda t: (t, g.choice([v for v in t if v is not None]) if g.random() < .85 else 99))(bst(g, 1, 11)), lambda t, k: [v for v in t if v != k])
T("binary-tree-level-order-traversal", TREES, any_tree, levels)
T("binary-tree-right-side-view", TREES + [[1, 2, 3, 4], [1, 2, 3, None, 5, None, None, 6]], any_tree, lambda t: [x[-1] for x in levels(t)])
def slow_quad(m):
    if len({v for r in m for v in r}) == 1: return m[0][0]
    h = len(m) // 2
    return [slow_quad([r[c:c + h] for r in m[a:a + h]]) for a in (0, h) for c in (0, h)]
def quad_grid(g):
    n = g.choice((2, 4, 4, 8))
    b = g.choice((1, 2)) if n > 2 else 1
    small_ = [[g.randint(0, 1) for _ in range(n // b)] for _ in range(n // b)]
    return ([[small_[r // b][c // b] for c in range(n)] for r in range(n)],)
T("construct-quad-tree", [[[0]], [[1]], [[0, 0], [0, 0]], [[1, 1], [1, 1]], [[1, 1], [0, 0]], [[1, 0], [1, 0]], [[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1]], [[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 0]]], quad_grid, slow_quad)
def paths_down(n, above=()):
    if n:
        yield n, above
        yield from paths_down(n.left, above + (n.val,))
        yield from paths_down(n.right, above + (n.val,))
T("count-good-nodes-in-binary-tree", FULL + [[3, 3, None, 4, 2], [-1, -2, -1], [2, None, 4, 10, 8, None, None, 4], [9, 8, 7, 6]], any_tree, lambda t: sum(all(v <= n.val for v in up) for n, up in paths_down(to_tree(t))))
T("validate-binary-search-tree", [[1], [1, 1], [1, None, 1], [2, 1, 3], [5, 1, 4, None, None, 3, 6], [5, 4, 6, None, None, 3, 7], [10, 5, 15, None, None, 6, 20], [3, 1, 5, 0, 2, 4, 6], [3, 1, 5, 0, 4], [2147483647], [-2147483648, None, 2147483647], [0, None, -1], [32, 26, 47, 19, None, None, 56, None, 27]],
  lambda g: (lambda t: ([v if v is None or g.random() < .93 else v + g.choice((-9, 9)) for v in t],))(bst(g, 1, 10)), lambda t: (lambda a: all(x < y for x, y in zip(a, a[1:])))(order(to_tree(t), "in")))
T("kth-smallest-element-in-a-bst", [([1], 1), ([2, 1], 1), ([2, 1], 2), ([1, None, 2], 2), ([5, 3, 6, 2, 4, None, None, 1], 3), ([5, 3, 6, 2, 4, None, None, 1], 6), ([5, 3, 6, 2, 4, None, None, 1], 1), ([0, -3, 9], 1)], lambda g: (lambda t: (t, g.randint(1, sum(v is not None for v in t))))(bst(g, 1, 12, -20, 20)), lambda t, k: sorted(v for v in t if v is not None)[k - 1])
def slow_build(pre, ino):
    """Insert each value by comparing inorder positions, as in a search tree."""
    root = runner.TreeNode(pre[0])
    for v in pre[1:]:
        node = root
        while True:
            side = "left" if ino.index(v) < ino.index(node.val) else "right"
            if getattr(node, side) is None: setattr(node, side, runner.TreeNode(v)); break
            node = getattr(node, side)
    return from_tree(root)
T("construct-binary-tree-from-preorder-and-inorder-traversal", [([-1], [-1]), ([1, 2], [2, 1]), ([1, 2], [1, 2]), ([1, 2, 3], [3, 2, 1]), ([1, 2, 3], [1, 2, 3]), ([1, 2, 3], [2, 1, 3]), ([1, 2, 3], [2, 3, 1]), ([1, 2, 3], [1, 3, 2]), ([4, 2, 1, 3, 6, 5, 7], [1, 2, 3, 4, 5, 6, 7])], lambda g: (lambda r: (order(r, "pre"), order(r, "in")))(to_tree(uniq_tree(g, 1, 12))), slow_build)
def slow_rob_tree(t):
    ns = nodes_of(to_tree(t))
    links = [(a, b) for a, n in enumerate(ns) for b, m in enumerate(ns) if m is n.left or m is n.right]
    return max(sum(n.val for i, n in enumerate(ns) if mask >> i & 1) for mask in range(1 << len(ns)) if not any(mask >> a & mask >> b & 1 for a, b in links))
T("house-robber-iii", [[0], [5], [4, 1, None, 2, None, 3], [1, 2, 3], [3, 1, 1], [2, 1, 3, None, 4], [4, None, 5, None, 6], [10, 1, 1, 10, 10], [3, 4, 5, 1, 3, None, 1]], lambda g: (tree(g, 1, 11, lambda: g.randint(0, 9)),), slow_rob_tree)
def slow_prune(t, x):
    root = to_tree(t)
    while root:
        leaves = [n for n in nodes_of(root) if not n.left and not n.right and n.val == x]
        if not leaves: return from_tree(root)
        if root in leaves: return []
        for n in nodes_of(root):
            if n.left in leaves: n.left = None
            if n.right in leaves: n.right = None
    return []
T("delete-leaves-with-a-given-value", [([1], 1), ([1], 2), ([1, 1, 1], 1), ([1, 3, 3, 3, 2], 3), ([1, 2, None, 2, None, 2], 2), ([2, 1], 2), ([1, 2, 3], 5), ([1, None, 1, None, 1], 1), ([1, 2, 3, 2], 2)], lambda g: (tree(g, 1, 12, lambda: g.randint(1, 3)), g.randint(1, 3)), slow_prune)
def slow_path_sum(t):
    root = to_tree(t)
    links = defaultdict(list)
    for n in nodes_of(root):
        for c in (n.left, n.right):
            if c: links[n].append(c); links[c].append(n)
    def walk(n, came): return n.val + max([0] + [walk(m, n) for m in links[n] if m is not came])
    return max(walk(n, None) for n in nodes_of(root))
T("binary-tree-maximum-path-sum", [[-3], [0], [2, -1], [-2, 1], [1, 2], [-1, -2, -3], [-10, 9, 20, None, None, 15, 7], [1, -2, -3, 1, 3, -2, None, -1], [9, 6, -3, None, None, -6, 2, None, None, 2, None, -6, -6, -6], [2, -1, -2], [5, -9, 5]], any_tree, slow_path_sum)
T("serialize-and-deserialize-binary-tree", TREES + [[-1, -1, -1], [0], [1000, None, -1000], [1, None, 2, 3, None, None, 4]], any_tree, lambda t: t)

# ================================================================== tries and backtracking
T("extra-characters-in-a-string", [("a", ["a"]), ("a", ["b"]), ("ab", ["b"]), ("ab", ["a"]), ("sayhelloworld", ["hello", "world"]), ("aaaa", ["aa"]), ("aaaaa", ["aa"]), ("abcd", ["abc", "bcd"]), ("abab", ["aba", "ab"]), ("xyz", ["xyzz"])],
  lambda g: (text(g, "ab", 1, 9), sorted({text(g, "ab", 1, 4) for _ in range(g.randint(1, 3))})), lambda s, d: min(sum(len(p) for p in parts if p not in d) for parts in cuts(s)))
def slow_trace(b, w):
    """All the paths that spell w, grown one letter at a time."""
    paths = [[p] for p in cells(b) if b[p[0]][p[1]] == w[0]]
    for ch in w[1:]: paths = [q + [p] for q in paths for p in near(b, *q[-1]) if p not in q and b[p[0]][p[1]] == ch]
    return bool(paths)
def walk_word(g, b, n):
    path = [g.choice(cells(b))]
    while len(path) < n:
        nxt = [p for p in near(b, *path[-1]) if p not in path]
        if not nxt: break
        path.append(g.choice(nxt))
    return "".join(b[r][c] for r, c in path)
T("word-search-ii", [([["a"]], ["a"]), ([["a"]], ["b"]), ([["a"]], ["aa"]), ([["a", "a"]], ["aaa", "aa", "a"]), ([["a", "b"], ["c", "d"]], ["abcd", "abdc", "acdb"]), ([["a", "b"], ["c", "d"]], ["ad"]), ([["o", "a", "b", "n"], ["o", "t", "a", "e"], ["a", "h", "k", "r"], ["a", "f", "l", "v"]], ["oa", "oaa"]), ([["a", "b", "c"]], ["ab", "abc", "bc", "cb"])],
  lambda g: (lambda b: (b, sorted({walk_word(g, b, g.randint(1, 5)) if g.random() < .6 else text(g, "abc", 1, 4) for _ in range(g.randint(1, 6))})))(grid(g, 4, 4, "abc")), lambda b, ws: [w for w in ws if slow_trace(b, w)])
T("sum-of-all-subset-xor-totals", [[1], [0], [5, 1, 6], [3, 4, 5, 6, 7, 8], [2, 2], [7, 7, 7], [20, 20], [1, 2, 4, 8]], lambda g: (ints(g, 1, 9, 1, 20),), lambda a: reduce(lambda x, y: x | y, a) << (len(a) - 1))
T("subsets", [[0], [1], [1, 2], [-1, 1], [9, 0, 3, 5], [10, -10, 7]], lambda g: (distinct(g, 1, 6, -10, 10),), lambda a: list(subsets(a)))
T("combination-sum", [([2], 1), ([2], 2), ([2], 4), ([2], 3), ([7, 3, 2], 7), ([2, 3, 5], 8), ([40], 40), ([5, 10], 3), ([8, 4, 2], 8), ([3, 5, 8], 11)], lambda g: (distinct(g, 1, 4, 2, 9), g.randint(1, 14)), lambda c, t: [list(x) for r in range(1, t // min(c) + 1) for x in it.combinations_with_replacement(c, r) if sum(x) == t])
T("combination-sum-ii", [([1], 1), ([1], 2), ([1, 1], 1), ([1, 1], 2), ([2, 5, 2, 1, 2], 5), ([3, 1, 3, 5, 1, 1], 8), ([1, 1, 1, 1], 3), ([2, 2, 2], 3), ([50], 30), ([4, 4, 2, 1, 4, 2, 2, 1, 3], 6)], lambda g: (ints(g, 1, 9, 1, 7), g.randint(1, 14)), lambda c, t: [list(x) for x in {tuple(sorted(s)) for s in subsets(c) if sum(s) == t}])
T("combinations", [(1, 1), (2, 1), (2, 2), (3, 2), (5, 5), (5, 1), (4, 3), (6, 3), (5, 4), (7, 2), (5, 3), (6, 5)], None, lambda n, k: [s for s in subsets(list(range(1, n + 1))) if len(s) == k])
T("permutations", [[1], [0, 1], [-1, 1], [5, 4, 6], [3, 1, 2, 0], [0, -1, 1]], lambda g: (distinct(g, 1, 5, -10, 10),), lambda a: [list(x) for x in it.product(a, repeat=len(a)) if len(set(x)) == len(a)])
T("subsets-ii", [[0], [1, 1], [1, 1, 1], [4, 4, 4, 1, 4], [2, 1, 2], [-1, -1, 0], [1, 2, 3], [3, 3, 1, 1]], lambda g: (ints(g, 1, 7, -2, 3),), lambda a: [list(x) for x in {tuple(sorted(s)) for s in subsets(a)}])
T("permutations-ii", [[1], [1, 1], [1, 1, 1], [1, 2, 3], [2, 2, 1, 1], [-1, 0, -1], [3, 3, 0, 3], [0, 1, 0, 0, 9]], lambda g: (ints(g, 1, 6, -1, 2),), lambda a: [list(x) for x in it.product(set(a), repeat=len(a)) if sorted(x) == sorted(a)])
T("generate-parentheses", [1, 2, 4, 5, 6, 7, 8], None, lambda n: [s for x in it.product("()", repeat=2 * n) for s in ["".join(x)] if slow_brackets(s)])
def word_case(g):
    b = grid(g, 4, 4, "ABC")
    w = walk_word(g, b, g.randint(1, 7))
    return b, w if g.random() < .55 else text(g, "ABC", 2, 7)
T("word-search", [([["A"]], "A"), ([["A"]], "B"), ([["A"]], "AA"), ([["A", "B"]], "BA"), ([["A"], ["B"]], "BA"), ([["A", "A"]], "AAA"), ([["A", "B"], ["C", "D"]], "ABCD"), ([["A", "B"], ["C", "D"]], "ACDB"), ([["A", "B", "C", "E"], ["S", "F", "E", "S"], ["A", "D", "E", "E"]], "ABCESEEEFS"), ([["A", "A", "A"], ["A", "B", "A"], ["A", "A", "A"]], "AAAAAAAA"), ([["a", "A"]], "aa")], word_case, slow_trace)
T("palindrome-partitioning", ["a", "ab", "aa", "aaa", "aba", "abc", "abba", "aabb", "racecar", "efe", "abab"], lambda g: (text(g, "ab", 1, 9),), lambda s: [p for p in cuts(s) if all(x == x[::-1] for x in p)])
PHONE = dict(zip("23456789", ["abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"]))
def slow_phone(d):
    out = [""] if d else []
    for c in reversed(d): out = [x + y for x in PHONE[c] for y in out]
    return out
T("letter-combinations-of-a-phone-number", ["", "2", "7", "9", "22", "79", "99", "234", "2345", "7979"], lambda g: (text(g, "23456789", 1, 4),), slow_phone)
def slow_buckets(a, k):
    if sum(a) % k: return False
    want = sum(a) // k
    @lru_cache(None)
    def go(left):
        if not left: return True
        first, rest = left[0], left[1:]
        for mask in range(1 << len(rest)):
            if first + sum(v for i, v in enumerate(rest) if mask >> i & 1) == want and go(tuple(v for i, v in enumerate(rest) if not mask >> i & 1)): return True
        return False
    return go(tuple(sorted(a)))
def bucket_case(g, k):
    want = g.randint(3, 9)
    a = []
    for _ in range(k):
        left = want
        while left > 0:
            v = g.randint(1, left)
            a.append(v); left -= v
    if g.random() < .5: i, j = g.sample(range(len(a)), 2); a[i] += 1; a[j] = max(1, a[j] - 1)
    if len(a) > 11: return bucket_case(g, k)
    return g.sample(a, len(a))
T("matchsticks-to-square", [[1], [1, 1, 1], [1, 1, 1, 1], [3, 3, 3, 3, 4], [5, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3], [2, 2, 2, 2, 2], [4, 1, 1, 1, 1], [1, 1, 1, 1, 4], [2, 2, 2, 2, 1, 1, 1, 1]], lambda g: (bucket_case(g, 4),), lambda a: slow_buckets(a, 4))
T("partition-to-k-equal-sum-subsets", [([1], 1), ([1, 1], 2), ([1, 2], 2), ([1, 2, 3, 4], 3), ([2, 2, 2, 2, 3, 4, 5], 4), ([5, 5, 5, 5], 4), ([1, 1, 1, 1, 2, 2, 2, 2], 4), ([4, 4, 4], 2), ([3, 3, 3, 4, 5], 3), ([10, 1, 1], 2)], lambda g: (lambda k: (bucket_case(g, k), k))(g.randint(2, 4)), slow_buckets)
def slow_queens(n): return [["." * c + "Q" + "." * (n - c - 1) for c in p] for p in it.permutations(range(n)) if len({r + c for r, c in enumerate(p)}) == n == len({r - c for r, c in enumerate(p)})]
T("n-queens", [1, 2, 3, 5, 6, 7, 8], None, slow_queens)
T("n-queens-ii", [1, 2, 3, 5, 6, 7, 8], None, lambda n: len(slow_queens(n)))
def some_words(g, alphabet="ab", longest=3, most=4): return sorted({text(g, alphabet, 1, longest) for _ in range(g.randint(1, most))})
T("word-break-ii", [("a", ["a"]), ("a", ["b"]), ("ab", ["a", "b"]), ("aaa", ["a", "aa"]), ("aaaa", ["aa"]), ("aaaaa", ["aa"]), ("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"]), ("catsandog", ["cats", "dog", "sand", "and", "cat"]), ("abab", ["ab", "abab", "aba", "b"])], lambda g: (text(g, "ab", 1, 9), some_words(g)), lambda s, d: [" ".join(p) for p in cuts(s) if all(x in d for x in p)])

# ================================================================== heaps
def slow_stones(a):
    while len(a) > 1:
        a.sort()
        y, x = a.pop(), a.pop()
        if x != y: a.append(y - x)
    return a[0] if a else 0
T("last-stone-weight", [[1], [2, 2], [3, 7], [1, 1, 1], [2, 2, 2, 2], [10, 4, 2, 10], [1, 3], [9, 3, 2, 10], [1000, 1]], lambda g: (ints(g, 1, 12, 1, 20),), slow_stones)
def slow_closest(p, k):
    d = sorted(p, key=lambda q: math.hypot(*q))
    size = [x * x + y * y for x, y in d]
    if k < len(d) and size[k - 1] == size[k]: raise Skip
    return d[:k]
T("k-closest-points-to-origin", [([[0, 0]], 1), ([[0, 1], [1, 0]], 2), ([[3, 3], [5, -1], [-2, 4]], 2), ([[0, 0], [0, 0]], 2), ([[-10000, -10000], [10000, 9999]], 1), ([[1, 1], [2, 2], [3, 3]], 1), ([[-1, 0], [0, 2]], 1)], lambda g: (lambda p: (p, g.randint(1, len(p))))([[g.randint(-9, 9), g.randint(-9, 9)] for _ in range(g.randint(1, 9))]), slow_closest)
T("kth-largest-element-in-an-array", [([1], 1), ([2, 1], 1), ([2, 1], 2), ([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), ([7, 7, 7], 2), ([-1, -2, -3], 1), ([-1, -2, -3], 3), ([0, 0, 1], 2), ([5, 2, 4, 1, 3, 6, 0], 7)], lambda g: (lambda a: (a, g.randint(1, len(a))))(ints(g, 1, 13, -9, 9)), lambda a, k: next(v for v in a if sum(x > v for x in a) < k <= sum(x >= v for x in a)))
def slow_tasks(tasks, n):
    left, ready, t = Counter(tasks), defaultdict(int), 0
    while +left:
        can = [c for c in left if left[c] and ready[c] <= t]
        if can: c = max(can, key=lambda c: left[c]); left[c] -= 1; ready[c] = t + n + 1
        t += 1
    return t
T("task-scheduler", [(["A"], 0), (["A"], 100), (["A", "A"], 0), (["A", "A"], 1), (["A", "B"], 5), (["A", "A", "A", "B", "B", "B"], 0), (["A", "A", "A", "B", "B", "B"], 3), (list("AABB"), 2), (list("AAAAAABCDEFG"), 2), (list("AAABBBCCCDDD"), 2), (list("ABCDEA"), 2)], lambda g: (list(text(g, "ABCD", 1, 12)), g.randint(0, 5)), slow_tasks)
def slow_cpu(tasks):
    left, t, out = set(range(len(tasks))), 0, []
    while left:
        ready = [i for i in left if tasks[i][0] <= t] or [i for i in left if tasks[i][0] == min(tasks[j][0] for j in left)]
        i = min(ready, key=lambda i: (tasks[i][1], i))
        t = max(t, tasks[i][0]) + tasks[i][1]
        left.remove(i); out.append(i)
    return out
T("single-threaded-cpu", [[[1, 1]], [[1, 5], [1, 5]], [[1, 5], [1, 4]], [[5, 1], [1, 1]], [[7, 10], [7, 12], [7, 5], [7, 4], [7, 2]], [[1, 2], [3, 1], [3, 1]], [[1, 100], [2, 1], [50, 1]], [[1, 1], [10, 5], [10, 1]], [[1000000000, 1000000000]]], lambda g: ([[g.randint(1, 20), g.randint(1, 8)] for _ in range(g.randint(1, 9))],), slow_cpu)
T("reorganize-string", ["a", "aa", "ab", "aaa", "aba", "aabb", "aaab", "aaabb", "vvvlo", "abbabbaaab", "zzzyyx"], lambda g: (text(g, "aaabc", 1, 10),), lambda s: "" if max(Counter(s).values()) > (len(s) + 1) // 2 else "possible")
def slow_happy_length(a, b, c):
    @lru_cache(None)
    def go(left, last, run): return max([0] + [1 + go(tuple(n - (i == j) for j, n in enumerate(left)), i, run + 1 if i == last else 1) for i in range(3) if left[i] and not (i == last and run == 2)])
    return "x" * go((a, b, c), -1, 0)
T("longest-happy-string", [(1, 0, 0), (2, 0, 0), (3, 0, 0), (7, 1, 0), (0, 8, 11), (2, 2, 1), (0, 0, 9), (1, 1, 1), (5, 5, 0), (0, 1, 4), (4, 4, 3)], lambda g: tuple(g.randint(0, 9) for _ in range(2)) + (g.randint(1, 9),), slow_happy_length)
def trips(g):
    out = []
    for _ in range(g.randint(1, 7)):
        a = g.randint(0, 9)
        out.append([g.randint(1, 5), a, g.randint(a + 1, 11)])
    return out, g.randint(4, 14)
T("car-pooling", [([[1, 0, 1]], 1), ([[2, 0, 1]], 1), ([[2, 1, 5], [3, 5, 7]], 3), ([[2, 1, 5], [3, 4, 7]], 4), ([[2, 1, 5], [3, 3, 7]], 5), ([[9, 0, 1], [3, 3, 7]], 4), ([[3, 2, 7], [3, 7, 9], [8, 3, 9]], 11), ([[4, 5, 6], [6, 4, 7], [4, 3, 5], [2, 3, 5]], 13), ([[1, 0, 1000]], 1)], trips, lambda t, cap: all(sum(n for n, a, b in t if a <= x < b) <= cap for x in range(1001)))
def slow_ipo(k, w, profits, capital):
    n = len(profits)
    @lru_cache(None)
    def go(k, w, used): return max([w] + [go(k - 1, w + profits[i], used | 1 << i) for i in range(n) if k and not used >> i & 1 and capital[i] <= w])
    return go(k, w, 0)
T("ipo", [(1, 0, [1], [0]), (1, 0, [1], [1]), (3, 0, [1, 2, 3], [0, 1, 2]), (10, 0, [1, 2, 3], [0, 1, 1]), (1, 2, [1, 2, 3], [1, 1, 2]), (2, 0, [0, 0], [0, 0]), (2, 5, [4, 1], [6, 5]), (1, 0, [5, 9], [0, 0])], lambda g: (lambda n: (g.randint(1, 6), g.randint(0, 3), ints(g, n, n, 0, 6), ints(g, n, n, 0, 8)))(g.randint(1, 6)), slow_ipo)

# ================================================================== graphs
def blob(g):
    r, c = g.randint(1, 5), g.randint(1, 5)
    m = [[0] * c for _ in range(r)]
    at = g.choice(cells(m)); m[at[0]][at[1]] = 1
    for _ in range(g.randint(0, r * c)):
        land = [p for p in cells(m) if m[p[0]][p[1]]]
        nxt = near(m, *g.choice(land))
        if nxt: a, b = g.choice(nxt); m[a][b] = 1
    return (m,)
def slow_perimeter(m):
    land = {p for p in cells(m) if m[p[0]][p[1]]}
    return 4 * len(land) - sum(p in land for q in land for p in near(m, *q))
T("island-perimeter", [[[1]], [[1, 0]], [[1, 1]], [[1], [1]], [[1, 1], [1, 1]], [[1, 1, 1], [1, 0, 1], [1, 1, 1]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]], [[1, 1, 1, 1, 1]], [[1, 0], [1, 1]]], blob, slow_perimeter)
ABC = "abcdefghijklmnopqrstuvwxyz"
def alien_case(g):
    o = "".join(g.sample(ABC, 26))
    w = [text(g, "abc", 1, 4) for _ in range(g.randint(1, 5))]
    return (sorted(w, key=lambda x: [o.index(c) for c in x]) if g.random() < .5 else w), o
T("verifying-an-alien-dictionary", [(["a"], ABC), (["word", "world", "row"], "worldabcefghijkmnpqstuvxyz"), (["apple", "app"], ABC), (["app", "apple"], ABC), (["a", "a"], ABC), (["b", "a"], ABC), (["b", "a"], ABC[::-1]), (["ab", "abc", "abb"], ABC), (["kuvp", "q"], "ngxlkthsjuoqcpavbfdermiywz")], alien_case,
  lambda w, o: (lambda t: t == sorted(t))([x.translate(str.maketrans(o, ABC)) for x in w]))
def pairs(g, n, most, lo=0): return [list(p) for p in g.sample(all_, min(len(all_), g.randint(0, most)))] if (all_ := [(a, b) for a in range(lo, n + lo) for b in range(lo, n + lo) if a != b]) else []
def judge_case(g):
    n = g.randint(1, 5); j = g.randint(1, n)
    t = pairs(g, n, 6, 1)
    if g.random() < .6: t = [p for p in t if p[0] != j and p[1] != j] + [[a, j] for a in range(1, n + 1) if a != j]
    return n, g.sample(t, len(t))
T("find-the-town-judge", [(1, []), (2, []), (2, [[1, 2], [2, 1]]), (3, [[1, 3], [2, 3]]), (3, [[1, 3], [2, 3], [3, 1]]), (3, [[1, 2], [2, 3]]), (4, [[1, 3], [1, 4], [2, 3], [2, 4], [4, 3]]), (3, [[1, 2]])], judge_case, lambda n, t: (lambda x: x[0] if len(x) == 1 else -1)([j for j in range(1, n + 1) if all([a, j] in t for a in range(1, n + 1) if a != j) and not any(a == j for a, _ in t)]))
ISLANDS = [[[0]], [[1]], [[0, 0], [0, 0]], [[1, 1], [1, 1]], [[1, 0], [0, 1]], [[1, 0, 1, 0, 1]], [[1], [0], [1]], [[1, 0, 1], [1, 0, 1], [1, 1, 1]], [[1, 1, 1], [1, 0, 1], [1, 1, 1]], [[0, 1, 0], [1, 0, 1], [0, 1, 0]]]
T("number-of-islands", [[[str(v) for v in r] for r in m] for m in ISLANDS], lambda g: (grid(g, 6, 6, "01"),), lambda m: len(regions(m, "1")))
T("max-area-of-island", ISLANDS + [[[1, 0, 1], [1, 1, 1], [0, 0, 0]]], lambda g: (grid(g, 6, 6, [0, 1]),), lambda m: max(map(len, regions(m, 1)), default=0))
def friends(g):
    n = g.randint(1, 7)
    near_ = [[] for _ in range(n)]
    def join(a, b):
        if a != b and b + 1 not in near_[a]: near_[a].append(b + 1); near_[b].append(a + 1)
    for v in range(1, n): join(v, g.randrange(v))
    for _ in range(g.randint(0, 5)): join(g.randrange(n), g.randrange(n))
    return (near_,)
T("clone-graph", [[], [[]], [[2], [1]], [[2, 3], [1, 3], [1, 2]], [[2], [1, 3], [2]], [[2, 3, 4], [1], [1], [1]], [[3], [3], [1, 2]]], friends, lambda a: a)
FAR = 2147483647
def slow_gates(m):
    def dist(p):
        d = bfs(p, lambda q: [x for x in near(m, *q) if m[x[0]][x[1]] != -1], lambda q: m[q[0]][q[1]] == 0)
        return FAR if d is None else d
    return [[dist((r, c)) if v == FAR else v for c, v in enumerate(row)] for r, row in enumerate(m)]
T("walls-and-gates", [[[0]], [[-1]], [[FAR]], [[FAR, 0]], [[FAR, -1, 0]], [[0, FAR, FAR, 0]], [[FAR], [FAR], [0]], [[0, 0], [FAR, FAR]], [[-1, 0], [FAR, -1]]], lambda g: (grid(g, 5, 5, [FAR, FAR, FAR, -1, 0]),), slow_gates)
def slow_rot(m):
    fresh = [p for p in cells(m) if m[p[0]][p[1]] == 1]
    d = [bfs(p, lambda q: [x for x in near(m, *q) if m[x[0]][x[1]]], lambda q: m[q[0]][q[1]] == 2) for p in fresh]
    return -1 if None in d else max(d, default=0)
T("rotting-oranges", [[[0]], [[1]], [[2]], [[0, 2]], [[1, 2]], [[1, 0, 2]], [[2, 1, 1], [0, 1, 1], [1, 0, 1]], [[2, 1, 1, 1, 2]], [[2], [1], [1]], [[2, 2], [1, 1]], [[1, 1], [0, 0]]], lambda g: (grid(g, 5, 5, [0, 1, 1, 1, 2]),), slow_rot)
def slow_seas(h):
    out = []
    for p in cells(h):
        seen = flood(h, p, lambda a, b: h[b[0]][b[1]] <= h[a[0]][a[1]])
        if any(r == 0 or c == 0 for r, c in seen) and any(r == len(h) - 1 or c == len(h[0]) - 1 for r, c in seen): out.append(list(p))
    return out
T("pacific-atlantic-water-flow", [[[1]], [[1, 2]], [[1], [2]], [[2, 1], [1, 2]], [[1, 1], [1, 1]], [[3, 3, 3], [3, 1, 3], [0, 2, 4]], [[1, 2, 3], [8, 9, 4], [7, 6, 5]], [[5, 1, 5], [1, 9, 1], [5, 1, 5]]], lambda g: (grid(g, 5, 5, range(5)),), slow_seas)
def slow_capture(b):
    out = [r[:] for r in b]
    for reg in regions(b, "O"):
        if not any(r in (0, len(b) - 1) or c in (0, len(b[0]) - 1) for r, c in reg):
            for r, c in reg: out[r][c] = "X"
    return out
T("surrounded-regions", [[["X"]], [["O"]], [["O", "O"], ["O", "O"]], [["X", "X", "X"], ["X", "O", "X"], ["X", "X", "X"]], [["X", "O", "X"], ["X", "O", "X"], ["X", "X", "X"]], [["O", "X", "O"], ["X", "O", "X"], ["O", "X", "O"]], [["X", "X", "X", "X"], ["X", "O", "O", "X"], ["X", "X", "X", "X"]]], lambda g: (grid(g, 6, 6, "XXO"),), slow_capture)
def slow_lock(dead, target):
    if "0000" in dead: return -1
    d = bfs(target, lambda s: [x for i in range(4) for k in (1, 9) for x in [s[:i] + str((int(s[i]) + k) % 10) + s[i + 1:]] if x not in dead], lambda s: s == "0000")
    return -1 if d is None else d
def lock_case(g):
    t = text(g, "0189", 4, 4)
    return sorted({text(g, "019", 4, 4) for _ in range(8)} - {t, "0000"}), t
T("open-the-lock", [(["8888"], "0009"), (["0000"], "8888"), (["8887", "8889", "8878", "8898", "8788", "8988", "7888", "9888"], "8888"), (["1111"], "0000"), (["0001"], "0002"), (["0001", "0009", "0010", "0090", "0100", "0900", "1000", "9000"], "0005"), (["5555"], "5554"), (["9999"], "0090")], lock_case, slow_lock)
def courses(g):
    n = g.randint(1, 7)
    e = pairs(g, n, 9)
    return n, [p for p in e if p[0] > p[1]] if g.random() < .5 else e
def has_loop(n, e): return any(r[i] for i, r in enumerate(reach(n, e)))
LOOPS = [(1, []), (2, []), (2, [[0, 1]]), (2, [[1, 0], [0, 1]]), (3, [[1, 0], [2, 1]]), (3, [[0, 1], [1, 2], [2, 0]]), (4, [[1, 0], [2, 0], [3, 1], [3, 2]]), (4, [[2, 3], [3, 2]]), (5, [[1, 4], [2, 4], [3, 1], [3, 2]])]
T("course-schedule", LOOPS, courses, lambda n, e: not has_loop(n, e))
T("course-schedule-ii", LOOPS, courses, lambda n, e: [] if has_loop(n, e) else ["possible"])
def simple_edges(g, n, most, lo=0): return [g.sample(p, 2) for p in g.sample(all_, min(len(all_), g.randint(0, most)))] if (all_ := list(it.combinations(range(lo, n + lo), 2))) else []
def random_tree_edges(g, n, lo=0): return [g.sample((v + lo, g.randrange(v) + lo), 2) for v in range(1, n)]
T("graph-valid-tree", [(1, []), (2, []), (2, [[0, 1]]), (3, [[0, 1]]), (3, [[0, 1], [1, 2], [2, 0]]), (4, [[0, 1], [2, 3]]), (4, [[0, 1], [1, 2], [2, 0]]), (5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]), (4, [[3, 0], [3, 1], [3, 2]])], lambda g: (lambda n: (n, random_tree_edges(g, n) if g.random() < .5 else simple_edges(g, n, n)))(g.randint(1, 7)), lambda n, e: len(e) == n - 1 and len(groups(range(n), e)) == 1)
def prereq(g):
    n = g.randint(2, 7)
    return n, [p for p in pairs(g, n, 12) if p[0] < p[1]], [g.sample(range(n), 2) for _ in range(g.randint(1, 8))]
T("course-schedule-iv", [(2, [], [[1, 0], [0, 1]]), (3, [[1, 2], [1, 0], [2, 0]], [[1, 0], [1, 2]]), (3, [[0, 1], [1, 2]], [[0, 2], [2, 0]]), (4, [[0, 1], [2, 3]], [[0, 3], [0, 1], [2, 1]]), (5, [[0, 1], [1, 2], [2, 3], [3, 4]], [[0, 4], [4, 0], [1, 3], [3, 0]])], prereq, lambda n, e, q: (lambda r: [r[a][b] for a, b in q])(reach(n, e)))
T("number-of-connected-components-in-an-undirected-graph", [(1, []), (2, []), (2, [[0, 1]]), (4, [[0, 1], [2, 3]]), (4, [[2, 3], [1, 2], [1, 3]]), (5, [[0, 1], [1, 2], [2, 3], [3, 4]]), (6, [[0, 5]]), (3, [[0, 1], [1, 2], [0, 2]])], lambda g: (lambda n: (n, simple_edges(g, n, 7)))(g.randint(1, 8)), lambda n, e: len(groups(range(n), e)))
def loop_edges(g):
    n = g.randint(3, 8)
    e = random_tree_edges(g, n, 1)
    e.append(list(g.choice([p for p in it.combinations(range(1, n + 1), 2) if list(p) not in e and list(p)[::-1] not in e])))
    return (g.sample(e, len(e)),)
T("redundant-connection", [[[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]], [[2, 3], [1, 2], [1, 3]], [[1, 3], [3, 4], [1, 5], [3, 5], [2, 3]], [[1, 2], [2, 3], [1, 3], [3, 4]], [[3, 4], [1, 2], [2, 4], [3, 5], [2, 5]]], loop_edges, lambda e: next(x for i, x in reversed(list(enumerate(e))) if len(groups(range(1, len(e) + 1), e[:i] + e[i + 1:])) == 1))
def slow_accounts(accounts):
    left = [(a[0], set(a[1:])) for a in accounts]
    out = []
    while left:
        name, mail = left.pop()
        while hit := [x for x in left if x[1] & mail]:
            left.remove(hit[0]); mail |= hit[0][1]
        out.append([name] + sorted(mail))
    return out
def account_case(g):
    owner = {f"{c}@x.com": g.choice(["Ann", "Bob"]) for c in "abcdefg"}
    out = []
    for _ in range(g.randint(1, 6)):
        name = g.choice(sorted(set(owner.values())))
        mine = [m for m in owner if owner[m] == name]
        out.append([name] + g.sample(mine, g.randint(1, min(3, len(mine)))))
    return (out,)
T("accounts-merge", [[["Ann", "a@x.com"]], [["Ann", "a@x.com"], ["Ann", "b@x.com"]], [["Ann", "a@x.com"], ["Ann", "a@x.com"]], [["Ann", "a@x.com", "b@x.com"], ["Ann", "c@x.com", "d@x.com"], ["Ann", "b@x.com", "c@x.com"]], [["Ann", "z@x.com", "a@x.com", "m@x.com"]], [["Bob", "b@x.com"], ["Ann", "a@x.com"], ["Bob", "c@x.com", "b@x.com"]]], account_case, slow_accounts)
def slow_ratios(eq, vals, qs):
    r = {}
    for (a, b), v in zip(eq, vals): r[a, b], r[b, a], r[a, a], r[b, b] = Fraction(v), 1 / Fraction(v), Fraction(1), Fraction(1)
    names = {x for e in eq for x in e}
    for k in names:
        for i in names:
            for j in names:
                if (i, k) in r and (k, j) in r: r.setdefault((i, j), r[i, k] * r[k, j])
    return [float(r.get((a, b), -1)) for a, b in qs]
def ratio_case(g):
    v = {c: g.choice((1, 2, 4, 8, .5)) for c in "abcdef"}
    e = [g.sample("abcdef", 2) for _ in range(g.randint(1, 5))]
    e = [x for i, x in enumerate(e) if x not in e[:i] and x[::-1] not in e[:i]]
    return e, [float(v[a] / v[b]) for a, b in e], [[g.choice("abcdefz"), g.choice("abcdef")] for _ in range(g.randint(1, 6))]
T("evaluate-division", [([["a", "b"]], [0.5], [["a", "b"], ["b", "a"], ["a", "c"], ["x", "y"], ["a", "a"], ["z", "z"]]), ([["a", "b"], ["c", "d"]], [1.0, 1.0], [["a", "c"], ["b", "d"], ["b", "a"], ["d", "c"]]), ([["a", "b"], ["b", "c"], ["bc", "cd"]], [1.5, 2.5, 5.0], [["a", "c"], ["c", "b"], ["bc", "cd"], ["cd", "bc"]]), ([["a", "b"], ["b", "c"], ["c", "d"]], [2.0, 2.0, 2.0], [["a", "d"], ["d", "a"]])], ratio_case, slow_ratios)
def slow_mht(n, e):
    def tall(v):
        links = lambda x: [b if a == x else a for a, b in e if x in (a, b)]
        seen, level, h = {v}, [v], 0
        while level := [y for x in level for y in links(x) if y not in seen]: seen |= set(level); h += 1
        return h
    hs = [tall(v) for v in range(n)]
    return [v for v in range(n) if hs[v] == min(hs)]
T("minimum-height-trees", [(1, []), (2, [[0, 1]]), (3, [[0, 1], [1, 2]]), (6, [[3, 0], [3, 1], [3, 2], [3, 4], [5, 4]]), (4, [[0, 1], [1, 2], [2, 3]]), (5, [[0, 1], [0, 2], [0, 3], [0, 4]]), (7, [[0, 1], [1, 2], [1, 3], [2, 4], [3, 5], [4, 6]])], lambda g: (lambda n: (n, random_tree_edges(g, n)))(g.randint(1, 9)), slow_mht)
def slow_ladder(a, b, words):
    d = bfs(a, lambda w: [x for x in words if sum(p != q for p, q in zip(w, x)) == 1], lambda w: w == b) if b in words else None
    return 0 if d is None else d + 1
def ladder_case(g):
    a = text(g, "abc", 3, 3)
    w = sorted({text(g, "abc", 3, 3) for _ in range(g.randint(3, 12))} - {a})
    return (a, g.choice(w), g.sample(w, len(w))) if g.random() < .85 and w else (a, "zzz", w or ["abd"])
T("word-ladder", [("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), ("a", "c", ["a", "b", "c"]), ("a", "b", ["b"]), ("ab", "cd", ["cb", "cd"]), ("ab", "cd", ["cd"]), ("hot", "dog", ["hot", "dog", "dot"]), ("hot", "dog", ["hot", "dog"]), ("aaa", "bbb", ["aab", "abb", "bbb", "baa", "bba"])], ladder_case, slow_ladder)

# ================================================================== advanced graphs
def slow_effort(h):
    end = (len(h) - 1, len(h[0]) - 1)
    return next(k for k in it.count() if end in flood(h, (0, 0), lambda a, b: abs(h[a[0]][a[1]] - h[b[0]][b[1]]) <= k))
T("path-with-minimum-effort", [[[3, 6], [12, 2], [1, 5], [7, 12]], [[10, 14, 9, 11, 9], [1, 11, 1, 3, 2], [9, 10, 4, 13, 7]], [[5]], [[1, 9]], [[1], [4], [2]], [[3, 3], [3, 3]], [[1, 2, 3], [3, 8, 4], [5, 3, 5]], [[1, 2, 1, 1, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 1, 1, 2, 1]], [[1, 10, 6, 7, 9, 10, 4, 9]], [[1, 100], [1, 1]]], lambda g: (grid(g, 5, 5, range(1, 15)),), slow_effort)
def slow_delay(times, n, k):
    d = [inf] * (n + 1); d[k] = 0
    for _ in range(n):
        for a, b, w in times: d[b] = min(d[b], d[a] + w)
    return -1 if max(d[1:]) == inf else max(d[1:])
T("network-delay-time", [([[1, 2, 1]], 2, 1), ([[1, 2, 1]], 2, 2), ([[1, 2, 0]], 2, 1), ([[1, 2, 1], [2, 3, 2], [1, 3, 4]], 3, 1), ([[1, 2, 1], [2, 3, 7], [1, 3, 4], [2, 1, 2]], 4, 1), ([[1, 2, 1], [2, 1, 3]], 2, 2), ([[1, 2, 10], [1, 3, 1], [3, 2, 1]], 3, 1), ([[2, 1, 5], [2, 3, 5], [2, 4, 5]], 4, 2)], lambda g: (lambda n: ([[a, b, g.randint(0, 9)] for a, b in pairs(g, n, 14, 1)] or [[1, 2, 3]], n, g.randint(1, n)))(g.randint(2, 6)), slow_delay)
def slow_trip(tickets):
    best = []
    def go(at, left, path):
        if not left: best.append(path); return
        for i, (a, b) in enumerate(left):
            if a == at: go(b, left[:i] + left[i + 1:], path + [b])
    go("JFK", tickets, ["JFK"])
    return min(best)
def trip_case(g):
    at, t = "JFK", []
    for _ in range(g.randint(1, 7)):
        to = g.choice([x for x in ("JFK", "ATL", "LAX", "SFO") if x != at]); t.append([at, to]); at = to
    return (g.sample(t, len(t)),)
T("reconstruct-itinerary", [[["JFK", "SFO"]], [["JFK", "SFO"], ["SFO", "JFK"]], [["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]], [["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]], [["JFK", "ATL"], ["ATL", "JFK"], ["JFK", "ATL"], ["ATL", "SFO"]], [["JFK", "AAA"], ["AAA", "JFK"], ["JFK", "BBB"], ["JFK", "CCC"], ["CCC", "JFK"]]], trip_case, slow_trip)
def slow_mst(p):
    e = sorted((abs(a[0] - b[0]) + abs(a[1] - b[1]), i, j) for (i, a), (j, b) in it.combinations(enumerate(p), 2))
    total, used = 0, []
    for w, i, j in e:
        if len(groups(range(len(p)), used + [(i, j)])) < len(groups(range(len(p)), used)): used.append((i, j)); total += w
    return total
T("min-cost-to-connect-all-points", [[[0, 0]], [[0, 0], [1, 1]], [[3, 12], [-2, 5], [-4, 1]], [[0, 0], [0, 5], [0, 10]], [[0, 0], [1, 0], [0, 1], [1, 1]], [[-1000000, -1000000], [1000000, 1000000]], [[2, -3], [-17, -8], [13, 8], [-17, -15]]], lambda g: ([list(q) for q in g.sample(list(it.product(range(-6, 7), repeat=2)), g.randint(1, 7))],), slow_mst)
def shuffled_square(g):
    n = g.randint(1, 5); v = g.sample(range(n * n), n * n)
    return ([v[i * n:i * n + n] for i in range(n)],)
def slow_swim(m): return next(t for t in range(len(m) ** 2) if m[0][0] <= t and (len(m) - 1,) * 2 in flood(m, (0, 0), lambda a, b: m[b[0]][b[1]] <= t))
T("swim-in-rising-water", [[[0]], [[3, 2], [0, 1]], [[1, 0], [2, 3]], [[0, 1, 2], [3, 4, 5], [6, 7, 8]], [[8, 7, 6], [5, 4, 3], [2, 1, 0]]], shuffled_square, slow_swim)
def slow_alien(words):
    letters = sorted(set("".join(words)))
    for p in it.permutations(letters):
        k = [[p.index(c) for c in w] for w in words]
        if k == sorted(k): return "".join(p)
    return ""
def alien_words(g):
    o = g.sample("abcde", 5)
    w = [text(g, "abcde"[:g.randint(2, 5)], 1, 3) for _ in range(g.randint(1, 6))]
    return (sorted(w, key=lambda x: [o.index(c) for c in x]) if g.random() < .7 else w,)
T("alien-dictionary", [["z"], ["z", "z"], ["z", "x"], ["z", "x", "z"], ["abc", "ab"], ["ab", "abc"], ["ab", "adc"], ["a", "b", "ca", "cc"], ["ac", "ab", "zc", "zb"], ["zyx"], ["wrt", "wrtkj"], ["wrtkj", "wrt"]], alien_words, slow_alien)
def slow_flights(n, flights, s, d, k):
    cost = {s: 0}
    best = inf
    for _ in range(k + 1):
        new = {}
        for a, b, w in flights:
            if a in cost: new[b] = min(new.get(b, inf), cost[a] + w)
        cost = new; best = min(best, cost.get(d, inf))
    return -1 if best == inf else best
def flight_case(g):
    n = g.randint(2, 6); s, d = g.sample(range(n), 2)
    return n, [[a, b, g.randint(1, 30)] for a, b in pairs(g, n, 14)], s, d, g.randint(0, n - 1)
T("cheapest-flights-within-k-stops", [(2, [], 0, 1, 0), (2, [[0, 1, 5]], 0, 1, 0), (2, [[0, 1, 5]], 1, 0, 1), (3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1), (3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0), (4, [[0, 1, 1], [0, 2, 5], [1, 2, 1], [2, 3, 1]], 0, 3, 1), (5, [[0, 1, 5], [1, 2, 5], [0, 3, 2], [3, 1, 2], [1, 4, 1], [4, 2, 1]], 0, 2, 2), (3, [[0, 1, 1], [1, 0, 1], [1, 2, 1]], 0, 2, 2)], flight_case, slow_flights)
def slow_edges(n, e):
    trees = [c for c in it.combinations(range(len(e)), n - 1) if len(groups(range(n), [e[i][:2] for i in c])) == 1]
    low = min(sum(e[i][2] for i in c) for c in trees)
    best = [set(c) for c in trees if sum(e[i][2] for i in c) == low]
    always = set.intersection(*best)
    return [sorted(always), sorted(set.union(*best) - always)]
def edge_case(g):
    n = g.randint(2, 5)
    e = random_tree_edges(g, n)
    have = {tuple(sorted(x)) for x in e}
    rest = [p for p in it.combinations(range(n), 2) if p not in have]
    e += [list(p) for p in g.sample(rest, min(len(rest), g.randint(0, 4)))]
    return n, [x + [g.randint(1, 4)] for x in g.sample(e, len(e))]
T("find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree", [(2, [[0, 1, 7]]), (4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 1]]), (3, [[0, 1, 1], [1, 2, 1], [0, 2, 1]]), (3, [[0, 1, 1], [1, 2, 2], [0, 2, 3]]), (4, [[0, 1, 1], [1, 2, 1], [0, 2, 1], [2, 3, 9]])], edge_case, slow_edges)
def cond_case(g):
    k = g.randint(2, 5)
    def some():
        e = [[a + 1, b + 1] for a, b in pairs(g, k, 5)] or [[1, 2]]
        return [sorted(x) for x in e] if g.random() < .7 else e
    return k, some(), some()
T("build-a-matrix-with-conditions", [(2, [[1, 2]], [[2, 1]]), (2, [[1, 2], [2, 1]], [[1, 2]]), (2, [[1, 2]], [[1, 2], [2, 1]]), (3, [[1, 2], [2, 3], [3, 1], [2, 3]], [[2, 1]]), (4, [[4, 1]], [[1, 4]]), (3, [[1, 2], [1, 2]], [[3, 1], [3, 1]])], cond_case, lambda k, r, c: [] if any(has_loop(k, [[a - 1, b - 1] for a, b in x]) for x in (r, c)) else ["possible"])
T("greatest-common-divisor-traversal", [[16, 25, 18], [1], [1, 1], [2, 2], [1, 2], [3, 9, 5], [4, 3, 12, 8], [2, 3], [6, 10, 15], [2, 4, 8, 7], [100000, 99999], [30, 77, 210]], lambda g: (ints(g, 1, 7, 1, 40),), lambda a: len(groups(range(len(a)), [(i, j) for i, j in it.combinations(range(len(a)), 2) if math.gcd(a[i], a[j]) > 1])) == 1)

# ================================================================== 1-D dynamic programming
def slow_climb(n): return sum(math.comb(n - k, k) for k in range(n // 2 + 1))
T("climbing-stairs", [1, 3, 4, 5, 6, 7, 10, 20, 44, 45], lambda g: (g.randint(1, 45),), slow_climb)
def slow_min_climb(c):
    @lru_cache(None)
    def go(i): return 0 if i >= len(c) else c[i] + min(go(i + 1), go(i + 2))
    return min(go(0), go(1))
T("min-cost-climbing-stairs", [[0, 0], [1, 100], [100, 1], [1, 2, 3], [1, 100, 1, 1, 1, 100, 1, 1, 100, 1], [5, 5, 5, 5], [0, 1, 2, 2], [999, 0, 0, 999]], lambda g: (ints(g, 2, 13, 0, 20),), slow_min_climb)
def slow_trib(n):
    a = [0, 1, 1]
    while len(a) <= n: a.append(sum(a[-3:]))
    return a[n]
T("n-th-tribonacci-number", [0, 1, 2, 3, 5, 6, 10, 25, 36, 37], lambda g: (g.randint(0, 37),), slow_trib)
def slow_rob(a, ring=False):
    n = len(a)
    return max(sum(a[i] for i in range(n) if m >> i & 1) for m in range(1 << n) if not m & m << 1 and not (ring and n > 1 and m & 1 and m >> (n - 1) & 1))
ROB = [[0], [5], [1, 2], [2, 1], [1, 2, 3], [2, 1, 1, 2], [5, 1, 1, 5], [0, 0, 0], [4, 4, 4, 4], [10, 1, 1, 10, 1], [1, 3, 1, 3, 100]]
T("house-robber", ROB, lambda g: (ints(g, 1, 12, 0, 20),), slow_rob)
T("house-robber-ii", ROB, lambda g: (ints(g, 1, 12, 0, 20),), lambda a: slow_rob(a, True))
T("longest-palindromic-substring", ["a", "ab", "aa", "aba", "abb", "bba", "cbbd", "abcda", "aaaa", "racecar", "abacdfgdcaba", "xabbay", "aacabdkacaa"], lambda g: (text(g, "abc", 1, 13),), lambda s: max((x for x in subs(s) if x == x[::-1]), key=len))
T("palindromic-substrings", ["a", "ab", "aa", "aaa", "aba", "abba", "racecar", "abcba", "aaaaa", "xyz"], lambda g: (text(g, "abc", 1, 13),), lambda s: sum(x == x[::-1] for x in subs(s)))
T("decode-ways", ["1", "0", "9", "10", "11", "27", "30", "00", "100", "101", "110", "226", "06", "2611055", "1010", "1001", "111111", "99999", "270"], lambda g: (text(g, "01223", 1, 10),), lambda s: sum(all(1 <= int(p) <= 26 and p[0] != "0" for p in parts) for parts in cuts(s)))
def slow_coins(coins, amount):
    d = bfs(0, lambda x: [x + c for c in coins if x + c <= amount], lambda x: x == amount)
    return -1 if d is None else d
T("coin-change", [([1], 0), ([1], 1), ([2], 1), ([2], 3), ([2], 4), ([1, 3, 4], 6), ([5, 7], 11), ([1, 5, 10, 25], 30), ([186, 419, 83, 408], 6249), ([2147483647], 2), ([3, 5], 7), ([9, 6, 1], 12)], lambda g: (distinct(g, 1, 4, 1, 15), g.randint(0, 50)), slow_coins)
T("maximum-product-subarray", [[0], [-2], [5], [-2, 0, -1], [0, 2], [-3, -4], [-2, 3, -4], [2, -5, -2, -4, 3], [-1, -1, -1], [0, 0, 0], [-1, 0, -2, -3], [3, -1, 4], [1, 1, -1, 1]], lambda g: (ints(g, 1, 11, -4, 4),), lambda a: max(map(math.prod, subs(a))))
T("word-break", [("a", ["a"]), ("a", ["b"]), ("ab", ["a"]), ("aa", ["a"]), ("applepenapple", ["apple", "pen"]), ("catsandog", ["cats", "dog", "sand", "and", "cat"]), ("cars", ["car", "ca", "rs"]), ("aaaaaaa", ["aaaa", "aaa"]), ("bb", ["a", "b", "bbb", "bbbb"]), ("abcd", ["a", "abc", "b", "cd"])], lambda g: (text(g, "ab", 1, 10), some_words(g)), lambda s, d: any(all(x in d for x in p) for p in cuts(s)))
T("longest-increasing-subsequence", [[1], [1, 1], [2, 1], [1, 2], [7, 7, 7, 7], [0, 1, 0, 3, 2, 3], [4, 10, 4, 3, 8, 9], [5, 4, 3, 2, 1], [1, 2, 3, 4], [-2, -1, -3], [1, 3, 6, 7, 9, 4, 10, 5, 6]], lambda g: (ints(g, 1, 11, -8, 8),), lambda a: max(len(s) for s in subsets(a) if all(x < y for x, y in zip(s, s[1:]))))
T("partition-equal-subset-sum", [[1], [1, 1], [1, 2], [2, 2, 2], [1, 2, 5], [1, 2, 3, 4], [3, 3, 3, 4, 5], [100, 100], [1, 1, 1, 1], [2, 2, 3, 5], [14, 9, 8, 4, 3, 2]], lambda g: (ints(g, 1, 10, 1, 12),), lambda a: any(2 * sum(s) == sum(a) for s in subsets(a)))
def slow_orders(a, t):
    return 1 if t == 0 else sum(slow_orders(a, t - v) for v in a if v <= t)
T("combination-sum-iv", [([1], 1), ([9], 3), ([2], 4), ([2], 5), ([1, 2], 4), ([1, 2], 10), ([3, 1, 2], 1), ([5, 7], 12), ([1, 50], 12), ([4, 2, 1], 8)], lambda g: (distinct(g, 1, 4, 1, 9), g.randint(1, 13)), slow_orders)
T("perfect-squares", [112, 1, 2, 3, 4, 5, 7, 8, 9, 13, 16, 23, 28, 41, 43, 48, 60, 100], lambda g: (g.randint(1, 160),), lambda n: bfs(n, lambda x: [x - i * i for i in range(1, math.isqrt(x) + 1)], lambda x: x == 0))
def slow_break(n):
    @lru_cache(None)
    def go(left, top): return 1 if left == 0 else max((p * go(left - p, p) for p in range(1, min(left, top) + 1)), default=0)
    return go(n, n - 1)
T("integer-break", [3, 4, 5, 6, 7, 8, 9, 11, 13, 20, 30, 57, 58], lambda g: (g.randint(2, 58),), slow_break)
def slow_game3(a):
    def go(i): return max(sum(a[i:i + k]) - go(i + k) for k in (1, 2, 3) if i + k <= len(a)) if i < len(a) else 0
    d = go(0)
    return "Alice" if d > 0 else "Bob" if d < 0 else "Tie"
T("stone-game-iii", [[1], [0], [-1], [1, 2], [-1, -2], [1, 2, 3, -9], [1, 2, 3, 6], [0, 0, 0, 0], [-1, 5], [5, -9, 3], [1, 2, 3, 3], [-1, -2, -3, -4]], lambda g: (ints(g, 1, 10, -6, 6),), slow_game3)

# ================================================================== 2-D dynamic programming
T("unique-paths", [(1, 1), (1, 9), (9, 1), (2, 2), (3, 2), (3, 3), (7, 3), (10, 10), (100, 1), (1, 100), (50, 9)], lambda g: (g.randint(1, 16), g.randint(1, 16)), lambda m, n: math.comb(m + n - 2, m - 1))
def slow_routes(m, r=0, c=0):
    if r == len(m) or c == len(m[0]) or m[r][c]: return 0
    return 1 if (r, c) == (len(m) - 1, len(m[0]) - 1) else slow_routes(m, r + 1, c) + slow_routes(m, r, c + 1)
T("unique-paths-ii", [[[0]], [[1]], [[1, 0]], [[0, 1]], [[0, 0]], [[0], [0]], [[0, 1], [0, 0]], [[0, 0], [1, 1], [0, 0]], [[0, 0], [0, 1]], [[1, 0], [0, 0]], [[0, 1, 0], [1, 0, 0]]], lambda g: (grid(g, 5, 5, [0, 0, 0, 0, 1]),), slow_routes)
def slow_cheap(m, r=0, c=0):
    if (r, c) == (len(m) - 1, len(m[0]) - 1): return m[r][c]
    return m[r][c] + min(slow_cheap(m, a, b) for a, b in ((r + 1, c), (r, c + 1)) if a < len(m) and b < len(m[0]))
T("minimum-path-sum", [[[0]], [[5]], [[1, 2, 3]], [[1], [2], [3]], [[1, 2], [1, 1]], [[1, 2, 3], [4, 5, 6]], [[0, 0], [0, 0]], [[1, 100], [1, 1]], [[1, 1], [100, 1]]], lambda g: (grid(g, 5, 5, range(10)),), slow_cheap)
def picks(s): return {"".join(x) for x in subsets(s)}
T("longest-common-subsequence", [("a", "a"), ("a", "b"), ("abc", "abc"), ("abc", "def"), ("abc", "cba"), ("aaa", "a"), ("ab", "ba"), ("abcba", "abcbcba"), ("ace", "abcde"), ("bl", "yby")], lambda g: (text(g, "abc", 1, 9), text(g, "abc", 1, 9)), lambda a, b: max(map(len, picks(a) & picks(b))))
T("last-stone-weight-ii", [[1], [2, 2], [1, 2], [31, 26, 33, 21, 40], [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 14, 23][:10], [100, 1], [3, 3, 3], [1, 1, 4, 2, 2]], lambda g: (ints(g, 1, 10, 1, 25),), lambda a: min(abs(sum(a) - 2 * sum(s)) for s in subsets(a)))
def slow_cooldown(p):
    def go(i, held):
        if i >= len(p): return 0
        return max(go(i + 1, held), p[i] + go(i + 2, False) if held else go(i + 1, True) - p[i])
    return go(0, False)
T("best-time-to-buy-and-sell-stock-with-cooldown", [[1], [1, 2], [2, 1], [1, 2, 4], [1, 4, 2], [1, 2, 3, 4, 5], [5, 4, 3], [1, 4, 2, 7], [6, 1, 6, 4, 3, 0, 2], [2, 1, 4, 5, 2, 9, 7], [3, 3, 3]], lambda g: (ints(g, 1, 11, 0, 12),), slow_cooldown)
T("coin-change-ii", [(0, [7]), (3, [2]), (10, [10]), (1, [1]), (4, [1, 2]), (5, [5, 1]), (7, [2, 4]), (100, [1, 5, 10, 25, 50]), (12, [3, 4, 6]), (0, [1, 2]), (6, [6, 3, 2, 1])], lambda g: (g.randint(0, 22), distinct(g, 1, 4, 1, 9)), lambda t, c: sum(sum(n * v for n, v in zip(x, c)) == t for x in it.product(*(range(t // v + 1) for v in c))))
T("target-sum", [([1], 1), ([1], -1), ([1], 2), ([0], 0), ([0, 0, 1], 1), ([1, 0], 1), ([1, 2, 1], 0), ([100], -200), ([2, 2, 2], 2), ([1, 1, 1, 1], 0), ([0, 0, 0, 0], 0)], lambda g: (ints(g, 1, 9, 0, 5), g.randint(-8, 8)), lambda a, t: sum(sum(s * v for s, v in zip(x, a)) == t for x in it.product((1, -1), repeat=len(a))))
def slow_weave(a, b):
    return {"".join(z) for places in it.combinations(range(len(a) + len(b)), len(a)) for z in [(lambda i, j: [next(i) if k in places else next(j) for k in range(len(a) + len(b))])(iter(a), iter(b))]}
def weave_case(g):
    a, b = text(g, "ab", 0, 5), text(g, "ab", 0, 5)
    t = g.choice(sorted(slow_weave(a, b)))
    return (a, b, t) if g.random() < .55 or len(t) < 2 else (a, b, "".join(g.sample(t, len(t))))
T("interleaving-string", [("", "", ""), ("a", "", "a"), ("", "b", "b"), ("", "", "a"), ("a", "b", "a"), ("a", "b", "ab"), ("a", "b", "ba"), ("ab", "cd", "acbd"), ("ab", "cd", "adbc"), ("aa", "ab", "aaba"), ("abc", "abc", "aabbcc"), ("a", "a", "aaa")], weave_case, lambda a, b, c: c in slow_weave(a, b))
def odd_piles(g):
    a = ints(g, 1, 4, 1, 9) + ints(g, 1, 4, 1, 9)
    a = a[:len(a) // 2 * 2]
    if sum(a) % 2 == 0: a[0] += 1
    return (a,)
def slow_piles(a):
    def go(p): return max(p[0] - go(p[1:]), p[-1] - go(p[:-1])) if p else 0
    if sum(a) % 2 == 0: raise Skip
    return go(a) > 0
T("stone-game", [[1, 2], [2, 1], [3, 7, 2, 3], [1, 1, 1, 2], [500, 1], [1, 100, 3, 1], [9, 1, 1, 9, 2, 1]], odd_piles, slow_piles)
def slow_game2(p):
    def go(i, m): return max((sum(p[i:]) - go(i + x, max(m, x)) for x in range(1, min(2 * m, len(p) - i) + 1)), default=0)
    return go(0, 1)
T("stone-game-ii", [[1], [1, 2], [1, 2, 3], [5, 1, 1, 9], [1, 2, 3, 4, 5, 100], [3, 3, 3, 3], [10, 1, 1, 1, 1, 1, 1], [1, 1, 10]], lambda g: (ints(g, 1, 11, 1, 12),), slow_game2)
def slow_climb_path(m):
    def go(r, c): return 1 + max([0] + [go(a, b) for a, b in near(m, r, c) if m[a][b] > m[r][c]])
    return max(go(*p) for p in cells(m))
T("longest-increasing-path-in-a-matrix", [[[1]], [[1, 1]], [[1, 2]], [[2], [1]], [[3, 4, 5], [3, 2, 6], [2, 2, 1]], [[7, 7], [7, 7]], [[1, 2, 3], [6, 5, 4], [7, 8, 9]], [[0, -1], [-3, -2]]], lambda g: (grid(g, 4, 4, range(9)),), slow_climb_path)
T("distinct-subsequences", [("a", "a"), ("a", "b"), ("a", "aa"), ("aaa", "a"), ("aaa", "aa"), ("babgbag", "bag"), ("abc", "abc"), ("abc", "acb"), ("aabb", "ab"), ("b", "a")], lambda g: (text(g, "ab", 1, 10), text(g, "ab", 1, 4)), lambda s, t: sum("".join(c) == t for c in it.combinations(s, len(t))))
def slow_edit(a, b):
    if not a or not b: return len(a or b)
    return slow_edit(a[1:], b[1:]) if a[0] == b[0] else 1 + min(slow_edit(a[1:], b), slow_edit(a, b[1:]), slow_edit(a[1:], b[1:]))
T("edit-distance", [("", ""), ("", "a"), ("a", ""), ("a", "a"), ("a", "b"), ("ab", "ba"), ("abc", "abcd"), ("abcd", "abc"), ("intention", "execution"), ("sea", "eat"), ("park", "spake"), ("aaa", "bbb")], lambda g: (text(g, "abc", 0, 7), text(g, "abc", 0, 7)), slow_edit)
def slow_burst(a): return max((((a[i - 1] if i else 1) * a[i] * (a[i + 1] if i + 1 < len(a) else 1)) + slow_burst(a[:i] + a[i + 1:]) for i in range(len(a))), default=0)
T("burst-balloons", [[0], [5], [1, 5], [0, 0], [1, 1, 1], [9, 76, 64, 21], [0, 5, 0], [2, 3, 4], [7, 9, 8, 0, 7], [100, 1, 100]], lambda g: (ints(g, 1, 7, 0, 9),), slow_burst)
def pattern(g): return "".join(g.choice("ab.") + g.choice(["", "", "*"]) for _ in range(g.randint(1, 5)))
T("regular-expression-matching", [("aa", "a*"), ("ab", ".*"), ("a", "ab*"), ("a", "."), ("a", "ab"), ("ab", "a"), ("aab", "c*a*b"), ("mississippi", "mis*is*p*."), ("aaa", "a*a"), ("aaa", "ab*a*c*a"), ("ab", ".*c"), ("a", ".*..a*"), ("bbbba", ".*a*a"), ("abcd", "d*")], lambda g: (text(g, "ab", 1, 7), pattern(g)), lambda s, p: re.fullmatch(p, s) is not None)

# ================================================================== greedy
def slow_lemonade(bills, five=0, ten=0):
    if not bills: return True
    b, rest = bills[0], bills[1:]
    if b == 5: return slow_lemonade(rest, five + 1, ten)
    if b == 10: return five > 0 and slow_lemonade(rest, five - 1, ten + 1)
    return (five > 0 and ten > 0 and slow_lemonade(rest, five - 1, ten - 1)) or (five > 2 and slow_lemonade(rest, five - 3, ten))
T("lemonade-change", [[5], [10], [20], [5, 5], [5, 10], [5, 20], [5, 5, 10, 10, 20], [5, 5, 5, 20], [5, 10, 5, 20], [5, 5, 10, 20], [5, 5, 5, 5, 10, 20, 10], [10, 10]], lambda g: ([5] + [g.choice((5, 5, 10, 20)) for _ in range(g.randint(0, 10))],), slow_lemonade)
SUMS = [[1], [-1], [0], [-2, -1], [-1, -2], [5, 4, -1, 7, 8], [1, -1, 1], [-1, 5, -1], [-3, -2, -3], [2, -1, 2], [0, -5, 0], [8, -19, 5, -4, 20]]
T("maximum-subarray", SUMS, lambda g: (ints(g, 1, 13, -9, 9),), lambda a: max(map(sum, subs(a))))
T("maximum-sum-circular-subarray", SUMS + [[5, -3, 5], [-3, -2, -3], [3, -1, 2, -1], [3, -2, 2, -3]], lambda g: (ints(g, 1, 11, -9, 9),), lambda a: max(sum(s) for i in range(len(a)) for s in subs(a[i:] + a[:i])))
T("longest-turbulent-subarray", [[1], [1, 1], [1, 2], [2, 1], [4, 8, 12, 16], [100], [1, 2, 1, 2], [2, 2, 2], [1, 1, 2], [0, 1, 1, 0, 1, 0, 1, 1, 0, 0], [9, 9, 1, 9, 1]], lambda g: (ints(g, 1, 12, 0, 5),), lambda a: max(len(s) for s in subs(a) if all((s[i] - s[i - 1]) * (s[i + 1] - s[i]) < 0 for i in range(1, len(s) - 1)) and (len(s) < 2 or s[0] != s[1])))
def slow_jumps(a): return bfs(0, lambda i: [j for j in range(i + 1, i + a[i] + 1) if j < len(a)], lambda i: i == len(a) - 1)
T("jump-game", [[0], [1], [0, 1], [1, 0], [2, 0, 0], [3, 2, 1, 0, 4], [1, 1, 1, 0], [2, 5, 0, 0], [1, 0, 1, 0], [0, 2, 3], [100, 0, 0]], lambda g: (ints(g, 1, 11, 0, 3),), lambda a: slow_jumps(a) is not None)
def slow_jump2(a):
    d = slow_jumps(a)
    if d is None: raise Skip
    return d
T("jump-game-ii", [[0], [1, 0], [2, 1], [2, 3, 0, 1, 4], [1, 1, 1, 1], [5, 1, 1, 1, 1], [1, 2, 3], [3, 2, 1], [7, 0, 9, 6, 9, 6, 1, 7, 9, 0, 1, 2, 9, 0, 3]], lambda g: (ints(g, 1, 12, 1, 4),), slow_jump2)
def jump7(g):
    s = "0" + text(g, "0001", 0, 11) + g.choice("0001")
    a = g.randint(1, len(s) - 1)
    return s, a, g.randint(a, min(len(s) - 1, a + 3))
T("jump-game-vii", [("00", 1, 1), ("01", 1, 1), ("01101110", 2, 3), ("000", 2, 2), ("0010", 2, 3), ("0000000", 4, 6), ("0100", 1, 1), ("0100", 2, 2), ("011110", 5, 5), ("00111010", 3, 5)], jump7, lambda s, a, b: bfs(0, lambda i: [j for j in range(i + a, i + b + 1) if j < len(s) and s[j] == "0"], lambda i: i == len(s) - 1) is not None)
def slow_gas(gas, cost):
    n = len(gas)
    ok = [i for i in range(n) if all(sum(gas[(i + j) % n] - cost[(i + j) % n] for j in range(k + 1)) >= 0 for k in range(n))]
    if len(ok) > 1: raise Skip
    return ok[0] if ok else -1
T("gas-station", [([5], [4]), ([4], [5]), ([3], [3]), ([2, 3, 4], [3, 4, 3]), ([5, 1, 2, 3, 4], [4, 4, 1, 5, 1]), ([1, 2], [2, 1]), ([2, 0], [1, 1]), ([3, 1, 1], [1, 2, 2]), ([0, 0, 5], [1, 1, 3])], lambda g: (lambda n: (ints(g, n, n, 0, 7), ints(g, n, n, 0, 7)))(g.randint(1, 7)), slow_gas)
def slow_hands(h, k):
    h = sorted(h)
    while h:
        a = h[0]
        for v in range(a, a + k):
            if v not in h: return False
            h.remove(v)
    return True
def hand_case(g):
    k = g.randint(1, 4)
    h = [v for a in ints(g, 1, 4, 0, 6) for v in range(a, a + k)]
    if g.random() < .4: h[g.randrange(len(h))] += 1
    return g.sample(h, len(h)), k
T("hand-of-straights", [([1], 1), ([1, 2], 2), ([1, 3], 2), ([1, 2, 3, 4, 5], 4), ([5, 1], 1), ([1, 1, 2, 2], 2), ([8, 10, 12], 3), ([1, 2, 3, 3, 4, 4, 5, 6], 4), ([0, 1, 2, 2, 3], 5), ([3, 3, 3], 3)], hand_case, slow_hands)
def slow_senate(s):
    alive = list(s)
    while len(set(alive)) > 1:
        i = 0
        while i < len(alive):
            foe = "D" if alive[i] == "R" else "R"
            j = next((j for j in [*range(i + 1, len(alive)), *range(i)] if alive[j] == foe), None)
            if j is None: break
            alive.pop(j)
            i += j > i
    return "Radiant" if alive[0] == "R" else "Dire"
T("dota2-senate", ["R", "D", "RR", "DR", "RDD", "RRD", "DDR", "DRRD", "RDDR", "DDRRR", "RDRD", "DRRDRDRDRDDRDRDR", "DRDRR"], lambda g: (text(g, "RD", 1, 12),), slow_senate)
def triplet_case(g):
    t = [ints(g, 3, 3, 1, 5) for _ in range(g.randint(1, 7))]
    return t, [max(c) for c in zip(*g.sample(t, g.randint(1, len(t))))] if g.random() < .6 else ints(g, 3, 3, 1, 5)
T("merge-triplets-to-form-target-triplet", [([[1, 1, 1]], [1, 1, 1]), ([[1, 1, 1]], [1, 1, 2]), ([[3, 4, 5], [4, 5, 6]], [3, 2, 5]), ([[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], [5, 5, 5]), ([[5, 1, 1], [1, 5, 1], [1, 1, 5]], [5, 5, 5]), ([[5, 6, 1], [1, 5, 5]], [5, 5, 5]), ([[1, 2, 3], [3, 2, 1]], [3, 2, 3])], triplet_case, lambda t, want: any([max(c) for c in zip(*s)] == want for s in subsets(t) if s))
T("partition-labels", ["a", "ab", "aa", "aba", "abc", "eccbbbbdec", "abab", "caedbdedda", "aabbcc", "abcabc", "qiejxqfnqc"], lambda g: (text(g, "abcde", 1, 11),), lambda s: max(([len(p) for p in parts] for parts in cuts(s) if all(not set(a) & set(b) for a, b in it.combinations(parts, 2))), key=len))
T("valid-parenthesis-string", ["*", "(", ")", "**", "(*", "*)", "*(", ")*", "(*)", "(*))", "((*)", "(((*", "*)(", "()*(", "(**)", "((**)", "(((((*(()((((*((**(((()()*)()()()*((((**)())*)*)))))))(())(()))())((*()()(((()((()*(())*(()**)()(())"][:-1], lambda g: (text(g, "()*", 1, 9),), lambda s: any(slow_brackets("".join(x)) for x in it.product(*([c] if c != "*" else ["(", ")", ""] for c in s))))
def slow_candy(r):
    c = [1] * len(r)
    while True:
        for i in range(len(r)):
            need = 1 + max([0] + [c[j] for j in (i - 1, i + 1) if 0 <= j < len(r) and r[j] < r[i]])
            if c[i] < need: c[i] = need; break
        else: return sum(c)
T("candy", [[0], [1, 1], [1, 2], [2, 1], [1, 2, 2], [1, 3, 2, 2, 1], [1, 2, 87, 87, 87, 2, 1], [5, 4, 3, 2, 1], [1, 2, 3], [3, 1, 3], [1, 3, 1], [1, 2, 3, 2, 1, 0]], lambda g: (ints(g, 1, 12, 0, 6),), slow_candy)

# ================================================================== intervals
def slow_union(spans_):
    """Colour half-steps, so [1, 2] and [2, 3] touch but [1, 2] and [3, 4] don't."""
    on = {x for a, b in spans_ for x in range(2 * a, 2 * b + 1)}
    starts = sorted(x for x in on if x - 1 not in on)
    ends = sorted(x for x in on if x + 1 not in on)
    return [[a // 2, b // 2] for a, b in zip(starts, ends)]
def apart(g):
    p = ups(g, 0, 10, 0, 40)
    return [p[i:i + 2] for i in range(0, len(p) // 2 * 2, 2)]
T("insert-interval", [([], [5, 7]), ([[1, 5]], [2, 3]), ([[1, 5]], [0, 0]), ([[1, 5]], [6, 8]), ([[1, 5]], [5, 7]), ([[3, 5]], [1, 3]), ([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]), ([[1, 5]], [0, 9]), ([[2, 3], [5, 7]], [0, 6]), ([[1, 2], [8, 9]], [4, 5]), ([[1, 5]], [1, 5])], lambda g: (apart(g), sorted(ints(g, 2, 2, 0, 41))), lambda a, n: slow_union(a + [n]))
T("merge-intervals", [[[1, 4]], [[1, 4], [4, 5]], [[1, 4], [5, 6]], [[1, 4], [0, 4]], [[1, 4], [2, 3]], [[1, 4], [0, 0]], [[4, 5], [1, 2]], [[1, 1], [1, 1]], [[2, 3], [4, 5], [6, 7], [8, 9], [1, 10]], [[1, 3], [1, 5], [1, 2]], [[5, 5], [5, 6]]], lambda g: (spans(g, 1, 8, 25),), slow_union)
def overlap(a, b): return a[0] < b[1] and b[0] < a[1]
def slow_erase(a): return len(a) - max(len(s) for s in subsets(a) if not any(overlap(x, y) for x, y in it.combinations(s, 2)))
T("non-overlapping-intervals", [[[1, 2]], [[1, 2], [1, 2], [1, 2]], [[1, 2], [2, 3]], [[1, 100], [11, 22], [1, 11], [2, 12]], [[0, 2], [1, 3], [2, 4], [3, 5], [4, 6]], [[-5, -1], [-3, 2]], [[1, 5], [2, 3], [3, 4]], [[1, 2], [3, 4]]], lambda g: (spans(g, 1, 9, 14),), slow_erase)
MEET = [[[1, 2]], [[1, 5], [5, 9]], [[5, 9], [1, 5]], [[1, 5], [4, 9]], [[1, 9], [2, 3]], [[1, 5], [1, 5]], [[7, 10], [2, 4]], [[0, 1], [1, 2], [2, 3]], [[3, 4], [1, 2], [0, 9]]]
T("meeting-rooms", [[]] + MEET, lambda g: (spans(g, 0, 4, 25, 5),), lambda a: not any(overlap(x, y) for x, y in it.combinations(a, 2)))
T("meeting-rooms-ii", MEET + [[[1, 4], [2, 5], [3, 6], [4, 7]], [[9, 10], [4, 9], [4, 17]], [[2, 11], [6, 16], [11, 16]]], lambda g: (spans(g, 1, 9, 14),), lambda a: max(sum(s <= t < e for s, e in a) for t, _ in a))
def slow_booked(n, meetings):
    free, count = [0] * n, [0] * n
    for s, e in sorted(meetings):
        t = s
        while not any(f <= t for f in free): t += 1
        r = next(i for i in range(n) if free[i] <= t)
        free[r], count[r] = t + e - s, count[r] + 1
    return count.index(max(count))
T("meeting-rooms-iii", [(1, [[0, 1]]), (1, [[0, 5], [1, 2], [3, 9]]), (3, [[1, 20], [2, 10], [3, 5], [4, 9], [6, 8]]), (2, [[0, 1], [1, 2], [2, 3]]), (2, [[0, 9], [1, 2], [2, 3]]), (100, [[0, 1], [5, 6]]), (2, [[4, 5], [0, 4], [2, 3]]), (3, [[0, 10], [1, 9], [2, 8], [3, 7], [4, 6]])], lambda g: (g.randint(1, 4), [[s, s + g.randint(1, 9)] for s in distinct(g, 1, 9, 0, 18)]), slow_booked)
T("minimum-interval-to-include-each-query", [([[1, 1]], [1]), ([[1, 1]], [0, 2]), ([[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22]), ([[1, 4]], [1, 4, 5]), ([[1, 10], [4, 6]], [5, 5, 1]), ([[4, 5], [5, 8], [1, 9], [8, 10], [1, 6]], [7, 9, 3, 9, 3]), ([[1, 2], [3, 4]], [4, 3, 2, 1])], lambda g: (spans(g, 1, 7, 15), ints(g, 1, 7, 0, 21)), lambda a, q: [min([e - s + 1 for s, e in a if s <= x <= e], default=-1) for x in q])

# ================================================================== bits and maths
def singles(g):
    v = distinct(g, 1, 6, -20, 20)
    a = v + v[1:]
    return (g.sample(a, len(a)),)
T("single-number", [[1], [0], [-1], [4, 1, 2, 1, 2], [1, 0, 1], [-1, -1, -2], [7, 7, 0], [30000, -30000, 30000], [5, 3, 5, 3, 9]], singles, lambda a: next(v for v in a if a.count(v) == 1))
T("number-of-1-bits", [0, 1, 2, 3, 128, 255, 256, 1023, 2147483645, 2147483647, 1073741824], lambda g: (g.randint(0, 2 ** g.randint(2, 31) - 1),), lambda n: bin(n).count("1"))
T("counting-bits", [0, 1, 3, 4, 5, 7, 8, 9, 15, 16, 17, 33], lambda g: (g.randint(0, 70),), lambda n: [bin(i).count("1") for i in range(n + 1)])
T("add-binary", [("0", "0"), ("0", "1"), ("1", "1"), ("1010", "1011"), ("1111", "1"), ("1", "1111"), ("100", "110010"), ("111", "111"), ("10000000000000000000000000000000000000000000000000000000000000000000", "1")], lambda g: tuple(bin(g.randint(0, 2 ** g.randint(1, 40)))[2:] for _ in "ab"), lambda a, b: f"{int(a, 2) + int(b, 2):b}")
T("reverse-bits", [0, 1, 2, 3, 2147483648, 4294967293, 4294967295, 65536, 2147483644, 1431655765, 2863311530], lambda g: (g.randint(0, 2 ** g.randint(1, 32) - 1),), lambda n: int(f"{n:032b}"[::-1], 2))
def one_missing(g):
    v = list(range(g.randint(2, 13))); v.remove(g.choice(v))
    return (g.sample(v, len(v)),)
T("missing-number", [[0], [1], [0, 1], [1, 2], [0, 2], [2, 0], [3, 0, 1], [9, 6, 4, 2, 3, 5, 7, 0, 1], [4, 3, 2, 1], [3, 2, 1, 0]], one_missing, lambda a: next(i for i in range(len(a) + 1) if i not in a))
T("sum-of-two-integers", [(0, 0), (0, 5), (5, 0), (-1, 1), (1, -1), (-1, -1), (2, 3), (-5, 3), (3, -5), (1000, 1000), (-1000, -1000), (1000, -1000), (7, 1)], lambda g: (g.randint(-1000, 1000), g.randint(-1000, 1000)), lambda a, b: a + b)
def slow_flip(x):
    out, n = 0, abs(x)
    while n: out, n = out * 10 + n % 10, n // 10
    out = -out if x < 0 else out
    return out if -2 ** 31 <= out <= 2 ** 31 - 1 else 0
T("reverse-integer", [0, 1, -1, 10, 120, -120, 100, 1534236469, -1534236469, 1463847412, 1463847413, 2147483647, -2147483648, 1000000003, 901000, -2143847412, -8463847412 // 4], lambda g: (g.choice((1, -1)) * g.randint(0, 2 ** g.randint(3, 31) - 1),), slow_flip)
def slow_and(a, b):
    out = 0
    for bit in range(32):  # A bit survives only if a and b share it and everything above it.
        if a >> bit == b >> bit: out |= (a >> bit & 1) << bit
    return out
def and_case(g):
    a = g.randint(0, 2 ** g.randint(3, 30))
    return a, a + g.randint(0, 2 ** g.randint(1, 8))
T("bitwise-and-of-numbers-range", [(0, 0), (0, 1), (1, 1), (1, 2), (4, 5), (4, 7), (4, 8), (6, 7), (8, 15), (2147483646, 2147483647), (1, 2147483647), (2147483647, 2147483647), (600000000, 2147483645), (10, 11)], and_case, slow_and)
def slow_end(n, x):
    v = x
    for _ in range(n - 1): v = (v + 1) | x
    return v
T("minimum-array-end", [(1, 1), (1, 7), (2, 1), (2, 7), (3, 1), (4, 2), (5, 5), (3, 8), (100, 1), (7, 6), (1, 100000000), (2, 100000000), (1000, 21)], lambda g: (g.randint(1, 400), g.randint(1, 200)), slow_end)
def slow_title(n):
    size = 1
    while n > 26 ** size: n -= 26 ** size; size += 1
    return "".join(chr(65 + (n - 1) // 26 ** i % 26) for i in reversed(range(size)))
T("excel-sheet-column-title", [2, 26, 27, 28, 52, 53, 676, 701, 702, 703, 704, 728, 729, 18278, 18279, 2147483647], lambda g: (g.randint(1, 2 ** g.randint(4, 31) - 1),), slow_title)
def string_gcd(g):
    b = text(g, "ab", 1, 3)
    return b * g.randint(1, 5), b * g.randint(1, 5) if g.random() < .8 else text(g, "ab", 1, 6)
T("greatest-common-divisor-of-strings", [("A", "A"), ("A", "B"), ("AB", "A"), ("ABABAB", "ABAB"), ("LEET", "CODE"), ("AAAA", "AA"), ("AAAAA", "AAA"), ("ABCDEF", "ABC"), ("ABAB", "ABAB"), ("AAAB", "AAA"), ("TAUXXTAUXXTAUXXTAUXXTAUXX", "TAUXXTAUXXTAUXXTAUXXTAUXXTAUXXTAUXXTAUXXTAUXX")], string_gcd, lambda a, b: max((a[:k] for k in range(len(a) + 1) if (k == 0 or (len(a) % k == len(b) % k == 0 and a[:k] * (len(a) // k) == a and a[:k] * (len(b) // k) == b))), key=len))
T("insert-greatest-common-divisors-in-linked-list", [[7], [1, 1], [2, 3], [4, 8], [8, 4], [6, 6, 6], [1000, 1, 1000], [12, 18, 27], [5, 10, 15, 20]], lambda g: (ints(g, 1, 9, 1, 60),), lambda a: [a[0]] + [v for x, y in zip(a, a[1:]) for v in (max(d for d in range(1, x + 1) if x % d == y % d == 0), y)])
def square(g):
    n = g.randint(1, 5)
    return ([ints(g, n, n, -9, 9) for _ in range(n)],)
GRIDS = [[[1]], [[1, 2]], [[1], [2]], [[1, 2], [3, 4]], [[1, 2, 3], [4, 5, 6]], [[1, 2], [3, 4], [5, 6]], [[1, 2, 3, 4]], [[1], [2], [3], [4]], [[-1, 0], [0, -1]]]
T("transpose-matrix", GRIDS, lambda g: (grid(g, 5, 5, range(-9, 10)),), lambda m: [[m[r][c] for r in range(len(m))] for c in range(len(m[0]))])
T("rotate-image", [[[1]], [[1, 2], [3, 4]], [[0, 0], [0, 1]], [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]], [[7, 7, 7], [7, 1, 7], [7, 7, 7]], [[-1, -2, -3], [-4, -5, -6], [-7, -8, -9]]], square, lambda m: [[m[len(m) - 1 - c][r] for c in range(len(m))] for r in range(len(m))])
def slow_spiral(m):
    out, r, c, dr, dc, seen = [], 0, 0, 0, 1, set()
    for _ in cells(m):
        out.append(m[r][c]); seen.add((r, c))
        if (r + dr, c + dc) in seen or not (0 <= r + dr < len(m) and 0 <= c + dc < len(m[0])): dr, dc = dc, -dr
        r, c = r + dr, c + dc
    return out
T("spiral-matrix", GRIDS + [[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], [[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]]], lambda g: (grid(g, 6, 6, range(-9, 10)),), slow_spiral)
T("set-matrix-zeroes", [[[0]], [[1]], [[1, 0]], [[0], [1]], [[0, 1], [1, 1]], [[1, 1], [1, 0]], [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]], [[1, 0, 3]], [[1, 2, 3, 4], [5, 0, 7, 8], [0, 10, 11, 12], [13, 14, 15, 0]], [[1, 1, 1], [0, 1, 2]], [[0, 0], [0, 0]]], lambda g: (grid(g, 5, 5, [0, 1, 2, 3, 4, 5, 6]),), lambda m: [[0 if 0 in m[r] or 0 in [x[c] for x in m] else m[r][c] for c in range(len(m[0]))] for r in range(len(m))])
def slow_happy(n):
    for _ in range(1000): n = sum(int(c) ** 2 for c in str(n))
    return n == 1
T("happy-number", [1, 2, 3, 4, 7, 10, 68, 100, 89, 1111111, 2147483647, 1000000000, 986543210], lambda g: (g.randint(1, 2 ** g.randint(3, 31) - 1),), slow_happy)
T("plus-one", [[0], [9], [1], [9, 9], [1, 9], [9, 0], [8, 9, 9, 9], [1, 0, 0], [4, 3, 2, 1], [9, 8, 7, 6, 5, 4, 3, 2, 1, 0], [9] * 25], lambda g: ([g.randint(1, 9)] + [g.choice((9, 9, g.randint(0, 9))) for _ in range(g.randint(0, 7))],), lambda d: [int(c) for c in str(int("".join(map(str, d))) + 1)])
def roman(n):
    d = [["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"], ["", "X", "XX", "XXX", "XL", "L", "LX", "LXX", "LXXX", "XC"], ["", "C", "CC", "CCC", "CD", "D", "DC", "DCC", "DCCC", "CM"], ["", "M", "MM", "MMM"]]
    return "".join(d[i][n // 10 ** i % 10] for i in (3, 2, 1, 0))
ROMAN = {roman(n): n for n in range(1, 4000)}
T("roman-to-integer", [roman(n) for n in (1, 4, 5, 9, 14, 40, 58, 90, 99, 400, 900, 944, 1994, 2421, 3888, 3999)], lambda g: (roman(g.randint(1, 3999)),), ROMAN.get)
def slow_power(x, n): return float(Fraction(x) ** n)
T("powx-n", [(2.0, 0), (0.0, 5), (1.0, 2147483647), (-1.0, 2147483647), (-1.0, 2147483646), (2.0, -2), (-2.0, 2), (0.5, 4), (-0.5, -3), (2.1, 3), (1.0, -2147483648), (3.0, 7)], lambda g: (g.choice((-2.5, -1.5, -.5, .5, 1.25, 2.0, 3.0)), g.randint(-6, 7)), lambda x, n: x if x == 1 else (1.0 if n % 2 == 0 else -1.0) if x == -1 else slow_power(x, n))
T("multiply-strings", [("0", "0"), ("0", "52"), ("52", "0"), ("1", "1"), ("9", "9"), ("99", "99"), ("123", "456"), ("1000", "10"), ("123456789", "987654321"), ("498828660196", "840477629533"), ("9" * 30, "9" * 30)], lambda g: (str(g.randint(0, 10 ** g.randint(1, 14))), str(g.randint(0, 10 ** g.randint(1, 14)))), lambda a, b: str(int(a) * int(b)))


# ================================================================== classes: a sequence of calls against a simple model
def D(pid, model, new, step, edges=(), calls=14):
    """new(g): constructor arguments. step(g, m): the next (method, args), given the model so far. edges: "A(1); f(2)" strings."""
    name = next(p for p in PROBLEMS if p["id"] == pid)["entry"]

    def slow(ops, args):
        m, out = model(*args[0]), [None]
        for op, a in zip(ops[1:], args[1:]): out.append(getattr(m, op)(*copy.deepcopy(a)))
        return out

    def rand(g):
        first = list(new(g))
        m, ops, args = model(*copy.deepcopy(first)), [name], [first]
        for _ in range(g.randint(calls // 2, calls * 2)):
            nxt = step(g, m)
            if nxt is None: continue
            op, *a = nxt
            getattr(m, op)(*copy.deepcopy(a))
            ops.append(op); args.append(a)
        return ops, args

    def parse(line):
        parts = [re.fullmatch(r"(\w+)\((.*)\)", c.strip()).groups() for c in line.split(";")]
        return [name] + [p[0] for p in parts[1:]], [json.loads(f"[{p[1]}]") for p in parts]
    T(pid, [parse(e) for e in edges], rand, slow)


class SlowSet:
    def __init__(self): self.a = []
    def add(self, k): self.a.append(k)
    def remove(self, k): self.a = [x for x in self.a if x != k]
    def contains(self, k): return k in self.a
D("design-hashset", SlowSet, lambda g: (), lambda g, m: (g.choice(("add", "add", "remove", "contains", "contains")), g.choice((0, 1, 2, 3, 1000, 1001, 1000000))), ["S(); contains(0); add(0); contains(0); remove(0); contains(0)", "S(); remove(5); contains(5)", "S(); add(1); add(1); remove(1); contains(1)", "S(); add(1000000); contains(1000000); contains(0)"])
class SlowMap:
    def __init__(self): self.a = []
    def put(self, k, v): self.remove(k); self.a.append((k, v))
    def get(self, k): return next((v for x, v in self.a if x == k), -1)
    def remove(self, k): self.a = [p for p in self.a if p[0] != k]
def map_step(g, m):
    k = g.choice((0, 1, 2, 3, 1000, 1001, 1000000))
    return g.choice((("put", k, g.randint(0, 9)), ("get", k), ("get", k), ("remove", k)))
D("design-hashmap", SlowMap, lambda g: (), map_step, ["M(); get(0); put(0, 0); get(0); remove(0); get(0)", "M(); remove(9); get(9)", "M(); put(1, 1); put(1, 2); get(1); remove(1); get(1)", "M(); put(1000000, 1000000); get(1000000)"])
class SlowMatrix:
    def __init__(self, m): self.m = m
    def sumRegion(self, a, b, c, d): return sum(self.m[r][x] for r in range(a, c + 1) for x in range(b, d + 1))
def region(g, m):
    (a, c), (b, d) = (sorted(g.randrange(n) for _ in "ab") for n in (len(m.m), len(m.m[0])))
    return "sumRegion", a, b, c, d
D("range-sum-query-2d-immutable", SlowMatrix, lambda g: (grid(g, 5, 5, range(-9, 10)),), region, ["N([[5]]); sumRegion(0, 0, 0, 0)", "N([[1, 2, 3]]); sumRegion(0, 0, 0, 2); sumRegion(0, 1, 0, 1); sumRegion(0, 2, 0, 2)", "N([[1], [2], [3]]); sumRegion(0, 0, 2, 0); sumRegion(1, 0, 2, 0)", "N([[-1, 1], [1, -1]]); sumRegion(0, 0, 1, 1); sumRegion(1, 1, 1, 1)"], 8)
class SlowTimes:
    def __init__(self): self.a = []
    def set(self, k, v, t): self.a.append((t, k, v))
    def get(self, k, t): return max(((s, v) for s, x, v in self.a if x == k and s <= t), default=(0, ""))[1]
def time_step(g, m):
    now = m.a[-1][0] if m.a else 0
    return ("set", g.choice("ab"), text(g, "xyz", 1, 2), now + g.randint(1, 4)) if g.random() < .5 else ("get", g.choice("abc"), g.randint(1, now + 3))
D("time-based-key-value-store", SlowTimes, lambda g: (), time_step, ['T(); get("a", 1)', 'T(); set("a", "x", 5); get("a", 4); get("a", 5); get("a", 6)', 'T(); set("a", "x", 1); set("b", "y", 2); get("a", 2); get("b", 1); get("b", 2)', 'T(); set("love", "high", 10); set("love", "low", 20); get("love", 5); get("love", 10); get("love", 15); get("love", 20); get("love", 25)'])
class SlowRing:
    def __init__(self, k): self.k, self.a = k, []
    def enQueue(self, v):
        if len(self.a) == self.k: return False
        self.a = self.a + [v]; return True
    def deQueue(self):
        if not self.a: return False
        self.a = self.a[1:]; return True
    def Front(self): return self.a[0] if self.a else -1
    def Rear(self): return self.a[-1] if self.a else -1
    def isEmpty(self): return not self.a
    def isFull(self): return len(self.a) == self.k
def ring_step(g, m):
    op = g.choice(("enQueue", "enQueue", "enQueue", "deQueue", "deQueue", "Front", "Rear", "isEmpty", "isFull"))
    return (op, g.randint(0, 50)) if op == "enQueue" else (op,)
D("design-circular-queue", SlowRing, lambda g: (g.randint(1, 4),), ring_step, ["Q(1); isEmpty(); Front(); Rear(); deQueue(); enQueue(0); isFull(); enQueue(1); Front(); deQueue(); isEmpty()", "Q(2); enQueue(1); enQueue(2); deQueue(); enQueue(3); Front(); Rear(); deQueue(); deQueue(); Rear()", "Q(3); enQueue(7); deQueue(); Front(); isEmpty(); isFull()"], 16)
class SlowLRU:
    def __init__(self, c): self.c, self.a = c, []
    def get(self, k):
        v = next((v for x, v in self.a if x == k), -1)
        if v != -1: self.a = [p for p in self.a if p[0] != k] + [(k, v)]
        return v
    def put(self, k, v): self.a = ([p for p in self.a if p[0] != k] + [(k, v)])[-self.c:]
def cache_step(g, m): return ("put", g.randint(0, 5), g.randint(0, 20)) if g.random() < .55 else ("get", g.randint(0, 5))
CACHE = ["C(1); get(0); put(0, 0); get(0); put(1, 1); get(0); get(1)", "C(2); put(1, 1); put(1, 2); get(1); put(2, 2); put(3, 3); get(1); get(2); get(3)", "C(2); put(1, 1); put(2, 2); put(1, 9); put(3, 3); get(1); get(2)", "C(2); put(2, 1); put(1, 1); get(2); put(4, 1); get(1); get(2)", "C(5); put(1, 1); get(2); get(1)"]
D("lru-cache", SlowLRU, lambda g: (g.randint(1, 4),), cache_step, CACHE, 16)
class SlowLFU:
    def __init__(self, c): self.c, self.a, self.t = c, {}, 0
    def touch(self, k, v, n): self.t += 1; self.a[k] = (v, n, self.t)
    def get(self, k):
        if k not in self.a: return -1
        v, n, _ = self.a[k]; self.touch(k, v, n + 1); return v
    def put(self, k, v):
        if k in self.a: return self.touch(k, v, self.a[k][1] + 1)
        if len(self.a) == self.c: del self.a[min(self.a, key=lambda x: self.a[x][1:])]
        self.touch(k, v, 1)
D("lfu-cache", SlowLFU, lambda g: (g.randint(1, 4),), cache_step, CACHE + ["C(2); put(1, 1); put(2, 2); get(1); get(1); get(2); put(3, 3); get(2); get(3); get(1)", "C(3); put(1, 1); put(2, 2); put(3, 3); get(2); get(1); put(4, 4); get(3)"], 16)
class SlowStack:
    def __init__(self): self.a = []
    def push(self, x): self.a = self.a + [x]
    def pop(self):
        x, self.a = self.a[-1], self.a[:-1]
        return x
    def top(self): return self.a[-1]
    def empty(self): return self.a == []
def push_or(*others):
    def step(g, m):
        op = g.choice(others) if g.random() < .55 else "push"
        if op == "push": return op, g.randint(-9, 9)
        return (op,) if m.a or op == "empty" else None
    return step
D("implement-stack-using-queues", SlowStack, lambda g: (), push_or("pop", "top", "empty"), ["S(); empty()", "S(); push(1); empty(); pop(); empty()", "S(); push(1); push(2); push(3); pop(); top(); push(4); pop(); pop(); pop(); empty()", "S(); push(5); push(5); pop(); top()"])
class SlowQueue(SlowStack):
    def pop(self):
        x, self.a = self.a[0], self.a[1:]
        return x
    def peek(self): return self.a[0]
D("implement-queue-using-stacks", SlowQueue, lambda g: (), push_or("pop", "peek", "empty"), ["Q(); empty()", "Q(); push(1); empty(); pop(); empty()", "Q(); push(1); push(2); pop(); push(3); peek(); pop(); push(4); pop(); pop(); empty()", "Q(); push(5); push(5); pop(); peek()"])
class SlowMin(SlowStack):
    def pop(self): self.a = self.a[:-1]
    def getMin(self): return min(self.a)
D("min-stack", SlowMin, lambda g: (), push_or("pop", "top", "getMin", "getMin"), ["M(); push(0); getMin(); top()", "M(); push(1); push(1); pop(); getMin()", "M(); push(0); push(1); push(0); getMin(); pop(); getMin()", "M(); push(2147483647); push(-2147483648); getMin(); pop(); getMin()", "M(); push(3); push(2); push(1); pop(); getMin(); pop(); getMin()"])
class SlowSpan:
    def __init__(self): self.a = []
    def next(self, p):
        self.a.append(p)
        return len(list(it.takewhile(lambda x: x <= p, reversed(self.a))))
D("online-stock-span", SlowSpan, lambda g: (), lambda g, m: ("next", g.randint(1, 12)), ["S(); next(1)", "S(); next(5); next(5); next(5)", "S(); next(5); next(4); next(3); next(9)", "S(); next(1); next(2); next(3)", "S(); next(31); next(41); next(48); next(59); next(79)"])
class SlowFreq:
    def __init__(self): self.a = []
    def push(self, v): self.a.append(v)
    def pop(self):
        i = max(range(len(self.a)), key=lambda i: (self.a.count(self.a[i]), i))
        return self.a.pop(i)
D("maximum-frequency-stack", SlowFreq, lambda g: (), lambda g, m: ("push", g.randint(0, 4)) if g.random() < .6 or not m.a else ("pop",), ["F(); push(1); pop()", "F(); push(1); push(2); pop(); pop()", "F(); push(1); push(1); push(2); pop(); pop(); pop()", "F(); push(1); pop(); push(1); push(2); pop()", "F(); push(4); push(4); push(5); push(5); pop(); pop(); pop(); pop()"], 16)
class SlowTrie:
    def __init__(self): self.a = []
    def insert(self, w): self.a.append(w)
    def search(self, w): return w in self.a
    def startsWith(self, p): return any(w[:len(p)] == p for w in self.a)
def word_step(*ops):
    return lambda g, m: (g.choice(ops), text(g, "ab", 1, 4))
D("implement-trie-prefix-tree", SlowTrie, lambda g: (), word_step("insert", "search", "startsWith"), ['T(); search("a"); startsWith("a")', 'T(); insert("a"); search("a"); startsWith("a"); search("aa"); startsWith("aa")', 'T(); insert("abc"); search("ab"); startsWith("abc"); insert("ab"); search("ab")', 'T(); insert("z"); insert("z"); search("z")'])
class SlowWords:
    def __init__(self): self.a = []
    def addWord(self, w): self.a.append(w)
    def search(self, w): return any(len(x) == len(w) and all(c in (".", d) for c, d in zip(w, x)) for x in self.a)
D("design-add-and-search-words-data-structure", SlowWords, lambda g: (), lambda g, m: ("addWord", text(g, "ab", 1, 4)) if g.random() < .45 else ("search", text(g, "ab.", 1, 4)), ['W(); search("."); search("a")', 'W(); addWord("a"); search("."); search(".."); search("a"); search("aa"); search("a."); search(".a")', 'W(); addWord("at"); addWord("and"); addWord("an"); addWord("add"); search("a"); search(".at"); addWord("bat"); search(".at"); search("an."); search("a.d."); search("b."); search("a.d")', 'W(); addWord("abc"); search("..."); search("a.."); search("..c"); search(".b."); search("....")'])
class SlowKth:
    def __init__(self, k, nums): self.k, self.a = k, nums
    def add(self, v): self.a = self.a + [v]; return sorted(self.a)[-self.k]
D("kth-largest-element-in-a-stream", SlowKth, lambda g: (lambda k: (k, ints(g, k - 1, k + 3, -9, 9)))(g.randint(1, 4)), lambda g, m: ("add", g.randint(-9, 9)), ["K(1, []); add(-3); add(-2); add(-4); add(0); add(4)", "K(2, [0]); add(-1); add(1); add(-2)", "K(1, [5]); add(5); add(4)", "K(3, [5, -1]); add(2); add(1); add(-1); add(3); add(4)"], 8)
class SlowTwitter:
    def __init__(self): self.posts, self.f = [], set()
    def postTweet(self, u, t): self.posts.append((u, t))
    def getNewsFeed(self, u): return [t for a, t in reversed(self.posts) if a == u or (u, a) in self.f][:10]
    def follow(self, a, b): self.f.add((a, b))
    def unfollow(self, a, b): self.f.discard((a, b))
def tweet_step(g, m):
    a, b = g.sample((1, 2, 3), 2)
    return g.choice((("postTweet", a, 100 + len(m.posts)), ("postTweet", a, 100 + len(m.posts)), ("getNewsFeed", a), ("getNewsFeed", a), ("follow", a, b), ("unfollow", a, b)))
D("design-twitter", SlowTwitter, lambda g: (), tweet_step, ["T(); getNewsFeed(1)", "T(); unfollow(1, 2); getNewsFeed(1)", "T(); postTweet(2, 5); follow(1, 2); follow(1, 2); getNewsFeed(1); unfollow(1, 2); getNewsFeed(1)", "T(); " + "; ".join(f"postTweet(1, {i})" for i in range(1, 13)) + "; getNewsFeed(1); follow(2, 1); getNewsFeed(2)", "T(); postTweet(1, 9); postTweet(2, 3); follow(1, 2); getNewsFeed(1); getNewsFeed(2)"], 18)
class SlowMedian:
    def __init__(self): self.a = []
    def addNum(self, x): self.a.append(x)
    def findMedian(self): return float(statistics.median(self.a))
D("find-median-from-data-stream", SlowMedian, lambda g: (), lambda g, m: ("findMedian",) if m.a and g.random() < .5 else ("addNum", g.randint(-9, 9)), ["M(); addNum(0); findMedian()", "M(); addNum(-1); findMedian(); addNum(-2); findMedian(); addNum(-3); findMedian()", "M(); addNum(5); addNum(5); findMedian()", "M(); addNum(3); addNum(2); addNum(1); findMedian(); addNum(0); findMedian()"])
class SlowSquares:
    def __init__(self): self.a = []
    def add(self, p): self.a.append(tuple(p))
    def count(self, p):
        x, y = p
        return sum(self.a.count((x, b)) * self.a.count((a, y)) for a, b in self.a if a != x and abs(a - x) == abs(b - y))
D("detect-squares", SlowSquares, lambda g: (), lambda g, m: (g.choice(("add", "add", "count")), [g.randint(0, 2), g.randint(0, 2)]), ["D(); count([0, 0])", "D(); add([0, 0]); count([0, 0])", "D(); add([0, 0]); add([0, 1]); add([1, 0]); count([1, 1]); add([1, 0]); count([1, 1])", "D(); add([1, 1]); add([1, 1]); add([1, 1]); count([1, 1])", "D(); add([0, 0]); add([0, 2]); add([1, 0]); count([1, 2])", "D(); add([5, 5]); add([7, 5]); add([7, 3]); count([5, 3])"], 20)


# ------------------------------------------------------------------ building
def build(p):
    """Return (new tests, notes, trouble)."""
    edges, rand, slow = SPEC[p["id"]]
    g = random.Random(p["id"])
    have = {json.dumps(t["args"]) for t in p["tests"]}
    tests, notes = [], []

    def consider(args, edge):
        args = json.loads(json.dumps(args))
        key = json.dumps(args)
        if key in have: return False
        try:
            want = json.loads(json.dumps(runner.plain(slow(*copy.deepcopy(args)))))
        except Skip:
            if edge: notes.append(f"{p['id']}: edge case breaks the problem's promises: {key[:120]}")
            return False
        have.add(key)
        tests.append((args, want))
        return True
    for e in edges: consider(list(e) if isinstance(e, tuple) else [e], True)
    found = tries = 0
    while rand and found < RANDOM_CASES and tries < 400:
        tries += 1
        found += consider(list(rand(g)), False)
    if rand and found < 5: notes.append(f"{p['id']}: only {found} random cases")
    result = server.run_code(p, solution(p), [{"args": a, "expected": w} for a, w in tests])
    if result["fatal"] or len(result["results"]) < len(tests):
        return [], notes, [f"{p['id']}: {result['fatal'] or result['results'][-1]}"]
    trouble = [f"{p['id']}: args {json.dumps(r['args'])[:200]} slow {json.dumps(r['expected'])[:120]} reference {json.dumps(r.get('got', r.get('error')))[:120]}" for r in result["results"] if not r["ok"]]
    return [{"args": a, "expected": r.get("got")} for (a, _), r in zip(tests, result["results"])], notes, trouble


if __name__ == "__main__":
    listed = json.loads(OUT.read_text("utf-8")) if OUT.exists() else {}
    old = {k: {json.dumps(t["args"]) for t in v} for k, v in listed.items()}
    for problem in PROBLEMS:  # Start from the tests written by hand.
        problem["tests"] = [t for t in problem["tests"] if json.dumps(t["args"]) not in old.get(problem["id"], ())]
    missing = [p["id"] for p in PROBLEMS if p["id"] not in SPEC]
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    chosen = [p for p in PROBLEMS if p["id"] in SPEC and (not only or p["id"] in only)]
    out, notes, trouble = {}, [], [f"no cases written for {m}" for m in missing]

    def safe(p):
        try: return build(p)
        except Exception as err: return [], [], [f"{p['id']}: {type(err).__name__}: {err} (line {err.__traceback__.tb_next.tb_lineno if err.__traceback__.tb_next else '?'})"]
    with ThreadPoolExecutor(6) as pool:
        for p, (tests, more, bad) in zip(chosen, pool.map(safe, chosen)):
            out[p["id"]] = tests; notes += more; trouble += bad
    print("\n".join(notes + ["TROUBLE " + t for t in trouble]))
    print(f"{sum(map(len, out.values()))} new tests for {len(out)} problems, at least {min(map(len, out.values()))} each. {len(trouble)} problems found.")
    if "--write" in sys.argv and not trouble and not only:
        OUT.write_text("{\n" + ",\n".join(f"{json.dumps(k)}: [\n  " + ",\n  ".join(json.dumps(t, ensure_ascii=False) for t in v) + "]" for k, v in out.items()) + "\n}\n", "utf-8")
        print(f"Wrote {OUT} ({OUT.stat().st_size // 1024} KB)")
    sys.exit(bool(trouble))
