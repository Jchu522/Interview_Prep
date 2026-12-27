"""Graphs and Advanced Graphs. Contains solutions."""
from problem_format import A

NEAR = "((r+1, c), (r-1, c), (r, c+1), (r, c-1))"

# ---------------------------------------------------------------- Graphs
A("island-perimeter", "islandPerimeter(grid: List[List[int]]) -> int",
  "`grid` is a map where `1` is land and `0` is water. It holds exactly one island, connected horizontally and vertically, with no lakes inside. Each cell is a square with sides of length 1. Return the island's perimeter.", "1 <= rows, cols <= 100",
  [(([[0, 1, 0, 0], [1, 1, 1, 0], [0, 1, 0, 0], [1, 1, 0, 0]],), 16), (([[1]],), 4), (([[1, 0]],), 4), (([[1, 1], [1, 1]],), 8)],
  f"cells = {{(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v}}\nreturn sum(p not in cells for r, c in cells for p in {NEAR})")

A("verifying-an-alien-dictionary", "isAlienSorted(words: List[str], order: str) -> bool",
  "An alien language uses the lowercase English letters in a different alphabetical order, given by `order`. Return `True` if `words` is sorted by that order. A word comes before any longer word that starts with it.", "1 <= len(words) <= 100; len(order) == 26",
  [((["hello", "leetcode"], "hlabcdefgijkmnopqrstuvwxyz"), True), ((["word", "world", "row"], "worldabcefghijkmnpqstuvxyz"), False), ((["apple", "app"], "abcdefghijklmnopqrstuvwxyz"), False), ((["a"], "zyxwvutsrqponmlkjihgfedcba"), True)],
  "k = [[order.index(c) for c in w] for w in words]\nreturn k == sorted(k)")

A("find-the-town-judge", "findJudge(n: int, trust: List[List[int]]) -> int",
  "People are numbered `1` to `n`, and `[a, b]` in `trust` means `a` trusts `b`. The town judge trusts nobody and is trusted by everyone else. Return the judge's number, or `-1` if there isn't one.", "1 <= n <= 1,000; 0 <= len(trust) <= 10,000",
  [((2, [[1, 2]]), 2), ((3, [[1, 3], [2, 3]]), 3), ((3, [[1, 3], [2, 3], [3, 1]]), -1), ((1, []), 1), ((2, []), -1)],
  "d = [0] * (n + 1)\nfor a, b in trust: d[a] -= 1; d[b] += 1\nreturn next((i for i in range(1, n + 1) if d[i] == n - 1), -1)")

A("max-area-of-island", "maxAreaOfIsland(grid: List[List[int]]) -> int",
  "`grid` is a map where `1` is land and `0` is water. An island is a group of land cells connected horizontally or vertically. Return the number of cells in the largest island, or `0` if there's no land.", "1 <= rows, cols <= 50",
  [(([[0, 0, 1, 0, 0], [0, 0, 1, 1, 0], [1, 0, 0, 0, 0], [1, 1, 0, 1, 1]],), 3), (([[0, 0, 0]],), 0), (([[1]],), 1), (([[1, 1], [1, 0]],), 3), (([[1] * 20] * 20,), 400)], f"""def go(r, c):
    if not (0 <= r < len(grid) and 0 <= c < len(grid[0])) or not grid[r][c]: return 0
    grid[r][c] = 0
    return 1 + sum(go(*p) for p in {NEAR})
return max(go(r, c) for r in range(len(grid)) for c in range(len(grid[0])))""")

A("clone-graph", "cloneGraph(node: Optional['Node']) -> Optional['Node']", """
You're given one node of a connected, undirected graph. Each node has a `val` and a list called `neighbors`. Return a copy of the whole graph made only of new nodes, as the copy of the given node.

Tests show the graph as a list of neighbours for nodes `1, 2, 3...`. You receive node 1, or `None` for an empty graph.""", "0 <= number of nodes <= 100",
  [(([[2, 4], [1, 3], [2, 4], [1, 3]],), [[2, 4], [1, 3], [2, 4], [1, 3]]), (([[]],), [[]]), (([],), []), (([[2], [1]],), [[2], [1]])], """class Solution:
    def cloneGraph(self, node):
        new = {}
        def go(n):
            if n not in new: new[n] = Node(n.val); new[n].neighbors = [go(m) for m in n.neighbors]
            return new[n]
        return node and go(node)""", params=["adjacency"], adapter="clone_graph", starter="""# class Node:
#     def __init__(self, val = 0, neighbors = None):
#         self.val = val
#         self.neighbors = neighbors if neighbors is not None else []

class Solution:
    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:

""")

