"""Retain separate, allowlisted evidence for additional owner-service trials."""

import json, re, sys
from pathlib import Path
from gate import load, sha
from partial import readback


def summarize(root):
    def code(p):
        return int(p.read_text()) if p.is_file() else None

    reviewed = root / "reviewed"
    data = {
        "action": "4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808",
        "checks": {p.stem: code(p) for p in reviewed.glob("*.exit")},
        "readback": readback(reviewed),
        "attempts": [],
        "cleanup": {
            p.stem: load(p) for p in reviewed.glob("*.cleanup") if p.stat().st_size
        },
        "authority_exit": code(root / "authority.exit"),
        "services": {},
    }
    if data["checks"].get("model") == 0:
        data["attempts"] = load(reviewed / "model")
    for folder in (reviewed / "positive", reviewed / "negative", root / "authority"):
        evidence = folder / "evidence.json"
        log = folder / "tests.log"
        if not log.is_file():
            continue
        text = log.read_text(errors="replace")
        output = {"log_digest": sha(log), "cases": {}}
        if evidence.is_file():
            record = load(evidence)
            output.update(
                {
                    k: record.get(k)
                    for k in (
                        "exitCode",
                        "artifacts",
                        "commit",
                        "worktreeClean",
                        "seconds",
                        "surrealdb",
                        "buildConfiguration",
                    )
                }
            )
        for case in (
            "testGapSurvivesOwnedDatabaseProcessRestart",
            "testSignedEnrollmentComposesThroughNativeDecideAndFinalAction",
        ):
            output["cases"][case] = re.findall(
                re.escape(case) + r"\]' (passed|failed|skipped) \(", text
            )
        output["summaries"] = re.findall(r"Executed 35 tests, with [^\n]+", text)[:1]
        data["services"][folder.name] = output
    return data


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
