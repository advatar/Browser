"""Report a second authority profile separately from the MCP results."""

from pathlib import Path
import sys, json, re
from gate import load, sha


def results(root, revoked, code, restart_code):
    def read(p):
        return p.read_text(errors="replace") if p.is_file() else ""

    suite = read(root / "authority/tests.log")
    barrier = read(root / "barrier.log")

    def ran(text, name):
        return len(
            re.findall(re.escape(name) + r"\]' passed \(", text)
        ) == 1 and not re.search(r"\]' failed \(", text)

    trials = {}
    for name in ("control", "revoke"):
        base = root / "authority" / ("enrollment-" + name)
        target = base / "target/target.json"
        trials[name] = dict(
            mutations=load(target)["mutations"] if target.exists() else None,
            target_sha=sha(target) if target.exists() else None,
            held=(base / "held").is_file(),
            continued=(base / "continue").is_file(),
            denied=(base / "denied.json").is_file(),
            receipt=(base / "live-receipt.json").is_file(),
        )
    valid = all(
        type(r["mutations"]) is int
        and r["mutations"] == int(n == "control")
        and r["held"]
        and r["continued"]
        and r["denied"] == (n == "revoke")
        and r["receipt"] == (n == "control")
        for n, r in trials.items()
    )
    evidence = root / "authority/evidence.json"
    owner = load(evidence) if evidence.exists() else {}
    checks = dict(
        barriers=all(
            ran(barrier, n)
            for n in (
                "testMissingMarkerAbortsInsteadOfContinuing",
                "testMarkerRequiresRunningChildAndTimeRemaining",
            )
        ),
        signed_enrollment=ran(
            suite, "testSignedEnrollmentComposesThroughNativeDecideAndFinalAction"
        ),
        gap_restart=ran(suite, "testGapSurvivesOwnedDatabaseProcessRestart"),
        target_readback=valid,
        owner=owner.get("exitCode") == 0
        and code == 0
        and owner.get("worktreeClean") is True,
    )
    recovery = dict(
        process=restart_code == 0,
        gap=ran(read(revoked), "testGapSurvivesOwnedDatabaseProcessRestart"),
        tombstone=ran(read(revoked), "testGWECRevokedAfterDatabaseRestart"),
    )
    return dict(
        enrollment=dict(
            revisions=dict(
                Auctor="755bd033a999c82b24a7b8b60fbeab05c31d4368",
                Decide="6ec10c01d04d735d5c7911853f7d8048a76b1959",
                Action="e743d949a44ca187ce4a610fbe670449d6c162cf",
            ),
            artifacts=owner.get("artifacts"),
            exit=code,
            checks=checks,
            targets=trials,
            verdict="PASS" if all(checks.values()) else "NOT QUALIFIED",
        ),
        restart=dict(
            Auctor="9e1b53c40247daeac06a3aa94e1d817b6a913a2a",
            checks=recovery,
            verdict="PASS" if all(recovery.values()) else "NOT QUALIFIED",
        ),
        logs={
            name: sha(p)
            for name, p in [
                ("restart", revoked),
                ("barriers", root / "barrier.log"),
                ("enrollment", root / "authority/tests.log"),
            ]
            if p.is_file()
        },
        release_eligible=False,
    )


if __name__ == "__main__":
    print(
        json.dumps(
            results(
                Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
            ),
            indent=2,
        )
    )
