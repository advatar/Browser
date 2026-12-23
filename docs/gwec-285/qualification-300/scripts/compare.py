"""Compare complete reports without dropping differing commitments or failure modes."""

from pathlib import Path
import json, sys, subprocess
from gate import load, sha


def differences(a, b, path=""):
    if type(a) is type(b) is dict:
        for k in sorted(a.keys() | b.keys()):
            if k not in a or k not in b:
                yield [
                    path + "/" + k,
                    "missing first" if k not in a else "missing second",
                ]
            else:
                yield from differences(a[k], b[k], path + "/" + k)
    elif type(a) is type(b) is list:
        if len(a) != len(b):
            yield [path + "/length", len(a), len(b)]
        for i, (l, r) in enumerate(zip(a, b)):
            yield from differences(l, r, path + "/" + str(i))
    elif type(a) != type(b) or a != b:
        yield [path, a, b]


def compare(a, b):
    for folder in (a, b):
        subprocess.run(
            [sys.executable, "-B", Path(__file__).with_name("validate.py"), folder],
            check=True,
            stdout=sys.stderr,
        )
    first, second = [load(root / "qualification.json") for root in (a, b)]
    if first["run_id"] == second["run_id"]:
        raise ValueError("same run")
    files = [
        "qualification.json",
        "results/observations.json",
        "results/correction.json",
        "results/owner-supplement.json",
        "EFFECT-RELEASE-GATE.json",
        "evidence/effect/manifest.json",
        "results/metrics.json",
    ]
    return dict(
        same_machine=True,
        external_reproduction=False,
        revisions_equal=first["repositories"] == second["repositories"]
        and first["corrected_action"] == second["corrected_action"],
        differences={
            f: list(differences(load(a / f), load(b / f)))
            if (a / f).exists() and (b / f).exists()
            else ["incomplete"]
            for f in files
        },
        sources=[
            [sha(x / "qualification.json"), load(x / "qualification.json")["run_id"]]
            for x in (a, b)
        ],
    )


if __name__ == "__main__":
    print(json.dumps(compare(*map(Path, sys.argv[1:])), indent=2))
