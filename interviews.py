"""Multi-phase interview exercises. Each phase builds on the last; `solution` passes them all (spoilers!).

A check is (code, expected): the code runs beside the candidate's code and its last line is compared.
"""
import json
from pathlib import Path

INTERVIEWS = []


def I(slug, title, level, minutes, tags, intro, starter, phases, solution, support=""):
    INTERVIEWS.append(dict(
        id=slug, title=title, difficulty=level, minutes=minutes, tags=tags, intro=intro.strip(),
        starter=starter.strip() + "\n", support=support.strip(), solution=solution.strip(),
        phases=[dict(title=t, text=text.strip(), checks=[dict(args=[c], expected=e) for c, e in checks])
                for t, text, checks in phases]))


# ---------------------------------------------------------------- Easy
I("shipping-cost", "Shipping Cost", "Easy", 30, ["Pricing rules"], """
An online shop needs to quote shipping. All money is in whole cents.""", '''
def shipping_cost(weight_kg: float, zone: str) -> int:
    """Cost in cents of shipping one parcel."""
    pass


def quote(items: list[dict], zone: str, express: bool = False) -> dict:
    pass
''', [
    ("One parcel", """
Write `shipping_cost(weight_kg, zone)`. Round the weight **up** to a whole kilogram, then add the base price and the price per kilogram.

- `local`: base 500, plus 100 per kg
- `national`: base 900, plus 200 per kg
- `international`: base 2000, plus 500 per kg""",
     [("shipping_cost(2, 'local')", 700), ("shipping_cost(1.2, 'national')", 1300), ("shipping_cost(0.1, 'international')", 2500), ("shipping_cost(3.0, 'national')", 1500)]),
    ("A whole order", """
Write `quote(items, zone)`. Each item is `{"weight": kg, "qty": n, "price": cents}`. Everything ships as one parcel, so add up the weights before rounding.

Return `{"subtotal": ..., "shipping": ..., "total": ...}`. Shipping is free when the subtotal is 10000 or more, except for `international`. An empty order costs 0.""",
     [("quote([{'weight': 0.4, 'qty': 2, 'price': 1000}], 'local')", {"subtotal": 2000, "shipping": 600, "total": 2600}), ("quote([{'weight': 1, 'qty': 1, 'price': 10000}], 'national')", {"subtotal": 10000, "shipping": 0, "total": 10000}),
      ("quote([{'weight': 1, 'qty': 1, 'price': 10000}], 'international')", {"subtotal": 10000, "shipping": 2500, "total": 12500}), ("quote([], 'local')", {"subtotal": 0, "shipping": 0, "total": 0})]),
    ("Express and bad input", """
- `quote(..., express=True)` adds half of the normal shipping cost, rounded up to a whole cent, even if shipping would otherwise be free.
- Raise `ValueError` for an unknown zone, a weight of 0 or less, or a quantity below 1. This applies to both functions.""",
     [("quote([{'weight': 1, 'qty': 1, 'price': 100}], 'local', express=True)", {"subtotal": 100, "shipping": 900, "total": 1000}), ("raises(ValueError, lambda: shipping_cost(1, 'moon'))", True),
      ("quote([{'weight': 1, 'qty': 1, 'price': 10000}], 'local', express=True)", {"subtotal": 10000, "shipping": 300, "total": 10300}), ("raises(ValueError, lambda: shipping_cost(0, 'local'))", True), ("raises(ValueError, lambda: quote([{'weight': 1, 'qty': 0, 'price': 5}], 'local'))", True), ("raises(ValueError, lambda: quote([], 'moon'))", True)]),
], '''
import math
RATES = {"local": (500, 100), "national": (900, 200), "international": (2000, 500)}

def shipping_cost(weight_kg, zone):
    if zone not in RATES: raise ValueError("unknown zone")
    if weight_kg <= 0: raise ValueError("bad weight")
    base, per_kg = RATES[zone]
    return base + per_kg * math.ceil(weight_kg)

def quote(items, zone, express=False):
    if zone not in RATES: raise ValueError("unknown zone")
    if any(i["qty"] < 1 or i["weight"] <= 0 for i in items): raise ValueError("bad item")
    if not items: return {"subtotal": 0, "shipping": 0, "total": 0}
    subtotal = sum(i["price"] * i["qty"] for i in items)
    full = shipping_cost(sum(i["weight"] * i["qty"] for i in items), zone)
    ship = 0 if subtotal >= 10000 and zone != "international" else full
    if express: ship += (full + 1) // 2
    return {"subtotal": subtotal, "shipping": ship, "total": subtotal + ship}
''')

I("aggregate-transactions", "Aggregate Transactions", "Easy", 30, ["Finance", "Fix a bug"], """
A bookkeeping app summarises bank transactions. Each one is `{"id", "date": "YYYY-MM-DD", "category", "amount"}`, with amounts in cents: positive is income and negative is spending.

There's already some code, and a customer has reported that it's wrong.""", '''
def totals_by_category(transactions, totals={}):
    """Return {category: total amount}."""
    for t in transactions:
        category = t["category"]
        if category in totals:
            totals[category] += t["amount"]
        else:
            totals[category] = t["amount"]
    return totals


def monthly_report(transactions):
    pass
''', [
    ("Find the bug", """
A customer says: "The first report is right, but every report after that is too high."

Fix `totals_by_category`. Also treat categories as the same if they differ only in capital letters or spaces around them, and return them in lowercase.""",
     [("totals_by_category([{'category': 'Food', 'amount': -500}, {'category': 'food ', 'amount': -250}])", {"food": -750}), ("totals_by_category([{'category': 'rent', 'amount': -9}])\ntotals_by_category([{'category': 'rent', 'amount': -9}])", {"rent": -9}), ("totals_by_category([])", {})]),
    ("Monthly report", """
Write `monthly_report(transactions)`. Return a list with one entry per month, oldest first:

`{"month": "YYYY-MM", "income": ..., "spending": ..., "net": ...}`

`spending` is a positive number. Leave out months with no transactions.""",
     [("monthly_report([{'id': 1, 'date': '2026-02-03', 'category': 'a', 'amount': -300}, {'id': 2, 'date': '2026-01-09', 'category': 'b', 'amount': 1000}, {'id': 3, 'date': '2026-02-20', 'category': 'a', 'amount': 50}])", [{"month": "2026-01", "income": 1000, "spending": 0, "net": 1000}, {"month": "2026-02", "income": 50, "spending": 300, "net": -250}]), ("monthly_report([])", []),
      ("monthly_report([{'id': 1, 'date': '2025-12-31', 'category': 'a', 'amount': 5}, {'id': 2, 'date': '2026-01-01', 'category': 'a', 'amount': 5}])", [{"month": "2025-12", "income": 5, "spending": 0, "net": 5}, {"month": "2026-01", "income": 5, "spending": 0, "net": 5}])]),
    ("Messy bank data", """
Banks sometimes send the same transaction twice, or send a correction. If an `id` appears more than once, `monthly_report` must use only the last one.

A transaction can also be cancelled: `{"id": 9, "void": True}` removes transaction 9, wherever either appears in the list.""",
     [("monthly_report([{'id': 1, 'date': '2026-01-01', 'category': 'a', 'amount': 100}, {'id': 1, 'date': '2026-01-01', 'category': 'a', 'amount': 70}])", [{"month": "2026-01", "income": 70, "spending": 0, "net": 70}]), ("monthly_report([{'id': 1, 'date': '2026-01-01', 'category': 'a', 'amount': 100}, {'id': 1, 'void': True}])", []),
      ("monthly_report([{'id': 9, 'void': True}, {'id': 9, 'date': '2026-01-01', 'category': 'a', 'amount': 100}, {'id': 2, 'date': '2026-01-02', 'category': 'a', 'amount': -4}])", [{"month": "2026-01", "income": 0, "spending": 4, "net": -4}]), ("monthly_report([{'id': 1, 'date': '2026-01-01', 'category': 'a', 'amount': 5}, {'id': 1, 'date': '2026-03-01', 'category': 'a', 'amount': 5}])", [{"month": "2026-03", "income": 5, "spending": 0, "net": 5}])]),
], '''
def totals_by_category(transactions):
    totals = {}
    for t in transactions:
        c = t["category"].strip().lower()
        totals[c] = totals.get(c, 0) + t["amount"]
    return totals

def monthly_report(transactions):
    void = {t["id"] for t in transactions if t.get("void")}
    latest = {t["id"]: t for t in transactions if t["id"] not in void}
    months = {}
    for t in latest.values():
        m = months.setdefault(t["date"][:7], [0, 0])
        m[t["amount"] < 0] += abs(t["amount"])
    return [{"month": k, "income": a, "spending": b, "net": a - b} for k, (a, b) in sorted(months.items())]
''')

I("currency-conversion", "Currency Conversion", "Easy", 30, ["Finance", "Graphs"], """
Build a converter from a list of exchange rates such as `("USD", "EUR", 0.5)`, which means 1 USD buys 0.5 EUR.""", '''
class Converter:
    def __init__(self, rates: list[tuple[str, str, float]]):
        pass

    def convert(self, amount: float, source: str, target: str) -> float:
        pass
''', [
    ("Direct rates", "Write `convert(amount, source, target)`. Every rate also works in reverse, and converting a currency to itself returns the same amount.",
     [("Converter([('USD', 'EUR', 0.5)]).convert(10, 'USD', 'EUR')", 5.0), ("Converter([('USD', 'EUR', 0.5)]).convert(10, 'EUR', 'USD')", 20.0), ("Converter([('USD', 'EUR', 0.5)]).convert(7, 'EUR', 'EUR')", 7)]),
    ("Through other currencies", "If there's no direct rate, go through other currencies, using the route with the fewest conversions. Raise `ValueError` if there's no route, or if a currency is unknown.",
     [("Converter([('USD', 'EUR', 0.5), ('EUR', 'GBP', 0.8)]).convert(10, 'USD', 'GBP')", 4.0), ("raises(ValueError, lambda: Converter([('USD', 'EUR', 0.5)]).convert(1, 'USD', 'JPY'))", True), ("Converter([('A', 'B', 2), ('B', 'C', 2), ('C', 'D', 2), ('A', 'D', 5)]).convert(1, 'A', 'D')", 5), ("raises(ValueError, lambda: Converter([]).convert(1, 'X', 'X'))", True)]),
    ("Best rate", "Add `best(amount, source, target)`, which returns the largest amount you can end up with by any route that doesn't visit a currency twice. Raise `ValueError` in the same cases as before. There are at most 8 currencies.",
     [("Converter([('A', 'B', 2), ('B', 'C', 2), ('A', 'C', 3)]).best(1, 'A', 'C')", 4), ("Converter([('A', 'B', 2), ('B', 'C', 1), ('A', 'C', 3)]).best(10, 'A', 'C')", 30), ("raises(ValueError, lambda: Converter([('A', 'B', 2)]).best(1, 'A', 'Z'))", True), ("Converter([('A', 'B', 2)]).best(6, 'B', 'A')", 3.0)]),
], '''
from collections import deque
class Converter:
    def __init__(self, rates):
        self.g = {}
        for a, b, r in rates:
            self.g.setdefault(a, {})[b] = r
            self.g.setdefault(b, {})[a] = 1 / r
    def _check(self, *codes):
        for c in codes:
            if c not in self.g: raise ValueError("unknown currency " + c)
    def convert(self, amount, source, target):
        self._check(source, target)
        q, seen = deque([(source, amount)]), {source}
        while q:
            c, x = q.popleft()
            if c == target: return x
            for n, r in self.g[c].items():
                if n not in seen: seen.add(n); q.append((n, x * r))
        raise ValueError("no route")
    def best(self, amount, source, target):
        self._check(source, target)
        def go(c, x, seen):
            if c == target: return x
            return max((go(n, x * r, seen | {n}) for n, r in self.g[c].items() if n not in seen), default=float("-inf"))
        x = go(source, amount, {source})
        if x == float("-inf"): raise ValueError("no route")
        return x
''')

