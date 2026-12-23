# Release assessment

**NOT QUALIFIED.** PASS requires sufficient observed evidence for every mandatory item in the named scope. FAIL records a demonstrated violation. BLOCKED records an unavailable prerequisite. INDETERMINATE means the observations cannot decide the outcome. NOT QUALIFIED means insufficient assurance for the overall claim.

|Area|Verdict|Reason|
|---|---|---|
|A Kline implementation|NOT QUALIFIED|Infrastructure and channel tests cannot establish the supervisor chain.|
|B Installed Kline|BLOCKED|Managed state preflight refused all three installations.|
|C Action lifecycle|NOT QUALIFIED|Reservation correction is local and review remains open.|
|D Action reconciliation|NOT QUALIFIED|Scoped receiver and journal observations, no full installed lifecycle.|
|E Effect contract|NOT QUALIFIED|Fixture identity does not establish all provenance and finality obligations.|
|F Frozen local Effect gate|PASS|18 phases and eight receipt controls on 40372c7c.|
|G Causal attribution|NOT QUALIFIED|Independent local readback with shared host custody.|
|H Decision and authority|NOT QUALIFIED|MCP enrollment failed three times. Another profile passed.|
|I End to end|BLOCKED|No managed supervisor or controlled downstream GET chain.|
|J Recovery|NOT QUALIFIED|Database revocation and gap verified. Installed rollback outstanding.|
|K Evidence|NOT QUALIFIED|Incomplete journeys and no independent custody.|
|L Same-machine repeatability|INDETERMINATE|Different retry reasons, resumed execution, distinct artifacts.|
|M External reproduction|BLOCKED|Second independently controlled machine unavailable.|
|N Human accountability|NOT QUALIFIED|No operator comprehension or complete identity and approval evidence.|
|O Production|NOT QUALIFIED|Mandatory integration and operational gates remain open.|

## Contract interpretation

Effect SPEC v0 identifies the proposed transition, instance and presentation. It does not contain a mutable execution status. Auctor establishes authority facts. Decide evaluates authorization. Kline submission is a proposal handoff. Action records reservation, possible dispatch and provider acceptance. Refusal and pre-release cancellation can leave no journal. Failure before dispatch can become FAILED. Observation and attribution are distinct inputs. Only matched evidence can establish CONFIRMED for this remote profile. UNKNOWN requires reconciliation without resubmission. A prior receipt can remain UNKNOWN. A revoked grant cannot undo an already observed event. The fixture corpus is not an audit of every profile or implementation.

## Performance under local load

Nearest-rank milliseconds. Columns give offered and completed, median, p95, p99 and maximum. Counts include refusal paths. A completed measurement means a sampled return or checked journal state. No production service-level objective or sustained throughput follows.

|Sample|Offered/completed|p50|p95|p99|max|
|---|---|---|---|---|---|
|Foreground start 1|12/12|48.004|123.417|123.417|123.417|
|Foreground start 2|12/12|26.148|80.664|80.664|80.664|
|Foreground start 3|12/12|10.837|16.074|16.074|16.074|
|Owner release 3|5/5|872|942|942|942|
|Fault release 3|7/7|397|5452|5452|5452|
|Corrected journal 3, batch 1|1/1|87.402|87.402|87.402|87.402|
|Corrected journal 3, batch 8|8/8|43.943|54.419|54.419|54.419|
|Corrected journal 3, batch 32|32/32|69.508|90.049|90.980|90.980|
|Owner release 1|5/5|1540|1698|1698|1698|
|Owner release 2|5/5|856|867|867|867|
|Fault release 1|7/7|612|5700|5700|5700|
|Fault release 2|7/7|877|5777|5777|5777|
|Corrected journal 1, batch 1|1/1|50.037|50.037|50.037|50.037|
|Corrected journal 1, batch 8|8/8|68.149|75.611|75.611|75.611|
|Corrected journal 1, batch 32|32/32|104.223|166.013|170.661|170.661|

The third corrected journal workload completed all 41 offered operations with no unsubmitted work, timeouts, failures or incomplete operations. CPU equivalent was 39.25 percent, peak footprint 36,897,392 bytes and batch 32 growth 282,624 bytes. See [measurements](final/results/correction.json) for all samples. Owner and fault rows measure baseline sessions. The second corrected session failed before completing the fifth release and has no complete latency series.

The first corrected journal campaign recorded 41 submissions and completions, no unsubmitted work, failures, timeouts or incomplete operations. Peak footprint was 37,962,352 bytes, CPU equivalent 55.48 percent for the timed process tree. Batch 32 grew the SQLite file by 282,624 bytes. Median reservation, dispatch and acceptance markers, and reopen/reconcile took 19.381, 41.881 and 41.691 ms. See correction.json under each run for raw microseconds. Foreground peak sampled RSS was 10,448 KiB for each series. Two first-run expiry refusals failed the stronger replay expectation. Enrollment failures are outside the latency sample. No distinct installed decision, authority, observer, attribution, recovery or total journey timing was obtained. No missing stage is counted as a zero-cost stage.

## Remaining work

- P0 covers Kline #461, #463 and #466, a clean disposable GUI session, reviewed signed activation, all outstanding K/G rows, Action #170 and #171 review, compatible signed enrollment, Linux and Seatbelt checks, explicit document GET grants, audit custody and external reproduction. Browser #222 E1–E5 and E9 retain their own gates.
- P1 covers the E6–E8 and E10–E11 context, interaction, confidential workers, product and parity work. Obtain evidence that people can understand and stop a real workflow.
- P2 is proposed for wider workloads, stage-level resource instrumentation and retention drills. No GitHub priority was changed.

The separate Action change is already preserved locally and is required by the command. No upstream review status or branch protection was changed. The Browser branch targets the topic behind PR 286. The checked-in CI workflow targets pushes to main or develop and PRs to main. The mobile workflow is path restricted. No hosted job was used for qualification.
