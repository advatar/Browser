"""Abandon two independent owned sessions before submission. No provider or issuer."""

import json, subprocess, sys, tempfile, time, threading
from pathlib import Path
from drain import cleanup
from gate import load, sha


def test(binary):
    rows = []
    for i in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d = root / "feed-mcp_control"
            d.mkdir(mode=0o700)
            (d / "mcp-credential.json").write_text(
                json.dumps({"bearer": "inert-fixture"})
            )
            env = dict(
                CURRENT_AUTHORITY_WORKDIR=str(d),
                CURRENT_FEED_CASE="mcp_control",
                CURRENT_AUTHORITY_PHASE="receiver",
                GWEC_MCP_SESSION="1",
            )
            p = subprocess.Popen(
                [
                    binary,
                    "--ignored",
                    "--exact",
                    "installed_feed_host_real_target",
                    "--nocapture",
                    "--test-threads=1",
                ],
                env=env,
                stdout=subprocess.DEVNULL,
            )
            waiter = threading.Thread(target=p.wait)
            waiter.start()
            try:
                deadline = time.monotonic() + 15
                while not (d / "receiver-ready.json").exists():
                    if p.poll() is not None or time.monotonic() > deadline:
                        raise RuntimeError("receiver unavailable")
                    time.sleep(0.02)
                (d / "stop-observer").touch()
                time.sleep(0.2)
                live = load(d / "receiver-observations.json")
                if (
                    p.poll() is not None
                    or live["receiverPid"] != p.pid
                    or live["requests"] != 0
                ):
                    raise RuntimeError("bad baseline")
                result = cleanup(root)
                waiter.join(2)
                if p.returncode != 0 or result != {"observed": 1, "pending": 0}:
                    raise RuntimeError("drain")
                rows.append(
                    dict(
                        instance=live["receiverInstance"],
                        exit=p.returncode,
                        requests=live["requests"],
                        **result,
                    )
                )
            finally:
                if p.poll() is None:
                    p.terminate()
                waiter.join()
    if rows[0]["instance"] == rows[1]["instance"]:
        raise ValueError("reused receiver")
    return dict(binary=sha(binary), runs=rows)


if __name__ == "__main__":
    print(json.dumps(test(Path(sys.argv[1])), indent=2))
