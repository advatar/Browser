"""Re-apply the run_suite.py per-case assertions to exported public evidence.

Reads only <run>/public/<case>/ files (the redacted export). Prints one JSON
summary per case: each assertion by name with its observed result, plus the
manifest verification. Synthetic qualification data only; grants no authority.
Usage: python3 -I recheck_linux_cases.py <root> <run>/<case> ...

Required exported files per case (absence is a failed assertion, never a skip):
  all cases:      manifest.json, evidence.json, authorization.json,
                  revocation-result.json, decide-probes.json, native-input.json,
                  issuer-replay-probes.json, observation-probe-{plan,principal,
                  source-floor,stale}.json
  released cases: action-result.json, action-probes.json (every case except
                  expiry, as in Kline run_suite.py)
  timing (optional, reported only): action-timings.json; reported only when
                  it and authorization.json are listed in, and match, the manifest

A case passes only if every required file is present, listed in manifest.json
and matches its listed digest; the exact required assertion set is present and
true; and no failure.json is retained (a failure record vetoes success).
"""
import datetime, hashlib, json, pathlib, sys

REQUIRED = ['evidence.json', 'authorization.json', 'revocation-result.json', 'decide-probes.json',
            'native-input.json', 'issuer-replay-probes.json',
            *(f'observation-probe-{m}.json' for m in ('plan', 'principal', 'source-floor', 'stale'))]
RELEASED_REQUIRED = ['action-result.json', 'action-probes.json']
ASSERTIONS = ['manifest_all_files_match', 'authorization_native_source_fenced',
              'authorization_and_revocation_present', 'decide_22_substitutions_refused',
              'decide_semantic_refusal',
              *(f'observation_probe_{m}_403' for m in ('plan', 'principal', 'source-floor', 'stale')),
              'issuer_replay_refused', 'dispatch_result_matches_expectation']
RELEASED_ASSERTIONS = ['action_refusals_all']

def load(p):
    return json.loads(p.read_bytes())

class Missing(Exception):
    pass

def need(p):
    """Load a mandatory file; absence fails the dependent assertion."""
    if not p.is_file():
        raise Missing(p.name)
    return load(p)

def assertion(a, missing, name, test):
    try:
        a[name] = bool(test())
    except Missing as m:
        a[name] = False
        missing.append(str(m))

def check(root, spec):
    run, case = spec.split('/')
    d = pathlib.Path(root) / run / 'public' / case
    a, missing = {}, []
    fault = {'expiry': 'expiry'}.get(case)
    released = fault != 'expiry'
    required = REQUIRED + (RELEASED_REQUIRED if released else [])
    def digest_ok(manifest, n):
        return (n in manifest and (d / n).is_file() and
                'sha256:' + hashlib.sha256((d / n).read_bytes()).hexdigest() == manifest[n])
    def manifest_ok():
        manifest = need(d / 'manifest.json')
        unlisted = [n for n in required if n not in manifest]
        out['unmanifestedRequired'] = unlisted
        # Every required file must be hashed; a present-but-unlisted file is unverified.
        return (isinstance(manifest, dict) and manifest and not unlisted and
                all(digest_ok(manifest, n) for n in manifest))
    out = {}
    assertion(a, missing, 'manifest_all_files_match', manifest_ok)
    assertion(a, missing, 'authorization_native_source_fenced',
              lambda: need(d / 'evidence.json').get('authorization') == 'native_decide_action_source_fenced_fixture')
    assertion(a, missing, 'authorization_and_revocation_present',
              lambda: need(d / 'authorization.json') is not None and need(d / 'revocation-result.json') is not None)
    def substitutions():
        probes = need(d / 'decide-probes.json')
        original = json.loads(need(d / 'native-input.json')['effectCanonical'])
        fields = {r['dimension'] for r in original['params'] if r['value']['type'] in ('reference', 'digest')}
        return len(fields) == 22 and set(probes['recommittedParameterSubstitutionsRefused']) == fields
    assertion(a, missing, 'decide_22_substitutions_refused', substitutions)
    assertion(a, missing, 'decide_semantic_refusal',
              lambda: need(d / 'decide-probes.json')['semanticRefusal'] == 'installed_profile_mismatch')
    for mode in ('plan', 'principal', 'source-floor', 'stale'):
        assertion(a, missing, f'observation_probe_{mode}_403',
                  lambda mode=mode: need(d / f'observation-probe-{mode}.json') == dict(
                      mode=mode, status=403, refusal='context_evidence_unavailable',
                      withinOriginalWindow=True, grantsAuthority=False))
    assertion(a, missing, 'issuer_replay_refused',
              lambda: need(d / 'issuer-replay-probes.json') == dict(
                  durableReopenConflict=409, reissued=False, grantsAuthority=False))
    assertion(a, missing, 'dispatch_result_matches_expectation',
              lambda: (d / 'action-result.json').is_file() == released)
    if released:
        # Mandatory for released cases (run_suite.py native_action_refusals).
        assertion(a, missing, 'action_refusals_all',
                  lambda: need(d / 'action-probes.json') == dict(
                      forgedSignatureRefused=True, sourceOutageRefused=True,
                      negativeProbesDidNotConsumeOriginal=True, durableReopenReplayRefused=True,
                      durableIntentInstanceReconsumeRefused=True, durableBindingReconsumeRefused=True))
    ev = load(d / 'evidence.json') if (d / 'evidence.json').is_file() else {}
    manifest = load(d / 'manifest.json') if (d / 'manifest.json').is_file() else {}
    failure = d / 'failure.json'
    expected = ASSERTIONS + (RELEASED_ASSERTIONS if released else [])
    complete = sorted(a) == sorted(expected)
    out = dict(run=run, case=case, candidate=ev.get('candidate'), verifiedFiles=len(manifest),
               assertions=a, expectedAssertions=len(expected), missingRequired=sorted(set(missing)),
               unmanifestedRequired=out.get('unmanifestedRequired', required),
               failureRecord=load(failure) if failure.is_file() else None, grantsAuthority=False)
    # A retained failure record contradicts success, whatever the assertions say.
    out['allPassed'] = (complete and all(a.values()) and not missing and
                        not out['unmanifestedRequired'] and not failure.exists())
    t = d / 'action-timings.json'
    auth = d / 'authorization.json'
    if t.is_file() and auth.is_file() and not (digest_ok(manifest, t.name) and digest_ok(manifest, auth.name)):
        out['timing'] = 'unverified: timing or authorization file not bound by the manifest'
    elif t.is_file() and auth.is_file():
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
