"""Supervisor scheduling controls; only the inert clock-test subprocess is real."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import qualify


class RequiredSessionClockTests(unittest.TestCase):
    def run_case(self, body, browser_available=True):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "evidence"
            if body is not None:
                (root / "test_session_clock.py").write_text(
                    "import unittest\nclass Clock(unittest.TestCase):\n"
                    "    def test_clock(self):\n        " + body + "\n")
            real_command = qualify.run_command

            def command(name, argv, destination, env, **kwargs):
                if name == "session_clock":
                    self.assertEqual(argv[-1], "test_session_clock")
                    self.assertTrue(kwargs.get("requires_tests"))
                    return real_command(name, argv, destination, env, **kwargs)
                return {"gate": name, "status": "passed", "reason": None}

            native = [{"gate": name, "status": "passed", "reason": None}
                      for name in ("native_webkit_build", "actual_navigation_native_webkit")]
            probe = {"status": "passed" if browser_available else "blocked",
                     "reason": None if browser_available else "synthetic_engine_unavailable"}
            with patch.object(qualify, "HERE", root), \
                    patch.object(qualify, "source_manifest", return_value={"digest": "same"}), \
                    patch.object(qualify, "probe_browser", return_value=probe), \
                    patch.object(qualify, "native_webkit_gates", return_value=native), \
                    patch.object(qualify, "run_command", side_effect=command), \
                    contextlib.redirect_stdout(io.StringIO()):
                code = qualify.main(["--approved-owned-fixture-host", "--output", str(output),
                                     "--chromium", "/synthetic-engine"])
            report = json.loads((output / "qualification.json").read_bytes())
            gates = [g for g in report["gates"] if g["gate"] == "session_clock"]
            self.assertEqual(len(gates), 1)
            gate = gates[0]
            self.assertEqual(gate["log"]["sha256"],
                             qualify.sha256((output / "session_clock.log").read_bytes()))
            return code, report["status"], gate

    def test_missing_or_failing_clock_suite_prevents_overall_pass(self):
        for body in (None, "self.fail('synthetic clock regression')"):
            with self.subTest(body=body):
                code, status, gate = self.run_case(body)
                self.assertEqual((code, status, gate["status"]), (1, "failed", "failed"))

    def test_skipped_clock_suite_prevents_overall_pass(self):
        code, status, gate = self.run_case("self.skipTest('synthetic skip')")
        self.assertEqual((code, status, gate["status"]), (69, "blocked", "blocked"))
        self.assertEqual(gate["tests_skipped"], 1)

    def test_clock_gate_runs_independently_of_browser_availability(self):
        for available in (True, False):
            with self.subTest(available=available):
                code, status, gate = self.run_case("self.assertTrue(True)", available)
                self.assertEqual((gate["status"], gate["tests_run"]), ("passed", 1))
                self.assertEqual((code, status), (0, "passed") if available else (69, "blocked"))
