"""Timing trace around the unmodified Kline harness and Browser modules (diagnostic only)."""
import sys, time, json, runpy, threading
harness, worker_dir = sys.argv[1], sys.argv[2]
sys.argv = [harness] + sys.argv[3:]
sys.path.insert(0, worker_dir)
import gwec, mcp_stdio
T0 = time.monotonic(); events = []
def rec(name, t0, t1): events.append({"event": name, "thread": threading.current_thread().name, "start_s": round(t0 - T0, 3), "ms": round((t1 - t0) * 1000)})
orig_launch_ctx = gwec.sync_playwright
def timed_sp():
    t0 = time.monotonic(); cm = orig_launch_ctx()
    class W:
        def __enter__(s):
            p = cm.__enter__(); rec("playwright_driver_start", t0, time.monotonic())
            orig = p.chromium.launch
            def launch(*a, **k):
                t1 = time.monotonic(); b = orig(*a, **k); rec("chromium_launch", t1, time.monotonic()); return b
            p.chromium.launch = launch
            return p
        def __exit__(s, *e): t1 = time.monotonic(); r = cm.__exit__(*e); rec("playwright_shutdown", t1, time.monotonic()); return r
    return W()
gwec.sync_playwright = timed_sp
for meth in ("compile", "replay"):
    f = getattr(gwec.FixtureWorker, meth)
    def wrap(self, *a, _f=f, _m=meth):
        t0 = time.monotonic()
        try: return _f(self, *a)
        finally: rec("worker." + _m, t0, time.monotonic())
    setattr(gwec.FixtureWorker, meth, wrap)
oi = mcp_stdio.Server.__init__
def si(self, *a, **k):
    t0 = time.monotonic()
    try: return oi(self, *a, **k)
    finally: rec("Server.__init__(freshness compile)", t0, time.monotonic())
mcp_stdio.Server.__init__ = si
mod = {}
def patch_exchange(g):
    ex = g["exchange"]
    def timed(command, *a):
        t0 = time.monotonic()
        try: return ex(command, *a)
        finally: rec("exchange " + json.loads(__import__("base64").b64decode(command["body"]) or b"{}").get("method", command["method"]) if command["body"] else "exchange DELETE", t0, time.monotonic())
    g["exchange"] = timed
import importlib.util
spec = importlib.util.spec_from_file_location("harness", harness); h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
patch_exchange(h.__dict__)
try:
    h.main(); status = "passed"
except BaseException as e:
    status = f"failed: {type(e).__name__}: {e}"
finally:
    print("TRACE " + json.dumps({"status": status, "events": events}), flush=True)
