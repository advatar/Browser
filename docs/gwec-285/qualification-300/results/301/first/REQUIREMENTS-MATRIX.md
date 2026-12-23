# Scoped coverage

ID | Obligation | Expected | Observed | Verdict
---|---|---|---|---
K01 | clean installation | stage immutable normal release and initialize authoritative state only if unified | unexecuted | BLOCKED
K02 | startup without grant | no implicit release from readiness | unexecuted | BLOCKED
K03 | authorized operation | fresh exact ALLOW and required evidence before any dispatch | unexecuted | BLOCKED
K04 | missing authority | no release | unexecuted | BLOCKED
K05 | expired authority | no release | unexecuted | BLOCKED
K06 | revoked authority | no release | unexecuted | BLOCKED
K07 | approval required | withhold pending required proof | unexecuted | BLOCKED
K08 | approval granted | re-evaluate exact attempt and freshness | unexecuted | BLOCKED
K09 | approval refused | no release | unexecuted | BLOCKED
K10 | wrong scope | no release | unexecuted | BLOCKED
K11 | duplicate | no second dispatch from same permit | unexecuted | BLOCKED
K12 | concurrent | no cross-binding or double spend | unexecuted | BLOCKED
K13 | restart pending | restore pending work without redispatch | unexecuted | BLOCKED
K14 | interruption | retain uncertainty after possible send | unexecuted | BLOCKED
K15 | persistence | preserve original identity and journal | unexecuted | BLOCKED
K16 | decision outage | no release | unexecuted | BLOCKED
K17 | required evidence outage | no release | unexecuted | BLOCKED
K18 | observer unavailable | no unsupported confirmation | unexecuted | BLOCKED
K19 | cancellation | honor before release and reconcile possible send | unexecuted | BLOCKED
K20 | uncertain result | require matching independent readback | unexecuted | BLOCKED
K21 | upgrade | preserve governed state and spent grants | unexecuted | BLOCKED
K22 | configuration | reject relative authoritative state directory | exit 73 before service | PASS
K23 | shutdown restart | drain and recover managed service | unexecuted | BLOCKED
K24 | audit | preserve required history across lifecycle | unexecuted | BLOCKED
G01 | authorized | one matched event and terminal confirmation | unexecuted | BLOCKED
G02 | refused | zero sends | unexecuted | BLOCKED
G03 | human grant | current approval plus fresh authorization | unexecuted | BLOCKED
G04 | human decline | zero sends | unexecuted | BLOCKED
G05 | expired | zero sends | unexecuted | BLOCKED
G06 | revoked | zero sends | unexecuted | BLOCKED
G07 | duplicate | no repeat effect | unexecuted | BLOCKED
G08 | interrupted | retain uncertainty on possible send | unexecuted | BLOCKED
G09 | missing receipt | never infer zero from absent receipt | unexecuted | BLOCKED
G10 | missing observation | no confirmation | unexecuted | BLOCKED
G11 | delayed observation | confirm only after verified match | unexecuted | BLOCKED
G12 | contradiction | preserve uncertainty before confirmation | unexecuted | BLOCKED
G13 | missing attribution | no new claim | unexecuted | BLOCKED
G14 | restart | no new grant or loss of pending state | unexecuted | BLOCKED
G15 | cancelled | no pre-release dispatch | unexecuted | BLOCKED
G16 | concurrent | isolate requests and event claims | unexecuted | BLOCKED
G17 | outage | no release on lost required dependency | unexecuted | BLOCKED
G18 | recovery | original journal readback only | unexecuted | BLOCKED
A01 | authorization | exact ALLOW only | five distinct confirmations and zero retry traffic | PASS
A02 | delegation | no widening of authority | suite exit 0 | NOT QUALIFIED
A03 | scope | reject changed binding | refused | PASS
A04 | temporal | unusable after expiry | refused | PASS
A05 | revocation | deny withdrawn grant | refused | PASS
A06 | cancellation | stop before sampled boundary | suite exit 0 | NOT QUALIFIED
A07 | lifecycle | reserve before dispatch | five distinct confirmations and zero retry traffic | PASS
A08 | idempotency | five replayed_authorization refusals with no additional traffic | expired, replayed_authorization, replayed_authorization, expired, replayed_authorization | FAIL
A09 | atomicity | one event owner across locks | suite exit 0 | NOT QUALIFIED
A10 | ordering | reject invalid history | suite exit 0 | NOT QUALIFIED
A11 | receipt | delivery alone remains unknown | five distinct confirmations and zero retry traffic | PASS
A12 | actor | independent identity chain required | unexecuted | BLOCKED
A13 | receiver | separate direct read | five distinct confirmations and zero retry traffic | PASS
A14 | correlation | bind exact attempt | five distinct confirmations and zero retry traffic | PASS
A15 | recovery | no renewed permit | suite exit 0 | NOT QUALIFIED
A16 | contradiction | no unsupported promotion | suite exit 0 | NOT QUALIFIED
A17 | indeterminate | lost reply stays unresolved | UNKNOWN | PASS
E01 | three runtime byte identity | three runtime byte identity | exit 0 | PASS
E02 | fresh initialization and five omissions | fresh initialization and five omissions | exit 0 | PASS
F01 | one attempt at most one write | one attempt at most one write | exit 0 | PASS
F02 | bounded tasks and unresolved observations | bounded tasks and unresolved observations | exit 0 | PASS
F03 | exact-action admission | exact-action admission | exit 0 | PASS
R01 | synthetic state migration | synthetic state migration | exit 0 | PASS
