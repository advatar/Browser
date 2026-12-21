# GWEC qualification checkpoint · 2026-12-19T035335Z

[Browser #222](https://github.com/advatar/Browser/issues/222) · [#285](https://github.com/advatar/Browser/issues/285) · [Prior matrix](../gwec-278/README.md)

**0/11 release-qualified.** This run used the M5 Max with 128 GiB, arm64 macOS 27.3, Xcode 27.3, Swift 6.4.4, Python 3.12.13, Playwright 1.57.0 and Docker 29.9.3. Test counts in separate suites can overlap. [Owner snapshot](evidence/owners.json) records PR base and head revisions, observed checks and merge state at initial inspection. Empty checks or review decisions give no assurance. The Action required-check API returned 403.

## Follow-up at 04:29 UTC

These results supersede the early open local Ubuntu and spent-grant checks below. The initial snapshot and both expiry trials remain available. All five new PRs require independent review. No checks were reported for the new heads. Commits carry [skip ci].

| Owner and source | Reproduction and observed boundary |
|---|---|
| [Action #165](https://github.com/advatar/Action/pull/165) over #163 → #160 | [Installed host evidence](https://github.com/advatar/Action/tree/3c5be2e209dc64a4dd173fee177909ec13b0e42b/docs/qualification/evidence/gwec-installed-164-20261219) at implementation 2bcbed92f54001f39c86b5a14beb71c0a219cac9. A debug ELF exceeded 64 MiB before configuration validation. Package debug line tables brought it under the unchanged limit. macOS 249 passed, 10 ignored. Translated Ubuntu amd64 271 passed, 11 ignored. Zero failures in both final suites. Hosted #163 remains red. |
| [Causal #239](https://github.com/advatar/Causal/pull/239) over #238 | [Final session and failure history](https://github.com/advatar/Causal/tree/1d2df8db1203a031071843823728e760649de114/contracts/independent-outcome-observation/v2/20261219) with Action 2bcbed92, Auctor 9e1b53c40247daeac06a3aa94e1d817b6a913a2a, Decide cce0b331dcb189c9659b7b45fd95e6799aa2d294 (#155 → #151), Causal 1647d3eba889ab59e7670d5b497fc694c9a98687 and Align a885b3dc68c14ba0ce9e9737ad3cf1bf93235562. One journal, five distinct grants and confirmations, five spent-grant refusals, no extra traffic. Six zero-request negatives and one lost reply remaining UNKNOWN. Same-host only. |
| [Effect #67](https://github.com/advatar/Effect/pull/67) over #64 | [Document vectors and relay inventory](https://github.com/advatar/Effect/tree/57e495f04c96963fc75ac55ac60378bb744a0795/docs/verification/browser-fixture-document) at 40e8234246671bdf6b4cf79b5a0dab39803884c1. 28 cases match across Python, Swift and Rust. The separate Swift relay observed ten GETs including three before initialization. Each needs its own authorized operation. |
| [OpenMind #481](https://github.com/advatar/OpenMind/pull/481) over f44a279e6b44526a59d18626b1fe6b974e3c10ff | [Synthetic provider](https://github.com/advatar/OpenMind/tree/d239ecdfc8f1ceffdb1c5564ad8fccf9a8dc242c/integrations/poppy) scope withdrawal and refresh. 147 tests with 259 subtests and a separate seven smoke checks. No approved external tenant or installed vault. |
| [Decide #144](https://github.com/advatar/Decide/issues/144#issuecomment-7860719935) | Software ML-DSA-65 interoperability at Auctor 7c47ece1be238f697bc7d84f3ce86ff9ad61d910 and Decide 5bd24c2882a9990692ec9618341443850514f23c. Installed authorization, rotation and hardware custody remain unqualified. |

On resumption check [#222](https://github.com/advatar/Browser/issues/222), the current stack heads, review threads and Kline reservation first. Obtain authorized hosted Linux verification on the corrected Action stack. After the current reservation ends, use Kline's work-unit protocol for [#463](https://github.com/advatar/Kline/issues/463), forward both checkpoint callbacks and qualify a signed installation against the original journal with interruption and restart. Bind the ten retrievals at the trusted host before enabling the downstream journey. Preserve separate negative runs and every earlier failure.

## Initial observations

| Epic | Evidence in this run | Remaining gate |
|---|---|---|
| [E1](https://github.com/advatar/Browser/issues/223) | [#277](https://github.com/advatar/Browser/pull/277) actual navigation in Chromium 143.0.7499.4, Playwright WebKit 26.0 and native WKWebView on 27.3. [Nine gates](evidence/qualification.json) passed. | dBrowser application, devices, session recovery and installed common driver |
| [E2](https://github.com/advatar/Align/issues/2117) | Align #2354 passed two tests and two full journal audits. Shared /2 fixture matches Action and Causal. | Approved contract, provider categories and all consumer routes |
| [E3](https://github.com/advatar/Action/issues/150) | [Causal #239](https://github.com/advatar/Causal/pull/239) records two five-command sessions at Action 88dab15a. Each used five authorizations, one journal, five confirmed events and zero retry requests. Three retries expired in the first run, one in the second. | [Ubuntu #164](https://github.com/advatar/Action/issues/164), uninterrupted five spent-grant refusals, custody, real refresh, downstream mediation |
| [E4](https://github.com/advatar/Kline/issues/348) | Kline 1ae3815f923e08a014ff99d1e113a228b9d2fd90 component export passed 7 Rust unit tests (1 ignored) and 2 Swift interop tests on Action 2b6ad93f. | [#463](https://github.com/advatar/Kline/issues/463) checkpoint forwarding, installed launch and restart after the #461 reservation |
| [E5](https://github.com/advatar/Browser/issues/224) | [47 boundary](evidence/boundaries.log), [8 clock](evidence/session_clock.log) and [14 component](evidence/browser_components.log) tests, no skips | Governed compiled replay, independent site revision checks, rollback and review |
| [E6](https://github.com/advatar/OpenMind/issues/460) | #463 passed 61 synthetic context, disclosure and client tests | Installed recall, quarantine, account and revocation propagation |
| [E7](https://github.com/advatar/BrIAn/issues/944) | #964 passed 40 native package and 21 Python checks. [Hosted run](https://github.com/advatar/BrIAn/actions/runs/47213203321) still reports startup_failure, BuildFailed and zero jobs. | Service-side diagnostic, signed app review, cancellation, schedules and handoff |
| [E8](https://github.com/advatar/ZeroK/issues/78) | Network-disabled non-root missing-engine control passed once in retained arm64 image 492bb38250c0b1651aa43b9021eaa7be8f37b90ebf99efa7dc9e396bc301ed47. [Prior sandbox failure](../gwec-278/evidence/zerok-sandbox-probe/probe-stderr.txt) stands. | Sandbox-capable approved Linux worker, teardown, egress, independent hardware attestation and custody |
| [E9](https://github.com/advatar/KlineBench/issues/77) | 159 tests. [HTTP report](evidence/report.json) re-evaluated byte-identically. 4 passed of 7 scheduled, 3 unavailable, UNKNOWN. | Matched starting states, independent oracles and complete compiled replay measurements |
| [E10](https://github.com/advatar/Metabolog/issues/1825) | HomeTestingKit at 2adb1b52577b808af4c1a6ca54df006c2acb8088 passed 14 XCTest and 72 Swift Testing cases. No installed InVivo portal execution | Synthetic end-to-end, recipient binding, durable evidence, cancellation and pending-review readback |
| [E11](https://github.com/advatar/Browser/issues/225) | No real provider or competitive comparison. [Polar](https://polarbrowser.com/) and [public results](https://github.com/recursive-hq/polar-evals/tree/8d94585489911a3688193cb61462a3bc99654580) checked. No repository license identified, no material imported. | Authorized sandbox provider, provenance, permission lifecycle, parity and matched benchmark |

## Scope and reproduction

Run in an isolated non-root checkout of Browser 44b93e154b6cd1f674a22f6dd0129ce83b7ef8db under services/gwec-headless. Install requirements.txt and use its pinned engines. Set CHROMIUM_PATH to the approved full Chrome for Testing executable. Use new output directories. Set KB to KlineBench c64b2c346ec068caca14a7f4e23ec02dbd014021. Both source trees were clean for the run.

```sh
python qualify.py --approved-owned-fixture-host --output "$OUT/navigation"
PYTHONPATH="$KB/src" python qualify_contracts.py --approved-owned-fixture-host \
  --output "$OUT/http" --klinebench-base-revision "$(git -C "$KB" rev-parse HEAD)" \
  --browser-qualification "$OUT/navigation/qualification.json"
```

A preliminary standalone compile used -parse-as-library on top-level Swift and failed. [Compiler output](evidence/initial-build.txt) and [missing runner](evidence/initial-native-failure.json) are retained. Compiling with swiftc in executable mode passed, then the unified qualifier built and measured its own runner. Each engine reached only GET /, /frame, /panel and /actual-redirect. Neither sink nor forbidden path received traffic. Playwright reported four intercepted requests per engine. WKWebView reported one delegate block for the redirect and used content rules for the remaining restrictions. The shared test checks fixture state and server observations. These four requests are a different journey from the ten downstream GETs in the earlier MCP fixture. They do not demonstrate per-request Action mediation or OS-wide confinement.

The HTTP adapter exited 69. It counts no browser executions, even though the separate navigation run passed. The three unavailable slots remain in the denominator. Cost was unavailable. To verify these records, from this directory run the following with the same KB checkout and its Python dependencies.

```sh
PYTHONPATH="$KB/src" python verify.py
PYTHONPATH="$KB/src" python -m unittest -v test_verify
```

The checker verifies the mandatory inventory, SHA-256 values, engine reports and native runner binding, then replays the KlineBench evaluator. Checksums detect mismatches against the retained snapshot. They confer no authority.

Additional commands at the pinned heads in owners.json follow. OpenMind used python -m unittest integrations.poppy.test_context integrations.poppy.test_account_disclosure integrations.poppy.test_client. BrIAn used swift test --jobs 2 and python -m unittest discover -s scripts/tests in Packages/BrIAnPoppy. Kline used cargo test --locked in Tools/kline-mcp-channel with the same pinned Action Git object supplied locally after an offline cache miss. Lean 4.37.0 checked Action formal/BrowserMCP.lean (4 theorems), Kline Proofs/ActionGate.lean (10, one unused binding warning) and WorkflowComposition.lean (3). These are abstract models. ZeroK used docker run --rm --network none --cpus=1 --pull never with the image above and node --test launch-failure.test.mjs. KlineBench used PYTHONPATH=src python -m pytest -q tests/test_web_qualification.py tests/test_workflow_security.py tests/test_trace_envelope.py.

Next, independently review Action #164 and the attribution stack, then qualify Kline #463 before connecting a downstream driver. No review, CI pass, accepted PQ authorization or deployment is implied.

[Component output excerpts](evidence/components.txt) retain the independent denominators. Metabolog used swift test --jobs 2 --package-path HomeTestingKit on the package export. [Effect #64](https://github.com/advatar/Effect/pull/64) ran bash scripts/release-gate.sh with EFFECT_GATE_EVIDENCE_DIR set to a new directory, Rust 1.99.1 and Python 3.12.13. The [manifest](evidence/effect-manifest.json) records matching Python, Swift and Rust reports over 216 MCP, 528 core and 60 agent lifecycle results. This gate verifies identity compatibility. It cannot authorize downstream requests.

## 21 December retained evidence recheck

[Point-in-time GitHub snapshot](owners-20261221.json) covers all eleven open epics and 33 selected PRs before this change to #286. A missing rollup or review decision provides no assurance. Last-commit rollups include failures for Action #163, Decide #155 and Browser #288. Kline #462 has a successful rollup but remains open. Required checks are not inferred from rollups. **0/11 release-qualified.**

On arm64 macOS 27.3, Python 3.15.2, KlineBench c64b2c346ec068caca14a7f4e23ec02dbd014021, the commands above returned zero for the unmodified evidence and all eight checker tests. Against 68268fd5 with the expanded tests, 28 mutation subtests failed because invalid evidence was accepted. The new checker verifies the exact 47, 14 and 8 named test result sets, completion summaries, versions, transports, observed interceptions (4 Chromium, 4 WebKit, 1 native delegate block) and the original measured native executable digest. Tests recompute both file checksums and gate log references. A counter cannot be replaced by a boolean. These are frozen checks for this run. A new engine or runner needs a new reviewed evidence set. Historical replay only, with the HTTP benchmark still UNKNOWN at 4 of 7.

- E1/E5, [#271 integration](https://github.com/advatar/Browser/blob/0cebc370391083538c3e827a4c1815bf7b4afd03/docs/qualification/270-governed-web-link-handoffs.md). Six-PR local preview passed 114 tests. This does not qualify OS handlers, downloaded content or the installed workflow.
- E3/E4, [Effect retained reports](https://github.com/advatar/Effect/tree/40372c7c98b70cdf9d829997b59eb545b10f8a5c/docs/verification/browser-fixture-document/run-899ae79). Local 899ae79 passed the complete gate after four copy consistency corrections were exercised. Hosted qualification remains open. The ten document operations still need individual downstream mediation.
- [Kline #463](https://github.com/advatar/Kline/issues/463) remains blocked on the #461 reservation and an approved isolated installation. Preserve the existing ledger. Remaining epic boundaries in the original table still apply.
