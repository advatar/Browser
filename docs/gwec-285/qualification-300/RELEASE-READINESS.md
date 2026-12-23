# Release assessment

PASS means sufficient evidence for every mandatory check in the named scope. FAIL means an executed check established a violation. BLOCKED means a prerequisite prevents a required check. INDETERMINATE means observations cannot establish the result. NOT QUALIFIED means insufficient overall assurance.

Area | Verdict | Decisive evidence or gap
---|---|---
A Kline implementation | NOT QUALIFIED | no supervised checkpoint forwarding
B Installed Kline | BLOCKED | split history, no installed supervisor
C Action lifecycle | NOT QUALIFIED | local correction needs independent and installed review
D Action reconciliation | NOT QUALIFIED | bounded journal and receiver tests passed, distributed recovery unproved
E Effect contract | NOT QUALIFIED | bounded vector conformance only
F Effect local mandatory gate | PASS | #67 frozen three-runtime corpus and eight controls, no programme release permission
G Causal attribution | NOT QUALIFIED | same-host fixture only
H Authority integration | NOT QUALIFIED | lease failures, no installed human delegation
I End-to-end | BLOCKED | no installed initiation or controlled downstream requests
J Recovery | NOT QUALIFIED | synthetic controls, no managed upgrade or restart
K Evidence | NOT QUALIFIED | private evidence cannot be reverified from redacted counts alone
L Local reproducibility | INDETERMINATE | session differences and one shutdown assertion
M External reproduction | BLOCKED | second environment unavailable
N Accountability | NOT QUALIFIED | approval and operator evidence incomplete
O Production | NOT QUALIFIED | release conditions unmet

Of 65 scoped rows, 23 were exercised, 12 had independent checks within their stated boundary, one had sufficient installed evidence, ten had partial composition evidence and three were formal obligations. Zero full integrated journeys qualified. 42 were blocked and 48 had insufficient evidence including blocked rows. The scoped matrix does not enumerate every subclaim of the eleven epic gates. The journal identity regression and operational findings are separate supplemental findings. Coverage categories overlap.
