# #276 — MCP initialize latency vs. Chromium cold start (Kline #348 cold-start timeout)

Local Apple M5 Max, macOS 27.2.1 arm64, non-root, no policy overrides, sandbox required. Python 3.13.7, Playwright 1.57.0, Chromium 143.0.7499.4 (chromium-1200), Apple Swift 6.4.2. 10 December 2026.

## Defect

Kline #348 recorded the first `initialize` of a session timing out after 45 s in the client's `getresponse()`. Later runs passed.

Root cause: on `initialize`, `mcp_https.Handler` calls `factory()` → `mcp_stdio.Server.__init__`, which runs a freshness `worker.compile(start)` synchronously in the single-threaded HTTPS handler. `FixtureWorker.observe()` started a **new Playwright driver and Chromium per fixture path**. `compile()` observes up to `MAX_FIXTURE_PATHS = 16` pages, and `replay()` = `compile()` + one more `observe()`. So the handshake latency was (paths × browser launch cost), and the cold launch cost is many times the warm one.

## Fix

`compile()`/`replay()` launch **one** sandboxed Chromium per call. Each observed page still gets a **fresh** `BrowserContext` with JS disabled, service workers blocked, downloads refused, offline mode on and every route aborted. Public `observe(path)`/`compile(start)` keep their signatures, so callers cannot inject a browser. The shared-engine helpers are private. Fixture request count and order are unchanged; the Kline harness's exact GET expectations still hold. MCP/HTTPS wire, authentication and session handling are untouched (`mcp_stdio.py` `1a3bde1b`, `mcp_https.py` `38507692` unchanged).

`gwec.py` blob: `aa4ef43e6f197039451d3d1010334ff058da74f0` → `f70489f94b99fe599bfe2e842ebaced68a28824d`.

## Evidence (`evidence/2026-12-10-m5max-pr276/`)

| Check | Baseline `58c955f` | Fix `fec6d40` |
|---|---|---|
| `test_browser_launch_budget` (actual Chromium, 16-path fixture) | **2 failures**: compile 16 drivers/16 launches; replay 17/17 (`baseline-58c955f-launch-budget-failing.log`) | 4/4 pass: 1 launch, 16 (compile) / 17 (replay) fresh isolated contexts; GET log unchanged |
| 16-path `initialize` through actual HTTPS receiver, 45 s client deadline, real Chromium + 3 s modeled cold-start delay (`diagnostics/init16.py`, `slow-chromium.sh`) | **client timeout after 45,004 ms**, matching the Kline symptom | **HTTP 200 in 6,548 ms** |
| Same, real Chromium, no delay | 11,227 ms | 3,341 ms |
| Repinned Kline Swift→TLS→Chromium harness, never-run Chromium copy per run, 3 alternating rounds (`diagnostics/kline-harness-cold-copy-*`) | 4/4 journeys pass; 32 launches/run; initialize 1,824–2,100 ms | 4/4 journeys pass; 10 launches/run; initialize 928–1,109 ms |
| First launch of a never-run Chromium copy vs. warm | 1,642–2,200 ms vs. ~260 ms | same (engine property) |

Full unit suite at `fec6d40`: 69 tests OK, 0 skipped (`full-suite.log`). Nine-gate qualifier at `fec6d40`: exit 0, 9/9 passed. `session_clock` ran 8/8, and `browser_components` ran 14 tests including the new launch-budget test (`qualification-run/`). The `test_gwec` TOCTOU test hook moved from `compile` to the `_compile` seam that `replay` now uses. It also asserts that the injected change actually ran, so it cannot pass vacuously.

## Not claimed

- The 3 s delay models a slow cold start; it is not a captured slow boot. The original 4 Dec cold failure was not re-observed naturally in this session.
- A single cold engine launch longer than the client deadline would still time out. That is a host problem, not a per-path multiplication.
- No installed Kline/Action authority, OS egress confinement or production qualification is claimed.
