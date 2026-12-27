"""Checks the settings, the AI helpers and the web server. Uses a stand-in AI server, so it needs no account or network.

    python tests/check_app.py
"""
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

HOME = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["PRACTICE_DATA"] = str(Path(HOME.name) / "data")  # Never touch real progress.
os.environ["PRACTICE_CONFIG"] = str(Path(HOME.name) / "config.json")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ai  # noqa: E402
import interview_api  # noqa: E402
import packs  # noqa: E402
import server  # noqa: E402
import settings  # noqa: E402


class FakeAI(BaseHTTPRequestHandler):
    status, body, seen = 200, "", {}

    def log_message(self, *args):
        pass

    def do_POST(self):
        FakeAI.seen = {"path": self.path, "key": self.headers.get("Authorization"),
                       "body": json.loads(self.rfile.read(int(self.headers["Content-Length"])))}
        self.send_response(self.status)
        self.end_headers()
        self.wfile.write(self.body.encode())


def chunks(*texts, end="data: [DONE]\n\n"):
    return "".join("data: " + json.dumps({"choices": [{"delta": {"content": t}}]}) + "\n\n" for t in texts) + end


def serve(kind, handler):
    s = kind(("127.0.0.1", 0), handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


class Settings(unittest.TestCase):
    def load(self, text):
        path = Path(HOME.name) / "try.json"
        path.write_text(text, "utf-8")
        return settings.load(path)

    def test_defaults(self):
        self.assertEqual(settings.load(Path(HOME.name) / "missing.json"), settings.DEFAULTS)

    def test_example_file(self):
        self.assertEqual(settings.load(settings.ROOT / "config.example.json")["ai"], "openai-compatible")

    def test_mistakes_are_explained(self):
        for text, hint in [("{", "valid JSON"), ("[]", "object"), ('{"prot": 1}', "prot"),
                           ('{"port": "1"}', "port"), ('{"models": [1]}', "models")]:
            with self.subTest(text), self.assertRaisesRegex(ValueError, hint):
                self.load(text)


class Helpers(unittest.TestCase):
    def setUp(self):
        self.fake = serve(HTTPServer, FakeAI)
        self.addCleanup(self.fake.server_close)
        self.addCleanup(self.fake.shutdown)
        self.use(ai="openai-compatible", models=["small", "big"], base_url=f"http://127.0.0.1:{self.fake.server_port}/v1/")

    def use(self, **changes):
        patch = mock.patch.multiple(ai, HELPER=ai.make_helper(settings.DEFAULTS | changes), OFF=changes["ai"] == "off")
        patch.start()
        self.addCleanup(patch.stop)

    def answer(self, body, status=200):
        FakeAI.body, FakeAI.status = body, status
        return list(ai.ask("be kind", "hello", "small"))

    def test_streams_text(self):
        self.assertEqual(self.answer(chunks("Hel", "lo é")), [{"text": "Hel"}, {"text": "lo é"}, {"done": True}])
        self.assertEqual(FakeAI.seen["path"], "/v1/chat/completions")
        self.assertIsNone(FakeAI.seen["key"])
        self.assertEqual(FakeAI.seen["body"]["messages"][0], {"role": "system", "content": "be kind"})

    def test_failures_become_messages(self):
        self.assertIn("401: bad key", self.answer('{"error": {"message": "bad key"}}', 401)[-1]["error"])
        self.assertIn("500", self.answer("oops", 500)[-1]["error"])
        self.assertIn("stopped before", self.answer(chunks("Hel", end=""))[-1]["error"])
        self.assertIn("expected format", self.answer("data: nonsense\n\n")[-1]["error"])
        self.assertEqual(self.answer('data: {"error": "busy"}\n\n'), [{"error": "busy"}])
        self.use(ai="openai-compatible", models=["small"], base_url="http://127.0.0.1:1/v1")
        self.assertIn("Couldn't reach", self.answer("")[-1]["error"])

    def test_key_comes_from_the_environment(self):
        self.use(ai="openai-compatible", models=["small"], api_key_env="PRACTICE_TEST_KEY",
                 base_url=f"http://127.0.0.1:{self.fake.server_port}/v1")
        self.assertIn("PRACTICE_TEST_KEY", ai.about()["problem"])
        with mock.patch.dict(os.environ, PRACTICE_TEST_KEY="abc"):
            self.assertIsNone(ai.about()["problem"])
            self.answer(chunks("hi"))
        self.assertEqual(FakeAI.seen["key"], "Bearer abc")

    def test_json_answers(self):
        FakeAI.status, FakeAI.body = 200, chunks("Sure! {\"a\"", ": 1} Done.")
        self.assertEqual(ai.ask_json("", "", "small"), {"a": 1})
        FakeAI.body = chunks("no braces")
        with self.assertRaisesRegex(ValueError, "expected format"):
            ai.ask_json("", "", "small")

    def test_adding_a_problem_saves_a_pack_file(self):
        raw = json.loads((packs.FOLDER / "_example.json").read_text("utf-8"))
        raw["tests"].append({"args": [[1], 1], "expected": 99})  # Wrong, so it must be dropped.
        FakeAI.status, FakeAI.body = 200, chunks(json.dumps(raw))
        pid = server.import_problem("quiet streak", "small")
        saved = packs.build(json.loads((server.CUSTOM / f"{pid}.json").read_text("utf-8")), pid)
        self.assertEqual((pid, len(saved["tests"])), ("my-longest-quiet-streak", 6))
        self.assertEqual(server.find_problem(pid)["entry"], "longestQuiet")

    def test_turned_off(self):
        self.use(ai="off")
        self.assertIn("turned off", list(ai.ask("", "", ""))[0]["error"])
        pid = next(iter(interview_api.BY_ID))
        interview_api.start(pid, {"limit": 0})
        report = interview_api.finish(pid, {"model": ""})["reports"][0]
        self.assertEqual((report["score"], report["scores"]["quality"]), (0, None))

    def test_picks_a_known_model(self):
        self.assertEqual([ai.pick_model("big"), ai.pick_model("other"), ai.pick_model(None)], ["big", "small", "small"])


class PackFiles(unittest.TestCase):
    def test_mistakes_are_explained(self):
        good = json.loads((packs.FOLDER / "_example.json").read_text("utf-8"))
        for change, hint in [({"title": ""}, "title"), ({"signature": "oops("}, "signature"), ({"difficulty": "Hardish"}, "difficulty"),
                             ({"arg_kinds": ["json"]}, "arg_kinds"), ({"compare": "maybe"}, "compare"), ({"tests": []}, "3 tests"),
                             ({"tests": good["tests"][:3] + [{"args": [1]}]}, "test 4")]:
            with self.subTest(hint), self.assertRaisesRegex(ValueError, hint):
                packs.build(good | change, "x")

    def test_new_topics_come_last(self):
        self.assertEqual(packs.topics([{"topic": "Queues"}, {"topic": "Trees"}])[-1], "Queues")


class Web(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = serve(server.Server, server.Handler)
        cls.port = server.PORT = cls.site.server_port

    @classmethod
    def tearDownClass(cls):
        cls.site.shutdown()
        cls.site.server_close()

    def call(self, method, path, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        self.addCleanup(c.close)
        given = {"Content-Type": "application/json"} | {k.replace("_", "-"): v for k, v in headers.items()}
        c.request(method, path, body and json.dumps(body), given)
        res = c.getresponse()
        return res.status, res.read()

    def test_pages_load(self):
        for path in ("/", "/app.js", "/style.css", "/api/ai", "/api/problems", "/api/interviews", "/api/webapps"):
            with self.subTest(path):
                self.assertEqual(self.call("GET", path)[0], 200)

    def test_only_its_own_page_may_call_it(self):
        self.assertEqual(self.call("GET", "/api/problems", Host="evil.example")[0], 403)
        self.assertEqual(self.call("POST", "/api/run", {}, Origin="http://evil.example")[0], 403)
        self.assertEqual(self.call("GET", "/../server.py")[0], 404)

    def test_solutions_stay_on_the_server(self):
        problem = json.loads(self.call("GET", "/api/problem/number-of-islands")[1])["problem"]
        self.assertFalse({"solution", "tests"} & set(problem))

    def test_submitting_records_progress(self):
        code = "class Solution:\n    def containsDuplicate(self, nums):\n        return len(set(nums)) < len(nums)"
        status, raw = self.call("POST", "/api/run", {"id": "contains-duplicate", "code": code, "submit": True})
        self.assertTrue(status == 200 and json.loads(raw)["ok"])
        self.assertTrue(server.load_progress()["contains-duplicate"]["solved"])


if __name__ == "__main__":
    unittest.main()
