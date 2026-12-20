# Navigation outcomes for Browser #182

Base e35bf42ab19b63fb1bd2c675a608b4608f30719e. Local signed arm64 macOS 27.3, 2026-12-20 UTC. Use the dBrowser sibling packages and initialized blst submodule as in the state qualification for #181.

The initial focused selection passed 21 tests. Expanding coverage exposed one failure in 24 tests. staleRuntimeResolutionCannotReplaceNewerNavigation expected one web load revision. Incrementing the revision for every native request broke this invariant. Only web requests advance that counter now. Callback admission also checks the current tab is still a loadable web destination outside native search.

The corrected selection passed 24 tests in two suites, zero failures or skips. The nonpersistent WKWebView loaded synthetic HTML with an in-memory base URL and observed pushState and a title change after one finished document. Other checks exercise model updates. No third-party site or signed-in profile was used.

From the repository root run

```sh
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(avigation|addressAutocomplete|AddressDraft|Recent|pageSnapshotsUpdateSmartHistory|smartHistoryRecall|viewModelLoadsFeaturedIPFS|navigatingHome|unresolvableAddress)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' swift/dBrowser/dBrowserTests/dBrowserTests.swift) -only-testing:dBrowserTests/WebDocumentTests
```

New windows, download handling, unified native and web back-forward navigation, overlap with #271, iOS and independent review remain open. Hosted CI was skipped.
