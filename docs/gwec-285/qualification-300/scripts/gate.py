"""Frozen conformance gate for Browser #300. Local execution receipt, no remote trust claim."""

import copy, hashlib, json, sys, re
from pathlib import Path as P


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def load(p):
    return json.loads(p.read_bytes(), object_pairs_hook=unique)


pin = load(P(__file__).with_name("pin.json"))


def sha(p):
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()


def collect(folder, log, code):
    m = load(folder / "manifest.json")
    text = log.read_text()
    steps = [s for s in text.splitlines() if s.startswith("==")]
    sections = re.split(r"^== [^\n]*\n", text, flags=re.M)[1:]

    def summaries(index, pattern):
        return re.findall(pattern, sections[index], re.M)

    complete = (
        steps == pin["steps"]
        and len(sections) == len(steps)
        and len(summaries(0, r"^Ran 90 tests in [\d.]+s$")) == 1
        and summaries(0, r"^OK$") == ["OK"]
        and all(
            len(
                summaries(
                    i,
                    r"^[ \t]*Executed 19 tests, with 0 failures \(0 unexpected\) in .* seconds$",
                )
            )
            == 3
            for i in (7, 8)
        )
        and summaries(
            10,
            r"^test result: ok\. (\d+) passed; 0 failed; 0 ignored; 0 measured; 0 filtered out;",
        )
        == ["8", "4", "0", "4", "0"]
        and not re.search(
            r"\b[1-9]\d* (ignored|skipped|failed|failures)|^FAIL|^ERROR|skipped=|^test result: FAILED",
            text,
            re.M,
        )
        and "(216 results)" in sections[15]
        and "(28 results)" in sections[16]
        and "562 core and 60 agent-lifecycle" in sections[16]
        and sections[17].splitlines()
        == [
            f"{tool} 6 6604c7ec918759206b18648c101b7a7bf34711efa4c9861ad54430f8d6bb257d"
            for tool in (
                "python/tools/emit.py",
                "swift/.build/debug/se-emit",
                "rust/target/debug/se-emit",
            )
        ]
    )
    return dict(
        schema=m["schema"],
        revision=m["sourceRevision"],
        exit=code,
        logDigest=sha(log),
        manifestDigest=sha(folder / "manifest.json"),
        references=["evidence/effect.log", "evidence/effect/manifest.json"],
        mandatory=[
            dict(
                name=s,
                executed=s in steps,
                outcome="PASS" if complete and code == 0 else "INDETERMINATE",
            )
            for s in pin["steps"]
        ],
        optional=[],
    )


def verify(r, folder, log):
    m = load(folder / "manifest.json")
    if type(r["exit"]) != int or r["exit"] != 0 or r != collect(folder, log, 0):
        return False
    if any(c["executed"] is not True or c["outcome"] != "PASS" for c in r["mandatory"]):
        return False
    if any(m[k] != pin[k] for k in ("sourceRevision", "schema", "corpora")):
        return False
    if not m.get("platform") or not m.get("limits"):
        return False
    tools = m.get("toolchains")
    if not isinstance(tools, dict) or not all(
        isinstance(tools.get(k), str) and tools[k].strip()
        for k in ("swift", "python", "rust", "cargo")
    ):
        return False
    if not (
        tools["rust"].startswith("rustc 1.99.1 ")
        and tools["cargo"].startswith("cargo 1.99.1 ")
        and tools["python"].startswith("3.12.")
    ):
        return False
    for name, c in pin["corpora"].items():
        for f, d in [
            ("vectors", c["fixtureDigest"]),
            ("expected", c["expectedDigest"]),
        ] + [(l, c["expectedDigest"]) for l in ("python", "swift", "rust")]:
            if sha(folder / name / (f + ".json")) != d:
                return False
    return True


def evaluate(folder, log, code, out):
    try:
        r = collect(folder, log, code)
        ok = verify(r, folder, log)
        if not ok:
            for check in r["mandatory"]:
                check["outcome"] = "INDETERMINATE" if check["executed"] else "BLOCKED"
        controls = {"complete": ok}
        for key, v in [
            ("incomplete", None),
            ("failed", "FAIL"),
            ("never", "SKIPPED"),
            ("dependency", "BLOCKED"),
            ("revision", "0" * 40),
            ("schema", "future"),
            ("unknown", "INDETERMINATE"),
        ]:
            x = copy.deepcopy(r)
            if key == "incomplete":
                x["mandatory"].pop()
            elif key in ("schema", "revision"):
                x[key] = v
            elif key == "never":
                x["mandatory"][0]["executed"] = False
            else:
                x["mandatory"][0]["outcome"] = v
            controls[key] = not verify(x, folder, log)
        ok = ok and all(controls.values())
        r.update(controls=controls)
    except (ValueError, TypeError, OSError, KeyError) as e:
        ok = False
        steps = (
            [
                s
                for s in log.read_text(errors="replace").splitlines()
                if s.startswith("==")
            ]
            if log.is_file()
            else []
        )
        r = dict(
            error=type(e).__name__,
            exit=code,
            revision=pin["sourceRevision"],
            optional=[],
            mandatory=[
                dict(
                    name=s,
                    executed=s in steps,
                    outcome="INDETERMINATE" if s in steps else "BLOCKED",
                )
                for s in pin["steps"]
            ],
        )
    r["local_conformance"] = "PASS" if ok else "NOT QUALIFIED"
    r["release_eligible"] = False
    out.with_suffix(".json").write_text(json.dumps(r, indent=2))
    out.with_suffix(".md").write_text(
        "# Local Effect gate · "
        + r["local_conformance"]
        + "\n\n"
        + pin["sourceRevision"]
        + "\n\n"
        + "\n".join("- " + x["name"][3:] + " — " + x["outcome"] for x in r["mandatory"])
        + "\n\nEvidence in evidence/effect and evidence/effect.log. No optional checks. Programme release excluded.\n"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(evaluate(P(sys.argv[1]), P(sys.argv[2]), int(sys.argv[3]), P(sys.argv[4])))