# ---------------------------------------------------------------- Medium
I("triplet-draw", "Triplet Draw", "Medium", 45, ["Game logic"], """
In a card game, each card is a string of three characters: a colour (`R`, `G`, `B`), a shape (`C`, `S`, `T`) and a count (`1`, `2`, `3`), such as `"RC1"`. Three cards make a **triplet** if, for each of the three features, the cards are all the same or all different.""", '''
def is_triplet(a: str, b: str, c: str) -> bool:
    pass


def find_triplets(cards: list[str]) -> list[tuple[int, int, int]]:
    pass


def play(deck: list[str], table_size: int = 5) -> dict:
    pass
''', [
    ("Check a triplet", "Write `is_triplet(a, b, c)`.", [("is_triplet('RC1', 'GS2', 'BT3')", True), ("is_triplet('RC1', 'RC2', 'GC3')", False), ("is_triplet('RC1', 'RS1', 'RT1')", True), ("is_triplet('RC1', 'RC1', 'RC2')", False)]),
    ("Find them all", "Write `find_triplets(cards)`. Return every triplet as a tuple of positions `(i, j, k)` with `i < j < k`, in sorted order. The cards are all different. Aim to be faster than checking every group of three.",
     [("find_triplets(['RC1', 'GC1', 'BC1', 'RS1'])", [[0, 1, 2]]), ("find_triplets(['RC1', 'RC2'])", []), ("find_triplets(['RC1', 'RC2', 'RC3', 'GC1', 'BC1'])", [[0, 1, 2], [0, 3, 4]])]),
    ("Play a game", """
Write `play(deck, table_size)`:

1. Deal cards from the front of the deck until the table has `table_size` cards.
2. Remove the first triplet, in `find_triplets` order. The cards left keep their order, and new ones go at the end.
3. If there's no triplet, deal one extra card. If the deck is empty, the game ends.

Repeat from step 1. Return `{"triplets": [[card, card, card], ...], "left": [cards on the table]}`.""",
     [("play(['RC1', 'RC2', 'RC3', 'GS1'], 3)", {"triplets": [["RC1", "RC2", "RC3"]], "left": ["GS1"]}), ("play(['RC1', 'RC2', 'GS1', 'RC3'], 3)", {"triplets": [["RC1", "RC2", "RC3"]], "left": ["GS1"]}), ("play([], 3)", {"triplets": [], "left": []}), ("play(['RC1', 'GC1', 'BC1', 'RS1', 'GS1', 'BS1'], 3)", {"triplets": [["RC1", "GC1", "BC1"], ["RS1", "GS1", "BS1"]], "left": []})]),
], '''
FEATURES = ["RGB", "CST", "123"]
def is_triplet(a, b, c): return all(len(set(x)) != 2 for x in zip(a, b, c))
def third(a, b): return "".join(x if x == y else (set(f) - {x, y}).pop() for x, y, f in zip(a, b, FEATURES))
def find_triplets(cards):
    at = {c: i for i, c in enumerate(cards)}
    return [(i, j, k) for i in range(len(cards)) for j in range(i + 1, len(cards)) if (k := at.get(third(cards[i], cards[j]), -1)) > j]
def play(deck, table_size=5):
    deck, table, out = list(deck), [], []
    while True:
        while deck and len(table) < table_size: table.append(deck.pop(0))
        found = find_triplets(table)
        if found:
            out.append([table[i] for i in found[0]])
            table = [c for i, c in enumerate(table) if i not in found[0]]
        elif deck: table.append(deck.pop(0))
        else: return {"triplets": out, "left": table}
''')

I("word-reveal", "Word Reveal", "Medium", 45, ["Game logic"], "Build the engine for a word-guessing game. Words are lowercase.", '''
def score(secret: str, guess: str) -> str:
    pass


class Game:
    def __init__(self, secret: str, words: list[str], max_guesses: int = 6):
        pass

    def guess(self, word: str) -> dict:
        pass


def candidates(words: list[str], history: list[tuple[str, str]]) -> list[str]:
    pass
''', [
    ("Score a guess", """
Write `score(secret, guess)`. Return one character per letter:

- `G`: right letter, right place
- `Y`: the letter is in the word, but somewhere else
- `-`: not in the word

Each letter of the secret can be used for only one mark, and `G` marks come first. So with secret `abbey`, the guess `babbb` scores `YYG--`.""",
     [("score('crane', 'crate')", "GGG-G"), ("score('abbey', 'babbb')", "YYG--"), ("score('apple', 'ppppp')", "-GG--"), ("score('abc', 'cab')", "YYY")]),
    ("Run a game", """
Write `Game`. `guess(word)` returns `{"marks": ..., "status": ..., "left": guesses remaining}`, where the status is `"playing"`, `"won"` or `"lost"`.

Raise `ValueError` if the word isn't in the word list or the game is already over. A rejected guess doesn't use up a turn.""",
     [("g = Game('cat', ['cat', 'car', 'dog'], 2)\n[g.guess('car'), g.guess('cat')]", [{"marks": "GG-", "status": "playing", "left": 1}, {"marks": "GGG", "status": "won", "left": 0}]), ("g = Game('cat', ['cat', 'dog'], 1)\nraises(ValueError, lambda: g.guess('zzz')), g.guess('dog')", [True, {"marks": "---", "status": "lost", "left": 0}]),
      ("g = Game('cat', ['cat', 'dog'], 5)\ng.guess('cat')\nraises(ValueError, lambda: g.guess('dog'))", True)]),
    ("Help the player", "Write `candidates(words, history)`. `history` is a list of `(guess, marks)` pairs. Return the words that could still be the secret, in their original order.",
     [("candidates(['cat', 'car', 'dog', 'cab'], [('car', 'GG-')])", ["cat", "cab"]), ("candidates(['cat', 'dog'], [])", ["cat", "dog"]), ("candidates(['abbey', 'babes', 'kebab'], [('babbb', 'YYG--')])", ["abbey"]), ("candidates(['aab', 'abb'], [('aaa', 'G--')])", ["abb"])]),
], '''
from collections import Counter
def score(secret, guess):
    left = Counter(s for s, g in zip(secret, guess) if s != g)
    out = []
    for s, g in zip(secret, guess):
        if s == g: out.append("G")
        elif left[g] > 0: left[g] -= 1; out.append("Y")
        else: out.append("-")
    return "".join(out)
class Game:
    def __init__(self, secret, words, max_guesses=6):
        self.secret, self.words, self.left, self.status = secret, set(words), max_guesses, "playing"
    def guess(self, word):
        if self.status != "playing" or word not in self.words: raise ValueError("invalid guess")
        self.left -= 1
        if word == self.secret: self.status = "won"
        elif self.left == 0: self.status = "lost"
        return {"marks": score(self.secret, word), "status": self.status, "left": self.left}
def candidates(words, history): return [w for w in words if all(score(w, g) == m for g, m in history)]
''')

