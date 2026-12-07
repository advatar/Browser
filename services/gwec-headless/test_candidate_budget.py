"""Candidate path/operation budget agreement; no browser or target access."""
import unittest
from unittest.mock import patch

from gwec import FixtureWorker, Refused, SCHEMA, digest, exports, input_schema, output_schema, validate_bundle


def candidate_with_operations(count):
    operations = []
    for i in range(count):
        path = f"/page-{i}"
        operations.append({"name": "fixture_read_" + digest(path)[:16],
                           "label": f"Page {i}", "path": path,
                           "sha256": "1" * 64, "effect": "fixture_read_only",
                           "inputSchema": input_schema(), "outputSchema": output_schema()})
    candidate = {"schema": SCHEMA, "publisher": "private_unofficial_fixture_candidate",
                 "pap_conformance": False, "qualification": "unqualified_candidate",
                 "origin": "http://127.0.0.1:1", "start": "/", "source_sha256": "0" * 64,
                 "operations": operations}
    return {"candidate": candidate, "revision": digest(candidate)}


class CandidateBudgetTests(unittest.TestCase):
    def test_configured_maximum_is_start_plus_fifteen_operations(self):
        bundle = candidate_with_operations(15)
        candidate = bundle["candidate"]
        paths = [candidate["start"]] + [op["path"] for op in candidate["operations"]]
        worker = FixtureWorker(candidate["origin"], paths)
        self.assertEqual(validate_bundle(bundle, origin=worker.origin, paths=worker.paths), candidate)
        self.assertEqual(len(exports(bundle)["mcp_tools"]), 15)
        with self.assertRaises(Refused):
            FixtureWorker(candidate["origin"], paths + ["/extra"])

    def test_empty_candidate_remains_unqualified(self):
        bundle = candidate_with_operations(0)
        self.assertEqual(validate_bundle(bundle)["qualification"], "unqualified_candidate")
        self.assertEqual(exports(bundle)["mcp_tools"], [])

    def test_rehashed_over_budget_candidates_refuse_without_context_or_io(self):
        for count in (16, 17):
            bundle = candidate_with_operations(count)
            with patch.object(FixtureWorker, "_fetch", side_effect=AssertionError("unexpected I/O")) as fetch:
                for operation in (validate_bundle, exports):
                    with self.subTest(count=count, operation=operation.__name__), self.assertRaises(Refused):
                        operation(bundle)
                fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
