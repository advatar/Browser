# GWEC headless fixture worker (G1/G2 first slice)

Tracking: Browser #223/#224; programme #222; Align #2117. Base: Browser `f3369220df1680318f7ec22f12b4ca7ed1141753`. Native Swift/WKWebView and `swift/Packages/BrowserAutomationKit` stay unchanged. This is a portable external service-contract candidate, not native product integration or a replacement for existing ZeroK/Kline workers.

## Run

Python 3.10+; install `requirements.txt` in an isolated environment. Install Playwright Chromium (`python -m playwright install chromium`) or specify an existing trusted Chromium via `CHROMIUM_PATH` for tests or `--chromium` for CLI. Run `python -m unittest -v` here; the suite starts its own disposable numeric-loopback HTML lab fixture and checks its independent request log.

For a separately started **owned, synthetic, read-only** fixture, configure the exact host/port and safe page paths in the trusted operator process (not agent input). Example:

```sh
python gwec.py --origin http://127.0.0.1:8080 --path / --path /panel --path /faq compile / > candidate.json
# Inspect candidate.json; choose an emitted fixture_read_* operation name.
python gwec.py --origin http://127.0.0.1:8080 --path / --path /panel --path /faq replay candidate.json OPERATION_NAME
```

The worker obtains bounded UTF-8 HTML with exact loopback GET, no redirects or cookies forwarded. It renders bytes with actual offline headless Chromium, scripts/service workers/downloads disabled and all browser routes aborted. It resolves only visible, allowlisted links from the source URL, with base overrides refused. Replay deterministically regenerates the complete candidate and checks target bytes again before returning a bounded observation. Any byte change fails closed. This is not efficient warm replay yet; no model used in either phase.

The private descriptor is explicitly unofficial/unqualified and NOT a PAP implementation or company endorsement. MCP tool schemas and a draft statechart are exports, not a running MCP server, OpenAPI gateway or canonical Kline statechart. A digest is integrity, not authorization; observed text remains untrusted. This is not a qualification receipt or generic Effect/Action provider. The operator must ensure the fixture's GETs are safe; a method name alone cannot establish absence of side effects. The fixture request log covers the tested endpoint, not OS-wide network or sandbox verification. Do not run with live accounts, public URLs, patient data or untrusted fixture hosts. Browser navigation, dynamic JS sites, authenticated sessions, arbitrary network, native common driver, canonical admission, independent outcome signatures, persistent custody, mutations, and production confinement remain unimplemented here. No bypass of browser policies: this slice uses offline rendering only.
