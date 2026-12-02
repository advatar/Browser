# GWEC local HTTPS MCP fixture profile

Programme Browser #222; E1 #223, E5 #224, approved navigation #228; Kline #348. Stacked on Browser #227 at `8376a5948d1d5506cb676cdf3a94992ad72773dc`. Reuses the actual fixture compiler and stdio Server without modification. This is a bounded Streamable HTTP 2025-06-18 JSON-response profile, not full MCP conformance, a public service, a native Poppy gateway or an installed Kline capability.

The listener binds only numeric loopback and exact /mcp. Operator supplies a TLS certificate/key, a high-entropy token in an owner-only file, the exact owned synthetic fixture paths and a previously generated candidate. Client must verify the server certificate using its configured trust. No certificate bypass, system trust changes or secret values are required by the test. Explicit version/initialize, initialized notification, tool list/call, random single active session, expiry and DELETE are supported; both Accept media types required, GET SSE refused. Auth/host/path/origin/framing/version/session checks precede fixture calls. No arbitrary URL, mutation, credential forwarding or client-selected bundle. The local bearer token is a fixture access control only, not Auctor/Decide/Action authority. Responses are untrusted synthetic page data, not qualified effect receipts.

Run from services/gwec-headless with requirements installed, Chromium and OpenSSL available:
```sh
python -m unittest -v test_mcp_https
```
For a separately configured owned fixture and operator-selected candidate:
```sh
python mcp_https.py --origin http://127.0.0.1:8080 --path / --path /panel --bundle candidate.json --port 8443 --cert fixture-cert.pem --key fixture-key.pem --token-file owner-only-token.txt
```
Generate certificate/trust and token using the trusted host, not a model. Do not bind/proxy this service publicly. No durable multi-tenant identity, token rotation, asynchronous cancellation, OS egress isolation or production DoS protection; single sequential bounded fixture service. Caller timeout is not equivalent to cancellation. Browser navigation is still blocked by managed URLBlocklist ['*'] in the current environment; no policy modified. Chromium renders offline bytes only.

## Local verification, 2 December 2026

Python 3.13.5, Playwright 1.57.0, Chromium 144.0.7559.96, OpenSSL 3.5.5. Reconstructed both parent modules byte-identically, Git blobs gwec.py `76e3730eb83ae1dbf924da2f9176a5212d173a7b`, mcp_stdio.py `6989c83e8377b38235fef5cf9a08805229b71856`.

```
test_boundary_and_expiry_do_not_touch_fixture ... ok
test_drift_never_returns_structured_success ... ok
test_real_tls_lifecycle_and_deterministic_read ... ok
Ran 3 tests in 14.762s
OK
```

Actual TLS handshake with hostname/IP-verified synthetic certificate and separate HTTP client. Positive control reads the observed fixture through compiler/replay; independent target request log matches seven expected GETs. Invalid auth/origin/host/path/media/version/session, malformed/oversized requests, notification trying to invoke a tool, unknown mutation, untrusted certificate and expired session touch no fixture endpoints. Changed price produces isError with no structured success. Initial test of oversized body hit BrokenPipe because the server rejected before body delivery; corrected test sends the oversized declared length without body and verifies 413. Final test run passed.

## Kline integration boundary discovered

At Kline main `4a73e909d143c752e431a229fd02731e8890f6c7`, Packages/KlineCore/Sources/KlineCapabilities/ImportedMCPBridge.swift accepts only HTTPS Streamable HTTP and pins a disconnected proposal. Kline/AgentCore/SurfaceIOBoundary.swift GovernedMCPHTTPTransport sends one tools/call POST, Accept application/json only, no negotiated version/session, and returns the raw result envelope without checking response ID or isError. GWEC requires initialization and both Accept media types. Do not loosen either boundary. Kline needs separately governed connection negotiation/session custody, response ID/protocol/result validation, structuredContent extraction against the declared output schema, no extra HTTP calls under an existing one-call grant, and composed installed tests. This PR supplies a real local receiver; it does not establish those Kline changes, installed integration, full external protocol conformance or live navigation.
