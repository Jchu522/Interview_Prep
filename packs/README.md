# Problem packs

Each `.json` file in this folder is one problem. Subfolders are fine, so a set of problems can live in its own folder.

1. Copy `_example.json` to a new name, such as `packs/graphs/shortest-ferry.json`. Files whose names start with `_` stay out of the app.
2. Fill it in, then check it: `python tests/check_packs.py`
3. Restart the app. The problem appears under its topic.

| Field | What it holds |
|---|---|
| `title`, `statement` | Text in your own words. The statement can use simple Markdown |
| `topic` | An existing topic, or a new name to start a new section |
| `difficulty` | `Easy`, `Medium` or `Hard` |
| `signature` | `methodName(arg: List[int], k: int) -> int`, without `self` |
| `solution` | A `class Solution` that passes every test. The page never gets it |
| `tests` | At least 3 of `{"args": [...], "expected": ...}`. The first 3 are shown as examples |
| `arg_kinds` | Optional. One per argument: `json`, `list` (linked list) or `tree`. The default is all `json` |
| `ret_kind` | Optional. The same choices for the result |
| `compare` | Optional. `exact`, `unordered`, `unordered_deep` (inner lists in any order too) or `float` |
| `number`, `url` | Optional. Shown on the page |

Write linked lists as arrays, and trees as level-order arrays with `null` for missing children.

**Sharing one you added from the page:** those are saved in `data/custom/` in this same format. Copy the file here and run the check. Problems added before this format existed have a `starter` field and no `solution`, so they need rewriting first.

A pack's code runs on your computer with no sandbox when you run the check, so read packs from other people first.
