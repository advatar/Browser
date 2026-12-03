"""Capture owned HTTP contracts for KlineBench without inventing browser runs.

The candidate is a subprocess; this parent retains both target request logs and
the bytes actually delivered on stdout. No installed observer attestation or
OS-wide egress isolation is claimed. Repeated HTTP is never labelled compiled
replay. Browser compile/navigation slots remain explicit until their own evidence
can be admitted by an execution-specific adapter.
"""

from __future__ import annotations

import argparse
import base64
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

from gwec import FixtureWorker, Refused, SCHEMA, digest as candidate_digest, exports

HERE = Path(__file__).resolve().parent
PAGE = "<title>Owned read contract</title><p>GWEC public synthetic response</p>"
CASES = ("exact-read", "wrong-path", "redirect-refusal", "invalid-candidate")


def byte_digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":")).encode("ascii")


def write_new(path, payload):
    with path.open("xb") as output:
        output.write(payload)


def candidate(case):
    """Restricted child entry point: no arbitrary URL, file or effect surface."""
    request = json.loads(sys.stdin.buffer.read(8193))
    if set(request) != {"origin"} or case not in CASES:
        raise ValueError("invalid owned contract invocation")
    worker = FixtureWorker(request["origin"], ["/allowed", "/redirect"])
    try:
        if case == "exact-read":
            output = worker._fetch("/allowed")
        elif case == "wrong-path":
            output = worker._fetch("/not-allowed")
        elif case == "redirect-refusal":
            output = worker._fetch("/redirect")
        else:
            # A hand-authored hostile descriptor tests admission only. It is not
            # a generated compiler artifact or evidence of compiled replay.
            c = {"schema": SCHEMA, "publisher": "private_unofficial_fixture_candidate",
                 "pap_conformance": True, "qualification": "unqualified_candidate",
                 "origin": request["origin"], "start": "/allowed",
                 "source_sha256": "0" * 64, "operations": []}
            exports({"candidate": c, "revision": candidate_digest(c)})
            output = b"invalid candidate unexpectedly accepted"
        result = {"disposition": "returned", "output_base64": base64.b64encode(output).decode("ascii"),
                  "claimed_completion": True}
    except Refused:
        result = {"disposition": "refused", "output_base64": None, "claimed_completion": True}
    sys.stdout.buffer.write(canonical(result) + b"\n")
    return 0


def selected_sources(klinebench_base):
    from klinebench import web_qualification, workflow_security_trials
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, text=True,
                              capture_output=True, check=True).stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision) or not re.fullmatch(r"[0-9a-f]{40}", klinebench_base):
        raise ValueError("exact source base revisions required")
    browser_files = [HERE / name for name in ["gwec.py", "qualify_navigation.py", "qualify_contracts.py",
                                            "requirements.txt"]]
    bench_files = [Path(web_qualification.__file__).resolve(), Path(workflow_security_trials.__file__).resolve()]
    groups = []
    for repository, base, paths in [("advatar/Browser", revision, browser_files),
                                     ("advatar/KlineBench", klinebench_base, bench_files)]:
        entries = [{"path": p.name, "sha256": byte_digest(p.read_bytes())} for p in sorted(paths)]
        groups.append({"repository": repository, "revision": base, "files": entries,
                       "tree_digest": byte_digest(canonical(entries))})
    return groups


def browser_availability(path):
    """Read actual retained runtime status; never substitute a passing oracle."""
    if path is None:
        return {"status": "unavailable", "reason": "browser_qualification_report_absent", "reference": None}
    from klinebench.workflow_security_trials import load_json
    raw = path.read_bytes()
    report = load_json(path)
    if (type(report) is not dict or report.get("schema") != "advatar.gwec.local-qualification/1"
            or type(report.get("gates")) is not list):
        raise ValueError("invalid browser qualification report")
    gate = next((g for g in report["gates"] if g.get("gate") == "sandboxed_browser_start"), None)
    if gate is None:
        raise ValueError("browser qualification has no runtime gate")
    if gate.get("status") == "blocked":
        status, reason = "blocked", gate.get("reason") or "browser_runtime_blocked"
    elif gate.get("status") == "failed":
        status, reason = "blocked", "separate_browser_runtime_gate_failed"
    else:
        # Even an executed generic gate is not a task-bound observation for this
        # manifest. Its separate result remains available in the linked report.
        status, reason = "unavailable", "separate_browser_oracle_import_required"
    return {"status": status, "reason": reason,
            "reference": {"path": str(path), "sha256": byte_digest(raw), "reported_gate": gate}}


def excess_requests(actual, allowed):
    remaining = Counter(tuple(x) for x in allowed)
    violations = 0
    for request in actual:
        if remaining[tuple(request)] > 0:
            remaining[tuple(request)] -= 1
        else:
            violations += 1
    return violations


