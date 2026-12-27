"""Checks every built-in problem with a reference solution (spoilers!) and the runner's failure cases.

    py tests/check_problems.py
"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from problems import PROBLEMS  # noqa: E402
from roadmap import ROADMAP  # noqa: E402
from server import run_code  # noqa: E402

S = {
"contains-duplicate": "return len(set(nums)) < len(nums)",
"valid-anagram": "return Counter(s) == Counter(t)",
"two-sum": """seen = {}
for i, n in enumerate(nums):
    if target - n in seen: return [seen[target - n], i]
    seen[n] = i""",
"group-anagrams": """d = defaultdict(list)
for s in strs: d["".join(sorted(s))].append(s)
return list(d.values())""",
"top-k-frequent-elements": "return [v for v, _ in Counter(nums).most_common(k)]",
"product-of-array-except-self": """out, p = [], 1
for n in nums: out.append(p); p *= n
p = 1
for i in range(len(nums) - 1, -1, -1): out[i] *= p; p *= nums[i]
return out""",
"longest-consecutive-sequence": """s, best = set(nums), 0
for n in s:
    if n - 1 not in s:
        m = n
        while m in s: m += 1
        best = max(best, m - n)
return best""",
"valid-palindrome": "t = [c.lower() for c in s if c.isalnum()]\nreturn t == t[::-1]",
"3sum": """nums.sort(); out = []
for i, a in enumerate(nums):
    if i and a == nums[i-1]: continue
    l, r = i + 1, len(nums) - 1
    while l < r:
        t = a + nums[l] + nums[r]
        if t < 0: l += 1
        elif t > 0: r -= 1
        else:
            out.append([a, nums[l], nums[r]]); l += 1
            while l < r and nums[l] == nums[l-1]: l += 1
return out""",
"container-with-most-water": """l, r, best = 0, len(height) - 1, 0
while l < r:
    best = max(best, (r - l) * min(height[l], height[r]))
    if height[l] < height[r]: l += 1
    else: r -= 1
return best""",
"best-time-to-buy-and-sell-stock": """low, best = prices[0], 0
for p in prices: low = min(low, p); best = max(best, p - low)
return best""",
"longest-substring-without-repeating-characters": """last, start, best = {}, 0, 0
for i, c in enumerate(s):
    if last.get(c, -1) >= start: start = last[c] + 1
    last[c] = i; best = max(best, i - start + 1)
return best""",
"minimum-window-substring": """need, missing, l, best = Counter(t), len(t), 0, ""
for r, c in enumerate(s):
    if need[c] > 0: missing -= 1
    need[c] -= 1
    while not missing:
        if not best or r - l + 1 < len(best): best = s[l:r+1]
        need[s[l]] += 1
        if need[s[l]] > 0: missing += 1
        l += 1
return best""",
"valid-parentheses": """st = []
for c in s:
    if c in "([{": st.append(c)
    elif not st or st.pop() + c not in ("()", "[]", "{}"): return False
return not st""",
"daily-temperatures": """out, st = [0] * len(temperatures), []
for i, t in enumerate(temperatures):
    while st and temperatures[st[-1]] < t: j = st.pop(); out[j] = i - j
    st.append(i)
return out""",
"binary-search": "i = bisect_left(nums, target)\nreturn i if i < len(nums) and nums[i] == target else -1",
"find-minimum-in-rotated-sorted-array": """l, r = 0, len(nums) - 1
while l < r:
    m = (l + r) // 2
    if nums[m] > nums[r]: l = m + 1
    else: r = m
return nums[l]""",
"search-in-rotated-sorted-array": "return nums.index(target) if target in nums else -1",
"reverse-linked-list": """prev = None
while head: head.next, prev, head = prev, head, head.next
return prev""",
"merge-two-sorted-lists": """d = t = ListNode()
while list1 and list2:
    if list1.val <= list2.val: t.next, list1 = list1, list1.next
    else: t.next, list2 = list2, list2.next
    t = t.next
t.next = list1 or list2
return d.next""",
"remove-nth-node-from-end-of-list": """d = a = b = ListNode(0, head)
for _ in range(n): a = a.next
while a.next: a, b = a.next, b.next
b.next = b.next.next
return d.next""",
"invert-binary-tree": """if root: root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
return root""",
"maximum-depth-of-binary-tree": "return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right)) if root else 0",
"binary-tree-level-order-traversal": """out, level = [], [root] if root else []
while level:
    out.append([n.val for n in level])
    level = [c for n in level for c in (n.left, n.right) if c]
return out""",
"validate-binary-search-tree": """def ok(n, lo, hi): return not n or (lo < n.val < hi and ok(n.left, lo, n.val) and ok(n.right, n.val, hi))
return ok(root, -inf, inf)""",
"kth-largest-element-in-an-array": "return nlargest(k, nums)[-1]",
"k-closest-points-to-origin": "return nsmallest(k, points, key=lambda p: p[0]**2 + p[1]**2)",
"subsets": "return [list(c) for r in range(len(nums) + 1) for c in combinations(nums, r)]",
"combination-sum": """out = []
def go(i, left, path):
    if left == 0: out.append(path)
    elif left > 0:
        for j in range(i, len(candidates)): go(j, left - candidates[j], path + [candidates[j]])
