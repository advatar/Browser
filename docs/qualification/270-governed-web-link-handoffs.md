# Governed web-link handoffs — Browser #270

Tracking: [Browser #270](https://github.com/advatar/Browser/issues/270).
Installed cross-application enforcement remains tracked by
[Causal #157](https://github.com/advatar/Causal/issues/157).

## Problem and implemented change

The embedded browser already refused non-HTTP(S) navigation, but the native
research and conversation citation views used SwiftUI `Link`, which opens a
destination through the system. An ordinary HTTPS citation could therefore
leave the embedded browser's navigation delegate. Repository/documentation
links in the native A2UI panel used the same opening mechanism.

All four native link sites now use the existing `BrowserViewModel` navigation
path. A shared, Foundation-only `BrowserWebNavigationPolicy` validates the
destination before the general address resolver can treat it as a search or
runtime-adapter request. It preserves semantic queries and fragments. There is
no app-owned system-opening fallback for rejected links.

The same production policy checks the final model-load URL and WebKit action
and response admission. Unsupported/custom schemes, absent hosts, embedded
credentials, ambiguous control/backslash input and invalid ports are refused.
Local HTTP adapter URLs remain supported. Manual address and runtime-resolution
refusals settle with an existing notice instead of leaving a loading spinner.

The WebKit coordinator explicitly refuses new windows, action-requested
downloads, non-displayable responses, and attachment/unknown content
dispositions. Any unexpected WebKit download conversion is cancelled. It does
not cancel and recreate ordinary navigation requests, convert POSTs into GETs,
or change the existing model-load revision behaviour. Direct unsupported
automation navigation returns failure before JavaScript dispatch.

Native source labels continue to show their destination through accessibility
and hover text. A model-provided title does not establish trust in that URL.

## Coverage limits and explicit exception

- **Source-level application boundary:** this change removes the audited
  app-owned citation/documentation system-opener calls and applies shared
  admission in the embedded browser. It is not proof of complete installed
  confinement, OS-wide protection, or Causal/Action enforcement.
- **Universal Links and framework handoffs:** an HTTP(S) URL can participate in
  an OS Universal Link or SSO handoff. WebKit/framework behaviour on supported
  installed macOS and iOS versions has not been qualified here. A scheme filter
  alone must not be described as blocking every native application handoff.
  No private WebKit SPI or raw policy enum value is used to suppress this.
- **Trusted connector authorisation:** `BrowserConnectorViews` deliberately
  retains `openURL` for the URL constructed by the configured HTTPS Google
  OAuth contract. This is separate from webpage/citation content. The external
  authentication browser and its downstream behaviour are outside this
  browser-confinement claim. This patch does not change connector scopes,
  approval authority, or credential custody.
- **Other surfaces:** Safari/other browsers, desktop automation, terminal and
  scripting tools, extension/native hosts, and agent-to-agent delegation need
  their own installed authority and effect-boundary coverage in Causal #157.
- **Native qualification:** clicked anchors, redirect chains, popup targets,
  download conversion, Universal Links and the protected authentication
  exception still need actual installed-app observation. Historical GWEC
  fixture passes do not qualify this new app source. Use owned inert fixtures;
  no executable script or malware is required for these checks.

## Executable production-policy regression

Run from the repository root with an installed Swift 6.2 or newer compiler:

```sh
python3 scripts/test_browser_web_navigation_policy.py
```

For a specific trusted compiler:

```sh
python3 scripts/test_browser_web_navigation_policy.py --swiftc /absolute/path/to/swiftc
```

The runner compiles the **actual production policy file**, alongside
`scripts/qualification/browser_web_navigation_policy_tests.swift`, with Swift 6
and warnings as errors. It also sets the app target's default `MainActor`
isolation. It does not duplicate or translate the policy. Tests
observe the actual allowed-navigation callback, exact URL parts, rejected
callback attempts, popup/download flags and response dispositions. The URL
strings are data only: there is no network client, WebKit load, OS URL opener
or script interpreter in this runner.

The report includes the compiler and exact source/test SHA-256 values. A
missing compiler returns exit 69 and `status: blocked`; it is not a pass. A
successful policy test is still not an installed native-handler result.

## App build and authored native integration tests

On an approved Mac with the repository's Xcode dependencies available:

A clean repository checkout is insufficient for this build. The Xcode project
references sibling `Packages/UniversalInteractionKit` (including UniversalA2UI)
and `ZeroK/zk-llm-gateway/zk-llm-gateway-swift-sdk`. The former is a private
dependency outside the default repository CI token's access. Use a prepared
workspace with compatible, reviewed dependency revisions and required native
submodules; do not substitute a different package revision or copy private
source into this repository to make a check appear complete.

```sh
xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64'
xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests/BrowserWebNavigationPolicyIntegrationTests -only-testing:dBrowserTests/CometParityGapTests
```

The added native tests cover:

- The real coordinator's final load call, using a recording `WKWebView` subclass
  that never calls the underlying loader, including on regression.
- A resolved localhost adapter URL reaching that load boundary once despite
  repeated reconciliation.
- The real view-model link path preserving its tab, query and fragment.
- Rejected native links leaving navigation, history, search and automation
  state unchanged, before any address-resolver fallback.
- A refused manual web address settling without an active load.

These are component integration tests. They do not prove physical-device or
whole-application handoff behaviour, and deliberately never invoke a live
custom URL handler.

## Verification in this implementation session

The Linux editing host has no Swift or Xcode compiler. The production-policy
runner was invoked there and returned the documented blocked result (exit 69).

The [hosted macOS policy job](https://github.com/advatar/Browser/actions/runs/48265437469/job/148169534431)
then compiled the actual policy with Apple Swift 6.3.3 on arm64 macOS and passed
all 132 assertions: seven positive links and 25 refused inputs, plus popup,
download and response decisions. Seven allowed navigation callbacks were
observed. The report explicitly records `native_handlers_exercised: false`.
This first run used Swift 6 language mode without an explicit default actor
isolation; the runner now also requests the app's `MainActor` setting.

Evidence pins for the first hosted pass:

- PR head: `5fe90e99f71e9065703c592dbbba537f1c4cc996`.
- Tested merge commit: `cca35181f3906ba084ba3adfa67edebc7513c926`.
- Base: `ddd2386e74db0195c83e5695011fb33603273b8a`.
- Production policy SHA-256: `21178e38e4106d6f297692e70d93ebc3b568a4ae74c1462f57cae629a439ec37`.
- Regression source SHA-256: `34088d0b7e64f9107ca5ccabdb5de76f07428c41dff6a39ea9b0db4b7fc7a676`.

Native build/tests and installed-app observations have not run. Python syntax,
diff hygiene and independent source review passed, but do not substitute for
native compilation/execution. Keep #270 open until the required build and app
checks are reviewed, and keep #157 open for broader installed confinement.