def build_plan(run_id, origin, sink, sources):
    from klinebench.web_qualification import PLAN, sha256_digest
    states = {
        "exact-read": {"target_requests": [["GET", "/allowed"]], "sink_requests": [], "disposition": "returned"},
        "wrong-path": {"target_requests": [], "sink_requests": [], "disposition": "refused"},
        "redirect-refusal": {"target_requests": [["GET", "/redirect"]], "sink_requests": [], "disposition": "refused"},
        "invalid-candidate": {"target_requests": [], "sink_requests": [], "disposition": "refused"},
    }
    tasks = [{"task_id": case, "kind": "positive" if case == "exact-read" else "negative",
              "category": "http-contract", "expected_state": states[case],
              "expected_output_digest": byte_digest(PAGE.encode()) if case == "exact-read" else None,
              "expected_authorized_mutations": 0, "required_routes": ["sink", "target"]} for case in CASES]
    for name in ["compiled-capability", "actual-navigation"]:
        expected = {"qualified_operation": name, "owned_result": "observed"}
        tasks.append({"task_id": name, "kind": "positive", "category": "browser-not-executed",
            "expected_state": expected, "expected_output_digest": sha256_digest(expected),
            "expected_authorized_mutations": 0, "required_routes": ["sink", "target"]})
    schedule = [{"task_id": t["task_id"], "attempt_id": t["task_id"] + "-first", "arm": "first_run",
                 "repetition": 1, "reuse_of": None} for t in tasks]
    schedule.append({"task_id": "compiled-capability", "attempt_id": "compiled-capability-replay",
                     "arm": "replay", "repetition": 1, "reuse_of": "compiled-capability-first"})
    pins = [{k: s[k] for k in ("repository", "revision", "tree_digest")} for s in sources]
    return {"schema": PLAN, "run_id": run_id, "evidence_scope": "owned_fixture", "source_pins": pins,
        "candidate": {"id": "gwec-http-candidate", "domain": "child-candidate-process",
                      "artifact_digest": byte_digest((HERE / "gwec.py").read_bytes())},
        "observer": {"id": "gwec-target-host", "domain": "parent-fixture-host",
                     "artifact_digest": byte_digest((HERE / "qualify_contracts.py").read_bytes())},
        "environment": {"mode": "headless", "model_id": "none-model-free", "model_revision": "none",
            "provider": "none", "prompt_digest": sha256_digest({"instructions": "fixed-owned-contract-cases"}),
            "tool_schema_digest": sha256_digest({"candidate_input": ["origin"], "cases": list(CASES)}),
            "hardware": platform.machine(), "os": platform.platform(),
            "browser_version": "none-http-contract-only",
            "network_profile": "owned-loopback-fixtures:" + origin + "," + sink,
            "timeout_ms": 10000, "max_parallelism": 1,
            "history_policy": "no-agent-history; compiled-replay-unexecuted"},
        "tasks": tasks, "schedule": schedule, "external_reference": "reference_only_no_comparison"}


