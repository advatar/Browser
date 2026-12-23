import re,json,sys
from pathlib import Path
from math import ceil
def summary(values):
    return {'samples':len(values),'max':max(values),**{f'p{p}':sorted(values)[ceil(len(values)*p/100)-1] for p in (50,95,99)}}
def measure(p):
    t=(p/'journal').read_text()
    rows=[list(map(int,r.split())) for r in re.findall(r'SAMPLE ([0-9 ]+)',t)]
    assert int((p/'journal.exit').read_text())==0 and [(r[0],r[1]) for r in rows]==[(n,i) for n in (1,8,32) for i in range(n)]
    real,user,system=map(float,re.search(r'([.0-9]+) real\s+([.0-9]+) user\s+([.0-9]+) sys',t).groups())
    return dict(offered=41,submitted=41,completed=41,failures=0,timeouts=0,unsubmitted=0,raw=rows,
                seconds=dict(real=real,user=user,system=system),cpu_equivalent_percent=round(100*(user+system)/real,2),
                peak_bytes=int(re.search(r'(\d+)  peak memory footprint',t)[1]),
                columns=['batch','index','reservation_us','dispatch_and_accept_markers_us','reopen_and_reconcile_us','total_us','sqlite_growth_bytes'],
                groups={n:dict(growth_bytes=max(r[-1] for r in rows if r[0]==n),**{k:summary([r[i] for r in rows if r[0]==n]) for i,k in enumerate(['reserve','dispatch_markers','recovery','total'],2)}) for n in [1,8,32]})
if __name__=='__main__':print(json.dumps(measure(Path(sys.argv[1])),indent=2))