INF = 2147483647
A("walls-and-gates", "wallsAndGates(rooms: List[List[int]]) -> None", """
In `rooms`, `-1` is a wall, `0` is a gate, and `2147483647` is an empty room. Replace each empty room with the number of steps to its nearest gate, moving horizontally or vertically. If it can't reach a gate, leave it as it is.

Change `rooms` in place and return nothing.""", "1 <= rows, cols <= 250",
  [(([[INF, -1, 0, INF], [INF, INF, INF, -1], [INF, -1, INF, -1], [0, -1, INF, INF]],), [[3, -1, 0, 1], [2, 2, 1, -1], [1, -1, 2, -1], [0, -1, 3, 4]]), (([[-1]],), [[-1]]), (([[INF]],), [[INF]]), (([[0, INF, INF, 0]],), [[0, 1, 1, 0]])], f"""q = deque((r, c) for r, row in enumerate(rooms) for c, v in enumerate(row) if v == 0)
while q:
    r, c = q.popleft()
    for a, b in {NEAR}:
        if 0 <= a < len(rooms) and 0 <= b < len(rooms[0]) and rooms[a][b] == 2147483647: rooms[a][b] = rooms[r][c] + 1; q.append((a, b))""", inplace=0)

A("rotting-oranges", "orangesRotting(grid: List[List[int]]) -> int",
  "In `grid`, `0` is empty, `1` is a fresh orange, and `2` is a rotten one. Each minute, every fresh orange directly beside a rotten one goes rotten. Return the number of minutes until no fresh oranges are left, or `-1` if that never happens.", "1 <= rows, cols <= 10",
  [(([[2, 1, 1], [1, 1, 0], [0, 1, 1]],), 4), (([[2, 1, 1], [0, 1, 1], [1, 0, 1]],), -1), (([[0, 2]],), 0), (([[0]],), 0), (([[1]],), -1)], f"""fresh = {{(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v == 1}}
bad = [(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v == 2]; t = 0
while fresh:
    bad = {{p for r, c in bad for p in {NEAR}}} & fresh
    if not bad: return -1
    fresh -= bad; t += 1
return t""")

A("pacific-atlantic-water-flow", "pacificAtlantic(heights: List[List[int]]) -> List[List[int]]", """
`heights` gives the height of each cell on a rectangular island. The Pacific touches the top and left edges, and the Atlantic touches the bottom and right edges. Rain flows from a cell to a neighbour (up, down, left or right) that's the same height or lower, and off any edge into the ocean there.

Return the `[row, col]` of every cell whose water can reach both oceans, in any order.""", "1 <= rows, cols <= 200",
  [(([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]],), [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]), (([[1]],), [[0, 0]]), (([[1, 2], [4, 3]],), [[0, 1], [1, 0], [1, 1]]), (([[3, 1, 3]],), [[0, 0], [0, 1], [0, 2]])], f"""R, C = len(heights), len(heights[0])
def climb(start):
    seen, st = set(start), list(start)
    while st:
        r, c = st.pop()
        for a, b in {NEAR}:
            if 0 <= a < R and 0 <= b < C and (a, b) not in seen and heights[a][b] >= heights[r][c]: seen.add((a, b)); st.append((a, b))
    return seen
p = climb([(r, 0) for r in range(R)] + [(0, c) for c in range(C)]); q = climb([(r, C-1) for r in range(R)] + [(R-1, c) for c in range(C)])
return [list(x) for x in p & q]""", cmp="unordered")

