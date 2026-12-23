import json,sys,datetime,re,math,shutil,subprocess
from pathlib import Path as P
import gate,model,coverage,partial
if not __debug__:raise SystemExit(2)
q=P(__file__).resolve().parents[1]
d,out=map(P,sys.argv[1:])
def put(name,value):
    p=out/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2)+'\n')
def read(p):return p.read_text(errors='replace') if p.is_file() else ''
def code(name):
    v=read(d/(name+'.exit')).strip()
    return int(v) if v.isdigit() else None
def sample(xs):
    if not xs:return None
    return dict(n=len(xs),maximum=max(xs),**{'p'+str(x):sorted(xs)[math.ceil(len(xs)*x/100)-1] for x in (50,95,99)})
def stamp(t):return datetime.datetime.fromtimestamp(t,datetime.timezone.utc).isoformat()
def command(*args):return subprocess.check_output(args,text=True).strip()
def status(k):return 'PASS' if checks.get(k)==0 else 'BLOCKED' if checks.get(k) is None else 'NOT QUALIFIED'
revs=gate.load(q/'revisions.json')
env=dict(hardware=command('sysctl','-n','hw.model'),cpu=command('sysctl','-n','machdep.cpu.brand_string'),memory_bytes=int(command('sysctl','-n','hw.memsize')),arch=command('uname','-m'),macOS=command('sw_vers','-productVersion'),build=command('sw_vers','-buildVersion'),xcode=command('xcodebuild','-version'),swift=command('swift','--version'),python=command('python3.12','-V'),node=command('node','-v'),rust=['1.99.1','1.100.1'],lean=['4.35.0','4.37.0'],surreal='3.1.4',cryptography='51.0.1',clt=command('pkgutil','--pkg-info=com.apple.pkg.CLTools_Executables').splitlines()[1],available_bytes=shutil.disk_usage(d).free)
put('environment.json',env)
put('revisions.json',revs)
(out/'evidence').mkdir(exist_ok=True)
(out/'results').mkdir(exist_ok=True)
checks={k:code(k) for k in 'authority extra-review approval journal recovery corrected decide decisionLattice stop uik callbacks build install action causal channel task migration exact tasklean claim ActionGate WorkflowComposition actionlean effect2 examples gem lattice align outcome browser pos neg audit actionbuild decidebuild'.split()}
rawlog=d/'combined.log'
log=read(d/'effect2')+'\n'+gate.pin['steps'][-1]+'\n'+read(d/'examples') if checks['examples'] is not None else read(d/'effect2')
rawlog.write_text(log)
gate_exit=checks['examples'] if checks['effect2']==0 else checks['effect2']
if (d/'eff2').exists() and out!=q:shutil.copytree(d/'eff2',out/'evidence/effect',dirs_exist_ok=True)
filtered='\n'.join(l for l in log.splitlines() if re.search(r'^(?:swift|python|rust)/.* 6 [0-9a-f]{64}$|^== |^PASS:|^Ran |^OK$|Executed 19 tests|^test result:',l))+'\n'
(out/'evidence/effect.log').write_text(filtered)
raw=gate.evaluate(d/'eff2',rawlog,gate_exit,d/'rawgate')
checks['gate']=gate.evaluate(out/'evidence/effect',out/'evidence/effect.log',gate_exit,out/'EFFECT-RELEASE-GATE') or raw
checks['controls']=subprocess.run([sys.executable,q/'scripts/test_controls.py','-v'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT).returncode
il=read(d/'install3')
install=[json.loads(line) for line in il.splitlines() if line.startswith('{')]
split='reason=state_root_split' in il
s=[x for x in install if 'sample' in x]
proofs=['exact','tasklean','claim','ActionGate','WorkflowComposition','actionlean']
obs={'readback':partial.readback(d),'installed':install,'managed_refusal':'state_root_split' if split else None,'sessions':{},'summaries':{},'checks':checks}
obs['cleanup']={f.stem:gate.load(f) for f in d.glob('*.cleanup') if f.stat().st_size}
if checks['approval']==0:
    data=gate.load(d/'approval.json')
    obs['approval_model']=dict(node=data['node'],paths=len(data['results']),sha=gate.sha(d/'approval.json'),
        controls=[l for l in read(d/'approval.log').splitlines() if l.startswith('detected ')],
        totals={k:sum(r['counts'][k] for r in data['results']) for k in data['results'][0]['counts']})
for k in checks:
    p=d/k
    if not p.is_file():continue
    obs['summaries'][k]=dict(raw_sha=gate.sha(p),lines=[l[:240] for l in read(p).splitlines() if re.match(r'^(Ran |OK$|test result:|migration_\w+_observed|Node matched|TaskCore transitive|ExactAction transitive|Three fixture|.Claim\.|test [a-z0-9_:]+ \.\.\. ok|(?:swift|python|rust)/.* 6 [0-9a-f]{64}$)',l) and '/'+'Users/' not in l])
try:
    obs['callbacks']=model.callbacks(d/'faults')
    fault=gate.load(d/'faults/evidence.json')
    assert fault['exitCode']==0
    obs['sessions']['callbacks']={k:fault[k] for k in ('seconds','artifacts','exitCode','worktreeClean')}
    checks['callbackModel']=0
except Exception as e:
    checks['callbackModel']=1
    obs['callbackError']=type(e).__name__
for k in ['positive','negative']:
    p=d/k
    if (p/'evidence.json').exists():
        m=gate.load(p/'evidence.json')
        obs['sessions'][k]={x:m[x] for x in ['artifacts','exitCode','seconds','worktreeClean']}
        obs['sessions'][k]['test_summary']=re.findall(r'Executed 35 tests, with [^\n]+',read(p/'tests.log'))[:1]
    try:
        if k=='positive' and checks['audit']!=0:raise ValueError('audit')
        results=model.inspect(p,k=='positive',gate.load(d/'audit') if k=='positive' else None)
        if checks[k[:3]]!=0:raise ValueError('session')
        obs[k]=results
        if k=='positive':obs['audit']=gate.load(d/'audit')
        checks[k+'Model']=0
    except Exception as e:
        checks[k+'Model']=1
        obs[k+'Error']=type(e).__name__
        obs[k+'Partial']=[dict(case=p.parent.name,requests=m['receiverRequestsAfter'],refusal=m['refusal']) for p in (d/k).glob('feed-*/report-release.json') for m in [gate.load(p)]]
obs['skips']=['Auctor enrollment composition','Auctor owned database restart','Decide auxiliary integration cases (see retained test inventory)']
obs['skipped_tests']=[l.split(' ...')[0] for k in ('action','channel','decide') for l in read(d/k).splitlines() if ' ... ignored' in l]
obs['sessions']['uik_audit_exit']=checks['uik']
if (d/'positive/feed-mcp_control/ledger/execution.sqlite3').exists():obs['sqlite_bytes']=(d/'positive/feed-mcp_control/ledger/execution.sqlite3').stat().st_size
put('results/observations.json',obs)
observed=model.evidence_by_requirement(obs)
rs=coverage.rows(revs,checks,observed,install)
put('requirements.json',rs)
coverage_summary=dict(identified=len(rs),exercised=sum(x['observed']!=None for x in rs),independently_verified=sum(x['independent'] for x in rs),installed=sum(x['scope']=='installed' for x in rs),integrated=0,partial_composition=sum(x['scope']=='composition' for x in rs),formal=sum(x['scope']=='formal' for x in rs),blocked=sum(x['verdict']=='BLOCKED' for x in rs),insufficient=sum(x['verdict']!='PASS' for x in rs))
perf=dict(foreground_start_ms=sample([x['startup_ms'] for x in s]),rss_kib=sample([x['rss_kib'] for x in s]),offered_starts=12,completed_starts=len(s),positive_release_ms=sample([x['release_ms'] for x in obs.get('positive',[])]),fault_release_ms=sample([x['release_ms'] for x in obs.get('negative',[])]))
verdicts=dict(zip('ABCDEFGHIJKLMNO',['NOT QUALIFIED','BLOCKED','NOT QUALIFIED','NOT QUALIFIED','NOT QUALIFIED',status('gate'),'NOT QUALIFIED','NOT QUALIFIED','BLOCKED','NOT QUALIFIED','NOT QUALIFIED','INDETERMINATE','BLOCKED','NOT QUALIFIED','NOT QUALIFIED']))
scenarios=[]
for r in rs[:42]:
    scenarios.append(dict(r,preconditions='synthetic owned target with installed supervisor' if r['id']!='K22' else 'staged normal release',request=r['requirement'],decision=None,approval=None,authorization=None,attempt=None,execution=r['observed'],history=None,observation=None,attribution=None,effect=None,reconciliation=None))
for scenario in scenarios:
    scenario['expected_decision_execution_and_effect']=scenario['expected']
    scenario['evidence_status']='observed' if scenario['observed'] else 'unexecuted'
manifest=dict(programme='GWEC',qualification_version='local-300/1',run_id=d.name,started_at=read(d/'start').strip(),completed_at=stamp(datetime.datetime.now().timestamp()),environment=env,repositories=revs,installed_artifacts=install[1:3],contracts=['Align Constitution v2','GEM/1','advatar.effect/0','receiver-attribution/2 draft'],requirements=rs,coverage=coverage_summary,scenarios=scenarios,mandatory_checks=[dict(check=k,exit=v,verdict=('BLOCKED' if k=='install' and split else 'FAIL' if (k=='uik' and v==1 and 'AssertionError' in read(d/'uik.log')) or (k=='authority' and v!=0 and 'testSignedEnrollmentComposesThroughNativeDecideAndFinalAction]\' failed' in read(d/'authority/tests.log')) else status(k))) for k,v in checks.items()],optional_checks=[],independent_observations=obs.get('positive',[])+obs.get('negative',[]),formal_proofs={k:status(k) for k in proofs},performance=perf,evidence={str(p.relative_to(out)):gate.sha(p) for p in [out/'results/observations.json',out/'requirements.json',out/'EFFECT-RELEASE-GATE.json',out/'evidence/effect.log',out/'evidence/effect/manifest.json'] if p.exists()},limitations=['same-host controlled receiver','no hardware custody or downstream mediation','component proofs only','unexecuted requirements retained'],blockers=['Kline #463 reserved behind #461','no installed supervisor','external reproduction missing']+(['split state'] if split else []),component_verdicts=verdicts,release_eligible=False,overall_verdict='NOT QUALIFIED')
manifest['qualification_version']='local-301/1'
manifest['evaluator_digests']={p.name:gate.sha(p) for p in sorted((q/'scripts').iterdir()) if p.is_file() and p.suffix in ('.py','.rs','.json','.lean','.sh')}
put('qualification.json',manifest)
(out/'RELEASE-READINESS.md').write_text('# NOT QUALIFIED\n\n'+str(coverage_summary)+'\n\n'+'\n'.join('- '+k+' — '+v for k,v in verdicts.items())+'\n\n'+'\n'.join('- '+x for x in manifest['blockers'])+'\n')
(out/'REQUIREMENTS-MATRIX.md').write_text('# Scoped coverage\n\nID | Obligation | Expected | Observed | Verdict\n---|---|---|---|---\n'+'\n'.join(' | '.join([r['id'],r['requirement'],r['expected'],r['observed'] or 'unexecuted',r['verdict']]) for r in rs)+'\n')
subprocess.run([sys.executable,q/'scripts/validate.py',out],check=True)
sys.exit(2)
