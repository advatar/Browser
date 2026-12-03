# Local evidence — GWEC fixture and qualification hardening

## Current source, 3 December 2026

Work under [Browser #231](https://github.com/advatar/Browser/issues/231) extends the exact [#230](https://github.com/advatar/Browser/pull/230) base `b65a45cdce5ec91fe7f26254e62a04311e12ef2f`. Current execution records are retained in [evidence/2026-12-03](evidence/2026-12-03/). The tests and owned HTTP contracts establish their declared fixture scope only. They do not establish a sandboxed Chromium run, installed Kline lifecycle, consequential release, production confinement or a Polar comparison.

The current host is non-root with Python 3.12.16. Initial exploration used preinstalled Playwright 1.62.0; the final retained run uses the repository-pinned **Playwright 1.57.0** in an isolated environment. Its Chromium launcher is present but its engine binary is missing. The normal pinned Playwright browser installer tried its standard download endpoints and failed with HTTP 403/400. No managed policy or sandbox setting was changed. Historical results below remain tied to their older source and toolchain.

| Gate | Current observed result | Retained evidence |
| --- | --- | --- |
| Boundary, route policy and report validation | **17 passed, zero failures/skips**; independently rerun with the pinned dependency | [boundaries.log](evidence/2026-12-03/browser-final/boundaries.log) |
| Sandboxed Chromium startup | **Blocked: browser_executable_unavailable** | [qualification.json](evidence/2026-12-03/browser-final/qualification.json) |
| Browser compiler/MCP components | **0 executed**, blocked by engine availability | Same qualification report |
| Actual document/iframe/history/redirect navigation | **0 executed**, blocked by engine availability | Same qualification report |
| Source consistency | Identical manifests before/after execution | [initial manifest](evidence/2026-12-03/browser-final/source-manifest.json), [final manifest](evidence/2026-12-03/browser-final/source-manifest-after.json) |
| Owned HTTP contracts | **4 observed successes / 7 scheduled**; 3 blocked; overall **UNKNOWN**, exit 69 | [report.json](evidence/2026-12-03/contracts-final/report.json) |
| KlineBench reporting/shared oracle regression | **158 passed, zero failures/errors/skips**, including 40 new cases | [JUnit](evidence/2026-12-03/klinebench-tests.xml), [KlineBench #90](https://github.com/advatar/KlineBench/pull/90) |

The four executed adapter cases are an exact read and three expected refusals: wrong path, a real redirect to an independent sink and a malformed capability candidate. The frozen [plan](evidence/2026-12-03/contracts-final/plan.json), [candidate records](evidence/2026-12-03/contracts-final/results.json), [oracle envelopes](evidence/2026-12-03/contracts-final/oracles.json), raw target observations and delivered bytes are retained. The parent observed two allowed GETs and zero sink requests. No prohibited request, mutation or disclosure was observed in the four executed cases; unexecuted coverage remains unknown.

The adapter reports independent HTTP-contract latency of **p50 118 ms / p95 129 ms**, observed peak concurrency **1**, no model calls, unavailable host-compute cost for all seven planned attempts, and **zero eligible compiled-replay pairs**. These timings are not browser task or Polar measurements. The compiler/navigation/replay slots have no fabricated oracle. All reports preserve `release_qualification: NOT_ESTABLISHED` and `polar_comparison: NOT_RUN`.

Review reproduced and corrected the page-label metadata leak, incomplete method logging, source changes during qualification, acceptance of empty test runs, evidence-file reread substitution and reliance on candidate-reported performance. It found no remaining P0/P1 defect within the reviewed fixture scope. Current Browser source-set digest is `sha256:8c9050ec7951537c6f59239e1a51df62820f1205f4782105de540c89d2668dc6`; exact per-file hashes are in the manifests. The KlineBench implementation was published byte-for-byte at [`31f5b64ebd9c85873adddc38e567e28d9ec7165f`](https://github.com/advatar/KlineBench/commit/31f5b64ebd9c85873adddc38e567e28d9ec7165f).

Reproduction commands are in [README.md](README.md). The remaining installed path and mandatory authenticated Kline preflight are in [LOCAL_HANDOFF.md](LOCAL_HANDOFF.md). No hosted workflow was enabled or manually dispatched; no deployment or live account action was performed.

## Historical first-slice evidence

Base `f3369220df1680318f7ec22f12b4ca7ed1141753`; run from the isolated worker directory, Python 3.13.5, Playwright 1.57.0, Debian 13 Chromium 144.0.7559.96. No remote credentials or clinical data.

The initial actual Chromium navigation attempt was refused by the environment (ERR_BLOCKED_BY_ADMINISTRATOR). The final implementation does not navigate the browser to that URL; it separately retrieves the owned fixture with bounded exact loopback GET and renders offline. No administrator restrictions were changed.

Final local `python -m unittest -v`:

```
test_bad_bundle_base_and_response_bounds ... ok
test_discover_export_replay_and_independent_request_log ... ok
test_drift_and_rehashed_substitution_refused ... ok
test_redirect_unknown_path_and_origin_refused ... ok
test_target_changes_between_revalidation_and_observation ... ok

Ran 5 tests in 19.104s
OK
```

Positive control discovers two visible permitted links on a synthetic lab page, emits private candidate/tool schemas and draft statechart, replays an operation and observes fixture text. Independent server log exactly matches the seven expected GET requests; no hidden/external/query/implicit write request observed at the fixture. Refusal tests cover malformed candidate, unauthorized path/origin, redirect, base override, oversized response, recomputed malicious substitution, changed price and target drift after revalidation. No live mutation tests or production security/OS-network confinement claim. Hosted CI, native WebKit equivalence, Poppy protocol conformance, canonical Kline and Action integration, Docker/attestation and arbitrary-site execution remain open.

Local Git blob IDs:
- gwec.py: 76e3730eb83ae1dbf924da2f9176a5212d173a7b
- test_gwec.py: f2df1b940bf3dd5c28d3a5fc87ab8a0bc9361c18
- requirements.txt: 24b4715c902743f61e981e4f6e1b38da466c6bf2
- README.md: aa250bba3e758e2542298448bb960c7e004a5017

Tests exercise the actual Python/Chromium component against a synthetic local HTTP fixture; they do not establish production authority or installed app qualification.
