"""GWEC phase G1/G2: isolated, static, owned-fixture read capability worker."""
import argparse
import hashlib
import http.client
import json
import re
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import Error as BrowserError, sync_playwright

MAX_HTML = 256 * 1024
MAX_TEXT = 12000
SCHEMA = "advatar.gwec.fixture-candidate/1"


class Refused(RuntimeError):
    """An unsupported or stale request; never a successful outcome."""


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":")).encode()).hexdigest()


class FixtureWorker:
    """Trusted operator only. No credentials, public sites, mutations or raw tools."""

    def __init__(self, origin, paths, chromium=None):
        match = re.fullmatch(r"http://127\.0\.0\.1:([1-9][0-9]{0,4})", origin)
        if not match or int(match[1]) > 65535:
            raise Refused("explicit numeric loopback HTTP fixture origin required")
        if not isinstance(paths, (list, tuple)) or not 1 <= len(paths) <= 16:
            raise Refused("1–16 explicit fixture paths required")
        if any(not isinstance(p, str) or not re.fullmatch(r"/[A-Za-z0-9_/-]{0,100}", p)
               or "//" in p for p in paths):
            raise Refused("only simple exact fixture paths supported")
        self.origin, self.port = origin, int(match[1])
        self.paths = frozenset(paths)
        self.chromium = chromium

    def _fetch(self, path):
        if not isinstance(path, str) or path not in self.paths:
            raise Refused("path not allowed")
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=4)
        try:
            conn.request("GET", path, headers={"Accept": "text/html", "Accept-Encoding": "identity"})
            response = conn.getresponse()
            if response.status != 200 or response.getheader("Content-Type", "").split(";")[0].strip() != "text/html":
                raise Refused("only successful HTML fixture responses; redirects refused")
            if response.getheader("Content-Encoding", "identity") != "identity":
                raise Refused("encoded fixture response refused")
            data = response.read(MAX_HTML + 1)
            if len(data) > MAX_HTML:
                raise Refused("fixture response exceeds bound")
            return data
        finally:
            conn.close()

    def observe(self, path):
        # Fetch once through exact operator-configured loopback path. Browser only
        # renders these bytes; no browser request is forwarded to the network.
        data = self._fetch(path)
        url = self.origin + path
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, executable_path=self.chromium)
            try:
                context = browser.new_context(java_script_enabled=False, service_workers="block",
                                              accept_downloads=False, offline=True)
                try:
                    page = context.new_page()
                    context.route("**/*", lambda route: route.abort())
                    # Offline rendering, not navigation. Keep the source origin out
                    # of the browser's credential and navigation context entirely.
                    page.set_content(data.decode("utf-8"), wait_until="load", timeout=8000)
                    if page.url != "about:blank" or page.locator("base").count():
                        raise Refused("unexpected document navigation or base override")
                    body = page.locator("body")
                    text = body.inner_text(timeout=3000)
                    if len(text) > MAX_TEXT:
                        raise Refused("visible text exceeds bound")
                    links = []
                    anchors = page.locator("a[href]")
                    if anchors.count() > 128:
                        raise Refused("link count exceeds bound")
                    for anchor in anchors.all():
                        if not anchor.is_visible():
                            continue
                        target = urlsplit(urljoin(url, anchor.get_attribute("href") or ""))
                        if (target.scheme != "http" or target.netloc != f"127.0.0.1:{self.port}"
                                or target.query or target.fragment or target.path not in self.paths):
                            continue
                        label = anchor.inner_text(timeout=3000).strip()
                        if label and len(label) <= 200:
                            links.append({"path": target.path, "label": label})
                    # Exact byte fingerprint is deliberately conservative: any change
                    # requires a fresh candidate and external review before promotion.
                    return {"path": path, "title": page.title()[:200], "text": text,
                            "links": links, "sha256": hashlib.sha256(data).hexdigest()}
                finally:
                    context.close()
            finally:
                browser.close()

    def compile(self, start):
        source = self.observe(start)
        operations = []
        seen = set()
        for link in source["links"]:
            path = link["path"]
            if path in seen or path == start:
                continue
            seen.add(path)
            target = self.observe(path)
            name = "fixture_read_" + digest(path)[:16]
            operations.append({"name": name, "label": link["label"], "path": path,
                               "sha256": target["sha256"], "effect": "fixture_read_only",
                               "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
                               "outputSchema": {"type": "object", "required": ["path", "title", "text", "sha256"],
                                                "properties": {k: {"type": "string"} for k in ("path", "title", "text", "sha256")},
                                                "additionalProperties": False}})
        candidate = {"schema": SCHEMA, "publisher": "private_unofficial_fixture_candidate",
                     "pap_conformance": False, "qualification": "unqualified_candidate",
                     "origin": self.origin, "start": start, "source_sha256": source["sha256"],
                     "operations": operations}
        return {"candidate": candidate, "revision": digest(candidate)}

    def replay(self, bundle, name):
        # Hash is integrity, not authorization. Independently regenerate the exact
        # candidate from trusted configuration and reject any substitution or drift.
        if not isinstance(bundle, dict) or set(bundle) != {"candidate", "revision"}:
            raise Refused("invalid bundle")
        candidate = bundle["candidate"]
        if (not isinstance(candidate, dict) or not isinstance(candidate.get("start"), str)
                or candidate["start"] not in self.paths):
            raise Refused("invalid source path")
        if bundle != self.compile(candidate["start"]):
            raise Refused("candidate changed, tampered or stale")
        matches = [op for op in candidate["operations"] if op["name"] == name]
        if len(matches) != 1:
            raise Refused("unknown operation")
        op = matches[0]
        result = self.observe(op["path"])
        if result["sha256"] != op["sha256"]:
            raise Refused("target changed during replay")
        return {"revision": bundle["revision"], "operation": name,
                "observation": {k: result[k] for k in ("path", "title", "text", "sha256")},
                "authority": "none", "outcome": "observed_fixture_read"}


