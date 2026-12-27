"""Built-in problem set: the NeetCode 250. Statements are paraphrased; each links to the original.

The first 41 are below, the rest are in bank/.
"""
import json
from pathlib import Path

from problem_format import PROBLEMS, TOPICS, D, P, make_starter, param_names  # noqa: F401
from roadmap import ROADMAP

# ---------------------------------------------------------------- Arrays & Hashing
T = "Arrays & Hashing"
P("contains-duplicate", 217, "Contains Duplicate", T, "Easy",
  "containsDuplicate(nums: List[int]) -> bool", """
Given a list of integers `nums`, return `True` if any value shows up more than once, and `False` if every value is distinct.

**Constraints**
- `1 <= len(nums) <= 100,000`
""", [(([1, 2, 3, 1],), True), (([1, 2, 3, 4],), False), (([1, 1, 1, 3, 3, 4, 3, 2, 4, 2],), True),
      (([7],), False), (([-1, 0, 1, -1],), True), ((list(range(30000)),), False)])

P("valid-anagram", 242, "Valid Anagram", T, "Easy", "isAnagram(s: str, t: str) -> bool", """
Given two strings `s` and `t`, return `True` if `t` uses exactly the same letters as `s`, each the same number of times.

**Constraints**
- `1 <= len(s), len(t) <= 50,000`
- Lowercase English letters only
""", [(("anagram", "nagaram"), True), (("rat", "car"), False), (("aacc", "ccac"), False),
      (("a", "ab"), False), (("z", "z"), True), (("ab" * 20000, "ba" * 20000), True)])

P("two-sum", 1, "Two Sum", T, "Easy", "twoSum(nums: List[int], target: int) -> List[int]", """
Given a list of integers `nums` and an integer `target`, return the indices of the two different elements that add up to `target`.

Exactly one answer exists. You may return the two indices in any order.

**Constraints**
- `2 <= len(nums) <= 30,000`

**Follow-up:** can you beat `O(n^2)`?
""", [(([2, 7, 11, 15], 9), [0, 1]), (([3, 2, 4], 6), [1, 2]), (([3, 3], 6), [0, 1]),
      (([-1, -2, -3, -4, -5], -8), [2, 4]), (([0, 4, 3, 0], 0), [0, 3]),
      ((list(range(30000)), 59997), [29998, 29999])], cmp="unordered")

P("group-anagrams", 49, "Group Anagrams", T, "Medium",
  "groupAnagrams(strs: List[str]) -> List[List[str]]", """
Given a list of strings `strs`, put the strings that are anagrams of each other into the same group and return all the groups, in any order.

**Constraints**
- `1 <= len(strs) <= 10,000`
- `0 <= len(strs[i]) <= 100`, lowercase English letters
""", [((["eat", "tea", "tan", "ate", "nat", "bat"],), [["bat"], ["nat", "tan"], ["ate", "eat", "tea"]]),
      (([""],), [[""]]), ((["a"],), [["a"]]), ((["ab", "ba", "ab"],), [["ab", "ab", "ba"]]),
      ((["abb", "aab"],), [["abb"], ["aab"]])], cmp="unordered_deep")

P("top-k-frequent-elements", 347, "Top K Frequent Elements", T, "Medium",
  "topKFrequent(nums: List[int], k: int) -> List[int]", """
Given a list of integers `nums` and an integer `k`, return the `k` values that occur most often, in any order. The answer is guaranteed to be unique.

**Constraints**
- `1 <= len(nums) <= 100,000`

**Follow-up:** can you do better than `O(n log n)`?
""", [(([1, 1, 1, 2, 2, 3], 2), [1, 2]), (([1], 1), [1]), (([4, 4, -1, -1, -1, 2], 1), [-1]),
      (([5, 5, 6, 6, 7], 2), [5, 6]), (([3, 0, 1, 0], 1), [0])], cmp="unordered")

