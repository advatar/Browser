"""Candidate file boundary: real parsers/CLI dispatch, no browser or target I/O."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import gwec
import mcp_stdio


def candidate():
    body = {"schema": gwec.SCHEMA, "publisher": "private_unofficial_fixture_candidate",
            "pap_conformance": False, "qualification": "unqualified_candidate",
            "origin": "http://127.0.0.1:1", "start": "/", "source_sha256": "0" * 64,
            "operations": []}
    return {"candidate": body, "revision": gwec.digest(body)}


class CandidateFileTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "candidate.json"
        self.bundle = candidate()
        self.raw = json.dumps(self.bundle).encode()
        self.wrapped = b'{"private_descriptor":' + self.raw + b'}'

    def cli(self):
        args = ["gwec.py", "--origin", "http://127.0.0.1:1", "--path", "/",
                "replay", str(self.path), "fixture_read_test"]
        output, errors = io.StringIO(), io.StringIO()
        with patch("sys.argv", args), contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            with patch.object(gwec.FixtureWorker, "replay", return_value={"accepted": True}) as replay:
                with patch.object(gwec.FixtureWorker, "_fetch", side_effect=AssertionError("unexpected I/O")):
                    try:
                        gwec.main()
                        code = 0
                    except SystemExit as exc:
                        code = exc.code
                return code, output.getvalue(), errors.getvalue(), replay.call_args_list

    def assert_accepted(self, raw):
        self.path.write_bytes(raw)
        self.assertEqual(mcp_stdio.read_bundle(self.path), self.bundle)
        code, output, errors, calls = self.cli()
        self.assertEqual((code, json.loads(output), errors), (0, {"accepted": True}, ""))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].args, (self.bundle, "fixture_read_test"))
        gwec.validate_bundle(calls[0].args[0])

    def assert_refused(self, raw):
        self.path.write_bytes(raw)
        with self.assertRaises((gwec.Refused, ValueError, RecursionError)):
            mcp_stdio.read_bundle(self.path)
        code, output, errors, calls = self.cli()
        self.assertEqual(code, 2)
        self.assertEqual(output, "")
        self.assertIn("refused:", errors)
        self.assertEqual(calls, [])

    def test_raw_wrapped_and_exact_byte_bound_accept(self):
        bound = mcp_stdio.MAX_BUNDLE
        for label, raw in (("raw", self.raw), ("wrapped", self.wrapped),
                           ("exact byte bound", self.wrapped + b" " * (bound - len(self.wrapped)))):
            with self.subTest(label=label):
                self.assert_accepted(raw)

    def test_duplicate_fields_refuse_before_replay(self):
        cases = {
            "candidate field": self.raw.replace(b'"publisher":', b'"publisher":"company", "publisher":', 1),
            "escaped duplicate": self.raw.replace(b'"publisher":', b'"publi\\u0073her":"company", "publisher":', 1),
            "wrapper field": b'{"private_descriptor":{}, "private_descriptor":' + self.raw + b'}',
            "ignored nested field": self.wrapped[:-1] + b',"meta":{"a":1,"a":2}}',
        }
        for label, raw in cases.items():
            with self.subTest(label=label):
                self.assert_refused(raw)

    def test_non_json_constants_refuse_even_in_ignored_wrapper_metadata(self):
        for constant in (b"NaN", b"Infinity", b"-Infinity"):
            with self.subTest(constant=constant):
                self.assert_refused(self.wrapped[:-1] + b',"meta":' + constant + b'}')

    def test_byte_limit_counts_utf8_bytes_not_characters(self):
        bound = mcp_stdio.MAX_BUNDLE
        raw = self.wrapped[:-1] + b',"meta":"' + ("é" * (bound // 2)).encode() + b'"}'
        self.assertGreater(len(raw), bound)
        self.assertLess(len(raw.decode()), bound)
        self.assert_refused(raw)

    def test_one_byte_over_limit_refuses(self):
        self.assert_refused(self.wrapped + b" " * (mcp_stdio.MAX_BUNDLE + 1 - len(self.wrapped)))

    def test_invalid_utf8_refuses(self):
        self.assert_refused(self.wrapped[:-1] + b',"meta":"\xff"}')

    def test_excessive_json_nesting_refuses_cleanly(self):
        self.assert_refused(self.wrapped[:-1] + b',"meta":' + b"[" * 10000 + b"0" + b"]" * 10000 + b"}")


if __name__ == "__main__":
    unittest.main()