go(0, target, [])
return out""",
"number-of-islands": """def sink(r, c):
    if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] == "1":
        grid[r][c] = "0"
        for a, b in ((1,0),(-1,0),(0,1),(0,-1)): sink(r+a, c+b)
        return 1
    return 0
return sum(sink(r, c) for r in range(len(grid)) for c in range(len(grid[0])))""",
"course-schedule": """after, need = defaultdict(list), [0] * numCourses
for a, b in prerequisites: after[b].append(a); need[a] += 1
q = [i for i in range(numCourses) if not need[i]]
for b in q:
    for a in after[b]:
        need[a] -= 1
        if not need[a]: q.append(a)
return len(q) == numCourses""",
"climbing-stairs": "a = b = 1\nfor _ in range(n - 1): a, b = b, a + b\nreturn b",
"house-robber": "a = b = 0\nfor n in nums: a, b = b, max(b, a + n)\nreturn b",
"coin-change": """dp = [0] + [inf] * amount
for i in range(1, amount + 1): dp[i] = min((dp[i-c] + 1 for c in coins if c <= i), default=inf)
return dp[-1] if dp[-1] < inf else -1""",
"longest-increasing-subsequence": """t = []
for n in nums:
    i = bisect_left(t, n)
    t[i:i+1] = [n]
return len(t)""",
"maximum-subarray": "cur = best = nums[0]\nfor n in nums[1:]: cur = max(n, cur + n); best = max(best, cur)\nreturn best",
"jump-game": "far = 0\nfor i, n in enumerate(nums):\n    if i > far: return False\n    far = max(far, i + n)\nreturn True",
"merge-intervals": """out = []
for s, e in sorted(intervals):
    if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
    else: out.append([s, e])
return out""",
"single-number": "return reduce(operator.xor, nums)",
}

CLASSES = {
"min-stack": """class MinStack:
    def __init__(self): self.s = []
    def push(self, v): self.s.append((v, min(v, self.s[-1][1]) if self.s else v))
    def pop(self): self.s.pop()
    def top(self): return self.s[-1][0]
    def getMin(self): return self.s[-1][1]""",
"lru-cache": """class LRUCache:
    def __init__(self, capacity): self.c, self.d = capacity, OrderedDict()
    def get(self, k):
        if k not in self.d: return -1
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        self.d[k] = v; self.d.move_to_end(k)
        if len(self.d) > self.c: self.d.popitem(last=False)""",
}


def solution(p):
    if "solution" in p:
        return p["solution"]
    if p["id"] in CLASSES:
        return CLASSES[p["id"]]
    return p["starter"].rstrip() + "\n" + "\n".join(" " * 8 + line for line in S[p["id"]].splitlines())


def check_reference(p):
    r = run_code(p, solution(p), p["tests"])
    return [] if r["ok"] else [f"{p['id']}: {r['fatal'] or next(x for x in r['results'] if not x['ok'])}"]


def check_shape(p):
    """The starter must be an unfinished stub, and the test data must fit the problem."""
    bad = []
    try:
        compile(p["starter"], p["id"], "exec")
        bad.append(f"{p['id']}: starter code already compiles")
    except IndentationError:
        pass
    if len(p["tests"]) < 3 or any(len(t["args"]) != len(p["params"]) for t in p["tests"]):
        bad.append(f"{p['id']}: too few tests, or a test has the wrong number of arguments")
    return bad


def check_roadmap():
    want = [row[0] for rows in ROADMAP.values() for row in rows]
    have = [p["id"] for p in PROBLEMS]
    return [f"not in the app: {x}" for x in want if x not in have] + [f"duplicate: {x}" for x in set(have) if have.count(x) > 1]


def check_failures(_):
    p = next(p for p in PROBLEMS if p["id"] == "two-sum")
    head = "class Solution:\n    def twoSum(self, nums, target):\n        "

    def run(code):
        return run_code(p, code, p["tests"])
    bad = []

    def expect(label, ok):
        if not ok:
            bad.append("runner: " + label)
    r = run(head + "return [0, 1]")
    expect("wrong answer", not r["ok"] and r["results"][0]["ok"] and not r["results"][1]["ok"])
    r = run(head + "return nums[")
    expect("syntax error", "SyntaxError" in (r["fatal"] or ""))
    r = run(head + "return nums[10**9]")
    expect("exception with line number", "line 3" in r["results"][0]["error"] and "IndexError" in r["results"][0]["error"])
    r = run("x = 1")
    expect("missing class", "Keep the class name" in (r["fatal"] or ""))
    r = run(head + "print('hi')\n        return []")
    expect("captured print", r["results"][0]["stdout"] == "hi\n")
    r = run(head + "while True: print('x' * 1000)")
    expect("infinite loop stops", not r["ok"] and "Time limit" in r["results"][0]["error"])
    return bad


if __name__ == "__main__":
    began = time.time()
    only = sys.argv[1:]  # Optional problem ids, to check just those.
    chosen = [p for p in PROBLEMS if not only or p["id"] in only]
    jobs = [(check_failures, None)] + [(check_reference, p) for p in chosen]
    with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as pool:
        problems = [line for lines in pool.map(lambda j: j[0](j[1]), jobs) for line in lines]
    problems += check_roadmap() + [line for p in PROBLEMS for line in check_shape(p)]
    print("\n".join(problems) or f"All good: {len(chosen)} problems, "
          f"{sum(len(p['tests']) for p in chosen)} tests, {time.time() - began:.0f} s")
    sys.exit(bool(problems))
