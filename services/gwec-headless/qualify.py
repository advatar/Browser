"""Run local GWEC gates without converting an unavailable runtime into a pass.

Use an approved owned-fixture host. No policy changes, sandbox fallback, hosted
CI activation, account credentials or external target URLs are accepted.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import Error as BrowserError, sync_playwright

HERE = Path(__file__).resolve().parent

# Explicit security-control registration: discovery of a nonempty module is
# not proof that all required controls ran. Update this when adding controls.
SESSION_CLOCK_METHODS = (
    "test_positive_and_normal_expiry",
    "test_nan_revokes_before_target_and_cannot_recover",
    "test_backward_clock_revokes_before_target",
    "test_invalid_initial_clock_never_calls_factory",
    "test_throwing_clock_never_calls_factory",
    "test_infinite_initial_clock_never_calls_factory",
    "test_initialization_uses_start_deadline",
    "test_expiry_during_read_discards_response_and_session",
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()


def sha256(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def write_new(path, data):
    with path.open("xb") as output:
        output.write(data)


def source_manifest():
    # Closed, explicit source set; logs and prior runs are not executable inputs.
    entries = []
    for path in sorted([*HERE.glob("*.py"), *HERE.glob("native_webkit/*.swift"), HERE / "requirements.txt"]):
        entries.append({"path": path.relative_to(HERE).as_posix(), "sha256": sha256(path.read_bytes())})
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, text=True,
                              capture_output=True, check=True).stdout.strip()
    return {"repository": "advatar/Browser", "base_revision": revision,
            "files": entries, "source_digest": sha256(canonical(entries)),
            "identity_scope": "exact_python_source_snapshot_not_installed_build_attestation"}


def executable_identity(executable, home=None):
    """Pin a browser binary by digest without publishing the local home path."""
    if not executable:
        return {"path": None, "sha256": None}
    path = Path(executable)
    home = Path(home) if home is not None else Path.home()
    try:
        shown = "~/" + path.resolve().relative_to(home.resolve()).as_posix()
    except ValueError:
        shown = path.as_posix()
    try:
        digest = sha256(path.read_bytes()) if path.is_file() else None
    except OSError:
        digest = None
    return {"path": shown, "sha256": digest}


def probe_browser(executable):
    if not executable or not Path(executable).is_file() or not os.access(executable, os.X_OK):
        return {"status": "blocked", "reason": "browser_executable_unavailable", "version": None}
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return {"status": "blocked", "reason": "nonroot_sandbox_host_required", "version": None}
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, executable_path=executable,
                                        chromium_sandbox=True, timeout=15000)
            try:
                version = browser.version
            finally:
                browser.close()
        return {"status": "passed", "reason": None, "version": version}
    except BrowserError as error:
        message = str(error)
        if "not found" in message or "Executable doesn't exist" in message:
            reason = "browser_executable_unavailable"
        elif "ERR_BLOCKED_BY_ADMINISTRATOR" in message:
            reason = "managed_browser_policy"
        elif any(s in message.lower() for s in ["no usable sandbox", "operation not permitted", "sandbox"]):
            reason = "sandbox_runtime_unavailable"
        else:
            return {"status": "failed", "reason": "browser_launch_failed", "version": None}
        return {"status": "blocked", "reason": reason, "version": None}


def unique_json_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("duplicate JSON field")
        fields[key] = value
    return fields


def reject_json_constant(value):
    raise ValueError("non-finite JSON constant")


def valid_navigation_result(data, expected_engine, expected_runner_sha256=None):
    # This is a consistency check of the child's independent fixture oracle
    # summary, not independent observation by this supervisor or attestation.
    result = json.loads(data, object_pairs_hook=unique_json_fields,
                        parse_constant=reject_json_constant)
    if type(result) is not dict:
        return False
    engine = result.get("engine")
    if type(engine) is not str or engine not in ("chromium", "webkit", "native-webkit"):
        return False
    if expected_engine is not None and engine != expected_engine:
        return False
    version = result.get("engine_version")
    requests = result.get("fixture_requests")
    expected = [["GET", path] for path in ("/", "/frame", "/panel", "/actual-redirect")]
    if (type(requests) is not list or len(requests) != len(expected)
            or not all(type(row) is list and len(row) == 2
                       and all(type(value) is str for value in row) for row in requests)
            or sorted(requests) != sorted(expected)):
        return False
    wrong_origin = result.get("wrong_origin_requests")
    refusals = result.get("required_refusals")
    observed = result.get("blocked_requests_observed")
    native = engine == "native-webkit"
    transport = ("direct_wkwebview_with_exact_document_content_rules" if native
                 else "exact_get_no_redirect_fetch_and_fulfill")
    runner = result.get("runner_sha256")
    if expected_runner_sha256 is not None and (not native or runner != expected_runner_sha256):
        return False
    return (result.get("status") == "passed"
            and result.get("actual_navigation") is True
            and result.get("production_qualified") is False
            and result.get("os_network_confinement_qualified") is False
            and type(version) is str and bool(version.strip())
            and type(wrong_origin) is int and wrong_origin == 0
            and type(refusals) is int and refusals == 4
            # Native content-rule refusals need not reach the delegate; the
            # redirect must, and the server request oracle covers the rest.
            and type(observed) is int and observed >= (1 if native else 4)
            and result.get("redirect_response_refused") is True
            and result.get("document_transport") == transport
            and (not native or (type(runner) is str
                 and re.fullmatch(r"sha256:[0-9a-f]{64}", runner) is not None)))


def run_command(name, argv, destination, env, *, timeout=240, requires_tests=False,
                requires_navigation=False, expected_engine=None, expected_runner_sha256=None,
                expected_test_count=None):
    start = time.monotonic()
    try:
        process = subprocess.run(argv, cwd=HERE, env=env, capture_output=True, timeout=timeout)
        output = process.stdout + process.stderr
        exit_code = process.returncode
        status = "passed" if exit_code == 0 else "blocked" if exit_code == 69 else "failed"
        reason = None if status == "passed" else "command_exit_" + str(exit_code)
    except subprocess.TimeoutExpired as error:
        output = (error.stdout or b"") + (error.stderr or b"")
        exit_code, status, reason = None, "failed", "command_timeout"
    # Source-owned fixture test logs contain no live data. Keep the exact bytes.
    logfile = name + ".log"
    write_new(destination / logfile, output)
    summaries = re.findall(rb"(?m)^Ran ([0-9]{1,9}) tests? in [^\r\n]+$", output)
    # The actual unittest CLI emits a terminal result after its run count. An
    # exit-zero truncated log, FAILED result or expected failure is not a pass.
    terminal = re.search(rb"(?m)^Ran ([0-9]{1,9}) tests? in [^\r\n]+\r?\n(?:\r?\n)*OK(?: \(skipped=([0-9]{1,9})\))?\r?\n?\Z", output)
    skipped = int(terminal[2]) if terminal and terminal[2] else 0
    if status == "passed" and requires_tests:
        if len(summaries) != 1 or int(summaries[0]) <= 0:
            status, reason = "failed", "missing_or_zero_required_tests"
        elif terminal is None or skipped > int(summaries[0]):
            status, reason = "failed", "missing_or_invalid_test_result"
        elif expected_test_count is not None and int(summaries[0]) != expected_test_count:
            status, reason = "failed", "required_test_count_mismatch"
        elif skipped:
            status, reason = "blocked", "required_tests_skipped"
    if status == "passed" and requires_navigation:
        try:
            valid = valid_navigation_result(process.stdout, expected_engine, expected_runner_sha256)
        except (ValueError, UnicodeError, RecursionError):
            valid = False
        if not valid:
            status, reason = "failed", "missing_or_invalid_navigation_result"
    return {"gate": name, "status": status, "reason": reason, "exit_code": exit_code,
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "tests_run": int(summaries[0]) if len(summaries) == 1 else None,
            "tests_skipped": skipped,
            **({"tests_expected": expected_test_count} if expected_test_count is not None else {}),
            "log": {"path": logfile, "sha256": sha256(output)}}


def native_runner_digest(runner):
    """Digest a usable build output; missing, symlinked or unreadable is not evidence."""
    try:
        if runner.is_symlink() or not runner.is_file() or not os.access(runner, os.X_OK):
            return None
        return sha256(runner.read_bytes())
    except OSError:
        return None


def native_webkit_gates(output, env):
    """Build the native WKWebView runner from the pinned source into a temp dir and run the corpus."""
    names = ["native_webkit_build", "actual_navigation_native_webkit"]
    swiftc = shutil.which("swiftc")
    if platform.system() != "Darwin" or swiftc is None:
        reason = "native_webkit_requires_macos" if platform.system() != "Darwin" else "swift_toolchain_unavailable"
        return [{"gate": name, "status": "blocked", "reason": reason, "tests_run": 0} for name in names]
    with tempfile.TemporaryDirectory() as build:
        runner = Path(build) / "gwec-native-webkit"
        gate = run_command("native_webkit_build", [swiftc, "-swift-version", "6", "-warnings-as-errors", "-O",
                           "native_webkit/GWECNativeWebKitNavigation.swift", "-o", str(runner)], output, env,
                           timeout=600)
        if gate["status"] == "passed" and not runner.is_file():
            gate.update(status="failed", reason="native_runner_missing_after_build")
        if gate["status"] == "passed":
            digest = native_runner_digest(runner)
            if digest is None:
                gate.update(status="failed", reason="native_runner_unusable_after_build")
            else:
                gate["runner_sha256"] = digest
                gate["swiftc"] = subprocess.run([swiftc, "--version"], capture_output=True, text=True).stdout.strip()[:200]
                if native_runner_digest(runner) != digest:
                    gate.update(status="failed", reason="native_runner_changed_before_navigation")
                else:
                    navigation = run_command("actual_navigation_native_webkit", [sys.executable, "qualify_navigation.py",
                            "--approved-owned-fixture-host", "--engine", "native-webkit", "--native-runner", str(runner)],
                            output, env, requires_navigation=True, expected_engine="native-webkit",
                            expected_runner_sha256=digest)
                    after = native_runner_digest(runner)
                    navigation["runner_sha256_after"] = after
                    if after != digest:
                        navigation.update(status="failed", reason="native_runner_changed_during_navigation")
                    return [gate, navigation]
        return [gate, {"gate": names[1], "status": "blocked", "reason": "native_runner_build_failed", "tests_run": 0}]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-owned-fixture-host", required=True, action="store_true")
    parser.add_argument("--output", required=True, type=Path, help="new run directory; never overwritten")
    parser.add_argument("--chromium", default=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=False)
    manifest = source_manifest()
    write_new(args.output / "source-manifest.json", canonical(manifest) + b"\n")
    environment = {"python": platform.python_version(), "playwright": importlib.metadata.version("playwright"),
                   "os": platform.platform(), "machine": platform.machine(), "chromium": executable_identity(args.chromium),
                   "sandbox_required": True, "policy_overrides": False}
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    if args.chromium:
        env["CHROMIUM_PATH"] = args.chromium
    gates = [run_command("boundaries", [sys.executable, "-m", "unittest", "-v", "test_boundaries",
                                         "test_navigation_policy", "test_qualification", "test_candidate_budget",
                                         "test_candidate_file", "test_required_session_clock"], args.output,
                         env, requires_tests=True)]
    # Clock/revocation checks use real loopback TLS but need no browser engine.
    gates.append(run_command("session_clock", [sys.executable, "-m", "unittest", "-v",
                 *("test_session_clock.SessionClockTests." + method for method in SESSION_CLOCK_METHODS)],
                 args.output, env, requires_tests=True, expected_test_count=len(SESSION_CLOCK_METHODS)))
    probe = probe_browser(args.chromium)
    gates.append({"gate": "sandboxed_browser_start", **probe})
    if probe["status"] == "passed":
        gates.append(run_command("browser_components", [sys.executable, "-m", "unittest", "-v",
                     "test_gwec", "test_mcp_stdio", "test_mcp_https", "test_browser_launch_budget"], args.output, env,
                     requires_tests=True))
        gates.append(run_command("actual_navigation", [sys.executable, "qualify_navigation.py",
                     "--approved-owned-fixture-host", "--engine", "chromium", "--chromium", args.chromium],
                     args.output, env, requires_navigation=True, expected_engine="chromium"))
    else:
        for name in ["browser_components", "actual_navigation"]:
            gates.append({"gate": name, "status": "blocked", "reason": probe["reason"], "tests_run": 0})
    # Same corpus and oracle on the pinned Playwright WebKit build. Independent of the
    # Chromium probe: one engine never stands in for the other.
    gates.append(run_command("actual_navigation_webkit", [sys.executable, "qualify_navigation.py",
                 "--approved-owned-fixture-host", "--engine", "webkit"], args.output, env,
                 requires_navigation=True, expected_engine="webkit"))
    gates.extend(native_webkit_gates(args.output, env))
    after = source_manifest()
    source_unchanged = after == manifest
    write_new(args.output / "source-manifest-after.json", canonical(after) + b"\n")
    gates.append({"gate": "source_snapshot", "status": "passed" if source_unchanged else "failed",
                  "reason": None if source_unchanged else "source_changed_during_run"})
    status = ("failed" if any(g["status"] == "failed" for g in gates)
              else "blocked" if any(g["status"] == "blocked" for g in gates) else "passed")
    report = {"schema": "advatar.gwec.local-qualification/1", "status": status,
              "recorded_at": datetime.now(timezone.utc).isoformat(), "source": manifest,
              "environment": environment, "gates": gates,
              "source_unchanged": source_unchanged,
              "actual_navigation": source_unchanged and next(g for g in gates if g["gate"] == "actual_navigation")["status"] == "passed",
              "actual_navigation_webkit": source_unchanged and next(g for g in gates if g["gate"] == "actual_navigation_webkit")["status"] == "passed",
              "actual_navigation_native_webkit": source_unchanged and next(g for g in gates if g["gate"] == "actual_navigation_native_webkit")["status"] == "passed",
              "webkit_scope": "playwright_pinned_webkit_engine_not_native_WKWebView_app",
              "native_webkit_scope": "system_WKWebView_runner_not_dBrowser_app_integration",
              "evidence_scope": "owned_fixture", "production_qualified": False, "polar_comparison": "not_run",
              "unqualified_boundaries": ["installed_Kline_authority_and_custody", "Action_release_composition",
                  "OS_network_confinement", "live_account_journeys", "dBrowser_app_runtime_integration",
                  "physical_device", "hardware_attestation", "multiplayer", "competitive_benchmark"]}
    write_new(args.output / "qualification.json", canonical(report) + b"\n")
    print(json.dumps({"status": status, "report": str(args.output / "qualification.json"),
                      "gates": [{"gate": g["gate"], "status": g["status"], "reason": g.get("reason")} for g in gates]}))
    return 0 if status == "passed" else 69 if status == "blocked" else 1


if __name__ == "__main__":
    sys.exit(main())
