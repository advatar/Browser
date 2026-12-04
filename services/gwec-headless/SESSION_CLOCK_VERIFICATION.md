# HTTPS session-clock regression evidence — 4 December 2026

Scope: Browser #256, E1 #223, programme #222. This is a receiver transport component test, not browser execution or installed authority qualification.

## Reproduction and exact source

Base #232: `34426083ca1aecdf47edb2881b1200dd03111769`. Git blob IDs:
- Baseline `mcp_https.py`: `aefd1f847de5e717e9bde559a6f3a1eb9c01f72b`.
- Fixed `mcp_https.py`: `38507692c12fa842a5139da2c5add1a2c8672660`.
- Unchanged real `mcp_stdio.py`: `56f68f34fc8b0ba53bf64db6a4ef6993a5ab3ce8`.
- `test_session_clock.py`: `f9b109f99132884bd9dd8a4cbf53010ecc3592f4`.

Linux, Python 3.13.5, OpenSSL 3.5.5, Playwright 1.57.0. Exact source blobs were reconstructed in an isolated temporary directory and verified with `git hash-object`, then compared with the published blobs. The actual HTTPS receiver, stdio JSON decoder and request-ID validation ran with certificate-verified TLS to 127.0.0.1. The test service is an explicit synthetic probe, with a separately listening HTTP target recording every probe GET. The compiler was not imported from a full checkout; unused compiler imports were supplied with the following fail-if-called placeholder module (`gwec.py`) in the temporary directory only:

```python
class Refused(Exception): pass
class FixtureWorker:
    def __init__(self, *args, **kwargs): raise AssertionError('compiler not exercised')
def exports(*args, **kwargs): raise AssertionError('compiler not exercised')
def validate_bundle(*args, **kwargs): raise AssertionError('compiler not exercised')
```

Command: `python -m unittest -v test_session_clock` (in the isolated directory). Compile check: `python -m py_compile mcp_https.py test_session_clock.py`. To reproduce in a full checkout with real imports, run the same commands from `services/gwec-headless` after installing pinned requirements; this full-checkout rerun is outstanding. Do not use the import placeholder in the repository or installed service.

## Results

Baseline (actual pinned receiver and parser): 8 tests in 8.294s; 2 passed, 5 failed, 1 error; exit 1. The following is the retained status-only output (failure traces omitted because the assertion repr contains ephemeral session handles):

```
test_backward_clock_revokes_before_target ... FAIL
test_expiry_during_read_discards_response_and_session ... ok
test_infinite_initial_clock_never_calls_factory ... FAIL
test_initialization_uses_start_deadline ... FAIL
test_invalid_initial_clock_never_calls_factory ... FAIL
test_nan_revokes_before_target_and_cannot_recover ... FAIL
test_positive_and_normal_expiry ... ok
test_throwing_clock_never_calls_factory ... ERROR
```

Fixed receiver + pinned parser (exit 0, 8.419s):

```
test_backward_clock_revokes_before_target (test_session_clock.SessionClockTests.test_backward_clock_revokes_before_target) ... ok
test_expiry_during_read_discards_response_and_session (test_session_clock.SessionClockTests.test_expiry_during_read_discards_response_and_session) ... ok
test_infinite_initial_clock_never_calls_factory (test_session_clock.SessionClockTests.test_infinite_initial_clock_never_calls_factory) ... ok
test_initialization_uses_start_deadline (test_session_clock.SessionClockTests.test_initialization_uses_start_deadline) ... ok
test_invalid_initial_clock_never_calls_factory (test_session_clock.SessionClockTests.test_invalid_initial_clock_never_calls_factory) ... ok
test_nan_revokes_before_target_and_cannot_recover (test_session_clock.SessionClockTests.test_nan_revokes_before_target_and_cannot_recover) ... ok
test_positive_and_normal_expiry (test_session_clock.SessionClockTests.test_positive_and_normal_expiry) ... ok
test_throwing_clock_never_calls_factory (test_session_clock.SessionClockTests.test_throwing_clock_never_calls_factory) ... ok

----------------------------------------------------------------------
Ran 8 tests in 8.419s

OK
```

The prior receiver returned actual synthetic target bytes over TLS with NaN or backwards time, accepted bool/infinite clock and extended session lifetime after initialization work; the throwing clock closed the connection without a defined refusal. With the fix, invalid samples revoke and latch the receiver closed until restart, normal expiry allows a new session, expired initialization returns no session handle, and expiry during read discards the response (the independent target log still records that dispatched read). This does not reverse a dispatched operation or guarantee delivery before a deadline. No credentials, real effects, or browser-policy changes.

## Outstanding

Full real-import regression suite; reviewed repinning of changed receiver blob and actual Kline TLS interoperability; approved sandboxed browser navigation and native WebKit parity; installed Action and Kline authority/custody. Current host runs as root and its managed Chromium URLBlocklist contains "*"; no launch attempted. No browser, app, installed or hardware qualification; no benchmark claim. Keep all epic gates open. No merge or deployment initiated.
