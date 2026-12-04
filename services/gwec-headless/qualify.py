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
import time

from playwright.sync_api import Error as BrowserError, sync_playwright

HERE = Path(__file__).resolve().parent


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
    for path in sorted([*HERE.glob("*.py"), HERE / "requirements.txt"]):
        entries.append({"path": path.name, "sha256": sha256(path.read_bytes())})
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


def run_command(name, argv, destination, env, *, timeout=240, requires_tests=False,
                requires_navigation=False, expected_engine=None):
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
    summaries = re.findall(rb"(?m)^Ran ([0-9]+) tests? in [^\r\n]+$", output)
    skipped = re.search(rb"skipped=([0-9]+)", output)
    if status == "passed" and requires_tests and (len(summaries) != 1 or int(summaries[0]) <= 0):
        status, reason = "failed", "missing_or_zero_required_tests"
    elif status == "passed" and skipped and int(skipped[1]):
        status, reason = "blocked", "required_tests_skipped"
    if status == "passed" and requires_navigation:
        try:
            navigation = json.loads(process.stdout)
            valid = (type(navigation) is dict and navigation.get("status") == "passed"
                     and navigation.get("actual_navigation") is True
                     and navigation.get("production_qualified") is False
                     and navigation.get("os_network_confinement_qualified") is False
                     and (expected_engine is None or navigation.get("engine") == expected_engine))
        except (ValueError, UnicodeError):
            valid = False
        if not valid:
            status, reason = "failed", "missing_or_invalid_navigation_result"
    return {"gate": name, "status": status, "reason": reason, "exit_code": exit_code,
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "tests_run": int(summaries[0]) if len(summaries) == 1 else None,
            "tests_skipped": int(skipped[1]) if skipped else 0,
            "log": {"path": logfile, "sha256": sha256(output)}}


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
                                         "test_navigation_policy", "test_qualification"], args.output,
                         env, requires_tests=True)]
    probe = probe_browser(args.chromium)
    gates.append({"gate": "sandboxed_browser_start", **probe})
    if probe["status"] == "passed":
        gates.append(run_command("browser_components", [sys.executable, "-m", "unittest", "-v",
                     "test_gwec", "test_mcp_stdio", "test_mcp_https"], args.output, env,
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
              "webkit_scope": "playwright_pinned_webkit_engine_not_native_WKWebView_app",
              "evidence_scope": "owned_fixture", "production_qualified": False, "polar_comparison": "not_run",
              "unqualified_boundaries": ["installed_Kline_authority_and_custody", "Action_release_composition",
                  "OS_network_confinement", "live_account_journeys", "native_WebKit_equivalence",
                  "physical_device", "hardware_attestation", "multiplayer", "competitive_benchmark"]}
    write_new(args.output / "qualification.json", canonical(report) + b"\n")
    print(json.dumps({"status": status, "report": str(args.output / "qualification.json"),
                      "gates": [{"gate": g["gate"], "status": g["status"], "reason": g.get("reason")} for g in gates]}))
    return 0 if status == "passed" else 69 if status == "blocked" else 1


if __name__ == "__main__":
    sys.exit(main())