A("surrounded-regions", "solve(board: List[List[str]]) -> None",
  "`board` contains `\"X\"` and `\"O\"`. A group of `O` cells connected horizontally or vertically is captured if none of its cells is on the edge of the board. Change every captured `O` to `X`, in place. Return nothing.", "1 <= rows, cols <= 200",
  [(([list("XXXX"), list("XOOX"), list("XXOX"), list("XOXX")],), [list("XXXX"), list("XXXX"), list("XXXX"), list("XOXX")]), (([["X"]],), [["X"]]), (([["O", "O"], ["O", "O"]],), [["O", "O"], ["O", "O"]]), (([list("XXX"), list("XOX"), list("XXX")],), [list("XXX")] * 3)], f"""R, C = len(board), len(board[0])
st = [(r, c) for r in range(R) for c in range(C) if r in (0, R-1) or c in (0, C-1)]
while st:
    r, c = st.pop()
    if 0 <= r < R and 0 <= c < C and board[r][c] == 'O': board[r][c] = '#'; st += {NEAR}
for row in board: row[:] = ['O' if v == '#' else 'X' for v in row]""", inplace=0)

A("open-the-lock", "openLock(deadends: List[str], target: str) -> int",
  "A lock has four wheels showing digits, starting at `\"0000\"`. One move turns one wheel by one step, and `9` and `0` are next to each other. If the lock ever shows a code in `deadends`, it jams. Return the fewest moves to reach `target`, or `-1` if it's impossible.", "1 <= len(deadends) <= 500; target isn't in deadends",
  [((["0201", "0101", "0102", "1212", "2002"], "0202"), 6), ((["8888"], "0009"), 1), ((["8887", "8889", "8878", "8898", "8788", "8988", "7888", "9888"], "8888"), -1), ((["0000"], "8888"), -1), ((["1111"], "0000"), 0)], """seen, q = set(deadends), deque([('0000', 0)])
if '0000' in seen: return -1
while q:
    s, d = q.popleft()
    if s == target: return d
    for i in range(4):
        for k in (1, 9):
            n = s[:i] + str((int(s[i]) + k) % 10) + s[i+1:]
            if n not in seen: seen.add(n); q.append((n, d + 1))
return -1""")

A("course-schedule-ii", "findOrder(numCourses: int, prerequisites: List[List[int]]) -> List[int]",
  "Courses are numbered `0` to `numCourses - 1`, and each `[a, b]` in `prerequisites` means you must take `b` before `a`. Return an order in which you can take every course. If there are several, return any of them; if it's impossible, return an empty list.", "1 <= numCourses <= 2,000",
  [((2, [[1, 0]]), [0, 1]), ((4, [[1, 0], [2, 0], [3, 1], [3, 2]]), [0, 1, 2, 3]), ((2, [[0, 1], [1, 0]]), []), ((1, []), [0]), ((3, []), [0, 1, 2])],
  "g = {i: set() for i in range(numCourses)}\nfor a, b in prerequisites: g[a].add(b)\nout = []\nwhile free := [i for i in g if not g[i]]:\n    for i in free: del g[i]; out.append(i)\n    for s in g.values(): s.difference_update(free)\nreturn [] if g else out", cmp="courses")

UNION = "p = list(range({n}))\ndef find(x):\n    while p[x] != x: p[x] = p[p[x]]; x = p[x]\n    return x\n"
A("graph-valid-tree", "validTree(n: int, edges: List[List[int]]) -> bool",
  "A graph has nodes `0` to `n - 1` and undirected `edges`. Return `True` if it's a tree: everything is connected and there are no cycles.", "1 <= n <= 2,000; no repeated edges",
  [((5, [[0, 1], [0, 2], [0, 3], [1, 4]]), True), ((5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]), False), ((1, []), True), ((2, []), False), ((4, [[0, 1], [1, 2], [2, 0]]), False)],
  UNION.format(n="n") + "for a, b in edges:\n    if find(a) == find(b): return False\n    p[find(a)] = find(b)\nreturn len(edges) == n - 1")

A("course-schedule-iv", "checkIfPrerequisite(numCourses: int, prerequisites: List[List[int]], queries: List[List[int]]) -> List[bool]",
  "Each `[a, b]` in `prerequisites` means you must take course `a` before course `b`. Prerequisites carry over: if `a` comes before `b` and `b` before `c`, then `a` is also a prerequisite of `c`. For each query `[u, v]`, say whether `u` is a prerequisite of `v`. There are no cycles.", "2 <= numCourses <= 100; 1 <= len(queries) <= 10,000",
  [((2, [[1, 0]], [[0, 1], [1, 0]]), [False, True]), ((2, [], [[1, 0], [0, 1]]), [False, False]), ((3, [[1, 2], [1, 0], [2, 0]], [[1, 0], [1, 2]]), [True, True]), ((4, [[0, 1], [1, 2], [2, 3]], [[0, 3], [3, 0], [1, 3]]), [True, False, True])],
  "s = {tuple(e) for e in prerequisites}\nfor k, i, j in product(range(numCourses), repeat=3):\n    if (i, k) in s and (k, j) in s: s.add((i, j))\nreturn [tuple(q) in s for q in queries]")

