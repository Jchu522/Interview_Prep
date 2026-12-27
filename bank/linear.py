"""Arrays & Hashing, Two Pointers, Sliding Window, Stack. Contains solutions."""
from problem_format import A, C

# ---------------------------------------------------------------- Arrays & Hashing
A("concatenation-of-array", "getConcatenation(nums: List[int]) -> List[int]",
  "Return a list made of `nums` followed by `nums` again.", "1 <= len(nums) <= 1,000",
  [(([1, 2, 1],), [1, 2, 1, 1, 2, 1]), (([1, 3, 2, 1],), [1, 3, 2, 1, 1, 3, 2, 1]), (([7],), [7, 7])],
  "return nums + nums")

A("longest-common-prefix", "longestCommonPrefix(strs: List[str]) -> str",
  "Return the longest string that every string in `strs` starts with. Return `\"\"` if they share no prefix.",
  "1 <= len(strs) <= 200; 0 <= len(strs[i]) <= 200",
  [((["flower", "flow", "flight"],), "fl"), ((["dog", "racecar", "car"],), ""), ((["alone"],), "alone"),
   ((["ab", "a"],), "a"), ((["", "b"],), ""), ((["same", "same"],), "same")],
  "a, b = min(strs), max(strs)\ni = 0\nwhile i < len(a) and a[i] == b[i]: i += 1\nreturn a[:i]")

A("remove-element", "removeElement(nums: List[int], val: int) -> int", """
Remove every copy of `val` from `nums` in place. Move the values you keep to the front of `nums`, in any order, and return how many there are.

The tests look at the first `k` elements of `nums`, where `k` is the number you return.""",
  "0 <= len(nums) <= 100",
  [(([3, 2, 2, 3], 3), [2, 2]), (([0, 1, 2, 2, 3, 0, 4, 2], 2), [0, 1, 3, 0, 4]), (([], 1), []), (([1, 1], 1), []),
   (([4, 5], 6), [4, 5])],
  "k = 0\nfor n in nums:\n    if n != val: nums[k] = n; k += 1\nreturn k", cmp="unordered", adapter="prefix")

A("majority-element", "majorityElement(nums: List[int]) -> int", """
One value fills more than half of `nums`. Return it.

**Follow-up:** can you do it in `O(n)` time and `O(1)` extra space?""", "1 <= len(nums) <= 50,000",
  [(([3, 2, 3],), 3), (([2, 2, 1, 1, 1, 2, 2],), 2), (([5],), 5), (([-1, -1, 4],), -1), (([1, 2] * 10000 + [1],), 1)],
  "c = 0\nfor n in nums:\n    if not c: m = n\n    c += 1 if n == m else -1\nreturn m")

C("design-hashset", "MyHashSet", ["__init__()", "add(key: int) -> None", "remove(key: int) -> None", "contains(key: int) -> bool"], """
Build a hash set for integers without using Python's `set` or `dict`.

- `add(key)` inserts the key. Adding it twice changes nothing.
- `remove(key)` deletes the key if it's there.
- `contains(key)` says whether the key is in the set.""", "0 <= key <= 1,000,000; at most 10,000 calls",
  ["MyHashSet(); add(1); add(2); contains(1)->True; contains(3)->False; add(2); contains(2)->True; remove(2); contains(2)->False",
   "MyHashSet(); remove(5); contains(5)->False; add(5); contains(5)->True",
   "MyHashSet(); add(0); add(1000000); add(1000); contains(0)->True; contains(1000000)->True; remove(0); contains(0)->False; contains(1000)->True"],
  """class MyHashSet:
    def __init__(self): self.b = [[] for _ in range(1009)]
    def add(self, k):
        if not self.contains(k): self.b[k % 1009].append(k)
    def remove(self, k):
        if self.contains(k): self.b[k % 1009].remove(k)
    def contains(self, k): return k in self.b[k % 1009]""")

