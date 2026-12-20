# Local Copilot execution · Browser #183

Base [#290](https://github.com/advatar/Browser/pull/290) at ed3c7fb088c90684107dad6939838dc1b84347a3. The executor contract is Python MLX Native text chat through the embedded SwiftLM service. The Swift package compatibility label alone says nothing about runtime availability.

The existing Gemma slot is available only with a healthy embedded host, the exact recommended source, an eligible validation report and one warm matching mlx-native engine. Start Embedded, import, validate and warm are separate user actions. Selection grants no installation, warmup or alternate provider permission. Registry refresh rebuilds availability. The trusted service checks the current developer authorization, selected process, validation and model both before and after inference. Tool-enabled launches are refused. Engine HTTP uses isolated session storage and refuses redirects. A stopped or replaced process, cancellation, stale authorization, ambiguous identity or invalid response yields no assistant result.

## Reproduction on macOS arm64

From swift/Packages/SwiftLM run swift test --jobs 2. On 20 December the four groups passed 37, 5, 2 and 1 tests. The model-rewriting test uses a disposable Python HTTP process, synthetic response and injected adapter. It exercises actual import, validation, launch, private request, response binding, denied redirect, stop and stale instance refusal. It does not load model weights.

From the Browser root use the pinned setup in [#184](swiftlm-184.md) and run the focused native suite.

```sh
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(localLLM|LocalLLM|SwiftLM|onDeviceCopilot)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' swift/dBrowser/dBrowserTests/dBrowserTests.swift)
```

The native tests use an injected manager to check availability, state changes, cancellation and refused stale completion. This qualification does not demonstrate actual Gemma inference, Python worker isolation, absence of all subprocess egress or end-to-end inference from the installed application. No model was installed or downloaded for this run.

Signed native macOS test result on 20 December was 12 passed with zero failures and zero skips. The unchanged unavailable-executor test also passed.
