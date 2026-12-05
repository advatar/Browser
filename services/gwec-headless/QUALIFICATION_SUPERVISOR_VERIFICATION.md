# GWEC #260 — qualification supervisor verification, 5 December 2026

Scope: local supervisor evidence validation only. Stack base Browser #259 at `1376dbdcd591e480499fdae2f9d117867fffd87e`, preserving #259 and predecessor heads. No changes to browser navigation policy, production authorization, prior local evidence, or engine launch settings.

## Source and commands

API-materialized source snapshot (not an authenticated Git checkout). The two exact original Git blobs were independently checked using `git hash-object`:

| file | base blob | tested changed blob |
|---|---|---|
| qualify.py | aadd629e43fb734dc51d72721369e8390ff12358 | 929c508417edab0925ed1c5550fef258d9eee899 |
| test_qualification.py | b0ba3252605e523e2cded2d60f5a2a1addb73ac1 | 9041cbc2ee87ba0bd13caf8cd9506fc856f966d5 |

Tested changed SHA-256: qualify.py `f41be34d411bd975fc2ac62d60810d4889460e82ab66c6f7d3fcb721c525df59`, test_qualification.py `95e5cd6808bcee529af76fa7e40d2c79d4de4bd469b4d7afae41995e87741ce1`. Python 3.13.5, actual Playwright 1.57.0 imported, Linux x86_64. No placeholder imports.

1. Original two files, `python -m unittest -v test_qualification`: 8 methods passed.
2. Original qualify.py plus new tests copied as test_new.py, `python -m unittest -v test_new`: 12 methods executed, **19 failing assertions/subcases**; FAILED (failures=19), 12.874 s. Original supervisor accepts incomplete/contradictory child summaries with successful exits.
3. Changed files, `python -m unittest -v test_qualification`: **12/12 passed**, zero failures, errors or skips, 14.134 s.
4. `python -m py_compile qualify.py test_qualification.py`: passed.

Local log SHA-256 (not published raw): baseline `16ed2a6e9758779876512425b88ce78777d172c91076897743cd8050b0b8671d`; fixed `a04b12ff18097374bd183200e7fa12e2e3b9fe4328febe017d72176ae7e526fa`.

New tests exercise actual subprocesses emitting explicitly synthetic evidence and some unit-level mocked command outputs. They establish supervisor refusal/acceptance semantics, not a new browser run. Tests cover truncated/contradictory unittest logs, expected failures, skip count beyond executed count, inconsistent independent-oracle summary, absent evidence, duplicate JSON fields, nonfinite JSON constants, exact engine profiles and native runner digest format. Correct ordinary and skipped summaries and all three positive engine result profiles are controls.

## Remaining gates

Linux environment is root with administrator-managed Chromium policy; no browser launched and no override attempted. Direct git ls-remote failed with DNS resolution, so full checkout regression is unrun. Mac native WKWebView and dBrowser app, physical device, actual container/browser concurrency, OS egress confinement, installed Kline/Action authorization/custody, PQ release enforcement and composed/benchmark gates remain separate. The stricter supervisor checks consistency of the child's independent fixture oracle summary; it is not a new independent observer, signature, attestation, or proof of executable identity (native runner digest is format-checked, not newly bound to build output).

Re-run on approved local M5 Max after review, from services/gwec-headless with pinned requirements and engines:
```sh
python -m unittest discover -v -p 'test_*.py'
CH=$(python -c "from playwright.sync_api import sync_playwright as s
with s() as p: print(p.chromium.executable_path)")
python qualify.py --approved-owned-fixture-host --output <new-dir> --chromium "$CH"
```
Retain the raw child logs, source manifest and report; do not overwrite historical #259 evidence. No hosted CI enablement/dispatch, merge, deployment, live targets or new cryptographic trust path.
