"""Reject misleading qualification records without requiring an engine."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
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

    @staticmethod
    def navigation(engine="chromium"):
        result = {"status": "passed", "actual_navigation": True,
                  "production_qualified": False, "os_network_confinement_qualified": False,
                  "engine": engine, "engine_version": "143.0.7499.4",
                  "fixture_requests": [["GET", p] for p in ("/", "/frame", "/panel", "/actual-redirect")],
                  "wrong_origin_requests": 0, "required_refusals": 4,
                  "blocked_requests_observed": 4, "redirect_response_refused": True,
                  "document_transport": "exact_get_no_redirect_fetch_and_fulfill"}
        if engine == "native-webkit":
            result.update(engine_version="27.2.1", blocked_requests_observed=1,
                          document_transport="direct_wkwebview_with_exact_document_content_rules",
                          runner_sha256="sha256:" + "a" * 64)
        return result

    def real_command(self, output, **requirements):
        # Exercise the actual subprocess boundary with a synthetic producer.
        with tempfile.TemporaryDirectory() as directory:
            return qualify.run_command("gate", [sys.executable, "-c",
                "import sys; sys.stdout.buffer.write(" + repr(output) + ")"],
                Path(directory), {}, **requirements)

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
        actual = self.navigation()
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
        base = self.navigation("webkit")
        for engine in [None, "chromium", "WebKit", ""]:
            output = dict(base, engine=engine) if engine is not None else {k: v for k, v in base.items() if k != "engine"}
            with self.subTest(engine=engine):
                self.assertEqual(self.command(json.dumps(output).encode(), requires_navigation=True,
                                              expected_engine="webkit")["status"], "failed")
        good = json.dumps(dict(base, engine="webkit")).encode()
        self.assertEqual(self.command(good, requires_navigation=True, expected_engine="webkit")["status"], "passed")

    def test_real_exit_zero_truncated_or_contradictory_test_summary_refused(self):
        for log in (b"Ran 1 test in 0.001s\n", b"Ran 1 test in 0.001s\nFAILED (failures=1)\n",
                    b"Ran 1 test in 0.001s\nOK (expected failures=1)\n",
                    b"Ran 1 test in 0.001s\nOK (skipped=2)\n",
                    b"Ran 1 test in 0.001s\nOK\nFAILED\n"):
            with self.subTest(log=log):
                gate = self.real_command(log, requires_tests=True)
                self.assertEqual(gate["exit_code"], 0)
                self.assertEqual(gate["status"], "failed")
        self.assertEqual(self.real_command(b"Ran 1 test in 0.001s\n\nOK\n", requires_tests=True)["status"], "passed")
        self.assertEqual(self.real_command(b"Ran 1 test in 0.001s\n\nOK (skipped=1)\n", requires_tests=True)["status"], "blocked")

    def test_real_exit_zero_inconsistent_navigation_oracle_refused(self):
        cases = {"wrong_origin_requests": 1, "required_refusals": 3,
                 "blocked_requests_observed": 0, "redirect_response_refused": False,
                 "engine_version": "", "fixture_requests": [["GET", "/"]],
                 "document_transport": "unmediated", "wrong_origin_requests_bool": False}
        for key, value in cases.items():
            if key == "wrong_origin_requests_bool":
                key = "wrong_origin_requests"
            with self.subTest(key=key, value=value):
                bad = dict(self.navigation(), **{key: value})
                gate = self.real_command(json.dumps(bad).encode(), requires_navigation=True, expected_engine="chromium")
                self.assertEqual(gate["exit_code"], 0)
                self.assertEqual(gate["status"], "failed")
        for key in ("fixture_requests", "required_refusals", "wrong_origin_requests", "engine_version"):
            with self.subTest(missing=key):
                bad = self.navigation()
                del bad[key]
                self.assertEqual(self.command(json.dumps(bad).encode(), requires_navigation=True)["status"], "failed")

    def test_duplicate_and_nonfinite_navigation_json_refused(self):
        data = json.dumps(self.navigation()).encode()
        for bad in (data[:-1] + b', "status":"passed"}',
                    data[:-1] + b', "extra":NaN}'):
            self.assertEqual(self.real_command(bad, requires_navigation=True)["status"], "failed")

    def test_all_three_engine_result_profiles_and_native_runner_identity(self):
        for engine in ("chromium", "webkit", "native-webkit"):
            with self.subTest(engine=engine):
                data = json.dumps(self.navigation(engine)).encode()
                self.assertEqual(self.real_command(data, requires_navigation=True, expected_engine=engine)["status"], "passed")
        for invalid in (None, "sha256:" + "z" * 64):
            data = json.dumps(dict(self.navigation("native-webkit"), runner_sha256=invalid)).encode()
            self.assertEqual(self.command(data, requires_navigation=True, expected_engine="native-webkit")["status"], "failed")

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

    def test_native_build_and_navigation_runner_identity(self):
        # Real subprocesses with inert synthetic build output and report; no
        # Swift compilation, browser navigation or hardware is exercised.
        for case, expected, reason in (
                ("match", "passed", None),
                ("wrong_digest", "failed", "missing_or_invalid_navigation_result"),
                ("changed", "failed", "native_runner_changed_during_navigation"),
                ("removed", "failed", "native_runner_changed_during_navigation"),
                ("nonexecutable", "blocked", "native_runner_build_failed")):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                destination = root / "logs"
                destination.mkdir()
                compiler = root / "synthetic-swiftc"
                compiler.write_text("#!" + sys.executable + "\n" +
                    "import sys\nfrom pathlib import Path\n"
                    "if '--version' in sys.argv:\n    print('synthetic swiftc')\n"
                    "else:\n    path = Path(sys.argv[sys.argv.index('-o') + 1])\n"
                    "    path.write_bytes(b'inert synthetic runner')\n" +
                    ("    path.chmod(0o700)\n" if case != "nonexecutable" else ""))
                compiler.chmod(0o700)
                result = self.navigation("native-webkit")
                (root / "qualify_navigation.py").write_text(
                    "import hashlib, json, sys\nfrom pathlib import Path\n"
                    "runner = Path(sys.argv[sys.argv.index('--native-runner') + 1])\n"
                    "result = " + repr(result) + "\n"
                    "result['runner_sha256'] = 'sha256:' + hashlib.sha256(runner.read_bytes()).hexdigest()\n" +
                    {"wrong_digest": "result['runner_sha256'] = 'sha256:' + 'b' * 64\n",
                     "changed": "runner.write_bytes(b'substituted')\n",
                     "removed": "runner.unlink()\n"}.get(case, "") +
                    "print(json.dumps(result))\n")
                with patch.object(qualify, "HERE", root), \
                        patch.object(qualify.platform, "system", return_value="Darwin"), \
                        patch.object(qualify.shutil, "which", return_value=str(compiler)):
                    build, navigation = qualify.native_webkit_gates(destination, {})
                self.assertEqual((navigation["status"], navigation["reason"]), (expected, reason))
                if case == "nonexecutable":
                    self.assertEqual(build["status"], "failed")
                    self.assertEqual(build["reason"], "native_runner_unusable_after_build")
                    self.assertFalse((destination / "actual_navigation_native_webkit.log").exists())
                else:
                    self.assertEqual(build["status"], "passed")
                    self.assertEqual(navigation["exit_code"], 0)
                    self.assertEqual(build["runner_sha256"], qualify.sha256(b"inert synthetic runner"))
                    self.assertTrue((destination / "actual_navigation_native_webkit.log").is_file())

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
