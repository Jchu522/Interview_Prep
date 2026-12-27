"""Backtracking and Heap / Priority Queue. Contains solutions."""
from problem_format import A, C

# ---------------------------------------------------------------- Backtracking
A("sum-of-all-subset-xor-totals", "subsetXORSum(nums: List[int]) -> int",
  "For each subset of `nums`, combine all its elements with XOR (the empty subset gives `0`). Return the sum of those results. Subsets picked from different positions count separately, even if their values match.",
  "1 <= len(nums) <= 12", [(([1, 3],), 6), (([5, 1, 6],), 28), (([3, 4, 5, 6, 7, 8],), 480), (([2],), 2)],
  "return reduce(operator.or_, nums) << (len(nums) - 1)")

A("combination-sum-ii", "combinationSum2(candidates: List[int], target: int) -> List[List[int]]",
  "Return every unique combination of values from `candidates` that adds up to `target`. Each element can be used once, but `candidates` may contain duplicates. Order doesn't matter.",
  "1 <= len(candidates) <= 100; 1 <= candidates[i] <= 50; 1 <= target <= 30",
  [(([10, 1, 2, 7, 6, 1, 5], 8), [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]), (([2, 5, 2, 1, 2], 5), [[1, 2, 2], [5]]), (([3], 2), []), (([1, 1], 2), [[1, 1]]), (([1] * 40, 30), [[1] * 30])], """candidates.sort(); out = []
def go(i, t, p):
    if t == 0: out.append(p)
    for j in range(i, len(candidates)):
        if candidates[j] > t: break
        if j == i or candidates[j] != candidates[j-1]: go(j + 1, t - candidates[j], p + [candidates[j]])
go(0, target, [])
return out""", cmp="unordered_deep")

A("combinations", "combine(n: int, k: int) -> List[List[int]]",
  "Return every way to choose `k` different numbers from `1` to `n`. Order doesn't matter.", "1 <= k <= n <= 20",
  [((4, 2), [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]), ((1, 1), [[1]]), ((3, 3), [[1, 2, 3]]), ((3, 1), [[1], [2], [3]])],
  "return [list(c) for c in combinations(range(1, n + 1), k)]", cmp="unordered_deep")

A("permutations", "permute(nums: List[int]) -> List[List[int]]",
  "Return every possible ordering of `nums`, whose values are all distinct. You can list the orderings in any order.", "1 <= len(nums) <= 6",
  [(([1, 2, 3],), [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]), (([0, 1],), [[0, 1], [1, 0]]), (([1],), [[1]])],
  "return [list(p) for p in permutations(nums)]", cmp="unordered")

A("subsets-ii", "subsetsWithDup(nums: List[int]) -> List[List[int]]",
  "`nums` may contain duplicates. Return every distinct subset, including the empty one, in any order.", "1 <= len(nums) <= 10",
  [(([1, 2, 2],), [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]), (([0],), [[], [0]]), (([3, 3, 3],), [[], [3], [3, 3], [3, 3, 3]]), (([2, 1, 2],), [[], [1], [1, 2], [1, 2, 2], [2], [2, 2]])],
  "nums.sort()\nreturn [list(t) for t in {c for r in range(len(nums) + 1) for c in combinations(nums, r)}]", cmp="unordered_deep")

A("permutations-ii", "permuteUnique(nums: List[int]) -> List[List[int]]",
  "`nums` may contain duplicates. Return every distinct ordering of its values, in any order.", "1 <= len(nums) <= 8",
  [(([1, 1, 2],), [[1, 1, 2], [1, 2, 1], [2, 1, 1]]), (([1, 2],), [[1, 2], [2, 1]]), (([5, 5],), [[5, 5]]), (([7],), [[7]])],
  "return [list(p) for p in set(permutations(nums))]", cmp="unordered")

A("generate-parentheses", "generateParenthesis(n: int) -> List[str]",
  "Return every correctly nested string that uses exactly `n` pairs of parentheses, in any order.", "1 <= n <= 8",
  [((3,), ["((()))", "(()())", "(())()", "()(())", "()()()"]), ((1,), ["()"]), ((2,), ["(())", "()()"])],
  "return [''] if n == 0 else [f'({a}){b}' for i in range(n) for a in self.generateParenthesis(i) for b in self.generateParenthesis(n - 1 - i)]", cmp="unordered")