C("design-hashmap", "MyHashMap", ["__init__()", "put(key: int, value: int) -> None", "get(key: int) -> int", "remove(key: int) -> None"], """
Build a hash map from integers to integers without using Python's `dict`.

- `put(key, value)` inserts the pair, or replaces the value if the key exists.
- `get(key)` returns the value, or `-1` if the key is missing.
- `remove(key)` deletes the key if it's there.""", "0 <= key, value <= 1,000,000; at most 10,000 calls",
  ["MyHashMap(); put(1, 1); put(2, 2); get(1)->1; get(3)->-1; put(2, 1); get(2)->1; remove(2); get(2)->-1",
   "MyHashMap(); remove(9); get(9)->-1; put(9, 0); get(9)->0",
   "MyHashMap(); put(0, 5); put(1000, 6); put(1000000, 7); get(0)->5; get(1000)->6; get(1000000)->7; remove(1000); get(1000)->-1; get(0)->5"],
  """class MyHashMap:
    def __init__(self): self.b = [[] for _ in range(1009)]
    def put(self, k, v): self.remove(k); self.b[k % 1009].append((k, v))
    def get(self, k): return next((v for a, v in self.b[k % 1009] if a == k), -1)
    def remove(self, k): self.b[k % 1009] = [p for p in self.b[k % 1009] if p[0] != k]""")

A("sort-an-array", "sortArray(nums: List[int]) -> List[int]", """
Sort `nums` in ascending order and return it. Write the sort yourself instead of calling a built-in one, and aim for `O(n log n)` time.""",
  "1 <= len(nums) <= 50,000",
  [(([5, 2, 3, 1],), [1, 2, 3, 5]), (([5, 1, 1, 2, 0, 0],), [0, 0, 1, 1, 2, 5]), (([1],), [1]), (([-2, 3, -5],), [-5, -2, 3]),
   ((list(range(20000, 0, -1)),), list(range(1, 20001))), (([4] * 20000,), [4] * 20000)],
  "return list(merge(self.sortArray(nums[:len(nums)//2]), self.sortArray(nums[len(nums)//2:]))) if len(nums) > 1 else nums")

A("sort-colors", "sortColors(nums: List[int]) -> None", """
`nums` contains only `0`, `1` and `2`, standing for red, white and blue. Sort it in place without using a library sort. Return nothing.

**Follow-up:** can you do it in a single pass with constant extra space?""", "1 <= len(nums) <= 300",
  [(([2, 0, 2, 1, 1, 0],), [0, 0, 1, 1, 2, 2]), (([2, 0, 1],), [0, 1, 2]), (([0],), [0]), (([1, 2, 0, 0],), [0, 0, 1, 2]), (([2, 2, 1],), [1, 2, 2])],
  "l = i = 0; r = len(nums) - 1\nwhile i <= r:\n    if nums[i] == 0: nums[i], nums[l] = nums[l], nums[i]; l += 1; i += 1\n    elif nums[i] == 2: nums[i], nums[r] = nums[r], nums[i]; r -= 1\n    else: i += 1",
  inplace=0)

A("encode-and-decode-strings", "encode(strs: List[str]) -> str", """
Write `encode`, which turns a list of strings into one string, and `decode`, which turns that string back into the original list. The strings can contain any characters, including whatever separator you choose.

The tests check that `decode(encode(strs))` equals `strs`. A new object does the decoding, so don't store anything on `self`.""",
  "0 <= len(strs) <= 200; 0 <= len(strs[i]) <= 200",
  [((["neet", "code", "love", "you"],), ["neet", "code", "love", "you"]), ((["we", "say", ":", "yes"],), ["we", "say", ":", "yes"]),
   (([""],), [""]), (([],), []), ((["4#ab", "#", "12", ",;|", "", "a b"],), ["4#ab", "#", "12", ",;|", "", "a b"]), ((["é\n", "日本"],), ["é\n", "日本"])],
  """class Solution:
    def encode(self, strs): return "".join(f"{len(s)}#{s}" for s in strs)
    def decode(self, s):
        out, i = [], 0
        while i < len(s):
            j = s.index("#", i); n = int(s[i:j]); out.append(s[j+1:j+1+n]); i = j + 1 + n
        return out""", adapter="string_codec", starter="""class Solution:

    def encode(self, strs: List[str]) -> str:


    def decode(self, s: str) -> List[str]:

""")

