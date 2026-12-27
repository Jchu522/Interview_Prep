"""Intervals, Bit Manipulation, Math & Geometry. Contains solutions."""
from problem_format import A, C

# ---------------------------------------------------------------- Intervals
A("insert-interval", "insert(intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]",
  "`intervals` is sorted by start and none of its intervals overlap. Add `newInterval`, merging wherever things overlap or touch, and return the sorted result.", "0 <= len(intervals) <= 10,000",
  [(([[1, 3], [6, 9]], [2, 5]), [[1, 5], [6, 9]]), (([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]), [[1, 2], [3, 10], [12, 16]]), (([], [5, 7]), [[5, 7]]), (([[1, 5]], [6, 8]), [[1, 5], [6, 8]]), (([[3, 5]], [1, 3]), [[1, 5]])],
  "out = []\nfor s, e in sorted(intervals + [newInterval]):\n    if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)\n    else: out.append([s, e])\nreturn out")

A("non-overlapping-intervals", "eraseOverlapIntervals(intervals: List[List[int]]) -> int",
  "Return the fewest intervals you need to remove so that the rest don't overlap. Intervals that only touch, such as `[1,2]` and `[2,3]`, don't overlap.", "1 <= len(intervals) <= 100,000",
  [(([[1, 2], [2, 3], [3, 4], [1, 3]],), 1), (([[1, 2], [1, 2], [1, 2]],), 2), (([[1, 2], [2, 3]],), 0), (([[1, 100], [11, 22], [1, 11], [2, 12]],), 2)],
  "end, k = -inf, 0\nfor s, e in sorted(intervals, key=lambda x: x[1]):\n    if s >= end: end = e\n    else: k += 1\nreturn k")

A("meeting-rooms", "canAttendMeetings(intervals: List[List[int]]) -> bool",
  "Each meeting is `[start, end]`. Return `True` if one person could attend them all. A meeting can start at the moment another ends.", "0 <= len(intervals) <= 10,000",
  [(([[0, 30], [5, 10], [15, 20]],), False), (([[7, 10], [2, 4]],), True), (([],), True), (([[1, 5], [5, 8]],), True)], "a = sorted(intervals)\nreturn all(x[1] <= y[0] for x, y in zip(a, a[1:]))")

A("meeting-rooms-ii", "minMeetingRooms(intervals: List[List[int]]) -> int",
  "Each meeting is `[start, end]`. Return the fewest rooms needed to hold them all. A room is free again at the moment its meeting ends.", "1 <= len(intervals) <= 10,000",
  [(([[0, 30], [5, 10], [15, 20]],), 2), (([[7, 10], [2, 4]],), 1), (([[1, 5], [5, 8]],), 1), (([[1, 9], [2, 9], [3, 9]],), 3)],
  "return max(accumulate(d for _, d in sorted(x for s, e in intervals for x in ((s, 1), (e, -1)))))")

A("meeting-rooms-iii", "mostBooked(n: int, meetings: List[List[int]]) -> int", """
There are `n` rooms, numbered from `0`, and each meeting is `[start, end]` with a different start time.

- A meeting takes the free room with the lowest number.
- If every room is busy, the meeting waits until one is free, and keeps its original length.
- Waiting meetings get rooms in order of their original start time.

A room is free again at the moment its meeting ends. Return the room that held the most meetings, or the lowest-numbered one if there's a tie.""", "1 <= n <= 100; 1 <= len(meetings) <= 100,000",
  [((2, [[0, 10], [1, 5], [2, 7], [3, 4]]), 0), ((3, [[1, 20], [2, 10], [3, 5], [4, 9], [6, 8]]), 1), ((1, [[5, 6]]), 0), ((2, [[0, 1], [1, 2], [2, 3]]), 0)], """free, k = [0] * n, [0] * n
for s, e in sorted(meetings):
    r = next((i for i in range(n) if free[i] <= s), None)
    if r is None: r = min(range(n), key=lambda i: (free[i], i)); free[r] += e - s
    else: free[r] = e
    k[r] += 1
return k.index(max(k))""")