BOARD = [list("ABCE"), list("SFCS"), list("ADEE")]
A("word-search", "exist(board: List[List[str]], word: str) -> bool",
  "Return `True` if `word` can be spelled on the letter grid by moving up, down, left or right from cell to cell, without using any cell twice.", "1 <= rows, cols <= 6; 1 <= len(word) <= 15",
  [((BOARD, "ABCCED"), True), ((BOARD, "SEE"), True), ((BOARD, "ABCB"), False), (([["a"]], "a"), True), (([["a", "b"]], "ba"), True), (([["a", "a"]], "aaa"), False)], """def go(r, c, i):
    if i == len(word): return True
    if not (0 <= r < len(board) and 0 <= c < len(board[0])) or board[r][c] != word[i]: return False
    board[r][c] = '#'
    ok = go(r+1, c, i+1) or go(r-1, c, i+1) or go(r, c+1, i+1) or go(r, c-1, i+1)
    board[r][c] = word[i]
    return ok
return any(go(r, c, 0) for r in range(len(board)) for c in range(len(board[0])))""")

A("palindrome-partitioning", "partition(s: str) -> List[List[str]]",
  "Return every way to cut `s` into pieces that are all palindromes. The pieces stay in order; the list of ways can be in any order.", "1 <= len(s) <= 16; lowercase English letters",
  [(("aab",), [["a", "a", "b"], ["aa", "b"]]), (("a",), [["a"]]), (("aba",), [["a", "b", "a"], ["aba"]]), (("abc",), [["a", "b", "c"]])],
  "return [[s[:i]] + p for i in range(1, len(s) + 1) if s[:i] == s[:i][::-1] for p in self.partition(s[i:])] if s else [[]]", cmp="unordered")

A("letter-combinations-of-a-phone-number", "letterCombinations(digits: str) -> List[str]", """
On a phone keypad, `2` is abc, `3` is def, `4` is ghi, `5` is jkl, `6` is mno, `7` is pqrs, `8` is tuv and `9` is wxyz.

Return every string of letters that `digits` could stand for, in any order. For an empty string, return an empty list.""", "0 <= len(digits) <= 4; digits from 2 to 9",
  [(("23",), ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]), (("",), []), (("2",), ["a", "b", "c"]), (("9",), ["w", "x", "y", "z"])],
  "k = dict(zip('23456789', 'abc def ghi jkl mno pqrs tuv wxyz'.split()))\nreturn [''.join(p) for p in product(*(k[d] for d in digits))] if digits else []", cmp="unordered")

A("matchsticks-to-square", "makesquare(matchsticks: List[int]) -> bool",
  "Return `True` if you can form a square using every matchstick exactly once. You can join sticks end to end but can't break them.", "1 <= len(matchsticks) <= 15",
  [(([1, 1, 2, 2, 2],), True), (([3, 3, 3, 3, 4],), False), (([1, 1, 1, 1],), True), (([5],), False), (([5, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3],), True)], """m = sorted(matchsticks, reverse=True); side, rem = divmod(sum(m), 4); s = [0] * 4
def go(i):
    if i == len(m): return True
    for j in range(4):
        if s[j] + m[i] <= side and s[j] not in s[:j]:
            s[j] += m[i]
            if go(i + 1): return True
            s[j] -= m[i]
    return False
return not rem and go(0)""")

A("partition-to-k-equal-sum-subsets", "canPartitionKSubsets(nums: List[int], k: int) -> bool",
  "Return `True` if every element of `nums` can be placed into one of `k` non-empty groups so that all the groups have the same sum.", "1 <= k <= len(nums) <= 16; nums[i] >= 1",
  [(([4, 3, 2, 3, 5, 2, 1], 4), True), (([1, 2, 3, 4], 3), False), (([5], 1), True), (([2, 2, 2, 2, 3, 4, 5], 4), False), (([1, 1, 1, 1], 2), True)], """m = sorted(nums, reverse=True); side, rem = divmod(sum(m), k); s = [0] * k
def go(i):
    if i == len(m): return True
    for j in range(k):
        if s[j] + m[i] <= side and s[j] not in s[:j]:
            s[j] += m[i]
            if go(i + 1): return True
            s[j] -= m[i]
    return False
return not rem and go(0)""")

