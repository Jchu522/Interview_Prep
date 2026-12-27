"""1-D and 2-D Dynamic Programming, Greedy. Contains solutions."""
from problem_format import A

# ---------------------------------------------------------------- 1-D Dynamic Programming
A("min-cost-climbing-stairs", "minCostClimbingStairs(cost: List[int]) -> int",
  "`cost[i]` is what you pay to step off stair `i`, after which you can climb one or two stairs. You can start on stair `0` or stair `1`. Return the least you can pay to get past the last stair.", "2 <= len(cost) <= 1,000",
  [(([10, 15, 20],), 15), (([1, 100, 1, 1, 1, 100, 1, 1, 100, 1],), 6), (([5, 3],), 3), (([0, 0, 7],), 0)], "a = b = 0\nfor c in cost: a, b = b, min(a, b) + c\nreturn min(a, b)")

A("n-th-tribonacci-number", "tribonacci(n: int) -> int",
  "The Tribonacci sequence starts `0, 1, 1`, and every later number is the sum of the three before it. Return number `n`, counting from 0.", "0 <= n <= 37",
  [((4,), 4), ((25,), 1389537), ((0,), 0), ((2,), 1), ((37,), 2082876103)], "a, b, c = 0, 1, 1\nfor _ in range(n): a, b, c = b, c, a + b + c\nreturn a")

A("house-robber-ii", "rob(nums: List[int]) -> int",
  "Houses stand in a circle, so the first and last are neighbours, and `nums[i]` is the money in house `i`. You can't take from two neighbouring houses. Return the most money you can collect.", "1 <= len(nums) <= 100",
  [(([2, 3, 2],), 3), (([1, 2, 3, 1],), 4), (([1, 2, 3],), 3), (([5],), 5), (([4, 9],), 9)],
  "def go(ns):\n    a = b = 0\n    for n in ns: a, b = b, max(b, a + n)\n    return b\nreturn max(nums[0], go(nums[1:]), go(nums[:-1]))")

A("longest-palindromic-substring", "longestPalindrome(s: str) -> str",
  "Return the longest contiguous part of `s` that reads the same forwards and backwards. If several are equally long, return any of them.", "1 <= len(s) <= 1,000",
  [(("babad",), "bab"), (("cbbd",), "bb"), (("a",), "a"), (("ac",), "a"), (("forgeeksskeegfor",), "geeksskeeg"), (("a" * 1000,), "a" * 1000)],
  "best = ''\nfor i in range(len(s)):\n    for l, r in ((i, i), (i, i + 1)):\n        while l >= 0 and r < len(s) and s[l] == s[r]: l -= 1; r += 1\n        best = max(best, s[l+1:r], key=len)\nreturn best", cmp="palindrome")

A("palindromic-substrings", "countSubstrings(s: str) -> int",
  "Return how many contiguous parts of `s` are palindromes. Parts at different positions count separately, even if they're the same text.", "1 <= len(s) <= 1,000",
  [(("abc",), 3), (("aaa",), 6), (("a",), 1), (("abba",), 6), (("a" * 1000,), 500500)],
  "n = 0\nfor i in range(len(s)):\n    for l, r in ((i, i), (i, i + 1)):\n        while l >= 0 and r < len(s) and s[l] == s[r]: l -= 1; r += 1; n += 1\nreturn n")

A("decode-ways", "numDecodings(s: str) -> int",
  "Letters are coded as numbers: `A` is `1`, `B` is `2`, up to `Z` is `26`. Return how many ways the digit string `s` can be decoded into letters. A code can't start with `0`, so `06` isn't valid.", "1 <= len(s) <= 100",
  [(("12",), 2), (("226",), 3), (("06",), 0), (("10",), 1), (("27",), 1), (("100",), 0), (("1" * 40,), 165580141)],
  "a, b = 0, 1\nfor i, c in enumerate(s): a, b = b, (b if c != '0' else 0) + (a if i and '10' <= s[i-1:i+1] <= '26' else 0)\nreturn b")

