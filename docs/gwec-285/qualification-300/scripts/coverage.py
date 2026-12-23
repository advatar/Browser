K="""clean installation|stage immutable normal release and initialize authoritative state only if unified
startup without grant|no implicit release from readiness
authorized operation|fresh exact ALLOW and required evidence before any dispatch
missing authority|no release
expired authority|no release
revoked authority|no release
approval required|withhold pending required proof
approval granted|re-evaluate exact attempt and freshness
approval refused|no release
wrong scope|no release
duplicate|no second dispatch from same permit
concurrent|no cross-binding or double spend
restart pending|restore pending work without redispatch
interruption|retain uncertainty after possible send
persistence|preserve original identity and journal
decision outage|no release
required evidence outage|no release
observer unavailable|no unsupported confirmation
cancellation|honor before release and reconcile possible send
uncertain result|require matching independent readback
upgrade|preserve governed state and spent grants
configuration|reject relative authoritative state directory
shutdown restart|drain and recover managed service
audit|preserve required history across lifecycle""".splitlines()
G="""authorized|one matched event and terminal confirmation
refused|zero sends
human grant|current approval plus fresh authorization
human decline|zero sends
expired|zero sends
revoked|zero sends
duplicate|no repeat effect
interrupted|retain uncertainty on possible send
missing receipt|never infer zero from absent receipt
missing observation|no confirmation
delayed observation|confirm only after verified match
contradiction|preserve uncertainty before confirmation
missing attribution|no new claim
restart|no new grant or loss of pending state
cancelled|no pre-release dispatch
concurrent|isolate requests and event claims
outage|no release on lost required dependency
recovery|original journal readback only""".splitlines()
A="""authorization|Decide + Action|exact ALLOW only|positive
delegation|Auctor|no widening of authority|exact
scope|Decide + Action|reject changed binding|binding
temporal|Action|unusable after expiry|expiry
revocation|Auctor + Action|deny withdrawn grant|revoke
cancellation|Kline|stop before sampled boundary|channel
lifecycle|Action|reserve before dispatch|positive
idempotency|Action|five replayed_authorization refusals with no additional traffic|replay
atomicity|Action|one event owner across locks|action
ordering|Action|reject invalid history|causal
receipt|Action|delivery alone remains unknown|positive
actor|Auctor|independent identity chain required|none
receiver|Causal|separate direct read|positive
correlation|Action + Causal|bind exact attempt|positive
recovery|Action|no renewed permit|action
contradiction|Action|no unsupported promotion|action
indeterminate|Action|lost reply stays unresolved|lost_reply""".splitlines()
def rows(revs,checks,observed,install):
    rows=[]
    def add(id,title,expected,owner,source,rev,test,result,method,verdict,limit,scope,independent=False):
        rows.append(dict(id=id,requirement=title,expected=expected,component=owner,source=source,source_revision=revs[rev],test_ids=[test],observed=result,method=method,verdict=verdict,limitations=limit,scope=scope,independent=independent,evidence='results/observations.json'))
    cfg=any(r.get('invalid_config_exit')==73 and r.get('refused') is True for r in install)
    for group,entries in [('K',K),('G',G)]:
        for i,s in enumerate(entries,1):
            id=group+str(i).zfill(2)
            name,expected=s.split('|')
            tested=id=='K22' and cfg
            k=group=='K'
            add(id,name,expected,'Kline' if k else 'GWEC','Kline scripts/deployment/README.md + #463' if k else 'Align contracts/governed_execution/README.md + Browser #222','Kline' if k else 'Align',id,'exit 73 before service' if tested else None,'installed CLI' if tested else 'unexecuted','PASS' if tested else 'BLOCKED','relative path only' if tested else 'managed supervisor unavailable','installed' if tested else 'none',tested)
    for i,s in enumerate(A,1):
        title,owner,expected,test=s.split('|')
        actual=observed.get(test)
        if test=='replay' and not actual and observed.get('retry_reasons'):
            add('A08',title,expected,owner,'UIK Conformance/continuity/audit_local.py','UniversalInteractionKit',test,
                observed['retry_reasons'],'receiver counts and exact retry reasons','FAIL',
                'no additional traffic but not all refusals demonstrate spent authorization','composition')
            continue
        ran=actual is not None or checks.get(test)==0
        add('A%02d'%i,title,expected,owner,'Align contracts/governed_execution/README.md + INDEPENDENT_OUTCOME_OBSERVATION.md /2','Align',test,actual if actual is not None else ('suite exit 0' if ran else None),'receiver and journal' if actual else 'component suite' if ran else 'review','PASS' if actual else 'NOT QUALIFIED' if ran else 'BLOCKED','same-host fixture only' if actual else 'component evidence cannot close the operational requirement','composition' if actual else 'source' if ran else 'none',bool(actual))
    for id,title,owner,test,source,scope in [
      ('E01','three runtime byte identity','Effect','gate','scripts/release-gate.sh','source'),
      ('E02','fresh initialization and five omissions','Effect','examples','SPEC.md','source'),
      ('F01','one attempt at most one write','Action','actionlean','formal/BrowserMCP.lean','formal'),
      ('F02','bounded tasks and unresolved observations','Kline','tasklean','Proofs/TaskCore/Check.lean','formal'),
      ('F03','exact-action admission','Kline','exact','Proofs/ExactAction/Check.lean','formal'),
      ('R01','synthetic state migration','Kline','migration','scripts/deployment/STATE_MIGRATION.md','source')]:
        ran=checks.get(test)==0
        add(id,title,title,owner,owner+'/'+source,owner,test,'exit 0' if ran else None,scope,'PASS' if ran else 'NOT QUALIFIED','bounded to named suite or abstract model',scope if ran else 'none',ran and id=='E02')
    return rows