QUEENS = """out = []
def go(q):
    r = len(q)
    if r == n: out.append(q); return
    for c in range(n):
        if all(c != d and abs(c - d) != r - i for i, d in enumerate(q)): go(q + [c])
go([])
"""
A("n-queens", "solveNQueens(n: int) -> List[List[str]]", """
Place `n` queens on an `n x n` chessboard so that no two share a row, column or diagonal. Return every solution, in any order.

Write each solution as a list of rows, with `Q` for a queen and `.` for an empty square.""", "1 <= n <= 9",
  [((4,), [[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]]), ((1,), [["Q"]]), ((2,), []), ((3,), [])],
  QUEENS + "return [['.' * c + 'Q' + '.' * (n - c - 1) for c in q] for q in out]", cmp="unordered")

A("n-queens-ii", "totalNQueens(n: int) -> int",
  "Return the number of ways to place `n` queens on an `n x n` chessboard so that no two share a row, column or diagonal.", "1 <= n <= 9",
  [((4,), 2), ((1,), 1), ((3,), 0), ((6,), 4), ((8,), 92)], QUEENS + "return len(out)")

A("word-break-ii", "wordBreak(s: str, wordDict: List[str]) -> List[str]",
  "Return every sentence you can make by adding spaces to `s` so that each word is in `wordDict`. Words can be reused, and sentences can be in any order.", "1 <= len(s) <= 20; 1 <= len(wordDict) <= 1,000",
  [(("catsanddog", ["cat", "cats", "and", "sand", "dog"]), ["cats and dog", "cat sand dog"]), (("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"]), ["pine apple pen apple", "pineapple pen apple", "pine applepen apple"]),
   (("catsandog", ["cats", "dog", "sand", "and", "cat"]), []), (("aa", ["a", "aa"]), ["a a", "aa"])],
  "def go(t): return [[]] if not t else [[w] + p for w in wordDict if t.startswith(w) for p in go(t[len(w):])]\nreturn [' '.join(p) for p in go(s)]", cmp="unordered")

# ---------------------------------------------------------------- Heap / Priority Queue
C("kth-largest-element-in-a-stream", "KthLargest", ["__init__(k: int, nums: List[int])", "add(val: int) -> int"], """
Keep track of the `k`th largest value while numbers keep arriving. You start with the values in `nums`.

`add(val)` adds a number and returns the `k`th largest so far. Duplicates count separately. There are always at least `k` values when `add` returns.""", "1 <= k <= 10,000; at most 10,000 calls",
  ["KthLargest(3, [4, 5, 8, 2]); add(3)->4; add(5)->5; add(10)->5; add(9)->8; add(4)->8", "KthLargest(1, []); add(-3)->-3; add(-2)->-2; add(-4)->-2", "KthLargest(4, [7, 7, 7, 7, 8, 3]); add(2)->7; add(10)->7; add(9)->7; add(9)->8"],
  """class KthLargest:
    def __init__(self, k, nums): self.k, self.h = k, nlargest(k, nums); heapify(self.h)
    def add(self, v):
        heappush(self.h, v)
        if len(self.h) > self.k: heappop(self.h)
        return self.h[0]""")

A("last-stone-weight", "lastStoneWeight(stones: List[int]) -> int", """
Keep smashing the two heaviest stones together. If they weigh the same, both are destroyed. Otherwise, the lighter one is destroyed and the heavier one loses the lighter one's weight.

Return the weight of the last stone, or `0` if none is left.""", "1 <= len(stones) <= 30",
  [(([2, 7, 4, 1, 8, 1],), 1), (([1],), 1), (([3, 3],), 0), (([10, 4, 2, 10],), 2)],
  "while len(stones) > 1: stones.sort(); a = stones.pop(); stones.append(a - stones.pop())\nreturn stones[0]")

