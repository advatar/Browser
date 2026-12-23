"""Preserve allowlisted receiver observations even if the owner suite stops."""

from pathlib import Path
import sys, json
from gate import load, sha


def readback(root):
    results = []
    for group in ("positive", "negative", "faults"):
        for d in sorted((root / group).glob("feed-mcp_*")):
            row = {"group": group, "case": d.name, "hashes": {}}
            for name in ("report-release", "report-retry", "receiver-observations"):
                p = d / (name + ".json")
                if not p.is_file():
                    continue
                try:
                    row["hashes"][name] = sha(p)
                    data = load(p)
                    if name == "receiver-observations":
                        row["direct"] = dict(
                            requests=data["requests"],
                            processed=sum(
                                c["processed"] is True for c in data["connections"]
                            ),
                            application_bytes=sum(
                                c["application_bytes"] for c in data["connections"]
                            ),
                        )
                    else:
                        row[name] = dict(
                            before=data["receiverRequestsBefore"],
                            after=data["receiverRequestsAfter"],
                            refusal=data["refusal"],
                            states=[r["state"] for r in data["journal"]],
                        )
                except (KeyError, TypeError, ValueError, OSError):
                    row[name] = "INDETERMINATE"
            results.append(row)
    return results


if __name__ == "__main__":
    print(json.dumps(readback(Path(sys.argv[1])), indent=2))
