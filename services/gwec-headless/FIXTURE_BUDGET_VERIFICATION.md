# GWEC #264 fixture operation budget verification — 2026-12-07

Scope: E2/E5 component conformance, not authority, actual browser execution or installed qualification. Stacked on unchanged Browser #263 at `d0ff0de872445c08ae46577ead71b11ef90b23f0`. Browser previously permitted 16 operations in context-free validation/export even though the start plus 16 operations cannot fit the trusted 16-path budget; Align #2118's schema requires at most 15 operations.

## Source pins and environment

- Actual complete original Browser `gwec.py` locally reconstructed byte-for-byte: Git blob `f4978243abfa08f370264a8ecc036196965f0070`.
- Changed actual module blob `408b458494ed9441aa9f7908839d476b3d449b61`.
- New executed test blob `a25d4c9c130cb487aa028b145c811a0747db428c`.
- Actual Align #2118 schema at commit `b84703a78cafa131e8487e612a72c1ed55c5d159`, Git blob `0d500ffc698fc8ddd1bb28d526422383263415f8`.
- Python 3.13.5, Playwright 1.57.0 (real import, no stub), jsonschema 4.26.0; Linux root; no browser launch or policy change. Git checkout failed: Could not resolve host: github.com. API reads and writes were available.

## Executed tests

From a directory containing the exact module and test:
```sh
git hash-object gwec.py test_candidate_budget.py
python -m unittest -v test_candidate_budget
python -m py_compile gwec.py test_candidate_budget.py
```

Base exit 1: 3 test methods, two failures in the 16-operation subcases (validate_bundle and exports both accepted a recomputed digest); 0 and 15 operations accepted, 17 rejected. Fixed exit 0: all 3 methods pass; all four 16/17 refusal subcases pass, no skips, 0.004 s; compile check passes. Tests explicitly fail if fixture fetch is called. No target was contacted.

Independent comparison used the pinned actual Align JSON Schema with Draft202012Validator.check_schema and is_valid, and the actual Browser validate_bundle for identical generated artifacts:

| Operations | Align | Browser base | Browser fixed |
|---|---|---|---|
| 0 | accept | accept | accept |
| 1 | accept | accept | accept |
| 14 | accept | accept | accept |
| 15 | accept | accept | accept |
| 16 | refuse | accept | refuse |
| 17 | refuse | refuse | refuse |

Reproduce after saving the pinned Align schema as align-schema.json in the test directory:
```python
import json
from jsonschema import Draft202012Validator
from test_candidate_budget import candidate_with_operations
from gwec import validate_bundle, Refused
schema = json.load(open("align-schema.json"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
for n in (0, 1, 14, 15, 16, 17):
    b = candidate_with_operations(n)
    a = validator.is_valid(b)
    try:
        validate_bundle(b)
        w = True
    except Refused:
        w = False
    print(n, a, w)
    assert a == w
```

The existing supervisor boundary command now includes test_candidate_budget; supervisor and full-checkout tests remain unexecuted on this host. Run the existing approved M5 qualifier after review of #257/#259/#261/#263 and this change, retaining raw logs. No claims of full contract conformance: other parser/consumer gates, real installed navigation, Action/Kline custody, and all eleven release criteria remain open. Kline interop repin must use reviewed new compiler blob 408b458494ed9441aa9f7908839d476b3d449b61 (not the previously proposed f4978243), unchanged stdio 56f68f34fc8b0ba53bf64db6a4ef6993a5ab3ce8 and HTTPS 38507692c12fa842a5139da2c5add1a2c8672660 if still current after review. Respect Kline #348's implementation-slot preflight; rerun actual Swift/TLS/Chromium and investigate cold-start timeouts. No authority or provenance semantics changed.
