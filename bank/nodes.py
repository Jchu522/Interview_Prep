"""Binary Search, Linked List, Trees, Tries. Contains solutions."""
from problem_format import LIST_DEF, TREE_DEF, A, C

# ---------------------------------------------------------------- Binary Search
A("search-insert-position", "searchInsert(nums: List[int], target: int) -> int",
  "`nums` is sorted and has no duplicates. Return the index of `target`, or the index where it would go to keep the list sorted. Your solution must run in `O(log n)` time.",
  "1 <= len(nums) <= 10,000",
  [(([1, 3, 5, 6], 5), 2), (([1, 3, 5, 6], 2), 1), (([1, 3, 5, 6], 7), 4), (([1], 0), 0), (([1, 3], 3), 1)], "return bisect_left(nums, target)")

A("guess-number-higher-or-lower", "guessNumber(n: int) -> int", """
A number called `pick` was chosen between `1` and `n`. Find it by calling the ready-made function `guess(num)`, which returns:

- `-1` if your guess is too high
- `1` if your guess is too low
- `0` if you're right

The tests list `pick`, but your function only receives `n`.""", "1 <= n <= 2^31 - 1",
  [((10, 6), 6), ((1, 1), 1), ((2, 1), 1), ((2147483647, 2147483647), 2147483647), ((2147483647, 1702766719), 1702766719)],
  "l, r = 1, n\nwhile l < r:\n    m = (l + r) // 2\n    if guess(m) > 0: l = m + 1\n    else: r = m\nreturn l", params=["n", "pick"], adapter="guess")

A("sqrtx", "mySqrt(x: int) -> int",
  "Return the square root of `x`, rounded down to a whole number. Don't use built-in power or square-root functions.", "0 <= x <= 2^31 - 1",
  [((4,), 2), ((8,), 2), ((0,), 0), ((1,), 1), ((2147395600,), 46340), ((2147395599,), 46339)],
  "l, r = 0, x\nwhile l < r:\n    m = (l + r + 1) // 2\n    if m * m <= x: l = m\n    else: r = m - 1\nreturn l")