C("range-sum-query-2d-immutable", "NumMatrix", ["__init__(matrix: List[List[int]])", "sumRegion(row1: int, col1: int, row2: int, col2: int) -> int"], """
You're given a grid of numbers that never changes. Answer many questions of the form: what is the sum of the rectangle with top-left corner `(row1, col1)` and bottom-right corner `(row2, col2)`, both included?

Each `sumRegion` call should take `O(1)` time.""", "1 <= rows, cols <= 200; at most 10,000 calls",
  ["NumMatrix([[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]]); sumRegion(2, 1, 4, 3)->8; sumRegion(1, 1, 2, 2)->11; sumRegion(1, 2, 2, 4)->12",
   "NumMatrix([[-5]]); sumRegion(0, 0, 0, 0)->-5", "NumMatrix([[1, 2], [3, 4]]); sumRegion(0, 0, 1, 1)->10; sumRegion(1, 0, 1, 1)->7; sumRegion(0, 1, 1, 1)->6"],
  """class NumMatrix:
    def __init__(self, m):
        self.p = [[0] * (len(m[0]) + 1) for _ in range(len(m) + 1)]
        for r, row in enumerate(m):
            for c, v in enumerate(row): self.p[r+1][c+1] = v + self.p[r][c+1] + self.p[r+1][c] - self.p[r][c]
    def sumRegion(self, a, b, c, d): p = self.p; return p[c+1][d+1] - p[a][d+1] - p[c+1][b] + p[a][b]""")

SUDOKU = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]
A("valid-sudoku", "isValidSudoku(board: List[List[str]]) -> bool", """
`board` is a 9 x 9 Sudoku grid that may be partly filled, with `"."` for empty cells. Return `True` if no digit repeats in any row, any column, or any of the nine 3 x 3 boxes. The board doesn't have to be solvable.""",
  "len(board) == 9; len(board[i]) == 9",
  [(([list(r) for r in SUDOKU],), True), (([list("83..7....")] + [list(r) for r in SUDOKU[1:]],), False), (([["."] * 9] * 9,), True),
   (([list("1........"), list(".1.......")] + [["."] * 9] * 7,), False), (([list("5...5....")] + [["."] * 9] * 8,), False)],
  "seen = [x for r in range(9) for c in range(9) if (v := board[r][c]) != '.' for x in ((r, v), (v, c), (r//3, c//3, v))]\nreturn len(seen) == len(set(seen))")

A("best-time-to-buy-and-sell-stock-ii", "maxProfit(prices: List[int]) -> int", """
`prices[i]` is a stock's price on day `i`. You can buy and sell as many times as you like, but you can hold only one share at a time. Selling and buying again on the same day is fine. Return the largest total profit.""",
  "1 <= len(prices) <= 30,000",
  [(([7, 1, 5, 3, 6, 4],), 7), (([1, 2, 3, 4, 5],), 4), (([7, 6, 4, 3, 1],), 0), (([5],), 0), (([1, 9, 1, 9],), 16)],
  "return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))")

A("majority-element-ii", "majorityElement(nums: List[int]) -> List[int]", """
Return every value that fills more than a third of `nums`, in any order.

**Follow-up:** can you do it in `O(n)` time and `O(1)` extra space?""", "1 <= len(nums) <= 50,000",
  [(([3, 2, 3],), [3]), (([1],), [1]), (([1, 2],), [1, 2]), (([1, 2, 3],), []), (([2, 2, 1, 3],), [2]), (([1, 1, 1, 3, 3, 2, 2, 2],), [1, 2])],
  "return [v for v, c in Counter(nums).items() if c > len(nums) // 3]", cmp="unordered")

A("subarray-sum-equals-k", "subarraySum(nums: List[int], k: int) -> int",
  "Return how many contiguous, non-empty parts of `nums` add up to exactly `k`. Values can be negative.",
  "1 <= len(nums) <= 20,000; -1,000 <= nums[i] <= 1,000",
  [(([1, 1, 1], 2), 2), (([1, 2, 3], 3), 2), (([1, -1, 0], 0), 3), (([5], 4), 0), (([0] * 200, 0), 20100), (([1] * 20000, 20000), 1)],
  "seen, s, out = Counter([0]), 0, 0\nfor n in nums: s += n; out += seen[s - k]; seen[s] += 1\nreturn out")

A("first-missing-positive", "firstMissingPositive(nums: List[int]) -> int",
  "Return the smallest positive integer that isn't in the unsorted list `nums`. Aim for `O(n)` time and `O(1)` extra space.",
  "1 <= len(nums) <= 100,000",
  [(([1, 2, 0],), 3), (([3, 4, -1, 1],), 2), (([7, 8, 9, 11, 12],), 1), (([1],), 2), (([1, 1],), 2), ((list(range(30000, 0, -1)),), 30001)],
  "n = len(nums)\nfor i in range(n):\n    while 0 < nums[i] <= n and nums[nums[i]-1] != nums[i]:\n        j = nums[i] - 1; nums[i], nums[j] = nums[j], nums[i]\nreturn next((i + 1 for i in range(n) if nums[i] != i + 1), n + 1)")