A("number-of-connected-components-in-an-undirected-graph", "countComponents(n: int, edges: List[List[int]]) -> int",
  "A graph has nodes `0` to `n - 1` and undirected `edges`. Return how many separate connected groups of nodes it has.", "1 <= n <= 2,000",
  [((5, [[0, 1], [1, 2], [3, 4]]), 2), ((5, [[0, 1], [1, 2], [2, 3], [3, 4]]), 1), ((3, []), 3), ((4, [[0, 1], [1, 0], [2, 3]]), 2)],
  UNION.format(n="n") + "for a, b in edges: p[find(a)] = find(b)\nreturn sum(find(i) == i for i in range(n))")

A("redundant-connection", "findRedundantConnection(edges: List[List[int]]) -> List[int]",
  "A tree with nodes `1` to `n` had one extra edge added, creating a cycle. Given all the `edges`, return one that can be removed to leave a tree. If there are several, return the one that comes last in the list.", "3 <= n <= 1,000; len(edges) == n",
  [(([[1, 2], [1, 3], [2, 3]],), [2, 3]), (([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]],), [1, 4]), (([[3, 4], [1, 2], [2, 4], [3, 5], [2, 5]],), [2, 5])],
  UNION.format(n="len(edges) + 1") + "for a, b in edges:\n    if find(a) == find(b): return [a, b]\n    p[find(a)] = find(b)")

A("accounts-merge", "accountsMerge(accounts: List[List[str]]) -> List[List[str]]", """
Each account is a name followed by email addresses. Two accounts belong to the same person if they share an email, directly or through other accounts. Having the same name isn't enough.

Merge each person's accounts into one: the name, then all the emails in sorted order without repeats. The accounts can be in any order.""", "1 <= len(accounts) <= 1,000",
  [(([["John", "js@x.com", "jny@x.com"], ["John", "js@x.com", "j00@x.com"], ["Mary", "mary@x.com"], ["John", "jb@x.com"]],), [["John", "j00@x.com", "jny@x.com", "js@x.com"], ["Mary", "mary@x.com"], ["John", "jb@x.com"]]),
   (([["Al", "a@x.com"]],), [["Al", "a@x.com"]]), (([["Bo", "a@x.com", "b@x.com"], ["Bo", "c@x.com"], ["Bo", "b@x.com", "c@x.com"]],), [["Bo", "a@x.com", "b@x.com", "c@x.com"]])],
  UNION.format(n="len(accounts)") + "own = {}\nfor i, a in enumerate(accounts):\n    for e in a[1:]: p[find(i)] = find(own.setdefault(e, i))\ng = defaultdict(list)\nfor e, i in own.items(): g[find(i)].append(e)\nreturn [[accounts[i][0]] + sorted(es) for i, es in g.items()]", cmp="unordered")

A("evaluate-division", "calcEquation(equations: List[List[str]], values: List[float], queries: List[List[str]]) -> List[float]",
  "Each equation `[A, B]` with its matching number in `values` says that `A / B` equals that number. For each query `[C, D]`, return `C / D`, or `-1.0` if it can't be worked out. A variable that never appears in an equation is unknown, even when divided by itself.", "1 <= len(equations), len(queries) <= 20",
  [(([["a", "b"], ["b", "c"]], [2.0, 3.0], [["a", "c"], ["b", "a"], ["a", "e"], ["a", "a"], ["x", "x"]]), [6.0, 0.5, -1.0, 1.0, -1.0]), (([["a", "b"]], [0.5], [["a", "b"], ["b", "a"], ["a", "c"]]), [0.5, 2.0, -1.0]), (([["a", "b"], ["c", "d"]], [1.0, 2.0], [["a", "c"], ["d", "c"]]), [-1.0, 0.5])],
  "g = defaultdict(dict)\nfor (a, b), v in zip(equations, values): g[a][b] = v; g[b][a] = 1 / v\nfor k in list(g):\n    for i in list(g[k]):\n        for j in list(g[k]): g[i][j] = g[i][k] * g[k][j]\nreturn [g[a][b] if a in g and b in g[a] else -1.0 for a, b in queries]", cmp="float")

