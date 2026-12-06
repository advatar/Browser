# GWEC #262 — native runner identity verification (2026-12-06)

Scope: local supervisor consistency only, stacked on Browser #261 at `041ed517d203a57f1ac4a8cf863e584caede231b`. No change to actual navigation, production authority, browser policy, or cryptographic trust.

The previous native navigation gate checked only SHA-256 syntax in the child report. It accepted a different well-formed digest, a runner altered or deleted by the time the child returned, and an inert nonexecutable build output when the synthetic child reported success. The supervisor now requires the report's digest to equal the newly built executable's digest and checks the on-disk runner immediately before and after navigation. Missing, symlinked, unreadable or nonexecutable output is not usable evidence. A mismatch marks the gate failed even if the child exits zero. This is not attestation or protection against a privileged process swapping and restoring a binary between checks.

## Exact source and executed controls

API-materialized two-file snapshot (not an authenticated checkout). Both original blob IDs matched independently computed git hash-object values. Published changed blobs:

| File | Original Git blob | Tested changed Git blob |
|---|---|---|
| qualify.py | 929c508417edab0925ed1c5550fef258d9eee899 | fdb2a0ecb884322fcdb94ad6ff985f4b1aa015cd |
| test_qualification.py | 9041cbc2ee87ba0bd13caf8cd9506fc856f966d5 | 2e835be21ea677c22abc8a95fdd8348e33292e69 |

Tested changed SHA-256: qualify.py `a1f0188637ac012678a310162d5689eee917f620629b13d0cbd1a300c7eb74d1`, test_qualification.py `df0dcb9a8840c3369e08f815e5023c23c89fd017a124915de3dcbeed3ed7b7be`.

Linux root, Python 3.13.5, actual Playwright 1.57.0 imported. No placeholder imports. Commands from the separate base/fixed snapshot directories:

- Original `python -m unittest -v test_qualification`: 12/12 methods, zero failures, 13.728 s.
- Base qualify.py with the proposed tests copied to test_new.py, `python -m unittest -v test_new`: 13 methods, **4 failing subcases**, 27.851 s. Correct unchanged digest passes; wrong digest, changed, removed and nonexecutable outputs incorrectly pass before the fix.
- Fixed `python -m unittest -v test_qualification`: **13/13 methods passed**, zero failures/errors/skips, 24.065 s, including all five new subcases.
- Fixed `python -m py_compile qualify.py test_qualification.py`: exit 0.

Local log SHA-256 (raw logs not published): original `a312176f8b6c44c1ef713c1048b52ec1bd9a5089af66272f50f45232e27885a4`; baseline `74a8686911efe859084e6c5e072c26e6199371f2857baff187fc0f3d897722a5`; fixed `7eae10d90d1b1b4d5bcb6c241493400412ac9368c331971cb9d4c05907546172`.

The new test uses real subprocess calls to an explicitly synthetic compiler and report producer in a temporary directory. No Swift compilation, navigation, actual target observation or hardware was exercised by that test. Symlink/read-error and pre-dispatch replacement guards are implemented but not separately exercised by the new subprocess cases.

## Remaining qualification

The existing #259 M5 Max evidence is unchanged. The current host is root with managed Chromium policy; git ls-remote could not resolve github.com; no authenticated full checkout, browser launch or native WKWebView available. Rerun the full approved M5 qualifier and regression suite on the reviewed stack, using a new output directory; confirm native build digest equals the child's reported digest in raw log and the final digest in the gate record. Follow #261 QUALIFICATION_SUPERVISOR_VERIFICATION.md for the exact command and retain raw logs.

No hosted CI manually dispatched, merges, deployment, or paid resources. Actual installed app, Kline/Action authority/custody, OS egress confinement, independent review and release acceptance remain open.
