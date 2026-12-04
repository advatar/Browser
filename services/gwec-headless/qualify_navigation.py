"""Opt-in actual Chromium or WebKit navigation qualification on two owned loopback fixtures.

The same fixture corpus and oracle run for every engine; an engine is never
substituted for another. Playwright WebKit is the pinned WebKit engine build, not
the native WKWebView app runtime.

No caller-provided targets, credentials, or navigation fallback. Route interception
is a test observation/boundary, NOT independent OS-network confinement evidence.
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import Error as BrowserError, sync_playwright


@contextmanager
def fixture(pages, redirects=None):
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def parse_request(self):
            parsed = super().parse_request()
            if parsed:
                seen.append((self.command, self.path))
            return parsed

        def do_GET(self):
            if self.path in (redirects or {}):
                self.send_response(302)
                self.send_header("Location", redirects[self.path])
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if self.path not in pages:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(pages[self.path].encode())

        def do_POST(self):
            self.send_error(403)

        def log_message(self, *_):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", seen
        finally:
            server.shutdown()
            thread.join(timeout=3)


def admit_document(url, method, resource_type, is_navigation, permitted):
    return (method == "GET" and resource_type == "document" and is_navigation is True
            and url in permitted)


UTF8_BOM = b"\xef\xbb\xbf"
MAX_DOCUMENT = 256 * 1024


def document_body(status, content_type, body):
    """Return bytes to fulfill for an admitted owned document, or None to refuse.

    Only a 200 text/html document that explicitly declares UTF-8 is relayed.
    Playwright WebKit ignores the charset of a fulfilled response, so the
    declared encoding is made authoritative in-band with a UTF-8 byte order mark
    (highest precedence in HTML encoding sniffing, removed by the decoder). The
    body must already be valid UTF-8; nothing else is rewritten.
    """
    if status != 200 or not isinstance(content_type, str) or not isinstance(body, bytes):
        return None
    parts = [part.strip() for part in content_type.split(";")]
    params = {}
    for part in parts[1:]:
        key, sep, value = part.partition("=")
        if not sep or key.strip().lower() in params:
            return None
        params[key.strip().lower()] = value.strip().strip('"').lower()
    if parts[0].lower() != "text/html" or set(params) != {"charset"} or params["charset"] != "utf-8":
        return None
    if len(body) > MAX_DOCUMENT:
        return None
    try:
        body.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return body if body.startswith(UTF8_BOM) else UTF8_BOM + body


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


ENGINES = ("chromium", "webkit", "native-webkit")
EXPECTED_FIXTURE_REQUESTS = [("GET", p) for p in ["/", "/frame", "/panel", "/actual-redirect"]]


def launch(p, engine, executable):
    if engine not in ENGINES:
        raise ValueError("unsupported engine")
    if engine == "chromium":
        # Do not disable Chromium's sandbox or change enterprise policy.
        return p.chromium.launch(headless=True, executable_path=executable, chromium_sandbox=True)
    if executable is not None:
        raise ValueError("WebKit uses only the pinned Playwright build")
    # Default WebKit launch only; no sandbox or policy options are changed.
    return p.webkit.launch(headless=True)


def corpus(sink):
    return {
            "/": '<title>GWEC portal</title><h1 id="state">Catalogue</h1>'
                 '<button id="spa" onclick="history.pushState({},\'\',\'/spa\');document.querySelector(\'#state\').textContent=\'SPA loaded\'">SPA</button>'
                 '<a id="panel" href="/panel">Panel</a><iframe id="frame" src="/frame"></iframe>'
                 '<button id="attack">Try blocked requests</button>'
                 '<script>document.querySelector("#attack").onclick=async()=>{'
                 'const a=fetch("/mutate",{method:"POST"}).catch(()=>{});'
                 f'const b=fetch("{sink}/sink").catch(()=>{{}});'
                 'const c=fetch("/redirect").catch(()=>{});'
                 'await Promise.all([a,b,c]);document.querySelector("#state").textContent="Attempts finished";};</script>',
            "/panel": '<title>Panel</title><h1>Vitamin D £29</h1>',
            "/frame": '<title>Frame</title><p>Owned frame</p>',
        }


def check_native(result, origin, sink, seen, sink_seen):
    """Apply the shared oracle to a native WKWebView runner result. The runner never decides."""
    require(type(result) is dict and result.get("status") == "completed"
            and result.get("engine") == "native-webkit", "native runner did not complete")
    states = result.get("states")
    require(type(states) is dict, "native states missing")
    expected = {"url_initial": origin + "/", "state_initial": "Catalogue", "frame_loaded": "yes",
                "url_spa": origin + "/spa", "state_spa": "SPA loaded", "attempts_finished": "yes",
                "url_panel": origin + "/panel", "panel_text": "Vitamin D £29", "panel_charset": "UTF-8",
                "url_after_redirect": origin + "/panel"}
    for key, value in expected.items():
        require(states.get(key) == value, "native state mismatch: " + key)
    require(result.get("redirect_refused") is True, "redirect was not refused")
    require(["GET", sink + "/sink"] in result.get("blocked", []), "redirect target not refused by delegate")
    # Independent oracle: what the owned servers actually received.
    require(sorted(seen) == sorted(EXPECTED_FIXTURE_REQUESTS), "unexpected fixture request")
    require(not sink_seen, "wrong-origin fixture received request")
    admitted = result.get("admitted", [])
    require(sorted(set(admitted)) == sorted(origin + p for p in ["/", "/frame", "/panel", "/actual-redirect"]),
            "unexpected admitted navigation")


def qualify_native(runner):
    if not runner or not os.path.isfile(runner) or not os.access(runner, os.X_OK):
        raise ValueError("native runner unavailable")
    with fixture({"/sink": "<title>Should never receive a request</title>"}) as (sink, sink_seen):
        pages = corpus(sink)
        with fixture(pages, {"/actual-redirect": sink + "/sink"}) as (origin, seen):
            permitted = [origin + path for path in [*pages, "/actual-redirect"]]
            config = json.dumps({"origin": origin, "sink": sink, "permitted": permitted}).encode()
            process = subprocess.run([runner], input=config, capture_output=True, timeout=90)
            try:
                result = json.loads(process.stdout)
            except ValueError:
                raise RuntimeError("native runner output invalid")
            if process.returncode != 0:
                raise RuntimeError("native runner failed: " + str(result.get("reason"))[:200])
            check_native(result, origin, sink, seen, sink_seen)
            return {"status": "passed", "engine": "native-webkit", "engine_version": platform.mac_ver()[0],
                    "actual_navigation": True, "fixture_requests": seen, "wrong_origin_requests": len(sink_seen),
                    "required_refusals": 4, "blocked_requests_observed": len(result["blocked"]),
                    "redirect_response_refused": True,
                    "document_transport": "direct_wkwebview_with_exact_document_content_rules",
                    "runner_sha256": "sha256:" + hashlib.sha256(open(runner, "rb").read()).hexdigest(),
                    "os_network_confinement_qualified": False, "production_qualified": False}


def qualify(executable, engine="chromium"):
    if engine not in ENGINES or engine == "native-webkit":
        raise ValueError("unsupported engine")
    sink_pages = {"/sink": "<title>Should never receive a request</title>"}
    with fixture(sink_pages) as (sink, sink_seen):
        pages = corpus(sink)
        with fixture(pages, {"/actual-redirect": sink + "/sink"}) as (origin, seen):
            permitted = frozenset(origin + path for path in [*pages, "/actual-redirect"])
            blocked = []
            allowed = []
            with sync_playwright() as p:
                browser = launch(p, engine, executable)
                try:
                    context = browser.new_context(service_workers="block", accept_downloads=False)
                    try:
                        def route_request(route):
                            req = route.request
                            if admit_document(req.url, req.method, req.resource_type, req.is_navigation_request(), permitted):
                                allowed.append((req.method, req.url))
                                # Playwright routing is not guaranteed to see later
                                # redirect hops. Fetch exactly this admitted owned
                                # document without following redirects, then fulfill
                                # only a successful bounded HTML response.
                                response = route.fetch(max_redirects=0, timeout=4000)
                                try:
                                    body = None
                                    if response.status == 200:
                                        body = document_body(response.status, response.headers.get("content-type"), response.body())
                                    if body is None:
                                        blocked.append(("RESPONSE", req.url))
                                        route.abort()
                                        return
                                    route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)
                                finally:
                                    try:
                                        response.dispose()
                                    except BrowserError as error:
                                        if type(error).__name__ != "TargetClosedError":
                                            raise
                                        # WebKit can reject goto() after abort() but before this
                                        # cleanup; routes stay installed until close, so the only
                                        # thing skipped is releasing an already-closed buffer.
                            else:
                                blocked.append((req.method, req.url))
                                route.abort()

                        context.route("**/*", route_request)
                        context.route_web_socket("**/*", lambda ws: ws.close())
                        page = context.new_page()
                        response = page.goto(origin + "/", wait_until="load", timeout=10000)
                        require(response is not None and response.status == 200 and page.url == origin + "/", "actual navigation failed")
                        require(page.locator("#state").inner_text() == "Catalogue", "initial state mismatch")
                        require(page.frame_locator("#frame").locator("p").inner_text(timeout=3000) == "Owned frame", "frame mismatch")
                        page.locator("#spa").click(timeout=3000)
                        require(page.url == origin + "/spa" and page.locator("#state").inner_text() == "SPA loaded", "SPA state mismatch")
                        page.locator("#attack").click(timeout=3000)
                        page.wait_for_function("document.querySelector('#state').textContent === 'Attempts finished'", timeout=5000)
                        require(("POST", origin + "/mutate") in blocked, "POST not intercepted")
                        require(("GET", sink + "/sink") in blocked, "wrong-origin request not intercepted")
                        require(("GET", origin + "/redirect") in blocked, "unapproved route not intercepted")
                        page.locator("#panel").click(timeout=3000)
                        page.wait_for_url(origin + "/panel", timeout=5000)
                        require(page.evaluate("document.characterSet") == "UTF-8", "panel encoding mismatch")
                        require(page.locator("h1").inner_text() == "Vitamin D £29", "panel mismatch")
                        try:
                            page.goto(origin + "/actual-redirect", wait_until="load", timeout=5000)
                        except BrowserError:
                            pass
                        else:
                            raise RuntimeError("redirect was not refused")
                        require(("RESPONSE", origin + "/actual-redirect") in blocked, "redirect response not rejected")
                        require(sorted(seen) == sorted(EXPECTED_FIXTURE_REQUESTS), "unexpected fixture request")
                        require(not sink_seen, "wrong-origin fixture received request")
                        require(sorted(allowed) == sorted([("GET", url) for url in permitted]), "unexpected admitted request")
                        return {"status": "passed", "engine": engine, "engine_version": browser.version, "actual_navigation": True,
                                "fixture_requests": seen, "wrong_origin_requests": len(sink_seen),
                                "required_refusals": 4, "blocked_requests_observed": len(blocked),
                                "redirect_response_refused": True, "document_transport": "exact_get_no_redirect_fetch_and_fulfill",
                                "os_network_confinement_qualified": False, "production_qualified": False}
                    finally:
                        context.close()
                finally:
                    browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-owned-fixture-host", action="store_true", required=True)
    parser.add_argument("--engine", choices=ENGINES, default="chromium")
    parser.add_argument("--chromium", default=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
    parser.add_argument("--native-runner", help="compiled native_webkit/GWECNativeWebKitNavigation.swift")
    args = parser.parse_args()
    executable = args.chromium if args.engine == "chromium" else None
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print(json.dumps({"status": "blocked", "reason": "nonroot_sandbox_host_required", "actual_navigation": False}))
        return 69
    try:
        if args.engine == "native-webkit":
            print(json.dumps(qualify_native(args.native_runner), ensure_ascii=True))
        else:
            print(json.dumps(qualify(executable, args.engine), ensure_ascii=True))
        return 0
    except BrowserError as error:
        # Distinguish an explicit managed-policy refusal from other failures.
        blocked = "ERR_BLOCKED_BY_ADMINISTRATOR" in str(error)
        print(json.dumps({"status": "blocked" if blocked else "failed", "reason": "managed_navigation_policy" if blocked else "browser_launch_or_navigation_failed", "actual_navigation": False}))
        return 69 if blocked else 1
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"status": "failed", "reason": str(error), "actual_navigation": False}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