A("minimum-height-trees", "findMinHeightTrees(n: int, edges: List[List[int]]) -> List[int]",
  "A tree has nodes `0` to `n - 1` and undirected `edges`. Any node can be the root, and the height is the number of edges down to the farthest leaf. Return every node that gives the smallest possible height when used as the root, in any order.", "1 <= n <= 20,000",
  [((4, [[1, 0], [1, 2], [1, 3]]), [1]), ((6, [[3, 0], [3, 1], [3, 2], [3, 4], [5, 4]]), [3, 4]), ((1, []), [0]), ((2, [[0, 1]]), [0, 1]), ((5, [[0, 1], [1, 2], [2, 3], [3, 4]]), [2])],
  "g = {i: set() for i in range(n)}\nfor a, b in edges: g[a].add(b); g[b].add(a)\nwhile len(g) > 2:\n    for l in [i for i in g if len(g[i]) == 1]: g[g.pop(l).pop()].remove(l)\nreturn list(g)", cmp="unordered")

A("word-ladder", "ladderLength(beginWord: str, endWord: str, wordList: List[str]) -> int",
  "Turn `beginWord` into `endWord` by changing one letter at a time, where every word after the first must be in `wordList`. Return the number of words in the shortest such chain, counting both ends, or `0` if it can't be done.", "1 <= len(beginWord) <= 10; 1 <= len(wordList) <= 5,000; all words are the same length",
  [(("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), 5), (("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), 0), (("a", "c", ["a", "b", "c"]), 2), (("ab", "cd", ["ad", "cd"]), 3)],
  "left, cur, d = set(wordList), {beginWord}, 1\nwhile cur:\n    if endWord in cur: return d\n    cur = {w[:i] + c + w[i+1:] for w in cur for i in range(len(w)) for c in string.ascii_lowercase} & left\n    left -= cur; d += 1\nreturn 0")

# ---------------------------------------------------------------- Advanced Graphs
A("path-with-minimum-effort", "minimumEffortPath(heights: List[List[int]]) -> int",
  "Travel from the top-left to the bottom-right cell of `heights`, moving up, down, left or right. A route's effort is the largest height difference between two neighbouring cells along it. Return the smallest effort possible.", "1 <= rows, cols <= 100",
  [(([[1, 2, 2], [3, 8, 2], [5, 3, 5]],), 2), (([[1, 2, 3], [3, 8, 4], [5, 3, 5]],), 1), (([[7]],), 0), (([[1, 10, 6, 7, 9, 10, 4, 9]],), 9), (([[1, 2, 1, 1, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 1, 1, 2, 1]],), 0)], f"""h, seen = [(0, 0, 0)], set()
while h:
    d, r, c = heappop(h)
    if (r, c) == (len(heights)-1, len(heights[0])-1): return d
    if (r, c) in seen: continue
    seen.add((r, c))
    for a, b in {NEAR}:
        if 0 <= a < len(heights) and 0 <= b < len(heights[0]): heappush(h, (max(d, abs(heights[a][b] - heights[r][c])), a, b))""")

