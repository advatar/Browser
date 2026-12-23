import os,sys,subprocess as sp,hashlib,time,json,tempfile,signal,shutil
from pathlib import Path as P
if not __debug__: raise RuntimeError("assertions required")
os.umask(0o077)
repo=P.cwd()
sys.path.insert(0,str(repo/'scripts/deployment'))
import kline_host as host
binary=(repo/'Packages/KlineCore/.build/release/kline-host').resolve()
sha=sys.argv[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def emit(**v):print(json.dumps(v),flush=True)
def cmd(*a):
    try:return sp.check_output(a,text=True,stderr=sp.STDOUT)
    except sp.CalledProcessError as e:
        print(e.output,flush=True)
        raise
root=P(tempfile.mkdtemp(prefix='GWEC-install-',dir=P.home()))
dep=host.Deployment(root)
agent=host.LaunchAgent(dep)
def absent():
    p=agent.call('print',agent.target)
    return p.returncode!=0 and 'Could not find service' in p.stdout+p.stderr and not os.path.lexists(agent.plist)
assert absent()
def cli(*args):
    return cmd(sys.executable,'scripts/deployment/kline_host.py','--root',root,*args).strip()
def sample(event):
    host.qualify(agent,25)
    pid,_=agent.identity()
    exe=(root/'current/kline-host').resolve(strict=True)
    assert exe.samefile(root/'releases'/good/'kline-host')
    files=cmd('/usr/sbin/lsof','-a','-p',str(pid),'-d','txt','-Fn').splitlines()
    assert any(line.startswith('n/') and P(line[1:]).is_file() and exe.samefile(line[1:]) for line in files)
    assert digest(binary)==digest(exe) and agent.identity()[0]==pid
    emit(event=event,version=cmd(exe,'--version').strip(),binary=digest(exe),source=sha,
         path='<private>/releases/'+good+'/kline-host',config=digest(root/'deployment.json'),
         plist=digest(agent.plist),pid_image_verified=True,health=agent.health('/healthz')[0],
         ready=agent.health('/readyz')[0],status=cli('status'),state_same=(root/'state').stat().st_ino==inode)
    return pid
try:
    emit(event=cli('install','--binary',binary,'--source-sha',sha))
    good=next((root/'releases').iterdir()).name
    inode=(root/'state').stat().st_ino
    exe=root/'releases'/good/'kline-host'
    emit(manifest=json.loads((exe.parent/'manifest.json').read_text()),signing=[x for x in cmd('codesign','-dv',exe).splitlines() if x.startswith('Signature=')])
    from foreground import probe
    emit(path="<private>/releases/"+good+"/kline-host",config=digest(root/"deployment.json"),version=cmd(exe,"--version").strip(),same=digest(exe)==digest(binary))
    probe(exe,emit)
    bad=sp.run([exe,'--check'],env=dict(os.environ,KLINE_STATE_DIRECTORY='relative'),capture_output=True)
    emit(invalid_config_exit=bad.returncode,refused=b'refused' in bad.stderr)
    assert bad.returncode!=0
    assert absent()
    start=time.monotonic()
    emit(event=cli('activate',good),seconds=time.monotonic()-start)
    pid=sample('initial')
    assert agent.identity()[0]==pid
    start=time.monotonic()
    os.kill(pid,signal.SIGKILL)
    for _ in range(200):
        if agent.identity()[0] not in (pid,None):break
        time.sleep(.2)
    assert agent.identity()[0] not in (pid,None)
    assert sample('recovered')!=pid
    emit(crash_recovery_sample_seconds=time.monotonic()-start)
    emit(event=cli('stop'))
    assert agent.identity()[0] is None
    emit(event=cli('start'))
    sample('restarted')
    with dep.locked():
        candidate=dep.install(binary,sha,'readiness_test')
        try: dep.activate(candidate,agent,8)
        except host.Refusal as e:
            emit(candidate=str(e))
            assert str(e)=='candidate_rejected_rolled_back'
        else: raise AssertionError('unsafe activation')
    sample('rollback')
finally:
    if agent.plist.exists() and agent.check_managed_plist():emit(event=cli('uninstall'))
    assert absent()
    emit(clean=True)
    for p in (root/'releases').glob('*'):p.chmod(0o700)
    shutil.rmtree(root)
