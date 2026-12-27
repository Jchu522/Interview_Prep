"""Web app projects: progress, running the learner's app, checks, trying free APIs. Called by server.py."""
import json
import queue
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import server
from webapps import FREE_APIS, PROJECTS

BY_ID = {p["id"]: p for p in PROJECTS}
HARNESS = (server.ROOT / "webapp_checks.js").read_text("utf-8")
HOSTS = {urllib.parse.urlsplit(a["url"]).hostname for a in FREE_APIS}
CHECK_SECONDS = 15

TUTOR = """You are a friendly tutor helping a student build a small web app inside a practice app. They want to get good at working with APIs, for interviews like a craft demo.
The app has two files: app.py (Python with Flask-style routes, `requests` for outside APIs) and page.html (one page with plain JavaScript and fetch). The practice app starts the server and serves page.html at /. Its flask and requests are small built-in versions: Flask, request, Response, jsonify, abort, and requests.get/post/put/patch/delete with their exceptions. Don't suggest installing packages, templates, databases or JavaScript frameworks unless asked.
Each message gives you the current step, the student's files, their latest check results and log, and the conversation so far. Reply only to the student's latest message. Base it on their actual code, and build on their approach if it works.
Be brief and plain. Use short paragraphs and Markdown, with code in fenced blocks that say which file they're for. Don't use tables or LaTeX. If you aren't sure what an outside API returns, say so and tell them to look at a real response under Free APIs."""

MODES = {
    "hints": """Style: HINTS. Help the student work it out. Give one hint per reply, in under 80 words, each a bit stronger than the last: a question or observation, then the idea, then the steps in words, then a small fragment of code.
Don't write the whole step for them unless they clearly ask for the solution. If they do, give it with a short explanation.""",
    "interview": """Style: INTERVIEWER. Act as a realistic, supportive interviewer reviewing this app in a craft demo.
Ask one question at a time about their choices: API design, status codes, validation, failure handling, caching, security, testing, and what would change at a larger scale. Refer to their code. If they're stuck, give a small nudge, not the answer.
When they say they're done or ask for feedback, step out of the role and assess design, code, handling of failure and communication, with one concrete thing to improve.""",
    "explain": """Style: DIRECT EXPLANATION. Teach the step straight away: the idea, why it matters in real systems, clean code for the right file, and one common mistake.""",
}


# ------------------------------------------------------------------ progress
def path():
    return server.DATA / "webapps.json"


def entry(pid):
    return server.load_json(path()).get(pid, {})


def change(pid, fn):
    return server.update_json(path(), pid, fn)


def listing():
    saved = server.load_json(path())
    return {"projects": [{**{k: p[k] for k in ("id", "title", "difficulty", "uses")}, "about": p["intro"].split("\n")[0],
                          "steps": len(p["steps"]), "passed": saved.get(p["id"], {}).get("passed", 0),
                          "started": p["id"] in saved} for p in PROJECTS], "apis": FREE_APIS}


def state(pid):
    p, mine = BY_ID[pid], entry(pid)
    passed = mine.get("passed", 0)
    starter = {"app": p["app"], "page": p["page"]}
    steps = [{"title": s["title"], "text": s["text"] if i <= passed else None} for i, s in enumerate(p["steps"])]
    return {"problem": {**{k: p[k] for k in ("id", "title", "difficulty", "uses", "intro")}, "steps": steps, "starter": starter},
            "files": {**starter, **mine.get("files", {})}, "passed": passed, "chat": mine.get("chat", [])}


def read_files(body):
    return {k: str(body["files"][k])[:200_000] for k in ("app", "page")}


def save(pid, body):
    keep = {}
    if "files" in body:
        keep["files"] = read_files(body)
    if "chat" in body:
        keep["chat"] = body["chat"]
    change(pid, lambda e: e.update(keep))
    return {"ok": True}


# ------------------------------------------------------------------ running apps
class Running:
    """A learner's app in its own process. Closing its stdin stops it, so it can't outlive this server."""
    def __init__(self, job):
        self.events, self.first = [], queue.Queue()
        self.proc = subprocess.Popen([sys.executable, "-I", str(server.ROOT / "webapp_runner.py")], cwd=tempfile.gettempdir(),
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     creationflags=server.NO_WINDOW)
        threading.Thread(target=self.read, daemon=True).start()
        self.proc.stdin.write(json.dumps({**job, "mode": "serve"}).encode() + b"\n")
        self.proc.stdin.flush()

    def read(self):
        for line in self.proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if "port" in event or "fatal" in event:
                self.first.put(event)
            else:
                self.events.append(event)
                if len(self.events) > 5000:  # A page stuck in a loop could log forever.
                    self.events.append({"kind": "error", "log": "Too many log lines, so the app was stopped."})
                    self.proc.kill()
                    break
        self.first.put({"fatal": "Python stopped unexpectedly."})

    def start(self):
        try:
            event = self.first.get(timeout=10)
        except queue.Empty:
            event = {"fatal": "app.py didn't finish loading within 10 s. Is there a loop or a slow call outside your functions?"}
        if "fatal" in event:
            self.stop()
        return event

    def stop(self):
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait()


slots = {}  # "preview" and "check": at most one of each
slots_lock = threading.Lock()


def launch(slot, job):
    with slots_lock:
        if slot in slots:
            slots.pop(slot).stop()
        running = Running(job)
        event = running.start()
        if "port" in event:
            slots[slot] = running
        return event


def run(pid, body):
    files = read_files(body)
    change(pid, lambda e: e.update(files=files))
    return launch("preview", files)


def log(pid, body):
    running = slots.get("preview")
    after = int(body.get("after", 0))
    if not running:
        return {"events": [], "next": 0, "alive": False}
    events = running.events[after:after + 500]
    return {"events": events, "next": after + len(events), "alive": running.proc.poll() is None}