A("network-delay-time", "networkDelayTime(times: List[List[int]], n: int, k: int) -> int",
  "A network has nodes `1` to `n`. Each `[u, v, w]` in `times` is a one-way link from `u` to `v` that takes `w` time. A signal starts at node `k`. Return how long it takes for every node to receive it, or `-1` if some never do.", "1 <= n <= 100; 1 <= len(times) <= 6,000",
  [(([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2), 2), (([[1, 2, 1]], 2, 1), 1), (([[1, 2, 1]], 2, 2), -1), (([[1, 2, 1], [2, 3, 2], [1, 3, 4]], 3, 1), 3)],
  "d = [inf] * (n + 1); d[k] = 0; d[0] = 0\nfor _ in range(n):\n    for u, v, w in times: d[v] = min(d[v], d[u] + w)\nreturn max(d) if max(d) < inf else -1")

A("reconstruct-itinerary", "findItinerary(tickets: List[List[str]]) -> List[str]",
  "Each ticket is `[from, to]`, using airport codes. Starting at `\"JFK\"`, use every ticket exactly once and return the airports in the order visited. If several routes work, return the one that comes first alphabetically when compared airport by airport. At least one route always exists.", "1 <= len(tickets) <= 300",
  [(([["MUC", "LHR"], ["JFK", "MUC"], ["SFO", "SJC"], ["LHR", "SFO"]],), ["JFK", "MUC", "LHR", "SFO", "SJC"]), (([["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]],), ["JFK", "ATL", "JFK", "SFO", "ATL", "SFO"]), (([["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]],), ["JFK", "NRT", "JFK", "KUL"])],
  "g = defaultdict(list)\nfor a, b in sorted(tickets, reverse=True): g[a].append(b)\nout = []\ndef go(a):\n    while g[a]: go(g[a].pop())\n    out.append(a)\ngo('JFK')\nreturn out[::-1]")

A("min-cost-to-connect-all-points", "minCostConnectPoints(points: List[List[int]]) -> int",
  "Joining two points `[x1, y1]` and `[x2, y2]` costs `|x1 - x2| + |y1 - y2|`. Return the lowest total cost of joining the points so that there's a path between every pair.", "1 <= len(points) <= 1,000",
  [(([[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]],), 20), (([[3, 12], [-2, 5], [-4, 1]],), 18), (([[0, 0]],), 0), (([[0, 0], [1, 1], [1, 0], [-1, 1]],), 4)],
  "d = {tuple(p): inf for p in points}; d[tuple(points[0])] = 0; t = 0\nwhile d:\n    x, y = p = min(d, key=d.get); t += d.pop(p)\n    for q in d: d[q] = min(d[q], abs(x - q[0]) + abs(y - q[1]))\nreturn t")

A("swim-in-rising-water", "swimInWater(grid: List[List[int]]) -> int",
  "`grid[r][c]` is the height of a cell in an `n x n` pool. At time `t` the water is `t` deep everywhere, and you can swim instantly between side-by-side cells whose heights are both at most `t`. Return the earliest time you can get from the top-left to the bottom-right cell.", "1 <= n <= 50; heights are 0 to n^2 - 1, each used once",
  [(([[0, 2], [1, 3]],), 3), (([[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]],), 16), (([[0]],), 0), (([[3, 2], [0, 1]],), 3)], f"""h, seen, n = [(grid[0][0], 0, 0)], set(), len(grid)
while h:
    d, r, c = heappop(h)
    if r == c == n - 1: return d
    if (r, c) in seen: continue
    seen.add((r, c))
    for a, b in {NEAR}:
        if 0 <= a < n and 0 <= b < n: heappush(h, (max(d, grid[a][b]), a, b))""")

A("alien-dictionary", "alienOrder(words: List[str]) -> str", """
`words` is supposed to be sorted by the alphabet of an alien language, which uses lowercase English letters in an unknown order. Work out an order that fits, and return a string with every letter that appears in `words`, first to last. If several orders fit, return any of them.

Return `""` if no order fits. That includes a word listed before one of its own prefixes, such as `"abc"` before `"ab"`.""", "1 <= len(words) <= 100",
  [((["wrt", "wrf", "er", "ett", "rftt"],), "wertf"), ((["z", "x"],), "zx"), ((["z", "x", "z"],), ""), ((["abc", "ab"],), ""), ((["z", "z"],), "z"), ((["ab", "adc"],), "abdc")], """g = {c: set() for w in words for c in w}
for a, b in zip(words, words[1:]):
    for x, y in zip(a, b):
        if x != y: g[y].add(x); break
    else:
        if len(a) > len(b): return ''
out = ''
while free := [c for c in g if not g[c]]:
    for c in free: del g[c]; out += c
    for s in g.values(): s.difference_update(free)
return '' if g else out""", cmp="alien")

A("cheapest-flights-within-k-stops", "findCheapestPrice(n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int",
  "Cities are numbered `0` to `n - 1`, and each flight is `[from, to, price]`. Return the cheapest price from `src` to `dst` with at most `k` stops in between, or `-1` if there's no such route.", "1 <= n <= 100; 0 <= k < n; src != dst",
  [((4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1), 700), ((3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1), 200), ((3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0), 500), ((3, [[0, 1, 5]], 0, 2, 2), -1)],
  "d = [inf] * n; d[src] = 0\nfor _ in range(k + 1):\n    e = d[:]\n    for a, b, p in flights: e[b] = min(e[b], d[a] + p)\n    d = e\nreturn d[dst] if d[dst] < inf else -1")

A("find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree", "findCriticalAndPseudoCriticalEdges(n: int, edges: List[List[int]]) -> List[List[int]]", """
A connected graph has nodes `0` to `n - 1` and edges `[a, b, weight]`. A minimum spanning tree joins every node, without cycles, for the lowest total weight. There may be more than one.

Return two lists of edge indices, each in any order:

- critical edges, which are in every minimum spanning tree
- pseudo-critical edges, which are in at least one but not all""", "2 <= n <= 100; len(edges) <= 200",
  [((5, [[0, 1, 1], [1, 2, 1], [2, 3, 2], [0, 3, 2], [0, 4, 3], [3, 4, 3], [1, 4, 6]]), [[0, 1], [2, 3, 4, 5]]), ((4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 1]]), [[], [0, 1, 2, 3]]), ((2, [[0, 1, 5]]), [[0], []])], """order = sorted(range(len(edges)), key=lambda i: edges[i][2])
def cost(first, skip):
    p = list(range(n)); t = c = 0
    def find(x):
        while p[x] != x: x = p[x]
        return x
    for i in first + order:
        a, b, w = edges[i]
        if i != skip and find(a) != find(b): p[find(a)] = find(b); t += w; c += 1
    return t if c == n - 1 else inf
best = cost([], -1)
crit = [i for i in range(len(edges)) if cost([], i) > best]
return [crit, [i for i in range(len(edges)) if i not in crit and cost([i], -1) == best]]""", cmp="edge_groups")

