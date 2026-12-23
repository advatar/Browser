# Local measurements

All times below are milliseconds, nearest rank, no trimming. The first completed instrumented series is shown. Small samples and changing host load make the tails descriptive only.

Workload | n | p50 | p95 | p99 | max
---|---:|---:|---:|---:|---:
Installed foreground start to readiness | 12 | 17.578 | 43.092 | 43.092 | 43.092
Action positive release window | 5 | 810 | 1068 | 1068 | 1068
Action fault release window including deliberate expiry | 7 | 688 | 5732 | 5732 | 5732
Journal batch 1 | 1 | 53.799 | 53.799 | 53.799 | 53.799
Journal batch 8 | 8 | 70.421 | 177.540 | 177.540 | 177.540
Journal batch 32 | 32 | 125.611 | 172.440 | 197.817 | 197.817

The public journal workload offered 41 independent synthetic reservations and completed 41 local cycles, zero failed, timed out or unsubmitted. Each records dispatch and acceptance markers without a send, reopens and reconciles to UNKNOWN. SQLite grew 282624 bytes in the largest batch. The timed Cargo invocation used 1.64 user and 0.65 system seconds over 5.57 real, peak footprint 37454424 bytes. results/metrics.json and results/repeat/metrics.json retain raw samples, CPU and phase percentiles in microseconds. Foreground RSS median was 10416 KiB, max 10496 KiB.

Native windows measure finishedAtMs minus startedAtMs from the test host. The five positive submissions completed, six faults refused and one lost reply stayed unresolved. They exclude setup, decision and retry time. Separate positive and negative coordinator durations were 47.711 and 79.076 seconds. Additional incomplete trials, including expiration and a failed shutdown observation, are tracked separately in REPRODUCTION.md. No latency is imputed to missing windows. No installed end-to-end, individual verifier, observer or production capacity claim.
