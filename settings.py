"""Reads config.json, which is optional. See config.example.json and the README."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILE = Path(os.environ.get("PRACTICE_CONFIG") or ROOT / "config.json")
DEFAULTS = {"port": 8765, "ai": "claude-code", "models": [], "base_url": "http://localhost:11434/v1", "api_key_env": ""}


def load(path=FILE):
    """The defaults plus whatever the file changes. Raises ValueError with a readable message."""
    try:
        mine = json.loads(path.read_text("utf-8-sig"))
    except FileNotFoundError:
        mine = {}
    except ValueError as err:
        raise ValueError(f"{path.name} isn't valid JSON: {err}") from None
    if not isinstance(mine, dict):
        raise ValueError(f"{path.name} must be a JSON object.")
    for key, value in mine.items():
        if key not in DEFAULTS:
            raise ValueError(f"{path.name} has an unknown setting, {key!r}. Use: {', '.join(DEFAULTS)}.")
        if type(value) is not type(DEFAULTS[key]):
            raise ValueError(f"{path.name}: {key!r} should look like {json.dumps(DEFAULTS[key])}.")
    if not all(isinstance(m, str) and m for m in mine.get("models", [])):
        raise ValueError(f"{path.name}: 'models' must be a list of model names.")
    return DEFAULTS | mine


try:
    CONFIG = load()
except ValueError as problem:
    sys.exit(str(problem))
