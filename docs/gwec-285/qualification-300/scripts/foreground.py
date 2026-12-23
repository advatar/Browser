import os,subprocess as sp,time,re,http.client,resource,json,hashlib
def probe(exe,emit):
    env=dict(PATH='/usr/bin:/bin',HOME=os.environ['HOME'],KLINE_HOST_HEALTH_PORT='0')
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    for i in range(12):
        start=time.monotonic()
        p=sp.Popen([exe],env=env,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
        try:
            line=p.stdout.readline()
            port=int(re.search(r'port=(\d+)',line)[1])
            t=time.monotonic()
            def request(verb,path):
                c=http.client.HTTPConnection('127.0.0.1',port,timeout=3)
                c.request(verb,path,b'{}' if verb=='POST' else None)
                r=c.getresponse()
                r.read()
                c.close()
                return r.status
            for _ in range(50):
                if request('GET','/readyz')==200:break
                time.sleep(.02)
            else:raise ValueError('readiness')
            latency=time.monotonic()-start
            files=sp.check_output(['/usr/sbin/lsof','-a','-p',str(p.pid),'-d','txt','-Fn'],text=True)
            assert 'n'+str(exe)+'\n' in files
            assert request('GET','/healthz')==200 and request('POST','/execute')==404
            rss=int(sp.check_output(['ps','-p',str(p.pid),'-o','rss=']))
        finally:
            if p.poll() is None:p.terminate()
            try:log=p.communicate(timeout=36)[0]
            except sp.TimeoutExpired:p.kill();p.wait();raise
        emit(index=i,exit=p.returncode,root_unset="state_root=unset" in log,drained="kline_host_draining " in log,stopped="kline_host_stopped reason=ok" in log)
        assert p.returncode==0 and 'state_root=unset' in log and 'kline_host_stopped reason=ok' in log
        emit(sample=i,startup_ms=round(latency*1000,3),rss_kib=rss,health=200,ready=200,post=404,shutdown=0,image_verified=True)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    emit(child_cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