# ---------------------------------------------------------------- Two Pointers
A("reverse-string", "reverseString(s: List[str]) -> None",
  "`s` is a list of characters. Reverse it in place with `O(1)` extra memory. Return nothing.", "1 <= len(s) <= 100,000",
  [((list("hello"),), list("olleh")), ((list("Hannah"),), list("hannaH")), ((["x"],), ["x"]), ((["a", "b"],), ["b", "a"])],
  "l, r = 0, len(s) - 1\nwhile l < r: s[l], s[r] = s[r], s[l]; l += 1; r -= 1", inplace=0)

A("valid-palindrome-ii", "validPalindrome(s: str) -> bool",
  "Return `True` if `s` is a palindrome, or can become one by deleting at most one character.", "1 <= len(s) <= 100,000; lowercase English letters",
  [(("aba",), True), (("abca",), True), (("abc",), False), (("a",), True), (("deeee",), True), (("cbbcc",), True), (("a" * 20000 + "bc" + "a" * 20000,), True)],
  "l, r = 0, len(s) - 1\nwhile l < r and s[l] == s[r]: l += 1; r -= 1\na, b = s[l+1:r+1], s[l:r]\nreturn a == a[::-1] or b == b[::-1]")

A("merge-strings-alternately", "mergeAlternately(word1: str, word2: str) -> str",
  "Build a string by taking letters in turn from `word1` and `word2`, starting with `word1`. When one runs out, add the rest of the other.",
  "1 <= len(word1), len(word2) <= 100",
  [(("abc", "pqr"), "apbqcr"), (("ab", "pqrs"), "apbqrs"), (("abcd", "pq"), "apbqcd"), (("a", "b"), "ab")],
  "return ''.join(a + b for a, b in zip_longest(word1, word2, fillvalue=''))")

A("merge-sorted-array", "merge(nums1: List[int], m: int, nums2: List[int], n: int) -> None", """
`nums1` holds `m` sorted values followed by `n` zeros as spare room. `nums2` holds `n` sorted values. Merge everything into `nums1` in place, in sorted order. Return nothing.""",
  "0 <= m, n <= 200; len(nums1) == m + n",
  [(([1, 2, 3, 0, 0, 0], 3, [2, 5, 6], 3), [1, 2, 2, 3, 5, 6]), (([1], 1, [], 0), [1]), (([0], 0, [1], 1), [1]), (([4, 5, 0, 0], 2, [1, 2], 2), [1, 2, 4, 5]),
   (([-1, 0, 0, 0], 2, [-1, 0], 2), [-1, -1, 0, 0])],
  "while n:\n    if m and nums1[m-1] > nums2[n-1]: nums1[m+n-1] = nums1[m-1]; m -= 1\n    else: nums1[m+n-1] = nums2[n-1]; n -= 1", inplace=0)

A("remove-duplicates-from-sorted-array", "removeDuplicates(nums: List[int]) -> int", """
`nums` is sorted. Rearrange it in place so each distinct value appears once at the front, still in order, and return how many distinct values there are.

The tests look at the first `k` elements of `nums`, where `k` is the number you return.""", "1 <= len(nums) <= 30,000",
  [(([1, 1, 2],), [1, 2]), (([0, 0, 1, 1, 1, 2, 2, 3, 3, 4],), [0, 1, 2, 3, 4]), (([5],), [5]), (([1, 2, 3],), [1, 2, 3]), (([7, 7, 7],), [7])],
  "k = 0\nfor n in nums:\n    if not k or nums[k-1] != n: nums[k] = n; k += 1\nreturn k", adapter="prefix")

A("two-sum-ii-input-array-is-sorted", "twoSum(numbers: List[int], target: int) -> List[int]", """
`numbers` is sorted in ascending order. Find the two different elements that add up to `target` and return their positions, **counting from 1**, smaller position first. Exactly one answer exists.

Use only constant extra space.""", "2 <= len(numbers) <= 30,000",
  [(([2, 7, 11, 15], 9), [1, 2]), (([2, 3, 4], 6), [1, 3]), (([-1, 0], -1), [1, 2]), (([1, 2, 5, 5], 10), [3, 4]), ((list(range(20000)), 39997), [19999, 20000])],
  "l, r = 0, len(numbers) - 1\nwhile (s := numbers[l] + numbers[r]) != target:\n    if s < target: l += 1\n    else: r -= 1\nreturn [l + 1, r + 1]")

