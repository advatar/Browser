# GWEC #268 required TLS session-clock gate — 2026-12-09

The exact #267 head omitted test_session_clock from every unified qualifier command. Thus even an otherwise successful report did not run the eight dedicated session-expiry and clock-fault controls. This changes only the supervisor: a separate required session_clock gate runs before the browser probe, records its own raw log/digest, and inherits the normal failure/skip/empty handling. Existing boundary tests remain and include a new scheduling regression. The nine-gate profile supersedes the eight-gate profile only on this candidate; historical evidence is preserved. Receiver/compiler/stdio pins do not change.

## Source pins

- Base: c410ea6ed79800a62a3ba17162b3b8413fea30e8; qualify.py blob 02a95f1c50d99f14bd9d8880c3cd4e0ce76a6bf6.
- Fixed qualify.py: 81a41e76adfd2f1783b33f7edf7c2197a93bf241; test_required_session_clock.py: 18d54012f59d69407b7445b042a4bd40c0e624ae.
- Actual unchanged modules: gwec.py aa4ef43e6f197039451d3d1010334ff058da74f0; mcp_stdio.py 1a3bde1bfc2b93eec49051829ea125913e2d36fd; mcp_https.py 38507692c12fa842a5139da2c5add1a2c8672660; test_session_clock.py f9b109f99132884bd9dd8a4cbf53010ecc3592f4. All four reconstructed from the GitHub API and independently matched to exact Git blob IDs locally. Actual Playwright 1.57.0 import; Python 3.13.5, OpenSSL 3.5.5. No placeholder module imports.

## Executed tests

- Baseline, new scheduling tests on exact original qualify.py: 3 methods, 5 failing subcases (all missing session_clock gate).
- Fixed: 3 new methods plus all 8 existing TLS clock methods, 11/11, zero errors/skips, 12.507s. The new supervisor tests use real inert unittest subprocesses and synthetic outcomes for all other gates. They verify that missing/failing clock tests fail the report, skipped tests block it, and the clock test executes with or without an available engine; log hash checked. This is not a fresh whole-qualifier or browser pass.
- Actual unchanged clock suite separately: 8/8, 8.663s. Real local certificate-verified TLS receiver and separately observed loopback target with synthetic service factory and synthetic clock; no browser invocation, no installed Action authority or credential custody. Normal expiry, backward/NaN/infinite/invalid/throwing clocks, initialization deadline and expiry during read all pass.
- Independent actual new supervisor run_command invocation on the real clock suite: exit 0, 8 tests, 0 skipped, elapsed 9777ms, gate passed; log digest sha256:de7af6926c4ef6b516c52c47854eb06f569b885a9d3f68ad5849e5890572828d. These repeat the same 8 methods, not additional cases.
- Python compilation of six actual/new files passed (first compile command used a missing .py suffix for the new test and was corrected).

## Reproduction

From services/gwec-headless in a reviewed checkout with pinned dependencies and OpenSSL:
```sh
git hash-object qualify.py test_required_session_clock.py gwec.py mcp_stdio.py mcp_https.py test_session_clock.py
python -m unittest -v test_required_session_clock test_session_clock
python -m py_compile qualify.py test_required_session_clock.py gwec.py mcp_stdio.py mcp_https.py test_session_clock.py
```
For baseline use the exact #267 qualify.py with the new test retained. For approved-host rerun, execute the existing full qualifier per LOCAL_HANDOFF.md; require session_clock.log plus the existing gates, all independently reviewed. Retain old source pins until actual Swift/TLS/Chromium interop is rerun.

Root Linux, direct Git checkout failed DNS (git ls-remote https://github.com/advatar/Browser.git HEAD); no complete checkout, full existing supervisor suite, actual browser/native/app or installed Kline/Action execution in this iteration. No merge, paid CI, deployment, policy bypass, production/PQ/attestation claim.
