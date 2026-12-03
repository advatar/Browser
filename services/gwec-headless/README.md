# GWEC headless fixture worker (G1/G2 first slice)

Tracking: [Browser #223](https://github.com/advatar/Browser/issues/223), [#224](https://github.com/advatar/Browser/issues/224), hardening [#231](https://github.com/advatar/Browser/issues/231); [programme #222](https://github.com/advatar/Browser/issues/222); [Align #2117](https://github.com/advatar/Align/issues/2117). The hardening slice extends the exact [#230](https://github.com/advatar/Browser/pull/230) source at `b65a45cdce5ec91fe7f26254e62a04311e12ef2f`. Native Swift/WKWebView and `swift/Packages/BrowserAutomationKit` stay unchanged. This is a portable external service-contract candidate, not native product integration or a replacement for existing ZeroK/Kline workers.

## Run

Python 3.10+; install `requirements.txt` in an isolated environment. Install Playwright Chromium (`python -m playwright install chromium`) or specify an existing trusted Chromium via `CHROMIUM_PATH` for tests or `--chromium` for CLI. Chromium must run with its sandbox enabled on an approved non-root host. Run `python -m unittest -v` here; the suite starts its own disposable numeric-loopback HTML lab fixture and checks its independent request log. A missing executable, unusable sandbox or managed navigation refusal is a blocked runtime, not an alternative passing mode.

For a separately started **owned, synthetic, read-only** fixture, configure the exact host/port and safe page paths in the trusted operator process (not agent input). Example:

```sh
python gwec.py --origin http://127.0.0.1:8080 --path / --path /panel --path /faq compile / > candidate.json
# Inspect candidate.json; choose an emitted fixture_read_* operation name.
python gwec.py --origin http://127.0.0.1:8080 --path / --path /panel --path /faq replay candidate.json OPERATION_NAME
```

The worker obtains bounded UTF-8 HTML with exact loopback GET, no redirects or cookies forwarded. It rejects ambiguous response framing, duplicate content headers, compression and truncated bodies. It renders bytes with actual offline headless Chromium, scripts/service workers/downloads disabled and all browser routes aborted. It resolves only visible, allowlisted links from the source URL, with base overrides refused. Candidate structure, schemas, revision and operator origin/path bindings are checked before target access. Replay deterministically regenerates the complete candidate and checks target bytes again before returning a bounded observation. Any byte change fails closed. This is not efficient warm replay yet; no model is used in either phase.

The private descriptor is explicitly unofficial/unqualified and NOT a PAP implementation or company endorsement. Page labels remain untrusted data; tool descriptions are fixed operator-authored text. The exports include MCP tool schemas and a draft statechart. The bounded stdio and [local HTTPS profile](HTTPS.md) are runnable fixture receivers, not a full MCP conformance claim, OpenAPI gateway or canonical Kline statechart. A digest is integrity, not authorization; observed text remains untrusted. The operator must ensure the fixture's GETs are safe; a method name alone cannot establish absence of side effects. The fixture request log covers the tested endpoint, not OS-wide network confinement. Live accounts, public URLs and patient data are outside this fixture.

## Qualification and integration

Run the local gates and retain their exact source/runtime/log evidence in a new directory:

```sh
python qualify.py --approved-owned-fixture-host --output qualification-runs/local-001
```

The boundary gate runs without a browser. Sandboxed engine startup, compiler/MCP component tests and [actual navigation](NAVIGATION_QUALIFICATION.md) are separate gates. Exit `69` retains blocked gates; exit `1` records failed gates. No skipped or unexecuted browser test counts as a pass.

The [KlineBench #77](https://github.com/advatar/KlineBench/issues/77) evaluator can consume a separately observed owned HTTP contract run. Use its reviewed source containing `klinebench.web_qualification`, then supply that checkout's exact base revision:

```sh
PYTHONPATH=/path/to/KlineBench/src python qualify_contracts.py \
  --approved-owned-fixture-host \
  --output qualification-runs/http-contract-001 \
  --klinebench-base-revision KLINEBENCH_BASE_COMMIT \
  --browser-qualification qualification-runs/local-001/qualification.json
```

This adapter executes four HTTP/descriptor cases in child processes. The parent observes all target methods and hashes the actual delivered read bytes. It freezes expected state/output before execution, preserves compiler/navigation/replay slots that were not run, and retains raw results and oracle observations. Repeated HTTP is not compiled replay. Source hashes identify exact selected bytes; they do not attest installed observers or process isolation. The current corpus provides no Polar comparison or production release qualification.

See [current and historical verification](VERIFICATION.md) for observed results and [the local integration handoff](LOCAL_HANDOFF.md) for the existing owners, authenticated Kline work-unit claim, five separately authorized MCP lifecycle commands and required native evidence. Dynamic sites, authenticated sessions, common native driver equivalence, canonical installed admission/custody, durable workflow recovery, consequential effects and production confinement remain programme gates.