P("product-of-array-except-self", 238, "Product of Array Except Self", T, "Medium",
  "productExceptSelf(nums: List[int]) -> List[int]", """
Given a list of integers `nums`, return a list `answer` where `answer[i]` is the product of every element except `nums[i]`.

Solve it in `O(n)` time without using division.

**Constraints**
- `2 <= len(nums) <= 100,000`
""", [(([1, 2, 3, 4],), [24, 12, 8, 6]), (([-1, 1, 0, -3, 3],), [0, 0, 9, 0, 0]), (([0, 0],), [0, 0]),
      (([5, 2],), [2, 5]), (([1] * 30000,), [1] * 30000)])

P("longest-consecutive-sequence", 128, "Longest Consecutive Sequence", T, "Medium",
  "longestConsecutive(nums: List[int]) -> int", """
Given an unsorted list of integers `nums`, return the length of the longest run of consecutive values (such as `3, 4, 5`). The values can appear anywhere in the list.

Aim for `O(n)` time.

**Constraints**
- `0 <= len(nums) <= 100,000`
""", [(([100, 4, 200, 1, 3, 2],), 4), (([0, 3, 7, 2, 5, 8, 4, 6, 0, 1],), 9), (([1, 0, 1, 2],), 3),
      (([],), 0), (([5],), 1), ((list(range(30000, 0, -1)),), 30000)])

# ---------------------------------------------------------------- Two Pointers
T = "Two Pointers"
P("valid-palindrome", 125, "Valid Palindrome", T, "Easy", "isPalindrome(s: str) -> bool", """
Lowercase the string `s` and ignore everything that isn't a letter or digit. Return `True` if what's left reads the same forwards and backwards.

**Constraints**
- `1 <= len(s) <= 200,000`
""", [(("A man, a plan, a canal: Panama",), True), (("race a car",), False), ((" ",), True),
      (("0P",), False), (("ab_a",), True)])

P("3sum", 15, "3Sum", T, "Medium", "threeSum(nums: List[int]) -> List[List[int]]", """
Given a list of integers `nums`, return every distinct triplet of values, taken from three different positions, that sums to `0`. The result must not contain duplicate triplets; order doesn't matter.

**Constraints**
- `3 <= len(nums) <= 3,000`
""", [(([-1, 0, 1, 2, -1, -4],), [[-1, -1, 2], [-1, 0, 1]]), (([0, 1, 1],), []), (([0, 0, 0],), [[0, 0, 0]]),
      (([0, 0, 0, 0],), [[0, 0, 0]]), (([-2, 0, 1, 1, 2],), [[-2, 0, 2], [-2, 1, 1]]),
      ((list(range(1, 1200)),), [])], cmp="unordered_deep")

P("container-with-most-water", 11, "Container With Most Water", T, "Medium",
  "maxArea(height: List[int]) -> int", """
`height[i]` is the height of a vertical line drawn at position `i`. Choose two lines so that, together with the x-axis, they hold the most water. Return that amount.

The water level is limited by the shorter line, and the container can't be tilted.

**Constraints**
- `2 <= len(height) <= 100,000`
""", [(([1, 8, 6, 2, 5, 4, 8, 3, 7],), 49), (([1, 1],), 1), (([4, 3, 2, 1, 4],), 16), (([1, 2, 1],), 2),
      (([5] * 30000,), 149995)])

# ---------------------------------------------------------------- Sliding Window
T = "Sliding Window"
P("best-time-to-buy-and-sell-stock", 121, "Best Time to Buy and Sell Stock", T, "Easy",
  "maxProfit(prices: List[int]) -> int", """
`prices[i]` is a stock's price on day `i`. Buy on one day and sell on a later day to make the largest possible profit, and return that profit. If no profit is possible, return `0`.

**Constraints**
- `1 <= len(prices) <= 100,000`
""", [(([7, 1, 5, 3, 6, 4],), 5), (([7, 6, 4, 3, 1],), 0), (([2, 4, 1],), 2), (([3],), 0),
      ((list(range(30000)),), 29999)])

