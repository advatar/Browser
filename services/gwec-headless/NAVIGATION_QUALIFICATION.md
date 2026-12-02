# Actual headless navigation gate — Browser #228

Separate from the offline fixture worker and MCP transport. The opt-in qualifier uses actual Page.goto with Chromium sandbox enabled, two owned synthetic numeric-loopback HTTP fixtures, no caller URLs or live credentials. It does not change enterprise browser policy, disable the sandbox, or fall back to offline rendering. The operator must select an approved non-root sandbox-capable host. A hosted CI runner is a proposed test lane, not proof it is usable.

```sh
cd services/gwec-headless
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m unittest -v test_navigation_policy
python qualify_navigation.py --approved-owned-fixture-host
```

A passing actual run requires the expected DOM and actual fixture state across document, iframe and SPA history navigation. It triggers a fixture-defined same-origin POST, cross-origin request to the owned independent sink, and unapproved GET; all three must be intercepted and neither server may receive prohibited requests. All allowed document GETs must be independently observed exactly once. Workers and WebSocket routing are disabled, but their behavior is not independently qualified by this suite. The path named /redirect is not an allowed redirect chain; this is a denied route test only. Playwright interception is not a network sandbox and may not mediate all redirect hops. OS-wide egress, live arbitrary-site read safety, download/upload, authenticated sessions, browser cancellation and recovery, canonical release, WebKit equivalence and production isolation remain open.

## Verification on the current host

- Python 3.13.5, Chromium 144.0.7559.96, Playwright 1.57.0.
- Two route-policy test methods passed, including seven rejected route/method variants.
- CI workflow YAML parsed and inspected: separate component and actual-navigation jobs, read-only repository permission, no secrets, no continue-on-error.
- Actual qualifier exited **69**, `{"status":"blocked","reason":"nonroot_sandbox_host_required","actual_navigation":false}`. Current container is root and its administrator-managed Chromium URLBlocklist is ['*']; no restrictions changed. No actual navigation pass asserted. No hosted results yet.
- Dedicated .github/workflows/gwec-qualification.yml runs component tests separately from the required actual-navigation gate. A missing sandbox or blocked navigation fails that job. The existing CI workflow is not modified and its earlier failure cause remains unverified.

Reproduce on a user-approved non-root host or CI. Retain the actual test JSON, source revision, Chromium version and independent logs; only then evaluate #228 acceptance.
