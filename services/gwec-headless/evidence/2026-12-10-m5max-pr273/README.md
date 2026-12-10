# Strengthened nine-gate qualifier at #273 head — local M5 Max, 10 December 2026

Scope: Browser #268/#269, #272/#273 (stack through #267), E1 #223, programme #222. Owned loopback fixtures only; synthetic clocks over real certificate-verified loopback TLS. Component-level, **not** installed Kline/Action authority, OS network confinement, dBrowser app runtime or production qualification (`production_qualified: false`).

- Source: `58c955f34109e8d53d889245784b96f3c9e701f2` (clean detached worktree; `source_unchanged: true`).
- Host/pins: as 2026-12-08 (Apple M5 Max, macOS 27.2.1, non-root, no policy overrides, sandbox required; Python 3.13.7; Playwright 1.57.0; Chromium 143.0.7499.4; Playwright WebKit 26.0; native WKWebView 27.2.1, runner `sha256:00baf517…e280`).
- Qualifier: **exit 0, 9/9 gates passed** — boundaries (47 tests), **session_clock (exactly 8 registered methods, 8 run, 0 skipped)**, sandboxed browser start, browser components, Chromium / Playwright WebKit / native WKWebView actual navigation, native runner build, source snapshot.
- Independent request oracle, identical across the three engines: fixture observed exactly GET `/`, `/frame`, `/panel`, `/actual-redirect`; 0 wrong-origin requests; 4/4 required refusals; redirect response refused.
- Full unit suite (`full-suite.log`, `python -m unittest discover -v -p 'test_*.py'` with `CHROMIUM_PATH` set): **65 tests, OK, 0 skipped**.

Not covered here: concurrent sessions, cancellation/restart, service workers, WebSockets, uploads/downloads, OS egress confinement, installed dBrowser app (app-level XCTest currently blocked locally by an `a2ui-swift` revision conflict; see Browser #271 comment), physical devices.

Reproduce: see `../2026-12-04-m5max/README.md` at the pinned source.