I("return-approval-engine", "Return Approval Engine", "Medium", 45, ["Rules engine"], """
A shop wants to decide automatically what to do with product returns. A return request looks like `{"days": 12, "price": 4000, "category": "shoes", "opened": False}`, with the price in cents.""", '''
def decide(request: dict) -> str:
    pass


class RuleEngine:
    def __init__(self, rules: list[dict], default: str = "review"):
        pass

    def decide(self, request: dict) -> dict:
        pass
''', [
    ("Fixed rules", """
Write `decide(request)`. Check these in order; the first match wins:

1. more than 30 days: `"reject"`
2. category `"gift card"`: `"reject"`
3. opened and category `"software"`: `"reject"`
4. price of 50000 or more: `"review"`
5. anything else: `"approve"`""",
     [("decide({'days': 12, 'price': 4000, 'category': 'shoes', 'opened': False})", "approve"), ("decide({'days': 31, 'price': 60000, 'category': 'shoes', 'opened': False})", "reject"), ("decide({'days': 30, 'price': 50000, 'category': 'tv', 'opened': True})", "review"), ("decide({'days': 1, 'price': 100, 'category': 'software', 'opened': True})", "reject")]),
    ("Configurable rules", """
Now the rules come from data. Write `RuleEngine`. A rule looks like:

`{"name": "late", "when": [["days", ">", 30]], "then": "reject"}`

Every condition in `when` must hold. The operators are `==`, `!=`, `>`, `>=`, `<`, `<=` and `in`. A condition on a field the request doesn't have is false. The first matching rule wins.

Return `{"decision": ..., "rule": name}`. If nothing matches, use the default decision, with `None` as the rule.""",
     [("RuleEngine([{'name': 'late', 'when': [['days', '>', 30]], 'then': 'reject'}]).decide({'days': 31})", {"decision": "reject", "rule": "late"}), ("RuleEngine([{'name': 'late', 'when': [['days', '>', 30]], 'then': 'reject'}]).decide({'days': 3})", {"decision": "review", "rule": None}),
      ("RuleEngine([{'name': 'a', 'when': [['price', '<', 100], ['category', 'in', ['x', 'y']]], 'then': 'approve'}], 'reject').decide({'price': 50, 'category': 'y'})", {"decision": "approve", "rule": "a"}), ("RuleEngine([{'name': 'a', 'when': [['vip', '!=', True]], 'then': 'reject'}]).decide({})", {"decision": "review", "rule": None})]),
    ("Priorities and checks", """
- A rule can have a `"priority"` (default 0). Higher priorities are checked first, and ties keep their original order.
- When the engine is created, raise `ValueError` for an unknown operator or a repeated rule name.
- Add `explain(request)`, which returns the names of **all** the rules that match, in the order they're checked.""",
     [("RuleEngine([{'name': 'a', 'when': [], 'then': 'x'}, {'name': 'b', 'when': [], 'then': 'y', 'priority': 5}]).decide({})", {"decision": "y", "rule": "b"}), ("raises(ValueError, lambda: RuleEngine([{'name': 'a', 'when': [['x', '~', 1]], 'then': 'x'}]))", True),
      ("raises(ValueError, lambda: RuleEngine([{'name': 'a', 'when': [], 'then': 'x'}, {'name': 'a', 'when': [], 'then': 'y'}]))", True), ("RuleEngine([{'name': 'a', 'when': [['n', '>', 1]], 'then': 'x'}, {'name': 'b', 'when': [['n', '>', 9]], 'then': 'x'}, {'name': 'c', 'when': [], 'then': 'y', 'priority': 1}]).explain({'n': 5})", ["c", "a"])]),
], '''
import operator
OPS = {"==": operator.eq, "!=": operator.ne, ">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le, "in": lambda a, b: a in b}
def decide(r):
    if r["days"] > 30 or r["category"] == "gift card" or (r["opened"] and r["category"] == "software"): return "reject"
    return "review" if r["price"] >= 50000 else "approve"
class RuleEngine:
    def __init__(self, rules, default="review"):
        if len({r["name"] for r in rules}) != len(rules): raise ValueError("repeated name")
        if any(op not in OPS for r in rules for _, op, _ in r["when"]): raise ValueError("unknown operator")
        self.rules, self.default = sorted(rules, key=lambda r: -r.get("priority", 0)), default
    def _matching(self, request):
        return [r for r in self.rules if all(f in request and OPS[op](request[f], v) for f, op, v in r["when"])]
    def decide(self, request):
        m = self._matching(request)
        return {"decision": m[0]["then"], "rule": m[0]["name"]} if m else {"decision": self.default, "rule": None}
    def explain(self, request): return [r["name"] for r in self._matching(request)]
''')

I("friend-suggestions", "Friend Suggestions", "Medium", 45, ["Graphs"], "Build the friend graph behind a social app. Friendship goes both ways.", '''
class Network:
    def __init__(self):
        pass

    def connect(self, a: str, b: str) -> None:
        pass

    def friends(self, user: str) -> list[str]:
        pass

    def suggest(self, user: str, limit: int = 3) -> list[str]:
        pass
''', [
    ("The graph", "Write `connect(a, b)` and `friends(user)`, which returns names in alphabetical order, or `[]` for an unknown user. Connecting the same people twice changes nothing. Raise `ValueError` if someone connects to themselves.",
     [("n = Network(); n.connect('bo', 'al'); n.connect('al', 'cy'); n.connect('al', 'bo')\nn.friends('al'), n.friends('bo'), n.friends('zed')", [["bo", "cy"], ["al"], []]), ("raises(ValueError, lambda: Network().connect('a', 'a'))", True)]),
    ("Suggestions", "Write `suggest(user, limit)`. Suggest people who aren't friends yet but share at least one friend. Put those with the most shared friends first, and break ties alphabetically.",
     [("n = Network()\nfor a, b in ['ab', 'ac', 'bd', 'cd', 'be']: n.connect(a, b)\nn.suggest('a')", ["d", "e"]), ("n = Network()\nn.connect('a', 'b')\nn.suggest('a'), n.suggest('q')", [[], []]), ("n = Network()\nfor a, b in ['ab', 'bz', 'by', 'bx', 'bw']: n.connect(a, b)\nn.suggest('a', 2)", ["w", "x"])]),
    ("Blocking and distance", """
- `block(a, b)` ends any friendship between them. From then on neither is suggested to the other, and `connect` raises `ValueError` for that pair.
- `distance(a, b)` returns the fewest friendship steps between two people: 0 for the same person, or `-1` if they aren't linked.""",
     [("n = Network()\nfor a, b in ['ab', 'bc']: n.connect(a, b)\nn.block('c', 'a')\nn.suggest('a'), n.suggest('c'), raises(ValueError, lambda: n.connect('a', 'c'))", [[], [], True]), ("n = Network()\nfor a, b in ['ab', 'bc', 'cd']: n.connect(a, b)\nn.distance('a', 'd'), n.distance('a', 'a'), n.distance('a', 'z')", [3, 0, -1]),
      ("n = Network()\nn.connect('a', 'b')\nn.block('a', 'b')\nn.friends('a'), n.friends('b'), n.distance('a', 'b')", [[], [], -1])]),
], '''
from collections import Counter, defaultdict
class Network:
    def __init__(self): self.g, self.blocked = defaultdict(set), set()
    def connect(self, a, b):
        if a == b or frozenset((a, b)) in self.blocked: raise ValueError("cannot connect")
        self.g[a].add(b); self.g[b].add(a)
    def friends(self, u): return sorted(self.g.get(u, ()))
    def suggest(self, u, limit=3):
        mine = self.g.get(u, set())
        c = Counter(x for f in mine for x in self.g[f] if x != u and x not in mine and frozenset((u, x)) not in self.blocked)
        return sorted(c, key=lambda x: (-c[x], x))[:limit]
    def block(self, a, b):
        self.blocked.add(frozenset((a, b)))
        self.g[a].discard(b); self.g[b].discard(a)
    def distance(self, a, b):
        level, seen, d = {a}, {a}, 0
        while level:
            if b in level: return d
            level = {x for u in level for x in self.g.get(u, ())} - seen
            seen |= level; d += 1
        return -1
''')

I("maze-escape", "Maze Escape", "Medium", 45, ["Graphs", "Search"], """
A maze is a list of equal-length strings. `#` is a wall, `.` is floor, `S` is the start and `E` is the exit. You move one step up, down, left or right.""", '''
def shortest_escape(maze: list[str]) -> int:
    pass
''', [
    ("Find the way out", "Write `shortest_escape(maze)`. Return the fewest steps from `S` to `E`, or `-1` if there's no way out.",
     [("shortest_escape(['S.E'])", 2), ("shortest_escape(['S#E'])", -1), ("shortest_escape(['S#E', '...'])", 4), ("shortest_escape(['S..', '##.', 'E..'])", 6)]),
    ("Keys and doors", "The maze can now hold keys (`a` to `f`) and matching doors (`A` to `D` and `F`; there's no door `E`, since that's the exit). Stepping on a key picks it up for good, and you can only walk through a door if you have its key.",
     [("shortest_escape(['SA.E', 'a...'])", 5), ("shortest_escape(['a.SAE'])", 6), ("shortest_escape(['SAE'])", -1), ("shortest_escape(['SaBE', '##b#'])", -1)]),
    ("Show the route", "Add `escape_route(maze)`, which returns the moves of a shortest route as a string of `U`, `D`, `L` and `R`, or `None` if there's no way out. If several routes are equally short, return the one that comes first alphabetically.",
     [("escape_route(['S.E'])", "RR"), ("escape_route(['S.', '.E'])", "DR"), ("escape_route(['S#E'])", None), ("escape_route(['a.SAE'])", "LLRRRR")]),
], '''
from collections import deque
def escape_route(maze):
    start = next((r, c) for r, row in enumerate(maze) for c, v in enumerate(row) if v == "S")
    q, seen = deque([(*start, frozenset(), "")]), {(*start, frozenset())}
    while q:
        r, c, keys, path = q.popleft()
        if maze[r][c] == "E": return path
        for m, dr, dc in (("D", 1, 0), ("L", 0, -1), ("R", 0, 1), ("U", -1, 0)):
            a, b = r + dr, c + dc
            if not (0 <= a < len(maze) and 0 <= b < len(maze[0])): continue
            v = maze[a][b]
            if v == "#" or (v in "ABCDF" and v.lower() not in keys): continue
            k = keys | {v} if v in "abcdef" else keys
            if (a, b, k) not in seen: seen.add((a, b, k)); q.append((a, b, k, path + m))
    return None
def shortest_escape(maze):
    p = escape_route(maze)
    return -1 if p is None else len(p)
''')

