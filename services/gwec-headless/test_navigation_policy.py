import unittest
from qualify_navigation import ENGINES, UTF8_BOM, admit_document, document_body, qualify, require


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
        self.assertEqual(ENGINES, ("chromium", "webkit"))
        for engine in ("firefox", "", "Chromium", None):
            with self.subTest(engine=engine), self.assertRaises(ValueError):
                qualify(None, engine)

    def test_failure_not_a_pass(self):
        with self.assertRaises(RuntimeError):
            require(False, "independent fixture oracle mismatch")


if __name__ == "__main__":
    unittest.main()
