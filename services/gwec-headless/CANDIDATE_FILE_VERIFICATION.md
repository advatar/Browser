# GWEC #266 strict candidate file conformance — 2026-12-08

E2/E5 component parser/CLI dispatch scope. Before this change, CLI replay used character-counted text and permissive JSON while the MCP loader counted bytes and rejected duplicate fields and non-JSON constants. An otherwise valid last-wins candidate, even with recomputed canonical digest, could reach replay via CLI but not MCP. The same problem applied to ignored descriptor wrapper fields. This is not a demonstration of unauthorized target effects: the downstream replay still performs independent revalidation.

## Source and reproducibility

Base PR #265 head `57b1ea50e2b3c24e921dbff33229410ab1473af8` preserved.
- Base actual gwec.py: `408b458494ed9441aa9f7908839d476b3d449b61`; mcp_stdio.py: `56f68f34fc8b0ba53bf64db6a4ef6993a5ab3ce8`.
- Fixed gwec.py: `aa4ef43e6f197039451d3d1010334ff058da74f0`; mcp_stdio.py: `1a3bde1bfc2b93eec49051829ea125913e2d36fd`.
- New test_candidate_file.py: `d7d8b9c846a6b083176877030ae8720ecd397308`; retained test_candidate_budget.py: `a25d4c9c130cb487aa028b145c811a0747db428c`.
- Existing HTTPS module `38507692c12fa842a5139da2c5add1a2c8672660` imports decode/read_bundle from mcp_stdio; those exported names are retained and resolve to the shared functions. HTTPS runtime test not executed.

Python 3.13.5, Playwright 1.57.0 real installed import. Complete two actual Python modules reconstructed locally from API and original blob IDs verified before test. Root Linux; git ls-remote https://github.com/advatar/Browser.git HEAD failed with Could not resolve host: github.com. No browser launch or target I/O, no policy change. CLI dispatch tests replace replay with a sentinel to isolate parse/dispatch; positive cases independently validate the resulting bundle. These are component tests, not actual replay.

From the pinned candidate source directory:
```sh
git hash-object gwec.py mcp_stdio.py test_candidate_file.py test_candidate_budget.py
python -m unittest -v test_candidate_file test_candidate_budget
python -m py_compile gwec.py mcp_stdio.py test_candidate_file.py test_candidate_budget.py
```
To reproduce baseline, substitute the two base modules with the new test retained, then run python -m unittest -v test_candidate_file.

## Results

Baseline exit 1: 7 methods, eight failed subcases (four duplicate-field cases including escaped aliases, three non-JSON constants in ignored wrapper metadata, one oversized multibyte file), one uncaught RecursionError. In all eight failed subcases CLI returned success from the sentinel replay while the actual MCP file loader refused. Fixed exit 0: 7/7 new methods plus 3/3 previous budget methods, no skips, 0.054s; compile check passed. Positive raw, wrapped and exactly 1 MiB files accepted; one-byte-over, invalid UTF-8, ambiguous JSON and excessive nesting refused before replay dispatch. Independent alias identity check for decode/read_bundle/unique_object/reject_constant passed.

The existing supervisor boundary command now includes test_candidate_file. Full supervisor, complete checkout, actual TLS/MCP, native and three-engine browser regression remain unexecuted. Review and rerun approved M5 qualifier; repin Kline's two changed blobs only following independent review, implementation-slot preflight and real Swift/TLS/Chromium interop including cold starts. Do not mix old and new compiler/stdio pins. No authority, provenance, production qualification, attestation or post-quantum claims. No merge/deployment/CI activation.