I("driver-payroll", "Driver Payroll", "Medium", 45, ["Finance", "Class design"], """
A delivery company pays its drivers by the hour. Times are whole minutes since the start of the week, and money is in whole cents. When a payment isn't a whole number of cents, round it **down**, once, at the end of each total.""", '''
class Payroll:
    def __init__(self):
        pass

    def add_driver(self, driver_id: str, hourly_rate: int) -> None:
        pass

    def record(self, driver_id: str, start: int, end: int) -> None:
        pass

    def total_cost(self) -> int:
        pass
''', [
    ("Record deliveries", """
- `add_driver(driver_id, hourly_rate)` adds a driver. Raise `ValueError` if they already exist.
- `record(driver_id, start, end)` records a delivery. Raise `ValueError` if the driver is unknown or `end` isn't after `start`.
- `total_cost()` returns the cost of every delivery. Each one is paid in full, even if a driver does two at the same time.""",
     [("p = Payroll(); p.add_driver('a', 1200); p.record('a', 0, 90); p.record('a', 30, 90)\np.total_cost()", 3000), ("p = Payroll(); p.add_driver('a', 1000)\nraises(ValueError, lambda: p.add_driver('a', 5)), raises(ValueError, lambda: p.record('b', 0, 1)), raises(ValueError, lambda: p.record('a', 5, 5)), p.total_cost()", [True, True, True, 0]),
      ("p = Payroll(); p.add_driver('a', 100); p.record('a', 0, 1); p.record('a', 1, 2)\np.total_cost()", 3)]),
    ("Pay up to a time", """
- `pay_up_to(time)` settles all the work that **finished** at or before `time` and hasn't been paid yet. Return the amount paid by this call.
- `unpaid()` returns the cost of all the work that hasn't been settled.""",
     [("p = Payroll(); p.add_driver('a', 600); p.record('a', 0, 60); p.record('a', 60, 120)\np.pay_up_to(60), p.unpaid(), p.pay_up_to(60), p.pay_up_to(200), p.unpaid()", [600, 600, 0, 600, 0]), ("p = Payroll(); p.add_driver('a', 600); p.record('a', 0, 60)\np.pay_up_to(59), p.total_cost()", [0, 600]), ("p = Payroll(); p.add_driver('a', 600); p.record('a', 0, 60); p.pay_up_to(100); p.record('a', 10, 40)\np.unpaid()", 300)]),
    ("Busiest moment", "Add `max_active(start, end)`. Return the largest number of **different drivers** working at the same moment between `start` (included) and `end` (not included). A delivery covers its start minute but not its end minute.",
     [("p = Payroll(); p.add_driver('a', 1); p.add_driver('b', 1); p.record('a', 0, 10); p.record('b', 5, 15)\np.max_active(0, 20), p.max_active(10, 20), p.max_active(15, 20)", [2, 1, 0]), ("p = Payroll(); p.add_driver('a', 1); p.record('a', 0, 10); p.record('a', 5, 15)\np.max_active(0, 20)", 1), ("p = Payroll(); p.add_driver('a', 1); p.add_driver('b', 1); p.record('a', 0, 10); p.record('b', 10, 20)\np.max_active(0, 30)", 1)]),
], '''
class Payroll:
    def __init__(self): self.rates, self.work = {}, []
    def add_driver(self, d, rate):
        if d in self.rates: raise ValueError("driver exists")
        self.rates[d] = rate
    def record(self, d, start, end):
        if d not in self.rates or end <= start: raise ValueError("bad delivery")
        self.work.append({"d": d, "s": start, "e": end, "paid": False})
    def _cost(self, work): return sum((w["e"] - w["s"]) * self.rates[w["d"]] for w in work) // 60
    def total_cost(self): return self._cost(self.work)
    def unpaid(self): return self._cost([w for w in self.work if not w["paid"]])
    def pay_up_to(self, t):
        due = [w for w in self.work if not w["paid"] and w["e"] <= t]
        for w in due: w["paid"] = True
        return self._cost(due)
    def max_active(self, start, end):
        live = [w for w in self.work if w["s"] < end and w["e"] > start]
        return max((len({w["d"] for w in live if w["s"] <= t < w["e"]}) for t in {max(start, w["s"]) for w in live}), default=0)
''')

I("fraud-rules", "Fraud Rules", "Medium", 45, ["Finance", "Streaming"], """
A payments team wants to flag suspicious card charges. A charge is `{"id", "card", "amount", "time", "country"}`, with the amount in cents and the time in seconds. Charges arrive in time order.""", '''
class FraudChecker:
    def __init__(self, max_amount: int = 100000):
        pass

    def check(self, charge: dict) -> list[str]:
        """Return the names of the rules this charge breaks."""
        pass
''', [
    ("Large charges", "Write `check(charge)`. Return `[\"amount\"]` if the amount is **more than** `max_amount`, and otherwise `[]`. Raise `ValueError` if the amount isn't positive.",
     [("c = FraudChecker(1000)\nc.check({'id': 1, 'card': 'x', 'amount': 1001, 'time': 0, 'country': 'US'}), c.check({'id': 2, 'card': 'x', 'amount': 1000, 'time': 9999, 'country': 'US'})", [["amount"], []]), ("raises(ValueError, lambda: FraudChecker().check({'id': 1, 'card': 'x', 'amount': 0, 'time': 0, 'country': 'US'}))", True)]),
    ("Patterns over time", """
Add two rules, looking at each card separately:

- `"velocity"`: this is at least the 4th charge on the card within 60 seconds. A charge exactly 60 seconds earlier still counts.
- `"travel"`: the card's previous charge was in a different country less than 3600 seconds ago.

Return the names in the order `amount`, `velocity`, `travel`.""",
     [("c = FraudChecker()\n[c.check({'id': t, 'card': 'x', 'amount': 5, 'time': t, 'country': 'US'}) for t in (0, 20, 40, 60, 121)]", [[], [], [], ["velocity"], []]), ("c = FraudChecker(10)\nc.check({'id': 1, 'card': 'x', 'amount': 5, 'time': 0, 'country': 'US'}), c.check({'id': 2, 'card': 'y', 'amount': 5, 'time': 1, 'country': 'FR'}), c.check({'id': 3, 'card': 'x', 'amount': 50, 'time': 3599, 'country': 'FR'})", [[], [], ["amount", "travel"]]),
      ("c = FraudChecker()\nc.check({'id': 1, 'card': 'x', 'amount': 5, 'time': 0, 'country': 'US'}), c.check({'id': 2, 'card': 'x', 'amount': 5, 'time': 3600, 'country': 'FR'})", [[], []])]),
    ("Reviews", """
Customer support can now review charges:

- `mark_safe(charge_id)` clears a charge that was flagged. Raise `KeyError` if that charge wasn't flagged or was already cleared.
- `open_cases()` returns the ids of flagged charges that haven't been cleared, in the order they arrived.
- Once **two** charges on a card have been marked safe, that card is trusted and is never flagged again.""",
     [("c = FraudChecker(10)\nfor i in range(3): c.check({'id': i, 'card': 'x', 'amount': 50, 'time': i * 9999, 'country': 'US'})\nc.mark_safe(1)\nc.open_cases(), raises(KeyError, lambda: c.mark_safe(1)), raises(KeyError, lambda: c.mark_safe(77))", [[0, 2], True, True]), ("c = FraudChecker(10)\nfor i in range(2): c.check({'id': i, 'card': 'x', 'amount': 50, 'time': i * 9999, 'country': 'US'}); c.mark_safe(i)\nc.check({'id': 5, 'card': 'x', 'amount': 50, 'time': 99999, 'country': 'US'}), c.check({'id': 6, 'card': 'y', 'amount': 50, 'time': 99999, 'country': 'US'}), c.open_cases()", [[], ["amount"], [6]])]),
], '''
from collections import Counter, defaultdict, deque
class FraudChecker:
    def __init__(self, max_amount=100000):
        self.max, self.recent, self.last = max_amount, defaultdict(deque), {}
        self.cases, self.safe = {}, Counter()
    def check(self, c):
        if c["amount"] <= 0: raise ValueError("bad amount")
        flags, card, t = [], c["card"], c["time"]
        if c["amount"] > self.max: flags.append("amount")
        q = self.recent[card]; q.append(t)
        while q[0] < t - 60: q.popleft()
        if len(q) >= 4: flags.append("velocity")
        prev = self.last.get(card); self.last[card] = c
        if prev and prev["country"] != c["country"] and t - prev["time"] < 3600: flags.append("travel")
        if self.safe[card] >= 2: return []
        if flags: self.cases[c["id"]] = card
        return flags
    def mark_safe(self, i): self.safe[self.cases.pop(i)] += 1
    def open_cases(self): return list(self.cases)
''')

I("scheduled-banking-ledger", "Scheduled Banking Ledger", "Medium", 60, ["Finance", "Class design"], """
Build an in-memory bank ledger. Every call includes a `time`, and the times never go backwards. Money is in whole cents.""", '''
class Ledger:
    def __init__(self):
        pass

    def open(self, time: int, account: str) -> bool:
        pass

    def deposit(self, time: int, account: str, amount: int) -> int | None:
        pass

    def transfer(self, time: int, source: str, target: str, amount: int) -> bool:
        pass
''', [
    ("Accounts", """
- `open(time, account)` creates an account with a balance of 0. Return `False` if it already exists.
- `deposit(time, account, amount)` returns the new balance, or `None` if the account doesn't exist.
- `transfer(time, source, target, amount)` returns whether it worked. It fails if an account is missing, they're the same account, or there isn't enough money.""",
     [("b = Ledger()\nb.open(1, 'a'), b.open(2, 'a'), b.open(3, 'b'), b.deposit(4, 'a', 100), b.transfer(5, 'a', 'b', 60), b.deposit(6, 'a', 0), b.deposit(6, 'b', 0)", [True, False, True, 100, True, 40, 60]), ("b = Ledger()\nb.open(1, 'a'); b.open(1, 'b')\nb.deposit(1, 'z', 5), b.transfer(2, 'a', 'b', 1), b.transfer(2, 'a', 'a', 0), b.transfer(2, 'a', 'z', 0)", [None, False, False, False])]),
    ("Scheduled payments", """
- `schedule(time, account, amount, delay)` plans a payment out of the account at `time + delay`. Return an id: `"p1"`, `"p2"` and so on, counting across all accounts, or `None` if the account doesn't exist.
- `cancel(time, payment_id)` returns `True` if the payment was still waiting and is now cancelled.

Payments that are due run **before** anything else in a call at that time or later, ordered by due time and then by id. If there isn't enough money when a payment is due, it's skipped for good.""",
     [("b = Ledger()\nb.open(0, 'a'); b.deposit(0, 'a', 100)\nb.schedule(1, 'a', 30, 10), b.deposit(10, 'a', 0), b.deposit(11, 'a', 0), b.cancel(12, 'p1')", ["p1", 100, 70, False]), ("b = Ledger()\nb.open(0, 'a'); b.deposit(0, 'a', 50)\nb.schedule(1, 'a', 40, 5); b.schedule(1, 'a', 40, 5); b.schedule(1, 'a', 10, 9)\nb.cancel(2, 'p3'), b.cancel(3, 'p3'), b.deposit(20, 'a', 0), b.schedule(21, 'z', 1, 1)", [True, False, 10, None]),
      ("b = Ledger()\nb.open(0, 'a'); b.deposit(0, 'a', 10); b.schedule(0, 'a', 50, 5)\nb.deposit(5, 'a', 100), b.deposit(9, 'a', 0)", [110, 110])]),
    ("Looking back", "Add `balance_at(time, account, past)`. Return the account's balance as it was at the moment `past`, after everything that happened then. Return `None` if the account didn't exist yet. `past` is never later than `time`.",
     [("b = Ledger()\nb.open(1, 'a'); b.deposit(2, 'a', 10); b.deposit(5, 'a', 10)\nb.balance_at(9, 'a', 0), b.balance_at(9, 'a', 1), b.balance_at(9, 'a', 4), b.balance_at(9, 'a', 5)", [None, 0, 10, 20]), ("b = Ledger()\nb.open(1, 'a'); b.deposit(1, 'a', 100); b.schedule(2, 'a', 25, 5)\nb.balance_at(20, 'a', 6), b.balance_at(20, 'a', 7), b.balance_at(20, 'zz', 7)", [100, 75, None])]),
], '''
import bisect, heapq
class Ledger:
    def __init__(self): self.h, self.queue, self.waiting, self.n = {}, [], set(), 0
    def _balance(self, a): return self.h[a][-1][1]
    def _add(self, t, a, x): self.h[a].append((t, self._balance(a) + x))
    def _run(self, now):
        while self.queue and self.queue[0][0] <= now:
            due, n, a, x = heapq.heappop(self.queue)
            if n in self.waiting:
                self.waiting.remove(n)
                if self._balance(a) >= x: self._add(due, a, -x)
    def open(self, t, a):
        self._run(t)
        if a in self.h: return False
        self.h[a] = [(t, 0)]; return True
    def deposit(self, t, a, x):
        self._run(t)
        if a not in self.h: return None
        self._add(t, a, x); return self._balance(a)
    def transfer(self, t, a, b, x):
        self._run(t)
        if a not in self.h or b not in self.h or a == b or self._balance(a) < x: return False
        self._add(t, a, -x); self._add(t, b, x); return True
    def schedule(self, t, a, x, delay):
        self._run(t)
        if a not in self.h: return None
        self.n += 1; self.waiting.add(self.n); heapq.heappush(self.queue, (t + delay, self.n, a, x))
        return f"p{self.n}"
    def cancel(self, t, pid):
        self._run(t); n = int(pid[1:])
        if n not in self.waiting: return False
        self.waiting.remove(n); return True
    def balance_at(self, t, a, past):
        self._run(t)
        i = bisect.bisect_right([p[0] for p in self.h.get(a, [])], past)
        return self.h[a][i - 1][1] if i else None
''')

