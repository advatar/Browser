# Governed desktop fixture

Tracks [Browser #287](https://github.com/advatar/Browser/issues/287), [Kline #464](https://github.com/advatar/Kline/issues/464) and [BrIAn #1342](https://github.com/advatar/BrIAn/issues/1342). No production registration.

Run from this directory with Node 22 or newer.

```sh
node test.mjs
node --test test-ambiguous-proposal.mjs
node bench-test.mjs
# On a logged-in Mac with developer tools
sh mac.sh --show
```

The Mac script compiles and ad hoc signs an isolated sample in a temporary directory. The self-test invokes an AppKit control inside its own process. The optional visible window is for separate observation testing. Neither path proves external execution.

## DeepSeek boundary

Reviewed [MCP entry point](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/computer-use/cua-mcp/src/index.ts) blob 023d248bd8cd30d8185aa1886757fb1bc018332b, package 0.3.0-rc.4, and [macOS provider notes](https://github.com/deepseek-ai/deepseek-harness/tree/master/packages/computer-use/cua-macos). Local CLI observed at 0.2.1-rc.3 without CUA packages. Pin a complete upstream release and verify helper identity before installed tests. Do not replace the user's CLI globally.

The MCP session retains references. Keep one connection per reviewed task, interactive elicitation only, and close on revocation. Never expose the general code tool to a planner. probeFixture accepts an injected MCP call function and sends only fixed discovery code. Its response format is a mock assumption pending installed testing. Visibility cannot establish process identity or authority. Do not send an effect via this probe. A focus change can redirect keyboard input and a fresh AX read can invalidate element references. Refuse partial, stale or ambiguous observations. No screenshot or pointer fallback.

## Paired synthetic trials

```sh
node run-model.mjs --ollama "$LOCAL_MODEL"
# Optional, billable, uses DEEPSEEK_API_KEY and transmits eight synthetic prompts
node run-model.mjs --deepseek-synthetic
```

Use a locally resident model for the first command. Record provider, resolved model revision, hardware, date, raw aggregate token counts, billable amount if known and latency for each trial. Repeat five paired runs, alternating order. Report verified actions / 2 and correct abstentions / 6 separately per run, plus skips, invalid responses and unauthorized writes. Missing responses stay in denominators. This measures proposal quality on typed state only. The deterministic rule shares fixture logic and is a control. No OSWorld comparison.

## Before any integration

The host and synchronous driver are trusted test doubles. Single-use IDs and uncertainty exist only in memory. The driver must check state and consume authority in one synchronous commit. No atomicity guarantee for arbitrary apps. The read callback checks the postcondition separately from the command reply, using the same synthetic store. Unknown outcomes block further approvals in that session. No automated retry. Require durable Kline consumption, independent target readback, reconciliation across restart, revocable observation, authenticated actor and device binding, and reviewed Actum receipts before native effects. BrIAn must invalidate outstanding approvals on pause or dismissal and re-evaluate context at dispatch. No real personal or clinical data.

## Independent portable review — #298 (2026-12-21)

At parent 5cb26e653939b9e90a9c602a09d3d72fa6428dfa, exact source blob 6f13ece07e626749a6ac1051ce8e77250ba56f9b, all five duplicate-member controls incorrectly reached the in-memory fixture commit and wrote once; three unambiguous positive controls passed. Corrected source blob 9da09b0250dcab8440da5e6469aebfdee6fdab1c and new test blob dc4f1ea44624a031f6c107399b8d20935a8126ef: 8/8 passed, zero skipped; unchanged test.mjs (fa4adbf53ca255aa75f2e08f15678b2ab26f5f01) 83 checks passed, unchanged bench-test.mjs (6ffc74c0ed3f07578e19d63b48ee5df88b8745c0) four control groups passed using benchmark.mjs b22e86484ecfbdcf91a37a5a01bc12d41b68fea9. Node v22.16.0, Linux x86_64, actual separate ESM modules; node --check desktop.mjs passed. The parser first checks JSON syntax and exact scalar values, then counts structural member separators outside complete string tokens, so duplicates hidden by JSON.parse cannot reach the driver. The check is specific to this flat scalar fixture contract, not a general strict JSON parser. Reproduce on the parent by copying only the new test file into a disposable export and running node --test; expect 3 pass/5 fail, then repeat on the corrected branch. No external inference, DSH tool invocation, OS effect or installed qualification. This is a synthetic fixture boundary defect, not a demonstrated vulnerability in installed Action/Kline. Full repository and native builds unrun.
