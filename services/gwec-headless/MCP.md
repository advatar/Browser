# Local MCP fixture adapter

This is a bounded subprocess adapter for the MCP 2025-06-18 handshake/tools/stdio profile. It is not a claim of full specification or SDK conformance and is not the modern stateless revision. Sources: https://modelcontextprotocol.io/specification/2025-06-18/basic/lifecycle ; https://modelcontextprotocol.io/specification/2025-06-18/basic/transports ; https://modelcontextprotocol.io/specification/2025-06-18/server/tools .

Configure the trusted client host with the command (same explicitly owned synthetic fixture and exact allowlist as the compile command):

```sh
python mcp_stdio.py --origin http://127.0.0.1:8080 --path / --path /panel --path /faq --bundle candidate.json
```

The operator pins the bundle file and worker configuration; no client-supplied URL, path, selector, network credential or generated code is accepted. Startup re-observes the fixture and compares the complete candidate. Only fixed read tools are exposed; website-provided labels are not injected into MCP tool descriptions. Each call revalidates and re-observes the candidate. Stale results return tool errors without structured success data. This read-only claim is limited to the owned fixture's known safe GETs, not arbitrary websites. No Action release or authority is asserted. The tool output remains untrusted page data.

Run `python -m unittest -v test_mcp_stdio`. The suite launches the actual stdio subprocess, negotiates the pinned version, lists tools, rejects pre-initialization calls, notifications attempting tools, unknown mutations and extra arguments, reads an allowed page with structured output, compares the independent fixture request log, and tests page drift, injection in tool labels, duplicate JSON keys and oversized lines. No standard external SDK conformance suite, native app integration, remote network service, concurrent cancellation, latest protocol revision, generic Poppy company endpoint or external site navigation is claimed. No Poppy draft PR head is changed. The parent worker remains unchanged.
