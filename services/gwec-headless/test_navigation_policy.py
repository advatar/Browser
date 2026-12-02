import unittest
from qualify_navigation import admit_document, require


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

    def test_failure_not_a_pass(self):
        with self.assertRaises(RuntimeError):
            require(False, "independent fixture oracle mismatch")


if __name__ == "__main__":
    unittest.main()