A("task-scheduler", "leastInterval(tasks: List[str], n: int) -> int",
  "Each task is a letter and takes one unit of time. Two tasks with the same letter need at least `n` units between them, and the CPU can sit idle. You choose the order. Return the least time needed to finish everything.", "1 <= len(tasks) <= 10,000; 0 <= n <= 100",
  [((["A", "A", "A", "B", "B", "B"], 2), 8), ((["A", "C", "A", "B", "D", "B"], 1), 6), ((["A", "A", "A", "B", "B", "B"], 3), 10), ((["A", "A"], 0), 2), ((["A"], 50), 1)],
  "c = Counter(tasks).values(); m = max(c)\nreturn max(len(tasks), (m - 1) * (n + 1) + sum(v == m for v in c))")

C("design-twitter", "Twitter", ["__init__()", "postTweet(userId: int, tweetId: int) -> None", "getNewsFeed(userId: int) -> List[int]", "follow(followerId: int, followeeId: int) -> None", "unfollow(followerId: int, followeeId: int) -> None"], """
Design a tiny Twitter.

- `postTweet(userId, tweetId)` posts a tweet.
- `getNewsFeed(userId)` returns the ids of the 10 most recent tweets by the user and the people they follow, newest first.
- `follow(followerId, followeeId)` and `unfollow(followerId, followeeId)` start and stop following someone.""", "at most 30,000 calls; tweet ids are unique",
  ["Twitter(); postTweet(1, 5); getNewsFeed(1)->[5]; follow(1, 2); postTweet(2, 6); getNewsFeed(1)->[6, 5]; unfollow(1, 2); getNewsFeed(1)->[5]", "Twitter(); getNewsFeed(9)->[]; unfollow(1, 2); postTweet(2, 1); getNewsFeed(1)->[]",
   "Twitter(); postTweet(1, 1); postTweet(1, 2); postTweet(1, 3); postTweet(1, 4); postTweet(1, 5); postTweet(1, 6); postTweet(1, 7); postTweet(1, 8); postTweet(1, 9); postTweet(1, 10); postTweet(1, 11); getNewsFeed(1)->[11, 10, 9, 8, 7, 6, 5, 4, 3, 2]; follow(2, 1); follow(2, 1); getNewsFeed(2)->[11, 10, 9, 8, 7, 6, 5, 4, 3, 2]"],
  """class Twitter:
    def __init__(self): self.t, self.f = [], defaultdict(set)
    def postTweet(self, u, t): self.t.append((u, t))
    def getNewsFeed(self, u): return [t for a, t in reversed(self.t) if a == u or a in self.f[u]][:10]
    def follow(self, a, b): self.f[a].add(b)
    def unfollow(self, a, b): self.f[a].discard(b)""")

A("single-threaded-cpu", "getOrder(tasks: List[List[int]]) -> List[int]", """
Task `i` is `[enqueueTime, processingTime]`: it becomes available at the first time and takes the second to run. The CPU runs one task at a time without interruption.

Whenever it's free, it picks the available task with the shortest processing time, or the smallest index if there's a tie. If nothing is available, it waits. Return the order in which the tasks run, as indices.""", "1 <= len(tasks) <= 100,000",
  [(([[1, 2], [2, 4], [3, 2], [4, 1]],), [0, 2, 3, 1]), (([[7, 10], [7, 12], [7, 5], [7, 4], [7, 2]],), [4, 3, 2, 0, 1]), (([[5, 1]],), [0]), (([[100, 1], [1, 1]],), [1, 0]), (([[1, 3], [1, 3]],), [0, 1])], """q = deque(sorted((a, p, i) for i, (a, p) in enumerate(tasks))); h, t, out = [], 0, []
while q or h:
    if not h: t = max(t, q[0][0])
    while q and q[0][0] <= t: _, p, i = q.popleft(); heappush(h, (p, i))
    p, i = heappop(h); t += p; out.append(i)
return out""")