I("stack-trace-processor", "Streaming Stack Trace Processor", "Medium", 45, ["Streaming", "Parsing"], """
A profiler sends one line at a time. `"> name time"` means a function started, and `"< name time"` means it returned. Times are whole milliseconds. Calls are nested, so a function always returns before the one that called it.""", '''
class TraceProcessor:
    def __init__(self):
        pass

    def feed(self, line: str) -> None:
        pass

    def self_time(self) -> dict[str, int]:
        pass
''', [
    ("Time per function", "Write `feed(line)` and `self_time()`. A function's self time is the time spent in it, not counting the functions it called. Add up repeated calls, and include only calls that have returned.",
     [("t = TraceProcessor()\nfor l in ['> main 0', '> load 10', '< load 40', '< main 100']: t.feed(l)\nt.self_time()", {"main": 70, "load": 30}), ("t = TraceProcessor()\nfor l in ['> f 0', '> f 5', '< f 10', '< f 20']: t.feed(l)\nt.self_time()", {"f": 20}), ("t = TraceProcessor()\nt.feed('> a 0'); t.feed('> b 1'); t.feed('< b 3')\nt.self_time()", {"b": 2})]),
    ("Broken lines", """
Real logs are messy.

- Ignore blank lines, and extra spaces between the parts.
- Raise `ValueError` for a line that isn't in the right form, a return that doesn't match the current function, or a time earlier than the last one.

A rejected line must not change anything, so feeding can continue afterwards.""",
     [("t = TraceProcessor()\nt.feed('  >  a   0 '); t.feed('')\nr = [raises(ValueError, lambda l=l: t.feed(l)) for l in ('< b 5', 'hello', '> x y', '? a 6', '> a')]\nt.feed('< a 9')\nr, t.self_time()", [[True] * 5, {"a": 9}]), ("t = TraceProcessor()\nt.feed('> a 5')\nraises(ValueError, lambda: t.feed('< a 4')), raises(ValueError, lambda: TraceProcessor().feed('< a 4'))", [True, True])]),
    ("Find the slow path", "Add `slowest_path()`. Look at each call that has returned, together with the functions that led to it, and total the self time for each such path. Return the path with the largest total, such as `\"main > load > parse\"`. Break ties alphabetically, and return `None` if nothing has returned.",
     [("t = TraceProcessor()\nfor l in ['> main 0', '> load 10', '< load 40', '> load 50', '< load 95', '< main 100']: t.feed(l)\nt.slowest_path()", "main > load"), ("TraceProcessor().slowest_path()", None), ("t = TraceProcessor()\nfor l in ['> a 0', '> c 0', '< c 5', '> b 5', '< b 10', '< a 10']: t.feed(l)\nt.slowest_path()", "a > b")]),
], '''
from collections import Counter
class TraceProcessor:
    def __init__(self): self.stack, self.last, self.paths = [], 0, Counter()
    def feed(self, line):
        parts = line.split()
        if not parts: return
        if len(parts) != 3 or parts[0] not in "<>" or not parts[2].isdigit(): raise ValueError("bad line")
        kind, name, t = parts[0], parts[1], int(parts[2])
        if t < self.last: raise ValueError("time went backwards")
        if kind == "<" and (not self.stack or self.stack[-1][0] != name): raise ValueError("unexpected return")
        self.last = t
        if kind == ">": self.stack.append([name, t, 0]); return
        path = tuple(f[0] for f in self.stack)
        _, start, inner = self.stack.pop()
        self.paths[path] += t - start - inner
        if self.stack: self.stack[-1][2] += t - start
    def self_time(self):
        out = Counter()
        for p, t in self.paths.items(): out[p[-1]] += t
        return dict(out)
    def slowest_path(self):
        if not self.paths: return None
        return min((-t, " > ".join(p)) for p, t in self.paths.items())[1]
''')

# ---------------------------------------------------------------- Hard
I("delivery-grid", "Delivery Grid", "Hard", 60, ["Graphs", "Search"], """
A robot delivers parcels on a city grid, given as a list of equal-length strings. `#` is blocked, and a digit from `1` to `9` is the cost of entering that cell. The robot moves up, down, left or right. Positions are `(row, col)`.""", '''
def cheapest(grid: list[str], start: tuple, end: tuple) -> int:
    pass
''', [
    ("Cheapest route", "Write `cheapest(grid, start, end)`. Return the lowest total cost of getting from `start` to `end`, or `-1` if it's impossible. The starting cell costs nothing.",
     [("cheapest(['111', '991', '111'], (0, 0), (2, 0))", 6), ("cheapest(['1#1'], (0, 0), (0, 2))", -1), ("cheapest(['5'], (0, 0), (0, 0))", 0), ("cheapest(['191', '111'], (0, 0), (0, 2))", 4)]),
    ("Several stops", "Add `best_tour(grid, start, stops)`. Return the lowest cost of visiting every stop in any order, starting from `start` and finishing anywhere, or `-1` if a stop can't be reached. There are at most 8 stops.",
     [("best_tour(['11111'], (0, 2), [(0, 0), (0, 3)])", 4), ("best_tour(['11'], (0, 0), [])", 0), ("best_tour(['1#1'], (0, 0), [(0, 2)])", -1), ("best_tour(['111', '111', '111'], (0, 0), [(0, 2), (2, 2), (2, 0)])", 6)]),
    ("Battery", """
Add `cheapest_with_battery(grid, start, end, capacity, chargers)`. The robot starts with a full battery of `capacity`. Each step uses **one** unit, whatever the cell costs, and it can't move with an empty battery. Entering a cell in `chargers` refills it for free.

Return the lowest total cost, or `-1`.""",
     [("cheapest_with_battery(['11111'], (0, 0), (0, 4), 4, [])", 4), ("cheapest_with_battery(['11111'], (0, 0), (0, 4), 3, [])", -1), ("cheapest_with_battery(['11111'], (0, 0), (0, 4), 2, [(0, 2)])", 4), ("cheapest_with_battery(['191', '111'], (0, 0), (0, 2), 2, [])", 10)]),
], '''
import heapq
def _search(grid, start, end, capacity, chargers):
    full = float("inf") if capacity is None else capacity
    heap, best = [(0, -full, start)], {}
    while heap:
        cost, neg, (r, c) = heapq.heappop(heap); power = -neg
        if (r, c) == end: return cost
        if best.get((r, c), -1) >= power: continue
        best[r, c] = power
        if power <= 0: continue
        for a, b in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
            if 0 <= a < len(grid) and 0 <= b < len(grid[0]) and grid[a][b] != "#":
                heapq.heappush(heap, (cost + int(grid[a][b]), -(full if (a, b) in chargers else power - 1), (a, b)))
    return -1
def cheapest(grid, start, end): return _search(grid, start, end, None, ())
def cheapest_with_battery(grid, start, end, capacity, chargers): return _search(grid, start, end, capacity, set(chargers))
def best_tour(grid, start, stops):
    points = [start] + list(stops); n = len(points)
    d = [[cheapest(grid, a, b) for b in points] for a in points]
    if any(x < 0 for x in d[0]): return -1
    level = {(frozenset([0]), 0): 0}
    for _ in range(n - 1):
        new = {}
        for (seen, at), cost in level.items():
            for j in range(n):
                if j not in seen:
                    k = (seen | {j}, j); new[k] = min(new.get(k, float("inf")), cost + d[at][j])
        level = new
    return min(level.values())
''')