A("4sum", "fourSum(nums: List[int], target: int) -> List[List[int]]",
  "Return every distinct group of four values, taken from four different positions of `nums`, that adds up to `target`. Don't repeat a group. Order doesn't matter.",
  "1 <= len(nums) <= 200",
  [(([1, 0, -1, 0, -2, 2], 0), [[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]]), (([2, 2, 2, 2, 2], 8), [[2, 2, 2, 2]]), (([1, 2, 3], 6), []),
   (([-3, -1, 0, 2, 4, 5], 2), [[-3, -1, 2, 4]]), (([1, 1, 1, 1], 5), [])], """nums.sort(); out = set(); n = len(nums)
for i in range(n):
    if i and nums[i] == nums[i-1]: continue
    for j in range(i + 1, n):
        l, r = j + 1, n - 1
        while l < r:
            s = nums[i] + nums[j] + nums[l] + nums[r]
            if s == target: out.add((nums[i], nums[j], nums[l], nums[r]))
            if s < target: l += 1
            else: r -= 1
return [list(t) for t in out]""", cmp="unordered_deep")

A("rotate-array", "rotate(nums: List[int], k: int) -> None", """
Move every element of `nums` to the right by `k` places, wrapping around from the end to the start. Change `nums` in place and return nothing.

**Follow-up:** can you do it with `O(1)` extra space?""", "1 <= len(nums) <= 100,000; 0 <= k <= 100,000",
  [(([1, 2, 3, 4, 5, 6, 7], 3), [5, 6, 7, 1, 2, 3, 4]), (([-1, -100, 3, 99], 2), [3, 99, -1, -100]), (([1, 2], 3), [2, 1]), (([1], 0), [1]),
   ((list(range(30000)), 15000), list(range(15000, 30000)) + list(range(15000)))],
  "k %= len(nums)\nnums[:] = nums[len(nums)-k:] + nums[:len(nums)-k]", inplace=0)

A("boats-to-save-people", "numRescueBoats(people: List[int], limit: int) -> int",
  "`people[i]` is one person's weight. Each boat carries at most two people with a combined weight of at most `limit`. Return the fewest boats that can carry everyone.",
  "1 <= len(people) <= 50,000; people[i] <= limit",
  [(([1, 2], 3), 1), (([3, 2, 2, 1], 3), 3), (([3, 5, 3, 4], 5), 4), (([1], 1), 1), (([2, 2], 6), 1), (([1] * 20000, 2), 10000)],
  "people.sort(); l, r, b = 0, len(people) - 1, 0\nwhile l <= r:\n    if people[l] + people[r] <= limit: l += 1\n    r -= 1; b += 1\nreturn b")

A("trapping-rain-water", "trap(height: List[int]) -> int",
  "`height[i]` is the height of a wall one unit wide at position `i`. Return how many units of rain the walls hold between them.",
  "1 <= len(height) <= 20,000",
  [(([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],), 6), (([4, 2, 0, 3, 2, 5],), 9), (([3],), 0), (([1, 2, 3],), 0), (([5, 0, 5],), 5), (([1] + [0] * 19998 + [1],), 19998)],
  "l, r, a, b, out = 0, len(height) - 1, 0, 0, 0\nwhile l <= r:\n    if a <= b: a = max(a, height[l]); out += a - height[l]; l += 1\n    else: b = max(b, height[r]); out += b - height[r]; r -= 1\nreturn out")

# ---------------------------------------------------------------- Sliding Window
A("contains-duplicate-ii", "containsNearbyDuplicate(nums: List[int], k: int) -> bool",
  "Return `True` if two equal values in `nums` sit at different positions that are at most `k` apart.", "1 <= len(nums) <= 100,000; 0 <= k <= 100,000",
  [(([1, 2, 3, 1], 3), True), (([1, 0, 1, 1], 1), True), (([1, 2, 3, 1, 2, 3], 2), False), (([1, 1], 0), False), ((list(range(20000)), 20000), False)],
  "last = {}\nfor i, n in enumerate(nums):\n    if i - last.get(n, -inf) <= k: return True\n    last[n] = i\nreturn False")

A("longest-repeating-character-replacement", "characterReplacement(s: str, k: int) -> int",
  "You can change up to `k` characters of `s` into any uppercase letters. Return the length of the longest run of one repeated letter you can make.",
  "1 <= len(s) <= 100,000; uppercase English letters",
  [(("ABAB", 2), 4), (("AABABBA", 1), 4), (("A", 0), 1), (("ABCDE", 1), 2), (("AAAB", 0), 3), (("AB" * 10000, 10000), 20000)],
  "c, l, best = Counter(), 0, 0\nfor r, ch in enumerate(s):\n    c[ch] += 1; best = max(best, c[ch])\n    if r - l + 1 - best > k: c[s[l]] -= 1; l += 1\nreturn len(s) - l")

