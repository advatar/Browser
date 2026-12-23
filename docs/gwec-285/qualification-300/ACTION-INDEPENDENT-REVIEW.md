# Action lifecycle and reconciliation

## Finding and correction

A public Journal API fixture supplied an inconsistent instance key. Reservation succeeded, but the next read and an independent reopen rejected the record. A separate regression reproduced acceptance of an empty intent before the change. The reader already required nonempty intent and exact correspondence between instance key and the Effect and Instance digests. The writer lacked the same condition.

Local [Action #171](https://github.com/advatar/Action/issues/171) commit 4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808 shares the existing identity predicate between preparation and readback. The regression verifies that invalid requests leave no key or attempt and a valid pair still reconciles. This prevents new inconsistent writes. It does not repair previously invalid journals. No evidence established that an installed issuer produced this input. The original source failed this requirement. Do not apply a later result retroactively. See evidence/action-171.patch and results/correction.json.

## Scope of review

The full chain is in evidence/pr-chain.ndjson and evidence/action-history.txt. #149 introduced protected HTTP, #153 durable uncertainty and #160 bound MCP release above #157 Decide admission. #163 added checkpoint retention, transactional event claim and reconciliation at f0c9549, then simplified guards at 88dab15. #165 reduced debug data at 2bcbed9 without raising the installed file limit. Its head includes evidence at 3c5be2e2. None of these open PRs proves integration into main.

Normative inputs are Align Constitution v2, GEM/1, SIGNED_NATIVE_JOURNAL.md and INDEPENDENT_OUTCOME_OBSERVATION.md receiver /2 at the recorded Align revision. The last two are candidate contracts. They are scoped to this comparison. The raw Action SQLite journal does not prove a signed external chain. The 17 review rows in requirements.json identify owner, expected outcome and method.

| Requirement | Independent expectation | Direct comparison and limits |
|---|---|---|
| Delegation and scope | No grant widening. Admission binds exact operation and current context. | Abstract ExactAction and Action/Decide lattice checks. No independent proof of human identity. |
| Temporal, revoke, cancel | Revalidate before release. Earlier ALLOW cannot survive invalidation. | Six real negative cases. Four separate callback injections against a disposable test host. |
| Reserve and dispatch | Reserve both keys before dispatch. Invalid identity cannot consume a pair. | Public journal tests and new regression. One original database per success session. |
| Delivery and attribution | Signature alone cannot make delivery confirmed. | Original sequence and binding compared with direct receiver, Causal package, grant, receipt and independent query. |
| Repetition, ordering and concurrency | No second send. Atomic claim across resource locks. Invalid prefix cannot confirm. | Retry counts, Causal history tests, outcome_observation concurrent same-event and stale-anchor test. No distributed serialization proof. |
| Interruption and partial work | Reserved only can fail before release. Possible dispatch stays unknown. | New Rust fixture reopens twice after three interruption points. No semantic rule for partial business completion was assumed. |
| Conflict, delayed evidence and finality | Invalid evidence leaves unresolved work unknown. A matching later observation can settle once. Terminal readback remains stable. | Existing observation tests exercise signer, target, missing direct log, conflicting observations and reuse. Independent model covers delayed match, duplicate ownership and out-of-order attempts. No full installed recovery. |

scripts/model.py is an agent-authored partial model. It has no production imports. Its atomic step assumes serialization, an already checked proof, one authoritative journal and the owned receiver. An unsupported transition raises an error. It cannot certify signature validity or simulate an approval ceremony. Align separately checks the actual evidence against the original database at journal time. UIK rechecks the handoff using Effect code, so it shares implementation risk. scripts/gwec300.rs exercises the public API without a remote send. No independent human review, second implementation team, production delivery or distributed fault tolerance is claimed.

## Corrected commit retest

The clean locked release suite passed 250 tests with 10 ignored. Both lattice cases and the new independent journal cases passed separately. The first owner composition and a subsequent lease-unavailable run were incomplete. A fresh private directory subsequently yielded five confirmed commands, five replay refusals, six zero-request negatives and one processed lost reply that remained UNKNOWN. Align's original-database audit, the separate model, UIK's exact binding audit and two UIK control tests passed on this last pair. See results/correction.json. Cause of variability is unresolved. The four callback injections were exercised against the original #165 test host, not this corrected binary.
