# SwiftLM management and external inference

The embedded app owns the management client. Start Embedded creates the service and retains its in-process reference. A port conflict is a startup failure. A listener on the expected port cannot supply the app with a management session. Use the app that owns the service to import, install, validate, launch and stop. The external developer key cannot perform these operations.

On the IPv4 loopback listener, GET /app/v1/health returns only a static status. GET /v1/models and POST /v1/chat/completions, /v1/embeddings and /v1/responses need a Bearer developer key. All other HTTP requests, including management and metrics, return 403. Missing or invalid authorization returns 401. Duplicate Authorization headers are invalid. No eligible running engine or multiple eligible engines cause a refusal. An inference request cannot start an engine. Engine credentials are independent of the developer credential.

## Recovery

SwiftLM stores a generic password under com.advatarsystems.SwiftLM.external in the system Keychain, scoped by the hash of the standardized installation root. The owner can retrieve the credential using Keychain Access and compare its SHA-256 fingerprint with the app. The CLI prints the fingerprint only. Never put the credential in logs or command arguments. SQLite stores only hash, preview and issuance metadata. On first upgrade a legacy hash without a Keychain entry results in a fresh credential. An unreadable entry or failed Keychain write prevents startup.

Restart with the same application identity and root to retain the current key. For the standalone service, stop it and run swiflm-control-plane --rotate-developer-key using the same account and root. Update authorized clients from Keychain. The flag replaces the item during bootstrap, before binding the port. Restart the owning host if port binding fails. A process retaining a previous key refuses it after replacement. The sandboxed app can use a different root. The CLI does not rotate another installation's key.

## Verification

From swift/Packages/SwiftLM run swift test --jobs 2. On 20 December 2026 arm64 macOS, the four reported test groups passed 37, 5, 2 and 1 cases. These include a disposable Keychain create/reopen/update/delete, database restart, old-host refusal, missing or malformed storage, duplicate headers, real loopback access separation, warmed fixture inference and cold-engine refusal. Fixtures use synthetic data and injected runtime adapters. No downloaded model, production client, real deployment or hardware-backed custody was qualified.

The signed dBrowser macOS arm64 test build passed all nine focused local-model tests, repeated after the final admission changes. Use the locked UI kit and gateway SDK revisions listed in #181 and the blst submodule at d29fef46. From the Browser root run the following command.

```sh
xcodebuild test -jobs 2 -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution -skipPackageUpdates -parallel-testing-enabled NO $(sed -nE 's/.*@Test func ([A-Za-z0-9_]*(localLLM|LocalLLM|SwiftLM)[A-Za-z0-9_]*)\(.*/-only-testing:dBrowserTests\/dBrowserTests\/\1()/p' swift/dBrowser/dBrowserTests/dBrowserTests.swift)
```

The SwiftLM HTTP listener and the private backend worker are different boundaries. This evidence covers the control plane. It does not establish separate process isolation for the Python MLX worker.
