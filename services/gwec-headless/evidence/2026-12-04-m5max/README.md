# Actual Chromium + WebKit navigation qualification — local M5 Max, 4 December 2026

Scope: Browser #258, #256, E1 #223, #228, programme #222. Owned loopback fixtures only. This is component-level actual browser navigation, not installed Kline/Action authority, OS network confinement, native WKWebView equivalence or production qualification.

## Host and pins

- Apple M5 Max, macOS 27.2.1 (arm64), non-root (uid ≠ 0), no managed Chromium/Chrome policy present, sandbox defaults unchanged, no policy overrides.
- Python 3.13.7 (OpenSSL 3.0.16), repository-pinned Playwright 1.57.0 installed via normal `python -m playwright install chromium webkit` (no download failures on this host).
- Chromium: Google Chrome for Testing 143.0.7499.4 (Playwright chromium-1200), executable `sha256:22f741f28571830090351420bae2a2f00567cb0a9bd6338060e1aaed53ff491e`, launched with `chromium_sandbox=True`.
- WebKit: Playwright WebKit 26.0 (build 2227), default launch. This is the pinned WebKit engine build, **not** the native dBrowser WKWebView runtime.
- Source: `c353c08a69827b7c29df54387c157979e44c4df7`, source digest `sha256:cc849490408ac4647efeec4b40e51b2163a5b8e7ab5acdea5340e9a6f102abf6` (`qualification-run/source-manifest.json`; unchanged after run).

## Reproduce

```sh
cd services/gwec-headless
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && python -m playwright install chromium webkit
python -m unittest discover -v -p 'test_*.py'
CH=$(python -c "from playwright.sync_api import sync_playwright as s
with s() as p: print(p.chromium.executable_path)")
python qualify.py --approved-owned-fixture-host --output <new-dir> --chromium "$CH"
```

## Results

- Full regression with **real imports, no placeholders**: 40 tests, 0 skipped, OK (`full-suite.log`). At the #257 head `30349e4` the same full suite was 35/35 OK, closing the outstanding real-import regression item in `SESSION_CLOCK_VERIFICATION.md`.
- Unified qualifier exit 0, all gates passed (`qualification-run/qualification.json`): boundaries 17 tests; sandboxed browser start; browser components 10 tests; Chromium actual navigation; WebKit actual navigation; source snapshot unchanged.
- Both engines, identical corpus and oracle: fixture observed exactly GET `/`, `/frame`, `/panel`, `/actual-redirect` once each; 0 requests at the wrong-origin sink; 4/4 required refusals (same-origin POST, cross-origin fetch, unapproved GET, real 302 response refused before any hop); `document.characterSet == "UTF-8"`.
- WebKit was additionally run 5 consecutive times standalone (exit 0, empty stderr each).

## Defect found and fixed (#258)

Before the fix (source `30349e4` + engine flag only) WebKit failed `panel mismatch`: the page rendered `Vitamin D Â£29`. An isolated probe showed Playwright WebKit ignores the charset of any `route.fulfill` response (both `content_type=` and `headers=` forms), while Chromium honours it. The relay now refuses documents that do not declare exactly `text/html; charset=utf-8` with a valid UTF-8 body and prefixes a UTF-8 BOM, which takes precedence in HTML encoding sniffing and is removed by the decoder. A WebKit-only `TargetClosedError` from `response.dispose()` after `goto()` rejection is tolerated; routes remain installed until context close.

## Not established

Native WKWebView app on the same corpus; OS-wide egress confinement; workers/WebSockets beyond being disabled; downloads/uploads; authenticated sessions; installed Kline/Action authority and custody; hosted CI (not enabled or dispatched); physical device; hardware attestation; Polar comparison.