A("permutation-in-string", "checkInclusion(s1: str, s2: str) -> bool",
  "Return `True` if some contiguous part of `s2` is a rearrangement of `s1`.", "1 <= len(s1), len(s2) <= 10,000; lowercase English letters",
  [(("ab", "eidbaooo"), True), (("ab", "eidboaoo"), False), (("abc", "ab"), False), (("adc", "dcda"), True), (("a", "a"), True), (("a" * 5000 + "b", "a" * 10000), False)],
  "need, bad = Counter(s1), len(s1)\nfor r, c in enumerate(s2):\n    bad -= need[c] > 0; need[c] -= 1\n    if r >= len(s1): d = s2[r-len(s1)]; need[d] += 1; bad += need[d] > 0\n    if not bad: return True\nreturn False")

A("minimum-size-subarray-sum", "minSubArrayLen(target: int, nums: List[int]) -> int",
  "All values in `nums` are positive. Return the length of the shortest contiguous part whose sum is at least `target`, or `0` if there isn't one.",
  "1 <= len(nums) <= 100,000",
  [((7, [2, 3, 1, 2, 4, 3]), 2), ((4, [1, 4, 4]), 1), ((11, [1, 1, 1, 1, 1, 1, 1, 1]), 0), ((6, [1, 2, 3]), 3), ((20000, [1] * 20000), 20000)],
  "l = s = 0; best = inf\nfor r, n in enumerate(nums):\n    s += n\n    while s >= target: best = min(best, r - l + 1); s -= nums[l]; l += 1\nreturn best if best < inf else 0")

A("find-k-closest-elements", "findClosestElements(arr: List[int], k: int, x: int) -> List[int]",
  "`arr` is sorted. Return the `k` values closest to `x`, in ascending order. If two values are equally close, prefer the smaller one.",
  "1 <= k <= len(arr) <= 10,000",
  [(([1, 2, 3, 4, 5], 4, 3), [1, 2, 3, 4]), (([1, 1, 2, 3, 4, 5], 4, -1), [1, 1, 2, 3]), (([1, 3], 1, 2), [1]), (([1, 5, 10], 2, 9), [5, 10]), (([2], 1, 100), [2])],
  "return sorted(sorted(arr, key=lambda v: (abs(v - x), v))[:k])")

A("sliding-window-maximum", "maxSlidingWindow(nums: List[int], k: int) -> List[int]",
  "A window of size `k` slides across `nums` one step at a time. Return the largest value in the window at each position. Aim for `O(n)` time.",
  "1 <= k <= len(nums) <= 100,000",
  [(([1, 3, -1, -3, 5, 3, 6, 7], 3), [3, 3, 5, 5, 6, 7]), (([1], 1), [1]), (([9, 11], 2), [11]), (([4, 3, 2, 1], 2), [4, 3, 2]), (([7, 2, 4], 1), [7, 2, 4]),
   ((list(range(30000, 0, -1)), 15000), list(range(30000, 14999, -1)))],
  "q, out = deque(), []\nfor i, n in enumerate(nums):\n    while q and nums[q[-1]] <= n: q.pop()\n    q.append(i)\n    if q[0] <= i - k: q.popleft()\n    if i >= k - 1: out.append(nums[q[0]])\nreturn out")

# ---------------------------------------------------------------- Stack
A("baseball-game", "calPoints(operations: List[str]) -> int", """
Keep a list of scores while working through `operations` in order:

- a number: add it as a new score
- `"+"`: add a score equal to the sum of the last two
- `"D"`: add a score that's double the last one
- `"C"`: remove the last score

Return the sum of the scores at the end. Every operation is valid when it's used.""", "1 <= len(operations) <= 1,000",
  [((["5", "2", "C", "D", "+"],), 30), ((["5", "-2", "4", "C", "D", "9", "+", "+"],), 27), ((["1", "C"],), 0), ((["3", "D", "D"],), 21)],
  "s = []\nfor o in operations:\n    if o == '+': s.append(s[-1] + s[-2])\n    elif o == 'D': s.append(2 * s[-1])\n    elif o == 'C': s.pop()\n    else: s.append(int(o))\nreturn sum(s)")

