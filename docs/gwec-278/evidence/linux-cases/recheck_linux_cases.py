"""Re-apply the run_suite.py per-case assertions to exported public evidence.

Reads only <run>/public/<case>/ files (the redacted export). Prints one JSON
summary per case: each assertion by name with its observed result, plus the
manifest verification. Synthetic qualification data only; grants no authority.
Usage: python3 -I recheck_linux_cases.py <root> <run>/<case> ...
"""
import datetime, hashlib, json, pathlib, sys

def load(p):
    return json.loads(p.read_bytes())

def check(root, spec):
    run, case = spec.split('/')
    d = pathlib.Path(root) / run / 'public' / case
    manifest = load(d / 'manifest.json')
    mismatched = [n for n, h in manifest.items()
                  if 'sha256:' + hashlib.sha256((d / n).read_bytes()).hexdigest() != h]
    ev = load(d / 'evidence.json')
    fault = {'expiry': 'expiry'}.get(case)
    released = fault != 'expiry'
    a = {}
    a['manifest_all_files_match'] = not mismatched
    a['authorization_native_source_fenced'] = ev.get('authorization') == 'native_decide_action_source_fenced_fixture'
    a['authorization_and_revocation_present'] = (d / 'authorization.json').is_file() and (d / 'revocation-result.json').is_file()
    probes = load(d / 'decide-probes.json')
    original = json.loads(load(d / 'native-input.json')['effectCanonical'])
    fields = {r['dimension'] for r in original['params'] if r['value']['type'] in ('reference', 'digest')}
    a['decide_22_substitutions_refused'] = len(fields) == 22 and set(probes['recommittedParameterSubstitutionsRefused']) == fields
    a['decide_semantic_refusal'] = probes['semanticRefusal'] == 'installed_profile_mismatch'
    for mode in ('plan', 'principal', 'source-floor', 'stale'):
        a[f'observation_probe_{mode}_403'] = load(d / f'observation-probe-{mode}.json') == dict(
            mode=mode, status=403, refusal='context_evidence_unavailable', withinOriginalWindow=True, grantsAuthority=False)
    a['issuer_replay_refused'] = load(d / 'issuer-replay-probes.json') == dict(durableReopenConflict=409, reissued=False, grantsAuthority=False)
    a['dispatch_result_matches_expectation'] = (d / 'action-result.json').is_file() == released
    if released and (d / 'action-probes.json').is_file():
        a['action_refusals_all'] = load(d / 'action-probes.json') == dict(
            forgedSignatureRefused=True, sourceOutageRefused=True, negativeProbesDidNotConsumeOriginal=True,
            durableReopenReplayRefused=True, durableIntentInstanceReconsumeRefused=True, durableBindingReconsumeRefused=True)
    out = dict(run=run, case=case, candidate=ev.get('candidate'), verifiedFiles=len(manifest),
               assertions=a, allPassed=all(a.values()), grantsAuthority=False,
               failureRecord=load(d / 'failure.json') if (d / 'failure.json').is_file() else None)
    t = d / 'action-timings.json'
    auth = d / 'authorization.json'
    if t.is_file() and auth.is_file():
        events = {e['stage']: e['epochMillis'] for e in load(t)['events']}
        p = load(auth)['payload']
        exp = int(datetime.datetime.strptime(p['expires_at'], '%Y-%m-%dT%H:%M:%SZ')
                  .replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
        iss = int(datetime.datetime.strptime(p['issued_at'], '%Y-%m-%dT%H:%M:%SZ')
                  .replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
        out['timing'] = dict(issuedAtMs=iss, expiresAtMs=exp, authorizationWindowMs=exp - iss,
                             releaseBeginMs=events.get('release_begin'), terminalStage=[k for k in events][-1],
                             terminalMs=list(events.values())[-1],
                             terminalMinusExpiryMs=list(events.values())[-1] - exp,
                             releaseBeginBeforeExpiryMs=exp - events['release_begin'] if 'release_begin' in events else None)
    return out

if __name__ == '__main__':
    root = sys.argv[1]
    print(json.dumps([check(root, s) for s in sys.argv[2:]], indent=2))
