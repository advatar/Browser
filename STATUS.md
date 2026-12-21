## Poppy signed-out fixture — #216

- [x] Implement delegated ES256 signed-out requests scoped to a configured offer endpoint. Qualify signature, delegation, audience, freshness, replay and company-specific identities with ephemeral local fixture keys.
- [x] Add bounded read-only fixture offers, advertised OpenAPI contract checks and conservative local seating-preference ranking.
- [x] Expose the local sample preview in Copilot using governed OpenMind recall. Display explicit query fields, memory status and preference matches. Unavailable, denied and step-up-required memory preserve provider order.
- [x] Verify 14 focused tests with `python3 swift/dBrowser/scripts/test-poppy.py` and build the macOS app. All 14 also passed in the macOS arm64 test target with zero skips on Swift tree c8f11608 and the #203 package revisions.

Production identity publication, persistent identity storage, live providers, clinical authorization and account access remain subsequent work. This preview uses an offline provider and in-memory fixture identities.

## Poppy read-only integration — #214

- [x] Discover and show advertised Poppy 1.x channels in Copilot for the current HTTPS site. Verified five discovery tests, including a URLSession fixture that checks the outgoing request.
- [x] #215 macOS arm64 build-for-testing and all five native discovery tests passed on Swift tree 99bb56d9 with the #203 package revisions.
- [x] Add offline signed-out offer lookup and governed local OpenMind ranking (#216).

## Private-overlay test configuration (#247)

- [x] All four routing tests passed with explicit local adapter fixtures. The disabled-default recorder also passed. Xcode reported five passes and zero skips on macOS.
- [x] #203 macOS build-for-testing passed with the MainActor recorder and #247 fixtures on Swift tree 470178fa. Used UniversalInteractionKit 41f8d982 and gateway SDK 555092ca with the committed Package.resolved unchanged. The current local UI kit requires a different A2UI revision.

## #282 — GUI dependency compatibility

- [x] #250 Playwright 1.65.2 and its test runner passed frozen npm and pnpm workspace and standalone installs, the GUI unit test and production builds on Node 24.19.0. Six Chromium tests passed against orbit-shell-ui d64882e.
- [x] #254 and #281 Vitest, UI and coverage 5.0.5 passed all four frozen install, build, unit, UI startup and coverage checks. Six Chromium checks passed on the npm workspace.
- [x] #252 and #283 GUI Vite 8.4.1 and 8.4.4 passed the same four install checks and six Chromium cases with #280 workspace semver 7.8.6. The GUI now uses 8.4.4. Root npm retains Vite 6.4.6 for other consumers.

## Embedded wallet test isolation (#251)

- [x] Mocked wallet tests use per-fixture seeds. The disposable-account Keychain integration test and all 348 macOS unit tests passed with #218 integrated, including the view-model case that explicitly enables its local overlay fixture.

## Pinned principal vector (#176)

- [x] Bound principal-v1 to the source and envelope SHA-256 digests at ActiveChain 2befc06b. The real 288-byte vector passed and unpinned or substituted envelopes were refused. All 12 sandbox tests passed.

## Governed web-link handoffs (#270)

Tracking: [Browser #270](https://github.com/advatar/Browser/issues/270).

- [x] Route native source/documentation links through the existing embedded-browser admission instead of the app's system opener.
- [x] Share strict HTTP(S) URL admission across native link routing and WebKit navigation; refuse custom handlers, unsupported responses, download conversion and new windows without an app-owned OS-opening fallback.
- [x] Preserve the separately constructed HTTPS Google OAuth handoff; it is outside this browser-confinement claim.
- [x] Add a runner compiling the exact production Foundation policy, plus five authored native component integration tests, using inert URLs only.
- [x] Record scope, commands and host limits in [the qualification note](docs/qualification/270-governed-web-link-handoffs.md). Python runner syntax and diff hygiene pass. The initial local Swift run was blocked (exit 69, no Swift compiler). The signed macOS follow-up is recorded below.
- [x] Compile and execute the production Swift policy on hosted macOS: [132 assertions passed](https://github.com/advatar/Browser/actions/runs/48265437469/job/148169534431) with Apple Swift 6.3.3. This observes the Foundation policy and navigation callback only, with no native handlers exercised.
- [x] Execute/review the macOS app build and five native component tests on a prepared host with the required sibling packages. A clean hosted checkout lacks these dependencies, including a private package inaccessible to the default repository CI token.
- [ ] Qualify installed macOS/iOS handoffs, including HTTP(S) Universal Links and the external OAuth exception. Broader cross-application enforcement remains [Causal #157](https://github.com/advatar/Causal/issues/157).
- [x] Reconcile navigation delegates with #292 and verify the merged source on signed arm64 macOS.

## GUI test runner upgrades (#245)

- [x] Vitest 4.1.11 passed the browser storage regression, V8 coverage, HTTP test UI and Vite build checks in npm and pnpm workspace and standalone installs on Node 26.10.0.
- [x] Vitest 5.0.4 passed the same four install checks on Node 24.23.0, including refusal of unauthenticated UI requests and an authenticated UI load. Both GUI layouts passed the TypeScript and Vite production build. The storage test also passed on Node 26.

## GUI DOM environment (#244)

- [x] Verified jsdom 30.1.3 and undici 8.14.0 in four frozen installs on Node 24.23.0. Workspace and standalone GUI installs with npm and pnpm each passed the Vitest DOM event and loopback document checks and built with Vite. All 24 mobile fixture tests passed and the pinned Orbit runtime built.

## Workspace Rollup resolution (#243)

- [x] Built the GUI with Vite 6.4.6 and Rollup 4.69.3 after frozen workspace installs with npm and pnpm. Both installs passed 24 mobile fixture tests.

## GUI build dependency (#239)

- [x] Built the legacy GUI with Vite 6.4.6 in four frozen installs (workspace and standalone GUI with npm and pnpm). The pinned Orbit runtime built and all six Chromium history and navigation cases passed.

## Dependency lockfile consistency (#233)

- [x] Fresh npm and pnpm installs resolved and exercised all five dependency upgrades. Both built the GUI and passed all 24 fixture tests. Chromium passed all five history tests.

## #219 — Current authorization for fixture mutations

The shared mutation handler requires a current exact grant for autosave, Submit and receipt replay. Local Node and desktop WebKit tests compared complete independent oracle snapshots before and after refusals.

# Status

## Mobile browser acceptance fixture — #209 (2026-11-06)

- [x] Add owned synthetic source/form pages with input-triggered autosave and stable mobile browser selectors.
- [x] Bind fixture operations to exact inputs; test replay, conflicts, stale revisions and response loss after commit.
- [x] Keep provider readback behind a separate read-only oracle credential; bound inputs/state and test isolation.
- [x] Add explicit fixture commands, focused CI and actual-HTTP regression tests.
- [x] Publish scoped source and verification evidence for review on `feat/209-mobile-browser-fixture`; the published tree matches the locally tested source.
- Local verification: Node v24.22.1; `npm run check:mobile-browser-fixture` and all 21 tests in `npm run test:mobile-browser-fixture` pass. Workflow YAML parses; independent code review found no remaining fixture-scope blocker.
- Native WebKit and iOS simulator/device qualification are tracked in [#210](https://github.com/advatar/Browser/issues/210). App suspension and real authorization integration remain unqualified by this fixture.

## Shared A2UI layer — #202 (2026-10-14)

- [x] Pin `a2ui-swift` to the shared `advatar/a2ui-swift@57d4244` (UIK UniversalA2UI, advatar/UniversalInteractionKit#89); drop the orphaned upstream `c98cdcc` pin and swift-foundation-icu.
- [x] Link `UniversalA2UI` and render the A2UI token preview with the shared theme.
- [x] dBrowser app builds on macOS against the fork pin (`xcodebuild build`, scheme dBrowser). The unit test target does not compile because of a pre-existing actor-isolation error in `dBrowserTests.swift:27`, unrelated to this change and tracked separately, so no unit tests ran.

## Strawberry Gap Closure

- [x] Add smart-history recall in the Rust backend and expose it to the runtime UI.
- [x] Add scheduled Agent App workflows with persistence and a background runner.
- [x] Add a concurrent-runs surface in the Copilot UI for multiple active/recent runs.
- [x] Update validation and AI/docs metadata for the new workflow surface.
- [x] Run the full relevant Rust and frontend test suites.

## Current Status

- dBrowser is now a native Swift app under `swift/dBrowser`.
- `docs/ARCHITECTURE.md` is the canonical current architecture and implementation plan.
- Deprecated Rust/Tauri planning, validation, review, and roadmap documents have been moved to `archive/deprecated-documents/`.
- Current validation uses the Swift/Xcode build and focused Swift test lane documented in `README.md`.
- Swift wallet and blockchain explorer parity foundation is implemented, tested, pushed, and #102 is closed.
- Decentralized protocol content-loading work is active under #118-#131; metadata-only adapter registration no longer counts as complete.
- Native decentralized protocol engine bundling now has a manifest-backed readiness contract and local packaging/smoke scripts; user-installed protocol prerequisites are not acceptable as the default path.
- AFMarket A2A peer expert and embedded training surfaces are implemented in Swift, tested locally, pushed, and #113 is closed.

## Active Task

## ActiveChain Downstream Compatibility Upgrade (#187)

Adopt ActiveChain's new dBrowser-facing compatibility contract while keeping
unpublished, unaudited, and network-dependent capabilities fail-closed.

- [x] Reassess current ActiveChain `origin/main` without modifying its dirty local checkout.
- [x] Create the scoped GitHub issue with findings, plan, safety boundaries, and acceptance criteria.
- [x] Re-pin the sandbox to the reviewed ActiveChain revision and wallet ABI v2.
- [x] Add strict verifier, wallet, RPC, light-client, protocol, release, and audit manifest gates.
- [x] Pin the new dBrowser, finality, light-client, and external-anchor vector metadata.
- [x] Add offline verifier-result and development-RPC status validation models.
- [x] Update runtime status and the ActiveChain architecture roadmap.
- [x] Add focused regression coverage for compatibility and trust-boundary failures.
- [x] Run focused Swift tests and the macOS build.
- [x] Commit and push only the scoped changes, then close issue #187 with verification.

Validation notes:

- ActiveChain advanced during verification from `0dbaaa1` to `2befc06`; the
  intervening commits repaired internal finality fixtures and completed the
  workspace strict-Clippy gate without changing the published dBrowser
  contracts or vector files. The final dBrowser pin uses `2befc06`.
- Focused `ActiveChainSemanticSandboxTests` passed 12/12 at the final pin.
- The macOS arm64 `dBrowser` build passed with automatic package resolution and
  code signing disabled. Diagnostics were limited to existing MLX package
  dependency/module-map warnings and the existing unassigned AppIcon child.
- `git diff --check` passed, and the dirty ActiveChain checkout was never
  modified; all upstream inspection used fetched `origin/main` objects.

## ActiveChain Landing Site Refresh (#186)

Update the public web experience to describe the shipped ActiveChain
compatibility boundary without presenting the development sandbox as a
production blockchain integration.

- [x] Create the scoped GitHub issue with copy boundaries, plan, and acceptance criteria.
- [x] Add a concise ActiveChain compatibility signal to the homepage.
- [x] Add a dedicated ActiveChain trust-boundary section to the wallet page.
- [x] Show the development sandbox and denied production capabilities in the architecture view.
- [x] Add focused content assertions for the required development-only qualifiers.
- [x] Run the web test, lint, and production build.
- [x] Commit and push only the scoped changes, then close issue #186 with verification.

Validation notes:

- `npm test` passed the landing-site content assertions, including the required
  ActiveChain development-only, network-disabled, non-finalizing, ABI revision
  1, and denied-capability language.
- `npm run lint` completed with zero errors and seven existing Fast Refresh
  warnings in shared UI primitives.
- `npm run build` produced the Vite production bundle successfully. The browser
  preview connection was unavailable, so responsive layout was source-reviewed
  rather than claimed as an interactive visual verification.
- Landing repository commit `1ac4360` is pushed to
  `advatar/trustless-web-explorer` `main`; this repository pins that revision.

## Mainline Promotion and Worktree Cleanup (#185)

Move the completed dBrowser history from `agent/comet-context-parity` onto the
default branch without rewriting history, while keeping generated Xcode state
out of source control.

- [x] Confirm `main` has no unique commits and the completed branch is a strict fast-forward.
- [x] Audit every dirty path and confirm none contains implementation work.
- [x] Create the scoped GitHub issue with the promotion plan and safety boundaries.
- [x] Preserve the generated Xcode changes outside mainline history.
- [x] Commit and push the initial status record on the completed branch.
- [x] Stop tracking Xcode per-user state and ignore future `xcuserdata` changes.
- [x] Normalize Xcode's stable, serialization-only project object ordering.
- [x] Fast-forward local and remote `main` without force-pushing or creating a merge commit.
- [x] Verify the primary checkout is clean on `main` and reconcile PR #171 plus issue #185.

Validation notes:

- The exact `main` commit `4b3facb` passed the macOS arm64 `dBrowser` build with
  automatic package resolution disabled and code signing disabled.
- Local `HEAD`, local `main`, and `origin/main` matched at `4b3facb`; the
  primary checkout remained clean after the build and ref verification.
- GitHub records PR #171 as merged, with its head `032d035` contained in
  `main`. The pre-cleanup generated Xcode state remains recoverable in
  `stash@{0}`, while the corresponding personal files remain local and ignored.

## Deep Reliability Review

Audit and repair high-confidence browser, SwiftLM, and UI-state defects found
after the embedded-control-plane and Google navigation failures.

- [x] Record the review findings, implementation batch, and structural follow-ups in GitHub.
- [x] Replace URL-based WebKit load ownership with explicit load revisions and settle navigation state on terminal callbacks.
- [x] Correct common local-address parsing, stale Home navigation flags, and tab-close action wiring.
- [x] Prevent stale decentralized-resolution results from overwriting newer navigation.
- [x] Harden SwiftLM HTTP parsing against malformed lengths, duplicate queries, and oversized requests.
- [x] Reject missing local model paths instead of importing them as ready.
- [x] Correct hardware capability probing and remove fabricated live engine telemetry.
- [x] Repair relocated vLLM entrypoints and architecture-specific wheel selection.
- [x] Make embedded-host shutdown stop managed engines and avoid stale active-engine reporting.
- [x] Stop presenting unavailable local Copilot execution and unimplemented MCP transports as successful actions.
- [x] Add focused regression coverage for every repaired boundary.
- [x] Run the SwiftLM suite, focused dBrowser tests, and full macOS build.
- [x] Commit and push only the scoped files, then update all review issues with verification.

Validation notes:

- SwiftLM passed 41/41 tests, including a live loopback listener request; its
  hardware probe reported Apple M5 Max, 40 GPU cores, and 128 GiB memory.
- The complete dBrowser test target passed 341/341 tests with no failures,
  skips, or expected failures.
- The macOS app build and coverage-enabled `build-for-testing` passed. The only
  emitted diagnostic was the existing MLX `Cmlx` umbrella-header warning.
- `git diff --check` passed, and unrelated Xcode project ordering plus
  `xcuserdata` changes remain unstaged.

## Preserve WebKit Form Navigations

Prevent WebKit-owned form submissions and redirects from being replayed as
fresh GET requests when their destination is mirrored into the tab model.

- [x] Create the scoped GitHub issue with diagnosis, plan, and acceptance criteria.
- [x] Mark allowed HTTP(S) navigation destinations as WebKit-owned before model publication.
- [x] Add regression coverage for POST navigation tracking and external URL loads.
- [x] Verify the macOS build. The Xcode test build was attempted but remained
  blocked in the local build service without materializing test work.
- [x] Commit and push only the scoped files.

## Embedded SwiftLM Control Plane Startup

Restore the Local LLM panel's embedded SwiftLM control plane under the macOS
app sandbox so hardware discovery and model import can reach the local service.

- [x] Create the scoped GitHub issue with diagnosis, plan, and acceptance criteria.
- [x] Allow the sandboxed macOS app to host the loopback SwiftLM listener.
- [x] Add focused regression coverage for the required entitlement and action flow.
- [x] Verify the SwiftLM loopback test and macOS build. The focused dBrowser
  test runner remains blocked in Xcode while waiting for workers to materialize.
- [x] Commit and push only the scoped files.

## ActiveChain Wallet ABI Compatibility Reassessment (#177)

Reassess the pinned ActiveChain wallet ABI revision 1 metadata and keep the
integration explicitly development-only, network-disabled, and non-finalizing.

- [x] Create the scoped GitHub issue with findings, plan, non-goals, and acceptance criteria.
- [x] Fail closed on unsupported wallet ABI revisions and production-certified configurations.
- [x] Make runtime status explicitly say development-only and no finality.
- [x] Add focused coverage proving wallet signing, node operation, and network ingress remain disabled.
- [x] Verify focused Swift tests and the macOS build.
- [x] Commit and push only the scoped changes.

Verification:

- Focused `ActiveChainSemanticSandboxTests` passed 9/9.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-activechain-wallet-abi-tests CODE_SIGNING_ALLOWED=NO` passed.
- The test lane emitted only the existing MLX `Cmlx` umbrella-header warning.

## ActiveChain Phase 1: Runtime Trust Status (#175)

Expose the network-disabled semantic sandbox through the existing chain-trust
runtime status without changing wallet, signing, broadcast, or finality behavior.

- [x] Create the scoped GitHub issue with scope, non-goals, and acceptance criteria (#175).
- [x] Add the pinned ActiveChain development summary to runtime chain-trust status.
- [x] Add focused runtime-status coverage for revision, protocol, and no-finality labeling.
- [x] Verify the focused test lane and macOS build.
- [x] Commit and push only the scoped changes.

Validation notes:

- Focused `ActiveChainSemanticSandboxTests` passed 5/5.

## ActiveChain Phase 2: Pinned Local Vector Verification

The maturity review approved a narrow local-verification slice against the
ActiveChain development fixtures. This remains network-disabled and must not
claim production finality or node readiness.

- [x] Create an immutable fixture manifest pinned to ActiveChain revision and hashes.
- [x] Verify canonical vector envelopes locally with strict version and trailing-byte rejection.
- [x] Add malformed, tampered, wrong-version, and trailing-byte regression tests.
- [x] Surface verification provenance and failure reasons through the existing runtime status boundary.
- [x] Focused test invocation completed; full runtime-status wiring remains the next slice.
- Existing chain-trust state behavior was unchanged; only the status text gained the sandbox summary.

## ActiveChain Phase 1: Semantic Sandbox (#174)

Begin the first maturity-approved ActiveChain integration as a network-disabled
semantic compatibility boundary. This slice must preserve explicit provenance
and must not imply finality, signing, settlement, or node operation.

- [x] Reassess ActiveChain schemas, vectors, implementation status, and recent PQ transport/consensus work.
- [x] Confirm Phase 1 is appropriate while consensus, light-client, and production economics specifications remain incomplete.
- [x] Create the scoped GitHub issue with scope, non-goals, and acceptance criteria (#174).
- [x] Pin the exact ActiveChain revision and protocol version used by the sandbox.
- [x] Add network-disabled Swift semantic compatibility models and capability boundaries.
- [x] Add representative pinned vector metadata and fail-closed unsupported-version handling.
- [x] Add unit tests for pinning, provenance, denied side effects, and representative vectors.
- [x] Verify focused Swift tests, macOS build, and scoped diff hygiene.
- [x] Commit and push only the scoped Phase 1 changes.

Validation notes:

- Focused `ActiveChainSemanticSandboxTests` passed 4/4.
- The test build passed with only existing MLX umbrella-header/dependency warnings.

## ActiveChain Integration Roadmap (#173)

Preserve a maturity-gated path for making ActiveChain dBrowser's native
verifiable trust layer without presenting the current semantic devnet as a
production distributed chain.

- [x] Assess the alignment between ActiveChain primitives and dBrowser's agent, wallet, approval, receipt, AFMarket, and local-verification boundaries.
- [x] Create the GitHub issue with architecture direction, phases, maturity gates, safety invariants, validation requirements, and non-goals (#173).
- [x] Document the phased semantic-sandbox, verifier, remote-devnet, light-client, local-full-node, and ecosystem integration roadmap.
- [x] Define the ActiveChain normative-specification and implementation gates required before each dBrowser trust claim.
- [x] Keep validator operation outside the normal browser feature set and full-node operation in an optional separate process.
- [ ] Begin Phase 1 only when ActiveChain canonical schemas and vectors required by the semantic sandbox are declared stable enough for downstream integration.
- [ ] Begin production light-client work only after consensus, finality, validator reconfiguration, data availability, state sync, checkpoints, upgrades, and network conformance are normative and interoperably tested.

Roadmap: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#activechain-integration-roadmap)

Validation notes:

- `git diff --check` passed for the scoped documentation changes.
- The documented ASCII scan reported only pre-existing non-ASCII punctuation elsewhere in the canonical docs/status files; the new roadmap uses ASCII text.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-activechain-roadmap-build CODE_SIGNING_ALLOWED=NO` passed.

## Complete Documented Comet Parity Gaps (#172)

Close every remaining gap listed in the Copilot architecture section while preserving the fresh-context, privacy, prompt-budget, and explicit-provider boundaries from #169.

- [x] Translate every gap in `docs/ARCHITECTURE.md`'s LLM conversation and page-automation section into executable acceptance and safety criteria.
- [x] Create umbrella issue #172 with scope, implementation plan, non-goals, and validation requirements.
- [x] Add persistent multi-conversation selection plus streamed presentation, bounded file attachments, regenerate, boundary labels, and explicit run states.
- [x] Add linked context-summary artifacts for model-window compression without silently discarding source history.
- [x] Add AI-native research search sessions with bounded cited sources, synthesis, and research-ledger persistence.
- [x] Add truthful Gmail/Calendar-style connector configuration, scoped permissions, and approval-gated action proposals without bundled credentials.
- [x] Add an explicit voice-permission/recording/transcript lifecycle that never auto-submits speech.
- [x] Add inline assistance from an audited, bounded current-page text-selection capture.
- [x] Convert provider tool calls into allowlisted tab/navigation-bound proposals that require approval before typed automation execution.
- [x] Execute persisted saved-workflow schedules observably while preserving fresh context and every normal approval boundary.
- [x] Add explicit, visible, one-tab-at-a-time inactive-tab live capture without background capture or trace-minimized-tab leakage.
- [x] Add focused unit coverage for each capability and adversarial boundary.
- [x] Replace the remaining-gap documentation with precise shipped behavior and honest external-configuration limits.
- [x] Pass focused/full Swift tests, macOS build, parse/diff hygiene, and an independent release audit.
- [x] Commit only scoped files, push the branch, update #172, and update draft PR #171.

Validation notes:

- `xcodebuild build-for-testing` passed for the macOS app and test bundle on the final production tree; the only output was the pre-existing MLX `Cmlx` umbrella-header warning.
- The complete `dBrowserTests` test bundle passed 323/323 tests with no failures, skips, or expected failures, including the Keychain-backed wallet tests and all `CometParityGapTests`.
- Focused release regressions passed for buffered router normalization, one-time WebKit ownership, source-only quarantine, exact initial/post-memory artifacts, frozen concurrent-run context, local-MLX fail-closed behavior, durable connector mutations, and idle workflow scheduling.
- `xcrun swiftc -parse` passed for every app and test Swift file, `git diff --check` passed, and an independent final audit reported no remaining P0/P1 finding.

## Comet Context Parity: Copilot Sidecar And Fresh Multi-Tab Grounding (#169)

Start the Comet-parity build-out with the browser/assistant context boundary: keep the page visible beside Copilot, guarantee fresh active-page grounding before inference, and make every related tab an explicit bounded opt-in.

- [x] Audit the current Swift sidecar, snapshot timing, multi-tab, provider-context, and privacy gaps against Comet.
- [x] Create the GitHub issue with scope, non-goals, implementation plan, safety rules, and acceptance criteria (#169).
- [x] Add current-URL-bound per-tab snapshot caching, invalidation, and trace-minimized tab exclusion.
- [x] Add a queued fresh-context run lifecycle that cannot invoke a model until its matching active-tab snapshot succeeds.
- [x] Bind captures to a navigation generation, own their timeout in the view model, and reject cancelled or replayed results.
- [x] Reject never-issued snapshot and DOM results before they can enter automation history or page-context caches.
- [x] Add explicit selection of at most four cached related tabs and render their labeled excerpts and commitments into provider-neutral context.
- [x] Enforce the effective model prompt budget, bound untrusted memory fields, and keep omitted related-page metadata out of provider prompts.
- [x] Fail closed when contextual prompts would cross the selected model's trust boundary or silently fall back to another provider.
- [x] Surface explicitly selected router or gateway execution failures as failed runs without assistant-message misattribution.
- [x] Keep the browser visible beside Copilot on macOS and regular-width Apple layouts, with a compact-layout fallback.
- [x] Add focused Swift tests for fresh-context waiting, stale-result rejection, cancellation, cache invalidation, related-tab opt-in/caps, prompt rendering, and private-tab exclusion.
- [x] Update architecture documentation with the shipped context behavior and remaining Comet-parity boundaries.
- [x] Verify focused/full Swift tests, macOS build, and scoped diff hygiene locally.
- [x] Commit, push, and open draft PR #171 containing only the scoped parity changes.

Validation notes:

- Focused context, provider-boundary, memory-budget, stale-result, and compatibility regression lanes passed, including the five-test broad-suite hardening lane.
- `xcodebuild build-for-testing -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -disableAutomaticPackageResolution CODE_SIGNING_ALLOWED=NO -jobs 2` passed; this compiled the app and updated test bundle.
- `xcodebuild test-without-building ... -only-testing:dBrowserTests` passed 276/276 executed tests. Eleven pre-existing wallet tests that call Security.framework Keychain APIs were excluded because `SecItemCopyMatching` blocks in the headless runner; they were not reported as passing.
- `xcrun swiftc -parse` passed for every changed Swift file, `git diff --check` passed, and an independent release audit found no remaining P0/P1 correctness or security issue.

## Native Ad And Tracker Blocking (#161)

Add a first-class native ad/tracker blocker to the current Swift dBrowser product so normal WKWebView browsing blocks common ad and tracking requests by default while preserving local/decentralized adapter routes.

- [x] Create the GitHub issue with scope, implementation plan, and verification lane.
- [x] Add a deterministic bundled ad/tracker blocking rule model that can compile into WebKit content blocker JSON.
- [x] Install the compiled content rule list into every native WKWebView before navigation.
- [x] Surface blocker state in the browser UI with default-on behavior and a clear pause/resume control.
- [x] Preserve localhost, private-overlay, and decentralized adapter routes so privacy infrastructure is not blocked as advertising.
- [x] Add focused Swift tests for default state, rule coverage, and local route exclusions.
- [x] Verify focused/full native Swift tests and macOS build locally before committing.
- [x] Commit the scoped implementation locally.
- [ ] Push the web submodule and parent repository commits once GitHub DNS/network access is restored.

Validation notes:

- Focused ad blocker Swift tests passed, including WebKit content rule compilation.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-adblock-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-adblock-build` passed.

## Private Overlay Runtime Completeness (#162)

Review result: dBrowser has first-class private-overlay routing for Tor/.onion, I2P/.i2p, Hyphanet/Freenet keys, ZeroNet, and Lokinet through #154, including fail-closed local adapter routing and trace-minimized tabs. It does not yet have proven full dark-web protocol support because the repo does not bundle/manage every overlay runtime or run end-to-end network smoke tests for each protocol.

- [x] Create the GitHub issue with scope, gap analysis, implementation plan, and verification lane.
- [x] Define runtime-readiness states for Tor/Arti, I2P, Hyphanet/Freenet, ZeroNet, and Lokinet.
- [x] Add adapter health checks for installed, running, reachable, misconfigured, and blocked states.
- [ ] Bundle or manage launch/install paths where licensing and platform constraints allow.
- [ ] Add integration smoke tests that fetch deterministic fixtures through each private-overlay adapter without DNS, search, HTTPS, or clearnet fallback.
- [ ] Update UI/docs/landing claims so private-overlay routing and complete network runtime support are not conflated.

First implementation slice:

- [x] Add a typed private-overlay runtime readiness contract and per-network status snapshot.
- [x] Add deterministic adapter health-check result mapping for configured loopback endpoints.
- [x] Feed readiness into `RuntimeBridge` feature states and private-overlay navigation messages.
- [x] Add focused Swift tests for readiness mapping, disabled/misconfigured states, and feature-state summaries.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally before committing.
- [x] Commit and push the scoped implementation.

Validation notes:

- Focused private-overlay runtime readiness tests passed, including unchecked, blocked, misconfigured, verified, and not-responding states.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-build` passed.

Tor/Arti managed runtime slice:

- [x] Create the GitHub issue with scope, lifecycle plan, and validation lane: #163.
- [x] Add a managed runtime contract for discovering, launching, stopping, and reporting private-overlay runtime processes.
- [x] Add a Tor/Arti profile with deterministic local ports, SOCKS/HTTP health metadata, and no-clearnet-fallback launch policy.
- [x] Feed Tor/Arti managed runtime status into private-overlay readiness without weakening existing fail-closed routing.
- [x] Add focused Swift tests for launch-plan generation, lifecycle status mapping, and bridge readiness summaries.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally before committing.
- [x] Commit and push the scoped implementation.

Validation notes:

- Focused Tor/Arti managed-runtime Swift tests passed, including launch-plan safety, lifecycle mapping, bridge summaries, unsupported-network reporting, and fail-closed onion navigation.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-tor-arti-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-tor-arti-build` passed.

I2P managed runtime and landing-page slice:

- [x] Create the GitHub issue with scope, lifecycle plan, web update, and validation lane: #164.
- [x] Add an I2P managed runtime profile for discovering, launching, stopping, and reporting a local I2P router process.
- [x] Add I2P launch-plan metadata with deterministic local adapter/proxy/control ports and no-clearnet-fallback policy at the dBrowser adapter boundary.
- [x] Feed I2P managed runtime status into private-overlay readiness without weakening existing fail-closed routing.
- [x] Update README, architecture docs, runtime explanations, and `./web` landing/protocol copy to advertise the latest managed runtime functionality honestly.
- [x] Add focused Swift and web content tests for I2P runtime lifecycle and landing-page claims.
- [x] Verify focused tests, full `dBrowserTests`, macOS build, and web test/build locally before committing.
- [x] Commit and push the scoped implementation.

Validation notes:

- Focused I2P/Tor managed-runtime Swift tests passed, including I2P launch-plan safety, router stop-command strategy, lifecycle mapping, bridge readiness summaries, unsupported-network reporting, and fail-closed .i2p navigation.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-i2p-runtime-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-i2p-runtime-build` passed with existing dependency/app-icon warnings.
- `npm test` and `npm run build` passed in `./web`; Vite still reports the existing Browserslist age and chunk-size warnings.

Deterministic private-overlay smoke verification slice:

- [x] Create the GitHub issue with scope, smoke contract, and validation lane: #165.
- [x] Add typed deterministic smoke fixtures for Tor, I2P, Hyphanet/Freenet, ZeroNet, and Lokinet.
- [x] Add a local adapter smoke endpoint request contract carrying fixture URI, digest, adapter id, and no-DNS/no-search/no-clearnet assertions.
- [x] Evaluate smoke responses so verified readiness requires matching network, fixture, digest, and fallback assertions.
- [x] Keep health-only adapters as reachable/running rather than fully verified when fixture evidence is missing.
- [x] Add focused Swift tests for smoke URL construction, verification, fallback blocking, mismatch handling, and health-check integration.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally before committing.
- [x] Commit and push the scoped implementation.

Validation notes:

- Focused private-overlay smoke verifier tests passed, including smoke URL construction, fixture verification, fallback blocking, digest/network mismatch handling, missing-assertion downgrades, and health/smoke result merging.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-smoke-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-smoke-build` passed with existing dependency/app-icon warnings.

Live Tor/I2P private-overlay smoke harness slice:

- [x] Create the GitHub issue with scope, adapter endpoints, and validation lane: #166.
- [x] Extend the repo-owned local adapter service with Tor and I2P private-overlay `/health`, `/smoke`, and native route endpoints on ports 4893 and 4894.
- [x] Implement Tor smoke fetches through SOCKS5 without system DNS, search, public gateway, or clearnet fallback.
- [x] Implement I2P smoke fetches through the local I2P HTTP proxy without system DNS, search, public gateway, or clearnet fallback.
- [x] Validate smoke request metadata and return Swift-compatible smoke JSON that never marks missing runtimes verified.
- [x] Reject native private-overlay requests whose target host is outside the expected `.onion` or `.i2p` boundary.
- [x] Decode chunked HTTP responses from SOCKS5-backed Tor fetches so native content proxying works beyond fixed-length fixtures.
- [x] Add Node tests with local fake SOCKS5 and HTTP proxy fixtures for the live harness.
- [x] Update README/architecture docs with the bounded live-harness claim.
- [x] Verify storage-adapter tests, full `dBrowserTests`, and macOS build locally before committing.
- [x] Commit and push the scoped implementation.

Validation notes:

- `pnpm --filter @browser/storage-adapters build`, `pnpm --filter @browser/storage-adapters lint`, and `pnpm --filter @browser/storage-adapters test` passed with 16 Node tests.
- `./scripts/dweb-engines/smoke.sh` passed, including the new Tor/I2P private-overlay health, fake proxy smoke, overlay-host validation, and SOCKS5 chunked-response tests.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-smoke-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-smoke-build` passed with existing dependency/app-icon warnings.

Landing page update for live private-overlay harness:

- [x] Track the landing page update under #166 alongside the live private-overlay harness scope.
- [x] Update the `./web` hero and protocol surfaces to advertise the Tor/I2P live smoke harness without overstating anonymity or full dark-web coverage.
- [x] Extend web content tests for the live smoke harness copy.
- [x] Run web tests and production build before committing.

Validation notes:

- `npm test && npm run build` passed in `./web`; Vite reported existing Browserslist age and large chunk warnings.
- `git -C web push origin main` passed on retry after network access was restored.
- `git push origin feature/app-intents` passed on retry after network access was restored.

## Mainline Integration For Private Overlay Work (#167)

Merge the completed `feature/app-intents` product branch into `main` without blanket-merging independent dependency-update branches.

- [x] Create the GitHub issue with branch assessment and validation plan.
- [x] Confirm `swiftlm-local-llms` is already present in the visible history and remote Dependabot branches remain independent update branches.
- [x] Fetch origin and fast-forward local `main` to `origin/main`.
- [x] Merge `feature/app-intents` into `main`.
- [x] Run focused validation after the merge.
- [x] Push `main`.
- [x] Comment on and close #167 with commit and validation details.

Validation notes:

- `pnpm --filter @browser/storage-adapters build`, `pnpm --filter @browser/storage-adapters lint`, and `pnpm --filter @browser/storage-adapters test` passed on `main` with 16 Node tests.
- `./scripts/dweb-engines/smoke.sh` passed on `main`.
- `npm test && npm run build` passed in `./web`; Vite reported existing Browserslist age and large chunk warnings.
- `swift test --package-path swift/Packages/BrowserAutomationKit` passed with 5 tests.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-smoke-full-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-private-overlay-smoke-build` passed with existing dependency warnings.
- `git push origin main` passed after one transient SSH retry.
- #167 was commented and closed.

## Design Review Polish For Local Developer Workflows (#160)

Run an extensive code and UX review of the local-first developer workflow automation surfaces, then fix the issues that would weaken a design review without compromising approval-gated mutations or local evidence storage.

- [x] Create the GitHub issue with scope, UX review targets, and verification plan.
- [x] Review the native Copilot developer workflow surface for hierarchy, clarity, responsive density, accessibility, and local-first trust affordances.
- [x] Review BrowserAutomationKit CLI/MCP ergonomics for discoverability, approval-gate clarity, and local ledger presentation.
- [x] Review the `./web` landing page developer workflow promotion for responsive layout, visual quality, command readability, and test coverage.
- [x] Implement scoped UX, copy, and API polish fixes across the native app, package, and landing page.
- [x] Add or update focused tests for any changed functionality or public claims.
- [x] Verify SwiftPM tests, focused/full native Swift tests, macOS build, and web test/build lanes locally before committing.
- [x] Commit and push the scoped app/package/web changes.

Validation notes:

- `swift test` passed in `swift/Packages/BrowserAutomationKit`.
- `swift run browser-automation-kit list-surfaces --ledger /tmp/dbrowser-design-review-workflows.json` printed the four ready local automation surfaces with privacy boundaries.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-design-review-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-design-review-build` passed with the existing `BrowserWebView` `WKNavigationDelegate` signature warning.
- `npm test`, `npm run lint`, and `npm run build` passed in `./web`; lint still reports existing Fast Refresh warnings in shared `ui/*` component exports, and Vite still reports the existing Browserslist age and chunk-size warnings.
- In-app browser visual inspection was unavailable in this session because `agent.browsers.list()` returned no browser backends.

## BrowserAutomationKit Developer Workflow Surface And Landing Page (#159)

Package the local-first developer workflow automation from #158 behind a local SwiftPM library/CLI/MCP boundary and advertise the new developer workflow evidence surface on the public web landing pages.

- [x] Create the GitHub issue with local-first requirements, implementation plan, and verification lane.
- [x] Add a `BrowserAutomationKit` SwiftPM package with shared workflow templates, local ledger persistence, read-safe command API, CLI, and local-only MCP-style JSON-RPC server mode.
- [x] Keep all external mutations behind explicit approval decisions in the package API and expose mutation attempts as blocked local artifacts.
- [x] Add SwiftPM tests for template coverage, ledger persistence, command behavior, local-only server binding, and approval-gated mutation handling.
- [x] Update native Swift tests so packaged MCP and local REPL developer automation surfaces report ready without weakening approval gates.
- [x] Update `./web` landing/capabilities copy to advertise local developer workflow automation and evidence packets.
- [x] Extend web content tests and verify SwiftPM tests, focused/full Swift tests, macOS build, and web test/build locally before committing.

Validation notes:

- `swift test` passed in `swift/Packages/BrowserAutomationKit`.
- Focused developer workflow Swift test passed for packaged MCP/local REPL readiness.
- Full `dBrowserTests` passed.
- Focused UI smoke test was added, but the local macOS UI runner failed to initialize before executing tests because LocalAuthentication reported `System authentication is running`.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `npm test` and `npm run build` passed in `./web`; Vite reported existing Browserslist age and chunk-size warnings.

## Aside-Style Developer Browser Automation (#158)

Build the developer workflow automation described in Aside's 2026-06-22 developer article inside dBrowser's native Swift product boundary while preserving the local-first policy: evidence stays local by default, browser context is bounded/redacted, and external mutations remain approval-gated.

- [x] Inspect the Aside developer article and enumerate the developer workflow categories.
- [x] Compare the workflows against current Swift dBrowser automation, Copilot, MCP, workflow, history, research ledger, and approval-gate surfaces.
- [x] Create the GitHub issue with scope, feasibility notes, and implementation plan.
- [x] Add a Developer Browser Evidence model covering screenshots, DOM/page snapshots, log links, downloaded artifacts, source URLs, timestamps, redaction state, and privacy boundary labels.
- [x] Add local run ledger support for CI triage, PR evidence packets, staging QA, feature-flag audits, monitoring watches, browser-console investigations, animation reference capture, and recurring routines.
- [x] Expose developer workflows through Copilot first and record MCP plus scriptable/REPL-style automation surfaces for BrowserAutomationKit packaging.
- [x] Keep posting comments, changing flags, editing admin consoles, paging incidents, deploy/rollback, billing/database changes, downloads, credentials, and wallet/payment actions behind explicit approval gates.
- [x] Add focused Swift tests for evidence models, approval policy, routine triggers, and Advantage scorecard coverage before expanding UI.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally before committing implementation changes.

## Landing Page Torrent And VPN Promotion (#157, trustless-web-explorer#14)

Advertise the new BitTorrent/WebTorrent privacy-scoped transfer path and built-in VPN client on the public landing page without overstating anonymity guarantees.

- [x] Record the landing-page update task in `STATUS.md`.
- [x] Create the GitHub issue with scope and verification plan.
- [x] Update the landing page hero/feature surfaces to mention torrent transfer routing and built-in VPN support.
- [x] Add or update web tests for the public-facing claim.
- [x] Verify the web test/build locally, then commit and push scoped changes.

## Torrent And VPN Developer Docs Privacy Boundary Clarification (#156)

Make the developer documentation explicit that torrent/VPN privacy work minimizes dBrowser-side traces and enforces local/private routing boundaries, but does not independently guarantee anonymity because OS entitlements, tunnel configuration, and local adapter behavior still matter.

- [x] Record the documentation clarification task in `STATUS.md`.
- [x] Create the GitHub issue with scope and verification plan.
- [x] Update developer documentation for the BitTorrent/WebTorrent and built-in VPN privacy boundary.
- [x] Verify the docs-only change against the local macOS build, then commit and push scoped changes.

## BitTorrent And Built-In VPN Client Support (#155)

Add first-class BitTorrent/WebTorrent handling and a built-in VPN client contract so peer-network activity is explicit, privacy-scoped, and surfaced through the runtime without unsafe fallback.

- [x] Create the GitHub issue with scope, privacy constraints, and verification plan.
- [x] Promote BitTorrent/WebTorrent routing to a privacy-aware local transfer adapter path instead of direct web-seed fallback.
- [x] Suppress browser history, smart-history indexing, bookmarks, snapshots, and Copilot/OpenMind page context for torrent transfer tabs.
- [x] Add a built-in VPN client registry/configuration surface covering WireGuard, IKEv2/IPSec, OpenVPN, and custom packet tunnels with explicit entitlement/runtime availability.
- [x] Surface VPN runtime state and guidance through runtime feature states.
- [x] Add focused Swift tests for torrent routing, trace-minimized torrent navigation, and VPN client availability/configuration.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally, then commit and push scoped changes.

## Private Overlay Dark-Web Protocol Support (#154)

Add first-class support for Tor onion services and adjacent private-overlay protocols while minimizing local traces and avoiding unsafe clearnet fallback.

- [x] Create the GitHub issue with scope, privacy constraints, and verification plan.
- [x] Add an explicit private-overlay protocol registry covering Tor/.onion, I2P/.i2p, Hyphanet/Freenet keys, ZeroNet, and Lokinet.
- [x] Route private-overlay addresses through local/private adapter endpoints only, never through search or implicit HTTPS.
- [x] Suppress browser history, smart-history indexing, and snapshot summary persistence for private-overlay tabs.
- [x] Surface clear runtime notices when a required local overlay adapter is not available.
- [x] Add focused Swift tests for routing, fail-closed behavior, and trace-minimized navigation.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally, then commit and push scoped changes.

## macOS 27 Siri And System Integration (#153)

Add a macOS 27-gated App Intents layer for deeper Siri, Shortcuts, Spotlight, and Apple Intelligence integration while preserving dBrowser privacy boundaries.

- [x] Keep the existing saved-workflow and research-export intents compatible with the current deployment target.
- [x] Add macOS 27-gated foreground intents for opening key dBrowser destinations and starting visible Copilot prompts.
- [x] Add a single main-actor handoff path so intent invocations route into the live browser scene or queue until the scene is ready.
- [x] Keep sensitive data out of Siri/system entity exposure: no browsing history, bookmarks, wallet state, chain state, memory IDs, or conversations.
- [x] Add focused Swift tests for gated availability metadata and app-intent handoff behavior.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally, then commit and push scoped changes.

## LLM Gateway Token Purchase Flow (#152)

Make it easy to buy ZeroK LLM Gateway usage tokens from dBrowser without hand-editing ticket JSON, while keeping wallet/x402 policy receipts and explicit user approval in the loop.

- [x] Add gateway token package discovery and purchase configuration to the Swift gateway service client.
- [x] Route token purchases through wallet/x402 authorization with a bound local receipt.
- [x] Surface token package availability, purchase status, and receipts in the LLM Gateway/Copilot UI.
- [x] Add focused Swift tests for discovery, purchase authorization, policy rejection, and state/UI plumbing.
- [x] Verify focused tests, full `dBrowserTests`, and macOS build locally, then commit and push scoped changes.

Validation notes:

- `swift test` passed in `../ZeroK/zk-llm-gateway/zk-llm-gateway-swift-sdk` after fixing ticket-file persistence and append behavior.
- Focused gateway token Swift tests passed for env config, snapshot package discovery, wallet/x402 purchase, and fail-closed wallet policy rejection.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-llm-gateway-token-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-llm-gateway-token-build` passed.

## ZeroK LLM Gateway Privacy Path (#151)

Wire the ZeroK/LLM Gateway into the native Swift conversation runtime so the reserved LLM Gateway model sends only minimized, redacted context through encrypted SDK envelopes.

- [x] Add the local Swift SDK package and app-side gateway service client.
- [x] Surface gateway configuration, health/model availability, and provider-boundary labels in the model registry/runtime state.
- [x] Route selected LLM Gateway conversation runs through encrypted `/v1/infer` with ticket/token-class controls.
- [x] Add focused Swift tests for configuration, availability, run completion, and conversation selection.
- [x] Verify focused tests and macOS build locally, then commit and push scoped changes.

Validation notes:

- `swift test` passed in `../ZeroK/zk-llm-gateway/zk-llm-gateway-swift-sdk`; the Swift client SDK needed no changes.
- Focused gateway Swift tests passed: `llmGatewayConfigFromEnvironmentEnablesRelayAndTokenClass`, `llmGatewayServiceClientLoadsSnapshot`, and `swiftLLMConversationUsesLLMGatewaySelectedModel`.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-llm-gateway-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-llm-gateway-build` passed.

## Open Issue And Placeholder Closure (#150)

Close the open GitHub issues (#146, #133) and retire actionable temporary markers from active implementation paths.

- [x] Reconcile #146 against current code, close stale review-hardening state, and make every trust-gap marker either implemented or explicitly scoped as production hardening outside the open issue.
- [x] Close #133 by making native protocol engine readiness machine-checkable rather than plan-only.
- [x] Re-scan active Swift/runtime/docs temporary markers and remove vague TODO/FIXME language from production paths.
- [x] Add focused tests for new functionality.
- [x] Verify the focused Swift test lane, full `dBrowserTests`, macOS build, DWeb smoke test, and touched Rust crates locally.
- [x] Commit, push, and close all resolved GitHub issues.

Validation notes:

- Focused Swift tests for Solana vote-root verification and DWeb manifest readiness passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-open-issues-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-open-issues-build` passed.
- `node --test services/storage-adapters/src/handlers.test.mjs` and `./scripts/dweb-engines/smoke.sh` passed.
- `cargo check -p p2p -p afm-node` passed.

## Hyperactive Web Integration — UniversalInteractionKit (#149)

Wire UniversalInteractionKit (the Hyperactive Web navigation/orchestration fabric) into the native Swift app. dBrowser renders UIK's A2UI v0.9 token output with the existing `A2UISurfaceView`; UIK never ships its own UI here. Reference: `Docs/dBrowserIntegration.md` in advatar/UniversalInteractionKit.

Bridge lives in `dBrowser/HyperactiveWeb/`; UIK added as a local SPM package (private repo → relative path `../../../Packages/UniversalInteractionKit`). macOS build verified.

- [x] Add UIK as a Swift package (local reference; switch to a pinned remote when the repo is shared).
- [x] Slice 2 — Adapter bridge: `HyperactiveAdapters` builds UIK `MCPAdapter`s from enabled HTTP MCP servers. (A2A/OpenAPI adapters exist in UIK; factory currently covers MCP.)
- [x] Slice 3 — `DBrowserPolicyKernel`: read-safe runs; side-effecting/sensitive/paid → requireConfirmation gate.
- [x] Slice 4 — `DBrowserArtifactStore`: durable file-backed retention/provenance, now `@MainActor` and mirroring every retained artifact into the personal node's governed memory via `OpenMindMemoryClient.writeback` (best-effort; a no-op until an OpenMind endpoint is configured).
- [x] Slice 5 — `HyperactiveWebCoordinator`: builds the resolver, renders surfaces via `A2UISurfaceEncoder` → `A2UITokenRenderer`, indexes affordances, routes `ResolvedAction` (`capability.follow`/`pay`) back into the resolver. Now wired into navigation: `BrowserViewModel.navigate` probes each web URL via `coordinator.discover`, which fetches `/.well-known/agent-card.json` (native UIK `ServiceCard` or a plain A2A agent card wrapped via `A2AAdapter` + `resolver.registerAdapter`), enters the service, and surfaces the new **Hyperactive Web** panel (`HyperactiveWebPanel` → `A2UISurfaceView`, actions routed to `coordinator.handle`).
- [x] Slice 6 — payments reuse dBrowser's existing X402 stack: `X402Bridge` maps UIK `PaymentRequirements` ↔ `X402PaymentRequirement`/`X402PaymentPayload` ↔ `PaymentAuthorization`. The coordinator's `capability.pay` path routes the 402 through the host's injected `walletAuthorize` (wallet / AgenticPayments approval), then calls `resolver.pay` and retains the receipt. `DBrowserPaymentAuthorizer` still defers the auto path so spends stay user-approved, matching the wallet-spend gate model.
- [x] Slice 7 — `DBrowserIdentityVerifier`: DNS-ID via DNS TXT lookup + node-key shim.
- [x] UIK addition: `CapabilityResolver.registerAdapter(_:)` lets the host grow the transport set as the user navigates (A2A agents discovered at nav time). UIK builds + 56 tests pass.
- [x] macOS build verified (`xcodebuild ... build` → BUILD SUCCEEDED) after every slice.

Closure pass:

- [x] Wire `HyperactiveWebCoordinator.walletAuthorize` from `BrowserViewModel` into the existing wallet/x402 policy path: UIK 402 requirements now preview/sign through the existing wallet policy receipt path, bind to `X402PaymentPayload`, and pass `AgenticPaymentPolicyEngine` x402 review before the resolver receives a proof.
- [x] Add focused Swift tests for x402 bridge mapping and host authorization fail-closed behavior; update the panel-tier assertion for the new Hyperactive Web advanced panel.
- [x] Verify focused tests, full unit tests, and the macOS build locally, then push the scoped Hyperactive Web commits.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-hyperactive-tests` with focused Hyperactive Web x402 `-only-testing` filters passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-hyperactive-tests -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-hyperactive-build` passed.

## Avalanche / XRPL / Move Ed25519 Quorum Closure (#148)

Closing the remaining signed-flag quorum gaps for the chains that match the shared Ed25519 verifier pattern.

- [x] Apply real Ed25519 signature gating to Avalanche accepted-finality quorum evidence.
- [x] Apply real Ed25519 signature gating to XRPL UNL validation quorum evidence.
- [x] Apply real Ed25519 signature gating to Move Sui/Aptos finality quorum evidence.
- [x] Re-sign focused Swift fixtures and add flag-only / wrong-key rejection tests.
- [x] Update the trust-gap scorecard in this file.
- [x] Verify focused Swift tests, full unit tests, and the macOS build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination platform=macOS` with focused Avalanche, XRPL, and Move positive/rejection `-only-testing` filters passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination platform=macOS -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination platform=macOS` passed.

## EUDI VC-JWT Trust Store And Import Gating (#147)

Closing the remaining EUDI VC-JWT trust-anchor gaps after issuer-signature verification landed.

- [x] Add repo-owned issuer trust-store provenance for the cliwallet-compatible verified email issuer.
- [x] Wire verified email bootstrap/import through the trust store instead of seeding unverified envelope documents.
- [x] Require issuer-signature trust before delegated agent identity issuance can derive from a human verified email credential.
- [x] Surface credential signature trust in wallet identity labels.
- [x] Add focused Swift tests for signed bootstrap, unsigned denial, and trust status labeling.
- [x] Verify focused Swift tests and the macOS build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-eudi-trust-gating-tests` with focused EUDI VC-JWT, issuer trust, identity issuance, wallet control-plane, and runtime bridge `-only-testing` filters passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-eudi-trust-gating-tests` with the remaining wallet control-plane `defaultDelegation` `-only-testing` filters passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-eudi-trust-gating-build` passed.

## Concept/Code/UX Review Hardening

Driven by the 2026-06-08 concept/code/UX review (#146). Closing the highest-priority gaps in order.

- [x] 1. Make the EUDI VC trust anchor real: implement CryptoKit ES256/EdDSA VC-JWT issuer-signature verification against a configured issuer trust store, label imported-credential signature trust (`issuer_signature_verified` vs `unverified_envelope`), and reject forged/untrusted/tampered VC-JWTs instead of importing them.
- [x] 1b. Trim overstated landing-page claim: mark the web comparison "Native IPFS/IPNS path" as partial (gateway-fallback labeled), matching the actual gateway resolution path.
- [x] 2. Fix the 4 Swift 6 MainActor isolation warnings (marked the value-type `localDefaults`/`disabled` statics, `init(status:)`, `init(record:)`, and the pure `ChainTrustStatus.displaySummary` / `ChainTrust*` `title` accessors `nonisolated`) and add `[weak self]` + guard to the five Copilot/runtime `Task { @MainActor in }` blocks.
- [x] 2b. Swift 6 language mode adopted by the user (app target `SWIFT_VERSION = 6.0`). Resolved the resulting hard errors: marked the value-type `MCPServerConfiguration`/`MCPServerStatus`/`BlockchainCapabilityGrant` initializers, statics (`disabled`, `defaultForMCPServer`, `defaultChainRefs`, `defaultApprovalGates`), and `normalizedChainRefs` `nonisolated`, and made the `dBrowserTests` suite `@MainActor`. Full app build and `dBrowserTests` pass under Swift 6.
- [x] 3. Began decomposing the `ContentView` god file: extracted the Local LLM panel cluster (`LocalLLMPanelViews.swift`, 8 views) and the wallet/identity/payments/AFM cluster (`WalletPanelViews.swift`, 13 views) into per-domain files, taking `ContentView.swift` from 4067 to 2769 lines and promoting the shared `platformBackgroundColor`/`PanelHeaderView`/`EmptyPanelView`/`FlowPillRow` helpers to internal. Additional panel clusters and per-domain stores are architecture hygiene outside #146, not review blockers.
- [x] 4. Replaced the hard-coded `/Users/johansellstrom/.../Broom/...gemma-4-e2b-it-4bit-mlx` MLX path with a relative `localWorkspaceRelativePath` plus a `localWorkspaceCandidateURLs` resolver: `DBROWSER_MLX_MODEL_DIR` (explicit dir) and `DBROWSER_MLX_WORKSPACE`/`BROOM_WORKSPACE` (workspace roots) env overrides, then the home-relative `~/dev/advatar/Broom` developer checkout, then `~/Library/Application Support/dBrowser/models/<dir>`. Made the two model-presence tests CI-safe (accept the Hugging Face fallback when the artifact is absent) and added a deterministic env-override resolution test.
- [x] 5. Narrowed the primary UX to three surfaces. Added a `BrowserPanelTier` with `primaryPanels = [.copilot, .wallet]` (plus the web Browser as the nil selection) and `advancedPanels = [history, bookmarks, mcp, a2ui, advantage, localLLM, runtime]`, renamed the wallet surface to "Wallet & Identity", and regrouped both the macOS sidebar (`Browse` section + demoted `Advanced` section) and the iOS panel selector (primary grid + demoted "Advanced" grid). All panel buttons remain reachable so the iOS UI test still passes.
- [x] 6. Added behavior tests beyond the existing model/fixture assertions: `navigationUpdateDrivesTabLifecycleAndHistory` (real WKWebView load lifecycle through `applyNavigationUpdate`, asserting history is committed only on load completion), `unresolvableAddressSurfacesRuntimeNoticeWithoutHistory` (gateway/handler-down fallback surfaces a labeled runtime notice and records no history), and `closingTabCancelsBoundCopilotRuns` (closing a tab cancels its in-flight Copilot runs and frees the active-run slot). Full `dBrowserTests` suite: 187 passing under Swift 6.

Review closure items (from #146):

- [x] A. Visa TAP signature-byte verification: added `VisaTrustedAgentKeyStore`, a canonical signing base, a `signatureValue` field, and a `verify(_:keyStore:now:)` overload that cryptographically verifies the signature bytes (Ed25519 / ECDSA P-256 via CryptoKit) after the metadata pre-checks; RSA-PSS is recognized but reported as not locally verifiable. Added `missingSignatureValue`/`signatureInvalid` statuses and a crypto test (genuine, tampered, unknown key, missing bytes, RSA).
- [x] B. Relabel the `*LightClient` types to reflect RPC/gateway trust delegation (per user direction: accurate per-type documentation rather than a blanket symbol rename, since a blanket rename would mislabel clients that do real work, e.g. Bitcoin header PoW). Added a "Trust boundary (goal: minimize remote trust)" doc to each `*LightClientServiceClient` stating its real status: Bitcoin (real header PoW/hash-linkage, not yet end-to-end SPV), Cosmos (real Tendermint header verification where a bundle is supplied), Substrate/Tron/Avalanche/XRPL/Move (local quorum verification over signed service evidence), EVM (finality/proofs modeled, RPC fallback by default), and Solana (local vote-root proof bundles verify Ed25519 stake quorum when supplied). All default to `.rpcFallback`/`.gatewayRPCFallback`.

## Trust Gap Closure (real light-client verification)

- [x] Bitcoin SPV proof-of-work verification (first chain off blind RPC trust). Added `BitcoinProofOfWork` (real compact-`nBits` -> 256-bit target decode and big-endian hash comparison) and `BitcoinBlockHeader.meetsProofOfWork`, enforced proof-of-work in `BitcoinTransactionInclusionProof.verify()` so a transaction inclusion is accepted only against a header that did real work (a forged/underworked header with any Merkle root is now rejected), and added `BitcoinProofOfWork.validatesHeaderChain` for header-chain PoW + linkage validation. Tested with the real mainnet genesis block (meets its target), a harder-target negative, an underworked self-consistent header (rejected), and chain linkage. Production hardening outside #146: anchor the proven header chain to tip from a trusted checkpoint, validate difficulty retargeting across epochs, and wire local-proof results into chain-trust elevation in place of the remote-reported sync state.
- [x] Cosmos Tendermint commit-signature verification (Ed25519). The two-thirds voting-power threshold is now computed from validators whose commit signature cryptographically verifies (`TendermintCommitSignatureVerifier`, Curve25519/CryptoKit) over a canonical vote encoding — a `signed` flag without verifiable bytes no longer counts, and a signature by the wrong key is rejected. Existing fixtures re-signed with real deterministic keys; added a gap-closure test (flag-only + forged signatures rejected). Production hardening outside #146: drive bundle verification on the default path and align the canonical vote bytes with Tendermint's CanonicalVote protobuf.
- [x] BLS12-381 brought in: vendored the audited `supranational/blst` as a local SwiftPM package `swift/BLSVerifierKit` (submodule + pure-C amalgamated build) exposing `BLSVerifier.fastAggregateVerify` (minimal-pubkey-size, Ethereum DST). Validated standalone with `swift test`: real keygen→sign→verify, tamper/wrong-key rejection, and two-signer aggregate verification.
- [x] EVM sync-committee verification: `BLSVerifierKit` is wired into the app target and `EVMSyncCommitteeVerifier` verifies the committee's aggregate signature with real BLS12-381 (`BLSVerifier.fastAggregateVerify`), requiring a two-thirds participation supermajority; a verified update reports `.proofChecked` (local proof), insufficient/invalid/malformed updates do not. Added `BLSSigner` (keygen/sign/aggregate) for test-vector generation and four app tests (real-signature verify, insufficient participation, wrong-root rejection, malformed). Precision hardening outside #146: snapshot providers pass an exact SSZ `hash_tree_root` + `compute_domain` signing root (genesis validators root, fork version), and live EVM snapshot flow should supply that bundle.
- [x] Substrate GRANDPA: real Ed25519 justification verification gating the 2/3 weight threshold (shared `Ed25519QuorumVerifier`; authority id is the Ed25519 key). Fixtures re-signed.
- [x] Tron: real Ed25519 witness-quorum verification (added witness public key to the signature). Fixtures re-signed.
- [x] Avalanche / XRPL / Move (Sui/Aptos): real Ed25519 quorum verification now gates Avalanche accepted-finality, XRPL UNL validation, and Move Sui/Aptos finality evidence. Validator sets carry public keys where the signer id is not already the key, quorum math consumes only verified signers, and fixtures were re-signed with deterministic keys plus flag-only / wrong-key rejection tests.
- [x] Solana: local vote-root proof bundles now bind slot/blockhash/account-root/transaction-status-root to a validator set hash and require verified Ed25519 validator signatures over the vote root to exceed two-thirds effective stake. Flag-only and wrong-key votes are rejected.

North star (user direction 2026-06-08): avoid trusting remote services to the extent possible. No advertised chain currently has a production light client that proves state to tip end-to-end; Bitcoin, Cosmos, EVM, Substrate, Tron, Avalanche, XRPL, Move, and Solana now have partial real verification logic, and all default to RPC/gateway fallback unless local proof bundles are supplied. Replacing the RPC fallback with real local verification (SPV, sync-committee/account/storage proofs, Tendermint/GRANDPA to the default path) is the tracked direction.
- [x] C. Keychain wallet seed storage: added `KeychainWalletSeedStore` (system Keychain, `AfterFirstUnlockThisDeviceOnly`, in-memory fallback when unentitled) and `WalletSeedFactory.generateSeedHex` (256-bit secure entropy). `createEmbeddedWallet` now loads-or-creates the seed from secure storage instead of holding a `UUID().uuidString` in memory. Added a hermetic round-trip test. Secure Enclave key-wrapping of the seed and BIP-39 mnemonic encoding are intentionally absent until the wallet approval UX defines recovery and hardware-binding policy.
- [x] D. `BrowserViewModel` decomposition (incremental, per user direction). Extracted the smart-history domain into `BrowserHistoryService` (recording, summarization + exclusion config, autocomplete ranking, recall, persistence), which now owns the `excludedDomains` state and `SmartHistoryStore`. The view model keeps the observable `history` array and delegates, dropping from 1580 to 1422 lines with all 189 tests green. Additional LLM/Copilot orchestration, wallet, and OpenMind memory splits are architecture hygiene outside #146, not review blockers.

Validation notes:

- `xcodebuild test ... -only-testing:dBrowserTests/eudiImportsVerifiedEmailFromIssuerSignedVCJWT -only-testing:dBrowserTests/eudiRejectsVCJWTSignedByUntrustedKey -only-testing:dBrowserTests/eudiRejectsVCJWTWithTamperedPayload -only-testing:dBrowserTests/eudiRejectsVCJWTWithUnknownKeyID -only-testing:dBrowserTests/eudiEmailCredentialImporterAcceptsCliwalletVerifiedEmailForHumanWallet` reported `** TEST SUCCEEDED **`.
- `npm test` in `web` passed; web build deferred per prior user direction because Lovable will handle it.

## Web Eval Harness Copy Revert

- [x] Confirm the parent repository still records the intended `web` submodule pointer.
- [x] Identify the accidental eval-harness copy as nested `web` commit `8229164` (`sync`).
- [x] Create GitHub issue for reverting the accidental `web` copy (#145).
- [x] Revert the accidental nested `web` commit without force-pushing history.
- [x] Verify focused web tests and hygiene locally; skip the web build per prior user direction because Lovable will handle it.
- [x] Commit and push the repaired nested `web` repository and parent submodule pointer/status.

Validation notes:

- Web build intentionally deferred per prior user direction on 2026-06-07.
- Nested `web` repository commit `273146b` reverts `8229164` and was pushed to `advatar/trustless-web-explorer`.
- `git diff --stat 06c296f62064de7643bf6b03b30dfb5a73afdd95..HEAD` in `web` reported no tree diff after the revert.
- `npm test` in `web` passed.
- `rg -n "contextweaver|EvalHarness|prune-eval|mock-agent|public/images/prune_tree|src/pages/Docs|src/pages/Strategy" .` in `web` reported no copied eval-harness remnants.

## Web Placeholder Cleanup

- [x] Re-scan the web app for user-visible placeholder, coming-soon, and demo copy.
- [x] Create GitHub issue for fixing the remaining web placeholders (#144).
- [x] Replace the hero blueprint coming-soon CTA with real navigation.
- [x] Remove or rename the agent illustration placeholder marker and delete unused placeholder assets.
- [x] Update demo wording to product/catalog wording and add tests preventing regressions.
- [x] Verify focused web tests, scoped lint, and hygiene locally; skip the web build per prior user direction because Lovable will handle it.
- [x] Commit and push only scoped changes.

Validation notes:

- `npm test` in `web` passed.
- `npx eslint src/components/Hero.tsx src/components/AgentsSection.tsx src/components/SolutionSection.tsx src/components/CallToAction.tsx tests/a2ui-deployment-content.test.mjs` in `web` passed.
- `git diff --check -- src/components/Hero.tsx src/components/AgentsSection.tsx src/components/SolutionSection.tsx src/components/CallToAction.tsx tests/a2ui-deployment-content.test.mjs public/placeholder.svg` in `web` passed.
- `LC_ALL=C grep -n '[^ -~]' src/components/Hero.tsx src/components/AgentsSection.tsx src/components/SolutionSection.tsx src/components/CallToAction.tsx tests/a2ui-deployment-content.test.mjs || true` in `web` reported no non-ASCII matches.
- Placeholder scan now reports only regression-test assertions and shadcn `placeholder:` CSS utility classes.
- Web build intentionally deferred per prior user direction on 2026-06-07.
- Nested `web` repository commit `06c296f` was pushed to `advatar/trustless-web-explorer`.

## Web Landing Page Subpage Navigation

- [x] Assess the current web router, navigation, landing page composition, and existing capabilities/architecture pages.
- [x] Create GitHub issue for splitting the long landing page into logical subpages (#143).
- [x] Restructure the landing page into a concise overview and move detailed feature surfaces to dedicated routes.
- [x] Update desktop and mobile navigation so users can reach each logical subpage directly.
- [x] Add or update focused web content tests for the route split and navigation.
- [x] Verify focused web tests and hygiene locally; skip the web build per prior user direction because Lovable will handle it.
- [x] Commit and push only scoped changes.

Validation notes:

- `npm test` in `web` passed.
- `npx eslint src/App.tsx src/pages/Index.tsx src/pages/Capabilities.tsx src/pages/Architecture.tsx src/pages/Agents.tsx src/pages/Wallet.tsx src/pages/Protocols.tsx src/pages/Comparison.tsx src/components/Navbar.tsx src/components/MobileStickyBar.tsx src/components/Hero.tsx src/components/ExploreSurfacesSection.tsx` in `web` passed.
- `git diff --check -- src/App.tsx src/pages/Index.tsx src/pages/Capabilities.tsx src/pages/Architecture.tsx src/pages/Agents.tsx src/pages/Wallet.tsx src/pages/Protocols.tsx src/pages/Comparison.tsx src/components/Navbar.tsx src/components/MobileStickyBar.tsx src/components/Hero.tsx src/components/ExploreSurfacesSection.tsx tests/a2ui-deployment-content.test.mjs` in `web` passed.
- `LC_ALL=C grep -n '[^ -~]' src/App.tsx src/pages/Index.tsx src/pages/Capabilities.tsx src/pages/Architecture.tsx src/pages/Agents.tsx src/pages/Wallet.tsx src/pages/Protocols.tsx src/pages/Comparison.tsx src/components/Navbar.tsx src/components/MobileStickyBar.tsx src/components/Hero.tsx src/components/ExploreSurfacesSection.tsx tests/a2ui-deployment-content.test.mjs || true` in `web` reported no non-ASCII matches.
- Web build intentionally deferred per prior user direction on 2026-06-07.
- Nested `web` repository commit `9f6cae7` was pushed to `advatar/trustless-web-explorer`.

## Web Landing Page Feature Advertising

- [x] Assess the current web landing page against the current Swift/browser, wallet, EUDI, payments, AFMarket, A2UI, memory, and workflow feature inventory.
- [x] Create GitHub issue for advertising the full dBrowser feature set on the landing page (#142).
- [x] Refresh the landing page content so it describes and promotes the full product surface without collapsing human and agent wallet security domains.
- [x] Add or update focused web content tests for the advertised feature inventory.
- [x] Verify focused web tests and hygiene locally; skip the web build per user direction because Lovable will handle it.
- [x] Commit and push only scoped changes.

Validation notes:

- `npm test` in `web` passed.
- `git diff --check -- src/pages/Index.tsx src/components/Hero.tsx src/components/FeatureInventorySection.tsx src/components/WalletControlPlaneSection.tsx src/components/CallToAction.tsx tests/a2ui-deployment-content.test.mjs` in `web` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md web/src/pages/Index.tsx web/src/components/Hero.tsx web/src/components/FeatureInventorySection.tsx web/src/components/WalletControlPlaneSection.tsx web/src/components/CallToAction.tsx web/tests/a2ui-deployment-content.test.mjs || true` reported no non-ASCII matches.
- `npm run lint` in `web` still fails on pre-existing shadcn/Tailwind files not touched by this task: `src/components/ui/command.tsx`, `src/components/ui/textarea.tsx`, and `tailwind.config.ts`, plus existing fast-refresh warnings.
- Web build intentionally deferred per user direction on 2026-06-07.
- Nested `web` repository commit `e3525a5` was pushed to `advatar/trustless-web-explorer`.

## EUDI Agent Identity Issuance And Verified Email

- [x] Assess the current Swift EUDI wallet/control-plane foundation and the local `cliwallet` verified email VC format.
- [x] Create GitHub issue for completing EUDI agent identity issuance and verified email credential import (#141).
- [x] Add Swift models for importing `EmailAddressCredential` verified email VCs into the human wallet.
- [x] Add scoped agent identity issuance so child agent principals receive derived identity credentials and receipts, not root human credentials.
- [x] Surface verified email and delegated agent identity state in the wallet control-plane UI.
- [x] Add focused Swift unit tests for email VC import, successful delegated agent identity issuance, missing-grant denial, revocation denial, and runtime/UI state.
- [x] Verify focused Swift tests, hygiene, and the macOS Swift/Xcode build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-eudi-agent-identity-tests -only-testing:dBrowserTests/eudiEmailCredentialImporterAcceptsCliwalletVerifiedEmailForHumanWallet -only-testing:dBrowserTests/eudiWalletIdentityIssuerIssuesScopedVerifiedEmailToAgent -only-testing:dBrowserTests/eudiWalletIdentityIssuerDeniesMissingOrRevokedVerifiedEmailGrant -only-testing:dBrowserTests/walletControlPlaneSurfacesVerifiedEmailAndAgentIdentityCredentials -only-testing:dBrowserTests/runtimeBridgeSurfacesWalletControlPlanePrincipalsAndGrants` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-eudi-agent-identity-build` passed.
- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/AgenticPayments.swift swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md swift/dBrowser/dBrowser/AgenticPayments.swift swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift || true` reported only existing author-name comments in Swift files.

## Unified Wallet Control Plane And Agent Principals

- [x] Assess the current Swift wallet, EUDI, and agentic payments foundation.
- [x] Create GitHub issue for the unified wallet control plane and isolated agent principals (#140).
- [x] Add Swift models for human and agent wallet principals, agent wallet profiles, delegated capabilities, grants, revocation, and wallet receipts.
- [x] Enforce policy boundaries so agents receive scoped identity/payment/crypto capabilities rather than root human credentials, raw payment instruments, or unrestricted signing authority.
- [x] Surface human wallets and agent wallets side by side in the Wallet panel with visible delegation chains, capability vaults, grants, and receipts.
- [x] Add focused Swift unit tests for principal isolation, grant budgets, protocol scopes, revocation, and runtime/UI state.
- [x] Verify focused Swift tests, hygiene, and the macOS Swift/Xcode build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-wallet-control-plane-tests -only-testing:dBrowserTests/walletControlPlaneSeparatesHumanRootAndAgentChildVaults -only-testing:dBrowserTests/walletControlPlaneGrantBudgetsProtocolsAndRevocationAreEnforced -only-testing:dBrowserTests/walletControlPlaneReceiptsExposeSelectiveProofsAndDelegatedTokensOnly -only-testing:dBrowserTests/runtimeBridgeSurfacesWalletControlPlanePrincipalsAndGrants` passed.
- A focused regression lane passed with `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-wallet-control-plane-tests` and `-only-testing` filters for wallet control-plane, EUDI/payment, AP2/ACP/x402/TAP, and wallet explorer policy tests.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-wallet-control-plane-build` passed.
- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/AgenticPayments.swift swift/dBrowser/dBrowser/WalletExplorer.swift swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md swift/dBrowser/dBrowser/AgenticPayments.swift swift/dBrowser/dBrowser/WalletExplorer.swift swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift || true` reported only existing author-name comments in Swift files.

## Swift EUDI Wallet And Agentic Payments Foundation

- [x] Re-check official Visa Trusted Agent Protocol, OpenAI/Stripe ACP, EUDI Wallet Kit, and related payment protocol sources.
- [x] Create GitHub issue for implementing the Swift EUDI Wallet and agentic payments foundation (#139).
- [x] Add Swift models for EUDI credential presentation, Visa Trusted Agent Protocol, ACP checkout, AP2 mandates, x402 payments, Notabene TAP transfer authorization, and payment receipts.
- [x] Add policy engine fixtures that prevent models from spending or disclosing identity without typed approval.
- [x] Surface EUDI/payment capabilities in the wallet/advantage architecture without claiming provider certification.
- [x] Add focused Swift unit tests for identity disclosure, trusted-agent signatures, ACP checkout, mandate binding, x402, TAP, recurrence, revocation, and receipts.
- [x] Verify focused Swift tests, hygiene, and the macOS Swift/Xcode build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-eudi-agentic-payments-tests -only-testing:dBrowserTests/eudiWalletPresentationRequiresStepUpAndMinimizesDisclosure -only-testing:dBrowserTests/visaTrustedAgentVerifierChecksKeysHeadersAlgorithmsAndPaymentContext -only-testing:dBrowserTests/acpCheckoutBindsBasketAndDoesNotStoreRawPaymentCredentials -only-testing:dBrowserTests/agenticPaymentPolicyRequiresUserApprovalBeforeReceiptApproval -only-testing:dBrowserTests/ap2MandatesMustIncludeIntentCartAndPaymentBinding -only-testing:dBrowserTests/x402AndNotabeneTransfersBindToIntentBeforeApproval -only-testing:dBrowserTests/advantagePanelIsTopLevelNavigationAndTracksStrawberryBaseline` passed.
- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/AgenticPayments.swift swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md swift/dBrowser/dBrowser/AgenticPayments.swift swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift || true` produced only existing author-name comment matches in Swift files.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-eudi-agentic-payments-build` passed.

## Web3 AI Browser Strategy Refresh

- [x] Research current primary sources for EUDI Wallet reference implementation, AP2/A2P, TAP, ACP, x402, Mastercard Agent Pay, and related agentic payment rails.
- [x] Create GitHub issue for the Web3/AI browser strategy refresh and agentic payments plan (#138).
- [x] Refresh the Swift Strawberry survey so it reflects closed parity gaps and the new Web3/AI browser ambition.
- [x] Add a dedicated architecture section for EUDI Wallet and agentic payment protocol integration.
- [x] Verify Markdown hygiene and the macOS Swift/Xcode build locally.
- [x] Commit and push only scoped documentation changes.

Validation notes:

- `git diff --check -- STATUS.md STRAWBERRY_SWIFT.md docs/ARCHITECTURE.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md STRAWBERRY_SWIFT.md docs/ARCHITECTURE.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-web3-ai-strategy-build` passed.

## Swift Strawberry Gap Closure

- [x] Create GitHub issue for closing the remaining Swift Strawberry UX gaps (#137).
- [x] Add Swift models for browser import/switcher, companion onboarding, research source ledgers, recurring workflow automation, and Strawberry-style benchmark proof.
- [x] Update the Advantage scorecard so the former Strawberry gap areas are matched or exceeded with concrete Swift evidence.
- [x] Add focused Swift tests for the closed gap models and no-gap Advantage scorecard.
- [x] Verify focused Swift tests, hygiene, and the macOS Swift/Xcode build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-strawberry-gap-closure-tests -only-testing:dBrowserTests/advantagePanelIsTopLevelNavigationAndTracksStrawberryBaseline -only-testing:dBrowserTests/browserImportPlannerSeparatesSafeDataFromSecrets -only-testing:dBrowserTests/companionOnboardingRecommendsAppsMemoryConnectorsModelsAndWorkflows -only-testing:dBrowserTests/researchLedgerExportsDatedCitationsMarkdownAndCSV -only-testing:dBrowserTests/recurringWorkflowAutomationHandlesSchedulesTriggersCooldownsAndNotifications -only-testing:dBrowserTests/strawberryBenchmarkSuiteSupportsTwelveTaskAndCredentialConstrainedRuns` passed.
- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- Changed-line non-ASCII scan passed for the scoped files.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-strawberry-gap-closure-build` passed.

## Paid AFM Expert Inference Marketplace (#168)

Extend the repo-owned AFM marketplace from local artifact publishing into a production-shaped seller API without claiming a bundled payment processor or model runtime.

- [x] Assess the current catalog, expert pricing, payout, inference, metering, and settlement gaps.
- [x] Create the GitHub issue with scope, API plan, safety boundaries, and acceptance criteria (#168).
- [x] Add backwards-compatible free/metered commerce configuration and HTTP runner endpoints to published experts.
- [x] Add bound inference quotes, idempotent execution, authoritative usage charging, royalty allocation, and privacy-preserving provider receipts.
- [x] Keep paid execution fail-closed behind injected model-executor and payment-processor boundaries.
- [x] Add focused unit and HTTP tests for validation, quote integrity/expiry, payment failures, idempotency, charge rounding, receipt privacy, and free-mode execution.
- [x] Update marketplace documentation with accurate seller capability and limitation language.
- [x] Verify marketplace tests, build, lint, and scoped diff hygiene locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `pnpm --filter @browser/afm-marketplace test` passed all 17 tests across four suites, including the seller inference HTTP API.
- `pnpm --filter @browser/afm-marketplace build` passed the marketplace self-test with quote, inference, and receipt coverage.
- `pnpm --filter @browser/afm-marketplace lint` passed.
- `node --check apps/afm-marketplace/src/main.mjs` passed.
- `git diff --check -- README.md STATUS.md docs/ARCHITECTURE.md apps/afm-marketplace/src/main.mjs apps/afm-marketplace/src/main.test.mjs` passed.

## Local AFM Expert Training Marketplace

- [x] Create GitHub issue for local AFM expert training and marketplace build-out (#136).
- [x] Replace the placeholder `apps/afm-marketplace` target with a repo-owned local training and marketplace API.
- [x] Add deterministic local adapter/runner-pack artifact generation for embedded AFM expert training jobs.
- [x] Extend the Swift AFM service client/runtime bridge so marketplace-backed training jobs can be created, published, and surfaced as available runner packs and peer experts.
- [x] Add focused Node and Swift unit tests for training, marketplace publishing, snapshot decoding, and local fallback labeling.
- [x] Verify the marketplace package and Swift/Xcode test lanes locally.
- [ ] Commit and push only scoped changes.

Validation notes:

- `pnpm --filter @browser/afm-marketplace test` passed.
- `pnpm --filter @browser/afm-marketplace build` passed.
- `pnpm --filter @browser/afm-marketplace lint` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-local-afm-marketplace-tests -only-testing:dBrowserTests/afmExpertTrainingJobBuildsLocalPeerExpertContract -only-testing:dBrowserTests/runtimeBridgeCreatesEmbeddedAFMTrainingJobAndA2APreview -only-testing:dBrowserTests/afmServicesClientLoadsMarketplaceRunnerPacks -only-testing:dBrowserTests/afmServicesClientCreatesAndPublishesMarketplaceTrainingJob -only-testing:dBrowserTests/runtimeBridgePublishesLocalAFMTrainingJobIntoMarketplacePacks` passed.
- `git diff --check -- STATUS.md README.md docs/ARCHITECTURE.md apps/afm-marketplace/package.json apps/afm-marketplace/scripts/build.mjs apps/afm-marketplace/scripts/dev-server.mjs apps/afm-marketplace/scripts/lint.mjs apps/afm-marketplace/src/main.mjs apps/afm-marketplace/src/main.test.mjs swift/dBrowser/dBrowser/AFMExpertTraining.swift swift/dBrowser/dBrowser/AFMServicesClient.swift swift/dBrowser/dBrowser/BrowserViewModel.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-local-afm-marketplace-build` passed.

## Swift Strawberry Advantage Center

- [x] Create GitHub issue for adding an in-app Swift Advantage Center (#135).
- [x] Add Swift capability/advantage models that compare dBrowser against Strawberry's public baseline.
- [x] Add a top-level Advantage panel with score tiles, advantage groups, and action buttons into existing Swift UX.
- [x] Add focused Swift tests proving dBrowser exceeds Strawberry in tracked capabilities and surfaces gap actions.
- [x] Verify focused Swift tests, Markdown hygiene, and the macOS Swift/Xcode build locally.
- [x] Commit and push only scoped changes.

Validation notes:

- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests/panelSelectionShowsPanelsAndNavigationReturnsToBrowser -only-testing:dBrowserTests/walletPanelIsTopLevelNavigationAndSeparateSidebarSection -only-testing:dBrowserTests/advantagePanelIsTopLevelNavigationAndTracksStrawberryBaseline -only-testing:dBrowserTests/browserViewModelCanNavigateFromAdvantageActions` passed.
- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- Changed-line non-ASCII scan passed for the scoped files; the broader scan still reports existing accented author comments in Swift headers.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Swift Strawberry Survey Renewal

- [x] Create GitHub issue for renewing the Swift Strawberry parity survey (#134).
- [x] Re-check current public Strawberry Browser progress and cite the inspected sources.
- [x] Compare the renewed Strawberry baseline against the current Swift implementation state.
- [x] Update `STRAWBERRY_SWIFT.md` with closed gaps, remaining gaps, and a prioritized gap-closure plan.
- [x] Verify Markdown hygiene and the Swift/Xcode build locally.
- [x] Commit and push only scoped documentation changes.

Validation notes:

- `git diff --check -- STATUS.md STRAWBERRY_SWIFT.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md STRAWBERRY_SWIFT.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Native Protocol Engine Bundling Plan

- [x] Create a GitHub issue for bundling native decentralized protocol engines (#133).
- [x] Inspect the current Swift adapter states and local `services/storage-adapters` service boundary.
- [x] Confirm the product requirement that users must not install renterd, Storj uplink, Tahoe, Autonomi, Iroh, Hypercore, Radicle, Ceramic, OrbitDB/IPFS, torrent engines, or other protocol prerequisites themselves.
- [x] Capture the platform split between macOS bundled helper engines and iOS signed in-process Swift/native-framework engines.
- [x] Document the protocol-by-protocol bundling matrix, reproducible script layout, engine manager contract, and implementation phases.
- [x] Verify documentation hygiene and the Swift/Xcode build locally.
- [x] Commit and push only scoped files.

Validation notes:

- Created GitHub issue #133 and added the bundle-first product clarification as an issue comment.
- `git diff --check -- STATUS.md docs/NATIVE_PROTOCOL_ENGINE_BUNDLING_PLAN.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md docs/NATIVE_PROTOCOL_ENGINE_BUNDLING_PLAN.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Native Protocol Handler Service

- [x] Inspect existing Swift native adapter endpoints and local service workspace.
- [x] Add a repo-owned local storage adapter service that binds the Swift localhost adapter ports.
- [x] Implement protocol-specific handler contracts for Filecoin, Walrus, Iroh, Hypercore, Sia, Storj, Tahoe-LAFS, Autonomi, BitTorrent/WebTorrent, Ceramic, OrbitDB, and Radicle.
- [x] Return verified handler metadata, redaction, backend requirements, and configured local-backend proxy targets per protocol.
- [x] Add service tests covering every protocol handler, invalid input handling, and credential-scoped backends.
- [x] Wire the service into workspace scripts and document local usage.
- [x] Verify service tests plus the Swift/Xcode build locally.
- [x] Commit and push only scoped files.

Validation notes:

- `pnpm --filter @browser/storage-adapters build` passed.
- `pnpm --filter @browser/storage-adapters lint` passed.
- `pnpm --filter @browser/storage-adapters test` passed.
- HTTP smoke passed against `127.0.0.1:4883/health` and `/dweb/iroh/native?...format=json`.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed.

## Native Decentralized Storage Adapter Rollout

- [x] Inspect existing content-capable resolver state, local services, and package surfaces for reusable protocol engines.
- [x] Add a Swift native/local adapter configuration for every registered decentralized storage protocol.
- [x] Resolve supported protocol URIs through direct gateways or protocol-specific local endpoints before any configured remote resolver.
- [x] Keep unsupported locator forms explicit with per-protocol requirements instead of generic failures.
- [x] Add unit tests proving every registered protocol has a native/local adapter path and remote fallback remains opt-in.
- [x] Verify the Swift/Xcode build and focused test lane locally.
- [x] Commit and push only scoped files.

Validation notes:

- Focused decentralized storage Swift tests passed for direct gateways, native/local adapter routing, remote fallback, explicit resolver requirements, and view-model navigation handoffs.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed.

## Vendored SwiftLM Local LLM Runtime

- [x] Create GitHub issue for vendoring SwiftLM local LLM functionality (#132).
- [x] Vendor the SwiftLM package that owns local model download, catalog, runtime, and control-plane behavior into this repo.
- [x] Repoint the dBrowser Xcode project from the sibling `../../../Packages/SwiftLM` checkout to the repo-local package.
- [x] Add focused tests proving the app uses the vendored package and still routes local LLM control-plane actions.
- [x] Verify the vendored Swift package and dBrowser Swift/Xcode build locally.
- [x] Commit and push only scoped files from the worktree.

Validation notes:

- `git diff --check -- STATUS.md swift/dBrowser/dBrowser.xcodeproj/project.pbxproj swift/dBrowser/dBrowserTests/dBrowserTests.swift swift/Packages/SwiftLM` passed.
- `swift test --package-path swift/Packages/SwiftLM` passed; it emitted an existing `String(contentsOf:)` deprecation warning in the copied SwiftLM `Storage.swift`.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed after removing the stale project comment that still named the sibling SwiftLM path.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed.

## Content-Capable Decentralized Protocol Resolution

- [x] Create GitHub issue for correcting metadata-only protocol registrations (#131).
- [x] Inspect current Swift resolver behavior and the local `./services` surface for reusable storage resolvers.
- [x] Add a typed content resolver contract that distinguishes loadable content from adapter metadata.
- [x] Make supported decentralized storage protocols report content-loading requirements without generic placeholders.
- [x] Add focused Swift tests across every registered scheme.
- [x] Verify the Swift/Xcode build and focused test lane locally.
- [x] Commit and push only scoped files.

Validation notes:

- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- Focused decentralized content resolver tests passed with `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests/decentralizedStorageRegistryCoversAppDistributionNetworks -only-testing:dBrowserTests/decentralizedStorageAdaptersTrackNativeProtocolIssues -only-testing:dBrowserTests/decentralizedStorageContentResolutionDistinguishesLoadableBytesFromResolverRequirements -only-testing:dBrowserTests/decentralizedProtocolExplanationKeepsLightClientsAsTrustRoot -only-testing:dBrowserTests/runtimeBridgeResolvesDecentralizedAddresses -only-testing:dBrowserTests/runtimeBridgeHandlesEveryDecentralizedStorageNetwork -only-testing:dBrowserTests/runtimeBridgeRemoteResolverHandlesEveryStorageSchemeAlias -only-testing:dBrowserTests/runtimeBridgeReportsResolverRequirementWhenNoStorageResolverIsConfigured -only-testing:dBrowserTests/runtimeBridgeNamesResolverRequirementsForNonGatewayStorageProtocols -only-testing:dBrowserTests/viewModelLoadsRemoteStorageResolverHandoffs`.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed after rerun; the first concurrent run failed because Xcode locked the shared build database while the macOS build was running.

## Issue Closure And Resolver Honesty

- [x] Inspect open GitHub issues and current resolver implementation for work that is actually handleable in-app.
- [x] Remove the hardcoded assumption that decentralized storage resolves through `https://zerok.cloud`.
- [x] Keep ZeroK documented only as the zero-knowledge/LLM gateway surface, not as an unverified storage resolver.
- [x] Reclassify storage protocols without native mobile implementations as explicit adapter-required states unless a real storage resolver is configured.
- [x] Leave protocol issues that require real external stacks, backends, or product decisions open with explicit blockers.
- [x] Verify the Swift/Xcode build and focused test lane locally.
- [x] Commit and push only scoped files.

Validation notes:

- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/LLMConversation.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests/decentralizedStorageRegistryCoversAppDistributionNetworks -only-testing:dBrowserTests/decentralizedStorageAdaptersTrackNativeProtocolIssues -only-testing:dBrowserTests/decentralizedProtocolExplanationKeepsLightClientsAsTrustRoot -only-testing:dBrowserTests/runtimeBridgeResolvesDecentralizedAddresses -only-testing:dBrowserTests/runtimeBridgeHandlesEveryDecentralizedStorageNetwork -only-testing:dBrowserTests/runtimeBridgeRemoteResolverHandlesEveryStorageSchemeAlias -only-testing:dBrowserTests/runtimeBridgeReportsAdapterRequiredWhenNoStorageResolverIsConfigured -only-testing:dBrowserTests/viewModelLoadsRemoteStorageResolverHandoffs -only-testing:dBrowserTests/llmContextRendererCarriesPruneAndSwiftLMMinimizationState` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed.

## Native Decentralized Protocol Adapter Rollout

- [x] Reopen the decentralized storage and LLM context issues as active implementation work.
- [x] Add protocol-by-protocol adapter metadata for Filecoin, Walrus, Iroh, Hypercore, Sia, Storj, Tahoe-LAFS, Autonomi, BitTorrent/WebTorrent, Ceramic, OrbitDB, and Radicle.
- [x] Teach the runtime bridge to emit adapter-specific resolver handoffs instead of a single generic remote route.
- [x] Add tests proving every protocol adapter preserves its locator, route, trust boundary, and issue tracking link.
- [x] Fold Prune and SwiftLM into the active context-minimization work so #115 has executable app state, not just planning text.
- [x] Verify the Swift/Xcode build and focused test lane locally.
- [x] Commit and push only scoped files.

Validation notes:

- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowser/LLMConversation.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests/decentralizedStorageRegistryCoversAppDistributionNetworks -only-testing:dBrowserTests/decentralizedStorageAdaptersTrackNativeProtocolIssues -only-testing:dBrowserTests/decentralizedProtocolExplanationKeepsLightClientsAsTrustRoot -only-testing:dBrowserTests/runtimeBridgeResolvesDecentralizedAddresses -only-testing:dBrowserTests/runtimeBridgeHandlesEveryDecentralizedStorageNetwork -only-testing:dBrowserTests/runtimeBridgeRemoteResolverHandlesEveryStorageSchemeAlias -only-testing:dBrowserTests/runtimeBridgeCanStillReportResolverRequiredWhenRemoteRuntimeIsDisabled -only-testing:dBrowserTests/viewModelLoadsRemoteStorageResolverHandoffs -only-testing:dBrowserTests/llmContextRendererCarriesPruneAndSwiftLMMinimizationState -only-testing:dBrowserTests/llmConversationRendererCompressesWithoutMutatingLedger` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed.

## Decentralized Storage Resolver Gap Closure

- [x] Create GitHub issues for the overall resolver roadmap and each missing storage protocol.
- [x] Add a protocol-specific resolver adapter contract for storage networks that lack direct mobile gateways.
- [x] Implement remote resolver handoff URLs for Filecoin, Walrus, Iroh, Hypercore, Sia, Storj, Tahoe-LAFS, Autonomi, BitTorrent/WebTorrent, Ceramic, OrbitDB, and Radicle.
- [x] Update runtime explanations so the app no longer claims these protocols only stop at resolver-required placeholders.
- [x] Add focused unit tests proving each protocol resolves to gateway or remote-runtime handoff behavior.
- [x] Verify the Swift/Xcode build and focused test lane locally.
- [x] Commit and push only scoped files.

Validation notes:

- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/BrowserModels.swift swift/dBrowser/dBrowser/RuntimeBridge.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'generic/platform=iOS Simulator'` passed.

## SwiftLM Local LLM Management

- [x] Inspect ../SwiftLM and ../Packages/SwiftLM integration points.
- [x] Link the dBrowser Swift app to the local SwiftLM package products.
- [x] Add a Local LLMs management model and panel for SwiftLM control-plane operations.
- [x] Add unit tests covering the package-backed local LLM management surface.
- [x] Verify the Swift/Xcode build and focused test lane locally.
- [x] Commit and push only scoped files.

## Full Decentralized Protocol Handling

- [x] Inspect current decentralized URI registry, runtime bridge, and browser fallback behavior.
- [x] Add explicit runtime handling state for recognized protocols that still need native or remote resolvers.
- [x] Extend resolver/runtime tests across every registered protocol and scheme alias.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## A2UI App Store Preview Feedback

- [x] Inspect the current Swift A2UI App Store preview button path.
- [x] Create a GitHub issue with the bug details and implementation plan (#117).
- [x] Add first-class preview state for App Store listings.
- [x] Make Preview visibly select the listing and focus the rendered app preview.
- [x] Add focused tests for preview state transitions.
- [x] Verify the Swift/Xcode build and focused unit test lane locally.
- [x] Commit and push only the scoped files.

Validation notes:

- `git diff --check -- STATUS.md swift/dBrowser/dBrowser/ContentView.swift swift/dBrowser/dBrowser/A2UITokenRenderer.swift swift/dBrowser/dBrowserTests/dBrowserTests.swift` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -only-testing:dBrowserTests` passed.
- Full `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` is still blocked by existing `dBrowserUITests` failures around app termination, gateway text lookup, IPFS swipe hit point, and missing panel button accessibility; `dBrowserTests` passed within that run.

## External LLM Context Efficiency Plan

- [x] Inspect `../Prune` context engine docs, Swift language-pack notes, MCP/CLI surfaces, and packing strategy features.
- [x] Inspect `/Users/johansellstrom/dev/advatar/SwiftLM` README, package products, control-plane client, local API, and model/runtime contracts.
- [x] Create a GitHub issue with detailed integration plans for Prune and SwiftLM to reduce external LLM usage (#115).
- [x] Capture the recommended app boundary for context packing, local runtime routing, model switching, and provider exposure labels.
- [x] Verify the status-only change locally.
- [x] Commit and push only the scoped status update.

Validation notes:

- `git diff --check -- STATUS.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Deprecated Documentation Cleanup

- [x] Inventory root-level Markdown and narrative docs for current Swift relevance.
- [x] Create a GitHub issue for archiving/removing deprecated Rust/Tauri documents (#114).
- [x] Move deprecated Rust/Tauri documents into `archive/` and leave current Swift docs in place.
- [x] Update current documentation references so they do not point at archived validation/plans as active guidance.
- [x] Verify Markdown hygiene and the Swift/Xcode build locally.
- [x] Commit and push only the scoped documentation cleanup.

Validation notes:

- `git diff --check` passed.
- Live-doc reference scan found no active pointers to removed root validation/plans, aside from intentional historical status entries.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Universal Decentralized URI Resolution

- [x] Inspect current Swift URL resolver, runtime bridge, and decentralized protocol tests.
- [x] Add a decentralized storage URI registry for app/data distribution networks.
- [x] Delegate all recognized storage URIs to the runtime bridge instead of search fallback.
- [x] Add focused unit tests for known and unknown URI schemes.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## Web A2UI Logos Aztec Deployment Copy

- [x] Inspect existing website A2UI/App Store messaging and current Swift catalog support.
- [x] Add specific website copy for Swift A2UI App Store install/open/preview behavior.
- [x] Explain Logos Basecamp deployment support for A2UI apps.
- [x] Explain Aztec deployment support for A2UI apps.
- [x] Add or update focused web tests for the new website claims.
- [x] Verify the web content test and production build locally; lint remains blocked by existing UI/tailwind lint errors.
- [x] Commit and push only scoped files.

## Swift A2UI App Store

- [x] Inspect the current Swift A2UI debug panel and existing app catalog references.
- [x] Add an A2UI app catalog model with install state.
- [x] Surface an App Store section above the token debug renderer.
- [x] Add install/open behavior that renders each app's A2UI preview.
- [x] Add focused unit tests for catalog metadata and install state.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## Swift A2UI Aztec Protocol

- [x] Inspect Aztec docs, network page, AI tooling, PXE, and monorepo for current protocol wording.
- [x] Add an Aztec Network protocol profile for A2UI apps.
- [x] Surface Aztec as a selectable A2UI app runtime/protocol profile in the Swift panel.
- [x] Add Aztec runtime status and explanations to the runtime grid.
- [x] Add focused unit tests for the Aztec A2UI protocol offering.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## Swift A2UI Logos Runtime

- [x] Inspect Logos Basecamp and Logos docs for current runtime/module wording.
- [x] Add a Logos Basecamp runtime profile for A2UI apps.
- [x] Surface Logos as a selectable A2UI app runtime in the Swift panel.
- [x] Add Logos runtime status and explanations to the runtime grid.
- [x] Add focused unit tests for the Logos A2UI runtime offering.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## AFMarket A2A Expert Training

- [x] Create tracker issue for AFMarket A2A expert marketplace and embedded expert training (#113).
- [x] Inspect Swift AFMarket service, router, registry, node, Copilot, and panel surfaces.
- [x] Add typed Swift models for peer AFM experts, A2A calls, embedded training jobs, fine-tune policy, and publish readiness.
- [x] Extend runtime bridge/view model with local training job creation and A2A peer expert call previews/results.
- [x] Surface AFMarket peer experts and embedded training jobs in the Swift AFM services panel.
- [x] Add focused Swift tests for contracts, lifecycle, and safe fallback labeling.
- [x] Verify the Swift test lane locally.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #113.

## Swift Chain Trust Parent Issue Closure

- [x] Confirm open GitHub issues #59-#66 are the remaining chain-trust parent issues.
- [x] Verify the completed Swift chain-trust implementation still passes locally.
- [x] Close completed parent issues #59-#66 with implementation and verification notes.
- [x] Commit and push only scoped status updates.

## A2UI Imageboard Demo App

- [x] Create tracker issue for the imageboard demo app (#112).
- [x] Inspect agent app manifest, app-store metadata, and registry test surfaces.
- [x] Add an Imageboard A2UI app with boards, threads, image upload metadata, comments, and safe posting instructions.
- [x] Add focused registry tests for imageboard metadata, approval gates, and rendered task instructions.
- [x] Verify relevant Rust/frontend tests locally.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #112.

## Swift Wallet Capability Contracts

- [x] Create tracker issue for wallet and chain capability contracts (#111).
- [x] Inspect Swift A2UI, MCP, runtime bridge, wallet/explorer, and chain-trust surfaces.
- [x] Add typed wallet and chain capability contracts for local apps and MCP servers.
- [x] Add native embedded wallet creation as an alternative to external wallet connection.
- [x] Render install/runtime permission and transaction approval surfaces in Swift UI.
- [x] Add focused tests for capability defaults, permission enforcement, transaction requests, policy receipts, and embedded wallet creation.
- [x] Verify the Swift build/test lane locally.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #111.

## Web Landing Page Refresh

- [x] Create tracker issue for web landing page refresh (#110).
- [x] Inspect current `web` landing page structure and existing messaging.
- [x] Update landing page copy/sections for A2UI app store apps, DOM traversal, wallet/explorer, and crypto chain-trust work.
- [x] Keep claims accurate around approval gates, local policy receipts, and production verifier limitations.
- [x] Verify the web build locally.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #110.

## A2UI Agent App Store UI

- [x] Create tracker issue for app-store style A2UI agent app UI (#109).
- [x] Replace the raw app runner list with store cards, install state, and open/run flow.
- [x] Keep A2UI, DOM traversal, and approval-gate metadata visible on app cards.
- [x] Add focused frontend tests for install, open, quick prompt, launch, and schedule behavior.
- [x] Verify relevant frontend tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #109.

## A2UI Agent App Concepts

- [x] Create GitHub issue for Shopping and Returns Agent (#103).
- [x] Create GitHub issue for Form-Filling Concierge (#104).
- [x] Create GitHub issue for Conference Trip Agent (#105).
- [x] Create GitHub issue for Travel Disruption Rebooker (#106).
- [x] Create GitHub issue for Travel Booker (#107).
- [x] Create GitHub issue for Apartment and Stay Finder (#108).

## A2UI Travel Booker Agent App

- [x] Triage existing agent app registry, A2UI surface, and DOM traversal tools.
- [x] Create tracker issue for Travel Booker (#107).
- [x] Add Travel Booker to the agent app manifest with A2UI and DOM traversal instructions.
- [x] Add focused tests for Travel Booker metadata and rendered task instructions.
- [x] Verify relevant Rust/frontend tests.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #107.

## A2UI Agent App Catalog Completion

- [x] Confirm remaining demo app issues are open and not blocked by product decisions (#103, #104, #105, #106, #108).
- [x] Add Travel Disruption Rebooker, Conference Trip Agent, Form-Filling Concierge, Shopping and Returns Agent, and Apartment and Stay Finder to the agent app manifest.
- [x] Add focused registry tests for the complete A2UI app catalog.
- [x] Verify relevant Rust/frontend tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issues #103, #104, #105, #106, and #108.

## Swift Build Warning Cleanup

- [x] Inspect reported app category, SwiftUI `onChange`, and MCP default-server diagnostics.
- [x] Add an app category to the Swift Info.plist.
- [x] Update deprecated SwiftUI `onChange` usage.
- [x] Make MCP default server seeds usable from nonisolated runtime configuration.
- [x] Verify the Swift/Xcode build locally.
- [x] Commit and push only scoped files.

## Swift A2UI Token Rendering

- [x] Inspect `a2ui-swift` package shape and current Swift package setup.
- [x] Import `A2UISwiftUI`/`A2UISwiftCore` into the Xcode project.
- [x] Add a Swift A2UI token renderer model backed by the package parser/view model.
- [x] Add a top-level A2UI panel with sample token rendering and action logging.
- [x] Add focused unit/UI tests for token parsing and panel visibility.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## Swift MCP Server Connection UI

- [x] Inspect existing desktop MCP profile support and Swift runtime surfaces.
- [x] Add Swift MCP server configuration/status models and bridge actions.
- [x] Add a top-level MCP panel for enabling and connecting HTTP, WebSocket, and stdio servers.
- [x] Add focused unit/UI tests for MCP server connection UI.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## Swift Wallet Top-Level Navigation

- [x] Inspect current Swift panel/sidebar and wallet explorer surfaces.
- [x] Promote Wallet to a top-level browser panel and sidebar section.
- [x] Add focused tests for wallet panel navigation.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push only scoped files.

## Swift Wallet And Blockchain Explorer Parity

- [x] Triage missing Swift blockchain explorer and wallet parity from #102.
- [x] Create tracker issue for Swift wallet/explorer parity (#102).
- [x] Add Swift wallet/explorer models for networks, accounts, balances, transfer previews, receipts, and explorer targets.
- [x] Seed explorer and wallet network coverage for Bitcoin, Ethereum/EVM/L2s, Solana, Cosmos/Tendermint, Substrate/Polkadot, Avalanche, TRON, XRP Ledger, Sui, and Aptos.
- [x] Extend the runtime bridge with portfolio state, network switching, preview, approval-gated signing receipts, and broadcast-unavailable labeling.
- [x] Add a Swift runtime wallet/explorer panel with chain trust labels and explorer links.
- [x] Add focused Swift unit tests for wallet/explorer behavior and trust labeling.
- [x] Verify Swift tests and macOS build.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #102.

## Swift Recents Navigation Bug

- [x] Triage recents/history navigation report from #101.
- [x] Create tracker issue for recents links not loading (#101).
- [x] Add a focused Swift regression test for opening recent/history entries.
- [x] Make the recents sidebar use the shared history-opening path.
- [x] Dedupe and move reopened history entries to the top.
- [x] Verify Swift tests and macOS build.
- [x] Commit and push only scoped files.
- [x] Update and close GitHub issue #101.

## Swift Move-Chain Trust Foundation Slice

- [x] Triage Sui/Aptos Move-chain trust-state gap from #67.
- [x] Create tracker issue for Swift Move-chain Sui/Aptos chain trust foundation (#100).
- [x] Add shared Swift Move-chain metadata for Sui/Aptos networks, endpoint config, checkpoint/ledger snapshot, committee/validator set, signature, object/account/transaction proof, verification result, and service snapshot models.
- [x] Add fixture-backed Sui checkpoint committee quorum and Aptos ledger-info validator quorum validation.
- [x] Add stale checkpoint/ledger detection and unsupported production verifier labeling.
- [x] Add local Sui object/transaction-effects and Aptos account/transaction proof verification bound to checkpoint/ledger roots.
- [x] Add weak quorum, stale, failed, and API/RPC fallback labeling.
- [x] Add Move service client contract and fixture-backed `services/chain-trust` endpoints for Sui and Aptos.
- [x] Bind Move-chain snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for chain routing, status modeling, stale detection, proof verification, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift XRP Ledger Chain Trust Foundation Slice

- [x] Triage XRP Ledger validated/fallback trust-state gap from #66.
- [x] Create tracker issue for Swift XRP Ledger chain trust foundation (#99).
- [x] Add Swift XRPL network metadata, endpoint config, validated ledger, UNL/trust-anchor, validation vote, account/trust-line/payment proof, verification result, and service snapshot models.
- [x] Add fixture-backed UNL quorum validation with configured/effective UNL assumptions.
- [x] Add stale validated-ledger detection and unsupported production verifier labeling.
- [x] Add local account, trust-line, and payment metadata proof verification bound to validated ledger roots.
- [x] Add weak quorum, stale, failed, and API/RPC fallback labeling.
- [x] Add XRPL service client contract and fixture-backed `services/chain-trust` endpoints.
- [x] Bind XRPL snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for routing, status modeling, stale detection, proof verification, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift TRON Chain Trust Foundation Slice

- [x] Triage TRON light-client/proof-verified fallback gap from #65.
- [x] Create tracker issue for Swift TRON chain trust foundation (#98).
- [x] Add Swift TRON network metadata, endpoint config, witness set, block header, account/token proof, receipt proof, verification result, and service snapshot models.
- [x] Add fixture-backed delegated-proof-of-stake witness quorum validation.
- [x] Add stale block detection and unsupported production light-client labeling.
- [x] Add local account/token and transaction receipt proof verification bound to block roots.
- [x] Add weak quorum, stale, failed, and API/RPC fallback labeling.
- [x] Add TRON service client contract and fixture-backed `services/chain-trust` endpoints.
- [x] Bind TRON snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for routing, status modeling, stale detection, proof verification, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Avalanche Chain Trust Foundation Slice

- [x] Triage Avalanche light-client gap from #64.
- [x] Create tracker issue for Swift Avalanche chain trust foundation (#97).
- [x] Add Swift Avalanche network/C-Chain metadata, endpoint config, accepted block, validator set, finality evidence, EVM proof bridge, verification result, and service snapshot models.
- [x] Add fixture-backed Snowman accepted-finality validation with validator-weight threshold checks.
- [x] Add C-Chain EVM account/storage/receipt proof verification bound to the accepted Avalanche block.
- [x] Add weak quorum, chain mismatch, stale, failed, and RPC fallback labeling.
- [x] Add Avalanche service client contract and fixture-backed `services/chain-trust` endpoints.
- [x] Bind Avalanche snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for routing, finality status, proof verification, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Polkadot/Substrate Chain Trust Foundation Slice

- [x] Triage Polkadot/Substrate light-client gap from #63.
- [x] Create tracker issue for Swift Polkadot/Substrate chain trust foundation (#96).
- [x] Add Swift Substrate chain spec metadata, endpoint config, finalized header, GRANDPA authority set, finality justification, conflict evidence, storage proof, verification result, and service snapshot models.
- [x] Add fixture-backed GRANDPA finality validation with authority-weight threshold checks.
- [x] Add local storage proof verification against finalized header state roots.
- [x] Add conflicting GRANDPA justification detection with explicit failed state and RPC fallback labeling.
- [x] Add Substrate service client contract and fixture-backed `services/chain-trust` endpoints.
- [x] Bind Substrate snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for chain-spec routing, finalized header status, storage proof verification, conflict handling, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Cosmos/Tendermint Chain Trust Foundation Slice

- [x] Triage Cosmos/Tendermint light-client gap from #62.
- [x] Create tracker issue for Swift Cosmos/Tendermint chain trust foundation (#95).
- [x] Add Swift Cosmos chain metadata, endpoint, Tendermint header, validator set, commit signature, trust-period, conflict evidence, and service snapshot models.
- [x] Add fixture-backed Tendermint header/commit validation with validator-power threshold checks.
- [x] Add trust-period expiry and conflicting commit detection with explicit stale/failed states.
- [x] Add Cosmos service client contract and fixture-backed `services/chain-trust` endpoints.
- [x] Bind Cosmos snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for chain routing, header verification, expiry, conflict handling, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Solana Chain Trust Foundation Slice

- [x] Triage Solana light-client gap from #61.
- [x] Create tracker issue for Swift Solana chain trust foundation (#94).
- [x] Add Swift Solana cluster, endpoint, slot/root, proof, transaction/account status, and service snapshot models.
- [x] Add local fixture-proof validation for account and transaction-status evidence.
- [x] Add stale slot/root detection and explicit RPC fallback labeling.
- [x] Add Solana service client contract and fixture-backed `services/chain-trust` endpoints.
- [x] Bind Solana snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for status modeling, stale detection, fallback, service contract, registry updates, and runtime refresh.
- [x] Verify local service checks plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Ethereum/EVM Light Client Foundation Slice

- [x] Triage Ethereum/EVM light-client gap from #60.
- [x] Create tracker issue for Swift Ethereum/EVM light-client foundation (#93).
- [x] Add Swift Ethereum/EVM chain, endpoint, checkpoint, header, proof, and service snapshot models.
- [x] Add local verifier primitives for fixture-backed account/storage/receipt/log evidence.
- [x] Add Ethereum/EVM service client contract for `./services` chain-trust status and proof verification endpoints.
- [x] Extend `services/chain-trust` with fixture-backed Ethereum/EVM status and proof verification endpoints.
- [x] Bind Ethereum/EVM snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests for routing, proof validation, fallback, registry updates, and runtime refresh.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Local Chain Trust Bitcoin Service Slice

- [x] Triage remaining Bitcoin service gap from #59.
- [x] Create tracker issue for local chain-trust Bitcoin service (#92).
- [x] Add `services/chain-trust` workspace package with health, snapshot, lint, and self-test commands.
- [x] Expose fixture-backed Bitcoin status endpoints for the Swift `/v1/bitcoin/status` contract.
- [x] Expose Bitcoin transaction inclusion verification endpoints that check header hash and Merkle evidence locally.
- [x] Add root workspace script coverage for the chain-trust service.
- [x] Verify service lint/self-test plus Swift tests/build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Bitcoin Light Client Foundation Slice

- [x] Triage Bitcoin SPV/compact-filter gap from #59.
- [x] Create tracker issue for Swift Bitcoin light-client verifier foundation (#91).
- [x] Add Swift Bitcoin header/checkpoint/Merkle proof/service snapshot/sync models.
- [x] Add a Swift Bitcoin light-client service endpoint configuration and HTTP client contract for future `./services` chain-trust endpoints.
- [x] Implement local verifier primitives for header hashing, chain-work ordering, Merkle inclusion, stale headers, and reorg detection.
- [x] Bind Bitcoin light-client snapshots into the shared chain trust registry/runtime status.
- [x] Add focused Swift unit tests including known Bitcoin genesis header fixture coverage.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift Chain Trust Registry Foundation Slice

- [x] Triage shared chain-trust registry gap from #68.
- [x] Create tracker issue for Swift chain trust registry foundation (#90).
- [x] Add shared Swift chain registry/status/proof/checkpoint models.
- [x] Seed supported chain families for Bitcoin, Ethereum/EVM/L2s, Solana, Cosmos/Tendermint, Polkadot/Substrate, Avalanche, TRON, XRP Ledger, Sui, and Aptos.
- [x] Surface chain trust state in Swift runtime status/UI without overstating gateway/RPC fallback.
- [x] Bind AFMarket settlement evidence into the chain trust registry.
- [x] Add focused Swift unit tests for registry coverage, fallback labeling, runtime status, and AFMarket settlement binding.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift LLM Router Service Adapter Slice

- [x] Triage remaining provider/tool-call gap from #72.
- [x] Create tracker issue for Swift LLM router service adapter (#89).
- [x] Add Swift LLM router endpoint configuration, snapshot, model, completion, usage, and tool-call models.
- [x] Add a Swift LLM router service client for health, model discovery, and completion calls.
- [x] Surface the router-backed provider in the Swift model registry/runtime status.
- [x] Route selected Swift LLM conversation runs through the LLM router before AFMarket/local fallback.
- [x] Record router completion and proposed tool-call state in Copilot activity.
- [x] Add focused Swift unit tests for discovery, completion payloads, runtime routing, model selection, and activity events.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift OpenMind Correction And Review Slice

- [x] Triage remaining OpenMind/BrIAn correction and review gap from #70.
- [x] Create tracker issue for memory correction and review affordances (#88).
- [x] Add Swift OpenMind review-task and correction outcome models.
- [x] Add direct HTTP and JSON-RPC client support for review tasks and corrections.
- [x] Surface review-task and latest correction state in the Swift runtime/Copilot UI.
- [x] Add Copilot activity events for memory correction requests and outcomes.
- [x] Add focused Swift unit tests for review resources, correction calls, and view-model behavior.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

## Swift OpenMind MCP Transport Negotiation Slice

- [x] Triage remaining OpenMind/BrIAn transport negotiation gap from #70.
- [x] Create tracker issue for OpenMind MCP transport negotiation (#87).
- [x] Add Swift OpenMind transport preference/configuration models.
- [x] Add negotiated transport metadata to OpenMind runtime/capability state.
- [x] Negotiate direct HTTP versus JSON-RPC HTTP bridge capabilities.
- [x] Add JSON-RPC tool/resource wrappers while preserving direct HTTP compatibility.
- [x] Normalize JSON-RPC structuredContent responses into existing typed models.
- [x] Add focused Swift unit tests for negotiation, recall, resources, and writeback.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-openmind-transport-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-openmind-transport-tests -only-testing:dBrowserTests` passed.

## Swift AFMarket Proof And Settlement Verification Slice

- [x] Triage remaining AFMarket proof/settlement verification gap from #69.
- [x] Create tracker issue for proof and settlement verification reporting (#86).
- [x] Add Swift AFMarket verification report and check models.
- [x] Decode richer AFMarket proof, public input, escrow, transaction, and deadline metadata.
- [x] Verify task, output commitment, proof public input, and nonce binding where present.
- [x] Classify mock, locally consistent, pending, anchored, and failed verification states.
- [x] Surface verification summaries and checks in Copilot activity/runtime suggestions.
- [x] Add focused Swift unit tests for production-like and local/mock verification reports.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-afmarket-verification-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-afmarket-verification-tests -only-testing:dBrowserTests` passed.

## Swift AFMarket Marketplace Runner Pack Slice

- [x] Triage remaining AFMarket marketplace pack gap from #69.
- [x] Create tracker issue for marketplace runner-pack ingestion (#85).
- [x] Add optional Swift AFMarket marketplace endpoint configuration.
- [x] Add typed Swift marketplace runner-pack, policy, prompting, royalty, and hash models.
- [x] Merge marketplace packs into Swift AFM service snapshots and runner-pack selection.
- [x] Surface marketplace pack counts and policy/royalty metadata in runtime status.
- [x] Add focused Swift unit tests for marketplace decoding, pack merging, and Copilot surfacing.
- [x] Verify local Swift tests and build.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-afmarket-marketplace-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-afmarket-marketplace-tests -only-testing:dBrowserTests` passed.

## Swift AFMarket V1 Registry And Route Slice

- [x] Triage remaining AFMarket v1 compatibility gaps from #69.
- [x] Create tracker issue for registry bundle and route lease metadata (#84).
- [x] Add typed Swift AFMarket expert, bundle, route lease, and settlement metadata models.
- [x] Extend AFMServicesClient snapshot with `/v1/experts` and `/v1/bundles` support plus local fallback.
- [x] Extend AFMServicesClient route with `/v1/route` request metadata and local `/route` fallback.
- [x] Surface route lease, reward, SLA, and chain metadata in Copilot/runtime status.
- [x] Add focused Swift unit tests for v1 registry, routing, fallback, and Copilot summaries.
- [x] Verify local builds/tests.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-afmarket-v1-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-afmarket-v1-tests -only-testing:dBrowserTests` passed.

## Swift OpenMind Evidence Bundle And Step-Up Slice

- [x] Triage the remaining BrIAn/OpenMind evidence and step-up gaps from #70.
- [x] Create tracker issue for evidence bundle recall and step-up requests (#83).
- [x] Add typed Swift OpenMind evidence bundle and step-up request models.
- [x] Extend OpenMindMemoryClient recall with evidence bundle retrieval and resilient fallback.
- [x] Add a Swift step-up request action using the denied recall intent.
- [x] Surface evidence bundle and step-up request state in Copilot/OpenMind UI.
- [x] Add focused Swift unit tests for evidence bundles and step-up requests.
- [x] Verify local builds/tests.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-openmind-evidence-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-openmind-evidence-tests -only-testing:dBrowserTests` passed.

## Swift LLM Conversation Persistence Slice

- [x] Triage the remaining persistence gap from #72.
- [x] Create tracker issue for persisted Swift LLM conversation state (#82).
- [x] Add a JSON-backed Swift LLM conversation store with ephemeral test support.
- [x] Load and validate persisted conversation/model state in BrowserViewModel.
- [x] Persist conversation mutations after messages, model switches, context events, and fallbacks.
- [x] Add a UI action to start a fresh persisted conversation.
- [x] Add focused Swift unit tests for restore and reset behavior.
- [x] Verify local builds/tests.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-llm-persistence-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-llm-persistence-tests -only-testing:dBrowserTests` passed.

## Swift LLM Conversation And Model Switching Slice

- [x] Triage open Swift LLM issue #72 and choose the first implementation slice.
- [x] Create tracker issue for the conversation/model switching work (#81).
- [x] Add provider-neutral Swift conversation ledger models.
- [x] Add Swift model registry and context rendering/compression helpers.
- [x] Wire BrowserViewModel conversation send, model switching, and Copilot run continuity.
- [x] Replace the narrow Copilot prompt/result surface with a chat-style model-aware UI.
- [x] Add focused Swift unit tests.
- [x] Verify local builds/tests.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-llm-chat-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-llm-chat-tests -only-testing:dBrowserTests` passed.

## Swift OpenMind Governed Writeback And Continuity Slice

- [x] Triage remaining BrIAn/OpenMind gaps from #70.
- [x] Create tracker issue for writeback/continuity work (#80).
- [x] Add typed OpenMind continuity/posture/resource snapshot models.
- [x] Extend OpenMindMemoryClient with continuity/posture refresh and explicit writeback metadata.
- [x] Add a user-triggered Copilot memory writeback action.
- [x] Surface writeback outcome and BrIAn posture/continuity in Swift UI.
- [x] Add focused Swift unit tests.
- [x] Verify local builds/tests.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-openmind-writeback-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-openmind-writeback-tests -only-testing:dBrowserTests` passed.

## Swift AFMarket Node And Settlement Slice

- [x] Triage remaining AFMarket implementation gaps from #69.
- [x] Create tracker issue for node/attestation/settlement work (#79).
- [x] Add a local `./services/node` AFM node-agent stub and workspace scripts.
- [x] Extend Swift AFM service configuration and snapshots with node availability.
- [x] Add Swift install, dispatch, attestation, proof, and settlement models.
- [x] Route service-backed Copilot through node install/dispatch when available.
- [x] Surface AFMarket install, dispatch, attestation, proof, and settlement state in Swift UI/activity.
- [x] Add focused Swift and service tests.
- [x] Verify local builds/tests.
- [x] Commit and push only scoped files.
- [x] Update and close completed GitHub issues.

Validation notes:

- `npm --prefix services/node test` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-afm-node-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-afm-node-tests -only-testing:dBrowserTests` passed.

## Swift Service-Backed Strawberry Integrations

- [x] Triage remaining Swift Strawberry service issues (#69 and #70).
- [x] Create tracker issue for the implementation batch (#78).
- [x] Expand Swift AFM service state so the app surfaces router, registry, and pipelines data from `./services`.
- [x] Add selected runner-pack intent to Swift Copilot requests and service-backed job enqueue.
- [x] Add typed OpenMind/BrIAn memory capability, access, recall, and writeback models.
- [x] Integrate governed memory recall states into Copilot run activity.
- [x] Add focused Swift unit tests for AFM service surfacing and memory outcomes.
- [x] Verify the Swift/Xcode build and focused tests locally.
- [x] Commit and push only the scoped service integration changes.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-service-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-service-tests-2 -only-testing:dBrowserTests` passed.

## Swift Strawberry Open Issues Build

- [x] Triage open GitHub issues and select the Swift Strawberry sequence (#50-#58).
- [x] Create tracker issue for the implementation batch (#77).
- [x] Implement WKWebView automation, DOM query/action, and page snapshot primitives (#50-#53).
- [x] Implement Copilot activity, cancellation, credit metering, workflows, concurrent runs, and Smart History recall (#54-#58).
- [x] Add focused Swift unit tests for the new Strawberry primitives and surfaces.
- [x] Verify the Swift/Xcode build and focused tests locally.
- [x] Commit and push only the scoped Strawberry changes.
- [x] Update and close completed GitHub issues.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS' -derivedDataPath /tmp/dBrowser-strawberry-build` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-strawberry-tests -only-testing:dBrowserTests` passed.

## KeyMeIn Secret Handling Decision

- [x] Inspect `KeyMeIn/` docs, browser integration notes, SDK notes, and security checklist.
- [x] Create a GitHub issue deciding whether KeyMeIn should keep dBrowser wallet secrets (#75).
- [x] Capture the recommended role for KeyMeIn versus Keychain/Secure Enclave and hardware-backed signers.
- [x] Verify the status-only change locally.
- [x] Commit and push only the scoped status update.

## Swift Blockchain Wallet Code Investigation

- [x] Inspect current dBrowser wallet simulator, architecture docs, and light-client issue map.
- [x] Research primary-source Swift/native SDK options for Bitcoin, Ethereum/EVM, Solana, Cosmos, Substrate, Avalanche, TRON, XRPL, Sui, and Aptos wallets.
- [x] Create a GitHub issue with the recommended Swift wallet code stack and investigation plan (#76).
- [x] Capture the recommended shared wallet architecture and per-chain library choices.
- [x] Verify the status-only change locally.
- [x] Commit and push only the scoped status update.

Validation notes:

- `git diff --check -- STATUS.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Kline Runtime Boundary Decision

- [x] Inspect `../Kline` app/docs/package structure and identify its runtime boundary.
- [x] Create a GitHub issue deciding whether all of Kline should be integrated or kept as a separate agent runtime (#74).
- [x] Capture overlaps with dBrowser Swift packages, likely integration boundaries, and recommendation.
- [x] Verify the status-only change locally.
- [x] Commit and push only the scoped status update.

Validation notes:

- `git diff --check -- STATUS.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## OpenClaw Integration Investigation Plan

- [x] Inspect `../clawdex/openclaw` top-level product docs, package structure, Swift companion app surfaces, gateway/MCP/plugin/memory areas, and channel scope.
- [x] Create a GitHub issue to investigate whether integrating all of OpenClaw into dBrowser makes sense (#73).
- [x] Capture pros, cons, overlaps, and likely integration boundaries.
- [x] Verify the documentation/status-only change locally.
- [x] Commit and push only the scoped status update.

Validation notes:

- `git diff --check -- STATUS.md` passed.
- `LC_ALL=C grep -n '[^ -~]' STATUS.md || true` produced no non-ASCII matches.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.

## Documentation Consolidation Plan

- [x] Inventory existing `./docs` narrative files and supporting metadata.
- [x] Create a GitHub issue for consolidating docs into one current architecture and plan (#71).
- [x] Create a GitHub issue for Swift LLM desktop UI and context-preserving model switching (#72).
- [x] Read the current docs and identify the architecture, integrations, and implementation roadmap to preserve.
- [x] Consolidate narrative docs into one canonical current architecture and plan.
- [x] Verify Markdown hygiene and local build/test requirements.
- [x] Commit and push only the scoped documentation/status updates.

## Swift BrIAn Personal Memory Integration Plan

- [x] Inspect `../OpenMind/BrIAn` README, OpenMind MCP client/server, OMPS routes, and control-plane notes.
- [x] Create a GitHub issue for integrating Swift Strawberry equivalence with BrIAn/OpenMind MCP (#70).
- [x] Update the Swift Strawberry plan with BrIAn personal-memory integration requirements.
- [x] Verify the documentation-only change locally.
- [x] Commit and push only the scoped status and plan updates.

Validation notes:

- `git diff --check -- README.md STATUS.md STRAWBERRY_SWIFT.md docs/ARCHITECTURE.md docs/README.md docs/ai/system_map.yaml docs/ai/dev_commands.yaml` passed.
- `LC_ALL=C grep -n '[^ -~]' README.md STATUS.md STRAWBERRY_SWIFT.md docs/ARCHITECTURE.md docs/README.md docs/ai/system_map.yaml docs/ai/dev_commands.yaml || true` produced no non-ASCII matches.
- `ruby -e "require 'yaml'; ARGV.each { |f| YAML.load_file(f); puts f }" docs/ai/system_map.yaml docs/ai/dev_commands.yaml` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.

## Swift AFMarket Integration Plan

- [x] Inspect `../AFMarket` marketplace, router, registry, node, contracts, pipelines, and Swift ZKAI surfaces.
- [x] Create a GitHub issue for integrating Swift Strawberry equivalence with `../AFMarket` (#69).
- [x] Update the Swift Strawberry plan with AFMarket integration requirements.
- [x] Verify the documentation-only change locally.
- [x] Commit and push only the scoped status and plan updates.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.

## Swift Strawberry Equivalence Plan

- [x] Create GitHub issues for each Swift Strawberry equivalence step (#50-#58).
- [x] Create GitHub issues for major-chain Swift light-client integration (#59-#68).
- [x] Draft a Swift-app-specific Strawberry equivalence plan from the existing Rust plan.
- [x] Verify the local Swift project still builds/tests after the documentation change.
- [x] Commit and push only the scoped status and plan updates.

Validation notes:

- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS'` passed.
- `xcodebuild test -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -only-testing:dBrowserTests` passed.
- Full `xcodebuild test` still fails in existing macOS UI tests: `dBrowserUITests.testExample`, `testGatewayStartingPointsRenderRequiredURLs`, `testIPFSStartingPointsRenderAndOpenThroughBridge`, and `testPanelButtonsShowPanelContent`.

## iOS Architecture Light-Client Emphasis

- [x] Inspect current light-client docs and blockchain runtime surface.
- [x] Update the architecture/runtime explanations to make embedded blockchain light clients first-class.
- [x] Add focused tests for light-client architecture coverage.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push the scoped light-client architecture change.

## iOS Architecture Overview Button

- [x] Inspect ZeroK and current AFM runtime surfaces.
- [x] Add an architecture overview feature button covering AF Market, ZeroK, and LLM Gateway.
- [x] Add focused tests for architecture explanation coverage.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push the scoped architecture overview change.

## Zero Knowledge Gateway Entry Points

- [x] Capture required gateway URLs for the Swift shell.
- [x] Add first-class LLM OS and zero-knowledge gateway navigation targets.
- [x] Add focused tests for required gateway URLs.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit the scoped gateway change.

## iOS URL Autocomplete

- [x] Inspect Swift browser history and address-entry flow.
- [x] Add history-backed URL autocomplete suggestions.
- [x] Add focused unit tests for autocomplete matching and ordering.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit the scoped autocomplete change.

## iOS Gemma MLX Bundle

- [x] Search the wider `~/dev/advatar` workspace for existing MLX-optimized Gemma artifacts.
- [x] Select the iPhone-sized Gemma bundle target and record the local source path.
- [x] Wire the Swift app to the current MLX Swift LM VLM package.
- [x] Add focused unit tests for model selection and package-backed model configuration.
- [x] Verify the Swift/Xcode build and test lane locally.
- [x] Commit and push the scoped Gemma integration.

## Swift AFM Services Integration

- [x] Create GitHub issue for Swift service-backed runtime work (#49).
- [x] Add Swift runtime bridge configuration and client for AFM router, registry, and pipelines services.
- [x] Wire Swift Copilot/status flows through those services with local fallback.
- [x] Add focused unit tests for service-backed and fallback behavior.
- [x] Verify Swift/Xcode build and AFM service package tests locally; Swift unit test execution is blocked by unrelated PersonaPlex/MLX test-link failures.
- [x] Commit and push the scoped changes.

## iOS Panel Navigation and IPFS Rendering

- [x] Add real panel content for History, Bookmarks, Copilot, and Runtime.
- [x] Add iOS panel controls that visibly switch between browser and panels.
- [x] Add focused unit/UI tests for IPFS starting points rendering and bridge navigation.
- [x] Run local Swift/Xcode validation.
- [x] Commit the panel and IPFS rendering work semantically.

## macOS WKWebView Network Entitlement

- [x] Add a macOS sandbox entitlement with outbound network client access.
- [x] Attach platform-specific entitlements in the Xcode project.
- [x] Verify the macOS destination build.

## Decentralized Web Starting Points

- [x] Add curated IPFS/IPNS starting points to the iOS home screen.
- [x] Route starting points through the existing decentralized runtime bridge.
- [x] Add focused tests for the starting-point data.
- [x] Run local Swift/Xcode validation.
- [x] Commit the starting-point work semantically.

## Push All Dangling Work

- [x] Commit semantic groups for all current changes.
- [x] Commit any remaining miscellaneous changes in a final cleanup commit.
- [x] Push all resulting commits.

## Runtime Button Details

- [x] Make runtime feature tiles clickable.
- [x] Add deeper runtime feature explanations.
- [x] Add focused tests for explanation coverage.
- [x] Run local Swift/Xcode validation.
- [x] Commit only files touched for this fix.

## iOS SwiftUI Compatibility Fix

- [x] Move address-field input modifiers behind platform-safe SwiftUI branches.
- [x] Verify the Xcode build after the compatibility fix.
- [x] Commit only files touched for this fix.

## iOS Runtime Bridges

- [x] Add a Swift runtime bridge contract for decentralized protocols, Copilot, wallet, and downloads.
- [x] Wire browser navigation and runtime status to the bridge.
- [x] Add focused bridge unit tests.
- [x] Run local Swift/Xcode validation.
- [x] Commit only files touched for this bridge work.

## iOS Xcode Integration

- [x] Inspect the new `swift/dBrowser` Xcode project structure.
- [x] Integrate the existing browser runtime experience into the Swift app shell.
- [x] Add focused tests for the iOS integration layer.
- [x] Run local Swift/Xcode and relevant frontend validation.
- [x] Commit only files touched for this integration.

## Architecture Review: ZK, AI, and iOS Feasibility

- [x] Review project implementation for correctness risks and architecture gaps.
- [x] Identify zero-knowledge proof opportunities.
- [x] Identify stronger AI integration opportunities.
- [x] Assess iOS feasibility from the current Tauri/Rust architecture.
- [x] Run local validation commands for the reviewed codebase.

## REVIEW.md Remediation

- [x] Resolve high dynamic execution review finding.
- [x] Complete secret/config material audit and document ownership.
- [x] Gate or document debug/CORS/insecure-transport scanner hits.
- [x] Remove or classify remaining HTML injection scanner hits.
- [x] Document nested manifest and package-manager ownership.
- [x] Harden runtime failure shortcuts identified in review evidence.
- [x] Run local validation and commit remediation.

## Code Review Gap Closure

- [x] Harden static review follow-ups: DOM injection sinks and panic/unsafe hotspots (#6).

## Walkthrough UX Remediation

- [x] Create GitHub issues for all 42 findings in `walkthrough.md` (#7-#48).
- [x] Fix P0 walkthrough blockers first: status bar production state, security indicator state, dead developer tools control, standard shortcuts, inline agent approvals, and command-palette settings action.
- [x] Fix first P1 tab/accessibility items: auto-create a replacement tab after closing the last tab, and add ARIA tab roles to the tab strip.
- [x] Fix tab affordance follow-ups: drag-drop insertion feedback, discoverable overflow controls, and stronger active tab state (#9-#11).
- [x] Fix tab-close focus management for keyboard users (#44).
- [x] Fix settings walkthrough cluster: distinct system theme state, explicit settings save/revert/reset flow, and batched backend sync (#15, #31, #32, #45).
- [x] Consolidate repeated NavigationBar tooltip providers (#17).
- [x] Fix downloads sidebar search and indeterminate progress affordances (#18, #21).
- [x] Fix bookmark edit action and durable bookmark persistence (#19, #20).
- [x] Optimize History and Downloads store subscriptions (#46).
- [x] Animate sidebar collapse and expand width changes (#22).
- [x] Fix content/homepage loading resilience: richer page loading feedback, user-facing webview errors, homepage fallback content, and probe skeleton/timeout (#23, #24, #26, #27).
- [x] Centralize and test native content bounds calibration (#25).
- [x] Resolve command palette URL-vs-command precedence (#35).
- [x] Add keyboard shortcut discovery dialog and command (#42).
- [x] Remove leftover Vite scaffold CSS and Lovable package metadata (#47, #48).
- [x] Show Tor routing status feedback in Settings (#33).
- [x] Improve Copilot run detail summaries and top-up confirmation (#40, #41).
- [x] Populate Site Info with backend security audit and certificate data (#36).
- [x] Add wallet connection and management dialog (#16).
- [x] Decompose CopilotPanel into focused section components (#37).
- [x] Add conversational Copilot interaction model (#39).
- [x] Run focused frontend validation for the completed walkthrough fixes.
- All walkthrough follow-ups created from `walkthrough.md` are fixed and closed in GitHub issues #7-#48.

## Signed DMG Distribution

- [x] Create a signed macOS DMG with the available local Apple Development identity.
- [x] Verify the packaged app/DMG locally and record the output artifact.
- [x] Gate production DMG builds on Developer ID signing and notarization credentials.

## Production Hardening

- [x] Enforce navigation security policy in the runtime instead of treating it as advisory state.
- [x] Remove sensitive IPC payload logging from release builds and make telemetry/logging opt-in for shipped binaries.
- [x] Replace timer-based page state in the runtime UI with native tab/page-load events from Tauri.
- [x] Turn downloads into a real background subsystem with event updates and only expose supported actions in the UI.
- [x] Gate browser automation capabilities by platform so unsupported desktop targets do not advertise broken agent tools.
- [x] Standardize CI on the supported runtime/frontend path and stop relying on the broken legacy frontend npm lane.
- [x] Align docs and defaults with the actual runtime architecture, including decentralized protocol handling and telemetry behavior.

## BrowserOS Feature Parity Assessment (#170)

Compare the supported native Swift product with BrowserOS using pinned, source-visible evidence; keep BrowserClaw-only capabilities and dBrowser's decentralized differentiation outside the common-core parity claim.

- [x] Pin the clean dBrowser `main` baseline and BrowserOS v0.47.16 source revision.
- [x] Inventory current browser, agent, model, MCP, workflow, privacy, distribution, and test capabilities on both sides.
- [x] Separate BrowserOS capabilities from BrowserClaw-only cockpit, replay, and isolated-agent-tab features.
- [x] Identify common-core parity gaps, dBrowser advantages, architecture constraints, evidence caveats, and licensing boundaries.
- [x] Create the detailed evidence-gated gap analysis, benchmark corpus, and phased closure plan in GitHub issue #170.
- [x] Verify the scoped status change and current macOS build, then commit and push only this assessment artifact.

Validation notes:

- `git diff --check -- STATUS.md` passed.
- `xcodebuild build -project swift/dBrowser/dBrowser.xcodeproj -scheme dBrowser -destination 'platform=macOS,arch=arm64' -derivedDataPath /tmp/dBrowser-browseros-parity-build CODE_SIGNING_ALLOWED=NO` passed.

## iOS Portability and Xcode Recommendations (#188)

- [x] Replace the `/usr/bin/dig` child process with an in-process DNS TXT resolver available on iOS.
- [x] Make managed private-overlay child-process launch explicitly unavailable on iOS while preserving desktop behavior.
- [x] Add regression coverage for DNS identity verification and the unsupported managed-runtime state.
- [x] Apply only the current Xcode-recommended project settings supported by the installed toolchain.
- [x] Verify focused macOS regression tests plus iOS Simulator and macOS application builds.
- [x] Commit and push the scoped changes, then close #188 with validation evidence.

Validation notes:

- Xcode 26.6 (`17F113`) arm64 iOS Simulator build passed with `CODE_SIGNING_ALLOWED=NO`.
- Xcode 26.6 arm64 macOS application build passed with `CODE_SIGNING_ALLOWED=NO`.
- Focused macOS tests passed for in-process DNS identity verification, invalid-name fail-closed behavior, and the unsupported iOS managed-runtime state.
- `git diff --check` passed.

## Opt-in Private-overlay Health Probes (#189)

- [x] Disable optional localhost private-overlay adapters in the production runtime default.
- [x] Preserve the explicit five-adapter localhost configuration for opt-in use and development.
- [x] Add regression coverage proving default startup performs no private-overlay health probes.
- [x] Verify focused tests plus iOS Simulator and macOS application builds.
- [x] Commit and push the scoped changes, then close #189 with validation evidence.

Validation notes:

- The focused default-configuration regression test passed and recorded zero health-check invocations.
- Xcode 26.6 arm64 iOS Simulator and macOS application builds passed with `CODE_SIGNING_ALLOWED=NO`.
- `git diff --check` passed.

## All-branch Mainline Consolidation (#190)

Resume checkpoint (2026-07-27):

- Starting `main`: `8fbe211` (clean and synchronized with `origin/main`).
- Clean linked worktrees: detached `a21d8c2` and `swiftlm-local-llms` at `4301a72`.
- Already contained in `main`: `agent/comet-context-parity`, `feature/app-intents`, `swiftlm-local-llms`, and detached `a21d8c2`.
- Outstanding branch tips to merge: AFM `2b25b4f`, GUI Playwright `756b616`, GUI Undici `2db6a9a`, root Playwright `33740c5`, and root Vite `cf0b5e1`.
- Resume order: AFM first, then the four dependency branches; preserve current mainline behavior during conflict resolution.

- [x] Merge every outstanding audited branch tip into `main`.
- [x] Confirm every local and remote branch tip is reachable from `main`.
- [x] Run validation appropriate to the combined changes.
- [x] Push consolidated `main` and close #190 with evidence.

Final evidence:

- Merged AFM marketplace metering and all four outstanding Dependabot branch tips; a post-merge `git fetch --prune origin` followed by `git branch --no-merged main -a` returned no branches.
- Preserved newer mainline `jsdom`, Vitest, and Tauri state while accepting Playwright 1.55.1, Undici 7.24.1, and Vite 5.4.21 branch changes; regenerated npm and pnpm lock metadata.
- `pnpm install --frozen-lockfile --offline` passed.
- AFM marketplace tests passed: 17 tests, 0 failures.
- GUI Vitest command passed and the Vite 5.4.21 production build succeeded.
- Both linked worktrees remained clean throughout consolidation.
- `git diff --check` passed.

- [x] #278 Publish the eleven-epic GWEC acceptance matrix, local reruns, source pins and open qualification gates.
- [x] #278 review (PR #279): per-case Linux assertion summaries re-derived from exported evidence, with the checker; the collector-loss 144 ms figure reproduced from retained timing. ZeroK sandbox-required probe rerun with command, image identity, exit status and redacted stderr under SHA256SUMS. Both original failures stay recorded, and the ZeroK positive gate stays blocked.
- [x] #278 follow-up review (r4901026204): the Linux checker fails explicitly on any absent mandatory file (action-probes.json for released cases), and the required files are documented. A synthetic self-test covers 6 cases; it fails against the previous checker. Published output regenerated: the passes are unchanged at 12/12, and the two failures are now 10/12 with action-probes.json missing.
- [x] #278 evidence-integrity recheck (comment 7668383810): every required file must also be listed in, and match, the manifest; a retained failure.json vetoes success; the exact assertion set is required; timing is reported only when manifest-bound. Four new self-test controls (10 total) fail against d83daf23. Regenerated: passes unchanged at 12/12; both failures now 9/12.
