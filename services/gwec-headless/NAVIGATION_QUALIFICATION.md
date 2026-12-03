# Actual headless navigation gate — Browser #228

Separate from the offline fixture worker and MCP transport. The opt-in qualifier uses actual Page.goto with Chromium sandbox enabled, two owned synthetic numeric-loopback HTTP fixtures, no caller URLs or live credentials. It does not change enterprise browser policy, disable the sandbox, or fall back to offline rendering. The operator must select an approved non-root sandbox-capable host. A hosted CI runner is a proposed test lane, not proof it is usable.

```sh
cd services/gwec-headless
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m unittest -v test_navigation_policy
python qualify_navigation.py --approved-owned-fixture-host
```

A passing actual run requires the expected DOM and actual fixture state across document, iframe and SPA history navigation. It triggers a fixture-defined same-origin POST, cross-origin request to the owned independent sink and unapproved GET. It also serves a real 302 from an approved `/actual-redirect` document route to the forbidden sink. All four must be refused and neither server may receive prohibited requests. All approved document GETs, including the redirect response, must be independently observed exactly once. Fixture logging now records every successfully parsed HTTP method, including unsupported methods.

Approved document routes use Playwright's exact `route.fetch(max_redirects=0)` followed by a bounded successful HTML `route.fulfill`. A redirect is refused before any hop to its destination because later hops might not be independently intercepted. This is actual Page.goto/DOM/iframe/history testing with mediated document transport; it is not proof of direct browser networking or an OS network sandbox. Workers and WebSockets are disabled, but their behavior is not independently qualified by this suite. The older `/redirect` path remains a denied-path control, distinct from the real 302 case. OS-wide egress, live arbitrary-site read safety, download/upload, authenticated sessions, browser cancellation and recovery, canonical release, WebKit equivalence and production isolation remain open.

## Current verification, 3 December 2026

The final non-root host run uses Python 3.12.16 and repository-pinned Playwright 1.57.0. `/usr/bin/chromium` is a launcher, but `/usr/lib/chromium/chromium` is absent. The normal pinned Playwright browser installation failed with HTTP 403/400 from its standard download endpoints. No sandbox or managed policy was changed. The unified `qualify.py` records `browser_executable_unavailable`, zero executed browser-component/navigation tests, `actual_navigation: false` and overall blocked status/exit 69. The new actual redirect/DOM journey is authored but has not run on this source. Pure route-policy and real HTTP/TLS boundary tests are recorded separately in [VERIFICATION.md](VERIFICATION.md).

## Historical host verification, 2 December 2026

- Python 3.13.5, Chromium 144.0.7559.96, Playwright 1.57.0.
- Two route-policy test methods passed, including seven rejected route/method variants.
- CI workflow YAML parsed and inspected: separate component and actual-navigation jobs, read-only repository permission, no secrets, no continue-on-error.
- Actual qualifier exited **69**, `{"status":"blocked","reason":"nonroot_sandbox_host_required","actual_navigation":false}`. Current container is root and its administrator-managed Chromium URLBlocklist is ['*']; no restrictions changed. No actual navigation pass asserted. No hosted results yet.
- The proposed dedicated `.github/workflows/gwec-qualification.yml` defines separate component and actual-navigation jobs. It has not been enabled or manually dispatched in this work. A missing sandbox or blocked navigation must fail the gate; no hosted results are claimed.

Reproduce locally on an approved non-root host using `qualify.py --approved-owned-fixture-host --output qualification-runs/local-001`. Retain the actual test JSON, source revision, Chromium version and independent logs; only then evaluate #228 acceptance. Hosted execution requires its own explicit authorization.