P("longest-substring-without-repeating-characters", 3, "Longest Substring Without Repeating Characters",
  T, "Medium", "lengthOfLongestSubstring(s: str) -> int", """
Given a string `s`, return the length of the longest contiguous substring in which no character repeats.

**Constraints**
- `0 <= len(s) <= 50,000`
""", [(("abcabcbb",), 3), (("bbbbb",), 1), (("pwwkew",), 3), (("",), 0), (("abba",), 2), ((" ",), 1),
      (("dvdf",), 3)])

P("minimum-window-substring", 76, "Minimum Window Substring", T, "Hard",
  "minWindow(s: str, t: str) -> str", """
Given strings `s` and `t`, return the shortest contiguous substring of `s` that contains every character of `t`, counting duplicates. Return `""` if there isn't one.

The tests guarantee that the shortest window is unique.

**Constraints**
- `1 <= len(s), len(t) <= 100,000`
""", [(("ADOBECODEBANC", "ABC"), "BANC"), (("a", "a"), "a"), (("a", "aa"), ""), (("aab", "aab"), "aab"),
      (("cabwefgewcwaefgcf", "cae"), "cwae"), (("x" * 20000 + "ab", "ab"), "ab")])

# ---------------------------------------------------------------- Stack
T = "Stack"
P("valid-parentheses", 20, "Valid Parentheses", T, "Easy", "isValid(s: str) -> bool", """
The string `s` contains only the characters `()[]{}`. Return `True` if every opening bracket is closed by the same type of bracket, in the right order.

**Constraints**
- `1 <= len(s) <= 10,000`
""", [(("()",), True), (("()[]{}",), True), (("(]",), False), (("([])",), True), (("([)]",), False),
      (("]",), False), (("((",), False)])

D("min-stack", 155, "Min Stack", T, "Medium", "MinStack", """class MinStack:

    def __init__(self):


    def push(self, val: int) -> None:


    def pop(self) -> None:


    def top(self) -> int:


    def getMin(self) -> int:

""", """
Design a stack that can also report its smallest element. Every operation must run in `O(1)` time.

- `push(val)` adds a value.
- `pop()` removes the top value.
- `top()` returns the top value.
- `getMin()` returns the smallest value currently in the stack.

`pop`, `top` and `getMin` are only called when the stack isn't empty.
""", [(["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"],
       [[], [-2], [0], [-3], [], [], [], []], [None, None, None, None, -3, None, 0, -2]),
      (["MinStack", "push", "push", "pop", "getMin"], [[], [1], [1], [], []], [None, None, None, None, 1]),
      (["MinStack", "push", "push", "getMin", "pop", "getMin"], [[], [2], [1], [], [], []],
       [None, None, None, 1, None, 2])])

P("daily-temperatures", 739, "Daily Temperatures", T, "Medium",
  "dailyTemperatures(temperatures: List[int]) -> List[int]", """
Given daily `temperatures`, return a list where position `i` holds how many days you'd wait after day `i` for a warmer day. Use `0` if a warmer day never comes.

**Constraints**
- `1 <= len(temperatures) <= 100,000`
""", [(([73, 74, 75, 71, 69, 72, 76, 73],), [1, 1, 4, 2, 1, 1, 0, 0]), (([30, 40, 50, 60],), [1, 1, 1, 0]),
      (([30, 60, 90],), [1, 1, 0]), (([50, 50],), [0, 0]), (([90] * 30000,), [0] * 30000)])

# ---------------------------------------------------------------- Binary Search
T = "Binary Search"
P("binary-search", 704, "Binary Search", T, "Easy", "search(nums: List[int], target: int) -> int", """
`nums` is sorted in ascending order and has no duplicates. Return the index of `target`, or `-1` if it isn't there. Your solution must run in `O(log n)` time.

**Constraints**
- `1 <= len(nums) <= 10,000`
""", [(([-1, 0, 3, 5, 9, 12], 9), 4), (([-1, 0, 3, 5, 9, 12], 2), -1), (([5], 5), 0), (([1, 3], 3), 1),
      (([1, 3], 0), -1)])

