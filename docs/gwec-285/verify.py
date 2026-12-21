"""Verify the retained #277 fixture run. This cannot grant release approval."""
import hashlib
import json
import re
from pathlib import Path

from klinebench.web_qualification import evaluate

ROOT = Path(__file__).parent / "evidence"
TESTS = {"boundaries": 47, "session_clock": 8, "browser_components": 14}
ENGINES = {"actual_navigation": "chromium", "actual_navigation_webkit": "webkit",
           "actual_navigation_native_webkit": "native-webkit"}
# Frozen observations for this historical run only. Digest sorted successful
# test lines so a refreshed file manifest cannot hide a replaced test.
TEST_INVENTORIES = {
    "boundaries": "248b3267e323a57a32fe72e02f13bd8adcb5a676867a2ba89aaba423b8e3753c",
    "browser_components": "83e2a861601606bec556e06f67d80f7a82836d84f17da5bcc99d861282395c9b",
    "session_clock": "25fb59e91bb2f16790159173f3a0a840520dc5ee39480f62c6ae0102552eaf44",
}
RUNNER = "sha256:b3f092537eb187916eda6d436581a4360e55e7db18fffa92cb6604da457848cd"
VERSIONS = {"chromium": "143.0.7499.4", "webkit": "26.0", "native-webkit": "27.3"}
LOGS = {*TESTS, *ENGINES, "native_webkit_build"}
CASES = {"exact-read-first", "invalid-candidate-first", "redirect-refusal-first", "wrong-path-first"}
FILES = {f"{name}.log" for name in LOGS} | {f"oracle/{name}.json" for name in CASES} | {
    "plan.json", "oracles.json", "results.json", "report.json", "qualification.json",
    "source-manifest.json", "source-manifest-after.json", "initial-build.txt",
    "initial-native-failure.json", "owners.json", "effect-manifest.json", "components.txt"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root=ROOT):
    def load(name):
        return json.loads((root / name).read_bytes())

    manifest = load("checksums.json")
    require(set(manifest) == FILES, "manifest coverage")
    require({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
            == FILES | {"checksums.json"}, "file coverage")
    for name in FILES:
        path = root / name
        require(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest()
                == manifest[name], name)

    report = load("qualification.json")
    require(report["source"] == load("source-manifest.json") == load("source-manifest-after.json")
            and report["source"]["base_revision"] == "44b93e154b6cd1f674a22f6dd0129ce83b7ef8db"
            and report["source_unchanged"] is True, "source identity")
    gates = {g["gate"]: g for g in report["gates"]}
    require(len(gates) == len(report["gates"]) and set(gates) == LOGS | {
        "sandboxed_browser_start", "source_snapshot"}, "gate inventory")
    require(report["status"] == "passed" and report["production_qualified"] is False
            and report["environment"]["sandbox_required"] is True
            and report["environment"]["policy_overrides"] is False
            and all(g["status"] == "passed" for g in gates.values()), "gate status")
    require(gates["sandboxed_browser_start"].get("version") == VERSIONS["chromium"], "browser version")
    for name in LOGS:
        gate = gates[name]
        path = name + ".log"
        require(gate["log"] == {"path": path, "sha256": "sha256:" + manifest[path]}
                and gate["exit_code"] == 0 and gate["tests_skipped"] == 0, name)
        if name in TESTS:
            count = TESTS[name]
            lines = (root / path).read_bytes().splitlines()
            require(gate["tests_run"] == count and len(lines) == count + 5
                    and hashlib.sha256(b"\n".join(sorted(lines[:count]))).hexdigest() == TEST_INVENTORIES[name]
                    and lines[count] == b"" and lines[count + 1] == b"-" * 70
                    and re.fullmatch(rb"Ran %d tests in [0-9]+[.][0-9]+s" % count, lines[count + 2])
                    and lines[-2:] == [b"", b"OK"], name)
    for name, engine in ENGINES.items():
        row = load(name + ".log")
        native = engine == "native-webkit"
        transport = ("direct_wkwebview_with_exact_document_content_rules" if native
                     else "exact_get_no_redirect_fetch_and_fulfill")
        observed = row.get("blocked_requests_observed")
        require(row.get("engine_version") == VERSIONS[engine]
                and row.get("document_transport") == transport
                and type(observed) is int and observed == (1 if native else 4), name)
        require(report[name] is True and row["actual_navigation"] is True
                and row["status"] == "passed" and row["engine"] == engine
                and row["fixture_requests"] == [["GET", p] for p in
                    ("/", "/frame", "/panel", "/actual-redirect")]
                and row["wrong_origin_requests"] == 0 and row["redirect_response_refused"] is True
                and row["required_refusals"] == 4 and row["production_qualified"] is False
                and row["os_network_confinement_qualified"] is False, name)
        if native:
            require(RUNNER == row.get("runner_sha256") == gates[name].get("runner_sha256_after")
                    == gates["native_webkit_build"].get("runner_sha256"), "runner changed")
    bench = load("report.json")
    expected = dict.fromkeys(CASES, "passed")
    expected.update(dict.fromkeys(("compiled-capability-first", "compiled-capability-replay",
                                   "actual-navigation-first"), "unavailable"))
    require(bench["gate_status"] == "UNKNOWN" and len(bench["attempts"]) == 7
            and {a["attempt_id"]: a["status"] for a in bench["attempts"]} == expected,
            "benchmark denominator")
    require(len(load("oracles.json")) == 4
            and {a["attempt_id"] for a in load("oracles.json")} == CASES, "observations")

    replay = evaluate(load("plan.json"), load("results.json"), load("oracles.json"),
                      evidence_root=root)
    require(replay == bench, "KlineBench replay differed")


if __name__ == "__main__":
    verify()
    print("Three fixture navigations retained. Benchmark UNKNOWN. Release unqualified.")
