import copy
import json
import os
import shutil
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from gwec import FixtureWorker, Refused, digest, exports


class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.log = []
        self.pages = {
            "/": '<title>Lab</title><h1>Tests</h1><a href="/panel">Panel</a><a href="/faq">FAQ</a><a href="/outside">Outside</a><a href="/faq?token=x">Query</a><a href="/secret" style="display:none">Hidden</a><form action="/write" method="post"><input value="fake"><button>Submit</button></form><script>fetch("/write", {method:"POST"})</script><img src="/write"><iframe src="/write"></iframe>',
            "/panel": '<title>Panel</title><h1>Vitamin D</h1><p>£29</p>',
            "/faq": '<title>FAQ</title><p>Collect at home.</p>',
            "/secret": '<title>Secret</title><p>not selected</p>',
        }
        fixture = self

        class Handler(BaseHTTPRequestHandler):
            def parse_request(self):
                parsed = super().parse_request()
                if parsed:
                    fixture.log.append((self.command, self.path))
                return parsed

            def do_GET(self):
                if self.path == "/redirect":
                    self.send_response(302)
                    self.send_header("Location", "/write")
                    self.end_headers()
                elif self.path in fixture.pages:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html")
                    self.end_headers()
                    self.wfile.write(fixture.pages[self.path].encode())
                else:
                    self.send_error(404)

            def do_POST(self):
                self.send_error(403)

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.origin = f"http://127.0.0.1:{self.server.server_port}"
        self.worker = FixtureWorker(self.origin, ["/", "/panel", "/faq", "/secret", "/redirect"],
                                    os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))

    def test_discover_export_replay_and_independent_request_log(self):
        bundle = self.worker.compile("/")
        operations = bundle["candidate"]["operations"]
        self.assertEqual([x["path"] for x in operations], ["/panel", "/faq"])
        self.assertEqual(bundle["revision"], digest(bundle["candidate"]))
        out = exports(bundle)
        self.assertFalse(out["private_descriptor"]["candidate"]["pap_conformance"])
        self.assertEqual(len(out["mcp_tools"]), 2)
        result = self.worker.replay(json.loads(json.dumps(bundle)), operations[0]["name"])
        self.assertEqual(result["observation"]["title"], "Panel")
        self.assertIn("Vitamin D", result["observation"]["text"])
        self.assertEqual(result["authority"], "none")
        self.assertEqual(result["outcome"], "observed_fixture_read")
        self.assertEqual(self.log, [("GET", x) for x in ["/", "/panel", "/faq", "/", "/panel", "/faq", "/panel"]])

    def test_drift_and_rehashed_substitution_refused(self):
        bundle = self.worker.compile("/")
        name = bundle["candidate"]["operations"][0]["name"]
        altered = copy.deepcopy(bundle)
        altered["candidate"]["operations"][0]["path"] = "/secret"
        altered["revision"] = digest(altered["candidate"])
        with self.assertRaises(Refused):
            self.worker.replay(altered, name)
        self.pages["/panel"] = '<title>Panel</title><h1>Vitamin D</h1><p>£39</p>'
        with self.assertRaises(Refused):
            self.worker.replay(bundle, name)
        self.assertFalse(any(path in {"/secret", "/write", "/outside"} or method != "GET" for method, path in self.log))

    def test_redirect_unknown_path_and_origin_refused(self):
        with self.assertRaises(Refused):
            self.worker.observe("/redirect")
        with self.assertRaises(Refused):
            self.worker.observe("/outside")
        with self.assertRaises(Refused):
            FixtureWorker("https://example.com", ["/"])
        with self.assertRaises(Refused):
            FixtureWorker(self.origin, ["/../private"])
        self.assertEqual(self.log, [("GET", "/redirect")])

    def test_target_changes_between_revalidation_and_observation(self):
        bundle = self.worker.compile("/")
        name = bundle["candidate"]["operations"][0]["name"]
        # replay revalidates through the shared-engine _compile seam (#276);
        # change the target after revalidation and before observation.
        compile_original = self.worker._compile
        calls = []

        def compile_then_change(browser, start):
            fresh = compile_original(browser, start)
            calls.append(start)
            self.pages["/panel"] = '<title>Changed</title><p>New terms</p>'
            return fresh

        self.worker._compile = compile_then_change
        with self.assertRaisesRegex(Refused, "target changed during replay"):
            self.worker.replay(bundle, name)
        self.assertEqual(calls, ["/"])  # the injected change really ran

    def test_bad_bundle_base_and_response_bounds(self):
        with self.assertRaises(Refused):
            self.worker.replay({"candidate": {"start": []}, "revision": "x"}, "x")
        with self.assertRaises(Refused):
            self.worker.observe([])
        self.pages["/panel"] = '<base href="http://example.com"><a href="/faq">Wrong base</a>'
        with self.assertRaises(Refused):
            self.worker.observe("/panel")
        self.pages["/panel"] = "x" * (256 * 1024 + 1)
        with self.assertRaises(Refused):
            self.worker.observe("/panel")


if __name__ == "__main__":
    unittest.main()
