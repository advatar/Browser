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

## 21 December 2026 local continuation

The earlier unrun native component checks now have local results. Main e35bf42ab19b63fb1bd2c675a608b4608f30719e and prior #271 head 538b08d9ab8d4be131b648ba7edc91a9448c4526 were reconciled in 5c6860c. Preserved both STATUS sections and the workflow byte-for-byte. At 76483a23425ab4639dcbad3fd11548aaf0efcfb3 the UI delegate is assigned before the navigation delegate, response and download callbacks are separated from the publisher, and the A2UI link callback no longer conflicts with the device-backed store. No change to URL policy, popup or download refusal.

M5 Max, macOS 27.3, Xcode 27.3, Swift 6.4.4, Python 3.15.2. Local signed app tests passed twice (same five checks before and after the A2UI declaration move). The policy runner passed 132 assertions, seven callbacks and 25 refused inputs. Both final commands exited 0. Use pinned blst d29fef46, UniversalInteractionKit 41f8d982 and gateway SDK 555092ca as in #289.

```sh
python3 scripts/test_browser_web_navigation_policy.py
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO -only-testing:dBrowserTests/BrowserWebNavigationPolicyIntegrationTests -only-testing:dBrowserTests/CometParityGapTests/nativeWebLinksUseTheExistingTabAndPreserveSemanticURLParts\(\) -only-testing:dBrowserTests/CometParityGapTests/nativeWebLinksRefuseBeforeSearchRuntimeOrNavigationStateChanges\(\) -only-testing:dBrowserTests/CometParityGapTests/refusedManualWebAddressSettlesWithoutStartingALoad\(\)
```

The [five-PR preview](https://github.com/advatar/Browser/issues/170#issuecomment-7880069363) plus this branch passed 114 tests in six suites with zero failures or skips, including a nonpersistent WKWebView. These counts overlap. Apply git diff --binary e35bf42 76483a2 -- swift via git apply --3way --cached on the preview tree 20a7f193d27c9787c3e17aeec872d1614c7cdc65. Verify Swift subtree 68ee980e56dc6c4a3cdf1c1e086cde3b14aa201c. Run from the exported root

```sh
export D="$PWD/swift/dBrowser/dBrowser"
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO -only-testing:dBrowserTests/ActiveChainSemanticSandboxTests -only-testing:dBrowserTests/DurableStateTests $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(localLLM|LocalLLM|SwiftLM|onDeviceCopilot|a2ui|macOS27|advantageScorecardTracksLocalDeveloper|mcpConfiguration|mcpServerBlockchain|runtimeBridgeValidatesMCP|runtimeBridgeWalletExplorer|browserViewModelSurfacesMCP|llmGateway|swiftLLMConversationUsesLLMGateway|bittorrentRouting|builtInVPN|runtimeBridgeSurfacesBuiltInVPN|torrentNavigationUses|developerWorkflow|runtimeBridgeWalletPolicy)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' "$D/../dBrowserTests/dBrowserTests.swift") $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(avigation|addressAutocomplete|AddressDraft|Recent|pageSnapshotsUpdateSmartHistory|smartHistoryRecall|viewModelLoadsFeaturedIPFS|navigatingHome|unresolvableAddress)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' swift/dBrowser/dBrowserTests/dBrowserTests.swift) -only-testing:dBrowserTests/WebDocumentTests $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(llmConversation|llmContext|llmPageContext|[Cc]ompression|freshCopilot|sensitiveDOM|oversizedCompatibility|relatedCopilot|priorNavigationSnapshot|snapshotOnPrevious|providerRequestsBoundMemory|runtimeBridgeForwardsRendered|llmChatModelSwitch)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' swift/dBrowser/dBrowserTests/dBrowserTests.swift) -only-testing:dBrowserTests/BrowserWebNavigationPolicyIntegrationTests -only-testing:dBrowserTests/CometParityGapTests/nativeWebLinksUseTheExistingTabAndPreserveSemanticURLParts\(\) -only-testing:dBrowserTests/CometParityGapTests/nativeWebLinksRefuseBeforeSearchRuntimeOrNavigationStateChanges\(\) -only-testing:dBrowserTests/CometParityGapTests/refusedManualWebAddressSettlesWithoutStartingALoad\(\)
```

No external handler, installed-device, live model or OS confinement qualification. Loopback pack service unavailable during tests. Independent review and hosted checks still required. No workflows changed or dispatched.

### Separate baseline diagnostics

[Prior CI](https://github.com/advatar/Browser/actions/runs/48266005775) failed formatting, Ubuntu tests, runtime frontend installation and security audit. Rust formatting reproduced on five unchanged files (#294). The frontend is a gitlink. Plain checkout left its package manifest absent. On a disposable archive of orbit-shell-ui d64882e0980dfde57766262df4859620cceb90c1, npm ci --offline --no-audit --no-fund --ignore-scripts installed 498 packages. A max-only worker setting failed before collection. With npm run test -- --minWorkers=1 --maxWorkers=1, Node 26.14.0 passed 62 and failed five with unavailable localStorage. A Homebrew Node 22 probe failed loading libsimdjson. The separately installed Node 22.23.3 passed all 67 tests in 17 files on the same dependencies. npm run build passed under both working runtimes. Hosted Node 18, Ubuntu tests and audit were not rerun. CI skipped.