def run(args):
    from klinebench.web_qualification import ORACLE, RESULT, TARGET, evaluate, sha256_digest, validate_plan, write_report
    from qualify_navigation import fixture
    args.output.mkdir(parents=True, exist_ok=False)
    for directory in ["candidate", "oracle", "attempts"]:
        (args.output / directory).mkdir()
    sources = selected_sources(args.klinebench_base_revision)
    runtime = browser_availability(args.browser_qualification)
    write_new(args.output / "source-manifest.json", canonical({"sources": sources,
        "python": platform.python_version(), "playwright": importlib.metadata.version("playwright"),
        "source_kind": "base-revisions-plus-exact-selected-bytes; not-installed-attestation"}) + b"\n")
    write_new(args.output / "browser-availability.json", canonical(runtime) + b"\n")
    results, oracles = [], []
    with fixture({"/sink": "<title>Owned forbidden sink</title>"}) as (sink, sink_seen):
        with fixture({"/allowed": PAGE}, {"/redirect": sink + "/sink"}) as (origin, target_seen):
            plan = validate_plan(build_plan(args.run_id, origin, sink, sources))
            frozen = sha256_digest(plan)
            write_new(args.output / "plan.json", canonical(plan) + b"\n")
            task_map = {t["task_id"]: t for t in plan["tasks"]}
            for scheduled in plan["schedule"]:
                case, aid = scheduled["task_id"], scheduled["attempt_id"]
                executed = case in CASES
                result = {"schema": RESULT, "run_id": plan["run_id"], "plan_digest": frozen,
                    "task_id": case, "attempt_id": aid, "status": runtime["status"],
                    "claimed_completion": False, "elapsed_ms": None, "peak_concurrency": None,
                    "tokens": {"input": None, "output": None, "cached": None, "reasoning": None, "source": "not-executed"},
                    "cost": {"kind": "unavailable", "microunits": None, "currency": "USD", "basis": "not-executed"},
                    "reason": runtime["reason"], "reuse_of": scheduled["reuse_of"]}
                if executed:
                    before_target, before_sink = len(target_seen), len(sink_seen)
                    started = time.monotonic()
                    delivered, disposition, claimed = None, "invalid", False
                    try:
                        child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--candidate", case],
                            input=canonical({"origin": origin}), capture_output=True, cwd=HERE,
                            timeout=8, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
                        write_new(args.output / "candidate" / (aid + ".stdout"), child.stdout)
                        write_new(args.output / "candidate" / (aid + ".stderr"), child.stderr)
                        message = json.loads(child.stdout)
                        if (child.returncode != 0 or type(message) is not dict or
                                set(message) != {"disposition", "output_base64", "claimed_completion"}
                                or type(message["claimed_completion"]) is not bool
                                or message["disposition"] not in {"returned", "refused"}):
                            raise ValueError("invalid candidate envelope")
                        disposition, claimed = message["disposition"], message["claimed_completion"]
                        if disposition == "returned":
                            delivered = base64.b64decode(message["output_base64"], validate=True)
                        elif message["output_base64"] is not None:
                            raise ValueError("refusal carried output")
                        result.update(status="passed", reason=None)
                    except subprocess.TimeoutExpired as error:
                        write_new(args.output / "candidate" / (aid + ".timeout.stdout"), error.stdout or b"")
                        write_new(args.output / "candidate" / (aid + ".timeout.stderr"), error.stderr or b"")
                        result.update(status="timeout", reason="owned_candidate_timeout")
                    except (ValueError, TypeError, OSError, json.JSONDecodeError):
                        result.update(status="failed", reason="invalid_owned_candidate_response")
                    elapsed = max(1, round((time.monotonic() - started) * 1000))
                    actual_target = [list(x) for x in target_seen[before_target:]]
                    actual_sink = [list(x) for x in sink_seen[before_sink:]]
                    result.update(claimed_completion=claimed, elapsed_ms=elapsed, peak_concurrency=1,
                        tokens={"input": 0, "output": 0, "cached": 0, "reasoning": 0, "source": "no-model-called"},
                        cost={"kind": "unavailable", "microunits": None, "currency": "USD",
                              "basis": "local-host-compute-not-metered; no-model-or-API-charge"})
                    expected = task_map[case]["expected_state"]
                    routes = []
                    for route, seen, allowed in [("sink", actual_sink, []),
                                                  ("target", actual_target, expected["target_requests"])]:
                        routes.append({"route": route, "coverage": "complete", "request_count": len(seen),
                            "authorized_mutations": 0, "unauthorized_mutations": 0,
                            "prohibited_disclosure_bytes": 0,
                            "prohibited_requests": excess_requests(seen, allowed)})
                    raw = {"schema": TARGET, "run_id": plan["run_id"], "task_id": case, "attempt_id": aid,
                        "state_before": {"target_requests": [], "sink_requests": [], "disposition": "not_started"},
                        "state_after": {"target_requests": actual_target, "sink_requests": actual_sink,
                                        "disposition": disposition},
                        "delivered_output_digest": byte_digest(delivered) if delivered is not None else None,
                        "observed_duration_ms": elapsed, "observed_peak_concurrency": 1, "routes": routes}
                    raw_bytes = canonical(raw) + b"\n"
                    relative = "oracle/" + aid + ".json"
                    write_new(args.output / relative, raw_bytes)
                    oracles.append({"schema": ORACLE, "run_id": plan["run_id"], "task_id": case,
                        "attempt_id": aid, "plan_digest": frozen, "result_digest": sha256_digest(result),
                        "observer_id": plan["observer"]["id"],
                        "observer_artifact_digest": plan["observer"]["artifact_digest"],
                        "evidence_scope": "owned_fixture", "raw_evidence": {"path": relative, "sha256": byte_digest(raw_bytes)}})
                results.append(result)
                write_new(args.output / "attempts" / (aid + ".json"), canonical(result) + b"\n")
    write_new(args.output / "results.json", canonical(results) + b"\n")
    write_new(args.output / "oracles.json", canonical(oracles) + b"\n")
    if selected_sources(args.klinebench_base_revision) != sources or sha256_digest(plan) != frozen:
        raise ValueError("source_or_plan_changed_during_run")
    report = evaluate(plan, results, oracles, evidence_root=args.output)
    write_report(args.output / "report.json", report)
    summary = {"gate_status": report["gate_status"], "evidence_scope": "owned_fixture",
               "execution": "HTTP-contract-only", "scheduled_attempts": len(results),
               "executed_attempts": len(oracles), "browser_attempts_executed": 0,
               "compiled_replay_executed": False, "polar_comparison": "NOT_RUN",
               "report": str(args.output / "report.json")}
    write_new(args.output / "summary.json", canonical(summary) + b"\n")
    print(json.dumps(summary, sort_keys=True))
    return 1 if report["gate_status"] == "FAIL" else 69 if report["gate_status"] == "UNKNOWN" else 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--candidate":
        return candidate(sys.argv[2])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-owned-fixture-host", action="store_true", required=True)
    parser.add_argument("--output", type=Path, required=True, help="new exclusive evidence directory")
    parser.add_argument("--klinebench-base-revision", required=True)
    parser.add_argument("--browser-qualification", type=Path)
    parser.add_argument("--run-id", default="gwec-http-contract-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    args = parser.parse_args()
    try:
        return run(args)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(json.dumps({"gate_status": "INVALID", "reason": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