I("streaming-analytics", "Streaming Analytics", "Hard", 60, ["Streaming", "Data structures"], """
A dashboard shows live numbers from a stream of page views. Each view has a `time` in seconds, a `page` and a `user`.""", '''
class Analytics:
    def __init__(self, window: int = 60):
        pass

    def view(self, time: int, page: str, user: str) -> None:
        pass

    def count(self, now: int, page: str) -> int:
        pass
''', [
    ("Recent views", "Write `view(time, page, user)` and `count(now, page)`. `count` returns the number of views of a page in the last `window` seconds: those with `now - window < time <= now`. For this phase, times never go backwards.",
     [("a = Analytics(10)\na.view(0, 'x', 'u'); a.view(5, 'x', 'u'); a.view(5, 'y', 'u')\na.count(9, 'x'), a.count(10, 'x'), a.count(15, 'x'), a.count(15, 'z')", [2, 1, 0, 0])]),
    ("Top pages and visitors", """
- `top(now, k)` returns the `k` most viewed pages in the window as `[page, count]` pairs, with the highest first and ties in alphabetical order. Leave out pages with no views.
- `visitors(now, page)` returns how many different users viewed the page in the window.""",
     [("a = Analytics(10)\nfor t, p, u in [(1, 'b', 'u'), (2, 'a', 'u'), (3, 'c', 'u'), (4, 'c', 'v'), (5, 'c', 'v')]: a.view(t, p, u)\na.top(5, 2), a.visitors(5, 'c'), a.top(14, 5)", [[["c", 3], ["a", 1]], 2, [["c", 1]]]), ("Analytics().top(5, 3)", [])]),
    ("Late events", """
Events can now arrive late and out of order, and questions can be about any `now`, including earlier ones.

- `view` returns `True` if the event was counted.
- An event more than `window` seconds older than the newest event seen so far is dropped, and `view` returns `False`.
- `count`, `top` and `visitors` must be right for every event that was counted.""",
     [("a = Analytics(10)\na.view(20, 'x', 'u'), a.view(12, 'x', 'v'), a.view(10, 'x', 'w'), a.view(9, 'x', 'w'), a.count(20, 'x'), a.count(15, 'x'), a.visitors(20, 'x')", [True, True, True, False, 2, 2, 2]), ("a = Analytics(5)\na.view(10, 'b', 'u'); a.view(7, 'a', 'u'); a.view(8, 'a', 'u')\na.top(9, 3), a.top(10, 3), a.count(6, 'a')", [[["a", 2]], [["a", 2], ["b", 1]], 0])]),
], '''
import bisect
from collections import defaultdict
class Analytics:
    def __init__(self, window=60): self.w, self.e, self.newest = window, defaultdict(list), float("-inf")
    def view(self, t, page, user):
        if t < self.newest - self.w: return False
        self.newest = max(self.newest, t)
        bisect.insort(self.e[page], (t, user)); return True
    def _in(self, now, page):
        e = self.e.get(page, [])
        key = lambda x: x[0]
        return e[bisect.bisect_right(e, now - self.w, key=key):bisect.bisect_right(e, now, key=key)]
    def count(self, now, page): return len(self._in(now, page))
    def visitors(self, now, page): return len({u for _, u in self._in(now, page)})
    def top(self, now, k):
        c = [(p, self.count(now, p)) for p in self.e]
        return [[p, n] for p, n in sorted(c, key=lambda x: (-x[1], x[0])) if n][:k]
''')

I("build-system", "Build System", "Hard", 60, ["Graphs", "Scheduling"], """
Build the planner for a build tool. `targets` maps each target to the list of targets it depends on, such as `{"app": ["lib"], "lib": []}`.""", '''
class BuildError(Exception):
    pass


def build_order(targets: dict[str, list[str]], goal: str) -> list[str]:
    pass
''', [
    ("Build order", "Write `build_order(targets, goal)`. Return the targets needed for `goal`, with dependencies before whatever uses them. When several could come next, pick the first alphabetically. Leave out targets that aren't needed. Raise `BuildError` if a needed target isn't defined.",
     [("build_order({'app': ['lib', 'ui'], 'ui': ['lib'], 'lib': [], 'docs': []}, 'app')", ["lib", "ui", "app"]), ("build_order({'z': ['b', 'a'], 'a': [], 'b': []}, 'z')", ["a", "b", "z"]), ("raises(BuildError, lambda: build_order({'a': ['b']}, 'a'))", True), ("raises(BuildError, lambda: build_order({}, 'a'))", True)]),
    ("Cycles", "If the needed targets form a cycle, raise `BuildError` with a message containing the cycle, such as `a -> b -> a`. Start it from the member that comes first alphabetically. There's never more than one cycle, and cycles in targets that aren't needed don't matter.",
     [("def msg(f):\n    try: f()\n    except BuildError as e: return str(e)\n'a -> b -> a' in msg(lambda: build_order({'b': ['a'], 'a': ['b']}, 'b'))", True), ("def msg(f):\n    try: f()\n    except BuildError as e: return str(e)\n'b -> d -> c -> b' in msg(lambda: build_order({'a': ['c'], 'c': ['b'], 'b': ['d'], 'd': ['c']}, 'a'))", True), ("build_order({'a': [], 'x': ['y'], 'y': ['x']}, 'a')", ["a"])]),
    ("Parallel builds", """
Add `build_time(targets, goal, seconds, workers)`. `seconds` maps each target to its build time. Up to `workers` targets can build at once, and one can start as soon as all its dependencies are finished and a worker is free.

When there are more ready targets than workers, start the alphabetically first ones. Return the total time.""",
     [("build_time({'app': ['a', 'b'], 'a': [], 'b': []}, 'app', {'app': 1, 'a': 5, 'b': 3}, 2)", 6), ("build_time({'app': ['a', 'b'], 'a': [], 'b': []}, 'app', {'app': 1, 'a': 5, 'b': 3}, 1)", 9), ("build_time({'g': ['a', 'b', 'c'], 'a': [], 'b': [], 'c': ['a']}, 'g', {'g': 1, 'a': 2, 'b': 4, 'c': 3}, 2)", 6), ("build_time({'g': ['a', 'b', 'c'], 'a': [], 'b': [], 'c': []}, 'g', {'g': 0, 'a': 1, 'b': 1, 'c': 5}, 2)", 6)]),
], '''
import heapq
class BuildError(Exception): pass
def _needed(targets, goal):
    need, path = {}, []
    def go(t):
        if t in path:
            c = path[path.index(t):]; i = c.index(min(c)); c = c[i:] + c[:i]
            raise BuildError("cycle: " + " -> ".join(c + c[:1]))
        if t in need: return
        if t not in targets: raise BuildError("unknown target " + t)
        path.append(t)
        for d in targets[t]: go(d)
        path.pop(); need[t] = set(targets[t])
    go(goal)
    return need
def build_order(targets, goal):
    need, out = _needed(targets, goal), []
    while need:
        t = min(t for t, d in need.items() if not d)
        out.append(t); del need[t]
        for d in need.values(): d.discard(t)
    return out
def build_time(targets, goal, seconds, workers):
    need, running, now = _needed(targets, goal), [], 0
    while need or running:
        for t in sorted(t for t, d in need.items() if not d)[:workers - len(running)]:
            heapq.heappush(running, (now + seconds[t], t)); del need[t]
        now = running[0][0]
        while running and running[0][0] == now:
            t = heapq.heappop(running)[1]
            for d in need.values(): d.discard(t)
    return now
''')

I("word-bag-maximizer", "Word Bag Maximizer", "Hard", 60, ["Optimisation"], """
You have a bag of letter tiles and want the best-scoring words from a dictionary. Letters are lowercase, and `values` gives the points for each letter. A letter that isn't in `values` is worth 0.""", '''
def best_word(tiles: str, words: list[str], values: dict[str, int]) -> str | None:
    pass
''', [
    ("Best single word", "Write `best_word(tiles, words, values)`. Return the highest-scoring word you can spell using each tile at most once. Break ties alphabetically, and return `None` if you can't spell any.",
     [("best_word('tca', ['cat', 'act', 'at'], {'c': 3, 'a': 1, 't': 1})", "act"), ("best_word('ab', ['abb', 'zoo'], {'a': 1, 'b': 1, 'z': 9, 'o': 1})", None), ("best_word('zaab', ['aab', 'za'], {'z': 10, 'a': 1, 'b': 3})", "za")]),
    ("Blank tiles", "A `?` in `tiles` can stand for any letter but scores 0. When a word could use either a real tile or a blank for a letter, use whichever gives the highest score.",
     [("best_word('c?t', ['cat', 'cot', 'dog'], {'c': 3, 'a': 1, 't': 1, 'o': 2, 'd': 2, 'g': 2})", "cat"), ("best_word('??', ['hi', 'abc'], {})", "hi"), ("best_word('a?', ['aa', 'ab', 'q'], {'a': 2, 'b': 5, 'q': 10})", "aa")]),
    ("Best set of words", "Add `best_score(tiles, words, values)`. Return the highest total score from spelling **several** words with one bag of tiles, using each tile once and each dictionary word at most once. There are no blanks in this phase, and at most 15 words.",
     [("best_score('dogcat', ['dog', 'cat', 'coat', 'god'], {c: 1 for c in 'abcdefghijklmnopqrstuvwxyz'})", 6), ("best_score('aab', ['aab', 'a', 'ab'], {'a': 1, 'b': 2})", 4), ("best_score('aaa', ['a', 'aa'], {'a': 1})", 3), ("best_score('x', ['y'], {'x': 1, 'y': 1})", 0)]),
], '''
from collections import Counter
def _score(tiles, word, values):
    have, need = Counter(tiles), Counter(word)
    if sum((need - have).values()) > have["?"]: return None
    return sum(values.get(c, 0) * min(n, have[c]) for c, n in need.items())
def best_word(tiles, words, values):
    s = [(-x, w) for w in words if (x := _score(tiles, w, values)) is not None]
    return min(s)[1] if s else None
def best_score(tiles, words, values):
    bags = [(Counter(w), sum(values.get(c, 0) for c in w)) for w in words]
    def go(i, have):
        if i == len(bags): return 0
        best = go(i + 1, have)
        need, s = bags[i]
        if all(have[c] >= n for c, n in need.items()): best = max(best, s + go(i + 1, have - need))
        return best
    return go(0, Counter(tiles))
''')

