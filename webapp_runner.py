"""Runs a learner's web app in its own process. The first line of stdin is a JSON job.

serve: start the app on a free port and print events, one JSON object per line. Stops when stdin closes.
check: run the Python checks, each against a fresh copy of the app, with the outside APIs faked.

`flask` and `requests` here are small stand-ins with the same names and behaviour as the real
packages, so nothing needs installing and the code also works with the real ones.
"""
import inspect
import io
import json
import os
import re
import socket
import sys
import threading
import time
import traceback
import types
import urllib.error
import urllib.parse
import urllib.request
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

emit_lock = threading.Lock()
real_stdout = sys.stdout


def emit(**event):
    with emit_lock:
        real_stdout.write(json.dumps(event) + "\n")
        real_stdout.flush()


# ------------------------------------------------------------------ flask
class HTTPException(Exception):
    def __init__(self, code, description=""):
        super().__init__(f"{code} {description}")
        self.code, self.description = code, description


def abort(code, description=""):
    raise HTTPException(code, description)


class Args(dict):
    """Query parameters: values are text, and get() can convert them."""
    def get(self, key, default=None, type=None):
        if key not in self:
            return default
        if type is None:
            return self[key]
        try:
            return type(self[key])
        except (TypeError, ValueError):
            return default


class Headers(dict):
    def __init__(self, items=()):
        super().__init__({k.lower(): v for k, v in dict(items).items()})

    def get(self, key, default=None):
        return super().get(key.lower(), default)

    def __getitem__(self, key):
        return super().__getitem__(key.lower())

    def __contains__(self, key):
        return super().__contains__(key.lower())


class Request:
    def __init__(self, method, target, headers, data):
        parts = urllib.parse.urlsplit(target)
        self.method, self.path, self.data = method, urllib.parse.unquote(parts.path), data
        self.args = Args((k, v[0]) for k, v in urllib.parse.parse_qs(parts.query, keep_blank_values=True).items())
        self.headers = Headers(headers)

    @property
    def is_json(self):
        return self.headers.get("Content-Type", "").startswith("application/json")

    def get_json(self, force=False, silent=False):
        if not (self.is_json or force):
            if silent:
                return None
            abort(415, "The request's Content-Type wasn't application/json.")
        try:
            return json.loads(self.data)
        except ValueError:
            if silent:
                return None
            abort(400, "The request body wasn't valid JSON.")

    @property
    def json(self):
        return self.get_json()


class RequestProxy:
    """Flask's `request` is one global name that means a different request in each thread."""
    _local = threading.local()

    def __getattr__(self, name):
        current = getattr(self._local, "request", None)
        if current is None:
            raise RuntimeError("`request` only works inside a route function, while a request is being handled.")
        return getattr(current, name)


class Response:
    def __init__(self, response="", status=200, headers=None, mimetype="text/html"):
        self.body = response if isinstance(response, bytes) else str(response).encode()
        self.status_code = int(status)
        self.headers = {"Content-Type": f"{mimetype}; charset=utf-8", **(headers or {})}


def jsonify(*args, **kwargs):
    value = kwargs if kwargs else args[0] if len(args) == 1 else list(args)
    return Response(json.dumps(value), mimetype="application/json")


def make_response(value):
    status, headers = 200, None
    if isinstance(value, tuple):
        if len(value) == 3:
            value, status, headers = value
        elif isinstance(value[1], dict):
            value, headers = value
        else:
            value, status = value
    if isinstance(value, Response):
        out = value
        if status != 200:
            out.status_code = int(status)
        out.headers.update(headers or {})
        return out
    if isinstance(value, (dict, list)):
        return Response(json.dumps(value), status, headers, "application/json")
    if isinstance(value, (str, bytes)):
        return Response(value, status, headers)
    raise TypeError(f"A route must return a dict, list, text or (value, status). Yours returned {type(value).__name__}.")


CONVERTERS = {"int": (r"\d+", int), "float": (r"\d+\.\d+", float), "string": (r"[^/]+", str), "path": (r".+", str)}


