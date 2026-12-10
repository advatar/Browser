"""#276: protocol latency must not scale with fixture paths x browser cold start.

Uses the actual worker and actual Chromium; only counts launches and contexts.
"""
import os
import shutil
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import gwec
from gwec import MAX_FIXTURE_PATHS, FixtureWorker, Refused


class CountingPlaywright:
    """Wrap the real sync_playwright and count driver starts, launches, contexts."""

    def __init__(self, real):
        self.real = real
        self.drivers = self.launches = self.contexts = 0
        self.context_options = []

    def __call__(self):
        counter, manager = self, self.real()

        class Session:
            def __enter__(self):
                counter.drivers += 1
                playwright = manager.__enter__()
                launch = playwright.chromium.launch

                def counted_launch(*args, **kwargs):
                    counter.launches += 1
                    browser = launch(*args, **kwargs)
                    new_context = browser.new_context

                    def counted_context(**options):
                        counter.contexts += 1
                        counter.context_options.append(options)
                        return new_context(**options)

                    browser.new_context = counted_context
                    return browser

                playwright.chromium.launch = counted_launch
                return playwright

            def __exit__(self, *error):
                return manager.__exit__(*error)

        return Session()


class BrowserLaunchBudgetTests(unittest.TestCase):
    def setUp(self):
        self.log = []
        # Start page links to the maximum permitted number of other paths.
        self.paths = ["/"] + [f"/p{i}" for i in range(1, MAX_FIXTURE_PATHS)]
        links = "".join(f'<a href="{p}">Page {p[2:]}</a>' for p in self.paths[1:])
        self.pages = {"/": "<title>Start</title>" + links}
        self.pages.update({p: f"<title>T{p}</title><p>body {p}</p>" for p in self.paths[1:]})
        fixture = self

        class Handler(BaseHTTPRequestHandler):
            def parse_request(self):
                parsed = super().parse_request()
                if parsed:
                    fixture.log.append((self.command, self.path))
                return parsed

            def do_GET(self):
                if self.path not in fixture.pages:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(fixture.pages[self.path].encode())

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.worker = FixtureWorker(f"http://127.0.0.1:{self.server.server_port}", self.paths,
                                    os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
        self.counter = CountingPlaywright(gwec.sync_playwright)
        gwec.sync_playwright = self.counter
        self.addCleanup(setattr, gwec, "sync_playwright", self.counter.real)

    def assert_isolated_contexts(self, expected):
        self.assertEqual(self.counter.contexts, expected)
        for options in self.counter.context_options:
            self.assertEqual(options, {"java_script_enabled": False, "service_workers": "block",
                                       "accept_downloads": False, "offline": True})

    def test_compile_uses_one_launch_and_a_fresh_context_per_page(self):
        bundle = self.worker.compile("/")
        self.assertEqual(len(bundle["candidate"]["operations"]), MAX_FIXTURE_PATHS - 1)
        self.assertEqual((self.counter.drivers, self.counter.launches), (1, 1))
        self.assert_isolated_contexts(MAX_FIXTURE_PATHS)
        # Request behaviour is unchanged: each page fetched exactly once, in order.
        self.assertEqual(self.log, [("GET", p) for p in self.paths])

    def test_replay_uses_one_launch_and_revalidates_every_page(self):
        bundle = self.worker.compile("/")
        self.counter.drivers = self.counter.launches = self.counter.contexts = 0
        self.counter.context_options.clear()
        self.log.clear()
        name = bundle["candidate"]["operations"][0]["name"]
        result = self.worker.replay(bundle, name)
        self.assertEqual(result["observation"]["path"], "/p1")
        self.assertEqual((self.counter.drivers, self.counter.launches), (1, 1))
        self.assert_isolated_contexts(MAX_FIXTURE_PATHS + 1)
        self.assertEqual(self.log, [("GET", p) for p in self.paths] + [("GET", "/p1")])

    def test_drift_is_still_refused_with_a_shared_launch(self):
        bundle = self.worker.compile("/")
        self.pages["/p3"] = "<title>T/p3</title><p>changed</p>"
        with self.assertRaises(Refused):
            self.worker.replay(bundle, bundle["candidate"]["operations"][0]["name"])

    def test_single_observe_keeps_its_own_launch(self):
        observation = self.worker.observe("/p2")
        self.assertEqual(observation["title"], "T/p2")
        self.assertEqual((self.counter.drivers, self.counter.launches, self.counter.contexts), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
