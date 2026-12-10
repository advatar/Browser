# Unified qualifier at #267 head — local M5 Max, 8 December 2026

Scope: Browser #266/#267, E2 #2117, E5 #224, E1 #223, programme #222. Owned loopback fixtures only. Component-level actual browser navigation, **not** installed Kline/Action authority, OS network confinement, dBrowser app runtime or production qualification (`production_qualified: false`).

- Source: `c410ea6ed79800a62a3ba17162b3b8413fea30e8` (clean detached worktree; `source_unchanged: true`). Blobs `gwec.py` `aa4ef43e`, `mcp_stdio.py` `1a3bde1b`, `mcp_https.py` `38507692`.
- Host: Apple M5 Max, macOS 27.2.1 arm64, non-root, `policy_overrides: false`, `sandbox_required: true`. Python 3.13.7, Playwright 1.57.0; Chromium 143.0.7499.4 (chromium-1200, `sha256:22f741f2…491e`), Playwright WebKit 26.0 (build 2227), native WKWebView macOS 27.2.1.
- Result: qualifier **exit 0, 8/8 gates passed** (`qualification-run/qualification.json`); boundaries gate 42 tests OK, 0 skipped, including the new `test_candidate_file`.
- First attempt (`qualifier-stdout-first-attempt-browser-cache-missing.log`) exited 1 with `browser_executable_unavailable` because the pinned chromium-1200/webkit-2227 builds were absent from the local cache; reinstalled via normal `python -m playwright install chromium webkit`, no policy change. Retained as a negative observation, not hidden.
- Review comment: https://github.com/advatar/Browser/pull/267#issuecomment-7512288728

Reproduce: see `../2026-12-04-m5max/README.md` (same commands) at the pinned source.
