# GWEC local continuation and qualification handoff

This handoff belongs to [Browser #231](https://github.com/advatar/Browser/issues/231) within the existing [GWEC programme, Browser #222](https://github.com/advatar/Browser/issues/222). It does not create another programme, authority service, workflow ledger or release claim. Read the latest issue discussions and actual PR/commit records before resuming: tracker prose can lag behind merges.

The [3 December owner status](OWNER_STATUS_2026-12-03.md) records all six newly published fixes, their exact source and test scopes, prior native/container work to preserve, and the remaining implementation in all eleven epics. Five remained drafts at the last check; ZeroK #96 had merged with its reviewed head unchanged. The record distinguishes missing integration from host-blocked qualification. Read it with this handoff; the programme is not complete.

## Evidence boundary and source pins

The cloud implementation can be reviewed and tested in the scopes recorded in this PR. Passing pure Python boundary tests does not qualify Chromium rendering, native WebKit, installed Kline authorization, consequential effects, hardware confidentiality or superiority over Polar. A browser sandbox or enterprise policy refusal is a blocked environment result, not a passing test. Never disable a sandbox, alter managed browser policy or substitute offline rendering for a required navigation gate.

The Kline source audit on 3 December 2026 used `2c2680092c6cfc533adb8aaed6b0dae391930231`. It includes merged [Kline #357](https://github.com/advatar/Kline/pull/357), [#358](https://github.com/advatar/Kline/pull/358) and the subsequent approval decision-time fix. Fetch current `main` and inspect later changes before editing. The two merged GWEC PRs establish wire/transport evidence; [Kline #348](https://github.com/advatar/Kline/issues/348) still requires installed multi-command authority, custody and recovery.

Kline is private and could be read through the connected GitHub API in the cloud session, but ordinary Git remote authentication was unavailable. Its mandatory live-remote worktree guard therefore could not be run honestly. No Kline feature checkout, implementation or guard exception was created. The authenticated local owner checkout is the continuation point. Swift/Xcode qualification must run on an appropriate local host; it is not established by this handoff.

Record these exact identifiers when publishing the composed result:

| Integration record | Required value |
| --- | --- |
| Browser implementation | [PR #232](https://github.com/advatar/Browser/pull/232) under issue #231, stacked on #230. Tested implementation: [`07d00a7a3ebdaee0364461df81b4f72d2d808bea`](https://github.com/advatar/Browser/commit/07d00a7a3ebdaee0364461df81b4f72d2d808bea); later handoff edits change documentation only. Resolve the current reviewed head with `git rev-parse HEAD`. Evidence is in [VERIFICATION.md](VERIFICATION.md). |
| Browser receiver modules | `gwec.py`: `f4978243abfa08f370264a8ecc036196965f0070`; `mcp_stdio.py`: `56f68f34fc8b0ba53bf64db6a4ef6993a5ab3ce8`; `mcp_https.py`: `aefd1f847de5e717e9bde559a6f3a1eb9c01f72b` |
| Kline installed lifecycle | Reviewed PR URL and tested immutable commit under #348 |
| Action release integration | [Action #153](https://github.com/advatar/Action/pull/153), immutable head [`876fa131b940a66e67bfda4691aa4a3bc3adde94`](https://github.com/advatar/Action/commit/876fa131b940a66e67bfda4691aa4a3bc3adde94), stacked on #149 under [#150](https://github.com/advatar/Action/issues/150). Public seam: `PoppyHttpTarget::release_journaled_feed`; 19 focused and 136 integration tests pass. Positive installed release and remote outcome observation remain unqualified. |
| Comparative/adversarial evaluation | [KlineBench #90](https://github.com/advatar/KlineBench/pull/90), immutable head [`31f5b64ebd9c85873adddc38e567e28d9ec7165f`](https://github.com/advatar/KlineBench/commit/31f5b64ebd9c85873adddc38e567e28d9ec7165f), under [#77](https://github.com/advatar/KlineBench/issues/77). [Executed HTTP report](evidence/2026-12-03/contracts-final/report.json): 4/7 observed successes, 3 blocked, no browser/replay/Polar comparison. |
| Native evidence qualifier | [BrIAn #964](https://github.com/advatar/BrIAn/pull/964), immutable head [`24cfba602f2ffa596edcde4fc2288119e3860bac`](https://github.com/advatar/BrIAn/commit/24cfba602f2ffa596edcde4fc2288119e3860bac). 20 portable regressions pass; current native rerun and physical-device/installed gates remain open. |
| Disclosure freshness | [OpenMind #463](https://github.com/advatar/OpenMind/pull/463), immutable head [`6d9914bd1497a827f40ac677b9ab93f86be0cbb3`](https://github.com/advatar/OpenMind/commit/6d9914bd1497a827f40ac677b9ab93f86be0cbb3), stacked on #459. 61 focused tests and authenticated facade smoke pass; process-local clock/deadline checks do not complete E6's registry/installed handoff. |
| Worker sandbox requirement | [ZeroK #96](https://github.com/advatar/ZeroK/pull/96), immutable head [`c63c0276d8f003bc0e775c2eb585370534a57bec`](https://github.com/advatar/ZeroK/commit/c63c0276d8f003bc0e775c2eb585370534a57bec). Real missing-engine HTTP test passes 1/1; full Chromium is selected and sandbox required. Fresh positive Linux image execution is still required. |

The existing Kline interop runner deliberately pins older Browser module blobs. Changed Browser source invalidates that evidence binding. Inspect the full source difference, update the expected pins in the same reviewed Kline unit, and rerun the actual Swift/TLS/Chromium journey. Never relax the hash check or copy old pass counts into a report for new source.

## Existing owners and dependency order

Keep these owners and issues; split implementation into scoped units under them instead of opening replacement epics.

| Workstream | Existing owner and issue | Dependency / boundary |
| --- | --- | --- |
| E1 common browser driver | [Browser #223](https://github.com/advatar/Browser/issues/223), navigation gate [#228](https://github.com/advatar/Browser/issues/228) | Shared E2 contract; E3 before effects |
| E2 capability/session contract | [Align #2117](https://github.com/advatar/Align/issues/2117) | Freeze version, provenance and refusal semantics; a fixture profile is not full Poppy conformance |
| E3 protected effect release | [Action #150](https://github.com/advatar/Action/issues/150) | Exact Effect/attempt, fresh Decide authorization and current required evidence |
| E4 durable execution | [Kline #348](https://github.com/advatar/Kline/issues/348) | E1/E2/E3; reuse existing runtime, journal, gates and consumption guard |
| E5 compiler and drift | [Browser #224](https://github.com/advatar/Browser/issues/224) | E1/E2; candidates require review; effects additionally require E3/E4 |
| E6 governed recall | [OpenMind #460](https://github.com/advatar/OpenMind/issues/460) | E2/E5 and installed E4 bindings |
| E7 review and handoff | [BrIAn #944](https://github.com/advatar/BrIAn/issues/944) | E1/E3/E4/E6; approvals do not manufacture missing authority |
| E8 confidential worker | [ZeroK #78](https://github.com/advatar/ZeroK/issues/78) | E1/E2/E3/E4; separate container and attested hardware evidence |
| E9 evaluation | [KlineBench #77](https://github.com/advatar/KlineBench/issues/77) | Preregister workload now; measured comparison only after relevant execution gates |
| E10 home-test demonstrator | [Metabolog #1825](https://github.com/advatar/Metabolog/issues/1825) | Compose E1-E7/E9 using synthetic data, with independent outcomes |
| E11 user-facing outcome parity | [Browser #225](https://github.com/advatar/Browser/issues/225) | E1/E4/E7/E9; connector auth/revoke, sessions, signed installation and supported platforms |

Read the current [architecture constitution](https://github.com/advatar/Align/blob/main/ARCHITECTURE_CONSTITUTION.md) and [machine-readable contract](https://github.com/advatar/Align/blob/main/contracts/architecture-constitution-v1.json) before changing cross-component contracts. Effect owns semantic identity, Auctor supplies authority facts, Decide authorizes the exact current attempt, Action owns generic final release, Causal owns independent observation and specialized enforcement, and Defender can only restrict. Kline execution and any successful receipt create no authority.

## Browser tests on an approved sandbox-capable host

Start from the final reviewed source, use the pinned Python dependency and an installed supported Chromium executable, and retain the full local test output and engine/toolchain versions. If using Playwright's bundled Chromium, install the version corresponding to the pinned dependency through the normal operator-approved installation process. Do not swap engines silently.

```sh
cd /path/to/Browser/services/gwec-headless
python3 -m pip install -r requirements.txt
python3 qualify.py --approved-owned-fixture-host --output qualification-runs/local-001
```

Use `--chromium /absolute/path/to/approved/chromium` on the qualifier when selecting an explicit engine. Set `CHROMIUM_PATH` to the same executable for component tests. An explicit engine selection is configuration, not evidence that the OS sandbox works.

The navigation result must distinguish actual browser document/iframe/SPA behavior from its exact-GET, no-redirect fetch-and-fulfill document transport. Retain the independent, method-complete origin logs and the separate forbidden sink log. A passing intercepted fixture does not establish OS-wide egress confinement. Continue the existing #228 route matrix for service workers, WebSockets, redirects, downloads, uploads, implicit effects, cancellation and recovery; unqualified channels stay unsupported. Reuse the existing native WebKit qualification runners from the #210/#213 work and report their platform-specific results separately.

Calculate reviewed receiver pins from the Browser repository root:

```sh
git rev-parse HEAD
git hash-object services/gwec-headless/gwec.py
git hash-object services/gwec-headless/mcp_stdio.py
git hash-object services/gwec-headless/mcp_https.py
git diff --check
```

## Kline: authenticated work-unit claim

Run from the existing authenticated owner checkout. Check for unrelated local work; never reset or stage it. The commands below use the established local Advatar workspace path. If it differs, change the path consistently before running. A guard refusal must be reconciled with the current owner; it is not permission to use another branch name or a synthetic local remote.

```sh
cd /Users/johansellstrom/dev/advatar/Kline
git fetch origin --prune
git status --short
git branch -r --no-merged origin/main

python3 scripts/worktree-preflight.py claim \
  --issue 348 \
  --branch feat/348-gwec-installed-lifecycle \
  --worktree /Users/johansellstrom/dev/advatar/Kline-348-gwec-installed-lifecycle \
  --owner codex-gwec-348

git worktree add \
  -b feat/348-gwec-installed-lifecycle \
  /Users/johansellstrom/dev/advatar/Kline-348-gwec-installed-lifecycle \
  origin/main

cd /Users/johansellstrom/dev/advatar/Kline-348-gwec-installed-lifecycle
python3 scripts/worktree-preflight.py check
```

Only create the worktree after a successful claim. If that exact unit already exists, reuse its reserved checkout instead of repeating `git worktree add`. Read the latest `AGENTS.md`, update `STATUS.md` and existing #348 with the scoped plan, and preserve the repository-wide one-unit rule throughout implementation and cleanup.

### Installed lifecycle implementation seams

- `Packages/KlineCore/Sources/KlineCapabilities/GWECFixtureMCPWire.swift` is a nonauthorizing codec. Keep one host-owned instance; a copied value or prepared command cannot grant dispatch permission.
- `Kline/AgentCore/SurfaceIOBoundary.swift` contains `GovernedMCPHTTPTransport`. Add a bounded one-command transport path through that same boundary. Do not hide initialization, discovery or termination under the existing single-call grant.
- `Kline/SelfImprovement/GovernedCapabilityMCPRuntime.swift` owns the existing ActionSpecs, distinct connection/data-release/invocation grants, sealed argument handling, `GateChokepoint` and `SingleUseConsumptionGuard`. Reuse them rather than adding another authority store.
- `Kline/SelfImprovement/ExecutionFabricMCPRelease.swift` demonstrates checks against host-owned current principal, route and revoked bindings before vault resolution and again immediately before transport dispatch. Extend the installed path using the same separation.
- Reuse existing workflow journal/outcome storage for durable uncertainty and restart recovery. An in-memory session or its serialized copy is never restart authorization.

The bounded fixture protocol has five explicit network commands: `initialize`, `notifications/initialized`, `tools/list`, `tools/call`, and session `DELETE`. Each needs its own exact current authorization and single-use consumption. Bind stage, command identity, endpoint, proposal/install/candidate identity, principal and provider. Resolve the audience-bound credential handle only at the existing protected I/O boundary. Do not emit session credentials or low-entropy payload hashes into receipts, history or model context.

Use current time and current revocation/admission immediately before every dispatch, including after asynchronous work. Refuse concurrent/reentrant use of one pending command. A lost or malformed response invalidates automatic session reuse and retains uncertainty; do not retry an effect or silently start a new session to evade a consumed grant. Following restart, reconcile using independent outcome evidence and obtain any required fresh approval before continuing.

### Required local proof

Extend the actual installed TLS tests, not only a replacement codec/mock:

- Positive lifecycle: exactly five separately authorized commands and the expected independent target-state observation.
- No dispatch after missing, reused, wrong-stage, wrong-principal, wrong-route or changed-install grants.
- Expiry/revocation between commands and between prepare and dispatch; current checks cannot rely on a captured earlier request timestamp.
- Wrong response ID, protocol downgrade, tool error, catalogue drift and altered structured output refuse success.
- Drop a reply after the target has acted; prove no automatic retry or new-ID duplicate, including across restart and concurrent requests.
- Credential, private value and session material do not appear in receipts, logs, model context or exported artifacts.

Run the existing standalone command from `docs/qualification/gwec-mcp-wire.md`, then the actual cross-repository command from `docs/qualification/gwec-mcp-interop.md` with the reviewed current Browser blob pins. Run the focused native class and the newly added lifecycle class, followed by relevant required repository checks:

```sh
xcodebuild test \
  -project Kline.xcodeproj \
  -scheme Kline \
  -destination 'platform=macOS,arch=arm64' \
  -only-testing:KlineTests/GovernedCapabilityMCPRuntimeTests

make lint
./scripts/ci/architectural_spine_tests.sh
make build
git diff --check
```

Add the new lifecycle class to the focused `xcodebuild` invocation once its actual name exists. A zero-test, skipped-test or failed-build run is not qualification. Record exact source, tested build, toolchain, independent logs, denominators and remaining unsupported paths. Keep #348 and dependent epics open until their acceptance evidence is complete.

## Single local Codex continuation prompt

```text
Continue and complete the existing Advatar GWEC programme using Browser #222 as the durable source of truth and Browser #231's LOCAL_HANDOFF.md plus OWNER_STATUS_2026-12-03.md as the current handoff. First inspect newer issue comments, exact PR status and source across all eleven existing owners; do not duplicate the programme or overwrite newer work. Read each repository's current AGENTS.md and applicable tooling guidance plus Align's architecture constitution before changing contracts. Reuse and inspect the six reviewed units: Browser #232, Action #153, KlineBench #90, BrIAn #964, OpenMind #463 and ZeroK #96. Their component passes do not close the programme.

Start with the highest-priority unblocked path: review Browser #232 and its stacked predecessor source under issue #231, run the existing pure boundary, real sandboxed Chromium component and actual-navigation tests on this approved host, then connect the installed Kline #348 path to the reviewed receiver. Retain exact engine/source/environment evidence; managed-policy or sandbox failure is a blocker, never a reason to disable protections or claim a fallback passes. Reuse existing native WebKit runners and state their separate results.

In Kline, use the authenticated existing main checkout and the genuine scripts/worktree-preflight.py claim/check process for the single #348 unit. Reuse a current reserved unit if present; reconcile any guard refusal without bypasses, fake remotes, branch proliferation or disturbing another owner's files. Update STATUS.md and the existing issue before implementation. Current audited baseline was 2c2680092c6cfc533adb8aaed6b0dae391930231; use newer reviewed main where appropriate.

Implement one host-owned MCP lifecycle actor with five separately authorized network commands: initialize, initialized notification, tools/list, tools/call and DELETE. Reuse GWECFixtureMCPWire, GovernedMCPHTTPTransport/SurfaceIOBoundary, existing ActionSpecs/GateChokepoint/SingleUseConsumptionGuard, sealed argument/credential custody and durable workflow journal. Recheck current principal, install, route, expiry and revocation before each dispatch. Do not hide a handshake under a one-call permission or introduce a second authority ledger. Unknown outcomes remain unknown; no blind retry, new-ID replay or restart-based permission. Protect against concurrent/reentrant dispatch. Preserve Effect/Auctor/Decide/Action/Causal/Defender ownership.

Review changed Browser module blobs, update Kline's exact interop pins in the same reviewed unit and rerun the actual Swift-to-TLS-to-Browser fixture harness. Add and execute positive installed TLS and adversarial cases for wrong/stale/revoked/reused grants, private disclosure, catalogue/binding drift, response correlation, drop-after-commit, concurrency and restart recovery. Use independent target-state and method-complete request oracles. Run focused native tests, required lint/spine/build gates and independent review. Do not count tests that were authored but not executed, skipped or run against different source.

Continue through existing E2/E3 contract and protected release gates, E4/E5 durable compiled reuse, E6/E7 recall and review/handoff, E8's separate container/hardware gates, E9 preregistered comparative/adversarial evaluation, then E10 synthetic composed product journey and E11 relevant user-facing parity. Parallelize only independent repositories whose own work-unit rules permit it. Reconcile Align's fixture-only drafts with current main and finish the shared contract; do not describe the unimplemented E6 registry, BrIAn app/executor wiring, Browser generic MCP/closed-app schedules or E10 composition as only missing tests. Preserve prior Apple simulator and ZeroK container evidence with original source attribution. Re-run current native and sandboxed full-Chromium revisions. Reuse Metabolog's canonical HomeTestingKit/ClinicalKit records and encrypted outbox, honor its authenticated branch/tooling gates and immediate Android parity; synthetic work does not need real supplier credentials or patient data. Do not enable mutation-capable skills before qualified Action release. Do not claim full Poppy/company authorization from a private adapter, hardware confidentiality from container tests, or Polar superiority without comparable measured outcomes.

Carry each scoped unit through real local validation, independent review and a verified merge only when its required gates have actually passed and repository/user rules permit it. Recheck current main before integration, resolve conflicts in scope, verify intended commits or patch-equivalent changes reachable from origin/main, and perform the repository's required source-branch/worktree cleanup and reservation release before claiming another unit. Do not blanket-merge draft stacks or close epics for component evidence. Preserve blocked work using the repository's documented archival procedure without discarding another owner's work; record exact blockers and continue independent work.

Do not enable or manually dispatch hosted CI, deploy, use live clinical/private-account data, perform consequential live actions or contact third parties. Keep all validation local and synthetic unless separately authorized. Produce exact reviewed commits/PRs, executed tests and evidence, remaining gates and the next concrete executable step. Continue until the programme acceptance criteria are met or every remaining path has an explicit evidence-backed blocker; do not substitute a plan or ticket closure for working software.
```
