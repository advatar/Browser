import json,re,sys
from pathlib import Path
from metrics import measure
from gate import sha
from extra_evidence import summarize
d,out=map(Path,sys.argv[1:3])
fixed=d/'fixed'
run=Path(sys.argv[3]) if len(sys.argv)>3 else fixed
def exitcode(root,k):
    p=root/(k+'.exit')
    return int(p.read_text()) if p.is_file() else None
def results(root):
    return {f.stem:int(f.read_text()) for f in root.glob('*.exit')}
def traces(root):
    m=root/'model'
    return json.loads(m.read_bytes()) if m.exists() and m.stat().st_size else []
def save(n,x):
    (out/'results'/n).write_text(json.dumps(x,indent=2)+'\n')
full=(fixed/'full').read_text() if (fixed/'full').exists() else ''
tests=re.findall(r'test result: (?:ok|FAILED). (\d+) passed; (\d+) failed; (\d+) ignored;',full)
r=dict(revision='4681e1ed338ba2b84e5d9d0a5996dad1ffa6f808',baseline='3c5be2e209dc64a4dd173fee177909ec13b0e42b',
       baseline_regression_exit=exitcode(d,'red'),corrected_regression_exit=exitcode(d,'green'),suites=results(fixed),
       tests=dict(zip(['passed','failed','ignored'],[sum(map(int,col)) for col in zip(*tests)])),
       regression_pass='invalid_reservation_identity_leaves_journal_reusable ... ok' in full,
       attempts=traces(run),native_checks=results(run))
if (run/'audit').exists() and (run/'audit').read_text().strip() and exitcode(run,'audit')==0:
    r['audit']=json.loads((run/'audit').read_bytes())
if exitcode(fixed,'abandoned')==0:r['abandoned']=json.loads((fixed/'abandoned').read_bytes())
r['cleanup']={f.stem:json.loads(f.read_bytes()) for f in fixed.glob('*.cleanup') if f.stat().st_size}
if (fixed/'partial.json').exists():r['readback']=json.loads((fixed/'partial.json').read_bytes())
if (fixed/'full').exists():r['suite_log_hash']=sha(fixed/'full')
if exitcode(fixed,'journal')==0:r['measurements']=measure(fixed)
save('correction.json',r)
if exitcode(d,'journal')==0:save('metrics.json',measure(d))
p=out/'qualification.json'
m=json.loads(p.read_bytes())
save('owner-supplement.json',summarize(d))
for n in ('correction.json','metrics.json','owner-supplement.json'):
    f=out/'results'/n
    if f.exists():m['evidence']['results/'+n]=sha(f)
m['corrected_action']=r['revision']
m['additional_checks']={'recovery':exitcode(d,'recovery'),'journal':exitcode(d,'journal'),'corrected':r['suites'],'corrected_native':r['native_checks']}
m['performance']['journal']='results/metrics.json' if (out/'results/metrics.json').exists() else None
p.write_text(json.dumps(m,indent=2)+'\n')
