#!/usr/bin/env python3
"""Compile and execute the real Foundation navigation policy without Xcode.

No WebKit, external URL handlers, network requests or script execution are used.
Exit 69 means the Swift compiler is unavailable; it is never a passing result.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--swiftc", help="Path to a trusted installed Swift compiler")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    source = root / "swift/dBrowser/dBrowser/BrowserWebNavigationPolicy.swift"
    tests = root / "scripts/qualification/browser_web_navigation_policy_tests.swift"
    pins = {"source_sha256": sha256(source), "tests_sha256": sha256(tests)}
    compiler = args.swiftc or shutil.which("swiftc")
    if not compiler:
        print(json.dumps({"status": "blocked", "reason": "swift_compiler_unavailable", **pins}, sort_keys=True))
        return 69

    try:
        version = subprocess.run([compiler, "--version"], capture_output=True, text=True, timeout=30, check=True)
        with tempfile.TemporaryDirectory(prefix="dbrowser-navigation-") as temporary:
            executable = Path(temporary) / "navigation-policy-regressions"
            build = subprocess.run(
                [compiler, "-swift-version", "6", "-default-isolation", "MainActor", "-warnings-as-errors",
                 str(source), str(tests), "-o", str(executable)],
                capture_output=True, text=True, timeout=120
            )
            if build.returncode != 0:
                print(build.stdout, end="")
                print(build.stderr, end="", file=sys.stderr)
                print(json.dumps({"status": "failed", "stage": "compile", **pins}, sort_keys=True))
                return 1
            result = subprocess.run([str(executable)], capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                print(result.stdout, end="")
                print(result.stderr, end="", file=sys.stderr)
                print(json.dumps({"status": "failed", "stage": "regressions", **pins}, sort_keys=True))
                return 1
            report = json.loads(result.stdout)
            if report.get("status") != "passed" or report.get("assertions", 0) < 100:
                raise ValueError("Missing or incomplete regression result")
            if pins != {"source_sha256": sha256(source), "tests_sha256": sha256(tests)}:
                raise ValueError("Source or tests changed during verification")
            print(json.dumps({**report, **pins, "compiler": version.stdout.strip(),
                              "default_actor_isolation": "MainActor"}, sort_keys=True))
            return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "failed", "reason": str(error), **pins}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
