# GWEC #272 — required clock-control registration, 2026-12-10

The #269 supervisor executed the module by discovery and accepted any positive unittest count. A removed method (or even seven removed methods) could therefore produce an overall pass if the remaining controls succeeded. A replacement unrelated passing method could retain the nominal count while omitting a required control.

This change explicitly invokes the eight registered existing SessionClockTests methods and requires an exact count in the terminal summary. The report retains tests_expected. The existing terminal-result, skip, failure, log digest and nine-gate semantics are unchanged. Adding new required clock controls requires updating the explicit registration and its independent regression oracle. This is not an attestation of test semantics or protection against arbitrary malicious modification of the trusted test source.

## Source identity

- Base #269: c3081b996db69344c71df183971d600d5a0efcf7
- Original qualify.py: 81a41e76adfd2f1783b33f7edf7c2197a93bf241
- Original test_required_session_clock.py: 18d54012f59d69407b7445b042a4bd40c0e624ae
- Fixed qualify.py: 03fa5121bef65b17428d314ce0981cdfbf06c401
- Fixed test_required_session_clock.py: ab238698cd6793603ecb2831fc64ba16ebc6c482
- Existing test_session_clock.py: f9b109f99132884bd9dd8a4cbf53010ecc3592f4. All eight named methods were independently read from this exact GitHub source; no edits to TLS, compiler or receiver.

Both original full supervisor and original scheduling test files were reconstructed from GitHub source and independently verified by git hash-object against the original blobs. Fixed files were tested locally with actual Playwright 1.57.0 imports and Python 3.13.5. The two published blob IDs returned by GitHub exactly match the tested local files.

## Baseline and fixed execution

Baseline command with new tests retained against exact #269 qualify.py:

    python -m unittest -v test_required_session_clock.RequiredSessionClockTests.test_partial_or_substituted_clock_suite_never_qualifies

Result: Ran 1 test in 2.123s, FAILED (failures=3). All three subcases (one of eight, seven of eight, seven plus an unrelated substitute) returned (0, 'passed', 'passed') instead of (1, 'failed', 'failed').

Fixed command:

    python -m unittest -v test_required_session_clock

Raw result:

    test_clock_gate_runs_independently_of_browser_availability (test_required_session_clock.RequiredSessionClockTests.test_clock_gate_runs_independently_of_browser_availability) ... ok
    test_expected_count_mismatch_even_with_exit_zero (test_required_session_clock.RequiredSessionClockTests.test_expected_count_mismatch_even_with_exit_zero) ... ok
    test_missing_or_failing_clock_suite_prevents_overall_pass (test_required_session_clock.RequiredSessionClockTests.test_missing_or_failing_clock_suite_prevents_overall_pass) ... ok
    test_partial_or_substituted_clock_suite_never_qualifies (test_required_session_clock.RequiredSessionClockTests.test_partial_or_substituted_clock_suite_never_qualifies) ... ok
    test_skipped_clock_suite_prevents_overall_pass (test_required_session_clock.RequiredSessionClockTests.test_skipped_clock_suite_prevents_overall_pass) ... ok

    Ran 5 tests in 8.438s
    OK

Compile check: python -m py_compile qualify.py test_required_session_clock.py, exit 0. Independent count controls emitted inert exit-zero terminal logs of 1, 7, 8 and 9; only 8 accepted. The scheduler tests execute real child Python unittest processes and the actual supervisor, with inert synthetic clock test implementations and mocked other gates.

## Approved-host handoff

Review #269 and this stacked change. From the actual reviewed checkout's services/gwec-headless:

    python -m unittest -v test_required_session_clock test_session_clock test_qualification
    python qualify.py --approved-owned-fixture-host --output <new-evidence-dir> --chromium <approved-chromium-path>

Follow LOCAL_HANDOFF.md for exact environment setup. Require session_clock gate tests_run=8, tests_expected=8, tests_skipped=0, exit_code=0, raw log and independently reviewed method results. Full nine-gate qualification, actual TLS rerun and physical/installed checks remain unexecuted today.

Root Linux, direct Git checkout failed DNS (git ls-remote https://github.com/advatar/Browser.git HEAD exit 128); no Docker command or macOS hardware. No browser launch, policy bypass, CI activation, deployment, merge, production/PQ/attestation qualification. Prior 9 December actual TLS evidence is retained separately. No receiver/compiler/stdio pin changes.
