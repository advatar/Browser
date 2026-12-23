"""Cross-check scoped claims against retained evidence. No remote custody claim."""

from gate import load, sha
from coverage import rows
from model import evidence_by_requirement


def require(value, message):
    if not value:
        raise ValueError(message)


def check(path, m):
    obs = load(path / "results/observations.json")
    checks = obs["checks"]
    mandatory = m["mandatory_checks"]
    require(
        len(mandatory) == len(checks)
        and {c["check"]: c["exit"] for c in mandatory} == checks,
        "missing or changed check",
    )
    for c in mandatory:
        require(c["exit"] is None or type(c["exit"]) is int, "non-integer exit")
        require((c["exit"] == 0) == (c["verdict"] == "PASS"), "exit verdict")
    require(
        m["independent_observations"]
        == obs.get("positive", []) + obs.get("negative", []),
        "observations",
    )
    require(m["installed_artifacts"] == obs["installed"][1:3], "installation")
    if any("sample" in item for item in obs["installed"]):
        release, exe = m["installed_artifacts"]
        manifest = release["manifest"]
        require(
            manifest["source_commit_sha"] == m["repositories"]["Kline"]
            and manifest["profile"] == "normal"
            and exe["same"] is True
            and exe["path"].endswith("/" + manifest["release_id"] + "/kline-host"),
            "installed identity",
        )
    observed = evidence_by_requirement(obs)
    if "positive" in obs:
        positive = obs["positive"]
        require(
            len(positive) == 5
            and all(
                r["outcome"] == "CONFIRMED"
                and r["processed"] == 1
                and r["receipt"] == "UNKNOWN"
                and r["evidence"]
                for r in positive
            ),
            "confirmed trace",
        )
        for k in ("event", "attempt", "authorization_digest", "effect_digest"):
            require(len({r[k] for r in positive}) == 5, "nonunique " + k)
    expected = rows(m["repositories"], checks, observed, obs["installed"])
    require(m["requirements"] == expected, "unsupported requirement claim")
    for r, s in zip(expected[:42], m["scenarios"], strict=True):
        require(all(s[k] == v for k, v in r.items()), "scenario mismatch")
    coverage = dict(
        identified=len(expected),
        exercised=sum(x["observed"] is not None for x in expected),
        independently_verified=sum(x["independent"] for x in expected),
        installed=sum(x["scope"] == "installed" for x in expected),
        integrated=0,
        partial_composition=sum(x["scope"] == "composition" for x in expected),
        formal=sum(x["scope"] == "formal" for x in expected),
        blocked=sum(x["verdict"] == "BLOCKED" for x in expected),
        insufficient=sum(x["verdict"] != "PASS" for x in expected),
    )
    require(m["coverage"] == coverage, "coverage totals")
    require(
        all(v != "PASS" for k, v in m["component_verdicts"].items() if k != "F"),
        "unsupported release claim",
    )
    require(
        (m["component_verdicts"]["F"] == "PASS") == (checks["gate"] == 0), "gate label"
    )
    required = {
        "requirements.json",
        "results/observations.json",
        "EFFECT-RELEASE-GATE.json",
        "evidence/effect.log",
    }
    if "corrected_action" in m:
        required.update(("results/correction.json", "results/owner-supplement.json"))
        supplement = load(path / "results/owner-supplement.json")
        require(
            supplement["action"] == m["corrected_action"]
            and supplement["authority_exit"] == checks["authority"],
            "owner supplement mismatch",
        )
        evidence = load(path / "results/correction.json")
        require(
            evidence["revision"] == m["corrected_action"]
            and evidence["suites"] == m["additional_checks"]["corrected"],
            "correction attribution",
        )
    require(required <= set(m["evidence"]), "missing evidence digest")
    for item in m["evidence"]:
        require(
            (path / item).resolve().is_relative_to(path.resolve()), "outside package"
        )
        require(sha(path / item) == m["evidence"][item], "changed evidence")
