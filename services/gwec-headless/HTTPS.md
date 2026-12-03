# GWEC local HTTPS MCP fixture profile

Programme [Browser #222](https://github.com/advatar/Browser/issues/222); E1 #223, E5 #224, navigation #228, hardening #231; [Kline #348](https://github.com/advatar/Kline/issues/348). The original HTTPS slice was stacked on #227 at `8376a5948d1d5506cb676cdf3a94992ad72773dc`; #231 hardens the shared compiler and stdio Server as well as this listener. This is a bounded Streamable HTTP 2025-06-18 JSON-response profile, not full MCP conformance, a public service, a native Poppy gateway or an installed Kline capability.

The listener binds only numeric loopback and exact /mcp. Operator supplies a TLS certificate/key, a high-entropy token in an owner-only file, the exact owned synthetic fixture paths and a previously generated candidate. Client must verify the server certificate using its configured trust. No certificate bypass, system trust changes or secret values are required by the test. Explicit version/initialize, initialized notification, tool list/call, random single active session, expiry and DELETE are supported; both Accept media types required, GET SSE refused. Auth/host/path/origin/framing/version/session checks precede fixture calls. No arbitrary URL, mutation, credential forwarding or client-selected bundle. The local bearer token is a fixture access control only, not Auctor/Decide/Action authority. Responses are untrusted synthetic page data, not qualified effect receipts.

Run from services/gwec-headless with requirements installed, Chromium and OpenSSL available:
```sh
python -m unittest -v test_mcp_https
```
For a separately configured owned fixture and operator-selected candidate:
```sh
python mcp_https.py --origin http://127.0.0.1:8080 --path / --path /panel --bundle candidate.json --port 8443 --cert fixture-cert.pem --key fixture-key.pem --token-file owner-only-token.txt
```
Generate certificate/trust and token using the trusted host, not a model. Do not bind/proxy this service publicly. No durable multi-tenant identity, token rotation, asynchronous cancellation, OS egress isolation or production DoS protection; single sequential bounded fixture service. Caller timeout is not equivalent to cancellation. The compiler renders offline bytes with the Chromium sandbox enabled. Runtime availability and actual navigation have separate gates; the current 3 December host lacks the engine binary.

## Session hardening, 3 December 2026

Candidate integrity is validated before any initial fixture revalidation and the server retains a private copy of the admitted artifact. Requests must use the exact JSON-RPC envelope and supported protocol version. Malformed initialization is refused before constructing a compiler session. Typed request IDs are bounded and single use within a session, with a maximum of 1,024 requests. Duplicate IDs cannot repeat a target call. A replay/drift error quarantines the session, and DELETE cannot carry a body. This correlation guard creates no authority and is not a durable consumption ledger.

`test_boundaries` exercises the real local HTTP/TLS listener against method-complete target logs with an explicit compiler test double. It verifies no target reads from invalid initialization, denied envelopes, notifications, duplicate invocation, expired/deleted sessions and quarantined reuse. It does not establish a Chromium or installed Kline pass. Run `qualify.py` for a source-pinned record of all gates.

## Historical local verification, 2 December 2026

These results apply to the recorded older source and toolchain. They are not new-source qualification for #231.

Python 3.13.5, Playwright 1.57.0, Chromium 144.0.7559.96, OpenSSL 3.5.5. Reconstructed both parent modules byte-identically, Git blobs gwec.py `76e3730eb83ae1dbf924da2f9176a5212d173a7b`, mcp_stdio.py `6989c83e8377b38235fef5cf9a08805229b71856`.

```
test_boundary_and_expiry_do_not_touch_fixture ... ok
test_drift_never_returns_structured_success ... ok
test_real_tls_lifecycle_and_deterministic_read ... ok
Ran 3 tests in 14.762s
OK
```

Actual TLS handshake with hostname/IP-verified synthetic certificate and separate HTTP client. Positive control reads the observed fixture through compiler/replay; independent target request log matches seven expected GETs. Invalid auth/origin/host/path/media/version/session, malformed/oversized requests, notification trying to invoke a tool, unknown mutation, untrusted certificate and expired session touch no fixture endpoints. Changed price produces isError with no structured success. Initial test of oversized body hit BrokenPipe because the server rejected before body delivery; corrected test sends the oversized declared length without body and verifies 413. Final test run passed.

## Kline integration boundary

The original audit at Kline `4a73e909d143c752e431a229fd02731e8890f6c7` found a single-call transport that could not safely hide this multi-command lifecycle under one invocation grant. Kline [#357](https://github.com/advatar/Kline/pull/357) and [#358](https://github.com/advatar/Kline/pull/358) have since merged wire/transport validation and actual interop evidence. The later audited main is `2c2680092c6cfc533adb8aaed6b0dae391930231`.

Installed integration still requires five separately authorized commands with current grant checks, host-owned session and credential custody, bounded response correlation, durable uncertainty and composed native tests. Changed Browser source also requires a reviewed update to Kline's exact receiver blob pins and an actual rerun. Follow [LOCAL_HANDOFF.md](LOCAL_HANDOFF.md); never loosen the pins or treat older pass counts as evidence for these changed modules.
