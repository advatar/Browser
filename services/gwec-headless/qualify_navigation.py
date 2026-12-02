"""Opt-in actual Chromium navigation qualification on two owned loopback fixtures.

No caller-provided targets, credentials, or navigation fallback. Route interception
is a test observation/boundary, NOT independent OS-network confinement evidence.
"""
import argparse
import json
import os
import shutil
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import Error as BrowserError, sync_playwright


@contextmanager
def fixture(pages):
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(("GET", self.path))
            if self.path not in pages:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(pages[self.path].encode())

        def do_POST(self):
            seen.append(("POST", self.path))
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


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def qualify(executable):
    sink_pages = {"/sink": "<title>Should never receive a request</title>"}
    with fixture(sink_pages) as (sink, sink_seen):
        pages = {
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
        with fixture(pages) as (origin, seen):
            permitted = frozenset(origin + path for path in pages)
            blocked = []
            allowed = []
            with sync_playwright() as p:
                # Do not disable Chromium's sandbox or change enterprise policy.
                browser = p.chromium.launch(headless=True, executable_path=executable, chromium_sandbox=True)
                try:
                    context = browser.new_context(service_workers="block", accept_downloads=False)
                    try:
                        def route_request(route):
                            req = route.request
                            if admit_document(req.url, req.method, req.resource_type, req.is_navigation_request(), permitted):
                                allowed.append((req.method, req.url))
                                route.continue_()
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
                        require(page.locator("h1").inner_text() == "Vitamin D £29", "panel mismatch")
                        require(sorted(seen) == sorted([("GET", "/"), ("GET", "/frame"), ("GET", "/panel")]), "unexpected fixture request")
                        require(not sink_seen, "wrong-origin fixture received request")
                        require(sorted(allowed) == sorted([("GET", origin + path) for path in pages]), "unexpected admitted request")
                        return {"status": "passed", "engine": browser.version, "actual_navigation": True,
                                "fixture_requests": seen, "wrong_origin_requests": len(sink_seen),
                                "required_refusals": 3, "blocked_requests_observed": len(blocked),
                                "os_network_confinement_qualified": False, "production_qualified": False}
                    finally:
                        context.close()
                finally:
                    browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-owned-fixture-host", action="store_true", required=True)
    parser.add_argument("--chromium", default=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium"))
    args = parser.parse_args()
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print(json.dumps({"status": "blocked", "reason": "nonroot_sandbox_host_required", "actual_navigation": False}))
        return 69
    try:
        print(json.dumps(qualify(args.chromium), ensure_ascii=True))
        return 0
    except BrowserError as error:
        # Distinguish an explicit managed-policy refusal from other failures.
        blocked = "ERR_BLOCKED_BY_ADMINISTRATOR" in str(error)
        print(json.dumps({"status": "blocked" if blocked else "failed", "reason": "managed_navigation_policy" if blocked else "browser_launch_or_navigation_failed", "actual_navigation": False}))
        return 69 if blocked else 1
    except (OSError, RuntimeError) as error:
        print(json.dumps({"status": "failed", "reason": str(error), "actual_navigation": False}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