P("find-minimum-in-rotated-sorted-array", 153, "Find Minimum in Rotated Sorted Array", T, "Medium",
  "findMin(nums: List[int]) -> int", """
A sorted list of distinct integers was rotated some number of times, so `[1,2,3,4,5]` might now be `[4,5,1,2,3]`. Return its smallest element in `O(log n)` time.

**Constraints**
- `1 <= len(nums) <= 5,000`
""", [(([3, 4, 5, 1, 2],), 1), (([4, 5, 6, 7, 0, 1, 2],), 0), (([11, 13, 15, 17],), 11), (([2, 1],), 1),
      (([1],), 1)])

P("search-in-rotated-sorted-array", 33, "Search in Rotated Sorted Array", T, "Medium",
  "search(nums: List[int], target: int) -> int", """
A sorted list of distinct integers may have been rotated at an unknown position. Return the index of `target` in it, or `-1` if it's missing. Your solution must run in `O(log n)` time.

**Constraints**
- `1 <= len(nums) <= 5,000`
""", [(([4, 5, 6, 7, 0, 1, 2], 0), 4), (([4, 5, 6, 7, 0, 1, 2], 3), -1), (([1], 0), -1), (([3, 1], 1), 1),
      (([5, 1, 3], 5), 0), (([1, 3, 5], 5), 2)])

# ---------------------------------------------------------------- Linked List
T = "Linked List"
P("reverse-linked-list", 206, "Reverse Linked List", T, "Easy",
  "reverseList(head: Optional[ListNode]) -> Optional[ListNode]", """
Given the `head` of a singly linked list, reverse the list and return its new head. Tests show linked lists as plain lists.

**Constraints**
- `0 <= number of nodes <= 5,000`

**Follow-up:** can you write it both iteratively and recursively?
""", [(([1, 2, 3, 4, 5],), [5, 4, 3, 2, 1]), (([1, 2],), [2, 1]), (([],), []), (([9],), [9])],
  args=["list"], ret="list")

P("merge-two-sorted-lists", 21, "Merge Two Sorted Lists", T, "Easy",
  "mergeTwoLists(list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]", """
Given the heads of two sorted linked lists, splice them into one sorted linked list and return its head.

**Constraints**
- `0 <= number of nodes in each list <= 50`
""", [(([1, 2, 4], [1, 3, 4]), [1, 1, 2, 3, 4, 4]), (([], []), []), (([], [0]), [0]), (([5], [1, 2]), [1, 2, 5])],
  args=["list", "list"], ret="list")

P("remove-nth-node-from-end-of-list", 19, "Remove Nth Node From End of List", T, "Medium",
  "removeNthFromEnd(head: Optional[ListNode], n: int) -> Optional[ListNode]", """
Given the `head` of a linked list, remove the `n`th node counting from the end and return the head.

**Constraints**
- `1 <= n <= number of nodes <= 30`

**Follow-up:** can you do it in one pass?
""", [(([1, 2, 3, 4, 5], 2), [1, 2, 3, 5]), (([1], 1), []), (([1, 2], 1), [1]), (([1, 2], 2), [2])],
  args=["list", "json"], ret="list")

D("lru-cache", 146, "LRU Cache", T, "Medium", "LRUCache", """class LRUCache:

    def __init__(self, capacity: int):


    def get(self, key: int) -> int:


    def put(self, key: int, value: int) -> None:

""", """
Design a cache with a fixed `capacity` that evicts the least recently used key when it's full.

- `get(key)` returns the key's value, or `-1` if it's missing.
- `put(key, value)` inserts or updates a key. If that goes over capacity, evict the least recently used key.

Both `get` and `put` count as using a key, and both must run in `O(1)` average time.
""", [(["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"],
       [[2], [1, 1], [2, 2], [1], [3, 3], [2], [4, 4], [1], [3], [4]],
       [None, None, None, 1, None, -1, None, -1, 3, 4]),
      (["LRUCache", "put", "get", "put", "get", "get"], [[1], [2, 1], [2], [3, 2], [2], [3]],
       [None, None, 1, None, -1, 2]),
      (["LRUCache", "put", "put", "put", "put", "get", "get"],
       [[2], [2, 1], [1, 1], [2, 3], [4, 1], [1], [2]], [None, None, None, None, None, -1, 3])])