class Flask:
    def __init__(self, import_name="app", **options):
        self.name, self.routes = import_name, []

    def route(self, rule, methods=("GET",)):
        if not rule.startswith("/"):
            raise ValueError(f"A route must start with a slash: {rule!r}")
        kinds, pattern, at = {}, "", 0
        for m in re.finditer(r"<(?:(\w+):)?(\w+)>", rule):
            regex, convert = CONVERTERS[m[1] or "string"]
            pattern += re.escape(rule[at:m.start()]) + f"(?P<{m[2]}>{regex})"
            kinds[m[2]], at = convert, m.end()
        pattern = re.compile(pattern + re.escape(rule[at:]))

        def add(fn):
            self.routes.append((pattern, kinds, {x.upper() for x in methods}, fn))
            return fn
        return add

    def get(self, rule): return self.route(rule, ["GET"])
    def post(self, rule): return self.route(rule, ["POST"])
    def put(self, rule): return self.route(rule, ["PUT"])
    def patch(self, rule): return self.route(rule, ["PATCH"])
    def delete(self, rule): return self.route(rule, ["DELETE"])

    def run(self, *args, **kwargs):
        """The practice app starts the server, so this does nothing."""

    def handle(self, request):
        """Return (response, traceback text or None)."""
        RequestProxy._local.request = request
        try:
            allowed = set()
            for pattern, kinds, methods, fn in self.routes:
                m = pattern.fullmatch(request.path)
                if not m:
                    continue
                if request.method in methods:
                    return make_response(fn(**{k: kinds[k](v) for k, v in m.groupdict().items()})), None
                allowed |= methods
            if allowed:
                abort(405, f"{request.path} doesn't accept {request.method}.")
            abort(404, f"No route matches {request.method} {request.path}.")
        except HTTPException as err:
            return Response(f"<h1>{err.code}</h1><p>{err.description}</p>", err.code), None
        except Exception:
            return Response("<h1>500 Internal Server Error</h1>", 500), clean_traceback()
        finally:
            RequestProxy._local.request = None


def clean_traceback():
    """The traceback without this file's own frames."""
    kind, err, tb = sys.exc_info()
    frames = [f for f in traceback.extract_tb(tb) if f.filename != __file__]
    lines = []
    for f in frames:
        lines.append(f"  {f.filename}, line {f.lineno}, in {f.name}")
        if f.filename == "app.py" and 0 < f.lineno <= len(source_lines):
            lines.append("    " + source_lines[f.lineno - 1].strip())
    return "\n".join(lines + ["".join(traceback.format_exception_only(kind, err)).strip()])


# ------------------------------------------------------------------ requests
class RequestException(OSError): pass
class ConnectionFailed(RequestException): pass
class Timeout(RequestException): pass
class HTTPError(RequestException):
    def __init__(self, message, response=None):
        super().__init__(message)
        self.response = response
class JSONDecodeError(RequestException, ValueError): pass


class ApiResponse:
    def __init__(self, status, content, headers, url):
        self.status_code, self.content, self.headers, self.url = status, content, Headers(headers), url

    @property
    def ok(self): return self.status_code < 400

    @property
    def text(self): return self.content.decode("utf-8", "replace")

    def json(self):
        try:
            return json.loads(self.content)
        except ValueError as err:
            raise JSONDecodeError(str(err)) from None

    def raise_for_status(self):
        if not self.ok:
            raise HTTPError(f"{self.status_code} error for url: {self.url}", self)


