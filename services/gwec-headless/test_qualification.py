"""Reject misleading qualification records without requiring an engine."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import qualify


class QualificationEvidenceTests(unittest.TestCase):
    def command(self, output, **requirements):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.CompletedProcess(["fixture"], 0, stdout=output, stderr=b"")
            with patch.object(qualify.subprocess, "run", return_value=result):
                return qualify.run_command("gate", ["fixture"], Path(directory), {}, **requirements)

    def test_empty_zero_duplicate_or_skipped_required_suite_never_passes(self):
        cases = [b"", b"Ran 0 tests in 0.000s\nOK\n",
                 b"Ran 1 test in 0.001s\nRan 1 test in 0.001s\nOK\n",
                 b"Ran 1 test in 0.001s\nOK (skipped=1)\n"]
        for output in cases:
            with self.subTest(output=output):
                self.assertNotEqual(self.command(output, requires_tests=True)["status"], "passed")
        positive = self.command(b"Ran 2 tests in 0.003s\nOK\n", requires_tests=True)
        self.assertEqual((positive["status"], positive["tests_run"]), ("passed", 2))

    def test_navigation_requires_explicit_scoped_actual_result(self):
        cases = [b"", b"not json", b'{}', b'{"status":"passed","actual_navigation":false}',
                 b'{"status":"passed","actual_navigation":true,"production_qualified":true}']
        for output in cases:
            with self.subTest(output=output):
                self.assertEqual(self.command(output, requires_navigation=True)["status"], "failed")
        actual = {"status": "passed", "actual_navigation": True,
                  "production_qualified": False, "os_network_confinement_qualified": False}
        self.assertEqual(self.command(json.dumps(actual).encode(), requires_navigation=True)["status"], "passed")

    def test_source_change_invalidates_even_successful_gate_records(self):
        with tempfile.TemporaryDirectory() as parent:
            destination = Path(parent) / "new-run"
            def gate(name, *args, **kwargs):
                return {"gate": name, "status": "passed", "reason": None}
            with patch.object(qualify, "source_manifest", side_effect=[{"digest": "old"}, {"digest": "new"}]), \
                    patch.object(qualify, "probe_browser", return_value={"status": "passed", "version": "test"}), \
                    patch.object(qualify, "run_command", side_effect=gate), contextlib.redirect_stdout(io.StringIO()):
                status = qualify.main(["--approved-owned-fixture-host", "--output", str(destination),
                                       "--chromium", "/synthetic-test-engine"])
            self.assertEqual(status, 1)
            report = json.loads((destination / "qualification.json").read_bytes())
            self.assertEqual(report["status"], "failed")
            self.assertFalse(report["actual_navigation"])
            self.assertFalse(report["source_unchanged"])
            self.assertEqual(report["gates"][-1]["reason"], "source_changed_during_run")
            self.assertNotEqual((destination / "source-manifest.json").read_bytes(),
                                (destination / "source-manifest-after.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