I("kitchen-rush", "Kitchen Rush", "Hard", 60, ["Simulation", "Scheduling"], """
Simulate a restaurant kitchen. An order is `{"id", "time", "minutes"}`: when it arrives and how long it takes to cook. Orders are listed by arrival time, and each cook makes one order at a time without stopping.""", '''
def run_kitchen(orders: list[dict], cooks: int) -> dict:
    pass
''', [
    ("First come, first served", "Write `run_kitchen(orders, cooks)`. Start orders in the order they're listed, each as soon as a cook is free. Return `{order id: finish time}`.",
     [("run_kitchen([{'id': 'a', 'time': 0, 'minutes': 5}, {'id': 'b', 'time': 1, 'minutes': 2}], 1)", {"a": 5, "b": 7}), ("run_kitchen([{'id': 'a', 'time': 0, 'minutes': 5}, {'id': 'b', 'time': 1, 'minutes': 2}, {'id': 'c', 'time': 2, 'minutes': 1}], 2)", {"a": 5, "b": 3, "c": 4}), ("run_kitchen([], 3)", {}), ("run_kitchen([{'id': 'a', 'time': 9, 'minutes': 1}], 1)", {"a": 10})]),
    ("VIP orders", "An order can have `\"vip\": True`. Whenever a cook becomes free, VIP orders that are waiting go before the others. Within each group, keep the listed order. An order that arrives at the moment a cook becomes free counts as waiting. Orders already cooking aren't interrupted.",
     [("run_kitchen([{'id': 'a', 'time': 0, 'minutes': 5}, {'id': 'b', 'time': 1, 'minutes': 2}, {'id': 'c', 'time': 5, 'minutes': 1, 'vip': True}], 1)", {"a": 5, "c": 6, "b": 8}), ("run_kitchen([{'id': 'a', 'time': 0, 'minutes': 5}, {'id': 'b', 'time': 1, 'minutes': 2}, {'id': 'c', 'time': 6, 'minutes': 1, 'vip': True}], 1)", {"a": 5, "b": 7, "c": 8})]),
    ("How many cooks?", "An order can have a `\"due\"` time. Add `cooks_needed(orders, limit)`, which returns the smallest number of cooks from 1 to `limit` for which every order finishes by its due time, or `-1` if none works. Orders without a due time can finish whenever.",
     [("cooks_needed([{'id': 'a', 'time': 0, 'minutes': 5, 'due': 5}, {'id': 'b', 'time': 0, 'minutes': 5, 'due': 6}], 5)", 2), ("cooks_needed([{'id': 'a', 'time': 0, 'minutes': 5, 'due': 4}], 9)", -1), ("cooks_needed([{'id': 'a', 'time': 0, 'minutes': 5}], 9)", 1), ("cooks_needed([], 2)", 1)]),
], '''
import heapq
def run_kitchen(orders, cooks):
    free, waiting, out, i = [0] * cooks, [], {}, 0
    while i < len(orders) or waiting:
        now = free[0]
        if not waiting: now = max(now, orders[i]["time"])
        while i < len(orders) and orders[i]["time"] <= now:
            heapq.heappush(waiting, (not orders[i].get("vip", False), i)); i += 1
        _, j = heapq.heappop(waiting)
        end = max(now, orders[j]["time"]) + orders[j]["minutes"]
        heapq.heapreplace(free, end); out[orders[j]["id"]] = end
    return out
def cooks_needed(orders, limit):
    for n in range(1, limit + 1):
        done = run_kitchen(orders, n)
        if all(done[o["id"]] <= o.get("due", float("inf")) for o in orders): return n
    return -1
''')

# ---------------------------------------------------------------- API integration
I("invoice-sync", "Invoice Sync", "Medium", 60, ["API integration", "Finance"], """
A small-business accounting app copies invoices from a partner's API. The API returns them one page at a time, and it's sometimes slow or overloaded.

The API client is already written. Read it before you start; you can't change it.""", '''
def fetch_invoices(api, sleep=None, since=None) -> list[dict]:
    pass
''', [
    ("Read every page", """
Write `fetch_invoices(api)`. Call `api.get("/invoices", cursor=...)` until you have every page, and return all the invoices in order.

Each successful response has a `data` dict: `{"items": [...], "next": cursor or None}`. Leave out the cursor, or pass `None`, for the first page.""",
     [("[i['id'] for i in fetch_invoices(InvoiceApi(make(5)))]", [1, 2, 3, 4, 5]), ("fetch_invoices(InvoiceApi([]))", []), ("a = InvoiceApi(make(4))\nfetch_invoices(a)\nlen(a.calls)", 2)]),
    ("Handle failures", """
Check `response.status`, and use the `sleep(seconds)` function you're given instead of `time.sleep`.

- **429**: wait for the number of seconds in `headers["Retry-After"]`, then try again.
- **500 or higher**: wait 1 second, then 2, then 4, before trying again.
- **Anything else that isn't 200**: raise `ApiError` straight away.

Allow at most 3 retries per page. If the page still fails, raise `ApiError`. `ApiError` already exists in the client.""",
     [("s = []\nr = fetch_invoices(InvoiceApi(make(3), fail=[500, 503]), sleep=s.append)\nlen(r), s", [3, [1, 2]]), ("s = []\nr = fetch_invoices(InvoiceApi(make(1), fail=[429]), sleep=s.append)\nlen(r), s", [1, [7]]), ("s = []\nraises(ApiError, lambda: fetch_invoices(InvoiceApi(make(1), fail=[500] * 4), sleep=s.append)), s", [True, [1, 2, 4]]), ("s = []\nraises(ApiError, lambda: fetch_invoices(InvoiceApi(make(1), fail=[401]), sleep=s.append)), s", [True, []]), ("s = []\nlen(fetch_invoices(InvoiceApi(make(4), fail=[500, 500, 500, 0, 500]), sleep=s.append)), s", [4, [1, 2, 4, 1]])]),
    ("Sync safely", """
Add `sync(api, store, sleep)`. `store` is a dict: `{"invoices": {id: invoice}, "last_sync": time or None}`.

- Ask only for what changed by passing `since=store["last_sync"]` to `api.get`.
- Add new invoices and update changed ones. If the stored copy has an equal or later `updated` time, leave it alone.
- Set `last_sync` to the latest `updated` time you've seen, or leave it as it was if nothing came back.
- If the API fails partway, leave `store` exactly as it was and let the error through.

Return `{"created": n, "updated": n, "unchanged": n}`.""",
     [("st = {'invoices': {}, 'last_sync': None}\na = InvoiceApi(make(3))\nsync(a, st, lambda s: 0), st['last_sync'], sync(a, st, lambda s: 0)", [{"created": 3, "updated": 0, "unchanged": 0}, 3, {"created": 0, "updated": 0, "unchanged": 1}]), ("st = {'invoices': {1: {'id': 1, 'total': 5, 'updated': 0}}, 'last_sync': 0}\nsync(InvoiceApi(make(2)), st, lambda s: 0), st['invoices'][1]['total']", [{"created": 1, "updated": 1, "unchanged": 0}, 100]),
      ("st = {'invoices': {}, 'last_sync': None}\nraises(ApiError, lambda: sync(InvoiceApi(make(4), fail=[0, 400]), st, lambda s: 0)), st", [True, {"invoices": {}, "last_sync": None}]), ("st = {'invoices': {}, 'last_sync': 99}\nsync(InvoiceApi(make(2)), st, lambda s: 0), st['last_sync']", [{"created": 0, "updated": 0, "unchanged": 0}, 99])]),
], '''
import time
def _get(api, sleep, **params):
    for attempt in range(4):
        r = api.get("/invoices", **params)
        if r.status == 200: return r.data
        if attempt == 3 or (r.status != 429 and r.status < 500): break
        sleep(r.headers["Retry-After"] if r.status == 429 else 2 ** attempt)
    raise ApiError(f"invoices failed with status {r.status}")
def fetch_invoices(api, sleep=time.sleep, since=None):
    items, cursor = [], None
    while True:
        page = _get(api, sleep, cursor=cursor, since=since)
        items += page["items"]; cursor = page["next"]
        if cursor is None: return items
def sync(api, store, sleep=time.sleep):
    counts = {"created": 0, "updated": 0, "unchanged": 0}
    items, mine = fetch_invoices(api, sleep, store["last_sync"]), store["invoices"]
    for i in items:
        old = mine.get(i["id"])
        kind = "created" if old is None else "updated" if i["updated"] > old["updated"] else "unchanged"
        counts[kind] += 1
        if kind != "unchanged": mine[i["id"]] = i
    if items: store["last_sync"] = max(i["updated"] for i in items)
    return counts
''', support='''
class ApiError(Exception):
    pass


class Response:
    def __init__(self, status, data=None, headers=None):
        self.status, self.data, self.headers = status, data, headers or {}


class InvoiceApi:
    """A stand-in for the partner's API. `fail` lists statuses to return first (0 means succeed)."""
    PAGE_SIZE = 2

    def __init__(self, invoices, fail=()):
        self.invoices, self.fail, self.calls = invoices, list(fail), []

    def get(self, path, cursor=None, since=None):
        self.calls.append((path, cursor, since))
        status = self.fail.pop(0) if self.fail else 0
        if status:
            return Response(status, headers={"Retry-After": 7} if status == 429 else {})
        # `since` is inclusive, so the newest invoice from the last sync comes back again.
        rows = [dict(i) for i in self.invoices if since is None or i["updated"] >= since]
        start = cursor or 0
        end = start + self.PAGE_SIZE
        return Response(200, {"items": rows[start:end], "next": end if end < len(rows) else None})


def make(n):
    """Sample invoices with ids and update times 1 to n."""
    return [{"id": i, "total": i * 100, "updated": i} for i in range(1, n + 1)]
''')