A("reorganize-string", "reorganizeString(s: str) -> str",
  "Rearrange the letters of `s` so that no two neighbours are the same, and return any such arrangement. Return `\"\"` if it can't be done.", "1 <= len(s) <= 500; lowercase English letters",
  [(("aab",), "aba"), (("aaab",), ""), (("a",), "a"), (("vvvlo",), "vlvov"), (("aabbcc",), "abcabc"), (("zz",), "")], """a = [c for c, n in Counter(s).most_common() for _ in range(n)]
out = [''] * len(a); out[::2] = a[:(len(a)+1)//2]; out[1::2] = a[(len(a)+1)//2:]
return '' if any(x == y for x, y in zip(out, out[1:])) else ''.join(out)""", cmp="reorganize")

A("longest-happy-string", "longestDiverseString(a: int, b: int, c: int) -> str",
  "Build the longest string you can from at most `a` letters `a`, `b` letters `b` and `c` letters `c`, without ever repeating a letter three times in a row. If several are equally long, return any of them.", "0 <= a, b, c <= 100; a + b + c > 0",
  [((1, 1, 7), "ccaccbcc"), ((7, 1, 0), "aabaa"), ((1, 0, 0), "a"), ((0, 5, 0), "bb"), ((2, 2, 2), "abcabc")], """n, out = {'a': a, 'b': b, 'c': c}, ''
while True:
    for ch in sorted(n, key=n.get, reverse=True):
        if n[ch] and out[-2:] != ch * 2: out += ch; n[ch] -= 1; break
    else: return out""", cmp="happy")

A("car-pooling", "carPooling(trips: List[List[int]], capacity: int) -> bool",
  "A car with `capacity` empty seats drives in one direction only. Each trip `[passengers, from, to]` picks people up at `from` and drops them off at `to`. Return `True` if the car can complete every trip. People getting out free their seats before others get in at the same stop.",
  "1 <= len(trips) <= 1,000; 0 <= from < to <= 1,000",
  [(([[2, 1, 5], [3, 3, 7]], 4), False), (([[2, 1, 5], [3, 3, 7]], 5), True), (([[2, 1, 5], [3, 5, 7]], 3), True), (([[9, 0, 1]], 8), False)],
  "d = [0] * 1001\nfor p, a, b in trips: d[a] += p; d[b] -= p\nreturn max(accumulate(d)) <= capacity")

C("find-median-from-data-stream", "MedianFinder", ["__init__()", "addNum(num: int) -> None", "findMedian() -> float"], """
Keep track of the median while numbers keep arriving. With an even count, the median is the average of the middle two values.

- `addNum(num)` adds a number.
- `findMedian()` returns the current median. There's always at least one number by then.""", "at most 50,000 calls",
  ["MedianFinder(); addNum(1); addNum(2); findMedian()->1.5; addNum(3); findMedian()->2.0", "MedianFinder(); addNum(-1); findMedian()->-1.0; addNum(-2); findMedian()->-1.5; addNum(-3); findMedian()->-2.0", "MedianFinder(); addNum(5); addNum(5); addNum(1); addNum(9); findMedian()->5.0; addNum(9); addNum(10); findMedian()->7.0"],
  """class MedianFinder:
    def __init__(self): self.a = []
    def addNum(self, n): insort(self.a, n)
    def findMedian(self): n = len(self.a); return (self.a[n//2] + self.a[(n-1)//2]) / 2""")

A("ipo", "findMaximizedCapital(k: int, w: int, profits: List[int], capital: List[int]) -> int",
  "You start with `w` money and can finish at most `k` different projects. Project `i` needs at least `capital[i]` money to start, and finishing it adds `profits[i]` to what you have; the starting money isn't spent. Return the most money you can end up with.", "1 <= k <= 100,000; 1 <= len(profits) <= 100,000",
  [((2, 0, [1, 2, 3], [0, 1, 1]), 4), ((3, 0, [1, 2, 3], [0, 1, 2]), 6), ((1, 0, [5], [1]), 0), ((5, 1, [4, 4], [0, 9]), 5)], """p, h, i = sorted(zip(capital, profits)), [], 0
for _ in range(k):
    while i < len(p) and p[i][0] <= w: heappush(h, -p[i][1]); i += 1
    if not h: break
    w -= heappop(h)
return w""")