A("maximum-product-subarray", "maxProduct(nums: List[int]) -> int",
  "Return the largest product of any non-empty contiguous part of `nums`.", "1 <= len(nums) <= 20,000",
  [(([2, 3, -2, 4],), 6), (([-2, 0, -1],), 0), (([-2, 3, -4],), 24), (([-3],), -3), (([0, 2],), 2), (([-1, -2, -3],), 6)],
  "best = lo = hi = nums[0]\nfor n in nums[1:]: c = (n, lo * n, hi * n); lo, hi = min(c), max(c); best = max(best, hi)\nreturn best")

A("word-break", "wordBreak(s: str, wordDict: List[str]) -> bool",
  "Return `True` if `s` can be cut into words that are all in `wordDict`. Words can be reused.", "1 <= len(s) <= 300; 1 <= len(wordDict) <= 1,000",
  [(("leetcode", ["leet", "code"]), True), (("applepenapple", ["apple", "pen"]), True), (("catsandog", ["cats", "dog", "sand", "and", "cat"]), False), (("a", ["b"]), False), (("a" * 200 + "b", ["a", "aa", "aaa", "aaaa"]), False)],
  "d = [True]\nfor i in range(1, len(s) + 1): d.append(any(len(w) <= i and d[i-len(w)] and s[i-len(w):i] == w for w in wordDict))\nreturn d[-1]")

A("partition-equal-subset-sum", "canPartition(nums: List[int]) -> bool",
  "Return `True` if the elements of `nums` can be split into two groups with the same sum.", "1 <= len(nums) <= 200; 1 <= nums[i] <= 100",
  [(([1, 5, 11, 5],), True), (([1, 2, 3, 5],), False), (([1],), False), (([2, 2],), True), (([100] * 199 + [1],), False)], "s = sum(nums); b = 1\nfor n in nums: b |= b << n\nreturn s % 2 == 0 and bool(b >> s // 2 & 1)")

A("combination-sum-iv", "combinationSum4(nums: List[int], target: int) -> int",
  "`nums` holds distinct positive integers that can be reused. Return how many ordered lists of them add up to `target`. The same numbers in a different order count as a different list.", "1 <= len(nums) <= 200; 1 <= target <= 1,000",
  [(([1, 2, 3], 4), 7), (([9], 3), 0), (([1], 5), 1), (([2, 4], 8), 5), (([1, 2], 30), 1346269)], "d = [1]\nfor t in range(1, target + 1): d.append(sum(d[t-n] for n in nums if n <= t))\nreturn d[-1]")

A("perfect-squares", "numSquares(n: int) -> int",
  "Return the fewest square numbers (`1, 4, 9, 16...`) that add up to `n`. You can use the same square more than once.", "1 <= n <= 10,000",
  [((12,), 3), ((13,), 2), ((1,), 1), ((7,), 4), ((9801,), 1)], "cur, k = {0}, 0\nsq = [i * i for i in range(1, 101)]\nwhile n not in cur: cur = {a + b for a in cur for b in sq if a + b <= n}; k += 1\nreturn k")

A("integer-break", "integerBreak(n: int) -> int",
  "Write `n` as a sum of at least two positive integers so that their product is as large as possible. Return that product.", "2 <= n <= 58",
  [((2,), 1), ((10,), 36), ((3,), 2), ((4,), 4), ((58,), 1549681956)], "d = [0, 1]\nfor i in range(2, n + 1): d.append(max(max(j, d[j]) * (i - j) for j in range(1, i)))\nreturn d[n]")

A("stone-game-iii", "stoneGameIII(stoneValue: List[int]) -> str",
  "Alice and Bob take turns, with Alice first, taking 1, 2 or 3 stones from the front of the row. Each stone adds its value, which may be negative, to that player's score. The higher score wins, and both play perfectly. Return `\"Alice\"`, `\"Bob\"` or `\"Tie\"`.", "1 <= len(stoneValue) <= 50,000",
  [(([1, 2, 3, 7],), "Bob"), (([1, 2, 3, -9],), "Alice"), (([1, 2, 3, 6],), "Tie"), (([-1],), "Bob"), (([5] * 3,), "Alice")],
  "v = stoneValue; n = len(v); d = [0] * (n + 3)\nfor i in range(n - 1, -1, -1): d[i] = max(sum(v[i:i+k]) - d[i+k] for k in (1, 2, 3) if i + k <= n)\nreturn 'Alice' if d[0] > 0 else 'Bob' if d[0] < 0 else 'Tie'")