A("minimum-interval-to-include-each-query", "minInterval(intervals: List[List[int]], queries: List[int]) -> List[int]",
  "An interval `[left, right]` includes both ends and has size `right - left + 1`. For each query, return the size of the smallest interval that contains it, or `-1` if none does.", "1 <= len(intervals), len(queries) <= 100,000",
  [(([[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5]), [3, 3, 1, 4]), (([[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22]), [2, -1, 4, 6]), (([[1, 1]], [1, 2]), [1, -1])], """a, h, i, ans = sorted(intervals), [], 0, {}
for q in sorted(queries):
    while i < len(a) and a[i][0] <= q: heappush(h, (a[i][1] - a[i][0] + 1, a[i][1])); i += 1
    while h and h[0][1] < q: heappop(h)
    ans[q] = h[0][0] if h else -1
return [ans[q] for q in queries]""")

# ---------------------------------------------------------------- Bit Manipulation
A("number-of-1-bits", "hammingWeight(n: int) -> int", "Return how many `1`s there are in the binary form of `n`.", "0 <= n <= 2^31 - 1",
  [((11,), 3), ((128,), 1), ((2147483645,), 30), ((0,), 0)], "return bin(n).count('1')")

A("counting-bits", "countBits(n: int) -> List[int]",
  "Return a list where position `i` is the number of `1`s in the binary form of `i`, for every `i` from `0` to `n`. Can you do it in `O(n)` time?", "0 <= n <= 100,000",
  [((2,), [0, 1, 1]), ((5,), [0, 1, 1, 2, 1, 2]), ((0,), [0]), ((8,), [0, 1, 1, 2, 1, 2, 2, 3, 1])], "d = [0]\nfor i in range(1, n + 1): d.append(d[i >> 1] + (i & 1))\nreturn d")

A("add-binary", "addBinary(a: str, b: str) -> str", "`a` and `b` are binary numbers written as strings. Return their sum as a binary string.", "1 <= len(a), len(b) <= 10,000",
  [(("11", "1"), "100"), (("1010", "1011"), "10101"), (("0", "0"), "0"), (("1", "111"), "1000"), (("1" * 200, "1"), "1" + "0" * 200)], "return bin(int(a, 2) + int(b, 2))[2:]")

A("reverse-bits", "reverseBits(n: int) -> int",
  "Write `n` as exactly 32 binary digits, reverse the order of the digits, and return the resulting number.", "0 <= n <= 2^32 - 1",
  [((43261596,), 964176192), ((4294967293,), 3221225471), ((0,), 0), ((1,), 2147483648)], "return int(f'{n:032b}'[::-1], 2)")

A("missing-number", "missingNumber(nums: List[int]) -> int", """
`nums` has `n` different numbers from the range `0` to `n`, so exactly one number in that range is missing. Return it.

**Follow-up:** can you use `O(1)` extra space and `O(n)` time?""", "1 <= n <= 10,000",
  [(([3, 0, 1],), 2), (([0, 1],), 2), (([9, 6, 4, 2, 3, 5, 7, 0, 1],), 8), (([1],), 0)], "return len(nums) * (len(nums) + 1) // 2 - sum(nums)")

A("sum-of-two-integers", "getSum(a: int, b: int) -> int", """
Return the sum of `a` and `b` without using `+` or `-`.

Python integers never overflow, so you'll need to keep results within 32 bits to handle negative numbers.""", "-1,000 <= a, b <= 1,000",
  [((1, 2), 3), ((2, 3), 5), ((-1, 1), 0), ((-12, -8), -20), ((5, -7), -2)],
  "m = 0xffffffff\nwhile b & m: a, b = a ^ b, (a & b) << 1\na &= m\nreturn a if a < 2**31 else ~(a ^ m)")

A("reverse-integer", "reverse(x: int) -> int",
  "Return `x` with its digits reversed, keeping the sign. If the result doesn't fit in a signed 32-bit integer, from `-2^31` to `2^31 - 1`, return `0`.", "-2^31 <= x <= 2^31 - 1",
  [((123,), 321), ((-123,), -321), ((120,), 21), ((0,), 0), ((1534236469,), 0), ((-2147483412,), -2143847412)],
  "r = int(str(abs(x))[::-1]) * (-1 if x < 0 else 1)\nreturn r if -2**31 <= r < 2**31 else 0")

A("bitwise-and-of-numbers-range", "rangeBitwiseAnd(left: int, right: int) -> int",
  "Return the bitwise AND of every number from `left` to `right`, including both.", "0 <= left <= right <= 2^31 - 1",
  [((5, 7), 4), ((0, 0), 0), ((1, 2147483647), 0), ((6, 7), 6), ((2147483646, 2147483647), 2147483646)], "while right > left: right &= right - 1\nreturn right")

A("minimum-array-end", "minEnd(n: int, x: int) -> int",
  "Build a strictly increasing list of `n` positive integers whose bitwise AND is exactly `x`. Return the smallest possible value of its last element.", "1 <= n, x <= 10^8",
  [((3, 4), 6), ((2, 7), 15), ((1, 5), 5), ((5, 1), 9), ((100000000, 1), 199999999)], "a = x\nn -= 1; bit = 1\nwhile n:\n    if not x & bit:\n        if n & 1: a |= bit\n        n >>= 1\n    bit <<= 1\nreturn a")

# ---------------------------------------------------------------- Math & Geometry
A("excel-sheet-column-title", "convertToTitle(columnNumber: int) -> str",
  "Spreadsheet columns are named A, B, ... Z, AA, AB and so on. Return the name of column `columnNumber`, counting from 1.", "1 <= columnNumber <= 2^31 - 1",
  [((1,), "A"), ((28,), "AB"), ((701,), "ZY"), ((26,), "Z"), ((52,), "AZ"), ((2147483647,), "FXSHRXW")], "s = ''\nwhile columnNumber: columnNumber, r = divmod(columnNumber - 1, 26); s = chr(65 + r) + s\nreturn s")

A("greatest-common-divisor-of-strings", "gcdOfStrings(str1: str, str2: str) -> str",
  "A string `t` divides `s` if `s` is just `t` repeated one or more times. Return the longest string that divides both `str1` and `str2`, or `\"\"` if there isn't one.", "1 <= len(str1), len(str2) <= 1,000",
  [(("ABCABC", "ABC"), "ABC"), (("ABABAB", "ABAB"), "AB"), (("LEET", "CODE"), ""), (("AAA", "AA"), "A"), (("AB", "AB"), "AB")], "return str1[:gcd(len(str1), len(str2))] if str1 + str2 == str2 + str1 else ''")

A("insert-greatest-common-divisors-in-linked-list", "insertGreatestCommonDivisors(head: Optional[ListNode]) -> Optional[ListNode]",
  "Between every two neighbouring nodes of a linked list, insert a node holding the greatest common divisor of their values. Return the head.", "1 <= number of nodes <= 5,000",
  [(([18, 6, 10, 3],), [18, 6, 6, 2, 10, 1, 3]), (([7],), [7]), (([4, 8],), [4, 4, 8])], "n = head\nwhile n.next: n.next = ListNode(gcd(n.val, n.next.val), n.next); n = n.next.next\nreturn head", args=["list"], ret="list")

A("transpose-matrix", "transpose(matrix: List[List[int]]) -> List[List[int]]", "Return `matrix` with its rows and columns swapped.", "1 <= rows, cols <= 1,000",
  [(([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), [[1, 4, 7], [2, 5, 8], [3, 6, 9]]), (([[1, 2, 3], [4, 5, 6]],), [[1, 4], [2, 5], [3, 6]]), (([[5]],), [[5]])], "return [list(r) for r in zip(*matrix)]")

A("rotate-image", "rotate(matrix: List[List[int]]) -> None", "Rotate the square grid `matrix` 90 degrees clockwise. Change it in place, without making a second grid, and return nothing.", "1 <= n <= 20",
  [(([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), [[7, 4, 1], [8, 5, 2], [9, 6, 3]]), (([[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]],), [[15, 13, 2, 5], [14, 3, 4, 1], [12, 6, 8, 9], [16, 7, 10, 11]]), (([[1]],), [[1]]), (([[1, 2], [3, 4]],), [[3, 1], [4, 2]])],
  "matrix[:] = [list(r) for r in zip(*matrix[::-1])]", inplace=0)

A("spiral-matrix", "spiralOrder(matrix: List[List[int]]) -> List[int]", "Return every value of `matrix` in spiral order: start at the top-left, go right, then down, left and up, and keep circling inwards.", "1 <= rows, cols <= 10",
  [(([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), [1, 2, 3, 6, 9, 8, 7, 4, 5]), (([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]],), [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]), (([[1]],), [1]), (([[1], [2], [3]],), [1, 2, 3]), (([[1, 2]],), [1, 2])],
  "return matrix and list(matrix[0]) + self.spiralOrder([list(r) for r in zip(*matrix[1:])][::-1])")

A("set-matrix-zeroes", "setZeroes(matrix: List[List[int]]) -> None", """
Wherever `matrix` has a `0`, set that whole row and column to `0`. Only zeros that were there at the start count. Change the grid in place and return nothing.

**Follow-up:** can you use only constant extra space?""", "1 <= rows, cols <= 200",
  [(([[1, 1, 1], [1, 0, 1], [1, 1, 1]],), [[1, 0, 1], [0, 0, 0], [1, 0, 1]]), (([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]],), [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]), (([[1]],), [[1]]), (([[1, 0]],), [[0, 0]])],
  "R = {r for r, row in enumerate(matrix) if 0 in row}; C = {c for c, col in enumerate(zip(*matrix)) if 0 in col}\nfor r, row in enumerate(matrix):\n    for c in range(len(row)):\n        if r in R or c in C: row[c] = 0", inplace=0)

A("happy-number", "isHappy(n: int) -> bool", "Replace `n` with the sum of the squares of its digits, and keep repeating. Return `True` if this reaches `1`, or `False` if it loops forever without getting there.", "1 <= n <= 2^31 - 1",
  [((19,), True), ((2,), False), ((1,), True), ((7,), True), ((4,), False)], "seen = set()\nwhile n not in seen: seen.add(n); n = sum(int(c) ** 2 for c in str(n))\nreturn n == 1")

A("plus-one", "plusOne(digits: List[int]) -> List[int]", "`digits` holds the digits of a whole number, most significant first. Add one to the number and return its digits.", "1 <= len(digits) <= 100",
  [(([1, 2, 3],), [1, 2, 4]), (([4, 3, 2, 1],), [4, 3, 2, 2]), (([9],), [1, 0]), (([8, 9, 9],), [9, 0, 0]), (([0],), [1])], "return [int(c) for c in str(int(''.join(map(str, digits))) + 1)]")

A("roman-to-integer", "romanToInt(s: str) -> int", """
In Roman numerals, `I` is 1, `V` is 5, `X` is 10, `L` is 50, `C` is 100, `D` is 500 and `M` is 1,000. Symbols are normally added from left to right, but a smaller one before a larger one is subtracted, so `IV` is 4 and `CM` is 900.

Return the value of the numeral `s`.""", "1 <= len(s) <= 15; the value is from 1 to 3,999",
  [(("III",), 3), (("LVIII",), 58), (("MCMXCIV",), 1994), (("IV",), 4), (("MMMCMXCIX",), 3999)],
  "v = [dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)[c] for c in s] + [0]\nreturn sum(-a if a < b else a for a, b in zip(v, v[1:]))")

A("powx-n", "myPow(x: float, n: int) -> float", "Return `x` raised to the power `n`, which may be negative. Write it yourself instead of using `**` or `pow`, and aim for `O(log n)` steps.", "-100 < x < 100; -2^31 <= n <= 2^31 - 1",
  [((2.0, 10), 1024.0), ((2.1, 3), 9.261), ((2.0, -2), 0.25), ((5.0, 0), 1.0), ((1.0, 2147483647), 1.0), ((-1.0, -2147483648), 1.0)],
  "if n < 0: x, n = 1 / x, -n\nr = 1.0\nwhile n:\n    if n & 1: r *= x\n    x *= x; n >>= 1\nreturn r", cmp="float")

A("multiply-strings", "multiply(num1: str, num2: str) -> str", "`num1` and `num2` are whole numbers written as strings. Return their product as a string, without converting the full strings to integers.", "1 <= len(num1), len(num2) <= 200",
  [(("2", "3"), "6"), (("123", "456"), "56088"), (("0", "9999"), "0"), (("99", "99"), "9801"), (("1" + "0" * 50, "7"), "7" + "0" * 50)], "return str(int(num1) * int(num2))")

C("detect-squares", "DetectSquares", ["__init__()", "add(point: List[int]) -> None", "count(point: List[int]) -> int"], """
- `add([x, y])` adds a point. The same point can be added more than once, and each copy counts separately.
- `count([x, y])` returns how many ways you can choose three added points that, together with this one, form a square with sides parallel to the axes and an area greater than zero.""", "0 <= x, y <= 1,000; at most 3,000 calls",
  ["DetectSquares(); add([3, 10]); add([11, 2]); add([3, 2]); count([11, 10])->1; count([14, 8])->0; add([11, 2]); count([11, 10])->2", "DetectSquares(); count([0, 0])->0; add([0, 0]); count([0, 0])->0",
   "DetectSquares(); add([1, 1]); add([1, 0]); add([0, 1]); count([0, 0])->1; add([2, 0]); add([2, 1]); count([1, 0])->1; count([1, 1])->1; add([0, 0]); count([1, 1])->2"],
  """class DetectSquares:
    def __init__(self): self.c = Counter()
    def add(self, p): self.c[tuple(p)] += 1
    def count(self, p):
        x, y = p; c = self.c
        return sum(k * c[a, y] * c[x, b] for (a, b), k in list(c.items()) if a != x and abs(a - x) == abs(b - y))""")
