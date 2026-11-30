#!/usr/bin/env python3
"""Run the Poppy source tests without the app's unrelated ML/UI dependencies."""
from pathlib import Path
import subprocess
import tempfile

app = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix="dbrowser-poppy-") as directory:
    package = Path(directory)
    sources = package / "Sources" / "dBrowser"
    tests = package / "Tests" / "PoppyTests"
    sources.mkdir(parents=True)
    tests.mkdir(parents=True)
    for name in ("PoppyDiscovery", "PoppySession", "PoppyOfferClient", "PoppyOfferFixture"):
        (sources / f"{name}.swift").symlink_to(app / "dBrowser" / f"{name}.swift")
    for name in ("PoppyDiscoveryTests", "PoppyOfferTests"):
        (tests / f"{name}.swift").symlink_to(app / "dBrowserTests" / f"{name}.swift")
    (package / "Package.swift").write_text("""// swift-tools-version: 6.2
import PackageDescription
let package = Package(
    name: "PoppyVerification",
    platforms: [.macOS(.v15)],
    targets: [
        .target(name: "dBrowser", swiftSettings: [.defaultIsolation(MainActor.self)]),
        .testTarget(name: "PoppyTests", dependencies: ["dBrowser"])
    ]
)
""")
    result = subprocess.run(["swift", "test", "--package-path", str(package)], check=False)
    raise SystemExit(result.returncode)