A("search-a-2d-matrix", "searchMatrix(matrix: List[List[int]], target: int) -> bool",
  "Each row of `matrix` is sorted, and each row starts with a value larger than the last one of the row above. Return `True` if `target` is in it. Aim for `O(log(rows * cols))` time.",
  "1 <= rows, cols <= 100",
  [(([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3), True), (([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13), False), (([[1]], 1), True), (([[1], [3]], 3), True), (([[1, 2]], 0), False)],
  "return any(row[0] <= target <= row[-1] and target in row for row in matrix)")

A("koko-eating-bananas", "minEatingSpeed(piles: List[int], h: int) -> int", """
Koko has piles of bananas and `h` hours to finish them all. She picks an eating speed `k`. Each hour she eats up to `k` bananas from one pile; if the pile has fewer, she finishes it and waits for the next hour.

Return the smallest whole number `k` that lets her finish in time.""", "1 <= len(piles) <= 10,000; len(piles) <= h; 1 <= piles[i] <= 10^9",
  [(([3, 6, 7, 11], 8), 4), (([30, 11, 23, 4, 20], 5), 30), (([30, 11, 23, 4, 20], 6), 23), (([1], 5), 1), (([1000000000], 2), 500000000)],
  "l, r = 1, max(piles)\nwhile l < r:\n    m = (l + r) // 2\n    if sum((p + m - 1) // m for p in piles) <= h: r = m\n    else: l = m + 1\nreturn l")

A("capacity-to-ship-packages-within-d-days", "shipWithinDays(weights: List[int], days: int) -> int",
  "Packages must be shipped in the order given by `weights`. Each day one ship leaves, carrying no more than its capacity. Return the smallest capacity that ships everything within `days` days.",
  "1 <= days <= len(weights) <= 50,000",
  [(([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5), 15), (([3, 2, 2, 4, 1, 4], 3), 6), (([1, 2, 3, 1, 1], 4), 3), (([5], 1), 5), (([2, 2], 1), 4)], """l, r = max(weights), sum(weights)
while l < r:
    m, d, s = (l + r) // 2, 1, 0
    for w in weights:
        if s + w > m: d += 1; s = 0
        s += w
    if d <= days: r = m
    else: l = m + 1
return l""")

A("search-in-rotated-sorted-array-ii", "search(nums: List[int], target: int) -> bool",
  "A sorted list that may contain duplicates was rotated at an unknown position. Return `True` if `target` is in it. Skip as much of the list as you can.", "1 <= len(nums) <= 5,000",
  [(([2, 5, 6, 0, 0, 1, 2], 0), True), (([2, 5, 6, 0, 0, 1, 2], 3), False), (([1, 0, 1, 1, 1], 0), True), (([1], 1), True), (([1, 1, 1], 2), False), (([3, 1], 1), True)], """l, r = 0, len(nums) - 1
while l <= r:
    m = (l + r) // 2
    if nums[m] == target: return True
    if nums[l] == nums[m]: l += 1
    elif nums[l] < nums[m]:
        if nums[l] <= target < nums[m]: r = m - 1
        else: l = m + 1
    elif nums[m] < target <= nums[r]: l = m + 1
    else: r = m - 1
return False""")

C("time-based-key-value-store", "TimeMap", ["__init__()", "set(key: str, value: str, timestamp: int) -> None", "get(key: str, timestamp: int) -> str"], """
Design a store that remembers every value a key has had.

- `set(key, value, timestamp)` saves the value at that time. Timestamps always increase.
- `get(key, timestamp)` returns the value saved most recently at or before `timestamp`, or `""` if there isn't one.""", "at most 200,000 calls",
  ["TimeMap(); set('foo', 'bar', 1); get('foo', 1)->'bar'; get('foo', 3)->'bar'; set('foo', 'bar2', 4); get('foo', 4)->'bar2'; get('foo', 5)->'bar2'",
   "TimeMap(); get('a', 1)->''; set('a', 'x', 5); get('a', 4)->''; get('a', 5)->'x'", "TimeMap(); set('a', 'p', 1); set('b', 'q', 2); set('a', 'r', 3); get('a', 2)->'p'; get('b', 9)->'q'; get('a', 3)->'r'"],
  """class TimeMap:
    def __init__(self): self.d = defaultdict(list)
    def set(self, k, v, t): self.d[k].append((t, v))
    def get(self, k, t):
        i = bisect_right(self.d[k], t, key=lambda p: p[0])
        return self.d[k][i-1][1] if i else \"\"""")

A("split-array-largest-sum", "splitArray(nums: List[int], k: int) -> int",
  "Cut `nums` into `k` non-empty contiguous parts so that the largest part sum is as small as possible. Return that sum.", "1 <= len(nums) <= 1,000; 1 <= k <= min(50, len(nums)); nums[i] >= 0",
  [(([7, 2, 5, 10, 8], 2), 18), (([1, 2, 3, 4, 5], 2), 9), (([1, 4, 4], 3), 4), (([5], 1), 5), (([2, 3, 1, 1, 1, 1, 1], 5), 3)], """l, r = max(nums), sum(nums)
while l < r:
    m, d, s = (l + r) // 2, 1, 0
    for w in nums:
        if s + w > m: d += 1; s = 0
        s += w
    if d <= k: r = m
    else: l = m + 1
return l""")

A("median-of-two-sorted-arrays", "findMedianSortedArrays(nums1: List[int], nums2: List[int]) -> float", """
Return the median of all the values in two sorted lists combined. With an even number of values, the median is the average of the middle two.

Aim for `O(log(m + n))` time.""", "0 <= len(nums1), len(nums2) <= 1,000; at least one value in total",
  [(([1, 3], [2]), 2.0), (([1, 2], [3, 4]), 2.5), (([], [1]), 1.0), (([5, 6], [1, 2, 3]), 3.0), (([1, 1], [1, 1]), 1.0), (([-5], [7]), 1.0)],
  "a = sorted(nums1 + nums2); n = len(a)\nreturn (a[n//2] + a[(n-1)//2]) / 2", cmp="float")

A("find-in-mountain-array", "findInMountainArray(target: int, mountainArr: 'MountainArray') -> int", """
A mountain array rises strictly to one peak and then falls strictly. Return the smallest index holding `target`, or `-1` if it's missing.

You can't see the array directly. `mountainArr` has two methods: `get(index)` returns one value and `length()` returns the size. You may call `get` at most 100 times.""",
  "3 <= length <= 10,000",
  [((3, [1, 2, 3, 4, 5, 3, 1]), 2), ((3, [0, 1, 2, 4, 2, 1]), -1), ((1, [0, 5, 3, 1]), 3), ((5, [1, 5, 2]), 1), ((0, [1, 2, 0]), 2), ((7, list(range(5000)) + list(range(4998, 0, -1))), 7)],
  """a = mountainArr; l, r = 0, a.length() - 1
while l < r:
    m = (l + r) // 2
    if a.get(m) < a.get(m + 1): l = m + 1
    else: r = m
def find(l, r, sign):
    while l < r:
        m = (l + r) // 2
        if sign * a.get(m) < sign * target: l = m + 1
        else: r = m
    return l if a.get(l) == target else -1
peak = l; i = find(0, peak, 1)
return i if i >= 0 else find(peak, a.length() - 1, -1)""", adapter="mountain")

# ---------------------------------------------------------------- Linked List
A("linked-list-cycle", "hasCycle(head: Optional[ListNode]) -> bool", """
Return `True` if following `next` pointers from `head` would go round forever.

The tests show the values and `pos`, the index that the last node links back to (`-1` for no cycle). Your function only receives `head`.

**Follow-up:** can you use `O(1)` memory?""", "0 <= number of nodes <= 10,000",
  [(([3, 2, 0, -4], 1), True), (([1, 2], 0), True), (([1], -1), False), (([], -1), False), (([1, 1, 1], -1), False), (([1], 0), True)],
  "s = f = head\nwhile f and f.next:\n    s, f = s.next, f.next.next\n    if s is f: return True\nreturn False", args=["list"], params=["head", "pos"], adapter="cycle")

A("reorder-list", "reorderList(head: Optional[ListNode]) -> None", """
Rearrange a linked list so it goes: first node, last node, second node, second-to-last node, and so on. Relink the nodes in place instead of changing their values. Return nothing.""",
  "1 <= number of nodes <= 50,000",
  [(([1, 2, 3, 4],), [1, 4, 2, 3]), (([1, 2, 3, 4, 5],), [1, 5, 2, 4, 3]), (([1],), [1]), (([1, 2],), [1, 2])],
  "q = deque()\nwhile head: q.append(head); head = head.next\nt = ListNode()\nwhile q:\n    t.next = q.popleft(); t = t.next\n    if q: t.next = q.pop(); t = t.next\nt.next = None", args=["list"], inplace=0)

A("copy-list-with-random-pointer", "copyRandomList(head: 'Optional[Node]') -> 'Optional[Node]'", """
Each node in a linked list has a `val`, a `next` pointer, and a `random` pointer to any node in the list or `None`. Build a complete copy made only of new nodes, and return its head.

Tests show each node as `[val, index]`, where `index` is the position its `random` pointer leads to.""", "0 <= number of nodes <= 1,000",
  [(([[7, None], [13, 0], [11, 4], [10, 2], [1, 0]],), [[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]), (([[1, 1], [2, 1]],), [[1, 1], [2, 1]]), (([],), []), (([[3, None], [3, 0], [3, None]],), [[3, None], [3, 0], [3, None]])],
  "class Solution:\n    def copyRandomList(self, head):\n        new, n = {None: None}, head\n        while n: new[n] = Node(n.val); n = n.next\n        for n, c in new.items():\n            if n: c.next, c.random = new[n.next], new[n.random]\n        return new[head]", adapter="random_list",
  starter="""# class Node:
#     def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
#         self.val = x
#         self.next = next
#         self.random = random

class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':

""")

A("add-two-numbers", "addTwoNumbers(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]",
  "Two linked lists each hold a non-negative number, one digit per node, with the ones digit first. Return their sum as a linked list in the same form.", "1 <= number of nodes in each list <= 100",
  [(([2, 4, 3], [5, 6, 4]), [7, 0, 8]), (([0], [0]), [0]), (([9, 9, 9, 9], [9, 9]), [8, 9, 0, 0, 1]), (([5], [5]), [0, 1])],
  "d = t = ListNode(); c = 0\nwhile l1 or l2 or c:\n    c += (l1.val if l1 else 0) + (l2.val if l2 else 0)\n    t.next = t = ListNode(c % 10); c //= 10\n    l1, l2 = l1 and l1.next, l2 and l2.next\nreturn d.next".replace("t.next = t = ListNode(c % 10)", "t.next = ListNode(c % 10); t = t.next"),
  args=["list", "list"], ret="list")

A("find-the-duplicate-number", "findDuplicate(nums: List[int]) -> int", """
`nums` has `n + 1` numbers, each between `1` and `n`. Exactly one value repeats, possibly several times. Return it.

Don't change `nums`, and use only constant extra space.""", "1 <= n <= 100,000",
  [(([1, 3, 4, 2, 2],), 2), (([3, 1, 3, 4, 2],), 3), (([1, 1],), 1), (([2, 2, 2, 2],), 2), ((list(range(1, 20001)) + [20000],), 20000)],
  "s = f = 0\nwhile True:\n    s, f = nums[s], nums[nums[f]]\n    if s == f: break\ns = 0\nwhile s != f: s, f = nums[s], nums[f]\nreturn s")

A("reverse-linked-list-ii", "reverseBetween(head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]", """
Reverse only the nodes from position `left` to position `right`, counting from 1, and return the head.

**Follow-up:** can you do it in one pass?""", "1 <= left <= right <= number of nodes <= 500",
  [(([1, 2, 3, 4, 5], 2, 4), [1, 4, 3, 2, 5]), (([5], 1, 1), [5]), (([1, 2, 3], 1, 3), [3, 2, 1]), (([1, 2, 3], 1, 2), [2, 1, 3])],
  "d = p = ListNode(0, head)\nfor _ in range(left - 1): p = p.next\nc = p.next\nfor _ in range(right - left): m = c.next; c.next = m.next; m.next = p.next; p.next = m\nreturn d.next", args=["list", "json", "json"], ret="list")

C("design-circular-queue", "MyCircularQueue", ["__init__(k: int)", "enQueue(value: int) -> bool", "deQueue() -> bool", "Front() -> int", "Rear() -> int", "isEmpty() -> bool", "isFull() -> bool"], """
Design a first-in, first-out queue with room for `k` values, reusing freed space. Don't use a built-in queue.

- `enQueue(value)` and `deQueue()` return whether they worked. They fail when the queue is full or empty.
- `Front()` and `Rear()` return the first and last value, or `-1` if the queue is empty.
- `isEmpty()` and `isFull()` report the state.""", "1 <= k <= 1,000; at most 3,000 calls",
  ["MyCircularQueue(3); enQueue(1)->True; enQueue(2)->True; enQueue(3)->True; enQueue(4)->False; Rear()->3; isFull()->True; deQueue()->True; enQueue(4)->True; Rear()->4",
   "MyCircularQueue(1); isEmpty()->True; Front()->-1; Rear()->-1; deQueue()->False; enQueue(5)->True; Front()->5; isFull()->True", "MyCircularQueue(2); enQueue(1)->True; enQueue(2)->True; deQueue()->True; Front()->2; enQueue(3)->True; deQueue()->True; Front()->3; Rear()->3"],
  """class MyCircularQueue:
    def __init__(self, k): self.k, self.q = k, []
    def enQueue(self, v):
        if self.isFull(): return False
        self.q.append(v); return True
    def deQueue(self):
        if not self.q: return False
        self.q.pop(0); return True
    def Front(self): return self.q[0] if self.q else -1
    def Rear(self): return self.q[-1] if self.q else -1
    def isEmpty(self): return not self.q
    def isFull(self): return len(self.q) == self.k""")

C("lfu-cache", "LFUCache", ["__init__(capacity: int)", "get(key: int) -> int", "put(key: int, value: int) -> None"], """
Design a cache with a fixed `capacity` that evicts the least frequently used key when it's full.

- `get(key)` returns the value, or `-1` if the key is missing.
- `put(key, value)` inserts or updates the key. If the cache is full, first evict the key used the fewest times, choosing the least recently used one if there's a tie.

A key's use count starts at 1 when it's inserted, and each later `get` or `put` on it adds 1. Both operations must run in `O(1)` average time.""", "1 <= capacity <= 10,000; at most 200,000 calls",
  ["LFUCache(2); put(1, 1); put(2, 2); get(1)->1; put(3, 3); get(2)->-1; get(3)->3; put(4, 4); get(1)->-1; get(3)->3; get(4)->4", "LFUCache(1); put(1, 5); get(1)->5; put(2, 6); get(1)->-1; get(2)->6",
   "LFUCache(2); put(1, 1); put(2, 2); put(1, 9); put(3, 3); get(2)->-1; get(1)->9; get(3)->3"],
  """class LFUCache:
    def __init__(self, c): self.c, self.v, self.f, self.b, self.m = c, {}, {}, defaultdict(OrderedDict), 0
    def get(self, k):
        if k not in self.v: return -1
        f = self.f[k]; del self.b[f][k]
        if not self.b[f] and self.m == f: self.m += 1
        self.f[k] = f + 1; self.b[f + 1][k] = 1
        return self.v[k]
    def put(self, k, v):
        if k in self.v: self.get(k); self.v[k] = v; return
        if len(self.v) == self.c: o, _ = self.b[self.m].popitem(last=False); del self.v[o], self.f[o]
        self.v[k], self.f[k], self.m = v, 1, 1; self.b[1][k] = 1""")

A("merge-k-sorted-lists", "mergeKLists(lists: List[Optional[ListNode]]) -> Optional[ListNode]",
  "Each entry in `lists` is the head of a sorted linked list. Merge them all into one sorted linked list and return its head.", "0 <= len(lists) <= 10,000; at most 10,000 nodes in total",
  [(([[1, 4, 5], [1, 3, 4], [2, 6]],), [1, 1, 2, 3, 4, 4, 5, 6]), (([],), []), (([[]],), []), (([[], [1], [-1, 2]],), [-1, 1, 2]), (([[5]],), [5])],
  "v = []\nfor n in lists:\n    while n: v.append(n.val); n = n.next\nh = None\nfor x in sorted(v, reverse=True): h = ListNode(x, h)\nreturn h", args=["lists"], ret="list")

A("reverse-nodes-in-k-group", "reverseKGroup(head: Optional[ListNode], k: int) -> Optional[ListNode]", """
Reverse the linked list `k` nodes at a time and return the new head. If fewer than `k` nodes are left at the end, leave them as they are. Relink nodes instead of changing their values.

**Follow-up:** can you use `O(1)` extra memory?""", "1 <= k <= number of nodes <= 5,000",
  [(([1, 2, 3, 4, 5], 2), [2, 1, 4, 3, 5]), (([1, 2, 3, 4, 5], 3), [3, 2, 1, 4, 5]), (([1], 1), [1]), (([1, 2], 2), [2, 1]), (([1, 2, 3, 4], 1), [1, 2, 3, 4])],
  "n, c = head, 0\nwhile n and c < k: n = n.next; c += 1\nif c < k: return head\nprev = self.reverseKGroup(n, k)\nfor _ in range(k): head.next, prev, head = prev, head, head.next\nreturn prev", args=["list", "json"], ret="list")

# ---------------------------------------------------------------- Trees
ORDERS = {"inorder": ("Left subtree, then the node, then the right subtree", "go(n.left); out.append(n.val); go(n.right)", [1, 3, 2], [4, 2, 5, 1, 3]),
          "preorder": ("The node, then its left subtree, then its right subtree", "out.append(n.val); go(n.left); go(n.right)", [1, 2, 3], [1, 2, 4, 5, 3]),
          "postorder": ("Left subtree, then the right subtree, then the node", "go(n.left); go(n.right); out.append(n.val)", [3, 2, 1], [4, 5, 2, 3, 1])}
for _name, (_how, _body, _e1, _e2) in ORDERS.items():
    A(f"binary-tree-{_name}-traversal", f"{_name}Traversal(root: Optional[TreeNode]) -> List[int]", f"""
Return the values of a binary tree in {_name}: {_how[0].lower() + _how[1:]}.

**Follow-up:** can you do it with a loop instead of recursion?""", "0 <= number of nodes <= 100",
      [(([1, None, 2, 3],), _e1), (([1, 2, 3, 4, 5],), _e2), (([],), []), (([1],), [1])],
      f"out = []\ndef go(n):\n    if n: {_body}\ngo(root)\nreturn out", args=["tree"])

A("diameter-of-binary-tree", "diameterOfBinaryTree(root: Optional[TreeNode]) -> int",
  "Return the number of edges on the longest path between any two nodes of a binary tree. The path doesn't have to go through the root.", "1 <= number of nodes <= 10,000",
  [(([1, 2, 3, 4, 5],), 3), (([1, 2],), 1), (([1],), 0), (([1, 2, None, 3, 4, 5, None, None, 6],), 4)],
  "best = 0\ndef go(n):\n    nonlocal best\n    if not n: return 0\n    a, b = go(n.left), go(n.right); best = max(best, a + b)\n    return 1 + max(a, b)\ngo(root)\nreturn best", args=["tree"])

A("balanced-binary-tree", "isBalanced(root: Optional[TreeNode]) -> bool",
  "Return `True` if, at every node, the heights of the left and right subtrees differ by at most one.", "0 <= number of nodes <= 5,000",
  [(([3, 9, 20, None, None, 15, 7],), True), (([1, 2, 2, 3, 3, None, None, 4, 4],), False), (([],), True), (([1, 2, None, 3],), False), (([1, 2],), True)],
  "def go(n):\n    if not n: return 0\n    a, b = go(n.left), go(n.right)\n    return -1 if a < 0 or b < 0 or abs(a - b) > 1 else 1 + max(a, b)\nreturn go(root) >= 0", args=["tree"])

A("same-tree", "isSameTree(p: Optional[TreeNode], q: Optional[TreeNode]) -> bool",
  "Return `True` if two binary trees have the same shape and the same values in the same places.", "0 <= number of nodes in each tree <= 100",
  [(([1, 2, 3], [1, 2, 3]), True), (([1, 2], [1, None, 2]), False), (([1, 2, 1], [1, 1, 2]), False), (([], []), True), (([1], []), False)],
  "return p is q if not p or not q else p.val == q.val and self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)", args=["tree", "tree"])

A("subtree-of-another-tree", "isSubtree(root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool",
  "Return `True` if some node of `root`, together with everything below it, is identical to the tree `subRoot`.", "1 <= nodes in root <= 2,000; 1 <= nodes in subRoot <= 1,000",
  [(([3, 4, 5, 1, 2], [4, 1, 2]), True), (([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]), False), (([1], [1]), True), (([1, 2, 3], [1, 2]), False), (([12], [2]), False)],
  "def s(n): return f'({n.val}{s(n.left)}{s(n.right)})' if n else '-'\nreturn s(subRoot) in s(root)", args=["tree", "tree"])

A("lowest-common-ancestor-of-a-binary-search-tree", "lowestCommonAncestor(root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode'", """
Given a binary search tree and two of its nodes, `p` and `q`, return the lowest node that has both of them in its subtree. A node counts as part of its own subtree.

Tests show `p`, `q` and the answer as values, but your function receives and returns nodes.""", "2 <= number of nodes <= 100,000; all values are distinct",
  [(([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8), 6), (([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4), 2), (([2, 1], 2, 1), 2), (([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 5, 3), 4)],
  "class Solution:\n    def lowestCommonAncestor(self, root, p, q):\n        while (root.val - p.val) * (root.val - q.val) > 0: root = root.left if p.val < root.val else root.right\n        return root", adapter="tree_nodes",
  starter=TREE_DEF + """class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':

""")

A("insert-into-a-binary-search-tree", "insertIntoBST(root: Optional[TreeNode], val: int) -> Optional[TreeNode]",
  "Insert `val`, which isn't in the tree yet, into a binary search tree and return the root. Any result that's still a valid search tree is accepted.", "0 <= number of nodes <= 10,000",
  [(([4, 2, 7, 1, 3], 5), [4, 2, 7, 1, 3, 5]), (([40, 20, 60, 10, 30, 50, 70], 25), [40, 20, 60, 10, 30, 50, 70, None, None, 25]), (([], 5), [5]), (([5], 9), [5, None, 9])],
  "if not root: return TreeNode(val)\nif val < root.val: root.left = self.insertIntoBST(root.left, val)\nelse: root.right = self.insertIntoBST(root.right, val)\nreturn root", args=["tree", "json"], ret="tree", cmp="bst")

A("delete-node-in-a-bst", "deleteNode(root: Optional[TreeNode], key: int) -> Optional[TreeNode]",
  "Delete the node with value `key` from a binary search tree, if it's there, and return the root. Any result that's still a valid search tree is accepted.", "0 <= number of nodes <= 10,000; all values are distinct",
  [(([5, 3, 6, 2, 4, None, 7], 3), [5, 4, 6, 2, None, None, 7]), (([5, 3, 6, 2, 4, None, 7], 0), [5, 3, 6, 2, 4, None, 7]), (([], 0), []), (([1], 1), []), (([5, 3, 6, 2, 4, None, 7], 5), [6, 3, 7, 2, 4])], """if not root: return None
if key < root.val: root.left = self.deleteNode(root.left, key)
elif key > root.val: root.right = self.deleteNode(root.right, key)
elif not root.left or not root.right: return root.left or root.right
else:
    n = root.right
    while n.left: n = n.left
    root.val = n.val; root.right = self.deleteNode(root.right, n.val)
return root""", args=["tree", "json"], ret="tree", cmp="bst")

A("binary-tree-right-side-view", "rightSideView(root: Optional[TreeNode]) -> List[int]",
  "Imagine standing to the right of a binary tree. Return the values you can see, from top to bottom: the last node of each level.", "0 <= number of nodes <= 100",
  [(([1, 2, 3, None, 5, None, 4],), [1, 3, 4]), (([1, None, 3],), [1, 3]), (([],), []), (([1, 2, 3, 4],), [1, 3, 4])],
  "out, lv = [], [root] if root else []\nwhile lv: out.append(lv[-1].val); lv = [c for n in lv for c in (n.left, n.right) if c]\nreturn out", args=["tree"])

A("construct-quad-tree", "construct(grid: List[List[int]]) -> 'Node'", """
`grid` is an `n x n` square of `0`s and `1`s, where `n` is a power of 2. Turn it into a quad tree:

- If a square holds a single repeated value, make a leaf: `isLeaf` is `True` and `val` is that value.
- Otherwise, make a node with `isLeaf` set to `False`, split the square into four quarters, and build each one the same way.

Return the root. Tests show a leaf as `0` or `1`, and any other node as `[topLeft, topRight, bottomLeft, bottomRight]`.""", "1 <= n <= 64",
  [(([[0, 1], [1, 0]],), [0, 1, 1, 0]), (([[1, 1], [1, 1]],), 1), (([[0]],), 0), (([[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 0]],), [1, 0, 0, [1, 1, 1, 0]])], """class Solution:
    def construct(self, g):
        if len({v for r in g for v in r}) == 1: return Node(bool(g[0][0]), True)
        h = len(g) // 2
        parts = [[r[a:a+h] for r in rows] for rows in (g[:h], g[h:]) for a in (0, h)]
        return Node(True, False, *[self.construct(p) for p in parts])""", adapter="quad_tree", starter="""# class Node:
#     def __init__(self, val, isLeaf, topLeft, topRight, bottomLeft, bottomRight):
#         self.val = val
#         self.isLeaf = isLeaf
#         self.topLeft = topLeft
#         self.topRight = topRight
#         self.bottomLeft = bottomLeft
#         self.bottomRight = bottomRight

class Solution:
    def construct(self, grid: List[List[int]]) -> 'Node':

""")

A("count-good-nodes-in-binary-tree", "goodNodes(root: TreeNode) -> int",
  "A node is good if no node on the path from the root down to it has a larger value. Return how many good nodes the tree has.", "1 <= number of nodes <= 100,000",
  [(([3, 1, 4, 3, None, 1, 5],), 4), (([3, 3, None, 4, 2],), 3), (([1],), 1), (([5, 4, 3],), 1), (([-1, 0, -2],), 2)],
  "def go(n, m): return 0 if not n else (n.val >= m) + go(n.left, max(m, n.val)) + go(n.right, max(m, n.val))\nreturn go(root, -inf)", args=["tree"])

A("kth-smallest-element-in-a-bst", "kthSmallest(root: Optional[TreeNode], k: int) -> int",
  "Return the `k`th smallest value in a binary search tree, counting from 1.", "1 <= k <= number of nodes <= 10,000",
  [(([3, 1, 4, None, 2], 1), 1), (([5, 3, 6, 2, 4, None, None, 1], 3), 3), (([1], 1), 1), (([2, 1, 3], 3), 3)],
  "def go(n):\n    if n: yield from go(n.left); yield n.val; yield from go(n.right)\nreturn next(islice(go(root), k - 1, None))", args=["tree", "json"])

A("construct-binary-tree-from-preorder-and-inorder-traversal", "buildTree(preorder: List[int], inorder: List[int]) -> Optional[TreeNode]",
  "`preorder` and `inorder` are the two traversals of the same binary tree, whose values are all distinct. Rebuild the tree and return its root.", "1 <= len(preorder) <= 3,000",
  [(([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), [3, 9, 20, None, None, 15, 7]), (([-1], [-1]), [-1]), (([1, 2], [2, 1]), [1, 2]), (([1, 2], [1, 2]), [1, None, 2]), (([1, 2, 4, 3], [4, 2, 1, 3]), [1, 2, 3, 4])],
  "if not preorder: return None\ni = inorder.index(preorder[0])\nreturn TreeNode(preorder[0], self.buildTree(preorder[1:i+1], inorder[:i]), self.buildTree(preorder[i+1:], inorder[i+1:]))", ret="tree")

A("house-robber-iii", "rob(root: Optional[TreeNode]) -> int",
  "Each node of a binary tree is a house holding some money. You can't take from two houses that are directly connected. Return the most money you can collect.", "1 <= number of nodes <= 10,000",
  [(([3, 2, 3, None, 3, None, 1],), 7), (([3, 4, 5, 1, 3, None, 1],), 9), (([4],), 4), (([4, 1, None, 2, None, 3],), 7)],
  "def go(n):\n    if not n: return 0, 0\n    a, b = go(n.left), go(n.right)\n    return n.val + a[1] + b[1], max(a) + max(b)\nreturn max(go(root))", args=["tree"])

A("delete-leaves-with-a-given-value", "removeLeafNodes(root: Optional[TreeNode], target: int) -> Optional[TreeNode]",
  "Delete every leaf whose value is `target`. If that turns a parent into a leaf with value `target`, delete it too, and keep going until there are none left. Return the root.", "1 <= number of nodes <= 3,000",
  [(([1, 2, 3, 2, None, 2, 4], 2), [1, None, 3, None, 4]), (([1, 3, 3, 3, 2], 3), [1, 3, None, None, 2]), (([1, 2, None, 2, None, 2], 2), [1]), (([1, 1, 1], 1), []), (([1], 2), [1])],
  "if not root: return None\nroot.left = self.removeLeafNodes(root.left, target); root.right = self.removeLeafNodes(root.right, target)\nreturn None if root.val == target and not root.left and not root.right else root", args=["tree", "json"], ret="tree")

A("binary-tree-maximum-path-sum", "maxPathSum(root: Optional[TreeNode]) -> int",
  "A path is a chain of connected nodes that visits each node at most once. It needs at least one node and doesn't have to go through the root. Return the largest sum of values along any path.", "1 <= number of nodes <= 30,000",
  [(([1, 2, 3],), 6), (([-10, 9, 20, None, None, 15, 7],), 42), (([-3],), -3), (([2, -1],), 2), (([-2, -1],), -1)],
  "best = -inf\ndef go(n):\n    nonlocal best\n    if not n: return 0\n    a, b = max(0, go(n.left)), max(0, go(n.right)); best = max(best, n.val + a + b)\n    return n.val + max(a, b)\ngo(root)\nreturn best", args=["tree"])

A("serialize-and-deserialize-binary-tree", "serialize(root: Optional[TreeNode]) -> str", """
Write `serialize`, which turns a binary tree into a string, and `deserialize`, which rebuilds the same tree from that string. The string format is up to you.

The tests check that `deserialize(serialize(root))` gives back the same tree. A new object does the rebuilding, so don't store anything on `self`.""", "0 <= number of nodes <= 10,000",
  [(([1, 2, 3, None, None, 4, 5],), [1, 2, 3, None, None, 4, 5]), (([],), []), (([-1, None, 20],), [-1, None, 20]), (([1, 1, None, 1],), [1, 1, None, 1])], """class Codec:
    def serialize(self, n): return f"{n.val} {self.serialize(n.left)} {self.serialize(n.right)}" if n else "#"
    def deserialize(self, s):
        it = iter(s.split())
        def go():
            v = next(it)
            return None if v == "#" else TreeNode(int(v), go(), go())
        return go()""", args=["tree"], adapter="tree_codec", cls="Codec", starter=TREE_DEF + """class Codec:

    def serialize(self, root: Optional[TreeNode]) -> str:


    def deserialize(self, data: str) -> Optional[TreeNode]:

""")

# ---------------------------------------------------------------- Tries
C("implement-trie-prefix-tree", "Trie", ["__init__()", "insert(word: str) -> None", "search(word: str) -> bool", "startsWith(prefix: str) -> bool"], """
Build a trie, a tree that stores words one letter per level.

- `insert(word)` adds a word.
- `search(word)` returns whether that exact word was added.
- `startsWith(prefix)` returns whether any added word begins with `prefix`.""", "1 <= len(word), len(prefix) <= 2,000; at most 30,000 calls",
  ["Trie(); insert('apple'); search('apple')->True; search('app')->False; startsWith('app')->True; insert('app'); search('app')->True", "Trie(); search('a')->False; startsWith('a')->False",
   "Trie(); insert('car'); insert('cat'); startsWith('ca')->True; search('ca')->False; startsWith('cart')->False; search('cat')->True"],
  """class Trie:
    def __init__(self): self.w, self.p = set(), set()
    def insert(self, w): self.w.add(w); self.p |= {w[:i] for i in range(len(w) + 1)}
    def search(self, w): return w in self.w
    def startsWith(self, p): return p in self.p""")

C("design-add-and-search-words-data-structure", "WordDictionary", ["__init__()", "addWord(word: str) -> None", "search(word: str) -> bool"], """
Design a word list you can search with wildcards.

- `addWord(word)` adds a word.
- `search(word)` returns whether any added word matches. A `.` in the search matches any single letter.""", "1 <= len(word) <= 25; at most 10,000 calls",
  ["WordDictionary(); addWord('bad'); addWord('dad'); addWord('mad'); search('pad')->False; search('bad')->True; search('.ad')->True; search('b..')->True", "WordDictionary(); search('.')->False; addWord('a'); search('.')->True; search('..')->False",
   "WordDictionary(); addWord('at'); addWord('and'); search('a')->False; search('.at')->False; search('an.')->True; search('a.d.')->False"],
  """class WordDictionary:
    def __init__(self): self.w = set()
    def addWord(self, w): self.w.add(w)
    def search(self, w): return any(re.fullmatch(w, x) for x in self.w)""")

A("extra-characters-in-a-string", "minExtraChar(s: str, dictionary: List[str]) -> int",
  "Cut `s` into non-overlapping pieces that are words in `dictionary`. Some characters may be left over. Return the smallest possible number of leftover characters.", "1 <= len(s) <= 50; 1 <= len(dictionary) <= 50",
  [(("leetscode", ["leet", "code", "leetcode"]), 1), (("sayhelloworld", ["hello", "world"]), 3), (("abc", ["d"]), 3), (("aab", ["a", "aab"]), 0)],
  "d = [0]\nfor i in range(1, len(s) + 1): d.append(min([d[-1] + 1] + [d[i-len(w)] for w in dictionary if s[:i].endswith(w)]))\nreturn d[-1]")

A("word-search-ii", "findWords(board: List[List[str]], words: List[str]) -> List[str]",
  "Return every word from `words` that can be spelled on the letter grid `board` by moving up, down, left or right from cell to cell. A cell can't be used twice in the same word. Order doesn't matter.",
  "1 <= rows, cols <= 12; 1 <= len(words) <= 30,000; 1 <= len(words[i]) <= 10",
  [(([list("oaan"), list("etae"), list("ihkr"), list("iflv")], ["oath", "pea", "eat", "rain"]), ["eat", "oath"]), (([["a", "b"], ["c", "d"]], ["abcb"]), []), (([["a"]], ["a"]), ["a"]),
   (([["a", "b"], ["c", "d"]], ["ab", "bd", "ad", "abdc"]), ["ab", "bd", "abdc"]), (([["a"] * 8] * 8, ["a" * 9 + "b", "a" * 10]), ["a" * 10])], """trie, out = {}, []
for w in words:
    n = trie
    for c in w: n = n.setdefault(c, {})
    n['$'] = w
def go(r, c, n):
    ch = board[r][c]
    if ch not in n: return
    m = n[ch]
    if '$' in m: out.append(m.pop('$'))
    board[r][c] = '#'
    for a, b in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
        if 0 <= a < len(board) and 0 <= b < len(board[0]): go(a, b, m)
    board[r][c] = ch
    if not m: del n[ch]
for r in range(len(board)):
    for c in range(len(board[0])): go(r, c, trie)
return out""", cmp="unordered")
