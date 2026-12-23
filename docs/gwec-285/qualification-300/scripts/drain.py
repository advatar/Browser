"""Signal only owned fixture directories. Never signal a PID, even after timeout."""

import json, os, sys, time
from pathlib import Path
from gate import load


def cleanup(root, timeout=12):
    if not root.is_dir() or root.is_symlink():
        raise ValueError("missing or unsafe run")
    dirs = list(root.glob("feed-mcp_*"))
    for d in dirs:
        if d.is_symlink() or not d.is_dir():
            raise ValueError("unsafe case")
        marker = d / "stop-receiver"
        if marker.is_symlink():
            raise ValueError("unsafe stop marker")
        marker.touch(exist_ok=True)
    pending = set()
    for d in dirs:
        file = d / "receiver-observations.json"
        if not file.exists():
            if (d / "receiver-ready.json").exists() or (d / "receiver.log").exists():
                raise ValueError("receiver identity unavailable")
            continue
        if file.is_symlink():
            raise ValueError("unsafe observations")
        data = load(file)
        pid = data["receiverPid"]
        if type(pid) != int or pid <= 1:
            raise ValueError("invalid receiver identity")
        pending.add(pid)
    count = len(pending)
    end = time.monotonic() + timeout
    while pending:
        for pid in pending.copy():
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                pending.remove(pid)
        if not pending:
            break
        if time.monotonic() >= end:
            raise TimeoutError("receiver exit unverified")
        time.sleep(0.05)
    return dict(observed=count, pending=0)


if __name__ == "__main__":
    print(json.dumps(cleanup(Path(sys.argv[1]))))