def send_real(method, url, headers, data, timeout):
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": "practice-app/1.0", "Accept": "*/*", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return ApiResponse(res.status, res.read(), res.headers.items(), url)
    except urllib.error.HTTPError as err:
        return ApiResponse(err.code, err.read(), err.headers.items(), url)
    except (TimeoutError, socket.timeout):
        raise Timeout(f"{url} took longer than {timeout} s") from None
    except urllib.error.URLError as err:
        if isinstance(err.reason, TimeoutError):
            raise Timeout(f"{url} took longer than {timeout} s") from None
        raise ConnectionFailed(f"Couldn't reach {url}: {err.reason}") from None
    except OSError as err:
        raise ConnectionFailed(f"Couldn't reach {url}: {err}") from None


transport = send_real


def http_request(method, url, params=None, json=None, data=None, headers=None, timeout=None):
    if not re.match(r"https?://", url):
        raise RequestException(f"Invalid URL {url!r}: it must start with http:// or https://")
    if params:
        pairs = [(k, v) for k, v in dict(params).items() if v is not None]
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(pairs, doseq=True)
    headers = dict(headers or {})
    if json is not None:
        data = globals()["json"].dumps(json).encode()
        headers.setdefault("Content-Type", "application/json")
    elif isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    elif isinstance(data, str):
        data = data.encode()
    if isinstance(timeout, tuple):
        timeout = max(timeout)
    return transport(method, url, headers, data, timeout)


def install_modules():
    flask = types.ModuleType("flask")
    flask.Flask, flask.request, flask.Response = Flask, RequestProxy(), Response
    flask.jsonify, flask.abort = jsonify, abort
    requests = types.ModuleType("requests")
    requests.request, requests.Response = http_request, ApiResponse
    for verb in ("get", "post", "put", "patch", "delete"):
        setattr(requests, verb, lambda url, _verb=verb.upper(), **kw: http_request(_verb, url, **kw))
    exceptions = types.ModuleType("requests.exceptions")
    for module in (requests, exceptions):
        module.RequestException, module.Timeout, module.HTTPError = RequestException, Timeout, HTTPError
        module.ConnectionError, module.JSONDecodeError = ConnectionFailed, JSONDecodeError
    requests.exceptions = exceptions
    missing = "The practice app's version of {} doesn't have {!r}. It covers the parts these projects need."
    for module in (flask, requests):
        def absent(name, _module=module.__name__):
            if name.startswith("__"):
                raise AttributeError(name)
            raise AttributeError(missing.format(_module, name))
        module.__getattr__ = absent
    sys.modules.update({"flask": flask, "requests": requests, "requests.exceptions": exceptions})


source_lines = []


def load_app(source):
    """Run app.py and return its Flask app."""
    source_lines[:] = source.splitlines()
    space = {"__name__": "app", "__file__": "app.py"}
    exec(compile(source, "app.py", "exec"), space)
    app = space.get("app")
    if not isinstance(app, Flask):
        raise RuntimeError("app.py needs a line like `app = Flask(__name__)`.")
    return app


def load_error():
    kind, err, _ = sys.exc_info()
    if isinstance(err, SyntaxError):
        return f"app.py, line {err.lineno}: {err.msg}\n    {(err.text or '').strip()}"
    return clean_traceback()


# ------------------------------------------------------------------ serve
class LogStream(io.TextIOBase):
    """print() in the learner's code shows up in the app's log."""
    def write(self, text):
        if text.strip():
            emit(log=text.rstrip("\n")[:4000], kind="print")
        return len(text)


def serve(job):
    sys.stdout = LogStream()
    try:
        app = load_app(job["app"])
    except (Exception, SystemExit):
        return emit(fatal=load_error())
    page = job["page"]
    harness = job.get("harness")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass

        def answer(self):
            port = self.server.server_address[1]
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return self.send(Response("Not allowed", 403))
            started = time.time()
            size = int(self.headers.get("Content-Length") or 0)
            request = Request(self.command, self.path, self.headers.items(), self.rfile.read(min(size, 2_000_000)))
            if harness and request.path == "/__check.js":
                n = request.args.get("n", 0, int)
                return self.send(Response("(() => {\n" + harness["base"] + f"\nrunCheck({n}, async () => {{\n{harness['checks'][n]['mock']}\n}}, async () => {{\n{harness['checks'][n]['run']}\n}});\n}})();", mimetype="text/javascript"))
            if request.path == "/__check" and harness:
                return self.send(Response(f'<script src="/__check.js?n={request.args.get("n", 0, int)}"></script>' + page))
            if request.path == "/favicon.ico":
                return self.send(Response("", 204))
            res, trace = app.handle(request)
            if request.path == "/" and request.method == "GET" and res.status_code == 404:
                res = Response(page)  # page.html is the home page unless the app defines its own.
            self.send(res)
            emit(log=f"{request.method} {self.path[:300]}", status=res.status_code, ms=round((time.time() - started) * 1000), kind="request")
            if trace:
                emit(log=trace, kind="error")

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = answer

        def send(self, res):
            try:
                self.send_response(res.status_code)
                for k, v in res.headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(res.body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(res.body)
            except ConnectionError:
                pass

    class Server(ThreadingHTTPServer):
        daemon_threads = True
        request_queue_size = 64

        def handle_error(self, request, client_address): pass

    server = Server(("127.0.0.1", 0), Handler)
    emit(port=server.server_address[1])
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if harness:
        threading.Timer(120, lambda: os._exit(0)).start()
    sys.stdin.buffer.read()  # Returns when the practice app closes the pipe or exits.
    os._exit(0)


# ------------------------------------------------------------------ check
class CheckFailed(Exception): pass


def need(ok, message):
    if not ok:
        raise CheckFailed(message)


class FakeApi:
    """Stands in for the internet. Rules are (text in URL, reply); the newest match wins."""
    def __init__(self):
        self.rules, self.calls = [], []

    def reply(self, part, data, status=200):
        self.rules.insert(0, (part, lambda query: (status, data(query) if callable(data) else data)))

    def fail(self, part, how="timeout"):
        def broken(query):
            raise Timeout("The API took too long") if how == "timeout" else ConnectionFailed("Couldn't reach the API")
        self.rules.insert(0, (part, broken))

    def count(self, part=""):
        return sum(part in c["url"] for c in self.calls)

    def send(self, method, url, headers, data, timeout):
        query = {k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).items()}
        self.calls.append({"method": method, "url": url, "query": query, "timeout": timeout})
        for part, answer in self.rules:
            if part in url:
                status, body = answer(query)
                return ApiResponse(status, body.encode() if isinstance(body, str) else json.dumps(body).encode(), {}, url)
        raise CheckFailed(f"Your app called an address this check didn't expect: {url}")


class Reply:
    def __init__(self, res, trace):
        self.status, self.text, self.trace = res.status_code, res.body.decode("utf-8", "replace"), trace
        try:
            self.json = json.loads(self.text)
        except ValueError:
            self.json = None

    def expect(self, status):
        """Check the status code, and explain a crash if there was one."""
        if self.trace and self.status != status:
            raise CheckFailed(f"Your code raised an error, so the status was 500 instead of {status}:\n{self.trace}")
        need(self.status == status, f"Expected status {status}, got {self.status}. Body: {self.text[:200]}")
        return self

    def data(self, status=200):
        self.expect(status)
        need(self.json is not None, f"Expected JSON, got: {self.text[:200]}")
        return self.json

    def error(self, status):
        body = self.data(status)
        need(isinstance(body, dict) and isinstance(body.get("error"), str) and body["error"],
             f'Expected JSON like {{"error": "a message"}}, got: {self.text[:200]}')
        return body["error"]


def check(job):
    global transport
    real_time, real_monotonic, shift = time.time, time.monotonic, [0]
    time.time = lambda: real_time() + shift[0]
    time.monotonic = lambda: real_monotonic() + shift[0]
    for index, item in enumerate(job["checks"]):
        shift[0] = 0
        net = FakeApi()
        transport = net.send
        printed, result = io.StringIO(), {"index": index, "ok": False}
        try:
            with redirect_stdout(printed):
                app = load_app(job["app"])

                def call(method, target, body=None, raw=None):
                    data = raw.encode() if raw is not None else b"" if body is None else json.dumps(body).encode()
                    headers = {} if raw is None and body is None else {"Content-Type": "application/json"}
                    return Reply(*app.handle(Request(method, target, headers, data)))
                space = dict(call=call, need=need, net=net, wait=lambda seconds: shift.__setitem__(0, shift[0] + seconds))
                exec(job.get("setup", ""), space)
                exec(inspect.cleandoc(item["code"]), space)
            result["ok"] = True
        except CheckFailed as err:
            result["error"] = str(err)
        except (Exception, SystemExit) as err:
            result["error"] = load_error() if not isinstance(err, (KeyError, TypeError, IndexError, AttributeError)) or any(
                f.filename == "app.py" for f in traceback.extract_tb(err.__traceback__)) \
                else f"The response didn't have the expected shape ({type(err).__name__}: {err})."
        result["stdout"] = printed.getvalue()[:4000]
        emit(**result)


if __name__ == "__main__":
    request_job = json.loads(sys.stdin.buffer.readline())
    install_modules()
    (serve if request_job["mode"] == "serve" else check)(request_job)
