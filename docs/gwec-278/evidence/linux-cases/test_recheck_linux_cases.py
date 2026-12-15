"""Self-test for recheck_linux_cases.py on synthetic evidence only.

Run: python3 -I -m unittest test_recheck_linux_cases (from this directory),
or python3 -I test_recheck_linux_cases.py.
"""
import hashlib, json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import recheck_linux_cases as rc

FIELDS = [f'f{i:02d}' for i in range(22)]

def write_case(root, run, case, released=True, drop=(), mutate=None, keep_manifest_entry=False,
               unlisted=(), extra=None):
    d = pathlib.Path(root) / run / 'public' / case
    d.mkdir(parents=True)
    effect = {'params': [{'dimension': f, 'value': {'type': 'digest'}} for f in FIELDS]}
    files = {
        'evidence.json': {'authorization': 'native_decide_action_source_fenced_fixture', 'candidate': 'synthetic'},
        'authorization.json': {'payload': {'issued_at': '2026-12-12T00:00:00Z', 'expires_at': '2026-12-12T00:00:05Z'}},
        'revocation-result.json': {'refused': True},
        'decide-probes.json': {'recommittedParameterSubstitutionsRefused': FIELDS,
                               'semanticRefusal': 'installed_profile_mismatch'},
        'native-input.json': {'effectCanonical': json.dumps(effect)},
        'issuer-replay-probes.json': {'durableReopenConflict': 409, 'reissued': False, 'grantsAuthority': False},
        **{f'observation-probe-{m}.json': {'mode': m, 'status': 403, 'refusal': 'context_evidence_unavailable',
                                           'withinOriginalWindow': True, 'grantsAuthority': False}
           for m in ('plan', 'principal', 'source-floor', 'stale')},
    }
    if released:
        files['action-result.json'] = {'status': 'unknown'}
        files['action-probes.json'] = dict(forgedSignatureRefused=True, sourceOutageRefused=True,
            negativeProbesDidNotConsumeOriginal=True, durableReopenReplayRefused=True,
            durableIntentInstanceReconsumeRefused=True, durableBindingReconsumeRefused=True)
    if mutate:
        mutate(files)
    files.update(extra or {})
    manifest = {}
    for name, value in files.items():
        raw = json.dumps(value).encode()
        manifest[name] = 'sha256:' + hashlib.sha256(raw).hexdigest()
        if name not in drop:
            (d / name).write_bytes(raw)
        elif not keep_manifest_entry:
            del manifest[name]
        if name in unlisted:
            del manifest[name]
    (d / 'manifest.json').write_text(json.dumps(manifest))
    return f'{run}/{case}'

class Recheck(unittest.TestCase):
    def run_one(self, **kw):
        with tempfile.TemporaryDirectory() as root:
            spec = write_case(root, 'run', kw.pop('case', 'descendant'), **kw)
            return rc.check(root, spec)

    def test_complete_required_results_pass(self):
        r = self.run_one()
        self.assertTrue(r['allPassed'])
        self.assertEqual(len(r['assertions']), 12)
        self.assertEqual(r['missingRequired'], [])

    def test_incomplete_probe_result_fails(self):
        r = self.run_one(mutate=lambda f: f['action-probes.json'].update(sourceOutageRefused=False))
        self.assertFalse(r['allPassed'])
        self.assertFalse(r['assertions']['action_refusals_all'])

    def test_absent_required_probe_file_fails_even_if_unlisted(self):
        # The reviewer's reproduction: the file and its manifest entry are gone.
        r = self.run_one(drop=('action-probes.json',))
        self.assertFalse(r['allPassed'])
        self.assertFalse(r['assertions']['action_refusals_all'])
        self.assertIn('action-probes.json', r['missingRequired'])
        self.assertEqual(len(r['assertions']), 12)

    def test_absent_listed_file_fails_manifest(self):
        r = self.run_one(drop=('issuer-replay-probes.json',), keep_manifest_entry=True)
        self.assertFalse(r['allPassed'])
        self.assertFalse(r['assertions']['manifest_all_files_match'])
        self.assertFalse(r['assertions']['issuer_replay_refused'])

    def test_every_mandatory_file_is_enforced(self):
        mandatory = ['evidence.json', 'authorization.json', 'revocation-result.json', 'decide-probes.json',
                     'native-input.json', 'issuer-replay-probes.json', 'action-probes.json',
                     *(f'observation-probe-{m}.json' for m in ('plan', 'principal', 'source-floor', 'stale'))]
        for name in mandatory:
            with self.subTest(name=name):
                r = self.run_one(drop=(name,))
                self.assertFalse(r['allPassed'])
                self.assertIn(name, r['missingRequired'])

    def test_expiry_case_does_not_require_action_files(self):
        r = self.run_one(case='expiry', released=False)
        self.assertTrue(r['allPassed'])
        self.assertNotIn('action_refusals_all', r['assertions'])

    # Reviewer recheck 13 Dec 2026 (Browser#279 comment 7668383810).
    def test_required_file_present_but_unmanifested_fails(self):
        for name in ('action-probes.json', 'action-result.json', 'evidence.json'):
            with self.subTest(name=name):
                r = self.run_one(unlisted=(name,))
                self.assertFalse(r['allPassed'])
                self.assertFalse(r['assertions']['manifest_all_files_match'])
                self.assertIn(name, r['unmanifestedRequired'])

    def test_failure_record_vetoes_passing_assertions(self):
        for listed in (False, True):
            with self.subTest(listed=listed):
                with tempfile.TemporaryDirectory() as root:
                    spec = write_case(root, 'run', 'descendant',
                                      extra={'failure.json': {'error': 'fixture failure'}},
                                      unlisted=() if listed else ('failure.json',))
                    if not listed:
                        (pathlib.Path(root) / 'run/public/descendant/failure.json').write_text('{"error":"x"}')
                    r = rc.check(root, spec)
                self.assertTrue(all(r['assertions'].values()))
                self.assertIsNotNone(r['failureRecord'])
                self.assertFalse(r['allPassed'])

    def test_incomplete_assertion_set_fails(self):
        original = rc.RELEASED_ASSERTIONS
        rc.RELEASED_ASSERTIONS = original + ['not_evaluated_by_checker']
        try:
            r = self.run_one()
        finally:
            rc.RELEASED_ASSERTIONS = original
        self.assertTrue(all(r['assertions'].values()))
        self.assertEqual(r['expectedAssertions'], 13)
        self.assertFalse(r['allPassed'])

    def test_unmanifested_timing_is_not_reported(self):
        timing = {'events': [{'stage': 'release_begin', 'epochMillis': 1797033601000},
                             {'stage': 'refused', 'epochMillis': 1797033606144}]}
        r = self.run_one(extra={'action-timings.json': timing}, unlisted=('action-timings.json',))
        self.assertIsInstance(r['timing'], str)
        self.assertTrue(r['allPassed'])  # timing is reported only, never an acceptance input
        r = self.run_one(extra={'action-timings.json': timing})
        self.assertEqual(r['timing']['terminalMinusExpiryMs'], 1144)

if __name__ == '__main__':
    unittest.main()