# ---------------------------------------------------------------- 2-D Dynamic Programming
A("unique-paths", "uniquePaths(m: int, n: int) -> int",
  "A robot starts in the top-left cell of a grid with `m` rows and `n` columns. It can only move right or down. Return how many different routes lead to the bottom-right cell.", "1 <= m, n <= 100",
  [((3, 7), 28), ((3, 2), 3), ((1, 1), 1), ((1, 9), 1), ((17, 18), 1166803110)], "return comb(m + n - 2, m - 1)")

A("unique-paths-ii", "uniquePathsWithObstacles(obstacleGrid: List[List[int]]) -> int",
  "A robot moves from the top-left to the bottom-right cell of a grid, going only right or down. Cells marked `1` are blocked and cells marked `0` are open. Return how many different routes there are.", "1 <= rows, cols <= 100",
  [(([[0, 0, 0], [0, 1, 0], [0, 0, 0]],), 2), (([[0, 1], [0, 0]],), 1), (([[1]],), 0), (([[0]],), 1), (([[0, 0], [0, 1]],), 0)],
  "d = [1] + [0] * len(obstacleGrid[0])\nd = [0, 1] + [0] * (len(obstacleGrid[0]) - 1)\nfor row in obstacleGrid:\n    for c, v in enumerate(row, 1): d[c] = 0 if v else d[c] + (d[c-1] if c > 1 else 0)\nreturn d[-1]")

