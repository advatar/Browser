"""Verify the retained #277 fixture run. This cannot grant release approval."""
import hashlib
import json
from pathlib import Path

from klinebench.web_qualification import evaluate

ROOT = Path(__file__).parent / "evidence"
TESTS = {"boundaries": 47, "session_clock": 8, "browser_components": 14}
ENGINES = {"actual_navigation": "chromium", "actual_navigation_webkit": "webkit",
           "actual_navigation_native_webkit": "native-webkit"}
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
    for name in LOGS:
        gate = gates[name]
        path = name + ".log"
        require(gate["log"] == {"path": path, "sha256": "sha256:" + manifest[path]}
                and gate["exit_code"] == 0 and gate["tests_skipped"] == 0, name)
        if name in TESTS:
            require(gate["tests_run"] == TESTS[name], name)
    for name, engine in ENGINES.items():
        row = load(name + ".log")
        require(report[name] is True and row["actual_navigation"] is True
                and row["status"] == "passed" and row["engine"] == engine
                and row["fixture_requests"] == [["GET", p] for p in
                    ("/", "/frame", "/panel", "/actual-redirect")]
                and row["wrong_origin_requests"] == 0 and row["redirect_response_refused"] is True
                and row["required_refusals"] == 4 and row["production_qualified"] is False
                and row["os_network_confinement_qualified"] is False, name)
        if engine == "native-webkit":
            require(row["runner_sha256"] == gates[name]["runner_sha256_after"]
                    == gates["native_webkit_build"]["runner_sha256"], "runner changed")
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
