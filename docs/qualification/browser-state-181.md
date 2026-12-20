# Local state and signed macOS verification · 20 December 2026

The production scene supplies a device-only Data Protection Keychain store. Four versioned items hold explicit bookmarks, installation dates by app ID, MCP settings (including sensitive argument, environment and header fields), and the latest 50 transfer receipts. The app requests only its own bundle access group. No credential fallback to defaults or files exists. Connected status, running apps, previews, wallet keys and wallet connection state are never restored from these records.

Removing a bookmark, uninstalling an app and removing a server update their records. Disconnecting a wallet retains its audit history. An unreadable or newer record is protected from writes for that launch. A warning indicates storage failure. A legacy unwrapped list can be upgraded in place. The prior session-only implementation left no persisted records to recover. This change does not synchronize edits between concurrent windows.

## Reproduction

Base e35bf42ab19b63fb1bd2c675a608b4608f30719e, macOS arm64, Xcode 27.3. Use sibling UniversalInteractionKit 41f8d982 and gateway SDK 555092ca, the locked Swift packages and the pinned blst submodule d29fef46. Keep normal signing enabled.

```sh
tests=swift/dBrowser/dBrowserTests/dBrowserTests.swift
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser \
  -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution \
  -skipPackageUpdates -parallel-testing-enabled NO \
  -only-testing:dBrowserTests/ActiveChainSemanticSandboxTests \
  -only-testing:dBrowserTests/DurableStateTests \
  $(sed -nE 's/.*@Test func ((a2ui|macOS27|advantageScorecardTracksLocalDeveloper|mcpConfiguration|mcpServerBlockchain|runtimeBridgeValidatesMCP|runtimeBridgeWalletExplorer|browserViewModelSurfacesMCP|llmGateway|swiftLLMConversationUsesLLMGateway|bittorrentRouting|builtInVPN|runtimeBridgeSurfacesBuiltInVPN|torrentNavigationUses|developerWorkflow|runtimeBridgeWalletPolicy)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' "$tests")
```

Initial attempts encountered an incompatible sibling UI kit, missing submodule and test helper actor isolation. The first 43-test run failed the real isolated Keychain save. Adding the app's own access group fixed that failure. The expanded run passed 51 Swift Testing cases across three suites with no skips. The Keychain case used a random test service, read the updated synthetic record through a new store and deleted only that item. Remaining restart cases reconstruct objects with isolated storage. No full app termination, simulator, live payments or external provider qualification was performed.

## Integration preview

The original overlap with #291 at RuntimeBridge and STATUS was resolved by relocating the configuration declaration and task entry. An isolated export of the Swift tree produced by git merge-tree --write-tree 16797349b18bd012815faf0b6899e63ec376b8fa da9a10bd83901bc55958ef4d89cf6ff0fa44541e (tree 87e88da9a6528a8f63468657f5700c3b9426fdd2) passed 63 signed macOS arm64 tests, no skips or failures. Use the same locked dependencies, pinned blst and this selection. No main branch was changed by the preview.

```sh
export D="$PWD/swift/dBrowser/dBrowser"
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO -only-testing:dBrowserTests/ActiveChainSemanticSandboxTests -only-testing:dBrowserTests/DurableStateTests $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(localLLM|LocalLLM|SwiftLM|onDeviceCopilot|a2ui|macOS27|advantageScorecardTracksLocalDeveloper|mcpConfiguration|mcpServerBlockchain|runtimeBridgeValidatesMCP|runtimeBridgeWalletExplorer|browserViewModelSurfacesMCP|llmGateway|swiftLLMConversationUsesLLMGateway|bittorrentRouting|builtInVPN|runtimeBridgeSurfacesBuiltInVPN|torrentNavigationUses|developerWorkflow|runtimeBridgeWalletPolicy)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' "$D/../dBrowserTests/dBrowserTests.swift")
```