A("minimum-path-sum", "minPathSum(grid: List[List[int]]) -> int",
  "Move from the top-left to the bottom-right cell of `grid`, going only right or down. Return the smallest possible sum of the cells you visit, including both ends. No value is negative.", "1 <= rows, cols <= 200",
  [(([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), 7), (([[1, 2, 3], [4, 5, 6]],), 12), (([[5]],), 5), (([[1, 2], [1, 1]],), 3), (([[1] * 60] * 60,), 119)],
  "d = [0] + [inf] * (len(grid[0]) - 1)\nfor row in grid:\n    for c, v in enumerate(row): d[c] = v + min(d[c], d[c-1] if c else inf)\nreturn d[-1]")

A("longest-common-subsequence", "longestCommonSubsequence(text1: str, text2: str) -> int",
  "A subsequence keeps characters in their original order but can skip some. Return the length of the longest subsequence that `text1` and `text2` share, or `0` if they share nothing.", "1 <= len(text1), len(text2) <= 1,000",
  [(("abcde", "ace"), 3), (("abc", "abc"), 3), (("abc", "def"), 0), (("bl", "yby"), 1), (("ab" * 200, "ba" * 200), 399)],
  "d = [0] * (len(text2) + 1)\nfor a in text1:\n    e = [0]\n    for j, b in enumerate(text2): e.append(d[j] + 1 if a == b else max(d[j+1], e[j]))\n    d = e\nreturn d[-1]")

A("last-stone-weight-ii", "lastStoneWeightII(stones: List[int]) -> int", """
Each turn, pick any two stones and smash them together. If they weigh the same, both are destroyed. Otherwise, the lighter one is destroyed and the heavier one loses the lighter one's weight.

Return the smallest possible weight of the last stone, or `0` if none is left.""", "1 <= len(stones) <= 30; 1 <= stones[i] <= 100",
  [(([2, 7, 4, 1, 8, 1],), 1), (([31, 26, 33, 21, 40],), 5), (([1],), 1), (([3, 3],), 0)], "s = {0}\nfor x in stones: s = {abs(a - x) for a in s} | {a + x for a in s}\nreturn min(s)")

A("best-time-to-buy-and-sell-stock-with-cooldown", "maxProfit(prices: List[int]) -> int",
  "`prices[i]` is a stock's price on day `i`. You can trade as often as you like but hold only one share at a time, and you can't buy on the day right after you sell. Return the largest total profit.", "1 <= len(prices) <= 5,000",
  [(([1, 2, 3, 0, 2],), 3), (([1],), 0), (([5, 4, 3],), 0), (([1, 4, 2, 7],), 6), (([1, 2, 4],), 3)],
  "hold, sold, rest = -inf, -inf, 0\nfor p in prices: hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)\nreturn max(sold, rest)")

A("coin-change-ii", "change(amount: int, coins: List[int]) -> int",
  "You have an unlimited supply of each coin in `coins`. Return how many different combinations add up to `amount`. Order doesn't matter, so `1 + 2` and `2 + 1` are the same.", "1 <= len(coins) <= 300; 0 <= amount <= 5,000",
  [((5, [1, 2, 5]), 4), ((3, [2]), 0), ((10, [10]), 1), ((0, [7]), 1), ((100, [1, 2]), 51)], "d = [1] + [0] * amount\nfor c in coins:\n    for a in range(c, amount + 1): d[a] += d[a-c]\nreturn d[-1]")

A("target-sum", "findTargetSumWays(nums: List[int], target: int) -> int",
  "Put a `+` or a `-` in front of every number in `nums`. Return how many ways of doing this add up to `target`.", "1 <= len(nums) <= 20; 0 <= nums[i] <= 1,000",
  [(([1, 1, 1, 1, 1], 3), 5), (([1], 1), 1), (([1], 2), 0), (([0, 0], 0), 4), (([1] * 20, 0), 184756)],
  "d = Counter([0])\nfor n in nums:\n    e = Counter()\n    for s, k in d.items(): e[s + n] += k; e[s - n] += k\n    d = e\nreturn d[target]")

A("interleaving-string", "isInterleave(s1: str, s2: str, s3: str) -> bool",
  "Return `True` if `s3` can be made by mixing together `s1` and `s2`, using every character and keeping each string's own characters in order.", "0 <= len(s1), len(s2) <= 100",
  [(("aabcc", "dbbca", "aadbbcbcac"), True), (("aabcc", "dbbca", "aadbbbaccc"), False), (("", "", ""), True), (("a", "", "b"), False), (("a", "b", "abc"), False), (("a" * 40, "a" * 40, "a" * 79 + "b"), False)],
  "if len(s1) + len(s2) != len(s3): return False\ncur = {0}\nfor k, c in enumerate(s3): cur = {i + 1 for i in cur if i < len(s1) and s1[i] == c} | {i for i in cur if k - i < len(s2) and s2[k-i] == c}\nreturn bool(cur)")

A("stone-game", "stoneGame(piles: List[int]) -> bool",
  "Alice and Bob take turns, with Alice first, taking the whole pile at either end of the row. There's an even number of piles and an odd total number of stones. Both play perfectly. Return `True` if Alice ends up with more stones.", "2 <= len(piles) <= 500; len(piles) is even",
  [(([5, 3, 4, 5],), True), (([3, 7, 2, 3],), True), (([1, 2],), True)], "return True")

A("stone-game-ii", "stoneGameII(piles: List[int]) -> int", """
Alice and Bob take turns, with Alice first, taking piles from the front of the row. `M` starts at 1. On each turn, a player takes the first `X` piles, where `1 <= X <= 2M`, and then `M` becomes the larger of `M` and `X`.

Both play perfectly. Return the most stones Alice can get.""", "1 <= len(piles) <= 100",
  [(([2, 7, 9, 4, 4],), 10), (([1, 2, 3, 4, 5, 100],), 104), (([5],), 5), (([3, 4],), 7), (([1] * 60,), 30)],
  "n = len(piles); suf = list(accumulate(piles[::-1]))[::-1] + [0]\n@cache\ndef go(i, m): return suf[i] if i + 2 * m >= n else suf[i] - min(go(i + x, max(m, x)) for x in range(1, 2 * m + 1))\nreturn go(0, 1)")

A("longest-increasing-path-in-a-matrix", "longestIncreasingPath(matrix: List[List[int]]) -> int",
  "Return the length of the longest path through `matrix` whose values strictly increase, moving up, down, left or right.", "1 <= rows, cols <= 200",
  [(([[9, 9, 4], [6, 6, 8], [2, 1, 1]],), 4), (([[3, 4, 5], [3, 2, 6], [2, 2, 1]],), 4), (([[1]],), 1), (([[1, 1]],), 1), (([[r + c for c in range(40)] for r in range(40)],), 79)], """R, C = len(matrix), len(matrix[0])
@cache
def go(r, c): return 1 + max((go(a, b) for a, b in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)) if 0 <= a < R and 0 <= b < C and matrix[a][b] > matrix[r][c]), default=0)
return max(go(r, c) for r in range(R) for c in range(C))""")

A("distinct-subsequences", "numDistinct(s: str, t: str) -> int",
  "Return how many different ways you can delete characters from `s` (or none) so that `t` is left. Two ways differ if they keep different positions.", "1 <= len(s), len(t) <= 1,000",
  [(("rabbbit", "rabbit"), 3), (("babgbag", "bag"), 5), (("a", "b"), 0), (("aaa", "a"), 3), (("a" * 30, "a" * 15), 155117520)],
  "d = [1] + [0] * len(t)\nfor c in s:\n    for j in range(len(t), 0, -1):\n        if t[j-1] == c: d[j] += d[j-1]\nreturn d[-1]")

A("edit-distance", "minDistance(word1: str, word2: str) -> int",
  "Return the fewest single-character edits needed to turn `word1` into `word2`. An edit inserts, deletes or replaces one character.", "0 <= len(word1), len(word2) <= 500",
  [(("horse", "ros"), 3), (("intention", "execution"), 5), (("", "abc"), 3), (("same", "same"), 0), (("a" * 100, "b" * 100), 100)],
  "d = list(range(len(word2) + 1))\nfor i, a in enumerate(word1, 1):\n    e = [i]\n    for j, b in enumerate(word2): e.append(min(d[j] + (a != b), d[j+1] + 1, e[j] + 1))\n    d = e\nreturn d[-1]")

A("burst-balloons", "maxCoins(nums: List[int]) -> int",
  "Bursting balloon `i` earns `left * nums[i] * right` coins, where `left` and `right` are the numbers on the balloons beside it at that moment. Past either end of the row, use `1`. Return the most coins you can earn by bursting every balloon.", "1 <= len(nums) <= 300",
  [(([3, 1, 5, 8],), 167), (([1, 5],), 10), (([4],), 4), (([2, 3, 2],), 18), (([1] * 40,), 40)],
  "a = [1] + nums + [1]\n@cache\ndef go(l, r): return max((go(l, k) + a[l] * a[k] * a[r] + go(k, r) for k in range(l + 1, r)), default=0)\nreturn go(0, len(a) - 1)")

A("regular-expression-matching", "isMatch(s: str, p: str) -> bool", """
Return `True` if the pattern `p` matches all of `s`. In the pattern:

- `.` matches any single character
- `*` means zero or more of the character just before it""", "1 <= len(s), len(p) <= 20",
  [(("aa", "a"), False), (("aa", "a*"), True), (("ab", ".*"), True), (("aab", "c*a*b"), True), (("mississippi", "mis*is*p*."), False), (("a", "ab*"), True), (("ab", ".*c"), False)],
  "return re.fullmatch(p, s) is not None")

# ---------------------------------------------------------------- Greedy
A("lemonade-change", "lemonadeChange(bills: List[int]) -> bool",
  "Lemonade costs $5. Customers pay in the order given by `bills`, each with a $5, $10 or $20 bill, and you start with no change. Return `True` if you can give every customer the right change.", "1 <= len(bills) <= 100,000",
  [(([5, 5, 5, 10, 20],), True), (([5, 5, 10, 10, 20],), False), (([10],), False), (([5],), True), (([5, 5, 5, 20],), True)],
  "a = b = 0\nfor x in bills:\n    if x == 5: a += 1\n    elif x == 10: a -= 1; b += 1\n    elif b: a -= 1; b -= 1\n    else: a -= 3\n    if a < 0: return False\nreturn True")

A("maximum-sum-circular-subarray", "maxSubarraySumCircular(nums: List[int]) -> int",
  "`nums` is circular: after the last element comes the first. Return the largest sum of a non-empty contiguous part, which may wrap around the end but can't use an element twice.", "1 <= len(nums) <= 30,000",
  [(([1, -2, 3, -2],), 3), (([5, -3, 5],), 10), (([-3, -2, -3],), -2), (([2],), 2), (([3, -1, 2, -1],), 4)],
  "a = b = 0; hi, lo = -inf, inf\nfor n in nums: a = max(n, a + n); hi = max(hi, a); b = min(n, b + n); lo = min(lo, b)\nreturn max(hi, sum(nums) - lo) if hi > 0 else hi")

A("longest-turbulent-subarray", "maxTurbulenceSize(arr: List[int]) -> int",
  "A contiguous part of `arr` is turbulent if the comparison between neighbours keeps switching: up, down, up, or down, up, down. Return the length of the longest one. A single element counts as length 1.", "1 <= len(arr) <= 40,000",
  [(([9, 4, 2, 10, 7, 8, 8, 1, 9],), 5), (([4, 8, 12, 16],), 2), (([100],), 1), (([9, 9],), 1), (([1, 2, 1, 2],), 4)],
  "u = d = best = 1\nfor a, b in zip(arr, arr[1:]): u, d = (d + 1 if b > a else 1), (u + 1 if b < a else 1); best = max(best, u, d)\nreturn best")

A("jump-game-ii", "jump(nums: List[int]) -> int",
  "You start at index `0`, and `nums[i]` is the farthest you can jump forward from index `i`. Return the fewest jumps needed to reach the last index. It's always reachable.", "1 <= len(nums) <= 10,000",
  [(([2, 3, 1, 1, 4],), 2), (([2, 3, 0, 1, 4],), 2), (([0],), 0), (([1, 1, 1],), 2), (([1] * 10000,), 9999)],
  "j = end = far = 0\nfor i in range(len(nums) - 1):\n    far = max(far, i + nums[i])\n    if i == end: j += 1; end = far\nreturn j")

A("jump-game-vii", "canReach(s: str, minJump: int, maxJump: int) -> bool",
  "You start at index `0` of the binary string `s`, which is always `\"0\"`. From index `i` you can jump forward by at least `minJump` and at most `maxJump` places, landing only on a `\"0\"`. Return `True` if you can reach the last index.", "2 <= len(s) <= 100,000; 1 <= minJump <= maxJump < len(s)",
  [(("011010", 2, 3), True), (("01101110", 2, 3), False), (("00", 1, 1), True), (("01", 1, 1), False), (("0" * 20000 + "1", 1, 10000), False)],
  "ok, n = [True], 0\nfor i in range(1, len(s)):\n    if i >= minJump: n += ok[i-minJump]\n    if i > maxJump: n -= ok[i-maxJump-1]\n    ok.append(n > 0 and s[i] == '0')\nreturn ok[-1]")

A("gas-station", "canCompleteCircuit(gas: List[int], cost: List[int]) -> int",
  "Gas stations stand in a circle. Station `i` gives you `gas[i]` fuel, and driving on to the next one uses `cost[i]`. You start with an empty tank. Return the station you can start from to go all the way round once, or `-1` if there isn't one. If an answer exists, it's unique.", "1 <= len(gas) <= 100,000",
  [(([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]), 3), (([2, 3, 4], [3, 4, 3]), -1), (([5], [4]), 0), (([3, 1, 1], [1, 2, 2]), 0)],
  "t = s = 0\nfor i, (g, c) in enumerate(zip(gas, cost)):\n    t += g - c\n    if t < 0: t = 0; s = i + 1\nreturn s if sum(gas) >= sum(cost) else -1")

A("hand-of-straights", "isNStraightHand(hand: List[int], groupSize: int) -> bool",
  "Return `True` if the cards in `hand` can all be arranged into groups of `groupSize` cards, where each group is a run of consecutive numbers.", "1 <= groupSize <= len(hand) <= 10,000",
  [(([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), True), (([1, 2, 3, 4, 5], 4), False), (([5], 1), True), (([1, 1, 2, 2], 2), True), (([1, 2, 4], 3), False)],
  "c = Counter(hand)\nfor v in sorted(c):\n    if k := c[v]:\n        for x in range(v, v + groupSize):\n            if c[x] < k: return False\n            c[x] -= k\nreturn True")

A("dota2-senate", "predictPartyVictory(senate: str) -> str",
  "In `senate`, `R` is a Radiant senator and `D` is a Dire one. They act in order, round after round. On each turn, a senator who still has rights takes them away from one opponent for good. If only one party still has rights, it wins. Both sides play their best. Return `\"Radiant\"` or `\"Dire\"`.", "1 <= len(senate) <= 10,000",
  [(("RD",), "Radiant"), (("RDD",), "Dire"), (("R",), "Radiant"), (("DRRDRDRDRDDRDRDR",), "Radiant"), (("DDRRR",), "Dire")],
  "r, d = (deque(i for i, c in enumerate(senate) if c == x) for x in 'RD'); n = len(senate)\nwhile r and d:\n    a, b = r.popleft(), d.popleft()\n    if a < b: r.append(a + n)\n    else: d.append(b + n)\nreturn 'Radiant' if r else 'Dire'")

A("merge-triplets-to-form-target-triplet", "mergeTriplets(triplets: List[List[int]], target: List[int]) -> bool",
  "You can pick two of the `triplets` and replace one of them with the larger value at each position. For example, `[2,5,3]` and `[1,7,5]` give `[2,7,5]`. Return `True` if you can end up with `target` as one of the triplets after any number of moves.", "1 <= len(triplets) <= 100,000",
  [(([[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5]), True), (([[3, 4, 5], [4, 5, 6]], [3, 2, 5]), False), (([[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], [5, 5, 5]), True), (([[1, 1, 1]], [1, 1, 1]), True)],
  "ok = [t for t in triplets if all(a <= b for a, b in zip(t, target))]\nreturn bool(ok) and [max(c) for c in zip(*ok)] == target")

A("partition-labels", "partitionLabels(s: str) -> List[int]",
  "Cut `s` into as many pieces as possible so that no letter appears in more than one piece. Return the lengths of the pieces in order.", "1 <= len(s) <= 500; lowercase English letters",
  [(("ababcbacadefegdehijhklij",), [9, 7, 8]), (("eccbbbbdec",), [10]), (("abc",), [1, 1, 1]), (("a",), [1])],
  "last = {c: i for i, c in enumerate(s)}; out = []; a = e = 0\nfor i, c in enumerate(s):\n    e = max(e, last[c])\n    if i == e: out.append(i - a + 1); a = i + 1\nreturn out")

A("valid-parenthesis-string", "checkValidString(s: str) -> bool",
  "`s` contains `(`, `)` and `*`. Each `*` can stand for `(`, `)` or nothing. Return `True` if the brackets can be made to match up correctly.", "1 <= len(s) <= 100",
  [(("()",), True), (("(*)",), True), (("(*))",), True), (("(",), False), (("*(",), False), (("(((**",), False), ((")*",), False)],
  "lo = hi = 0\nfor c in s:\n    lo += 1 if c == '(' else -1; hi += -1 if c == ')' else 1\n    if hi < 0: return False\n    lo = max(lo, 0)\nreturn lo == 0")

A("candy", "candy(ratings: List[int]) -> int",
  "Children stand in a line, each with a rating. Every child gets at least one candy, and a child with a higher rating than a neighbour must get more candy than that neighbour. Return the fewest candies you need.", "1 <= len(ratings) <= 20,000",
  [(([1, 0, 2],), 5), (([1, 2, 2],), 4), (([5],), 1), (([1, 3, 2, 2, 1],), 7), ((list(range(20000)),), 200010000)],
  "n = len(ratings); c = [1] * n\nfor i in range(1, n):\n    if ratings[i] > ratings[i-1]: c[i] = c[i-1] + 1\nfor i in range(n - 2, -1, -1):\n    if ratings[i] > ratings[i+1]: c[i] = max(c[i], c[i+1] + 1)\nreturn sum(c)")
