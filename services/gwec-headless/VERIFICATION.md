# Local evidence — GWEC first slice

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