C("implement-stack-using-queues", "MyStack", ["__init__()", "push(x: int) -> None", "pop() -> int", "top() -> int", "empty() -> bool"], """
Build a last-in, first-out stack using only queues: add at the back, and look at or remove from the front.

`pop` and `top` are only called when the stack isn't empty.

**Follow-up:** can you do it with a single queue?""", "at most 100 calls",
  ["MyStack(); push(1); push(2); top()->2; pop()->2; empty()->False", "MyStack(); empty()->True; push(4); pop()->4; empty()->True",
   "MyStack(); push(1); push(2); push(3); pop()->3; push(4); pop()->4; pop()->2; top()->1"],
  """class MyStack:
    def __init__(self): self.q = deque()
    def push(self, x):
        self.q.append(x)
        for _ in range(len(self.q) - 1): self.q.append(self.q.popleft())
    def pop(self): return self.q.popleft()
    def top(self): return self.q[0]
    def empty(self): return not self.q""")

C("implement-queue-using-stacks", "MyQueue", ["__init__()", "push(x: int) -> None", "pop() -> int", "peek() -> int", "empty() -> bool"], """
Build a first-in, first-out queue using only two stacks. `peek` returns the front value without removing it.

`pop` and `peek` are only called when the queue isn't empty.

**Follow-up:** can each operation take `O(1)` time on average?""", "at most 100 calls",
  ["MyQueue(); push(1); push(2); peek()->1; pop()->1; empty()->False", "MyQueue(); empty()->True; push(3); pop()->3; empty()->True",
   "MyQueue(); push(1); push(2); pop()->1; push(3); pop()->2; peek()->3; pop()->3; empty()->True"],
  """class MyQueue:
    def __init__(self): self.a, self.b = [], []
    def push(self, x): self.a.append(x)
    def pop(self): self.peek(); return self.b.pop()
    def peek(self):
        if not self.b:
            while self.a: self.b.append(self.a.pop())
        return self.b[-1]
    def empty(self): return not self.a and not self.b""")

A("evaluate-reverse-polish-notation", "evalRPN(tokens: List[str]) -> int", """
`tokens` is a maths expression in postfix order: each operator comes after its two operands, so `["2","1","+"]` means `2 + 1`. The operators are `+`, `-`, `*` and `/`. Division drops the fraction, rounding towards zero.

Return the value of the expression.""", "1 <= len(tokens) <= 10,000",
  [((["2", "1", "+", "3", "*"],), 9), ((["4", "13", "5", "/", "+"],), 6), ((["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"],), 22),
   ((["18"],), 18), ((["-7", "2", "/"],), -3), ((["3", "8", "-"],), -5)],
  "s = []\nfor t in tokens:\n    if t in '+-*/': b, a = s.pop(), s.pop(); s.append(a + b if t == '+' else a - b if t == '-' else a * b if t == '*' else int(a / b))\n    else: s.append(int(t))\nreturn s[0]")

A("asteroid-collision", "asteroidCollision(asteroids: List[int]) -> List[int]", """
Each number is an asteroid in a row. Its size is the absolute value; positive ones move right and negative ones move left, all at the same speed.

When two meet, the smaller one explodes. If they're the same size, both explode. Asteroids moving the same way never meet. Return what's left.""",
  "2 <= len(asteroids) <= 10,000; asteroids[i] != 0",
  [(([5, 10, -5],), [5, 10]), (([8, -8],), []), (([10, 2, -5],), [10]), (([-2, -1, 1, 2],), [-2, -1, 1, 2]), (([1, 2, 3, -10],), [-10]), (([1, -1, -2],), [-2])],
  "s = []\nfor a in asteroids:\n    while a and s and s[-1] > 0 > a:\n        if s[-1] <= -a:\n            if s.pop() == -a: a = 0\n        else: a = 0\n    if a: s.append(a)\nreturn s")

C("online-stock-span", "StockSpanner", ["__init__()", "next(price: int) -> int"], """
`next(price)` receives today's stock price. Return its span: how many days in a row, ending today, had a price less than or equal to today's.""",
  "1 <= price <= 100,000; at most 10,000 calls",
  ["StockSpanner(); next(100)->1; next(80)->1; next(60)->1; next(70)->2; next(60)->1; next(75)->4; next(85)->6", "StockSpanner(); next(5)->1; next(5)->2; next(5)->3",
   "StockSpanner(); next(3)->1; next(1)->1; next(4)->3; next(2)->1; next(9)->5"],
  """class StockSpanner:
    def __init__(self): self.s = []
    def next(self, p):
        n = 1
        while self.s and self.s[-1][0] <= p: n += self.s.pop()[1]
        self.s.append((p, n)); return n""")

