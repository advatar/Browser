"""Align INDEPENDENT_OUTCOME_OBSERVATION /2, SIGNED_NATIVE_JOURNAL.
Assumes a serialized journal and externally checked valid evidence. No signatures here.
"""
import json,sqlite3,sys,hashlib
from pathlib import Path
from contextlib import closing
if not __debug__:raise SystemExit(2)
class Model:
    def __init__(self):self.states={};self.claims={}
    def step(self,a,event,proof=None):
        state=self.states.get(a)
        if state is None and event=='refuse':return None
        if state is None and event=='reserve':state='RESERVED'
        elif state=='RESERVED' and event=='dispatch':state='DISPATCHING'
        elif state in ('DISPATCHING','UNKNOWN') and event in ('reply','lost','missing','conflict','restart','unsigned'):
            state='UNKNOWN'
        elif state=='UNKNOWN' and event=='verified' and proof:
            if self.claims.setdefault(proof,a)==a:state='CONFIRMED'
        elif state=='CONFIRMED' and event in ('verified','restart'):pass
        else:raise ValueError((state,event))
        self.states[a]=state
        return state
def load(p):return json.loads(p.read_bytes())
def inspect(root,positive,audit):
    cases=['control','initialized','tools_list','tools_call','terminate'] if positive else ['lost_reply','revoke','gap','binding','expiry','drift','outage']
    model=Model()
    folder=root/'feed-mcp_control'
    results=[]
    if positive:assert audit['uniqueAttempts']==audit['uniqueEvents']==5
    for i,case in enumerate(cases):
        f=root/('feed-mcp_'+case)
        release=load(f/'report-release.json')
        live=load((folder if positive else f)/'receiver-observations.json')
        assert live['downstreamNetworkOperations']==0
        count=live['requests']
        expected=i+1 if positive else int(case=='lost_reply')
        assert type(count)==int and count==(5 if positive else expected)
        assert release['receiverRequestsBefore']==(i if positive else 0)
        assert release['receiverRequestsAfter']==expected
        row=dict(case=case,processed=count if not positive else 1,approval='unmeasured',
                 release_ms=release['finishedAtMs']-release['startedAtMs'],refusal=release['refusal'])
        grant=load(f/'native.json')['authorization']['payload']
        row.update(decision=grant['decision'],operation_digest=hashlib.sha256(grant['request']['operation_id'].encode()).hexdigest(),policy_digest=grant['request']['policy_digest'],application_bytes=sum(c['application_bytes'] for c in live['connections'][i:i+1] if positive) if positive else sum(c['application_bytes'] for c in live['connections']))
        assert grant['decision']=='ALLOW'
        if expected==0:
            assert row['application_bytes']==0
            assert model.step(case,'refuse') is None and release['journal']==[]
            assert release['refusal']=={'binding':'reviewed_installation_binding_changed','drift':'observed_context_changed'}.get(case,'live_authority_not_current')
            assert not any(c['processed'] for c in live['connections'])
            row.update(history=[],outcome='refused')
        else:
            assert release['refusal'] is None
            event=[c for c in live['connections'] if c['processed']][i]
            end=release['journal'][-1]
            a=end['attempt_id']
            dbpath=(folder if positive else f)/'ledger/execution.sqlite3'
            with closing(sqlite3.connect(dbpath.as_uri()+'?mode=ro',uri=True)) as db:
                records=[json.loads(r[0]) for r in db.execute('select record from events order by seq')]
            history=[r for r in records if r['attempt_id']==a]
            assert history[-1]==end and all(r['binding']==end['binding'] for r in history)
            trace=[r['state'] for r in history]
            assert trace[:2]==[model.step(a,'reserve'),model.step(a,'dispatch')]
            assert trace[2]==model.step(a,'reply' if positive else 'lost')=='UNKNOWN'
            assert end['receipt']['status']=='UNKNOWN'
            for state in trace[3:-1 if positive else None]:assert model.step(a,'missing')==state
            if positive:
                assert end['observation']['eventId']==event['eventId']
                assert audit['commands'][i]['evidence']==end['observation']['evidenceCommitment']
                assert model.step(a,'verified',event['eventId'])==trace[-1]
            else:assert trace[-1]=='UNKNOWN' and event['responded'] is None and release['result']['reply'] is None
            retry=load(f/'report-retry.json')
            assert retry['refusal'] and retry['receiverRequestsBefore']==retry['receiverRequestsAfter']==expected
            b=end['binding']
            assert grant['intent_id']==b['intent_id']
            row.update(attempt=a,history=trace,outcome=trace[-1],receipt=end['receipt']['status'],
                       retry=retry['refusal'],event=event['eventId'],evidence=(end['observation'] or {}).get('evidenceCommitment'),
                       **{k:b[k] for k in ('authorization_digest','request_digest','effect_digest','instance_digest','gem_digest')})
        results.append(row)
    if positive:
        for k in ('attempt','event','authorization_digest','effect_digest'):assert len({r[k] for r in results})==5
    return results
if __name__=='__main__':
    d=Path(sys.argv[1])
    print(json.dumps(inspect(d/'positive',True,load(d/'audit'))+inspect(d/'negative',False,None),indent=2))

def callbacks(root):
    rows=[]
    for phase in ('checkpoint','recheck'):
        for fault in ('cancel','replace'):
            case='mcp_'+fault+'_'+phase
            f=root/('feed-'+case)
            release=load(f/'report-release.json')
            live=load(f/'receiver-observations.json')
            assert release['refusal']==('fixture_cancelled' if fault=='cancel' else 'reviewed_installation_binding_changed')
            assert live['requests']==release['receiverRequestsBefore']==release['receiverRequestsAfter']==0
            assert not any(c['application_bytes'] or c['processed'] for c in live['connections'])
            if phase=='checkpoint':assert release['journal']==[] and live['connections']==[]
            else:
                assert release['journal'][-1]['state']=='UNKNOWN'
                assert len(live['connections'])==1 and live['connections'][0]['tls_established']
            rows.append(dict(case=case,refusal=release['refusal'],requests=0,application_bytes=0,tls=len(live['connections']),journal=[r['state'] for r in release['journal']]))
    return rows

def evidence_by_requirement(obs):
    observed={r['case']:r['outcome'] for r in obs.get('negative',[])}
    if 'positive' in obs:
        observed['positive']='five distinct confirmations and zero retry traffic'
        observed['retry_reasons']=', '.join(r['retry'] for r in obs['positive'])
        if len(obs['positive'])==5 and all(r['retry']=='replayed_authorization' for r in obs['positive']):
            observed['replay']='five spent authorizations refused without receiver traffic'
    return observed
