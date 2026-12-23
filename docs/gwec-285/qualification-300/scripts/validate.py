from pathlib import Path
import datetime,sys,re
from gate import load,sha,verify,pin
if not __debug__:raise SystemExit(2)
p=Path(sys.argv[1])
m=load(p/'qualification.json')
assert m['programme']=='GWEC' and m['qualification_version']=='local-301/1'
assert m['evaluator_digests']=={f.name:sha(f) for f in Path(__file__).parent.iterdir() if f.is_file() and f.suffix in ('.py','.rs','.json','.lean','.sh')}
assert m['overall_verdict']=='NOT QUALIFIED' and m['release_eligible'] is False
assert datetime.datetime.fromisoformat(m['started_at'])<=datetime.datetime.fromisoformat(m['completed_at'])
assert m['repositories']==load(Path(__file__).resolve().parents[1]/'revisions.json')
assert all(re.fullmatch('[a-f0-9]{40}',v) for v in m['repositories'].values())
assert set(m['component_verdicts'])==set('ABCDEFGHIJKLMNO')
assert m['requirements']==load(p/'requirements.json')
assert len(m['requirements'])==len({r['id'] for r in m['requirements']})==65
assert [r['id'] for r in m['scenarios']]==[f'{g}{i:02}' for g,n in [('K',24),('G',18)] for i in range(1,n+1)]
assert m['blockers'] and m['limitations'] and m['mandatory_checks']
from assurance import check
check(p,m)
for r in m['requirements']+m['mandatory_checks']+m['scenarios']:
    assert r['verdict'] in {'PASS','FAIL','NOT QUALIFIED','INDETERMINATE','BLOCKED'}
    if r['verdict']=='PASS':assert (r['exit']==0 if 'exit' in r else r['observed'] and (p/r['evidence']).is_file())
if m['component_verdicts']['F']=='PASS':
    gate=load(p/'EFFECT-RELEASE-GATE.json')
    checks=gate.pop('controls')
    assert set(checks)==set('complete incomplete failed never dependency revision schema unknown'.split()) and all(v is True for v in checks.values())
    assert gate.pop('release_eligible') is False and gate.pop('local_conformance')=='PASS'
    assert verify(gate,p/'evidence/effect',p/'evidence/effect.log')
    assert m['repositories']['Effect']==pin['sourceRevision']
print('Validated scoped GWEC manifest. Release ineligible.')