# ---------------------------------------------------------------- Trees
T = "Trees"
P("invert-binary-tree", 226, "Invert Binary Tree", T, "Easy",
  "invertTree(root: Optional[TreeNode]) -> Optional[TreeNode]", """
Given the `root` of a binary tree, mirror the tree left to right and return its root. Tests show trees as level-order lists, with `None` for missing children.

**Constraints**
- `0 <= number of nodes <= 100`
""", [(([4, 2, 7, 1, 3, 6, 9],), [4, 7, 2, 9, 6, 3, 1]), (([2, 1, 3],), [2, 3, 1]), (([],), []),
      (([1, 2],), [1, None, 2])], args=["tree"], ret="tree")

P("maximum-depth-of-binary-tree", 104, "Maximum Depth of Binary Tree", T, "Easy",
  "maxDepth(root: Optional[TreeNode]) -> int", """
Given the `root` of a binary tree, return the number of nodes on the longest path from the root down to a leaf.

**Constraints**
- `0 <= number of nodes <= 10,000`
""", [(([3, 9, 20, None, None, 15, 7],), 3), (([1, None, 2],), 2), (([],), 0), (([1],), 1)], args=["tree"])

P("binary-tree-level-order-traversal", 102, "Binary Tree Level Order Traversal", T, "Medium",
  "levelOrder(root: Optional[TreeNode]) -> List[List[int]]", """
Given the `root` of a binary tree, return its node values level by level from the top, with each level read left to right.

**Constraints**
- `0 <= number of nodes <= 2,000`
""", [(([3, 9, 20, None, None, 15, 7],), [[3], [9, 20], [15, 7]]), (([1],), [[1]]), (([],), []),
      (([1, 2, 3, 4, None, None, 5],), [[1], [2, 3], [4, 5]])], args=["tree"])

P("validate-binary-search-tree", 98, "Validate Binary Search Tree", T, "Medium",
  "isValidBST(root: Optional[TreeNode]) -> bool", """
Given the `root` of a binary tree, decide whether it's a valid binary search tree: for every node, everything in its left subtree is strictly smaller and everything in its right subtree is strictly larger.

**Constraints**
- `1 <= number of nodes <= 10,000`
""", [(([2, 1, 3],), True), (([5, 1, 4, None, None, 3, 6],), False), (([2, 2, 2],), False),
      (([5, 4, 6, None, None, 3, 7],), False), (([0],), True)], args=["tree"])

