"""Fresh ASCII subset of Effect SPEC v0 and browser-fixture-mcp/1."""
import json,subprocess,hashlib,sys,tempfile
from pathlib import Path
if not __debug__:raise SystemExit(2)
def canonical(v):return json.dumps(v,separators=(',',':'),sort_keys=True)
def digest(b):return hashlib.sha256(b).hexdigest()
v=dict(schema='advatar.effect/0',profile='browser-fixture-mcp/1',action='browser.fixture.mcp.initialize',
       consequence_class='external_communication',resource=dict(type='browser.fixture.mcp.session_intent',id='q300-test'),
       params=[dict(dimension=k,value=dict(type='string',value=s) if k!='request_digest' else dict(type='digest',algorithm='sha256',value=digest(b'synthetic request 300'))) for k,s in [('account','test300'),('endpoint','https://127.0.0.1:8943/mcp'),('provider','loopback300'),('request_digest',None),('requested_protocol_version','2025-06-18')]])
wire=canonical(v)
pre=b'advatar.effect.v0\x00'+wire.encode()
valid=dict(name='q300',canonical_hex=wire.encode().hex(),preimage_hex=pre.hex(),digest='sha256:'+digest(pre))
corpus=dict(spec='Effect #300 local',positive=[dict(name='q300',kind='effect',value=v,canonical=wire,preimage_hex=pre.hex(),digest=valid['digest'])],negative=[],normalize=[],binding=[],ucum=[],profile_negative=[],derivation=dict(positive=[],negative=[]))
expected=dict(positive=[valid],negative=[],normalize=[],binding=[],ucum=[],profile_negative=[],derivation_positive=[],derivation_negative=[])
for i,p in enumerate(v['params']):
    name='omit-'+p['dimension']
    invalid=canonical(dict(v,params=v['params'][:i]+v['params'][i+1:]))
    corpus['negative'].append(dict(name=name,kind='effect',wire=invalid,expect='missing_must_bind'))
    expected['negative'].append(dict(name=name,code='missing_must_bind'))
with tempfile.TemporaryDirectory() as work:
    f=Path(work)/'vectors.json'
    f.write_text(canonical(corpus))
    for cmd in [[sys.executable,'python/tools/emit.py'],['swift/.build/debug/se-emit'],['rust/target/debug/se-emit']]:
        raw=subprocess.check_output([*cmd,f,'profiles','derivations/registry.json'])
        assert raw==canonical(expected).encode()+b'\n'
        print(cmd[-1],len(expected['negative'])+1,digest(raw))
