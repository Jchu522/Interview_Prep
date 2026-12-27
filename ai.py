"""The AI helpers. Everything else in the app calls `ask` or `ask_text` and doesn't know which one is in use.

To add another helper, write a class with the same four parts as the ones below and add it to HELPERS:
    name            what the page calls it
    models          model names for the menu. The first is the default
    problem()       None if it's ready, or what the user should do to set it up
    ask(system, prompt, model)
                    yields {"text": str} as the answer arrives, then {"done": True} or {"error": str}
"""
import json
import os
import shutil
import subprocess
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

from settings import CONFIG

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
ANSWER_SECONDS = 240


class ClaudeCode:
    """Runs the `claude` command, so it uses whatever that is signed in with. Claude gets no tools."""
    name = "Claude"

    def __init__(self, config):
        self.models = config["models"] or ["sonnet", "opus", "haiku"]

    def path(self):
        fallback = Path.home() / ".local" / "bin" / ("claude.exe" if os.name == "nt" else "claude")
        return shutil.which("claude") or (str(fallback) if fallback.exists() else None)

    def problem(self):
        if not self.path():
            return ("Claude Code wasn't found. Install it from https://claude.com/claude-code, run `claude` once to sign in, "
                    "then restart this app. To use another AI helper or none, see the README.")

    def ask(self, system, prompt, model):
        cmd = [self.path(), "-p", "--safe-mode", "--strict-mcp-config", "--disable-slash-commands",
               "--no-session-persistence", "--tools", "", "--system-prompt", system, "--model", model,
               "--output-format", "stream-json", "--include-partial-messages", "--verbose"]
        with tempfile.TemporaryFile() as errors:
            proc = subprocess.Popen(cmd, cwd=tempfile.gettempdir(), stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=errors, creationflags=NO_WINDOW)
            watchdog = threading.Timer(ANSWER_SECONDS, proc.kill)
            watchdog.start()
            finished = False
            try:
                proc.stdin.write(prompt.encode("utf-8"))
                proc.stdin.close()
                for raw in proc.stdout:
                    try:
                        event = json.loads(raw)
                    except ValueError:
                        continue
                    kind = event.get("type")
                    if kind == "stream_event":
                        delta = event["event"].get("delta") or {}
                        if delta.get("type") == "text_delta":
                            yield {"text": delta["text"]}
                    elif kind == "rate_limit_event":
                        windows = (event.get("rate_limit_info") or {}).get("unifiedWindows") or {}
                        if windows:
                            yield {"usage": {k: {"used": v.get("utilization"), "resets": v.get("resetsAt")}
                                             for k, v in windows.items()}}
                    elif kind == "result":
                        finished = True
                        if event.get("is_error"):
                            yield {"error": str(event.get("result") or "Claude couldn't answer.")}
                        else:
                            yield {"done": True}
                proc.wait()
                if not finished:
                    errors.seek(0)
                    detail = errors.read().decode("utf-8", "replace").strip()[-500:]
                    yield {"error": detail or "Claude stopped before finishing its answer."}
            finally:
                watchdog.cancel()
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
                proc.stdout.close()


class ChatCompletions:
    """Any server with an OpenAI-style /chat/completions endpoint, such as Ollama or LM Studio on this computer."""
    name = "AI tutor"

    def __init__(self, config):
        self.models, self.url, self.key_env = config["models"], config["base_url"].rstrip("/"), config["api_key_env"]

    def problem(self):
        if not self.models:
            return "Add at least one model name to `models` in config.json, then restart this app."
        if self.key_env and not os.environ.get(self.key_env):
            return f"Set the environment variable {self.key_env} to your API key, then restart this app from a new terminal."

    def ask(self, system, prompt, model):
        headers = {"Content-Type": "application/json"}
        if self.key_env:
            headers["Authorization"] = "Bearer " + os.environ[self.key_env]
        body = {"model": model, "stream": True,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}]}
        request = urllib.request.Request(self.url + "/chat/completions", json.dumps(body).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=ANSWER_SECONDS) as res:
                for raw in res:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        yield {"done": True}
                        return
                    event = json.loads(data)
                    if event.get("error"):
                        yield {"error": self.message(event)}
                        return
                    choice = (event.get("choices") or [{}])[0]
                    text = (choice.get("delta") or {}).get("content")
                    if text:
                        yield {"text": text}
                    if choice.get("finish_reason") == "length":
                        yield {"error": "The answer was too long and got cut off."}
                        return
            yield {"error": "The AI server stopped before finishing its answer."}
        except urllib.error.HTTPError as err:
            try:
                detail = self.message(json.loads(err.read(20_000)))
            except (ValueError, AttributeError):
                detail = err.reason
            yield {"error": f"The AI server answered {err.code}: {detail}"}
        except OSError as err:
            yield {"error": f"Couldn't reach the AI server at {self.url}: {getattr(err, 'reason', err)}"}
        except ValueError:
            yield {"error": "The AI server's answer wasn't in the expected format."}

    @staticmethod
    def message(event):
        error = event.get("error")
        return str(error.get("message") if isinstance(error, dict) else error or event)[:500]


class Off:
    name = "AI tutor"
    models = []

    def __init__(self, config):
        pass

    def problem(self):
        return "The AI helper is turned off in config.json. Problems, tests and web app checks all work without it."

    def ask(self, system, prompt, model):
        yield {"error": self.problem()}


HELPERS = {"claude-code": ClaudeCode, "openai-compatible": ChatCompletions, "off": Off}


def make_helper(config):
    if config["ai"] not in HELPERS:
        raise SystemExit(f"config.json: 'ai' must be one of {', '.join(HELPERS)}.")
    return HELPERS[config["ai"]](config)


HELPER = make_helper(CONFIG)
OFF = isinstance(HELPER, Off)


def about():
    """What the page needs to know."""
    return {"name": HELPER.name, "models": HELPER.models, "problem": HELPER.problem()}


def pick_model(name):
    return name if name in HELPER.models else (HELPER.models or [""])[0]


def ask(system, prompt, model):
    problem = HELPER.problem()
    if problem:
        yield {"error": problem}
    else:
        yield from HELPER.ask(system, prompt, model)


def ask_text(system, prompt, model):
    """The whole answer at once. Raises ValueError if there isn't one."""
    answer = ""
    for part in ask(system, prompt, model):
        if "error" in part:
            raise ValueError(part["error"])
        answer += part.get("text", "")
    return answer.strip()


def ask_json(system, prompt, model):
    """For prompts that ask for one JSON object. Some models wrap it in other text, so find the braces."""
    text = ask_text(system, prompt, model)
    try:
        answer = json.loads(text[text.index("{"):text.rindex("}") + 1])
    except ValueError:
        raise ValueError(f"The answer from {HELPER.name} wasn't in the expected format. Try again.") from None
    if answer.get("error"):
        raise ValueError(str(answer["error"]))
    return answer