A("build-a-matrix-with-conditions", "buildMatrix(k: int, rowConditions: List[List[int]], colConditions: List[List[int]]) -> List[List[int]]", """
Place each number from `1` to `k` exactly once in a `k x k` grid and fill the rest with `0`.

- `[a, b]` in `rowConditions` means `a` must be in a higher row than `b`.
- `[a, b]` in `colConditions` means `a` must be in a column to the left of `b`.

Return any grid that works, or an empty list if none does.""", "2 <= k <= 400",
  [((3, [[1, 2], [3, 2]], [[2, 1], [3, 2]]), [[3, 0, 0], [0, 0, 1], [0, 2, 0]]), ((3, [[1, 2], [2, 3], [3, 1], [2, 3]], [[2, 1]]), []), ((2, [[1, 2]], [[2, 1]]), [[0, 1], [2, 0]])], """def topo(es):
    g = {i: set() for i in range(1, k + 1)}; out = []
    for a, b in es: g[b].add(a)
    while free := [c for c in g if not g[c]]:
        for c in free: del g[c]; out.append(c)
        for s in g.values(): s.difference_update(free)
    return None if g else out
r, c = topo(rowConditions), topo(colConditions)
return [[v if v == w else 0 for w in c] for v in r] if r and c else []""", cmp="matrix")

A("greatest-common-divisor-traversal", "canTraverseAllPairs(nums: List[int]) -> bool",
  "You can move between two positions of `nums` if the values there share a common divisor greater than 1. Return `True` if every position can be reached from every other, possibly through several moves.", "1 <= len(nums) <= 100,000; 1 <= nums[i] <= 100,000",
  [(([2, 3, 6],), True), (([3, 9, 5],), False), (([4, 3, 12, 8],), True), (([1],), True), (([1, 1],), False), (([2] * 20000,), True)], """if len(nums) == 1: return True
if 1 in nums: return False
p = {}
def find(x):
    p.setdefault(x, x)
    while p[x] != x: p[x] = p[p[x]]; x = p[x]
    return x
vals = set(nums)
for v in vals:
    m, f = v, 2
    while f * f <= m:
        if m % f == 0:
            p[find(-f)] = find(v)
            while m % f == 0: m //= f
        f += 1
    if m > 1: p[find(-m)] = find(v)
return len({find(v) for v in vals}) == 1""")
