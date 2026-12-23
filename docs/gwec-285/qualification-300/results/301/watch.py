"""Optional diagnostic collector. Reads only a scratch tree linked to this fresh run."""
import json,re,sys,time,os
from pathlib import Path
from hashlib import sha256

def snapshot(root):
    out={}
    for group in ('positive','negative'):
        path=root/group
        for file in [path/'tests.log',*path.glob('feed-mcp_*/*.log')]:
            if not file.is_file() or file.is_symlink():continue
            raw=file.read_bytes()
            text=raw.decode(errors='replace')
            errors=re.findall(r"Test Case .*?\.(\w+) (test\w+)\]' failed",text)
            tags=['expired','receiver_checkpoint_unavailable','observer_receiver_mismatch',
                  'live_authority_not_current','cannotParseResponse','invalid Principal facts signature',
                  'timedOut','replayed_authorization','assertion failed','panicked at']
            out[str(file.relative_to(root))]={'bytes':len(raw),'sha256':sha256(raw).hexdigest(),
                    'tags':[tag for tag in tags if tag in text],'errors':errors}
        for d in path.glob('feed-mcp_*'):
            out[str(d.relative_to(root))]=[k for k in ('held','continue','receiver-ready.json','native.json','report-release.json','report-retry.json','stop-receiver') if (d/k).is_file()]
    return out

if __name__=='__main__':
    owner=Path(sys.argv[1]).resolve(strict=True)
    if owner.parent!=Path('/private/tmp') or not owner.name.startswith('gwec-run.'):raise SystemExit(1)
    end=time.monotonic()+7200
    while not (owner/'corrected.exit').exists() and time.monotonic()<end:
        if (owner/'fixed/journal.exit').exists():
            for candidate in owner.parent.glob('gq.??????'):
                link=candidate/'db'
                if link.is_symlink() and os.readlink(link)==str(owner/'fixed/db'):
                    try:
                        data=snapshot(candidate)
                        if data:Path(sys.argv[2]).write_text(json.dumps(data,indent=2)+'\n')
                    except FileNotFoundError:pass
        time.sleep(.5)