def stop(pid, body):
    with slots_lock:
        for running in slots.values():
            running.stop()
        slots.clear()
    return {"ok": True}


# ------------------------------------------------------------------ checks
def run_api_checks(project, app, checks):
    job = json.dumps({"mode": "check", "app": app, "setup": project["setup"], "checks": checks}) + "\n"
    try:
        proc = subprocess.run([sys.executable, "-I", str(server.ROOT / "webapp_runner.py")], input=job.encode(), capture_output=True,
                              cwd=tempfile.gettempdir(), timeout=CHECK_SECONDS, creationflags=server.NO_WINDOW)
        out, reason = proc.stdout, "Python stopped unexpectedly. " + proc.stderr.decode("utf-8", "replace")[-500:]
    except subprocess.TimeoutExpired as err:
        out, reason = err.stdout or b"", f"The checks took longer than {CHECK_SECONDS} s. Look for an endless loop or a sleep."
    results = []
    for line in out.decode("utf-8", "replace").splitlines():
        try:
            results.append(json.loads(line))
        except ValueError:
            pass
    while len(results) < len(checks):
        results.append({"ok": False, "error": reason, "stdout": ""})
        reason = "Not run, because an earlier check stopped."
    return results


verified = {}  # project id -> step whose Python checks last passed


def check(pid, body):
    """Run the Python checks for every step so far. The browser then runs the page checks itself."""
    project, files = BY_ID[pid], read_files(body)
    if not project["steps"]:
        raise ValueError("This project has no checks. Press Run app instead.")
    change(pid, lambda e: e.update(files=files))
    now = min(entry(pid).get("passed", 0), len(project["steps"]) - 1)
    order = [now, *range(now)]  # The current step first, then the earlier ones.
    api = [(i, c) for i in order for c in project["steps"][i]["api"]]
    page = [(i, c) for i in order for c in project["steps"][i]["page"]]
    results = [{"title": c["title"], "step": i, "ok": r["ok"], "error": r.get("error"), "stdout": r.get("stdout", "")}
               for (i, c), r in zip(api, run_api_checks(project, files["app"], [c for _, c in api]))]
    out = {"step": now, "results": results, "page": None}
    if page:
        # The page checks replace fetch(), so app.py isn't needed for them.
        event = launch("check", {"app": "from flask import Flask\napp = Flask('check')", "page": files["page"],
                                 "harness": {"base": HARNESS, "checks": [c for _, c in page]}})
        if "fatal" in event:
            raise ValueError(event["fatal"])
        out["page"] = {"port": event["port"], "checks": [{"title": c["title"], "step": i} for i, c in page]}
    verified[pid] = now if all(r["ok"] for r in results) else None
    return out


def passed(pid, body):
    step = body.get("step")
    if verified.get(pid) != step or step is None:
        raise ValueError("Run the checks again.")

    def apply(e):
        e["passed"] = max(e.get("passed", 0), step + 1)
    change(pid, apply)
    return state(pid)


# ------------------------------------------------------------------ free APIs
class SameHosts(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_url(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in HOSTS or parts.port not in (None, 443):
        raise ValueError("Try it only works with the APIs in this list. To use another one, call it from your own app.")


def try_api(body):
    url = str(body.get("url", "")).strip()
    check_url(url)
    url = urllib.parse.quote(url, safe=":/?&=%+,;@$!*'()[]~#-._")
    request = urllib.request.Request(url, headers={"User-Agent": "practice-app/1.0", "Accept": "application/json"})
    started = time.time()
    try:
        with urllib.request.build_opener(SameHosts).open(request, timeout=15) as res:
            status, raw = res.status, res.read(2_000_000)
    except urllib.error.HTTPError as err:
        status, raw = err.code, err.read(2_000_000)
    except OSError as err:
        raise ValueError(f"No answer: {getattr(err, 'reason', err)}") from None
    text = raw.decode("utf-8", "replace")
    try:
        text = json.dumps(json.loads(text), indent=2, ensure_ascii=False)
    except ValueError:
        pass
    return {"status": status, "ms": round((time.time() - started) * 1000), "size": len(raw),
            "text": text[:20_000] + ("\n… (cut off here)" if len(text) > 20_000 else "")}


# ------------------------------------------------------------------ the AI tutor
def chat_request(pid, body):
    p, files = BY_ID[pid], read_files(body)
    done = entry(pid).get("passed", 0)
    if not p["steps"]:
        step = "This is the student's own app. There are no steps or checks."
    elif done >= len(p["steps"]):
        step = "The student has finished every step."
    else:
        s = p["steps"][done]
        step = f"Step {done + 1} of {len(p['steps'])}: {s['title']}\n{s['text']}\n\nWhat the checks look for: " + "; ".join(c["title"] for c in s["api"] + s["page"])
    lines = [f"{'Student' if m.get('role') == 'user' else 'Tutor'}: {str(m.get('text', ''))[:8000]}" for m in body["messages"][-24:]]
    return TUTOR + "\n\n" + MODES.get(body.get("mode"), MODES["hints"]), "\n\n".join([
        f"<project>\n{p['title']}\n{p['intro']}\n</project>", f"<current_step>\n{step}\n</current_step>",
        f"<app.py>\n{files['app'][:20000]}\n</app.py>", f"<page.html>\n{files['page'][:20000]}\n</page.html>",
        f"<latest_results>\n{str(body.get('results') or 'Not checked yet.')[:5000]}\n</latest_results>",
        "<conversation>\n" + "\n\n".join(lines) + "\n</conversation>"])


ACTIONS = {"save": save, "run": run, "log": log, "stop": stop, "check": check, "passed": passed}
