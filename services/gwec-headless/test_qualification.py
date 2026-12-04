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

    def test_executable_identity_hides_home_and_pins_digest(self):
        with tempfile.TemporaryDirectory() as home:
            binary = Path(home) / "cache" / "engine"
            binary.parent.mkdir()
            binary.write_bytes(b"synthetic engine")
            identity = qualify.executable_identity(str(binary), home=home)
            self.assertEqual(identity["path"], "~/cache/engine")
            self.assertEqual(identity["sha256"], qualify.sha256(b"synthetic engine"))
            self.assertNotIn(home, json.dumps(identity))
            missing = qualify.executable_identity(str(Path(home) / "absent"), home=home)
            self.assertEqual(missing, {"path": "~/absent", "sha256": None})
        self.assertEqual(qualify.executable_identity(None), {"path": None, "sha256": None})

    def test_navigation_result_from_wrong_or_missing_engine_fails(self):
        base = {"status": "passed", "actual_navigation": True,
                "production_qualified": False, "os_network_confinement_qualified": False}
        for engine in [None, "chromium", "WebKit", ""]:
            output = dict(base) if engine is None else dict(base, engine=engine)
            with self.subTest(engine=engine):
                self.assertEqual(self.command(json.dumps(output).encode(), requires_navigation=True,
                                              expected_engine="webkit")["status"], "failed")
        good = json.dumps(dict(base, engine="webkit")).encode()
        self.assertEqual(self.command(good, requires_navigation=True, expected_engine="webkit")["status"], "passed")

    def test_native_build_reporting_success_without_runner_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(qualify.platform, "system", return_value="Darwin"), \
                patch.object(qualify.shutil, "which", return_value="/synthetic/swiftc"), \
                patch.object(qualify, "run_command",
                             return_value={"gate": "native_webkit_build", "status": "passed", "reason": None}):
            gates = qualify.native_webkit_gates(Path(directory), {})
        self.assertEqual([(g["gate"], g["status"]) for g in gates],
                         [("native_webkit_build", "failed"), ("actual_navigation_native_webkit", "blocked")])
        self.assertEqual(gates[0]["reason"], "native_runner_missing_after_build")

    def test_native_gates_blocked_not_passed_off_macos(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(qualify.platform, "system", return_value="Linux"):
            gates = qualify.native_webkit_gates(Path(directory), {})
        self.assertEqual({g["status"] for g in gates}, {"blocked"})
        self.assertEqual({g["reason"] for g in gates}, {"native_webkit_requires_macos"})

    def test_webkit_gate_runs_and_failure_blocks_overall_pass(self):
        with tempfile.TemporaryDirectory() as parent:
            destination = Path(parent) / "new-run"
            names = []
            def gate(name, *args, **kwargs):
                names.append((name, kwargs.get("expected_engine")))
                return {"gate": name, "status": "failed" if name == "actual_navigation_webkit" else "passed",
                        "reason": None}
            with patch.object(qualify, "source_manifest", return_value={"digest": "same"}), \
                    patch.object(qualify, "probe_browser", return_value={"status": "passed", "version": "test"}), \
                    patch.object(qualify, "run_command", side_effect=gate), contextlib.redirect_stdout(io.StringIO()):
                status = qualify.main(["--approved-owned-fixture-host", "--output", str(destination),
                                       "--chromium", "/synthetic-test-engine"])
            self.assertEqual(status, 1)
            self.assertIn(("actual_navigation", "chromium"), names)
            self.assertIn(("actual_navigation_webkit", "webkit"), names)
            report = json.loads((destination / "qualification.json").read_bytes())
            self.assertTrue(report["actual_navigation"])
            self.assertFalse(report["actual_navigation_webkit"])
            self.assertEqual(report["status"], "failed")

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