def exports(bundle):
    candidate = bundle["candidate"]
    # Descriptors only: no standard PAP endpoint or MCP server claimed.
    return {"private_descriptor": bundle,
            "mcp_tools": [{"name": op["name"], "description": op["label"],
                           "inputSchema": op["inputSchema"], "outputSchema": op["outputSchema"],
                           "annotations": {"readOnlyHint": True}} for op in candidate["operations"]],
            "draft_statechart": {"schema": "advatar.gwec.draft-statechart/1", "revision": bundle["revision"],
                                 "initial": "revalidate", "steps": ["revalidate", "observe_exact_path", "compare_fingerprint", "return_observation"],
                                 "failure": "refuse", "canonical_kline": False}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--path", action="append", required=True, dest="paths")
    parser.add_argument("--chromium", help="trusted local Chromium executable")
    sub = parser.add_subparsers(dest="command", required=True)
    compile_cmd = sub.add_parser("compile")
    compile_cmd.add_argument("start")
    replay_cmd = sub.add_parser("replay")
    replay_cmd.add_argument("bundle")
    replay_cmd.add_argument("operation")
    args = parser.parse_args()
    try:
        worker = FixtureWorker(args.origin, args.paths, args.chromium)
        if args.command == "compile":
            result = exports(worker.compile(args.start))
        else:
            with open(args.bundle, encoding="utf-8") as f:
                raw = f.read(1024 * 1024 + 1)
            if len(raw) > 1024 * 1024:
                raise Refused("bundle exceeds bound")
            bundle = json.loads(raw)
            if isinstance(bundle, dict) and "private_descriptor" in bundle:
                bundle = bundle["private_descriptor"]
            result = worker.replay(bundle, args.operation)
        print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    except (Refused, ValueError, OSError, BrowserError):
        parser.exit(2, "refused: invalid, unavailable or stale fixture operation\n")


if __name__ == "__main__":
    main()
