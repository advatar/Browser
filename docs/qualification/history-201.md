# Browser #201 bounded history projection

Local run app201 on 2026-12-20 UTC. Base e35bf42ab19b63fb1bd2c675a608b4608f30719e. M5 Max, macOS arm64 27.3, Xcode 27.3, normal signing. Use pinned sibling packages UniversalInteractionKit 41f8d982 and gateway SDK 555092ca, locked packages and blst d29fef46.

The Copilot renderer converts the existing conversation ledger to message strings. It renders the current snapshot, related pages and approved citations separately. The provider boundary already checks the exact ordered source IDs of a committed summary. This change keeps the existing summary, provider reserves and retention logic.

Because every remaining message appears verbatim and this estimator counts UTF-8 bytes, a remaining message byte sum above budget guarantees the full prompt cannot fit. After a failed exact check, consume at most 16 messages per batch while that lower bound still exceeds budget. Preserve the last two messages. At the boundary repeat the exact check, including any selected artifact. Revisit this bound if the estimator or message formatting changes.

25 tests passed with no skips or failures. The new synthetic comparison uses both one-step and default batch selection on seven history lengths through 51 mixed Unicode messages. It compares the prompt and both ordered ID lists. Existing tests cover initial and memory-expanded committed artifacts, stale snapshots, model switching and approval. Reproduce from the repository root

```sh
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(llmConversation|llmContext|llmPageContext|[Cc]ompression|freshCopilot|sensitiveDOM|oversizedCompatibility|relatedCopilot|priorNavigationSnapshot|snapshotOnPrevious|providerRequestsBoundMemory|runtimeBridgeForwardsRendered|llmChatModelSwitch)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' swift/dBrowser/dBrowserTests/dBrowserTests.swift)
```

Hosted CI skipped. This is a renderer change only. It introduces no provider cache, persistence or approval path. Screenshot references, portable episode lineage, restart, dynamic-page and matched benchmark evidence remain open. No measured efficiency claim.
