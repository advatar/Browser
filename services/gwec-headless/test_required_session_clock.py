"""Supervisor scheduling controls; only the inert clock-test subprocess is real."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import qualify


# Independent registration oracle; keep in sync with the actual required tests.
CLOCK_METHODS = (
    "test_positive_and_normal_expiry",
    "test_nan_revokes_before_target_and_cannot_recover",
    "test_backward_clock_revokes_before_target",
    "test_invalid_initial_clock_never_calls_factory",
    "test_throwing_clock_never_calls_factory",
    "test_infinite_initial_clock_never_calls_factory",
    "test_initialization_uses_start_deadline",
    "test_expiry_during_read_discards_response_and_session",
)


class RequiredSessionClockTests(unittest.TestCase):
    def run_case(self, body, browser_available=True, methods=CLOCK_METHODS):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "evidence"
            if body is not None:
                (root / "test_session_clock.py").write_text(
                    "import unittest\nclass SessionClockTests(unittest.TestCase):\n" + "".join(
                        "    def " + method + "(self):\n        " +
                        (body if i == 0 else "self.assertTrue(True)") + "\n"
                        for i, method in enumerate(methods)))
            real_command = qualify.run_command

            def command(name, argv, destination, env, **kwargs):
                if name == "session_clock":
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
                self.assertEqual((gate["status"], gate["tests_run"]), ("passed", 8))
                self.assertEqual((code, status), (0, "passed") if available else (69, "blocked"))

    def test_partial_or_substituted_clock_suite_never_qualifies(self):
        for methods in (CLOCK_METHODS[:1], CLOCK_METHODS[:-1],
                        CLOCK_METHODS[:-1] + ("test_unrelated_replacement",)):
            with self.subTest(methods=methods):
                code, status, gate = self.run_case("self.assertTrue(True)", methods=methods)
                self.assertEqual((code, status, gate["status"]), (1, "failed", "failed"))

    def test_expected_count_mismatch_even_with_exit_zero(self):
        for count in (1, 7, 8, 9):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as directory:
                log = f"Ran {count} tests in 0.001s\n\nOK\n"
                gate = qualify.run_command("clock_count", [sys.executable, "-c",
                    "print(" + repr(log) + ", end='')"], Path(directory), {},
                    requires_tests=True, expected_test_count=8)
                self.assertEqual(gate["exit_code"], 0)
                self.assertEqual(gate["tests_run"], count)
                self.assertEqual(gate["tests_expected"], 8)
                self.assertEqual(gate["status"], "passed" if count == 8 else "failed")
                if count != 8:
                    self.assertEqual(gate["reason"], "required_test_count_mismatch")