# ---------------------------------------------------------------- Heap
T = "Heap / Priority Queue"
P("kth-largest-element-in-an-array", 215, "Kth Largest Element in an Array", T, "Medium",
  "findKthLargest(nums: List[int], k: int) -> int", """
Return the `k`th largest element of `nums` in sorted order. Duplicates count separately.

Can you do it without fully sorting the list?

**Constraints**
- `1 <= k <= len(nums) <= 100,000`
""", [(([3, 2, 1, 5, 6, 4], 2), 5), (([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), 4), (([1], 1), 1), (([7, 7, 7], 3), 7),
      (([-1, -5], 2), -5)])

P("k-closest-points-to-origin", 973, "K Closest Points to Origin", T, "Medium",
  "kClosest(points: List[List[int]], k: int) -> List[List[int]]", """
Each entry in `points` is an `[x, y]` coordinate. Return the `k` points closest to the origin by straight-line distance, in any order. The answer is guaranteed to be unique.

**Constraints**
- `1 <= k <= len(points) <= 10,000`
""", [(([[1, 3], [-2, 2]], 1), [[-2, 2]]), (([[3, 3], [5, -1], [-2, 4]], 2), [[3, 3], [-2, 4]]),
      (([[0, 0]], 1), [[0, 0]]), (([[9, 9], [1, 0], [0, 2]], 2), [[1, 0], [0, 2]])], cmp="unordered")

# ---------------------------------------------------------------- Backtracking
T = "Backtracking"
P("subsets", 78, "Subsets", T, "Medium", "subsets(nums: List[int]) -> List[List[int]]", """
Given a list `nums` of distinct integers, return every possible subset, including the empty one, in any order and without duplicates.

**Constraints**
- `1 <= len(nums) <= 10`
""", [(([1, 2, 3],), [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]), (([0],), [[], [0]]),
      (([5, -5],), [[], [5], [-5], [5, -5]])], cmp="unordered_deep")

P("combination-sum", 39, "Combination Sum", T, "Medium",
  "combinationSum(candidates: List[int], target: int) -> List[List[int]]", """
Given a list of distinct positive integers `candidates` and a `target`, return every unique combination that sums to `target`. You can reuse a candidate any number of times. Order doesn't matter.

**Constraints**
- `1 <= len(candidates) <= 30`
- `2 <= candidates[i] <= 40`, `1 <= target <= 40`
""", [(([2, 3, 6, 7], 7), [[2, 2, 3], [7]]), (([2, 3, 5], 8), [[2, 2, 2, 2], [2, 3, 3], [3, 5]]), (([2], 1), []),
      (([3], 9), [[3, 3, 3]])], cmp="unordered_deep")

# ---------------------------------------------------------------- Graphs
T = "Graphs"
P("number-of-islands", 200, "Number of Islands", T, "Medium", "numIslands(grid: List[List[str]]) -> int", """
`grid` is a map where `"1"` is land and `"0"` is water. An island is a group of land cells connected horizontally or vertically. Return the number of islands.

**Constraints**
- `1 <= rows, cols <= 300`
""", [(([list("11110"), list("11010"), list("11000"), list("00000")],), 1),
      (([list("11000"), list("11000"), list("00100"), list("00011")],), 3), (([["0"]],), 0), (([["1"]],), 1),
      (([list("101"), list("010"), list("101")],), 5)])

P("course-schedule", 207, "Course Schedule", T, "Medium",
  "canFinish(numCourses: int, prerequisites: List[List[int]]) -> bool", """
Courses are numbered `0` to `numCourses - 1`. Each `[a, b]` in `prerequisites` means you must take course `b` before course `a`. Return `True` if it's possible to finish every course.

**Constraints**
- `1 <= numCourses <= 2,000`
- `0 <= len(prerequisites) <= 5,000`
""", [((2, [[1, 0]]), True), ((2, [[1, 0], [0, 1]]), False), ((1, []), True),
      ((4, [[1, 0], [2, 0], [3, 1], [3, 2]]), True), ((3, [[0, 1], [1, 2], [2, 0]]), False)])

# ---------------------------------------------------------------- Dynamic Programming
T = "1-D Dynamic Programming"
P("climbing-stairs", 70, "Climbing Stairs", T, "Easy", "climbStairs(n: int) -> int", """
A staircase has `n` steps, and you can climb `1` or `2` at a time. Return the number of different ways to reach the top.

**Constraints**
- `1 <= n <= 45`
""", [((2,), 2), ((3,), 3), ((1,), 1), ((10,), 89), ((45,), 1836311903)])

P("house-robber", 198, "House Robber", T, "Medium", "rob(nums: List[int]) -> int", """
`nums[i]` is the amount of money in house `i` along a street. You can't take from two houses next to each other. Return the most money you can collect.

**Constraints**
- `1 <= len(nums) <= 100`
""", [(([1, 2, 3, 1],), 4), (([2, 7, 9, 3, 1],), 12), (([2, 1, 1, 2],), 4), (([5],), 5), (([0] * 100,), 0)])

P("coin-change", 322, "Coin Change", T, "Medium", "coinChange(coins: List[int], amount: int) -> int", """
Given coin values `coins` with an unlimited supply of each, return the fewest coins needed to make exactly `amount`. Return `-1` if it can't be done.

**Constraints**
- `1 <= len(coins) <= 12`
- `0 <= amount <= 10,000`
""", [(([1, 2, 5], 11), 3), (([2], 3), -1), (([1], 0), 0), (([1, 3, 4], 6), 2), (([186, 419, 83, 408], 6249), 20)])

P("longest-increasing-subsequence", 300, "Longest Increasing Subsequence", T, "Medium",
  "lengthOfLIS(nums: List[int]) -> int", """
Return the length of the longest strictly increasing subsequence of `nums`. A subsequence keeps the original order but can skip elements.

**Constraints**
- `1 <= len(nums) <= 2,500`

**Follow-up:** can you reach `O(n log n)`?
""", [(([10, 9, 2, 5, 3, 7, 101, 18],), 4), (([0, 1, 0, 3, 2, 3],), 4), (([7, 7, 7],), 1), (([4],), 1),
      (([4, 10, 4, 3, 8, 9],), 3)])

# ---------------------------------------------------------------- Greedy
T = "Greedy"
P("maximum-subarray", 53, "Maximum Subarray", T, "Medium", "maxSubArray(nums: List[int]) -> int", """
Return the largest sum of any non-empty contiguous part of `nums`.

**Constraints**
- `1 <= len(nums) <= 100,000`
""", [(([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6), (([1],), 1), (([5, 4, -1, 7, 8],), 23), (([-3, -1, -2],), -1),
      (([1] * 30000,), 30000)])

P("jump-game", 55, "Jump Game", T, "Medium", "canJump(nums: List[int]) -> bool", """
You start at index `0`, and `nums[i]` is the farthest you can jump forward from index `i`. Return `True` if you can reach the last index.

**Constraints**
- `1 <= len(nums) <= 10,000`
""", [(([2, 3, 1, 1, 4],), True), (([3, 2, 1, 0, 4],), False), (([0],), True), (([0, 1],), False),
      (([2, 0, 0],), True)])

# ---------------------------------------------------------------- Intervals
T = "Intervals"
P("merge-intervals", 56, "Merge Intervals", T, "Medium",
  "merge(intervals: List[List[int]]) -> List[List[int]]", """
Each interval is `[start, end]`. Merge all the overlapping intervals and return the result in any order. Intervals that only touch, such as `[1,4]` and `[4,5]`, count as overlapping.

**Constraints**
- `1 <= len(intervals) <= 10,000`
""", [(([[1, 3], [2, 6], [8, 10], [15, 18]],), [[1, 6], [8, 10], [15, 18]]), (([[1, 4], [4, 5]],), [[1, 5]]),
      (([[1, 4], [2, 3]],), [[1, 4]]), (([[4, 7], [1, 4]],), [[1, 7]]), (([[1, 2]],), [[1, 2]])], cmp="unordered")

# ---------------------------------------------------------------- Bit Manipulation
T = "Bit Manipulation"
P("single-number", 136, "Single Number", T, "Easy", "singleNumber(nums: List[int]) -> int", """
Every value in `nums` appears exactly twice, except for one that appears once. Return that one in `O(n)` time using `O(1)` extra space.

**Constraints**
- `1 <= len(nums) <= 30,000`
""", [(([2, 2, 1],), 1), (([4, 1, 2, 1, 2],), 4), (([1],), 1), (([-1, -1, -2],), -2)])

# ---------------------------------------------------------------- the rest, then roadmap order
import bank.dynamic  # noqa: E402,F401
import bank.graphs  # noqa: E402,F401
import bank.linear  # noqa: E402,F401
import bank.maths  # noqa: E402,F401
import bank.nodes  # noqa: E402,F401
import bank.search  # noqa: E402,F401

# extra_tests: chosen because planted bugs slipped past the ones written with each problem.
# more_tests: edge cases and random cases written by tests/make_tests.py.
for _file in ("extra_tests.json", "more_tests.json"):
    _path = Path(__file__).parent / "bank" / _file
    _extra = json.loads(_path.read_text("utf-8")) if _path.exists() else {}
    for _p in PROBLEMS:
        _p["tests"] += _extra.get(_p["id"], [])

_position = {row[0]: i for i, row in enumerate(r for rows in ROADMAP.values() for r in rows)}
PROBLEMS.sort(key=lambda p: _position[p["id"]])