I("payment-webhooks", "Payment Webhooks", "Medium", 60, ["API integration", "Finance", "Security"], """
A payment company calls your server whenever something happens to a payment. These calls are webhooks. They can arrive twice, in the wrong order, or from someone pretending to be the payment company.

The body is JSON text such as `{"id": "e1", "payment": "p1", "type": "paid", "amount": 500, "seq": 1}`.""", '''
import json


class WebhookHandler:
    def __init__(self, secret: str = ""):
        pass

    def handle(self, body: str, headers: dict | None = None) -> int:
        """Return an HTTP status code."""
        pass

    def status(self, payment: str) -> str | None:
        pass
''', [
    ("Handle events", """
Write `handle(body)` and `status(payment)`. The event types are `created`, `paid`, `refunded` and `failed`. A payment's status is the type of the last event applied to it, or `None` if there hasn't been one.

Return `200` when an event is accepted. Return `400` if the body isn't valid JSON, isn't an object, is missing `id`, `payment`, `type` or `seq`, or has an unknown type.""",
     [("h = WebhookHandler()\nh.handle(event('e1', 'p1', 'created', 1)), h.handle(event('e2', 'p1', 'paid', 2)), h.status('p1'), h.status('p9')", [200, 200, "paid", None]), ("h = WebhookHandler()\n[h.handle(b) for b in ('{oops', '[]', '{\"id\": \"e1\"}', event('e1', 'p1', 'exploded', 1))], h.status('p1')", [[400] * 4, None])]),
    ("Duplicates and order", """
- If an event `id` was already accepted, return `200` again but don't apply it a second time.
- `seq` counts up for each payment. If an event has a lower `seq` than one already applied to that payment, accept it with `200` but don't let it change the status.
- Add `paid_total()`, which adds up the `amount` of every accepted `paid` event and subtracts every accepted `refunded` one, whatever order they arrive in.""",
     [("h = WebhookHandler()\nh.handle(event('e2', 'p1', 'paid', 2, 500)), h.handle(event('e1', 'p1', 'created', 1)), h.handle(event('e2', 'p1', 'paid', 2, 500)), h.status('p1'), h.paid_total()", [200, 200, 200, "paid", 500]), ("h = WebhookHandler()\nh.handle(event('e3', 'p1', 'refunded', 3, 200)); h.handle(event('e2', 'p1', 'paid', 2, 500))\nh.status('p1'), h.paid_total()", ["refunded", 300])]),
    ("Check the sender", """
If the handler was created with a non-empty `secret`, check every call before looking at the body:

- `headers["X-Timestamp"]` holds the time the call was sent, in seconds, as text.
- `headers["X-Signature"]` must be the HMAC-SHA256, in hex, of `timestamp + "." + body`, using the secret as the key.

Return `401` if a header is missing, the signature is wrong, or the timestamp is more than 300 seconds away from `self.now()`. Compare signatures in a way that's safe against timing attacks. Add a `now` method that returns the current time; the tests replace it.""",
     [("h = WebhookHandler('k'); h.now = lambda: 1000\nb = event('e1', 'p1', 'paid', 1, 5)\nh.handle(b, sign('k', b, 1000)), h.handle(b, sign('bad', b, 1000)), h.handle(b, {}), h.handle(b)", [200, 401, 401, 401]), ("h = WebhookHandler('k'); h.now = lambda: 1000\nb = event('e1', 'p1', 'paid', 1, 5)\nh.handle(b, sign('k', b, 699)), h.handle(b, sign('k', b, 700)), h.handle(b + ' ', sign('k', b, 1000)), h.paid_total()", [401, 200, 401, 5]), ("h = WebhookHandler('k'); h.now = lambda: 0\nh.handle('{oops', sign('k', '{oops', 0)), h.handle('{oops', {'X-Timestamp': 'soon', 'X-Signature': 'x'})", [400, 401])]),
], '''
import hashlib, hmac, json, time
TYPES = {"created", "paid", "refunded", "failed"}
class WebhookHandler:
    def __init__(self, secret=""): self.secret, self.seen, self.latest, self.total = secret, set(), {}, 0
    def now(self): return time.time()
    def _trusted(self, body, headers):
        stamp, given = headers.get("X-Timestamp", ""), headers.get("X-Signature", "")
        want = hmac.new(self.secret.encode(), f"{stamp}.{body}".encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(want.encode(), given.encode()): return False
        try: return abs(self.now() - float(stamp)) <= 300
        except ValueError: return False
    def handle(self, body, headers=None):
        if self.secret and not self._trusted(body, headers or {}): return 401
        try: e = json.loads(body)
        except ValueError: return 400
        if not isinstance(e, dict) or not {"id", "payment", "type", "seq"} <= e.keys() or e["type"] not in TYPES: return 400
        if e["id"] in self.seen: return 200
        self.seen.add(e["id"])
        self.total += {"paid": 1, "refunded": -1}.get(e["type"], 0) * e.get("amount", 0)
        if e["seq"] >= self.latest.get(e["payment"], (float("-inf"),))[0]: self.latest[e["payment"]] = (e["seq"], e["type"])
        return 200
    def status(self, p): return self.latest[p][1] if p in self.latest else None
    def paid_total(self): return self.total
''', support='''
import hashlib
import hmac
import json


def event(id, payment, type, seq, amount=0):
    """Build a webhook body."""
    return json.dumps({"id": id, "payment": payment, "type": type, "seq": seq, "amount": amount})


def sign(secret, body, timestamp):
    """Build the headers the payment company would send."""
    text = f"{timestamp}.{body}".encode()
    return {"X-Timestamp": str(timestamp), "X-Signature": hmac.new(secret.encode(), text, hashlib.sha256).hexdigest()}
''')

I("money-dashboard", "Money Dashboard", "Hard", 60, ["API integration", "Finance", "Web app"], """
You're building the server side of a personal finance web app. Its home page needs data from three services: accounts, transactions and exchange rates. Any of them can fail or be slow.

The service clients are already written. Money is in whole cents.""", '''
class Dashboard:
    def __init__(self, services, clock):
        """`services` has accounts, transactions and rates. `clock()` returns the time in seconds."""
        self.services = services
        self.clock = clock

    def load(self, user: str) -> dict:
        pass
''', [
    ("Combine the services", """
Write `load(user)`. Return:

`{"accounts": [{"id", "name", "balance", "recent"}], "total": ...}`

- `services.accounts(user)` returns a list of `{"id", "name", "balance", "currency"}`.
- `services.transactions(account_id)` returns a list of `{"time", "amount"}` in no particular order. `recent` holds the amounts of the 3 newest, newest first.
- `services.rates()` returns how many USD one unit of each currency is worth, such as `{"USD": 1, "EUR": 2}`. `total` is all the balances in USD cents, added up and then rounded.""",
     [("Dashboard(Services(), lambda: 0).load('ann')", {"accounts": [{"id": "a1", "name": "Checking", "balance": 1000, "recent": [-40, 30, -20]}, {"id": "a2", "name": "Euro", "balance": 300, "recent": []}], "total": 1600}), ("Dashboard(Services(), lambda: 0).load('new')", {"accounts": [], "total": 0})]),
    ("Survive failures", """
A client raises `ServiceError` when its service is down. The page should still show what it can:

- Transactions fail for an account: its `recent` is `None`, and the other accounts are unaffected.
- Rates fail: `total` is `None`.
- Accounts fail: let the `ServiceError` through, because there's nothing to show.

Add `"warnings"` to the result: a sorted list, without repeats, of the services that failed (`"transactions"`, `"rates"`). Leave the key out if nothing failed.""",
     [("Dashboard(Services(down=['rates']), lambda: 0).load('ann')['total'], Dashboard(Services(down=['rates']), lambda: 0).load('ann')['warnings']", [None, ["rates"]]), ("r = Dashboard(Services(down=['transactions:a1', 'rates']), lambda: 0).load('ann')\n[a['recent'] for a in r['accounts']], r['warnings']", [[None, []], ["rates", "transactions"]]), ("raises(ServiceError, lambda: Dashboard(Services(down=['accounts']), lambda: 0).load('ann'))", True), ("'warnings' in Dashboard(Services(), lambda: 0).load('ann')", False)]),
    ("Cache", """
The services are slow, so cache what they return:

- Accounts and transactions for 30 seconds, and rates for 3600 seconds. A value exactly that old has expired.
- Never cache a failure.
- If the rates service fails but there's an expired copy, use the old copy and add `"rates (old)"` to `warnings` instead of `"rates"`.
- Add `refresh(user)`, which reloads that user's accounts and transactions even if they're cached, and returns the same result as `load`. It doesn't reload rates that are still fresh.""",
     [("s = Services(); t = [0]; d = Dashboard(s, lambda: t[0])\nd.load('ann'); n = len(s.calls); d.load('ann'); m = len(s.calls); t[0] = 30; d.load('ann')\nn, m, len(s.calls)", [4, 4, 7]), ("s = Services(); t = [0]; d = Dashboard(s, lambda: t[0])\nd.load('ann'); s.down = ['rates']; t[0] = 3600\nr = d.load('ann')\nr['total'], r['warnings']", [1600, ["rates (old)"]]), ("s = Services(down=['rates']); d = Dashboard(s, lambda: 0)\nd.load('ann'); s.down = []\nr = d.load('ann')\nr['total'], 'warnings' in r", [1600, False]),
      ("s = Services(); d = Dashboard(s, lambda: 0)\nd.load('ann'); s.calls.clear(); d.refresh('ann')\nsorted(s.calls)", ["accounts:ann", "transactions:a1", "transactions:a2"])]),
], '''
class Dashboard:
    def __init__(self, services, clock): self.services, self.clock, self.cache = services, clock, {}
    def _get(self, key, ttl, call, force=False):
        hit = self.cache.get(key)
        if hit and not force and self.clock() - hit[0] < ttl: return hit[1]
        value = call()
        self.cache[key] = (self.clock(), value)
        return value
    def refresh(self, user): return self.load(user, True)
    def load(self, user, force=False):
        s, warnings, out = self.services, set(), []
        accounts = self._get(("accounts", user), 30, lambda: s.accounts(user), force)
        for a in accounts:
            try:
                tx = self._get(("transactions", a["id"]), 30, lambda: s.transactions(a["id"]), force)
                recent = [t["amount"] for t in sorted(tx, key=lambda t: -t["time"])[:3]]
            except ServiceError: recent = None; warnings.add("transactions")
            out.append({"id": a["id"], "name": a["name"], "balance": a["balance"], "recent": recent})
        try: rates = self._get("rates", 3600, s.rates)
        except ServiceError:
            rates = self.cache.get("rates", (0, None))[1]
            warnings.add("rates (old)" if rates else "rates")
        result = {"accounts": out, "total": round(sum(a["balance"] * rates[a["currency"]] for a in accounts)) if rates else None}
        if warnings: result["warnings"] = sorted(warnings)
        return result
''', support='''
class ServiceError(Exception):
    pass


class Services:
    """Stand-ins for three web services. `down` lists the ones that fail; `calls` records every request."""

    def __init__(self, down=()):
        self.down, self.calls = list(down), []

    def _call(self, name, detail=""):
        full = f"{name}:{detail}" if detail else name
        self.calls.append(full)
        if name in self.down or full in self.down:
            raise ServiceError(f"{name} is unavailable")

    def accounts(self, user):
        self._call("accounts", user)
        return [{"id": "a1", "name": "Checking", "balance": 1000, "currency": "USD"},
                {"id": "a2", "name": "Euro", "balance": 300, "currency": "EUR"}] if user == "ann" else []

    def transactions(self, account_id):
        self._call("transactions", account_id)
        return [{"time": 2, "amount": -20}, {"time": 9, "amount": -40}, {"time": 1, "amount": 10},
                {"time": 5, "amount": 30}] if account_id == "a1" else []

    def rates(self):
        self._call("rates")
        return {"USD": 1, "EUR": 2}
''')

# ---------------------------------------------------------------- extra checks, keyed "exercise/phase"
_extra = json.loads((Path(__file__).parent / "bank" / "extra_checks.json").read_text("utf-8"))
for _e in INTERVIEWS:
    for _n, _phase in enumerate(_e["phases"], 1):
        _phase["checks"] += [dict(args=[c], expected=x) for c, x in _extra.get(f"{_e['id']}/{_n}", [])]