A("car-fleet", "carFleet(target: int, position: List[int], speed: List[int]) -> int", """
Cars drive along a one-lane road to `target`. Car `i` starts at `position[i]` and moves at `speed[i]`. Cars can't pass, so a faster car that catches up slows down and joins the car ahead, forming a fleet. Catching up exactly at `target` counts.

Return how many fleets arrive. A car on its own is a fleet.""", "1 <= len(position) <= 100,000; positions are distinct and less than target",
  [((12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]), 3), ((10, [3], [3]), 1), ((100, [0, 2, 4], [4, 2, 1]), 1), ((10, [4, 6], [2, 2]), 2), ((10, [0, 5], [2, 1]), 1)],
  "n = slow = 0\nfor p, s in sorted(zip(position, speed), reverse=True):\n    t = (target - p) / s\n    if t > slow: slow = t; n += 1\nreturn n")

A("simplify-path", "simplifyPath(path: str) -> str", """
Simplify an absolute Unix-style file path. `.` means the current folder, `..` means the parent folder, and several slashes in a row act like one. Any other name, even `...`, is a normal folder.

The result starts with one `/`, has a single slash between names, and doesn't end with a slash unless it's just the root. Going above the root stays at the root.""",
  "1 <= len(path) <= 3,000",
  [(("/home/",), "/home"), (("/home//foo/",), "/home/foo"), (("/home/user/Documents/../Pictures",), "/home/user/Pictures"), (("/../",), "/"),
   (("/.../a/../b/c/../d/./",), "/.../b/d"), (("/",), "/")],
  "s = []\nfor p in path.split('/'):\n    if p == '..': s and s.pop()\n    elif p and p != '.': s.append(p)\nreturn '/' + '/'.join(s)")

A("decode-string", "decodeString(s: str) -> str",
  "In the encoded string `s`, `k[text]` means `text` repeated `k` times, and these can be nested. Return the decoded string. The input is always valid.",
  "1 <= len(s) <= 30; 1 <= k <= 300",
  [(("3[a]2[bc]",), "aaabcbc"), (("3[a2[c]]",), "accaccacc"), (("2[abc]3[cd]ef",), "abcabccdcdcdef"), (("xyz",), "xyz"), (("12[z]",), "z" * 12)],
  "st, cur, k = [], '', 0\nfor c in s:\n    if c.isdigit(): k = k * 10 + int(c)\n    elif c == '[': st.append((cur, k)); cur, k = '', 0\n    elif c == ']': p, n = st.pop(); cur = p + cur * n\n    else: cur += c\nreturn cur")

C("maximum-frequency-stack", "FreqStack", ["__init__()", "push(val: int) -> None", "pop() -> int"], """
Design a stack where `pop()` removes and returns the value that currently appears most often. If several values tie, remove the one closest to the top.

`pop` is only called when the stack isn't empty.""", "at most 20,000 calls",
  ["FreqStack(); push(5); push(7); push(5); push(7); push(4); push(5); pop()->5; pop()->7; pop()->5; pop()->4", "FreqStack(); push(1); pop()->1; push(2); pop()->2",
   "FreqStack(); push(1); push(2); push(3); pop()->3; push(1); pop()->1; pop()->2; pop()->1"],
  """class FreqStack:
    def __init__(self): self.c, self.g = Counter(), defaultdict(list)
    def push(self, v): self.c[v] += 1; self.g[self.c[v]].append(v); self.m = max(self.c[v], getattr(self, "m", 0))
    def pop(self):
        v = self.g[self.m].pop(); self.c[v] -= 1
        if not self.g[self.m]: self.m -= 1
        return v""")

A("largest-rectangle-in-histogram", "largestRectangleArea(heights: List[int]) -> int",
  "`heights` lists the heights of side-by-side bars, each one unit wide. Return the area of the largest rectangle that fits entirely inside the bars.",
  "1 <= len(heights) <= 100,000",
  [(([2, 1, 5, 6, 2, 3],), 10), (([2, 4],), 4), (([1],), 1), (([2, 1, 2],), 3), (([0, 0],), 0), ((list(range(1, 20001)),), 100010000)],
  "s, best = [], 0\nfor i, h in enumerate(heights + [0]):\n    j = i\n    while s and s[-1][1] >= h: j, g = s.pop(); best = max(best, g * (i - j))\n    s.append((j, h))\nreturn best")
