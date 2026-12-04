import unittest
import copy

from qualify_navigation import (ENGINES, EXPECTED_FIXTURE_REQUESTS, UTF8_BOM, admit_document, check_native,
                                document_body, qualify, qualify_native, require)


class NavigationPolicyTests(unittest.TestCase):
    def test_exact_document_navigation_only(self):
        url = "http://127.0.0.1:8123/panel"
        allowed = frozenset([url])
        self.assertTrue(admit_document(url, "GET", "document", True, allowed))
        cases = [(url + "?x=1", "GET", "document", True),
                 (url + "/other", "GET", "document", True),
                 (url.replace("8123", "8124"), "GET", "document", True),
                 (url, "POST", "document", True), (url, "GET", "fetch", False),
                 (url, "GET", "document", False), (url, "get", "document", True)]
        for args in cases:
            with self.subTest(args=args):
                self.assertFalse(admit_document(*args, allowed))

    def test_document_body_requires_declared_utf8_html(self):
        body = "<h1>Vitamin D \u00a329</h1>".encode()
        self.assertEqual(document_body(200, "text/html; charset=utf-8", body), UTF8_BOM + body)
        self.assertEqual(document_body(200, 'TEXT/HTML; Charset="UTF-8"', body), UTF8_BOM + body)
        self.assertEqual(document_body(200, "text/html; charset=utf-8", UTF8_BOM + body), UTF8_BOM + body)
        refused = [(404, "text/html; charset=utf-8", body), (302, "text/html; charset=utf-8", b""),
                   (200, "text/html", body), (200, "text/html; charset=iso-8859-1", body),
                   (200, "text/html; charset=utf-8; charset=latin1", body),
                   (200, "text/html; charset=utf-8; boundary=x", body),
                   (200, "text/html; charset", body), (200, "application/xhtml+xml; charset=utf-8", body),
                   (200, None, body), (200, "text/html; charset=utf-8", "\u00a3".encode("latin-1")),
                   (200, "text/html; charset=utf-8", b"a" * (256 * 1024 + 1)),
                   (200, "text/html; charset=utf-8", "str-not-bytes")]
        for args in refused:
            with self.subTest(args=args[:2]):
                self.assertIsNone(document_body(*args))

    def test_unknown_engine_refused_without_launch(self):
        self.assertEqual(ENGINES, ("chromium", "webkit", "native-webkit"))
        for engine in ("firefox", "", "Chromium", None, "native-webkit"):
            with self.subTest(engine=engine), self.assertRaises(ValueError):
                qualify(None, engine)

    def native_result(self, origin, sink):
        return {"status": "completed", "engine": "native-webkit",
                "states": {"url_initial": origin + "/", "state_initial": "Catalogue", "frame_loaded": "yes",
                           "url_spa": origin + "/spa", "state_spa": "SPA loaded", "attempts_finished": "yes",
                           "url_panel": origin + "/panel", "panel_text": "Vitamin D \u00a329",
                           "panel_charset": "UTF-8", "url_after_redirect": origin + "/panel"},
                "admitted": [origin + p for p in ["/", "/frame", "/panel", "/actual-redirect"]],
                "blocked": [["GET", sink + "/sink"]], "redirect_refused": True}

    def test_native_oracle_uses_independent_logs_not_runner_claims(self):
        origin, sink = "http://127.0.0.1:8123", "http://127.0.0.1:8124"
        seen = list(EXPECTED_FIXTURE_REQUESTS)
        check_native(self.native_result(origin, sink), origin, sink, seen, [])
        # A perfect runner report never outweighs what the owned servers received.
        for extra_seen, extra_sink in [(seen + [("POST", "/mutate")], []), (seen + [("GET", "/redirect")], []),
                                       (seen, [("GET", "/sink")]), (seen[:-1], []), (seen + seen[:1], [])]:
            with self.subTest(seen=extra_seen, sink=extra_sink), self.assertRaises(RuntimeError):
                check_native(self.native_result(origin, sink), origin, sink, extra_seen, extra_sink)

    def test_native_oracle_refuses_each_state_or_claim_mismatch(self):
        origin, sink = "http://127.0.0.1:8123", "http://127.0.0.1:8124"
        good = self.native_result(origin, sink)
        mutations = [("status", "failed"), ("engine", "webkit"), ("redirect_refused", False),
                     ("blocked", []), ("admitted", good["admitted"] + [sink + "/sink"]), ("states", None)]
        mutations += [("states." + key, "x") for key in good["states"]]
        for key, value in mutations:
            bad = copy.deepcopy(good)
            if key.startswith("states."):
                bad["states"][key[7:]] = value
            else:
                bad[key] = value
            with self.subTest(key=key), self.assertRaises(RuntimeError):
                check_native(bad, origin, sink, list(EXPECTED_FIXTURE_REQUESTS), [])
        with self.assertRaises(RuntimeError):
            check_native("completed", origin, sink, list(EXPECTED_FIXTURE_REQUESTS), [])

    def test_native_runner_must_exist_and_be_executable(self):
        for runner in (None, "", "/nonexistent/gwec-native-webkit", __file__):
            with self.subTest(runner=runner), self.assertRaises(ValueError):
                qualify_native(runner)

    def test_failure_not_a_pass(self):
        with self.assertRaises(RuntimeError):
            require(False, "independent fixture oracle mismatch")


if __name__ == "__main__":
    unittest.main()
